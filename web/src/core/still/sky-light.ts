// The sky as a light that can be picked from: which direction, how bright, how likely.
// A small map of the whole upper sky (clouds included, sun disc excluded) is read back once when the picture comes to rest. Rows are equal steps of height
// (sine of the elevation), so every cell covers the same solid angle. Cells are picked in proportion to what they give to the surfaces that are in view.
import * as THREE from 'three'
import { Pass } from '../post/fullscreen'

const W = 128, H = 48, CELL = (2 * Math.PI) / (W * H)
export interface SkySample { dir: THREE.Vector3; E: THREE.Color }

export class SkyLight {
  /** Radiance per cell, scene units, rgba. */
  L = new Float32Array(W * H * 4)
  /** Light of the whole sky on open level ground, for checking against uSkyE. */
  flat = new THREE.Color()
  ready = false
  private rt = new THREE.WebGLRenderTarget(W, H, { type: THREE.FloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: false })
  private pass = new Pass('still-sky', /* glsl */`uniform samplerCube tCube; uniform float uGain;
    void main(){ vec2 p = floor(gl_FragCoord.xy); vec3 s = vec3(0.);
      for (int j = 0; j < 6; j++) for (int i = 0; i < 4; i++) { vec2 q = (p + (vec2(float(i), float(j)) + .5) / vec2(4., 6.)) / vec2(${W}., ${H}.); float c = sqrt(max(1. - q.y * q.y, 0.)), a = 6.28318531 * q.x; s += textureLod(tCube, vec3(cos(a) * c, q.y, sin(a) * c), .7).rgb; }
      gl_FragColor = vec4(s / 24. * uGain, 1.); }`, { tCube: { value: null }, uGain: { value: 1 } })
  private cell = new Float32Array(W * H)      // probability mass of each cell
  private row = new Float64Array(H + 1)
  private col = new Float64Array(H * (W + 1))

  constructor(private r: THREE.WebGLRenderer) {}

  /** Draws the map from the sky's own cube. `now` waits for the graphics card, otherwise it arrives a frame or two later. */
  async read(cube: THREE.Texture, gain: number, now = false): Promise<void> {
    const old = this.r.getRenderTarget(); this.pass.u.tCube.value = cube; this.pass.u.uGain.value = gain; this.pass.render(this.r, this.rt); this.r.setRenderTarget(old)
    if (now) this.r.readRenderTargetPixels(this.rt, 0, 0, W, H, this.L); else await this.r.readRenderTargetPixelsAsync(this.rt, 0, 0, W, H, this.L)
    this.flat.setRGB(0, 0, 0)
    for (let j = 0, k = 0; j < H; j++) for (let i = 0; i < W; i++, k += 4) { const y = ((j + 0.5) / H) * CELL; this.flat.r += this.L[k] * y; this.flat.g += this.L[k + 1] * y; this.flat.b += this.L[k + 2] * y }
  }

  /** `want(x, y, z)`: how much light from there matters to what is in view (any scale). */
  plan(want: (x: number, y: number, z: number) => number): void {
    const { cell, row, col, L } = this; let sum = 0
    for (let j = 0, k = 0; j < H; j++) { const y = (j + 0.5) / H, c = Math.sqrt(1 - y * y); for (let i = 0; i < W; i++, k++) { const a = (2 * Math.PI * (i + 0.5)) / W, l = L[k * 4] * 0.2126 + L[k * 4 + 1] * 0.7152 + L[k * 4 + 2] * 0.0722; sum += cell[k] = Math.max(l, 0) * want(Math.cos(a) * c, y, Math.sin(a) * c) } }
    const floor = (0.04 * sum) / (W * H) + 1e-12; sum = 0; for (let k = 0; k < cell.length; k++) sum += cell[k] += floor
    for (let j = 0, k = 0, R = 0; j < H; j++) { const o = j * (W + 1); let s = 0; col[o] = 0; for (let i = 0; i < W; i++, k++) { cell[k] /= sum; s += cell[k]; col[o + i + 1] = s } R += s; row[j + 1] = R }
    this.ready = true
  }

  /** One direction for two uniform numbers. E is the light it brings to a surface facing it, already divided by its probability. */
  pick(u: number, v: number, o: SkySample): SkySample {
    const { row, col, cell, L } = this, find = (a: Float64Array, off: number, n: number, t: number) => { let lo = 0, hi = n - 1; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (a[off + m] <= t) lo = m; else hi = m - 1 } return lo }
    const t = v * row[H], j = find(row, 0, H, t), o0 = j * (W + 1), s = u * col[o0 + W], i = find(col, o0, W, s)
    const y = (j + Math.min(Math.max((t - row[j]) / Math.max(row[j + 1] - row[j], 1e-30), 0), 0.9999)) / H, a = (2 * Math.PI * (i + Math.min(Math.max((s - col[o0 + i]) / Math.max(col[o0 + i + 1] - col[o0 + i], 1e-30), 0), 0.9999))) / W, c = Math.sqrt(1 - y * y)
    const k = j * W + i, w = CELL / cell[k]; o.dir.set(Math.cos(a) * c, y, Math.sin(a) * c); o.E.setRGB(L[k * 4] * w, L[k * 4 + 1] * w, L[k * 4 + 2] * w); return o
  }
}
