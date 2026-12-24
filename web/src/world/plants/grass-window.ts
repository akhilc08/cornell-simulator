// A moving window of ground facts around the eye: colour, cover, height, what kind of grass grows there and which leaves lie on it.
// Colour, cover and height come from pictures of the real terrain taken from straight above, so blades match it exactly: a fine one close to the feet
// (3 cm a texel) and a wide one (12 cm). Without a terrain that answers, the class and height grids stand in.
import * as THREE from 'three'
import { ahead, pace17 } from '../../core/ahead'
import type { Ctx } from '../../core/types'
import { CLASS, type GroundData } from '../terrain/ground-data'
import { GROUND_LAYER, grassGroundUniforms } from './grass-ground'
import type { LitterMap } from './grass-litter'

const Y0 = 60, Y1 = 380 // the camera above looks at everything between these heights

/** Grass by class: canopy height in metres, wildness (0 mown .. 1 meadow), how much of it is there. */
export const KIND: Record<number, [number, number, number]> = {
  [CLASS.lawn]: [0.072, 0.0, 1], [CLASS.green]: [0.03, 0, 1], [CLASS.rough]: [0.19, 0.45, 1], [CLASS.meadow]: [0.62, 1, 1],
}

/** One picture from above. */
class Photo {
  rt: THREE.WebGLRenderTarget
  cam: THREE.OrthographicCamera
  x = NaN
  z = NaN
  u = { tWinCol: { value: null as THREE.Texture | null }, tWinH: { value: null as THREE.Texture | null }, uWinP: { value: new THREE.Vector4() }, uWinH: { value: new THREE.Vector4() } }
  constructor(readonly size: number, readonly texels: number, readonly step: number) {
    const depth = new THREE.DepthTexture(texels, texels, THREE.FloatType); depth.minFilter = depth.magFilter = THREE.NearestFilter
    this.rt = new THREE.WebGLRenderTarget(texels, texels, { type: THREE.HalfFloatType, format: THREE.RGBAFormat, depthTexture: depth, depthBuffer: true, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false })
    const h = size / 2; this.cam = new THREE.OrthographicCamera(-h, h, h, -h, 0, Y1 - Y0); this.cam.up.set(0, 0, -1); this.cam.layers.set(GROUND_LAYER)
  }
}

/** Leaf colours come as numbers up to 63. */
let LIN: Uint8Array | undefined

export class GroundWindow {
  readonly size: number
  readonly uniforms: Record<string, THREE.IUniform>
  litter: LitterMap | null = null
  private kind: THREE.DataTexture
  private col: THREE.DataTexture
  private hgt: THREE.DataTexture
  private lit: THREE.DataTexture
  private litCol: THREE.DataTexture
  private photos = [new Photo(32, 1024, 3), new Photo(128, 1024, 8)]
  private cx = NaN
  private cz = NaN
  private key = ''
  private photo = false
  private look = 0
  private stale = 0
  readonly n: number

  constructor(private ctx: Ctx, private g: GroundData, size: number, private step: number) {
    this.size = size
    const n = this.n = Math.round(size / 0.5)
    const dt = (a: any, f: any, t: any, filter: any) => { const d = new THREE.DataTexture(a, n, n, f, t); d.minFilter = d.magFilter = filter; d.wrapS = d.wrapT = THREE.ClampToEdgeWrapping; d.unpackAlignment = 1; return d }
    const bytes = () => dt(new Uint8Array(n * n * 4), THREE.RGBAFormat, THREE.UnsignedByteType, THREE.LinearFilter)
    this.kind = bytes(); this.lit = bytes(); this.litCol = bytes()
    this.col = dt(new Uint16Array(n * n * 4), THREE.RGBAFormat, THREE.HalfFloatType, THREE.LinearFilter)
    this.hgt = dt(new Float32Array(n * n), THREE.RedFormat, THREE.FloatType, THREE.NearestFilter)
    this.uniforms = { tWinKind: { value: this.kind }, tWinLitter: { value: this.lit }, tWinLitCol: { value: this.litCol }, uWin: { value: new THREE.Vector4(0, 0, 1 / size, 0) } } // x, z of the north-west corner, 1 / size
  }

  /** Uniforms for something that lives within `reach` metres of the eye. */
  for(reach: number): Record<string, THREE.IUniform> { return { ...this.uniforms, ...this.photos[reach <= 14.1 ? 0 : 1].u } }

  /** Is there a terrain that lets itself be photographed? */
  private findTerrain(): boolean {
    let yes = false
    const mask = 1 << GROUND_LAYER
    this.ctx.scene.traverseVisible(o => { if ((o.layers.mask & mask) && (o as any).isMesh) yes = true })
    return yes
  }

  /** Take the pictures again soon: the terrain has streamed in something finer. */
  refresh(): void { this.stale = Math.max(this.stale, 1) }

  /** Lays it anew in the usual slices. */
  again(): void { this.cx = NaN }
  update(eye: THREE.Vector3, force = false): void {
    // Riding fast the window is laid where one will be when it is ready.
    const w = pace17.speed > 3 ? .3 : 0, s = this.step, x = Math.round((eye.x + (ahead.x - eye.x) * w) / s) * s, z = Math.round((eye.z + (ahead.z - eye.z) * w) / s) * s, sn = this.ctx.globals.uSeason.value
    if (this.look-- <= 0) { this.look = 30; const p = this.findTerrain(); if (p !== this.photo) { this.photo = p; this.key = '' } if (p) this.stale = Math.max(this.stale, 1) }
    const key = `${sn.x.toFixed(2)},${sn.y.toFixed(2)},${sn.z.toFixed(2)},${sn.w.toFixed(2)}`, season = key !== this.key
    this.key = key
    const x0 = x - this.size / 2, z0 = z - this.size / 2
    if (x !== this.cx || z !== this.cz || force || (season && !this.photo)) {
      if (!this.job || force) { this.cx = x; this.cz = z; this.job = this.fill(x0, z0) }      // one still under way is finished first; the window is wide enough for that
    }
    // 65,000 squares are too much for one frame: a millisecond of it at a time.
    if (this.job) { const all = force || this.first, t = performance.now(); let done = false; do done = !!this.job.next().done; while (!done && (all || performance.now() - t < 1 + pace17.speed * .12)); if (done) { this.job = null; this.first = false } }
    if (!this.photo) return
    // Pictures are cheap but not free: a fresh one after a few steps, all of them when the season turns, and one now and then while the terrain streams in.
    this.photos.forEach((p, i) => {
      const px = Math.round(eye.x / p.step) * p.step, pz = Math.round(eye.z / p.step) * p.step
      if (px !== p.x || pz !== p.z || season || force || (this.stale && i === this.look % 2)) { this.shoot(p, px, pz); if (this.stale) this.stale = i === 1 ? 0 : this.stale }
    })
  }

  private job: Generator<void, void> | null = null; private first = true; private raw = new Float32Array(0)
  /** The new window, a few rows at a time. Nothing of it is shown before all of it is there. */
  private *fill(x0: number, z0: number): Generator<void, void> {
    yield* this.fillKind(x0, z0); if (this.litter) { yield* this.fillLitter(x0, z0); this.lit.needsUpdate = this.litCol.needsUpdate = true } if (!this.photo) this.fillStandIn(x0, z0)
    this.kind.needsUpdate = true; this.uniforms.uWin.value.set(x0, z0, 1 / this.size, 0)
  }

  private *fillKind(x0: number, z0: number): Generator<void, void> {
    const n = this.n, a = this.kind.image.data as Uint8Array, g = this.g, raw = this.raw.length ? this.raw.fill(0) : (this.raw = new Float32Array(n * n * 3))
    for (let j = 0, k = 0; j < n; j++) { if (j % 8 === 7) yield; for (let i = 0; i < n; i++, k += 3) {
      const q = KIND[g.cls(x0 + (i + 0.5) * 0.5, z0 + (j + 0.5) * 0.5)]
      if (q) { raw[k] = q[0]; raw[k + 1] = q[1]; raw[k + 2] = q[2] }
    } }
    // Blur heights over about 1.5 m, counting only grassy cells, so that long grass slopes down to the lawn instead of standing like a wall.
    for (let j = 0, k = 0; j < n; j++) { if (j % 8 === 7) yield; for (let i = 0; i < n; i++, k += 4) {
      let h = 0, w = 0, c = 0
      for (let v = -1; v <= 1; v++) for (let u = -1; u <= 1; u++) {
        const q = (Math.min(n - 1, Math.max(0, j + v)) * n + Math.min(n - 1, Math.max(0, i + u))) * 3
        if (raw[q + 2] > 0) { h += raw[q]; w += raw[q + 1]; c++ }
      }
      a[k] = c ? Math.min(255, Math.round((h / c) * 255 / 1.2)) : 0; a[k + 1] = c ? Math.round((w / c) * 255) : 0; a[k + 2] = 0; a[k + 3] = Math.round(raw[(j * n + i) * 3 + 2] * 255)
    } }
  }

  /** How many leaves lie here and in what colour. Lawns are raked and mown, walks are blown clean, but leaves gather along their edges. */
  private *fillLitter(x0: number, z0: number): Generator<void, void> {
    const L = this.litter!, n = this.n, a = this.lit.image.data as Uint8Array, c = this.litCol.image.data as Uint8Array, N = L.w * L.h, g = this.g
    const SHARE: Record<number, number> = { [CLASS.lawn]: 0.42, [CLASS.green]: 0.2, [CLASS.rough]: 0.65, [CLASS.meadow]: 0.5, [CLASS.woodland]: 1, [CLASS.bed]: 0.9, [CLASS.dirt]: 0.8, [CLASS.water]: 0, [CLASS.building]: 0, [CLASS.road]: 0.1 }
    const lin = LIN ??= Uint8Array.from({ length: 64 }, (_, v) => { const s = v / 63; return Math.round((s <= 0.04045 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4) * 255) })
    for (let j = 0, k = 0; j < n; j++) { if (j % 4 === 3) yield; for (let i = 0; i < n; i++, k += 4) {
      const x = x0 + (i + 0.5) * 0.5, z = z0 + (j + 0.5) * 0.5, u = Math.min(L.w - 1.001, Math.max(0, (x - L.x0) / L.step - 0.5)), v = Math.min(L.h - 1.001, Math.max(0, (z - L.z0) / L.step - 0.5)), i0 = u | 0, j0 = v | 0, fu = u - i0, fv = v - j0, q = j0 * L.w + i0
      const share = SHARE[g.cls(x, z)] ?? 0.045
      for (let t = 0; t < 4; t++) { const o = t * N + q; a[k + t] = ((L.p[o] * (1 - fu) + L.p[o + 1] * fu) * (1 - fv) + (L.p[o + L.w] * (1 - fu) + L.p[o + L.w + 1] * fu) * fv) * share * 4.04 }
      for (let t = 0; t < 3; t++) c[k + t] = lin[L.p[(4 + t) * N + q]]
      c[k + 3] = 255
    } }
  }

  private fillStandIn(x0: number, z0: number): void {
    const n = this.n, c = this.col.image.data as Uint16Array, h = this.hgt.image.data as Float32Array, g = this.g, s = this.ctx.globals.uSeason.value, f = THREE.DataUtils.toHalfFloat
    const L = [[0.066, 0.098, 0.026], [0.06, 0.092, 0.029], [0.064, 0.095, 0.026], [0.112, 0.1, 0.056]], R = [[0.082, 0.104, 0.038], [0.08, 0.102, 0.04], [0.112, 0.102, 0.05], [0.15, 0.122, 0.074]], M = [[0.095, 0.11, 0.05], [0.1, 0.112, 0.05], [0.15, 0.12, 0.066], [0.19, 0.15, 0.095]]
    const mixed = (t: number[][]) => [0, 1, 2].map(i => t[0][i] * s.x + t[1][i] * s.y + t[2][i] * s.z + t[3][i] * s.w), l = mixed(L), r = mixed(R), m = mixed(M), one = f(1)
    for (let j = 0, k = 0; j < n; j++) for (let i = 0; i < n; i++, k++) {
      const x = x0 + (i + 0.5) * 0.5, z = z0 + (j + 0.5) * 0.5, q = g.cls(x, z), t = q === CLASS.rough ? r : q === CLASS.meadow ? m : l
      h[k] = g.height(x, z); c[k * 4] = f(t[0]); c[k * 4 + 1] = f(t[1]); c[k * 4 + 2] = f(t[2]); c[k * 4 + 3] = KIND[q] ? one : 0
    }
    this.col.needsUpdate = this.hgt.needsUpdate = true
    for (const p of this.photos) { p.u.tWinCol.value = this.col; p.u.tWinH.value = this.hgt; p.u.uWinP.value.set(x0, z0, 1 / this.size, 0); p.u.uWinH.value.set(0, 1, n, 0) }
  }

  /** The picture from above. The terrain writes albedo and grass cover instead of light while uGroundOut is 1. */
  private shoot(p: Photo, x: number, z: number): void {
    const r = this.ctx.renderer, c = p.cam, G = this.ctx.globals, old = r.getRenderTarget(), auto = r.shadowMap.autoUpdate, snow = G.uSnow.value, wet = G.uWet.value, bg = this.ctx.scene.background, clear = r.getClearColor(new THREE.Color()), alpha = r.getClearAlpha()
    p.x = x; p.z = z
    c.position.set(x, Y1, z); c.lookAt(x, 0, z); c.updateMatrixWorld()
    G.uSnow.value = 0; G.uWet.value = 0; grassGroundUniforms.uGroundOut.value = 1; r.shadowMap.autoUpdate = false; this.ctx.scene.background = null
    r.setRenderTarget(p.rt); r.setClearColor(0x000000, 0); r.clear(true, true, false)
    try { r.render(this.ctx.scene, c) } finally {
      grassGroundUniforms.uGroundOut.value = 0; G.uSnow.value = snow; G.uWet.value = wet; r.shadowMap.autoUpdate = auto; this.ctx.scene.background = bg; r.setClearColor(clear, alpha); r.setRenderTarget(old)
    }
    // Depth is linear in an orthographic picture. Find the line through the ends, whichever way round the depth buffer runs.
    const rev = !!(r as any).capabilities?.reversedDepthBuffer, inv = c.projectionMatrixInverse, at = (d: number) => new THREE.Vector4(0, 0, rev ? d : d * 2 - 1, 1).applyMatrix4(inv).applyMatrix4(c.matrixWorld).y
    const a = at(0), b = at(1)
    p.u.tWinCol.value = p.rt.texture; p.u.tWinH.value = p.rt.depthTexture; p.u.uWinH.value.set(a, b - a, p.texels, 1); p.u.uWinP.value.set(x - p.size / 2, z - p.size / 2, 1 / p.size, 0)
  }

  get photographed(): boolean { return this.photo }
  dispose(): void { for (const p of this.photos) p.rt.dispose(); for (const t of [this.kind, this.lit, this.litCol, this.col, this.hgt]) t.dispose() }
}

/** GLSL (vertex stage): winCol(xz) = albedo and cover, winKind(xz) = canopy height in metres, wildness, -, class cover. winY(xz) = ground height. winEdge(xz) = towards bare ground, 0 inside a lawn. */
export const WINDOW_GLSL = /* glsl */`
uniform sampler2D tWinKind, tWinCol; uniform highp sampler2D tWinH; uniform vec4 uWin, uWinP, uWinH;
vec2 winUv(vec2 p) { vec2 u = (p - uWinP.xy) * uWinP.z; return uWinH.w > .5 ? vec2(u.x, 1. - u.y) : u; }
vec4 winCol(vec2 p) { return textureLod(tWinCol, winUv(p), 0.); }
vec4 winKind(vec2 p) { vec4 k = textureLod(tWinKind, (p - uWin.xy) * uWin.z, 0.); k.x *= 1.2; return k; }
vec2 winEdge(vec2 p) { const float e = .05; return vec2(winCol(p - vec2(e, 0.)).a - winCol(p + vec2(e, 0.)).a, winCol(p - vec2(0., e)).a - winCol(p + vec2(0., e)).a); }
float winY(vec2 p) {
  vec2 q = winUv(p) * uWinH.z - .5; ivec2 i = ivec2(floor(q)), m = ivec2(int(uWinH.z) - 1); vec2 f = fract(q);
  float a = texelFetch(tWinH, clamp(i, ivec2(0), m), 0).r, b = texelFetch(tWinH, clamp(i + ivec2(1, 0), ivec2(0), m), 0).r, c = texelFetch(tWinH, clamp(i + ivec2(0, 1), ivec2(0), m), 0).r, d = texelFetch(tWinH, clamp(i + 1, ivec2(0), m), 0).r;
  return uWinH.x + uWinH.y * mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}
`
