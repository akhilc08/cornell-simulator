// The sky and all light that comes from it. Writes uSunE, uMoonE, uSkyE and uNits, draws the dome, feeds reflections and the baked light.
//
// Pre-exposure. Half floats cannot hold noon and moonlight in one unit, so every light in the world is multiplied by `pre` at the source:
// uSunE, uMoonE, uSkyE, uNits, the environment map and the sky itself. `pre` follows from the hour and the weather alone, never from the picture,
// and is about pi / (light on the ground), so the scene target always holds numbers near 1. Divide by `pre` to get back to 1 unit = 30,000 lux.
import * as THREE from 'three'
import type { Globals, Season } from './types'
import type { LightVolume } from './light-volume'
import { Atmosphere, MOON_RATIO, REL_TO_SCENE } from './sky-atmosphere'
import { skyRed } from './sunlight'
import { AirUniforms, SKY_GLSL, SKY_TABLE } from './sky-air'
import { Pass, rt } from './post/fullscreen'
import { Clouds } from './sky-clouds'
import { SkyProbe } from './sky-probe'
import { MOON_GLSL, Stars } from './stars'
import { localDate } from './time'
import { Fall } from './weather-fall'
import { blend, LOOKS, type Look, type WeatherName } from './weather'

const lum = (c: THREE.Color) => c.r * 0.2126 + c.g * 0.7152 + c.b * 0.0722
const UP = new THREE.Vector3(0, 1, 0)
/** Daylight, from a candle to the bluest sky, lies on one line: ln(blue/green) for a given ln(red/green). Off it to one side is green, to the other purple. */
const daylight = (r: number) => 0.1023 - 1.3945 * r - 0.4002 * r * r
/** How much more green a light needs to lie on that line. Below 1 when it is too green. */
function greenGain(r: number, g: number, b: number): number {
  const x = Math.log(Math.max(r, 1e-9) / Math.max(g, 1e-9)), y = Math.log(Math.max(b, 1e-9) / Math.max(g, 1e-9)); let lo = -0.4, hi = 0.6
  for (let i = 0; i < 18; i++) { const m = (lo + hi) / 2; if (y - m > daylight(Math.min(Math.max(x - m, -1.2), 1.3))) lo = m; else hi = m }
  return Math.exp((lo + hi) / 2)
}
/** What the picture is exposed for when nothing but lamps is left: about 3 lux on the ground. */
const NIGHT_LIGHT = 1.1e-4
/** Radiance of the moonless sky (airglow and stray light), and of the town's glow at the horizon, 1 = 30,000 cd/m2. */
const GLOW = new THREE.Color(0.7, 0.85, 1.25).multiplyScalar(6e-8), TOWN = new THREE.Color(1.3, 0.95, 0.62).multiplyScalar(1.6e-7)
/** Moonlight is no bluer than sunlight. Eyes in the dark see it so, and next to lamps it has to be. */
const MOON_TINT = new THREE.Color(0.7, 0.95, 1.42)
/** What a closed cloud cover or fog throws back of the town's lamps: about half a lux on the ground, as on any winter night in a town. */
const CLOUD_TOWN = new THREE.Color(0.98, 0.97, 1.03).multiplyScalar(2.1e-5)
/** On a clear night walls, lamps and paths throw some of the town's light about as well: paths and people stay readable, the sky itself is not touched. */
const CLEAR_TOWN = new THREE.Color(0.94, 0.97, 1.1).multiplyScalar(0.85e-5)
/** How much of that light comes down from the cloud itself. The rest comes straight from lamps, windows and wet walls all round: it lights the ground and people, and leaves the sky dark. */
const CLOUD_SHARE = 0.2
/** The glow of the town low over the horizon, in cloud and fog. */
const TOWN_LOW = new THREE.Color(1.35, 0.88, 0.5).multiplyScalar(2.1e-5)
const BAL = new THREE.Color(), BAL2 = new THREE.Color()
const GLOW_E = GLOW.clone().multiplyScalar(Math.PI)

export class Sky {
  atm = new Atmosphere()
  air = new AirUniforms()
  clouds: Clouds
  stars: Stars
  fall: Fall
  look: Look = { ...LOOKS.fair }
  mesh: THREE.Mesh
  probe: SkyProbe
  /** Stand-in shadow light until the cascades of the shadows job are in. */
  sun = new THREE.DirectionalLight(0xffffff, 1)
  pre = 1
  /** How bright lit things come out: the light on the ground times pre. Nearly the same at all hours. */
  level = 1
  /** Scene pixels per pixel of the finished picture (antialias.ts). */
  scale = 1
  /** Light on open level ground, before pre-exposure, 1 = 30,000 lux. What a light meter would read. */
  incident = new THREE.Color(1, 1, 1)
  /** How much mist lies on the ground now, 0..1: the weather's own, or what a clear night leaves at dawn. */
  mist = 0
  /** True in the frame after a jump of the hour, the weather or the place: whatever gathers over time starts again. */
  jumped = false
  /** Gains of the camera's white balance. */
  white = new THREE.Vector3(1, 1, 1)
  uniforms: Record<string, THREE.IUniform>
  private raw = { sun: new THREE.Color(), moon: new THREE.Color(), sky: new THREE.Color(), est: new THREE.Color() }
  private rawSH = new THREE.SphericalHarmonics3()
  private probed = new THREE.Color()
  private sh = new THREE.SphericalHarmonics3()
  private last = { sun: new THREE.Vector3(9, 9, 9), eye: new THREE.Vector3(), look: '' }
  private drawn = { sun: new THREE.Vector3(9, 9, 9), look: '', pre: 1, light: 1, fresh: -1 }
  private haveProbe = false
  private table = rt(256, 256)
  private tablePass: Pass
  private queue = 0
  /** Multiply the probe's cube map by this: it was drawn with an earlier pre-exposure. */
  get probeGain(): number { return this.pre / this.drawn.pre * this.fade }
  /** Light of the sky now, by the tables, against the moment the probe counts from. The probe is a few frames old: while night falls in three seconds the light halves in that time and the exposure doubles, and an old probe would flood the picture. */
  private get fade(): number { return this.now / this.drawn.light }
  private now = 1
  private turn = 0
  /** Share of the town's light that reaches the ground past the clouds, 0..1. */
  around = 0
  /** The town's light that reaches the ground without being in the picture of the sky, as radiance from everywhere, pre-exposed. For the settled picture (still.ts), which takes its light from that picture. */
  town = new THREE.Color(0, 0, 0)
  /** How far the light of the sky is drawn towards grey where it falls on things, 0..1. The settled picture does the same. */
  greyer = 0
  /** 0..1: the sun is low in the evening, the sky open. */
  gold = 0
  private held = 0
  private was = 0
  private turned = false
  /** The hour or the weather is gliding to another. Set by the engine. */
  gliding = false
  /** ... and ends by day: then the brightness is kept from the start, for on the way the moon may set. */
  toDay = false
  /** The weather is on its way to another. Set by the engine from the clock: the look itself, rounded, stands still for single frames at the slow ends of a change. */
  changing = false
  /** The sun is in twilight and the hour on its way through. */
  hold = false
  /** Seconds for which the light meter should hurry. */
  hurry = 0


  constructor(private r: THREE.WebGLRenderer, private scene: THREE.Scene, private g: Globals) {
    const any = g as any; any.uMoonE ??= { value: new THREE.Color(0, 0, 0) }
    this.clouds = new Clouds(r)
    this.tablePass = new Pass('sky-table', SKY_TABLE, { ...this.atm.uniforms, uGlow: { value: new THREE.Color() }, uTownGlow: { value: new THREE.Color() }, uEye: { value: new THREE.Vector3(0, 250, 0) } }); this.air.u.tSkyTable.value = this.table.texture
    this.uniforms = { ...this.air.u, ...this.clouds.uniforms, uSunDir: g.uSunDir, uMoonDir: g.uMoonDir, uEye: this.tablePass.u.uEye, uSunDisc: { value: new THREE.Color() }, uMoonDisc: { value: new THREE.Color() }, uGround: { value: new THREE.Color() }, uFarZ: { value: r.capabilities.reversedDepthBuffer ? 0 : 1 } }
    this.stars = new Stars(this.uniforms, g.uTime); Object.assign(this.uniforms, this.stars.uniforms); scene.add(this.stars.points); void this.stars.load().catch(e => console.warn('[sky] ' + e.message)); this.fall = new Fall(g); scene.add(this.fall.group)
    const mat = new THREE.ShaderMaterial({
      name: 'sky', depthWrite: false, depthTest: true, toneMapped: false, uniforms: this.uniforms,
      vertexShader: /* glsl */`varying vec3 vRay; uniform float uFarZ;
        void main(){ vec2 p = position.xy; vec3 v = vec3((p + vec2(projectionMatrix[2][0], projectionMatrix[2][1])) / vec2(projectionMatrix[0][0], projectionMatrix[1][1]), -1.);
          vRay = transpose(mat3(viewMatrix)) * v; gl_Position = vec4(p, uFarZ, 1.); }`,
      fragmentShader: /* glsl */`#include <common>
        ${SKY_GLSL}
        ${MOON_GLSL}
        varying vec3 vRay; uniform vec3 uSunDir, uMoonDir, uSunDisc, uMoonDisc, uGround;
        void main(){ vec3 d = normalize(vRay), far = vec3(0.);
          float a = length(cross(d, uSunDir)), px = fwidth(a);
          if (dot(d, uSunDir) > 0.) { float x = min(a / .00465, 1.), limb = 1. - .6 * (1. - sqrt(1. - x * x)); far += uSunDisc * limb * (1. - smoothstep(.00465 - px, .00465 + px, a)); }
          far += moonDisc(d, uMoonDir, uSunDir, uMoonDisc, fwidth(a));
          vec3 c;
          if (d.y < -.004) { // where the world has no ground (yet): land, far off, in the same air
            vec3 q = cameraPosition + d * min((cameraPosition.y - 60.) / -d.y, 9e4), T, s = airTo(cameraPosition, q, T); c = uGround * T + s; }
          else c = skyHold(skyAll(cameraPosition, normalize(vec3(d.x, max(d.y, .0005), d.z)), far));
          gl_FragColor = vec4(min(c, vec3(6e4)), 1.); }`,
    })
    const tri = new THREE.BufferGeometry(); tri.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3))
    this.mesh = new THREE.Mesh(tri, mat); this.mesh.name = 'sky'; this.mesh.frustumCulled = false; this.mesh.renderOrder = 1000; this.mesh.visible = false; this.mesh.raycast = () => {}
    scene.add(this.mesh)
    this.probe = new SkyProbe(r, /* glsl */`${SKY_GLSL}
      uniform vec3 uEye, uGround; vec3 skyRadianceEnv(vec3 d) { return d.y > -.02 ? skyAll(uEye, normalize(vec3(d.x, max(d.y, .001), d.z)), vec3(0.)) : uGround; }`, this.uniforms)
    const l = this.sun; l.castShadow = true; l.shadow.mapSize.set(4096, 4096); l.shadow.bias = -0.0004; l.shadow.normalBias = 0.08; scene.add(l, l.target)
    void this.atm.load().then(() => { this.mesh.visible = true; this.last.sun.set(9, 9, 9) }, e => console.error('[sky] ' + e.message))
  }

  /** True while the picture would still change on its own. */
  busy(): boolean { return !this.atm.ready || !this.haveProbe }

  update(camera: THREE.PerspectiveCamera, focus: THREE.Vector3, light: LightVolume | undefined, dt: number, mix: Record<WeatherName, number>, when: { season: Season; hour: number }): void {
    const g = this.g, s = g.uSunDir.value, m = g.uMoonDir.value, raw = this.raw, y = Math.max(camera.position.y, 116), u = this.uniforms, a = this.atm, h = this.air.u, q = this.look
    blend(mix, q)
    // Cold clear nights leave mist on the ground until the sun has been up for a while: thickest in autumn, least in winter.
    const w4 = g.uSeason.value, rise = THREE.MathUtils.smoothstep(s.y, -0.2, 0) * (1 - THREE.MathUtils.smoothstep(s.y, 0.1, 0.3)) * (when.hour < 12 ? 1 : 0)
    this.mist = Math.max(q.mist, 0.75 * rise * (1 - q.cover * q.stratus) * (0.45 * w4.x + 0.5 * w4.y + w4.z + 0.25 * w4.w))
    h.uHaze.value.set(q.haze * (1 + 0.6 * this.mist), q.hazeH, 240, 0.78); h.uSea.value.x = 0.012 * THREE.MathUtils.smoothstep(this.mist, 0.15, 0.8); h.uSea.value.y = 178 + 22 * this.mist
    // Direct light.
    const haze = (mu: number) => q.haze * q.hazeH * Math.exp(-(y - 240) / q.hazeH) / Math.max(mu, 0.02)
    a.sun(s.y, y, raw.sun, haze(s.y))
    a.sun(m.y, y, raw.moon, haze(m.y)).multiplyScalar(MOON_RATIO).multiply(MOON_TINT)
    // Skylight by the tables: enough to set the exposure and the ground. What the world receives comes from the probe, clouds and all.
    const dusk = s.y < -0.33 ? 0 : 10 ** (18 * Math.min(s.y + 0.2, 0)), night = s.y < -0.05 && m.y > -0.2 ? MOON_RATIO : 0, tmp = new THREE.Color()
    a.sky(s.y, y, raw.est).multiplyScalar(s.y < -0.2 ? dusk : 1).add(a.sky(m.y, y, tmp).multiplyScalar(night)).add(GLOW_E)
    const ozone = THREE.MathUtils.smoothstep(-s.y, -0.16, 0.06), tint = a.uniforms.uAtmTint.value.set(1 - 0.5 * ozone ** 0.6, 1 - 0.06 * ozone, 1 + 0.08 * ozone), day = THREE.MathUtils.smoothstep(s.y, -0.035, 0.03)
    tint.set(THREE.MathUtils.lerp(tint.x, skyRed(s.y), day), THREE.MathUtils.lerp(tint.y, 1, day), THREE.MathUtils.lerp(tint.z, 1 + 0.06 * ozone, day))      // by day the computed share (sunlight.ts), in twilight the older estimate
    raw.est.r *= tint.x; raw.est.g *= tint.y; raw.est.b *= tint.z
    // With the sun below the horizon the tables, made for three wavelengths, leave far too much red in the blue: a purple dawn that also tints the ground.
    // Real twilight stays on the line of daylight. The missing step is taken in red, where the ozone layer takes it.
    const under = THREE.MathUtils.smoothstep(-s.y, -0.02, 0.05) * (1 - THREE.MathUtils.smoothstep(-s.y, 0.2, 0.33))
    if (under > 0) { let f = 1; for (let i = 0; i < 24 && greenGain(raw.est.r * f, raw.est.g, raw.est.b) > 1.01; i++) f *= 0.96; f = 1 + (f - 1) * under; tint.x *= f; raw.est.r *= f }
    // Down at the horizon only the computed share, without that step: there the light is warm, and gold instead of salmon. Until the sun is 3 degrees under; at night as it was.
    { const l = a.uniforms.uAtmLow.value.set(1, 1, 1).lerp(tint, 0.3), d = THREE.MathUtils.smoothstep(s.y, -0.17, -0.06); l.set(THREE.MathUtils.lerp(l.x, skyRed(s.y), d), THREE.MathUtils.lerp(l.y, 1, d), THREE.MathUtils.lerp(l.z, tint.z, d)) }
    // Under a closed sky a third of all daylight comes through, from everywhere.
    const grey = Math.min(1, q.cover * q.stratus), all = tmp.copy(raw.sun).multiplyScalar(Math.max(s.y, 0)).add(raw.est).multiplyScalar(0.36); raw.est.lerp(all, grey)
    raw.sun.multiplyScalar(q.sun); raw.moon.multiplyScalar(q.sun)
    const lit = grey * g.uNight.value * (1 - THREE.MathUtils.smoothstep(s.y, -0.2, -0.05)); raw.est.add(tmp.copy(CLOUD_TOWN).multiplyScalar(Math.PI * lit * CLOUD_SHARE)); this.around = lit * (1 - CLOUD_SHARE) * 1.75
    this.now = Math.max(lum(raw.est), 1e-12); if (this.haveProbe) raw.sky.copy(this.probed).multiplyScalar(this.fade)
    // Light that a meter on the ground would see, and the pre-exposure that follows from it. A town at night never gets darker than its lamps.
    const k = Math.max(s.y, 0), km = Math.max(m.y, 0); this.incident.copy(raw.est); this.incident.r += raw.sun.r * k + raw.moon.r * km; this.incident.g += raw.sun.g * k + raw.moon.g * km; this.incident.b += raw.sun.b * k + raw.moon.b * km
    // Exposed for a wall in the sun, as a photographer would: a grey card there comes out a little above 0.18.
    const meter = (lum(raw.est) + lum(raw.sun) * 0.6 + lum(raw.moon) * 0.6) * 0.55
    // Eyes and cameras do not make up for all of the dark: a stop is given away between sunset and the end of dusk.
    const light_ = Math.max(meter, NIGHT_LIGHT), stops = -1.15 * THREE.MathUtils.smoothstep(-Math.log2(light_ / 0.35), 0, 6.5) - 0.4 * grey
    const pre = this.pre = Math.PI / light_ * 2 ** stops
    // What the ground really gets, the town's lamps with it: they stay when the moon has set. Left out, the picture's memory was dimmed sixtyfold, and at low resolution every other pixel showed it.
    const lamps = lum(CLEAR_TOWN) * Math.PI * (1 - grey) * g.uNight.value * (1 - THREE.MathUtils.smoothstep(s.y, -0.2, -0.05)) + lum(CLOUD_TOWN) * Math.PI * this.around
    this.level = 2 ** stops * (meter + lamps * 0.55) / light_
    // Through twilight in a glide the film keeps its brightness (post/steady.ts), and the light meter hurries.
    // The same while the weather changes in the evening: the clouds thicken before the light meter has followed, and the picture sagged on the way.
    this.hold = this.gliding && ((s.y < 0.1 && (this.toDay || s.y > -0.15)) || (this.changing && s.y < 0.2 && s.y > -0.15 && when.hour > 12)); this.hurry = this.gliding ? 1.5 : Math.max(0, this.hurry - dt)
    h.uTownAir.value.copy(TOWN_LOW).multiplyScalar(pre * lit * 0.3)
    // An hour of gold before sunset: the sky towards the sun is held back, as a graduated filter does, so that sky and lawn both keep their drawing.
    this.gold = when.hour > 12 ? (1 - grey) * (1 - THREE.MathUtils.smoothstep(s.y, 0.12, 0.26)) * THREE.MathUtils.smoothstep(s.y, -0.14, -0.02) : 0
    this.held = dt === 0 || this.last.sun.distanceTo(s) > 0.12 ? this.gold : this.held + (this.gold - this.held) * (1 - Math.exp(-dt / 0.9))      // no faster than the light meter can follow
    if (this.held < 1e-3) this.held = 0
    h.uHold.value.set(3 * this.held, 0.55, 0.35 * this.held, 0.4 * this.held); h.uRim.value = 0.3 * this.held; g.uDusk.value = this.gold
    a.uniforms.uAtmScale.value = REL_TO_SCENE * pre; a.uniforms.uAtmSun.value.copy(s); a.uniforms.uAtmMoon.value.copy(m); a.uniforms.uAtmE.value.set(dusk, night)
    g.uNits.value = pre / 30000
    g.uSunE.value.copy(raw.sun).multiplyScalar(pre); (g as any).uMoonE.value.copy(raw.moon).multiplyScalar(pre)
    // Haze takes the same light.
    const moonlit = lum(raw.moon) > lum(raw.sun) || s.y < -0.1, key = moonlit ? m : s; h.uKeyDir.value.copy(key); h.uHazeSun.value.copy(moonlit ? raw.moon : raw.sun).multiplyScalar(pre)
    this.tablePass.u.uGlow.value.copy(GLOW).multiplyScalar(pre); this.tablePass.u.uTownGlow.value.copy(TOWN).multiplyScalar(pre * g.uNight.value)
    // Its colour is that of the light that really falls (the probe), not of the clear sky in the tables: otherwise rain at dusk stands before a cyan wall. Part of it only, since the probe sees the haze too.
    const air = h.uHazeAmb.value.copy(raw.est); if (this.haveProbe) { const e = lum(raw.est) / Math.max(lum(raw.sky), 1e-12), q = 0.75; air.setRGB(air.r + (raw.sky.r * e - air.r) * q, air.g + (raw.sky.g * e - air.g) * q, air.b + (raw.sky.b * e - air.b) * q) }
    air.multiplyScalar(0.5 / Math.PI).add(tmp.copy(this.incident).multiplyScalar(0.5 * 0.13 / Math.PI)).multiplyScalar(pre)
    u.uEye.value.set(camera.position.x, y, camera.position.z); u.uGround.value.copy(this.incident).multiplyScalar(pre * 0.1 / Math.PI)
    // The discs: luminance = irradiance / solid angle.
    const disc = 1 / (Math.PI * 0.00465 * 0.00465); u.uSunDisc.value.copy(a.sun(1, 80000)).multiplyScalar(disc * pre); 
    // The moon's face is 2,500 to 5,000 cd/m2. Next to lamps that is far beyond white, so it is held where its seas still show.
    u.uMoonDisc.value.setRGB(1, 0.95, 0.86).multiplyScalar(Math.min(4500 / 30000 * pre, 5))
    const pixel = 2 * Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)) / Math.max(this.r.domElement.height * this.scale, 1)
    this.stars.update(localDate(when.season, when.hour), pre, pixel, s.y, m); this.fall.update(camera.position, q.rain, q.snow, pixel, 1 - 0.5 * Math.min(1, this.around))
    // Light at the height of the clouds. The sun still reaches them after it has set down here.
    const share = moonlit ? MOON_RATIO : 1; u.uCloudSun.value.copy(a.sun(key.y, q.base + q.thick * 0.6)).multiplyScalar(share * pre); u.uCirrusSun.value.copy(a.sun(key.y, 9000)).multiplyScalar(share * pre); if (moonlit) { u.uCloudSun.value.multiply(MOON_TINT); u.uCirrusSun.value.multiply(MOON_TINT) }
    u.uCloudSky.value.copy(a.sky(s.y, 2000)); u.uCloudSky.value.r *= tint.x; u.uCloudSky.value.g *= tint.y; u.uCloudSky.value.b *= tint.z; u.uCloudSky.value.multiplyScalar(s.y < -0.2 ? dusk : 1).add(a.sky(m.y, 2000, tmp).multiplyScalar(night)).add(GLOW_E).multiplyScalar(pre)
    if (lit) { const f = 1 - 0.8 * lit; u.uCloudSun.value.multiplyScalar(f); u.uCloudSky.value.multiplyScalar(f); u.uCirrusSun.value.multiplyScalar(f) }                          // what the moon sends through a closed cover is as little as the town
    u.uCloudTown.value.copy(TOWN).multiplyScalar(pre * g.uNight.value * 1.5).add(tmp.copy(CLOUD_TOWN).multiplyScalar(pre * lit * CLOUD_SHARE))

    { const turning = this.gliding && dt > 0 && Math.abs(grey - this.was) > 1e-5, c = this.clouds; if (this.turned && !turning) c.renew(); this.turned = turning; this.was = grey
      c.open = dt === 0 ? 0 : c.open + (+turning - c.open) * (1 - Math.exp(-dt / (turning ? 0.3 : 0.9))); if (c.open < 1e-3) c.open = 0 }
    // Clouds. A jump of the hour, the weather or the place redraws everything at once.
    const look = [q.base, q.thick, q.cover, q.stratus, q.cirrus].map(x => x.toFixed(2)).join(), L = this.last
    Object.assign(this.clouds.look, { base: q.base, thick: q.thick, cover: q.cover, density: q.density, stratus: q.stratus, detail: q.detail, soft: q.soft, cirrus: q.cirrus })
    const step = L.sun.distanceTo(s), jump = a.ready && (step > 0.12 || L.eye.distanceTo(camera.position) > 1200 || (dt === 0 && L.look !== look) || Math.abs(+L.look.split(',')[2] - q.cover) > 0.3)
    if (a.ready) {
      const old = this.r.getRenderTarget(); this.tablePass.render(this.r, this.table)
      // While the hour or the weather is on the move the map is drawn four times as fast.
      this.clouds.update(dt, camera.position, key, g.uWind.value, jump, step > 2e-4 || L.look !== look ? 4 : 1); this.r.setRenderTarget(old)
    }
    L.sun.copy(s); L.eye.copy(camera.position); L.look = look; this.jumped = jump

    this.updateProbe(jump, look); let town = 0; this.town.setRGB(0, 0, 0)
    if (this.haveProbe) {
      for (let i = 0; i < 9; i++) this.sh.coefficients[i].copy(this.rawSH.coefficients[i]).multiplyScalar(pre * this.fade)
      const air = (1 - grey) * g.uNight.value * (1 - THREE.MathUtils.smoothstep(s.y, -0.2, -0.05)) * pre, c = this.sh.coefficients[0]; c.x += CLEAR_TOWN.r * air * 3.545; c.y += CLEAR_TOWN.g * air * 3.545; c.z += CLEAR_TOWN.b * air * 3.545; town = air
      const q = this.around * pre * 3.545; c.x += CLOUD_TOWN.r * q; c.y += CLOUD_TOWN.g * q; c.z += CLOUD_TOWN.b * q; this.town.copy(CLEAR_TOWN).multiplyScalar(air).add(tmp.copy(CLOUD_TOWN).multiplyScalar(this.around * pre))
      // Shade is grey with a slightly cool cast, not slate blue: on the same paving, photographs of the quad go from sun to shade by 0.4 to 0.7 stops of blue against red, the bare tables by 1.3. Snow throws enough warm light about by itself.
      const f = this.greyer = 0.45 * (1 - g.uSnow.value) * THREE.MathUtils.smoothstep(s.y, -0.05, 0.05); if (f) for (const v of this.sh.coefficients) { const l = v.x * 0.2126 + v.y * 0.7152 + v.z * 0.0722; v.x += (l - v.x) * f; v.y += (l - v.y) * f; v.z += (l - v.z) * f }
      light?.setSky(this.sh); this.scene.environmentIntensity = this.probeGain
    }
    g.uSkyE.value.copy(this.haveProbe ? raw.sky : raw.est).multiplyScalar(pre).add(tmp.copy(CLEAR_TOWN).multiplyScalar(Math.PI * town)).add(tmp.copy(CLOUD_TOWN).multiplyScalar(Math.PI * this.around * pre))
    this.balance(k, grey)
    // Under cloud and in fog the hours still differ, if less than in the sun: a morning is a little cool, an evening warm and dimmer.
    { const low = grey * (1 - THREE.MathUtils.smoothstep(s.y, 0.2, 0.5)) * THREE.MathUtils.smoothstep(s.y, -0.12, 0.02), eve = when.hour > 12 ? low : 0, am = low - eve, w = this.white; w.x *= 1 + 0.13 * eve - 0.05 * am; w.y *= 1 - 0.01 * eve + 0.005 * am; w.z *= 1 - 0.17 * eve + 0.09 * am; w.multiplyScalar(1 - 0.24 * eve - 0.03 * am) }
    // Stand-in sun shadow.
    const l = this.sun, d = Math.min(1400, Math.max(60, camera.position.distanceTo(focus) * 1.3)), dir = camera.getWorldDirection(new THREE.Vector3()), at = camera.position.clone().addScaledVector(dir, d * 0.6).setY(focus.y)
    l.color.copy(g.uSunE.value); l.intensity = 1; l.target.position.copy(at); l.position.copy(at).addScaledVector(s, 2500); l.target.updateMatrixWorld()
    const c = l.shadow.camera; c.left = c.bottom = -d; c.right = c.top = d; c.near = 10; c.far = 6000; c.updateProjectionMatrix()
  }

  /** The camera's white balance, from the light that really falls on the world (the probe, clouds and all), not from the tables. k: sine of the sun's height, 0 below the horizon. */
  private balance(k: number, grey: number): void {
    const g = this.g, y = g.uSunDir.value.y, ss = THREE.MathUtils.smoothstep, sky = BAL.copy(this.haveProbe ? this.raw.sky : this.raw.est), sun = this.raw.sun, m = this.raw.moon, km = Math.max(g.uMoonDir.value.y, 0)
    // At nightfall the town's lamps take over from the blue of the sky on the ground. Left out of the count, the camera went on correcting for the blue, and the lawn turned green. Deep night stays as it is.
    sky.add(BAL2.copy(CLEAR_TOWN).multiplyScalar(Math.PI * (1 - grey) * g.uNight.value * (1 - ss(y, -0.2, -0.05)) * ss(y, -0.3, -0.2)))
    sky.add(BAL2.copy(CLOUD_TOWN).multiplyScalar(Math.PI * this.around))
    const R = sky.r + sun.r * k + m.r * km, G = sky.g + sun.g * k + m.g * km, B = sky.b + sun.b * k + m.b * km, l = R * 0.2126 + G * 0.7152 + B * 0.0722
    // Warm or cool: right when the sun is high, held back when it is low, so that evening stays golden; half way in the blue hour; hardly at night, so that lamps stay warm.
    const dark = 1 - ss(y, -0.24, -0.1), low = THREE.MathUtils.lerp(0.52, 0.36, ss(y, -0.05, 0.06)); let wb = THREE.MathUtils.lerp(low, 0.93, ss(y, 0.1, 0.48))
    wb = THREE.MathUtils.lerp(wb, Math.max(wb, THREE.MathUtils.lerp(0.6, 0.85, ss(y, 0.12, 0.45))), grey) + 0.24 * g.uSnow.value * (1 - grey) * ss(y, 0.08, 0.2) * (1 - ss(y, 0.25, 0.5)); wb = THREE.MathUtils.lerp(wb, 0.11, dark)
    const w = this.white.set((l / R) ** wb, (l / G) ** wb, (l / B) ** wb)
    // Purple or green: always taken out, as every camera does, and judged in the shade, where the eye sees it. Shade may be blue, never violet.
    const t = greenGain(sky.r * w.x, sky.g * w.y, sky.b * w.z) ** 0.95; w.y *= t; w.multiplyScalar((R * w.x * 0.2126 + G * w.y * 0.7152 / t + B * w.z * 0.0722) / (R * w.x * 0.2126 + G * w.y * 0.7152 + B * w.z * 0.0722))
  }

  /** The sky as light. At once after a jump, otherwise in small steps whenever the sun, the weather or the clouds have moved on. */
  private updateProbe(jump: boolean, look: string): void {
    if (!this.atm.ready) return
    const D = this.drawn, old = this.r.getRenderTarget(), P = this.probe, gain = D.pre / this.pre / this.fade
    const stale = D.sun.distanceTo(this.g.uSunDir.value) > 0.004 || D.look !== look || this.clouds.fresh > D.fresh + 3
    const take = (sh: THREE.SphericalHarmonics3, pre: number, turn = this.turn) => {
      if (turn !== this.turn) return                                             // asked before the probe was drawn anew: it counts from another light
      for (let i = 0; i < 9; i++) this.rawSH.coefficients[i].copy(sh.coefficients[i]).multiplyScalar(1 / pre)
      const e = this.rawSH.getIrradianceAt(UP, new THREE.Vector3()); this.probed.setRGB(Math.max(e.x, 0), Math.max(e.y, 0), Math.max(e.z, 0)); this.raw.sky.copy(this.probed).multiplyScalar(this.fade)
    }
    const stamp = () => { D.sun.copy(this.g.uSunDir.value); D.look = look; D.fresh = this.clouds.fresh }
    if (jump || !this.haveProbe || gain > 2.5 || gain < 0.4) {
      stamp(); this.turn++; D.pre = this.pre; D.light = this.now; for (let i = 0; i < 6; i++) P.face(i)
      P.project(true, sh => take(sh, D.pre)); this.scene.environment = P.reflections(); this.haveProbe = true; this.queue = 0
    } else if (this.queue === 0) { if (stale) { stamp(); this.queue = 1 } }
    else {
      // The map keeps the exposure it was first drawn with, so that old and new faces fit together.
      const q = this.queue++, U = this.uniforms, list = [U.uSkyGain, U.uHazeSun, U.uHazeAmb, U.uTownAir, U.uGround, U.uCloudSun, U.uCloudSky, U.uCloudTown, U.uCirrusSun]
      const mul = (f: number) => { for (const x of list) if (typeof x.value === 'number') x.value *= f; else x.value.multiplyScalar(f) }
      if (q <= 6) { mul(gain); P.face(q - 1); mul(1 / gain) }
      else if (q === 7) { const p = D.pre, n = this.turn; P.project(false, sh => take(sh, p, n)) }
      else { P.refine(q - 8); if (q === 13) this.queue = 0 }
    }
    this.r.setRenderTarget(old)
  }
}
