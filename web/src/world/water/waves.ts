// Wind waves as they are: a sum of real wave trains, each moving at the speed that water gives its length.
// Two small textures that repeat. Channels: mean slope along wind, mean slope across, and their squares, so that the mip levels
// know how much slope they have lost (that loss becomes roughness, and nothing glitters or shimmers far away).
import * as THREE from 'three'
import { breather } from '../../core/uploads'
import { Pass } from '../../core/post/fullscreen'

const N = 72

interface Cascade { rt: THREE.WebGLRenderTarget; pass: Pass; k: Float32Array; w: Float64Array; ph: Float64Array; v: Float32Array }

function rng(seed: number) { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296 } }

export class Waves {
  /** Side of the repeating square in metres. */
  static readonly SIZE_A = 3.1
  static readonly SIZE_B = 23
  private c: Cascade[]
  readonly a: THREE.Texture
  readonly b: THREE.Texture

  constructor(private r: THREE.WebGLRenderer) {
    this.c = [this.make('waves-a', 256, Waves.SIZE_A, 3, 92, 0.95, 11), this.make('waves-b', 256, Waves.SIZE_B, 3, 46, 0.55, 5)]
    this.a = this.c[0].rt.texture; this.b = this.c[1].rt.texture
  }

  /** Waves with lo..hi crests across the square, equal slope in every octave, spread about the wind by `wide` radians. */
  private make(name: string, px: number, size: number, lo: number, hi: number, wide: number, seed: number): Cascade {
    const rnd = rng(seed), k = new Float32Array(N * 2), w = new Float64Array(N), ph = new Float64Array(N), v = new Float32Array(N * 4), used = new Set<string>()
    let total = 0
    for (let i = 0; i < N; i++) {
      let x = 0, y = 0
      for (let t = 0; t < 50; t++) {
        const m = lo * Math.pow(hi / lo, (i + rnd()) / N), g = Math.sqrt(-2 * Math.log(1 - rnd() * 0.999)) * Math.cos(6.2832 * rnd()), a = g * wide * (0.6 + 0.7 * i / N)
        x = Math.round(m * Math.cos(a)); y = Math.round(m * Math.sin(a)); if ((x || y) && !used.has(x + ',' + y)) break
      }
      used.add(x + ',' + y)
      const n = Math.hypot(x, y), kk = 2 * Math.PI * n / size
      k[i * 2] = x; k[i * 2 + 1] = y; w[i] = Math.sqrt(9.81 * kk + 7.4e-5 * kk * kk * kk); ph[i] = rnd() * 6.2832
      const amp = 0.6 + 0.8 * rnd(); v[i * 4 + 3] = amp; total += amp * amp * 0.5
    }
    for (let i = 0; i < N; i++) { v[i * 4] = k[i * 2]; v[i * 4 + 1] = k[i * 2 + 1]; v[i * 4 + 3] /= Math.sqrt(total) }   // mean square slope 1
    const rt = new THREE.WebGLRenderTarget(px, px, { type: THREE.HalfFloatType, format: THREE.RGBAFormat, depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, anisotropy: Math.min(16, this.r.capabilities.getMaxAnisotropy()) })
    rt.texture.name = name
    const pass = new Pass(name, /* glsl */`varying vec2 vUv; uniform vec4 uW[${N}];
      void main(){ vec2 s = vec2(0.);
        for (int i = 0; i < ${N}; i++) { vec4 w = uW[i]; s += w.xy * (w.w * inversesqrt(dot(w.xy, w.xy)) * sin(6.2831853 * dot(w.xy, vUv) - w.z)); }
        gl_FragColor = vec4(s, s * s); }`, { uW: { value: v } })
    return { rt, pass, k, w, ph, v }
  }

  update(time: number): void {
    const old = this.r.getRenderTarget()
    for (const c of this.c) {
      for (let i = 0; i < N; i++) c.v[i * 4 + 2] = (c.w[i] * time + c.ph[i]) % 6.283185307179586
      c.pass.render(this.r, c.rt)
    }
    this.r.setRenderTarget(old)
  }
}

/** 256 px noise that repeats: R broad clouds, G medium clouds, B ridges (thin lines), A fine grain. All about 0..1, mean 0.5. */
let shared: THREE.DataTexture | null = null
export function waterNoise(aniso: number): THREE.DataTexture {
  if (shared) { shared.anisotropy = Math.max(shared.anisotropy, aniso); return shared }      // creek and gorge ask for the same picture: 100 ms of sums, done once and a few rows at a time
  const S = 256, d = new Uint8Array(S * S * 4).fill(128), rnd = rng(77)
  const grid = (n: number) => { const g = new Float32Array(n * n * 2); for (let i = 0; i < n * n; i++) { const a = rnd() * 6.2832; g[i * 2] = Math.cos(a); g[i * 2 + 1] = Math.sin(a) } return g }
  const perlin = (g: Float32Array, n: number, x: number, y: number) => {
    const X = Math.floor(x), Y = Math.floor(y), u = x - X, v = y - Y, f = (t: number) => t * t * t * (t * (t * 6 - 15) + 10), a = f(u), b = f(v)
    const q = (i: number, j: number) => { const k = (((Y + j) % n + n) % n * n + ((X + i) % n + n) % n) * 2; return g[k] * (u - i) + g[k + 1] * (v - j) }
    return ((q(0, 0) * (1 - a) + q(1, 0) * a) * (1 - b) + (q(0, 1) * (1 - a) + q(1, 1) * a) * b) * 1.6
  }
  const oct = (base: number, n: number) => Array.from({ length: n }, (_, i) => grid(base << i))
  const R = oct(3, 5), G = oct(7, 5), B = oct(5, 5), A = oct(32, 3)
  const fbm = (o: Float32Array[], base: number, x: number, y: number, gain = 0.5) => { let s = 0, a = 1, w = 0; o.forEach((g, i) => { const n = base << i; s += a * perlin(g, n, x * n, y * n); w += a * a; a *= gain }); return s / Math.sqrt(w) }
  const t = new THREE.DataTexture(d, S, S); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; t.needsUpdate = true; t.name = 'water-noise'
  const fill = async () => { const rest = breather(4); for (let j = 0, k = 0; j < S; j++) { await rest(); for (let i = 0; i < S; i++, k += 4) {
    const x = i / S, y = j / S, wx = 0.05 * fbm(G, 7, y, x), wy = 0.05 * fbm(R, 3, y, x)
    let rid = 0, a = 1, w = 0; B.forEach((g, q) => { const n = 5 << q; rid += a * (1 - Math.min(1, Math.abs(perlin(g, n, (x + wx) * n, (y + wy) * n)) * 2.6)); w += a; a *= 0.45 })
    const c = (v: number) => Math.max(0, Math.min(255, Math.round((v * 0.5 + 0.5) * 255)))
    d[k] = c(fbm(R, 3, x, y) * 1.1); d[k + 1] = c(fbm(G, 7, x + wx, y + wy) * 1.1); d[k + 2] = Math.round(Math.max(0, Math.min(1, rid / w)) * 255); d[k + 3] = c(fbm(A, 32, x, y, 0.8) * 1.3)
  } } t.needsUpdate = true }
  shared = t; void fill()
  return t
}
