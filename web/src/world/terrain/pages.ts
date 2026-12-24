// The ground maps on the GPU. Tiles of the surf and albedo pyramid live in two texture arrays; a page table in uniforms says which layer holds which tile.
// Any shader can ask for the ground at a world position, it does not need to know the terrain mesh.
import * as THREE from 'three'
import { ahead, pace17 } from '../../core/ahead'
import type { Assets, Quality } from '../../core/types'
import { comeIn, pace, shareTables } from '../../core/uploads'

export interface TileLevel { id: number; size: number; nx: number; ny: number; px: number; error: number }
export interface TerrainIndex { version: number; origin: [number, number]; levels: TileLevel[]; tiles: Record<string, [number, number, number, number]> }

/** Texels per side, border on each side, tile content in between (500). */
export const TEX = 512, PAD = 6
/** Metres from the eye at which level 0 and level 1 begin and end to fade out, and how many tiles of each level are kept. */
const REACH: Record<Quality, { r: [number, number, number, number]; cap: [number, number] }> = {
  low: { r: [90, 130, 300, 420], cap: [12, 20] },
  medium: { r: [140, 190, 420, 560], cap: [20, 30] },
  high: { r: [210, 290, 640, 820], cap: [36, 54] },
  ultra: { r: [280, 380, 820, 1050], cap: [36, 54] },
}
const MAX0 = 36, MAX1 = 54     // as many as `high` keeps; every layer costs 1.4 MB on the card

const SRGB: Record<number, number> = { 36492: 36493, 37808: 37840, 37492: 37493, 37496: 37497, 36196: 37493, 33776: 35916, 33777: 35917, 33778: 35918, 33779: 35919 }

/** A texture array that is filled layer by layer, straight through WebGL so that nothing is kept on the CPU. */
export class LayerStore {
  tex = new THREE.ExternalTexture()
  private handle: WebGLTexture
  private gl: WebGL2RenderingContext
  constructor(private r: THREE.WebGLRenderer, readonly layers: number, readonly internal: number, readonly levels: number, readonly size = TEX, filter: { linear: boolean; aniso?: number; repeat?: boolean } = { linear: true }) {
    const gl = this.gl = r.getContext() as WebGL2RenderingContext, T = gl.TEXTURE_2D_ARRAY
    this.handle = gl.createTexture()!
    this.bind()
    gl.texStorage3D(T, levels, internal, size, size, layers)
    gl.texParameteri(T, gl.TEXTURE_MAG_FILTER, filter.linear ? gl.LINEAR : gl.NEAREST)
    gl.texParameteri(T, gl.TEXTURE_MIN_FILTER, levels > 1 ? gl.LINEAR_MIPMAP_LINEAR : filter.linear ? gl.LINEAR : gl.NEAREST)
    const wrap = filter.repeat ? gl.REPEAT : gl.CLAMP_TO_EDGE
    gl.texParameteri(T, gl.TEXTURE_WRAP_S, wrap); gl.texParameteri(T, gl.TEXTURE_WRAP_T, wrap); gl.texParameteri(T, gl.TEXTURE_MAX_LEVEL, levels - 1)
    const ext = gl.getExtension('EXT_texture_filter_anisotropic')
    if (ext && filter.aniso) gl.texParameterf(T, ext.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(filter.aniso, gl.getParameter(ext.MAX_TEXTURE_MAX_ANISOTROPY_EXT)))
    this.unbind()
    this.tex.sourceTexture = this.handle as any
  }
  private bind(): void {
    const s = this.r.state as any, gl = this.gl
    s.activeTexture(gl.TEXTURE0); s.bindTexture(gl.TEXTURE_2D_ARRAY, this.handle)
    const p = (k: number, v: any) => (s.pixelStorei ? s.pixelStorei(k, v) : gl.pixelStorei(k, v))
    p(gl.UNPACK_FLIP_Y_WEBGL, false); p(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); p(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); p(gl.UNPACK_ALIGNMENT, 4)
    p(gl.UNPACK_ROW_LENGTH, 0); p(gl.UNPACK_IMAGE_HEIGHT, 0); p(gl.UNPACK_SKIP_PIXELS, 0); p(gl.UNPACK_SKIP_ROWS, 0); p(gl.UNPACK_SKIP_IMAGES, 0)
  }
  private unbind(): void { (this.r.state as any).unbindTexture() }

  image(layer: number, src: TexImageSource): void {
    const gl = this.gl; this.bind()
    gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, layer, this.size, this.size, 1, gl.RGBA, gl.UNSIGNED_BYTE, src as any); this.unbind()
  }
  data(layer: number, a: Uint8Array, level = 0): void {
    const gl = this.gl, n = Math.max(1, this.size >> level); this.bind()
    gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, level, 0, 0, layer, n, n, 1, gl.RGBA, gl.UNSIGNED_BYTE, a); this.unbind()
  }
  /** Nothing finer than this level is read. */
  finest(v: number): void { this.bind(); this.gl.texParameterf(this.gl.TEXTURE_2D_ARRAY, this.gl.TEXTURE_MIN_LOD, v); this.unbind() }
  compressed(layer: number, t: THREE.CompressedTexture, down = 0): void {
    const gl = this.gl; this.bind()
    t.mipmaps!.slice(0, this.levels - down).forEach((m: any, k) => {
      const i = k + down
      if ((t.format as number) === THREE.RGBAFormat) gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, i, 0, 0, layer, m.width, m.height, 1, gl.RGBA, gl.UNSIGNED_BYTE, m.data)
      else gl.compressedTexSubImage3D(gl.TEXTURE_2D_ARRAY, i, 0, 0, layer, m.width, m.height, 1, this.internal, m.data)
    })
    this.unbind()
  }
  mips(): void { const gl = this.gl; this.bind(); gl.generateMipmap(gl.TEXTURE_2D_ARRAY); this.unbind() }
  dispose(): void { this.gl.deleteTexture(this.handle) }
}

interface Page { key: string; L: number; ix: number; jz: number; layer: number; fade: number; ready: boolean; dist: number; used: number }

export class GroundPages {
  readonly uniforms: Record<string, THREE.IUniform>
  private surf: LayerStore
  private alb: LayerStore | null = null
  private pages = new Map<string, Page>()
  private free: number[][] = [[], []]
  private flight = 0
  private table: Uint32Array
  private base = [0, 28 * 24, 28 * 24 + 14 * 12]
  private frame = 0
  private want = 0
  private reach = REACH.high
  private broken = new Set<string>()
  /** Layers after the tiles, for whole-campus masks (see litter in terrain.ts). */
  readonly extra: number

  constructor(private r: THREE.WebGLRenderer, private assets: Assets, private index: TerrainIndex, private dir: { surf: string; albedo: string }, private heightAt: (x: number, z: number) => number, extraLayers: number) {
    const gl = r.getContext() as WebGL2RenderingContext
    const n = MAX0 + MAX1 + 42; this.extra = n
    this.surf = new LayerStore(r, n + extraLayers, gl.RGBA8, 1)
    for (let i = MAX0 - 1; i >= 0; i--) this.free[0].push(i)
    for (let i = MAX1 - 1; i >= 0; i--) this.free[1].push(MAX0 + i)
    const entries = this.base[2] + 42
    this.table = new Uint32Array(Math.ceil(entries / 8) * 4).fill(0x00ff00ff)
    this.uniforms = { uGSurf: { value: this.surf.tex }, uGAlb: { value: null }, uGPage: { value: this.table }, uGEye: { value: new THREE.Vector3() }, uGRange: { value: new THREE.Vector4(...this.reach.r) }, uGMask: { value: 0 } }; shareTables(this.uniforms)
  }

  get store(): LayerStore { return this.surf }
  setQuality(q: Quality): void { this.reach = REACH[q]; this.uniforms.uGRange.value.set(...this.reach.r) }

  /** Whole-campus masks: a picture of 4 x 3 tiles of 512 px, 2 m a texel, into 12 layers after the tiles. */
  async mask(slot: number, path: string, again = false): Promise<void> {
    const down = again ? 0 : (this.assets as any).small?.(path) ?? 0, S = TEX >> down; if (down) { this.blurred.push([slot, path]); path = 'first/' + path }
    const t = await this.assets.image(path, { mips: false }), src = t.image as any
    for (let j = 0; j < 3; j++) for (let i = 0; i < 4; i++) { const b = await createImageBitmap(src, i * S, j * S, S, S, { colorSpaceConversion: 'none', premultiplyAlpha: 'none', ...(down ? { resizeWidth: TEX, resizeHeight: TEX, resizeQuality: 'medium' as const } : {}) }); this.surf.image(this.extra + slot * 12 + j * 4 + i, b); b.close(); if (again) await new Promise(r => requestAnimationFrame(r)) }
    src.close?.(); t.dispose(); (this.assets as any).forget?.(path + '|00false'); this.uniforms.uGMask.value |= 1 << slot
  }

  private blurred: [number, string][] = []
  /** The masks in full, in place of the small copies. */
  async masks(): Promise<void> { for (const [s, p] of this.blurred.splice(0)) await this.mask(s, p, true) }

  /** The coarsest level, which covers everything. */
  async loadBase(progress: (f: number) => void): Promise<void> {
    const L = this.index.levels[2], jobs: Promise<void>[] = []; let done = 0
    for (let jz = 0; jz < L.ny; jz++) for (let ix = 0; ix < L.nx; ix++) {
      const p: Page = { key: `2/${ix}_${jz}`, L: 2, ix, jz, layer: MAX0 + MAX1 + jz * L.nx + ix, fade: 1, ready: false, dist: 0, used: 0 }
      this.pages.set(p.key, p); jobs.push(this.fetch(p).then(() => { p.fade = 1; this.write(p); progress(++done / 42) }))
    }
    await Promise.all(jobs)
  }

  /** Pages that came as small copies (gen/first), and how many levels those lack. */
  private low = new Set<Page>(); private down = 0
  /** Behind the first picture: the usual files in place of the small ones, the nearest first, and then the finest levels open slowly. */
  async sharpen(rest: () => Promise<void> | void): Promise<void> {
    if (!this.down) return; const all = [...this.low].sort((a, b) => a.L - b.L || a.dist - b.dist), one = async () => { for (let p = all.shift(); p; p = all.shift()) { if (this.pages.get(p.key) === p) await this.fetch(p, true); await rest() } }
    await Promise.all([one(), one(), one(), one()]); this.low.clear(); const from = this.down; this.down = 0; await comeIn(k => this.alb?.finest(from * (1 - k)), 1.6)
  }
  /** Class numbers and distances: whole dots, never a mean of two. */
  private async small(b: ImageBitmap): Promise<ImageBitmap> { if (b.width >= TEX) return b; const q = await createImageBitmap(b, { resizeWidth: TEX, resizeHeight: TEX, resizeQuality: 'pixelated', colorSpaceConversion: 'none', premultiplyAlpha: 'none' }); b.close(); return q }
  private async fetch(p: Page, again = false): Promise<void> {
    const L = this.index.levels[p.L], f = `${p.L}/${p.ix}_${L.ny - 1 - p.jz}`; this.flight++
    try {
      const a = this.assets as any, sf = `${this.dir.surf}/${f}.webp`, cf = `${this.dir.albedo}/${f}.ktx2`, ds = again ? 0 : a.small?.(sf) ?? 0, dc = again ? 0 : a.small?.(cf) ?? 0
      const [s, c] = await Promise.all([this.assets.image((ds ? 'first/' : '') + sf, { mips: false }), this.assets.ktx2((dc ? 'first/' : '') + cf)])
      if (ds) s.image = await this.small(s.image as any)
      this.alb ??= this.makeAlbedo(c, dc); if (dc) { this.low.add(p); if (this.down < dc) { this.down = dc; this.alb.finest(dc) } }
      if (this.pages.get(p.key) === p) { this.surf.image(p.layer, s.image as any); this.alb.compressed(p.layer, c, dc); p.ready = true }
      ;(s.image as any)?.close?.(); s.dispose(); c.dispose()
      for (const q of ['', 'first/']) { a.forget?.(q + cf); a.forget?.(q + sf + '|000'); a.forget?.(q + sf + '|00false') }
    } catch (e: any) { this.broken.add(p.key); console.warn('[terrain]', e.message) } finally { this.flight-- }
  }

  private makeAlbedo(c: THREE.CompressedTexture, down = 0): LayerStore {
    const gl = this.r.getContext() as WebGL2RenderingContext, plain = (c.format as number) === THREE.RGBAFormat
    const s = new LayerStore(this.r, MAX0 + MAX1 + 42, plain ? gl.SRGB8_ALPHA8 : SRGB[c.format as number] ?? (c.format as number), Math.min(10, c.mipmaps!.length + down), TEX, { linear: true, aniso: 8 })
    this.uniforms.uGAlb.value = s.tex; return s
  }

  private write(p: Page): void {
    const L = this.index.levels[p.L], i = this.base[p.L] + p.jz * L.nx + p.ix, v = p.ready ? p.layer | (Math.round(p.fade * 255) << 8) : 255, s = (i & 1) * 16
    this.table[i >> 1] = (this.table[i >> 1] & ~(0xffff << s)) | (v << s)
  }

  /** Metres from the eye to a tile. */
  private dist(L: TileLevel, ix: number, jz: number, e: THREE.Vector3): number {
    const x0 = -1500 + ix * L.size, z0 = -1500 + jz * L.size, dx = Math.max(x0 - e.x, 0, e.x - x0 - L.size), dz = Math.max(z0 - e.z, 0, e.z - z0 - L.size)
    const t = this.index.tiles[`${L.id}/${ix}_${L.ny - 1 - jz}`], y = t ? [t[0], t[1]] : (h => [h, h])(this.heightAt(x0 + L.size / 2, z0 + L.size / 2)), dy = Math.max(y[0] - e.y, 0, e.y - y[1])
    return Math.hypot(dx, dy, dz)
  }

  update(eye: THREE.Vector3, dt: number): void {
    this.frame++; this.uniforms.uGEye.value.copy(eye); this.want = 0
    for (const lv of [0, 1]) {
      const L = this.index.levels[lv], end = this.reach.r[lv ? 3 : 1], cap = this.reach.cap[lv], near: [number, number, number][] = []
      const a = Math.max(0, Math.floor((eye.x + 1500 - end) / L.size)), b = Math.min(L.nx - 1, Math.floor((eye.x + 1500 + end) / L.size)), c = Math.max(0, Math.floor((eye.z + 1500 - end) / L.size)), d = Math.min(L.ny - 1, Math.floor((eye.z + 1500 + end) / L.size))
      for (let jz = c; jz <= d; jz++) for (let ix = a; ix <= b; ix++) { let q = this.dist(L, ix, jz, eye); if (pace17.speed > 3) q = Math.min(q, this.dist(L, ix, jz, ahead) + 8); if (q < end) near.push([q, ix, jz]) }
      near.sort((p, q) => p[0] - q[0]); near.length = Math.min(near.length, cap)
      for (const [q, ix, jz] of near) {
        const key = `${lv}/${ix}_${jz}`; let p = this.pages.get(key)
        if (this.broken.has(key)) continue
        if (!p) {
          this.want++
          if (this.flight >= (pace.walking ? 8 : 90)) continue      // behind the loading picture all at once
          let layer = this.free[lv].pop()
          if (layer === undefined) { // take the one not seen for longest
            let old: Page | null = null; for (const o of this.pages.values()) if (o.L === lv && o.used < this.frame - 2 && (!old || o.used < old.used || (o.used === old.used && o.dist > old.dist))) old = o
            if (!old) continue
            this.pages.delete(old.key); layer = old.layer; old.ready = false; this.write(old)
          }
          p = { key, L: lv, ix, jz, layer, fade: 0, ready: false, dist: q, used: this.frame }; this.pages.set(key, p); void this.fetch(p)
        } else if (!p.ready) this.want++
        p.used = this.frame; p.dist = q
        if (p.ready && p.fade < 1) { p.fade = pace.walking ? Math.min(1, p.fade + Math.max(dt, 1 / 60) * 3) : 1; this.write(p); if (p.fade < 1) this.want++ }
      }
    }
  }
  /** Tiles still missing or fading in for the current eye. */
  pending(): number { return this.want }
  dispose(): void { this.surf.dispose(); this.alb?.dispose() }
}

export const PAGES_GLSL = /* glsl */`
#ifndef GROUND_PAGES_GLSL
#define GROUND_PAGES_GLSL
uniform highp sampler2DArray uGSurf, uGAlb;
uniform uvec4 uGPage[${Math.ceil((28 * 24 + 14 * 12 + 42) / 8)}];
uniform vec3 uGEye; uniform vec4 uGRange; uniform int uGMask;
/** Layer and fade of a tile (x = layer or -1, y = fade), and the texel position in it (zw). */
vec4 gPage(int L, vec2 xz) {
  float size = L == 0 ? 125. : L == 1 ? 250. : 500.; int nx = L == 0 ? 28 : L == 1 ? 14 : 7, ny = L == 0 ? 24 : L == 1 ? 12 : 6, base = L == 0 ? 0 : L == 1 ? 672 : 840;
  vec2 q = (xz + 1500.) / size; ivec2 c = clamp(ivec2(floor(q)), ivec2(0), ivec2(nx - 1, ny - 1)); int i = base + c.y * nx + c.x;
  uint e = (uGPage[i >> 3][(i >> 1) & 3] >> uint((i & 1) * 16)) & 0xffffu; uint l = e & 255u;
  return vec4(l == 255u ? -1. : float(l), l == 255u ? 0. : float(e >> 8) / 255., clamp(q - vec2(c), 0., 1.) * 500. + 6.);
}
vec3 gAlbAt(vec4 p, float px, vec2 dx, vec2 dy) { float k = 1. / (px * 512.); return textureGrad(uGAlb, vec3(p.zw / 512., p.x), dx * k, dy * k).rgb; }
/** Albedo of the ground from the aerial survey, linear. D: metres to the eye. dx, dy: screen derivatives of xz. */
vec3 gAlbedo(vec2 xz, float D, vec2 dx, vec2 dy) {
  vec4 p; vec3 c = vec3(0.); float left = 1., w = 1. - smoothstep(uGRange.x, uGRange.y, D);
  if (w > 0.) { p = gPage(0, xz); w *= p.y; if (w > 0.) { c += w * gAlbAt(p, .25, dx, dy); left -= w; } }
  if (left > .003) { w = 1. - smoothstep(uGRange.z, uGRange.w, D); if (w > 0.) { p = gPage(1, xz); w *= p.y * left; if (w > 0.) { c += w * gAlbAt(p, .5, dx, dy); left -= w; } } }
  if (left > .003) { p = gPage(2, xz); c += left * gAlbAt(p, 1., dx, dy); }
  return c;
}
/** Whole-campus masks, see geo/ground-look/masks.py. set 0: colour of fallen leaves (square root) and how many; set 1: canopy, evergreen share, hollows, oak share. */
vec4 gMask(int set, vec2 xz) {
  if ((uGMask & (1 << set)) == 0) return vec4(0.);
  vec2 q = (xz + 1500.) / 1000., c = clamp(floor(q), vec2(0.), vec2(3., 2.)); return textureLod(uGSurf, vec3(((q - c) * 500. + 6.) / 512., float(${MAX0 + MAX1 + 42} + set * 12) + c.y * 4. + c.x), 0.);
}
struct GSurf { int a, b; float d; vec2 n; };   // class here, class across the nearest edge, metres to that edge (2.55 at most), direction from the edge into this class
/** What the ground is made of at xz. */
GSurf gSurf(vec2 xz, float D) {
  int L = 2; vec4 p = vec4(-1.);
  if (D < mix(uGRange.x, uGRange.y, .5)) { p = gPage(0, xz); if (p.y > .5) L = 0; }
  if (L == 2 && D < mix(uGRange.z, uGRange.w, .5)) { p = gPage(1, xz); if (p.y > .5) L = 1; }
  if (L == 2) p = gPage(2, xz);
  float px = L == 0 ? .25 : L == 1 ? .5 : 1.;
  vec2 t = p.zw - .5; ivec2 i = ivec2(floor(t)); vec2 f = t - vec2(i); int l = int(p.x + .5);
  vec3 s0 = texelFetch(uGSurf, ivec3(i, l), 0).rgb * 255., s1 = texelFetch(uGSurf, ivec3(i + ivec2(1, 0), l), 0).rgb * 255., s2 = texelFetch(uGSurf, ivec3(i + ivec2(0, 1), l), 0).rgb * 255., s3 = texelFetch(uGSurf, ivec3(i + ivec2(1, 1), l), 0).rgb * 255.;
  vec4 c = floor(vec4(s0.x, s1.x, s2.x, s3.x) + .5), o = floor(vec4(s0.y, s1.y, s2.y, s3.y) + .5), d = vec4(s0.z, s1.z, s2.z, s3.z) * .01, w = vec4((1. - f.x) * (1. - f.y), f.x * (1. - f.y), (1. - f.x) * f.y, f.x * f.y);
  vec4 m = vec4(dot(w, vec4(equal(c, vec4(c.x)))), dot(w, vec4(equal(c, vec4(c.y)))), dot(w, vec4(equal(c, vec4(c.z)))), dot(w, vec4(equal(c, vec4(c.w)))));
  float best = max(max(m.x, m.y), max(m.z, m.w)), A = best == m.x ? c.x : best == m.y ? c.y : best == m.z ? c.z : c.w;
  vec4 is = vec4(equal(c, vec4(A))), v = mix(-d, d, is);
  GSurf r; r.d = dot(w, v); r.n = vec2(mix(v.y - v.x, v.w - v.z, f.y), mix(v.z - v.x, v.w - v.y, f.x)) / px;
  // The other class: from a neighbour that is not A, else what the nearest texel of A names.
  vec4 no = w * (1. - is), ow = w * is; float B, k = max(max(no.x, no.y), max(no.z, no.w));
  if (k > 0.) B = k == no.x ? c.x : k == no.y ? c.y : k == no.z ? c.z : c.w;
  else { k = max(max(ow.x, ow.y), max(ow.z, ow.w)); B = k == ow.x ? o.x : k == ow.y ? o.y : k == ow.z ? o.z : o.w; }
  if (r.d < 0.) { float q = A; A = B; B = q; r.d = -r.d; r.n = -r.n; }
  r.a = int(A); r.b = int(B); return r;
}
#endif
`
