// Clouds. A volume of low cloud (cumulus to stratus) and a sheet of cirrus.
//
// The volume is marched into a map of the whole upper sky, not into the screen: 1/64 of it per frame, all with one time stamp, then cross-faded with
// the map before. Looking around costs nothing and cannot smear, and reflections, skylight and the lake read the same map.
// The map holds light terms, not colours, so sunset colours change at once and night needs no other precision:
//   r  light from the sun per unit of irradiance    g  light from the sky, same    b  1 - transmittance        (11, 11 and 10 bit floats)
// Between redraws the lookup follows the wind and the camera (dome lookup), so motion is continuous.
//
// Method after Schneider, Hillaire and Wrenninge; layer shaping after @takram/three-clouds (MIT).
import * as THREE from 'three'
import { Pass, SMALL, rt } from './post/fullscreen'

const NOISE = /* glsl */`
uint uh(uvec3 v) { v = v * 1664525u + 1013904223u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; v ^= v >> 16u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; return v.x ^ v.z; }
vec3 h3(ivec3 p, int n, int s) { uvec3 q = uvec3((p % n + n) % n) + uint(s) * 71u; uint a = uh(q), b = uh(q + 19u), c = uh(q + 47u); return vec3(a, b, c) / 4294967295.; }
float worley(vec3 p, int n, int s) { p *= float(n); ivec3 i = ivec3(floor(p)); vec3 f = fract(p); float m = 9.;
  for (int z = -1; z < 2; z++) for (int y = -1; y < 2; y++) for (int x = -1; x < 2; x++) { ivec3 o = ivec3(x, y, z); vec3 r = vec3(o) + h3(i + o, n, s) - f; m = min(m, dot(r, r)); } return 1. - clamp(sqrt(m), 0., 1.); }
float gnoise(vec3 p, int n, int s) { p *= float(n); ivec3 i = ivec3(floor(p)); vec3 f = fract(p), u = f*f*f*(f*(f*6.-15.)+10.); float v[8];
  for (int k = 0; k < 8; k++) { ivec3 o = ivec3(k & 1, (k >> 1) & 1, k >> 2); v[k] = dot(h3(i + o, n, s) * 2. - 1., f - vec3(o)); }
  return mix(mix(mix(v[0], v[1], u.x), mix(v[2], v[3], u.x), u.y), mix(mix(v[4], v[5], u.x), mix(v[6], v[7], u.x), u.y), u.z); }
float hash2(ivec2 p, ivec2 n, int s) { return h3(ivec3((p % n + n) % n, 7), 100000, s).x; }
/** Stretched value noise that still repeats: n cells across and up. */
float fibre(vec2 p, ivec2 n, int s) { p *= vec2(n); ivec2 i = ivec2(floor(p)); vec2 f = fract(p); f = f*f*f*(f*(f*6.-15.)+10.); return mix(mix(hash2(i, n, s), hash2(i + ivec2(1, 0), n, s), f.x), mix(hash2(i + ivec2(0, 1), n, s), hash2(i + ivec2(1, 1), n, s), f.x), f.y); }
float wfbm(vec3 p, int n, int s) { return worley(p, n, s) * .625 + worley(p, n * 2, s + 1) * .25 + worley(p, n * 4, s + 2) * .125; }
float gfbm(vec3 p, int n, int o, int s) { float a = 1., t = 0., k = 0.; for (int i = 0; i < o; i++) { t += a * gnoise(p, n, s + i); k += a; a *= .5; n *= 2; } return t / k; }
float rm(float x, float a, float b, float c, float d) { return c + (clamp(x, min(a, b), max(a, b)) - a) / (b - a) * (d - c); }
`

/** The density of low cloud at a place. Shared by the dome and the shadow map. */
const DENSITY = /* glsl */`
precision highp sampler3D;
uniform sampler2D tWeather; uniform sampler3D tShape, tDetail;
uniform vec4 uCl;      // base (m above sea), thickness, cover 0..1, extinction per metre
uniform vec4 uCl2;     // stratus 0..1 (0 heaps, 1 a sheet), detail strength, size of a weather tile (m), softness of the edge
uniform vec4 uClMove;  // xz: drift so far (m), y: slow change inside the clouds (m), w: how much thinner the cover is near the hole
uniform vec4 uClHole;  // xy: centre of the clearing over the campus (m), z: radius
const float ER = 6360000.;
float sat(float x) { return clamp(x, 0., 1.); }
float remap01(float x, float a, float b) { return clamp((x - a) / (b - a), 0., 1.); }
float altitude(vec3 p) { return p.y + dot(p.xz, p.xz) / (2. * ER); }
/** Cover left of the noise at a height: x density before detail, y height in the layer. */
float cloudCover(vec3 p, float h) {
  vec2 q = p.xz - uClMove.xz; vec4 w = textureLod(tWeather, q / uCl2.z, 0.);
  float cover = uCl.z; vec2 k = (p.xz - uClHole.xy) / uClHole.z; cover -= uClMove.w * exp(-dot(k, k));
  float field = mix(w.r, w.g, uCl2.x), tall = mix(.45 + .55 * w.b, 1., uCl2.x);
  float hh = h / tall;                                              // small clouds are lower
  float round_ = mix(1. - pow(max(hh * 2. - .28, 0.) * .58, 2.2), 1. - pow(hh, 6.), uCl2.x) * smoothstep(0., mix(.05, .12, uCl2.x), h);
  return hh >= 1. ? 0. : remap01(field, 1. - cover * max(round_, 0.), 1. - cover * max(round_, 0.) + uCl2.w);
}
float cloudDensity(vec3 p, float h, float lod, bool fine) {
  float d = cloudCover(p, h); if (d <= 0.) return 0.;
  vec3 q = p - uClMove.xyz; q.xz += q.y * vec2(.22, .08);             // leaning with the wind
  float s = textureLod(tShape, q * vec3(1., 1.3, 1.) / 3300., lod).r, m = textureLod(tShape, q.zxy * vec3(1., 1., 1.2) / 1130. + .31, lod).r;
  s = s * .68 + m * .32;
  d = remap01(d, (1. - s) * mix(1.12, .8, uCl2.x), 1.); if (d <= 0.) return 0.;
  if (fine) {
    vec3 r = q + (vec3(m, s, 1. - m) - .5) * 90.;                     // curl the small stuff
    float n = textureLod(tDetail, r / 410., lod).r * .62 + textureLod(tDetail, r.yzx / 137. + .5, lod).r * .38;
    n = mix(n * n * 1.1, 1. - n, remap01(h, .08, .3));                // whips below, billows above
    d = remap01(d, n * uCl2.y * .5, 1. - .35 * uCl2.y); }
  return sat(d) * mix(.5 + .8 * h, .9, uCl2.x);
}
/** Entry and exit of a shell around the earth, for a ray that starts below it. */
float shell(float y0, float dy, float H) { float a = (1. - dy * dy) / (2. * ER), c = max(H - y0, 0.); return 2. * c / max(dy + sqrt(max(dy * dy + 4. * a * c, 0.)), 1e-5); }
`

/** Map of the upper half of the sky onto a square, denser towards the horizon. */
export const DOME_GLSL = /* glsl */`
#ifndef FA_DOME
#define FA_DOME
vec2 domeUV(vec3 d) { float e = asin(clamp(d.y, 0., 1.)) * .63661977, r = 1. - (1.35 * e - .35 * e * e); vec2 h = d.xz / max(max(abs(d.x), abs(d.z)), 1e-6); return h * r * .5 + .5; }
vec3 domeDir(vec2 uv) { vec2 p = uv * 2. - 1.; float r = max(abs(p.x), abs(p.y)), e = (1.35 - sqrt(max(1.8225 - 1.4 * (1. - r), 0.))) / .7 * 1.5707963; vec2 h = r > 1e-6 ? normalize(p) : vec2(1., 0.); return vec3(h.x * cos(e), sin(e), h.y * cos(e)); }
#endif
`

/** For the sky, the probe and reflections. */
export const CLOUD_GLSL = /* glsl */`
${DOME_GLSL}
#ifndef FA_CLOUDS
#define FA_CLOUDS
uniform sampler2D tDomeA, tDomeB, tCirrus;
uniform vec4 uDomeA, uDomeB;    // xyz: shift from now to the time and place the map was drawn from (m), w: height of the cloud body above the eye
uniform float uDomeMix;         // from A to B
uniform float uCloudsOn;
uniform vec3 uCloudSun, uCloudSky, uCloudTown; // irradiance at cloud height, and the glow of the town from below
uniform vec4 uCirrus;           // amount, drift x and z (m), height above the eye
uniform vec3 uCirrusSun;
vec3 domeTap(sampler2D t, vec2 uv) {
#ifdef FA_COARSE
  return textureLod(t, uv, 0.).rgb;
#else
  vec2 n = vec2(textureSize(t, 0)), x = uv * n - .5, f = fract(x), i = x - f, f2 = f * f, f3 = f2 * f, w0 = (1. - f) * (1. - f) * (1. - f) / 6., w1 = (4. - 6. * f2 + 3. * f3) / 6., w3 = f3 / 6., w2 = 1. - w0 - w1 - w3;
  vec2 g0 = w0 + w1, g1 = w2 + w3, a = (i - .5 + w1 / g0) / n, b = (i + 1.5 + w3 / g1) / n;
  return (textureLod(t, a, 0.).rgb * g0.x + textureLod(t, vec2(b.x, a.y), 0.).rgb * g1.x) * g0.y + (textureLod(t, vec2(a.x, b.y), 0.).rgb * g0.x + textureLod(t, b, 0.).rgb * g1.x) * g1.y;
#endif
}
vec3 domeShift(vec3 d, vec4 s) { float D = s.w / max(d.y, .035); return normalize(d * D + s.xyz); }
/** r sun term, g sky term, b transmittance, a distance in metres. */
vec4 cloudsAt(vec3 d) {
  vec2 u = domeUV(domeShift(d, uDomeA)), v = domeUV(domeShift(d, uDomeB)); vec3 c = mix(domeTap(tDomeA, u), domeTap(tDomeB, v), uDomeMix);
  float H = uDomeB.w; return vec4(c.rg, 1. - c.b, 2. * H / (d.y + sqrt(d.y * d.y + 2. * H / 6360000.)));
}
/** Cirrus: x light per unit of irradiance, y transmittance. */
vec2 cirrusAt(vec3 d, float mu) {
  if (uCirrus.x <= 0. || d.y < .01) return vec2(0., 1.);
  float D = 2. * uCirrus.w / (d.y + sqrt(d.y * d.y + 2. * uCirrus.w / 6360000.)); vec2 p = d.xz * D - uCirrus.yz;
  p = vec2(p.x * .94 + p.y * .34, p.y * .94 - p.x * .34);            // along the wind
  vec4 A = texture(tCirrus, p / 52000.), B = texture(tCirrus, p / 13500. + .37); float f = texture(tCirrus, p / 4100. + .7).g;
  float n = smoothstep(1. - uCirrus.x, 1.42 - uCirrus.x * .5, A.r * .82 + B.g * .26) * (.35 + .5 * B.g + .55 * f * B.g + .25 * B.b);
  float t = .8 * n * min(1.7, .5 / (d.y + .16)); float T = exp(-t);
  float ph = .75 * (.36 / pow(1.64 - 1.6 * mu, 1.5)) + .35; // strong forward lobe of ice
  return vec2((1. - T) * ph * .07957747 * 1.7, T);
}
#endif
`

const MARCH = /* glsl */`
uniform vec3 uKey, uO; uniform float uJit, uSteps; uniform vec2 uTopFade;
float hg(float mu, float g) { float k = 1. + g * g - 2. * g * mu; return (1. - g * g) / (12.56637 * k * sqrt(k)); }
float ph(float mu, float c) { return mix(hg(mu, .82 * c), hg(mu, -.22 * c), .28); }
float ign(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
float opticalToSun(vec3 p, float lod, float j) {
  float s = 26., t = s * j, o = 0.;
  for (int i = 0; i < 7; i++) { vec3 q = p + uKey * t; float h = (altitude(q) - uCl.x) / uCl.y; if (h > 1. || h < 0.) break; o += cloudDensity(q, h, lod, i < 3) * s; t += s; s *= 1.85; }
  return o * uCl.w;
}
vec3 marchClouds(vec3 o, vec3 d, vec2 px) {
  float t0 = shell(o.y, d.y, uCl.x), t1 = min(shell(o.y, d.y, uCl.x + uCl.y), 110000.); if (t0 > 105000.) return vec3(0.);
  float mu = dot(d, uKey), ds = (t1 - t0) / uSteps, fine = ds * .38, j = fract(ign(px) + uJit), t = t0 + ds * j, T = 1., sun = 0., sky = 0.;
  float lod = clamp(log2(t0 / 9000.), 0., 3.); bool in_ = false; int miss = 0;
  for (int i = 0; i < 200; i++) {
    if (t > t1 || T < .012) break;
    vec3 p = o + d * t; float h = clamp((altitude(p) - uCl.x) / uCl.y, 0., 1.);
    float den = cloudDensity(p, h, lod, true);
    if (den <= .002) { t += in_ ? fine * 1.5 : ds; if (++miss > 5) in_ = false; continue; }
    miss = 0; if (!in_ && t > t0 + ds) { in_ = true; t -= ds * (1. - .38 * j); continue; }   // just hit one: go back and look closer
    in_ = true;
    float e = den * uCl.w, od = opticalToSun(p, lod, fract(j + float(i) * .618)), a = 1., b = 1., g = 1., s = 0.;
    for (int k = 0; k < 7; k++) { s += a * exp(-od * b) * ph(mu, g); a *= .68; b *= .48; g *= .55; }
    // Light that has wandered down through the cloud: what keeps the underside of a grey sky from being black.
    float above = (1. - h) * uCl.y * uCl.w * den * mix(.5, .6, uCl2.x); s += .3183 * .5 * max(uKey.y, .06) / (1. + .2 * (above + od));
    float sk = mix(.3, 1., sat(h * 1.15)) * mix(1., .5, sat(den * 1.5));
    float st = exp(-e * fine), w = T * (1. - st); sun += s * w; sky += sk * .3183 * w; T *= st;
    t += fine;
  }
  T = remap01(T, .012, 1.); return vec3(sun, sky, 1. - T) * (1. - smoothstep(70000., 105000., t0));
}
`

export interface CloudLook {
  /** Height of the base above sea level and thickness, metres. */ base: number; thick: number
  /** 0 none .. 1 closed, more than 1 without a gap. */ cover: number
  /** Extinction per metre. */ density: number
  /** 0 heaps .. 1 a sheet. */ stratus: number
  detail: number; soft: number
  /** 0 none .. 1 most of the sky. */ cirrus: number
}

const DRIFT = 9 // metres per second at strength 1

export class Clouds {
  look: CloudLook = { base: 1500, thick: 1150, cover: 0.5, density: 0.035, stratus: 0, detail: 0.7, soft: 0.22, cirrus: 0.45 }
  uniforms: Record<string, THREE.IUniform>
  /** For ctx.shade(): share of sunlight that passes the clouds. */
  shadow = { tCloudShadow: { value: null as THREE.Texture | null }, uCloudShadow: { value: new THREE.Vector4(0, 0, 1 / 32000, 0) }, uCloudSlant: { value: new THREE.Vector3(0, 250, 0) } }
  /** Billowy noise, 128 cubed, repeating. */
  get shape(): THREE.Texture { return this.vol.tShape.value }
  /** Full maps finished since the last jump. */
  fresh = 0
  time = 0
  private maps: { t: THREE.WebGLRenderTarget; o: THREE.Vector3; at: number; h: number }[] = []
  private shadowRT = rt(512, 512, { format: THREE.RedFormat, type: THREE.HalfFloatType })
  private shadowAt = -1e9
  private march: Pass
  private shade: Pass
  private tile = 0
  private readonly tiles: number
  private vol: Record<string, THREE.IUniform>
  private wind = new THREE.Vector2(0.94, 0.33)
  private drift = new THREE.Vector2()
  private on = false

  constructor(private r: THREE.WebGLRenderer, public size = 2048, grid = 8) {
    this.tiles = grid * grid
    const o = { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping } as const
    // Noise is made on the graphics card at start: nothing to download.
    const vol = (n: number, body: string) => {
      const t = new THREE.WebGL3DRenderTarget(n, n, n, { format: THREE.RedFormat, type: THREE.UnsignedByteType, depthBuffer: false, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping })
      t.texture.wrapR = THREE.RepeatWrapping
      const p = new Pass('cloud-noise', `${NOISE}\nvarying vec2 vUv; uniform float uZ; void main(){ vec3 p = vec3(vUv, uZ); float v; ${body} gl_FragColor = vec4(v); }`, { uZ: { value: 0 } })
      for (let i = 0; i < n; i++) { p.u.uZ.value = (i + 0.5) / n; t.texture.generateMipmaps = i === n - 1; p.render(r, t, i) }
      return t.texture
    }
    const flat = (n: number, body: string) => { const t = rt(n, n, { ...o, type: THREE.UnsignedByteType, minFilter: THREE.LinearMipmapLinearFilter, generateMipmaps: true }); t.texture.anisotropy = 4; new Pass('cloud-map', `${NOISE}\nvarying vec2 vUv; void main(){ vec3 p = vec3(vUv, .5); vec4 v; ${body} gl_FragColor = v; }`, {}).render(r, t); return t.texture }
    const shape = vol(128, `float g = gfbm(p, 4, 5, 3) * 1.1 + .5, w = wfbm(p, 4, 11); v = rm(g, 0., 1., w * .75, 1.); v = clamp(rm(v, .32, 1., 0., 1.), 0., 1.) * .62 + .38 * clamp(wfbm(p, 8, 23) * 1.25 - .1, 0., 1.);`)
    const detail = vol(32, `v = worley(p, 2, 5) * .5 + worley(p, 4, 6) * .3 + worley(p, 8, 7) * .2; v = clamp(v * 1.35 - .12, 0., 1.);`)
    const weather = flat(512, `
      float big = gfbm(p, 3, 4, 41) * 1.3 + .5, cells = worley(p, 16, 42) * .62 + worley(p, 34, 43) * .38, mid = gfbm(p, 9, 5, 44) * 1.2 + .5;
      v.r = clamp(rm(cells, .22, .95, 0., 1.) * .62 + mid * .4 + (big - .5) * .55 - .04, 0., 1.);
      v.g = clamp(gfbm(p, 10, 6, 45) * 1.5 + .6 + (worley(p, 26, 46) - .5) * .5 + gfbm(p, 3, 2, 48) * .5, 0., 1.);
      v.b = clamp(gfbm(p, 11, 4, 47) * 1.5 + .45, 0., 1.); v.a = 1.;`)
    // Cirrus: fibres combed by the wind along x, some hooked, in patches with clear sky between.
    const cirrus = flat(1024, `
      vec2 q = p.xy; float bend = gfbm(vec3(q, .2), 2, 2, 61), bend2 = gfbm(vec3(q, .7), 3, 2, 62);
      vec2 r = q + vec2(bend2 * .06, bend * .12); float n = 0., a = 1., k = 0.; int mx = 2, my = 6;
      for (int i = 0; i < 6; i++) { n += a * fibre(r, ivec2(mx, my), 70 + i); k += a; a *= .66; mx = mx * 3 / 2 + 1; my *= 2; }
      n /= k; float big = gfbm(vec3(q.x, q.y * 2., .1), 2, 4, 64) * 1.7 + .5;
      v.r = clamp(rm(n, .28, .75, 0., 1.) * .45 + big * .6, 0., 1.);
      float f = 0.; a = 1.; k = 0.; r = q + vec2(bend * .05, bend2 * .07); mx = 3; my = 11; for (int i = 0; i < 5; i++) { f += a * fibre(r, ivec2(mx, my), 80 + i); k += a; a *= .72; mx = mx * 3 / 2 + 1; my *= 2; }
      v.g = clamp(rm(f / k, .27, .76, 0., 1.), 0., 1.); v.b = clamp(gfbm(vec3(q, .6), 7, 5, 99) * 1.6 + .5, 0., 1.); v.a = 1.;`)
    this.vol = {
      tWeather: { value: weather }, tShape: { value: shape }, tDetail: { value: detail }, uCl: { value: new THREE.Vector4() }, uCl2: { value: new THREE.Vector4() }, uClMove: { value: new THREE.Vector4() }, uClHole: { value: new THREE.Vector4(0, 0, 3000, 0) },
      uKey: { value: new THREE.Vector3(0, 1, 0) }, uO: { value: new THREE.Vector3() }, uJit: { value: 0 }, uSteps: { value: 72 },
    }
    this.march = new Pass('cloud-dome', `${DENSITY}\n${DOME_GLSL}\n${MARCH}\nvarying vec2 vUv; void main(){ gl_FragColor = vec4(marchClouds(uO, domeDir(vUv), gl_FragCoord.xy), 1.); }`, this.vol)
    this.shade = new Pass('cloud-shadow', `${DENSITY}\nuniform vec3 uKey, uPlane; varying vec2 vUv; void main(){ vec3 o = vec3(uPlane.x + (vUv.x - .5) / uPlane.z, 250., uPlane.y + (vUv.y - .5) / uPlane.z);
      vec3 k = normalize(vec3(uKey.x, max(uKey.y, .03), uKey.z)); float t0 = shell(o.y, k.y, uCl.x), t1 = shell(o.y, k.y, uCl.x + uCl.y), ds = (t1 - t0) / 20., od = 0.;
      for (int i = 0; i < 20; i++) { vec3 p = o + k * (t0 + ds * (float(i) + .5)); float h = clamp((altitude(p) - uCl.x) / uCl.y, 0., 1.); od += cloudDensity(p, h, 1., false); }
      od *= ds * uCl.w; gl_FragColor = vec4(exp(-od * .75) + .0); }`, { ...this.vol, uPlane: { value: new THREE.Vector3() } })
    for (let i = 0; i < 3; i++) this.maps.push({ t: rt(size, size, SMALL), o: new THREE.Vector3(), at: 0, h: 1500 })
    this.shadow.tCloudShadow.value = this.shadowRT.texture
    this.uniforms = {
      tDomeA: { value: this.maps[0].t.texture }, tDomeB: { value: this.maps[1].t.texture }, tCirrus: { value: cirrus }, uDomeA: { value: new THREE.Vector4(0, 0, 0, 1500) }, uDomeB: { value: new THREE.Vector4(0, 0, 0, 1500) }, uDomeMix: { value: 0 },
      uCloudsOn: { value: 0 }, uCloudSun: { value: new THREE.Color() }, uCloudSky: { value: new THREE.Color() }, uCloudTown: { value: new THREE.Color() }, uCirrus: { value: new THREE.Vector4(0, 0, 0, 8500) }, uCirrusSun: { value: new THREE.Color() },
    }
  }

  private params(eye: THREE.Vector3, key: THREE.Vector3): void {
    const l = this.look, v = this.vol
    v.uCl.value.set(l.base, l.thick, l.cover, l.density); v.uCl2.value.set(l.stratus, l.detail, 46000, l.soft)
    v.uClMove.value.set(this.drift.x, this.time * 0.6, this.drift.y, 0.22 * (1 - l.stratus) * THREE.MathUtils.smoothstep(l.cover, 0.1, 0.4))
    const k = (l.base + 300 - 250) / Math.max(key.y, 0.12); v.uClHole.value.set(key.x * k, key.z * k, 2600, 0)
    v.uKey.value.copy(key); v.uO.value.copy(eye)
  }

  /** Draws part i of n of a map. */
  private draw(m: number, i: number, n: number): void {
    const t = this.maps[m].t, g = Math.sqrt(n), s = this.size / g
    t.scissorTest = n > 1; t.scissor.set((i % g) * s, Math.floor(i / g) * s, s, s); t.viewport.set(0, 0, this.size, this.size)
    this.march.render(this.r, t); t.scissorTest = false
  }

  /** `now`: everything at once (the hour or the weather jumped, or a still is being taken). */
  update(dt: number, eye: THREE.Vector3, key: THREE.Vector3, wind: THREE.Vector3, now: boolean, rush = 1): void {
    const M = this.maps, u = this.uniforms; this.time += dt
    const w = this.wind.set(wind.x, wind.z).multiplyScalar(DRIFT); this.drift.addScaledVector(w, dt)
    this.on = this.look.cover > 0.02
    const stamp = (m: typeof M[0]) => { m.o.copy(eye); m.at = this.time; m.h = Math.max(this.look.base + 250 - eye.y, 200) }
    if (now) {
      const auto = this.r.autoClear; this.r.autoClear = false; this.params(eye, key); this.vol.uJit.value = 0; stamp(M[0]); this.draw(0, 0, 1); [M[0], M[1]] = [M[1], M[0]]
      stamp(M[0]); this.vol.uJit.value = 0.5; this.draw(0, 0, 1); this.tile = 0; this.fresh++; this.r.autoClear = auto
    } else {
      const auto = this.r.autoClear; this.r.autoClear = false
      for (let n = 0; n < rush; n++) {
        if (this.tile === 0) { this.params(eye, key); stamp(M[2]); this.vol.uJit.value = (this.vol.uJit.value + 0.618) % 1 }
        this.draw(2, this.tile, this.tiles)
        if (++this.tile === this.tiles) { this.tile = 0; const a = M.shift()!; M.push(a); this.fresh++ }
      }
      this.r.autoClear = auto
    }
    const put = (q: THREE.Vector4, m: typeof M[0]) => q.set(eye.x - m.o.x - w.x * (this.time - m.at), eye.y - m.o.y, eye.z - m.o.z - w.y * (this.time - m.at), m.h)
    u.tDomeA.value = M[0].t.texture; u.tDomeB.value = M[1].t.texture; put(u.uDomeA.value, M[0]); put(u.uDomeB.value, M[1]); u.uDomeMix.value = now ? 0.5 : this.tile / this.tiles
    u.uCloudsOn.value = this.on ? 1 : 0; u.uCirrus.value.set(this.look.cirrus, this.drift.x * 2.2, this.drift.y * 2.2, 8800 - eye.y)
    if (now || this.time - this.shadowAt > 1.5) this.drawShadow(eye, key)
    const s = this.shadow.uCloudShadow.value; s.w = this.time - this.shadowAt; this.shadow.uCloudSlant.value.set(key.x / Math.max(key.y, 0.03), 250, key.z / Math.max(key.y, 0.03))
    s.x = this.plane.x + w.x * s.w; s.y = this.plane.y + w.y * s.w; s.w = this.open
  }
  private plane = new THREE.Vector2()
  /** 0..1: how far the shadows of single clouds are left out. While one weather turns into another their map lags behind and jumps, and the weather dims the sun by itself. */
  open = 0
  /** Draw the shadow map anew in the next frame. */
  renew(): void { this.shadowAt = -1e9 }
  private drawShadow(eye: THREE.Vector3, key: THREE.Vector3): void {
    if (this.tile !== 0 && this.fresh === 0) return
    const v = this.vol, keep = [v.uCl.value.clone(), v.uCl2.value.clone(), v.uClMove.value.clone(), v.uClHole.value.clone(), v.uKey.value.clone(), v.uO.value.clone()]
    this.params(eye, key); this.shadowAt = this.time; this.plane.set(Math.round(eye.x / 500) * 500, Math.round(eye.z / 500) * 500); this.shade.u.uPlane.value.set(this.plane.x, this.plane.y, this.shadow.uCloudShadow.value.z)
    this.shade.render(this.r, this.shadowRT)
    ;[v.uCl, v.uCl2, v.uClMove, v.uClHole, v.uKey, v.uO].forEach((q, i) => (q.value as any).copy(keep[i]))
  }
}

/** Share of sunlight at a place on the ground. Vertex or fragment stage. */
export const CLOUD_SHADOW_GLSL = /* glsl */`
#ifndef FA_CLOUD_SHADOW
#define FA_CLOUD_SHADOW
uniform sampler2D tCloudShadow; uniform vec4 uCloudShadow; uniform vec3 uCloudSlant;
float faCloudShadow(vec3 P) { vec2 q = P.xz - uCloudSlant.xz * (P.y - uCloudSlant.y); return mix(texture(tCloudShadow, clamp((q - uCloudShadow.xy) * uCloudShadow.z + .5, .002, .998)).r, 1., uCloudShadow.w); }
#endif
`
