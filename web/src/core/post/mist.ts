// Mist: lies on the ground, fills hollows and gorges, drifts in banks, and glows where the low sun comes through the trees.
// Marched at a quarter of the resolution with the sun's shadow map, steadied over time, and laid over the picture by depth.
import * as THREE from 'three'
import type { LiteTerrain } from '../ground'
import { FA_SHADOW_GLSL } from '../shadows'
import { AIR_GLSL } from '../sky-air'
import { CamUniforms, DEPTH_GLSL, Pass, rt } from './fullscreen'

const FIELD = /* glsl */`
uniform sampler2D tBasin; uniform vec4 uBasin;     // smoothed ground height; xz origin, 1 / size
uniform vec4 uMist;                                // extinction per metre, height over which it thins out, height above the smoothed ground where that begins, patchiness
uniform vec3 uMistMove; uniform highp sampler3D tShape;
float mistAt(vec3 p) {
  vec2 b = texture(tBasin, (p.xz - uBasin.xy) * uBasin.zw).rg;           // r: broad mean of the ground, g: how deep this place lies below it
  float h = p.y - b.r - uMist.z, d = exp(-max(h, 0.) / uMist.y) * (1. + .9 * smoothstep(2., 18., b.g)); if (d < .01) return 0.;
  vec3 q = p - uMistMove; float n = texture(tShape, q * vec3(1., 2.2, 1.) / 640.).r * .62 + texture(tShape, q.zxy * vec3(1.6, 1., 1.) / 171. + .4).r * .38;
  return d * mix(1., smoothstep(.34, .72, n) * 1.7, uMist.w * smoothstep(-10., 8., h));
}
`

export class Mist {
  /** rgb light added, a share of light let through. Quarter size. */
  get texture(): THREE.Texture { return this.hist[0].texture }
  depth: THREE.WebGLRenderTarget
  amount = 0
  uniforms: Record<string, THREE.IUniform>
  private hist: THREE.WebGLRenderTarget[]
  private raw: THREE.WebGLRenderTarget
  private down: Pass
  private march?: Pass
  private blend: Pass
  private frame = 0
  private age = 0
  private move = new THREE.Vector3()

  constructor(private r: THREE.WebGLRenderer, private cam: CamUniforms, depth: THREE.Texture) {
    const o = { magFilter: THREE.LinearFilter, minFilter: THREE.LinearFilter } as const
    this.hist = [rt(4, 4, o), rt(4, 4, o)]; this.raw = rt(4, 4, o); this.depth = rt(4, 4, { format: THREE.RedFormat, type: THREE.FloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter })
    this.uniforms = { tBasin: { value: null }, uBasin: { value: new THREE.Vector4() }, uMist: { value: new THREE.Vector4(0, 10, 2, 0.8) }, uMistMove: { value: this.move }, tShape: { value: null } }
    // Keep one real depth per block, alternately the nearest and the farthest, so that thin things do not lose their mist.
    this.down = new Pass('mist-depth', `${DEPTH_GLSL} uniform highp sampler2D tDepth; void main(){ ivec2 p = ivec2(gl_FragCoord.xy) * 4, s = textureSize(tDepth, 0) - 1; float a = -1., b = 1e9;
      for (int i = 0; i < 4; i++) { float d = viewDist(texelFetch(tDepth, min(p + ivec2(1 + (i & 1) * 2, 1 + (i >> 1) * 2), s), 0).r); a = max(a, d); b = min(b, d); }
      ivec2 c = ivec2(gl_FragCoord.xy); gl_FragColor = vec4(((c.x + c.y) & 1) == 0 ? a : b); }`, { tDepth: { value: depth }, ...cam.u })
    this.blend = new Pass('mist-blend', `${DEPTH_GLSL} varying vec2 vUv; uniform sampler2D tRaw, tHist; uniform highp sampler2D tZ; uniform mat4 uPrevViewProj; uniform float uKeep;
      void main(){ ivec2 c = ivec2(gl_FragCoord.xy), top = textureSize(tRaw, 0) - 1; vec4 m = vec4(0.), lo = vec4(1e9), hi = vec4(-1e9), v = texelFetch(tRaw, c, 0);
        for (int y = -1; y < 2; y++) for (int x = -1; x < 2; x++) { vec4 q = texelFetch(tRaw, clamp(c + ivec2(x, y), ivec2(0), top), 0); lo = min(lo, q); hi = max(hi, q); }
        float z = min(texelFetch(tZ, c, 0).r * .5, 160.); vec3 w = uCamPos + worldRay(vUv) * z; vec4 p = uPrevViewProj * vec4(w, 1.); vec2 u = p.xy / p.w * .5 + .5;
        float k = uKeep * step(abs(u.x - .5), .5) * step(abs(u.y - .5), .5); vec4 h = texture(tHist, u), pad = (hi - lo) * .35 + .002; h = clamp(h, lo - pad, hi + pad); gl_FragColor = mix(v, h, k); }`,
      { tRaw: { value: this.raw.texture }, tHist: { value: null }, tZ: { value: this.depth.texture }, uKeep: { value: 0.9 }, ...cam.u })
  }

  /** The lay of the land, from the coarse terrain: where cold air would gather. */
  setTerrain(t: LiteTerrain): void {
    const n = 256, s = 3400, d = new Float32Array(n * n), step = s / n, x0 = -s / 2, z0 = -s / 2
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) d[j * n + i] = t.height(x0 + (i + 0.5) * step, z0 + (j + 0.5) * step)
    const blur = (a: Float32Array, k: number) => {
      const b = new Float32Array(a.length), c = new Float32Array(a.length), at = (i: number) => Math.min(Math.max(i, 0), n - 1)
      for (let j = 0; j < n; j++) { let v = 0; for (let i = -k; i <= k; i++) v += a[j * n + at(i)]; for (let i = 0; i < n; i++) { b[j * n + i] = v / (2 * k + 1); v += a[j * n + at(i + k + 1)] - a[j * n + at(i - k)] } }
      for (let i = 0; i < n; i++) { let v = 0; for (let j = -k; j <= k; j++) v += b[at(j) * n + i]; for (let j = 0; j < n; j++) { c[j * n + i] = v / (2 * k + 1); v += b[at(j + k + 1) * n + i] - b[at(j - k) * n + i] } }
      return c
    }
    const near = blur(blur(d, 1), 1), wide = blur(blur(d, 5), 5), q = new Uint16Array(n * n * 4), H = THREE.DataUtils.toHalfFloat
    for (let i = 0; i < n * n; i++) { q[i * 4] = H(Math.min(near[i] + 2, wide[i])); q[i * 4 + 1] = H(Math.max(wide[i] - near[i], 0)); q[i * 4 + 3] = H(1) }
    const x = new THREE.DataTexture(q, n, n, THREE.RGBAFormat, THREE.HalfFloatType); x.minFilter = x.magFilter = THREE.LinearFilter; x.needsUpdate = true
    this.uniforms.tBasin.value = x; this.uniforms.uBasin.value.set(x0, z0, 1 / s, 1 / s)
  }
  get ready(): boolean { return !!this.uniforms.tBasin.value }

  setSize(w: number, h: number): void { const a = Math.ceil(w / 4), b = Math.ceil(h / 4); for (const t of [...this.hist, this.raw, this.depth]) t.setSize(a, b); this.age = 0 }

  /** Everything starts again: after a jump of the hour or the camera. */
  reset(): void { this.age = 0 }

  render(sky: Record<string, THREE.IUniform>, shadow: Record<string, THREE.IUniform> | null, dt: number, wind: THREE.Vector3): void {
    if (this.amount <= 0.002 || !this.ready) return
    this.march ??= new Pass('mist', `#include <common>\n${DEPTH_GLSL}\n${AIR_GLSL}\n${shadow ? FA_SHADOW_GLSL : 'float faSunShadowFast(vec3 p) { return 1.; }'}\n${FIELD}
      varying vec2 vUv; uniform highp sampler2D tZ; uniform float uFrame, uPreMist;
      void main(){ float z = texelFetch(tZ, ivec2(gl_FragCoord.xy), 0).r; vec3 ray = worldRay(vUv); float l = length(ray), far = min(z * l, 2600.); vec3 d = ray / l;
        float j = fract(52.9829189 * fract(dot(gl_FragCoord.xy + uFrame * 5.588238, vec2(.06711056, .00583715))));
        const int N = 22; const float A = 6.; float k = log(far / A + 1.) / float(N), t0 = 0., T = 1.; vec3 s = vec3(0.);
        float mu = dot(d, uKeyDir), ph = .62 * airHG(mu, .82) + .3 * airHG(mu, .4) + .08 * airHG(mu, -.25);
        for (int i = 0; i < N; i++) { float t1 = A * (exp(k * float(i + 1)) - 1.), ds = t1 - t0, t = t0 + ds * j; t0 = t1; vec3 p = uCamPos + d * t; float m = mistAt(p); if (m <= 0.) continue;
          float e = m * uMist.x, sh = faSunShadowFast(p), a = exp(-e * ds); 
          s += T * (1. - a) * (uHazeSun * (ph * sh + .035 * mix(.35, 1., sh)) + uHazeAmb * mix(.75, 1.15, sh)); T *= a; if (T < .01) break; }
        gl_FragColor = vec4(s, T); }`, { tZ: { value: this.depth.texture }, uFrame: { value: 0 }, ...this.cam.u, ...sky, ...this.uniforms, ...(shadow ?? {}) })
    this.move.x += wind.x * dt * 1.1; this.move.z += wind.z * dt * 1.1; this.move.y += dt * 0.12
    this.march.u.uFrame.value = this.frame = (this.frame + 1) % 64
    this.down.render(this.r, this.depth); this.march.render(this.r, this.raw)
    this.blend.u.tHist.value = this.hist[0].texture; this.blend.u.uKeep.value = this.age === 0 ? 0 : Math.min(this.age / (this.age + 1), 0.93); this.age++
    this.blend.render(this.r, this.hist[1]); this.hist.reverse()
  }
}

/** Looks the mist up at full size: the four nearest marched pixels, weighed by how well their depth fits. */
export const MIST_GLSL = /* glsl */`
uniform sampler2D tMist; uniform highp sampler2D tMistZ; uniform float uMistOn;
vec4 mistOver(vec2 uv, float z) {
  if (uMistOn < .5) return vec4(0., 0., 0., 1.);
  vec2 n = vec2(textureSize(tMist, 0)), p = uv * n - .5, f = fract(p); ivec2 i = ivec2(floor(p)), top = ivec2(n) - 1; vec4 s = vec4(0.); float w = 0.;
  for (int k = 0; k < 4; k++) { ivec2 o = ivec2(k & 1, k >> 1), q = clamp(i + o, ivec2(0), top); float b = (o.x == 0 ? 1. - f.x : f.x) * (o.y == 0 ? 1. - f.y : f.y), y = texelFetch(tMistZ, q, 0).r;
    float c = (b + .02) / (.02 + abs(log(max(y, .1)) - log(max(z, .1)))); s += texelFetch(tMist, q, 0) * c; w += c; }
  return s / w;
}
`
