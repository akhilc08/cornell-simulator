// One frame: scene in linear HDR with depth, then air, then exposure and film.
import * as THREE from 'three'
import type { Globals } from './types'
import type { Sky } from './sky'
import { AIR_GLSL } from './sky-air'
import { CamUniforms, DEPTH_GLSL, Pass, rt } from './post/fullscreen'
import { SHARPEN } from './antialias'
import { FILM_GLSL } from './post/film'
import { MIST_GLSL, Mist } from './post/mist'
import { Bloom } from './post/bloom'
import { Steady } from './post/steady'
import { FOG_GLOW_GLSL, FOG_GLOW_UNIFORMS, updateFogGlow } from './fog-glow'
import { AO_GLSL, ContactShade } from './post/ao'
import { LensBlur } from './post/lens'
import { FALL_GLSL } from './weather-fall'
import { Meter } from './exposure'
import type { LiteTerrain } from './ground'
import { Antialias } from './antialias'

export interface Lens { focalLength: number; aperture: number; focus: number }

export class Pipeline {
  target: THREE.WebGLRenderTarget
  /** Depth of field for stills. */
  lens: Lens | null = null
  /** Photographer's correction in stops. */
  bias = 0
  exposure = 1
  cam: CamUniforms
  /** Gathers the frames into one picture; the scene itself may be drawn smaller (shadows job). */
  aa: Antialias
  private size = [4, 4]
  private aaVersion = 0
  private air?: Pass
  private airRT = rt(4, 4)
  private film: Pass
  private filmed: Pass
  mist: Mist
  bloom: Bloom
  contact: ContactShade
  private blur: LensBlur
  meter: Meter
  steady: Steady
  /** Uniforms of the sun's shadow map, when there is one: light shafts in the mist. */
  shadow: Record<string, THREE.IUniform> | null = null
  terrain: LiteTerrain | null = null
  /** core/still.ts lays what is left of a settled picture over the live one while the world wakes. */
  after: ((hdr: THREE.WebGLRenderTarget) => THREE.WebGLRenderTarget) | null = null
  /** False while `after` would hand the picture back untouched: then it need not be finished for it. */
  afterOn: () => boolean = () => true
  private fresh = 3
  /** The loading picture still lies over it: measured anew in every frame, so that the light has settled when it lifts. */
  settling = false
  private depthTex = new THREE.DepthTexture(4, 4, THREE.FloatType)

  constructor(private renderer: THREE.WebGLRenderer, private globals: Globals) {
    this.cam = new CamUniforms(renderer.capabilities.reversedDepthBuffer); this.aa = new Antialias(renderer.capabilities.reversedDepthBuffer)
    this.target = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: this.aa.samples, depthTexture: this.depthTex, depthBuffer: true })
    this.bloom = new Bloom(renderer); this.meter = new Meter(renderer); this.steady = new Steady(renderer)
    this.contact = new ContactShade(renderer, this.cam, this.depthTex)
    this.blur = new LensBlur(renderer, this.cam, this.depthTex)
    this.mist = new Mist(renderer, this.cam, this.depthTex)
    this.film = new Pass('film', `#include <common>\n${FILM_GLSL}\nvarying vec2 vUv; uniform sampler2D tColor, tBloom; uniform sampler2D tSteady; uniform float uExposure, uTime, uBloom; uniform vec2 uSize;
      void main(){ vec3 c = mix(texture2D(tColor, vUv).rgb, texture2D(tBloom, vUv).rgb, uBloom); gl_FragColor = vec4(film(c * uExposure * exp2(texelFetch(tSteady, ivec2(0), 0).g) * localGain(vUv, c), vUv, uSize, uTime), 1.); }`,
      { tColor: { value: this.airRT.texture }, tBloom: { value: null }, tLocal: { value: null }, tSteady: { value: null }, uLift: { value: 0.3 }, uBloom: { value: 0.035 }, uExposure: { value: 1 }, uSize: { value: new THREE.Vector2() }, uTime: globals.uTime, uWhite: { value: new THREE.Vector3(1, 1, 1) } })
    // The same with the gathered frames sharpened right here: one full-size picture less to write and to read back.
    this.filmed = new Pass('film-sharp', `#include <common>\n${SHARPEN}\n${FILM_GLSL}\nvarying vec2 vUv; uniform sampler2D tBloom; uniform sampler2D tSteady; uniform float uExposure, uTime, uBloom; uniform vec2 uSize;
      void main(){ vec3 c = mix(sharpened(), texture2D(tBloom, vUv).rgb, uBloom); gl_FragColor = vec4(film(c * uExposure * exp2(texelFetch(tSteady, ivec2(0), 0).g) * localGain(vUv, c), vUv, uSize, uTime), 1.); }`, { ...this.film.u, tHist: { value: null }, tDist: { value: null }, uCrisp: this.aa.crisp, uReach: this.aa.reach })
  }

  /** The scene's depth after the last frame: float, one sample. */
  get depth(): THREE.DepthTexture { return this.depthTex }

  setSize(W: number, H: number): void {
    this.size = [W, H]; const { w, h, samples } = this.aa.setSize(W, H); this.aaVersion = this.aa.version; if (this.target.samples !== samples) { this.target.samples = samples; this.target.dispose() }
    this.target.setSize(w, h); this.airRT.setSize(w, h); this.mist.setSize(w, h); this.bloom.setSize(W, H); this.contact.setSize(w, h); this.blur.setSize(W, H); this.film.u.uSize.value.set(W, H) }

  /** Builds the mist's shaders before there is any mist. */
  warm(sky: Sky): void {
    const m = this.mist, was = m.amount, old = this.renderer.getRenderTarget(); if (!m.ready && this.terrain?.ready) m.setTerrain(this.terrain); m.amount = 1
    try { m.render(sky.uniforms, this.shadow, 0, this.globals.uWind.value) } finally { m.amount = was; m.reset(); this.renderer.setRenderTarget(old) }
  }

  render(scene: THREE.Scene, camera: THREE.PerspectiveCamera, sky: Sky, dt = 0): void {
    const r = this.renderer
    this.air ??= new Pass('air', `#include <common>\n${DEPTH_GLSL}\n${AIR_GLSL}\n${MIST_GLSL}\n${AO_GLSL}\n${FALL_GLSL}\n${FOG_GLOW_GLSL}\nvarying vec2 vUv; uniform float uShow; uniform sampler2D tColor; uniform highp sampler2D tDepth;
      void main(){ vec4 t = texture2D(tColor, vUv); float told = t.a, moves = floor(max(t.a, 0.) * .5); t.a = moves > 13.5 ? .4 : t.a - 2. * moves; /* from 28 on: where this point was, see motion.ts */ vec3 c = vec3(t.r > 0. ? t.r : 0., t.g > 0. ? t.g : 0., t.b > 0. ? t.b : 0.); // also drops NaN, which would otherwise bloom
        float d = texture2D(tDepth, vUv).r;
        if (!isSky(d)) { // alpha: how much of this light is ambient, the only part that things close by can take away. 1 means nobody said.
          float o = contact(vUv, viewDist(d)); c *= mix(1., o, t.a > .998 ? .6 : t.a); if (uShow > 0.) c = vec3(o * .7); vec3 p = uCamPos + worldRay(vUv) * viewDist(d), T, s = airTo(uCamPos, p, T); c = c * T + s; }
        vec4 m = mistOver(vUv, viewDist(d)); c = c * m.a + m.rgb; vec3 w = worldRay(vUv); float l = length(w); c += fogGlow(uCamPos, w / l, viewDist(d) * l); gl_FragColor = vec4(fallOver(c, w / l, viewDist(d) * l), moves > 13.5 ? told : moves / 7.); }`, { uFalling: { value: new THREE.Vector2() }, uFallLight: { value: new THREE.Color() }, uFallTime: this.globals.uTime, uFallWind: { value: new THREE.Vector2() }, tMist: { value: null }, tMistZ: { value: this.mist.depth.texture }, uMistOn: { value: 0 }, tAO: { value: this.contact.texture }, uAO: { value: 1 }, uShow: { value: new URLSearchParams(location.search).get('post') === 'ao' ? 1 : 0 }, tColor: { value: this.target.texture }, tDepth: { value: this.depthTex }, ...this.cam.u, ...sky.uniforms, ...FOG_GLOW_UNIFORMS })
    updateFogGlow(camera.position, sky.uniforms.uHaze.value, sky.mist)
    if (this.aa.version !== this.aaVersion) this.setSize(this.size[0], this.size[1])
    this.aa.begin(camera); this.cam.update(camera)
    r.setRenderTarget(this.target); r.clear(); r.render(scene, camera)
    if (this.contact.strength > 0) this.contact.render(); this.air.u.uAO.value = this.contact.strength
    const m = this.mist; m.amount = sky.mist; if (!m.ready && this.terrain?.ready) m.setTerrain(this.terrain)
    m.uniforms.uMist.value.set(0.0085 * sky.mist, 9 + 5 * sky.mist, 1.5, 0.85); m.uniforms.tShape.value = sky.clouds.shape; if (sky.jumped) m.reset()
    m.render(sky.uniforms, this.shadow, dt, this.globals.uWind.value)
    this.air.u.uMistOn.value = m.amount > 0.002 && m.ready ? 1 : 0; this.air.u.tMist.value = m.texture
    const a = this.air.u, g = this.globals; a.uFalling.value.set(sky.look.rain, sky.look.snow); a.uFallLight.value.copy(g.uSkyE.value).multiplyScalar((sky.look.snow > sky.look.rain ? 0.36 : 0.4) * (1 - 0.75 * Math.min(1, sky.around))); a.uFallWind.value.set(g.uWind.value.x, g.uWind.value.z)
    this.air.render(r, this.airRT)
    this.aa.end(camera); if (sky.jumped) this.aa.reset()
    const short = this.aa.mode === 'temporal' && !this.lens && (!this.after || !this.afterOn())      // nobody needs the finished picture but the screen
    const full = this.aa.resolve(r, { color: this.airRT, depth: this.depthTex, camera, exposure: sky.pre, level: sky.level, glide: sky.gliding }, !short)
    const seen = this.lens ? this.blur.render(full, this.lens) : full, lit = short ? this.aa.gathered : this.after ? this.after(seen) : seen
    this.bloom.render(lit, 1, short); this.film.u.tColor.value = lit.texture; this.film.u.tBloom.value = this.bloom.texture; this.film.u.tLocal.value = this.bloom.around; this.film.u.uLift.value = 0.3 - 0.2 * this.globals.uNight.value
    // A jump is metered at once, and so is every frame of a still (dt 0).
    this.fresh = sky.jumped ? 3 : this.fresh - 1; this.meter.update(this.bloom.small, dt, this.fresh > 0 || dt === 0 || this.settling, this.globals.uSnow.value * (1 - this.globals.uNight.value), sky.white, g.uSkyE.value, sky.hurry > 0); this.exposure = this.meter.value
    this.film.u.uExposure.value = this.exposure * 2 ** this.bias; this.steady.update(this.bloom.fine.texture, this.bloom.around, this.film.u.uLift.value, sky.white, this.film.u.uExposure.value, sky.gliding, sky.hold, dt, (sky.jumped && !sky.gliding) || dt === 0); this.film.u.tSteady.value = this.steady.texture; this.film.u.uBloom.value = 0.03 + 0.03 * this.globals.uNight.value; this.film.u.uWhite.value.copy(sky.white)
    if (short) { this.filmed.u.tHist.value = lit.textures[0]; this.filmed.u.tDist.value = lit.textures[1]; this.filmed.render(r, null) } else this.film.render(r, null)
  }
}
