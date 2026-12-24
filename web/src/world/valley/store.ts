// The valley's maps on the GPU. Big single textures, filled tile by tile straight through WebGL, so that rays can cross them without seams.
import * as THREE from 'three'
import type { Assets } from '../../core/types'
import { FarGround } from './shape'
import { pace } from '../../core/uploads'

const drawn = (): Promise<unknown> | void => { if (pace.walking) return new Promise(r => requestAnimationFrame(r)) }

export interface ValleyIndex {
  version: number; stamp: number; levels: Record<'L0' | 'L1' | 'L2', [number, number, number, number]>; z0: number; zs: number
  trees: number[]; core: number[]; tile: number; colour: string[]; canopy: string[]; mesh: number[][]
}

const SRGB: Record<number, number> = { 36492: 36493, 37808: 37840, 37492: 37493, 37496: 37497, 36196: 37493, 33776: 35916, 33777: 35917, 33778: 35918, 33779: 35919 }

/** One texture made by hand. */
export class Tex {
  tex = new THREE.ExternalTexture()
  handle: WebGLTexture
  gl: WebGL2RenderingContext
  readonly target: number
  constructor(private r: THREE.WebGLRenderer, readonly w: number, readonly h: number, readonly layers: number, readonly internal: number, readonly levels: number, o: { aniso?: number; linear?: boolean } = {}) {
    const gl = this.gl = r.getContext() as WebGL2RenderingContext, T = this.target = layers ? gl.TEXTURE_2D_ARRAY : gl.TEXTURE_2D
    this.handle = gl.createTexture()!; this.bind()
    if (layers) gl.texStorage3D(T, levels, internal, w, h, layers); else gl.texStorage2D(T, levels, internal, w, h)
    const lin = o.linear !== false
    gl.texParameteri(T, gl.TEXTURE_MAG_FILTER, lin ? gl.LINEAR : gl.NEAREST); gl.texParameteri(T, gl.TEXTURE_MIN_FILTER, levels > 1 ? gl.LINEAR_MIPMAP_LINEAR : lin ? gl.LINEAR : gl.NEAREST)
    gl.texParameteri(T, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(T, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); gl.texParameteri(T, gl.TEXTURE_MAX_LEVEL, levels - 1)
    const ext = gl.getExtension('EXT_texture_filter_anisotropic')
    if (ext && o.aniso) gl.texParameterf(T, ext.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(o.aniso, gl.getParameter(ext.MAX_TEXTURE_MAX_ANISOTROPY_EXT)))
    this.unbind(); this.tex.sourceTexture = this.handle as any
  }
  bind(): void {
    const s = this.r.state as any, gl = this.gl; s.activeTexture(gl.TEXTURE0); s.bindTexture(this.target, this.handle)
    const p = (k: number, v: any) => (s.pixelStorei ? s.pixelStorei(k, v) : gl.pixelStorei(k, v))
    p(gl.UNPACK_FLIP_Y_WEBGL, false); p(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); p(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); p(gl.UNPACK_ALIGNMENT, 1)
    p(gl.UNPACK_ROW_LENGTH, 0); p(gl.UNPACK_IMAGE_HEIGHT, 0); p(gl.UNPACK_SKIP_PIXELS, 0); p(gl.UNPACK_SKIP_ROWS, 0); p(gl.UNPACK_SKIP_IMAGES, 0)
  }
  unbind(): void { (this.r.state as any).unbindTexture() }
  put(x: number, y: number, w: number, h: number, format: number, type: number, data: any, layer = 0): void {
    const gl = this.gl; this.bind()
    if (this.layers) gl.texSubImage3D(this.target, 0, x, y, layer, w, h, 1, format, type, data)
    else gl.texSubImage2D(this.target, 0, x, y, w, h, format, type, data)
    this.unbind()
  }
  /** A KTX2 picture with its mips. x and y in texels of level 0, multiples of 4 on every level used. */
  compressed(t: THREE.CompressedTexture, x = 0, y = 0): void {
    const gl = this.gl; this.bind(); const plain = (t.format as number) === THREE.RGBAFormat
    t.mipmaps!.slice(0, this.levels).forEach((m: any, i) => {
      if (this.layers) plain ? gl.texSubImage3D(this.target, i, 0, 0, 0, m.width, m.height, this.layers, gl.RGBA, gl.UNSIGNED_BYTE, m.data) : gl.compressedTexSubImage3D(this.target, i, 0, 0, 0, m.width, m.height, this.layers, this.internal, m.data)
      else plain ? gl.texSubImage2D(this.target, i, x >> i, y >> i, m.width, m.height, gl.RGBA, gl.UNSIGNED_BYTE, m.data) : gl.compressedTexSubImage2D(this.target, i, x >> i, y >> i, m.width, m.height, this.internal, m.data)
    })
    this.unbind()
  }
  /** Level 0, square, a slice a frame while people walk: in one go 18 MB hold a frame up. */
  async rows(n: number, format: number, type: number, data: any, layer = 0): Promise<void> {
    const step = pace.walking ? Math.max(64, Math.floor(1.2e6 / (n * data.BYTES_PER_ELEMENT))) : n
    for (let y = 0; y < n; y += step) { const h = Math.min(step, n - y); this.put(0, y, n, h, format, type, data.subarray(y * n, (y + h) * n), layer); if (pace.walking) await drawn() }
  }
  /** The same for a KTX2 picture that fills the texture. */
  async compressedSlow(t: THREE.CompressedTexture): Promise<void> {
    if (!pace.walking || (t.format as number) === THREE.RGBAFormat) return this.compressed(t)
    const gl = this.gl, L = Math.max(1, this.layers); let sent = 0
    for (const [i, m] of (t.mipmaps!.slice(0, this.levels) as any[]).entries()) {
      const rows = Math.ceil(m.height / 4), one = m.data.byteLength / L / rows, most = Math.max(1, Math.floor(1.2e6 / one))
      for (let l = 0; l < L; l++) for (let y = 0; y < rows; y += most) {
        const k = Math.min(most, rows - y), h = Math.min(k * 4, m.height - y * 4), at = m.data.subarray((l * rows + y) * one, (l * rows + y + k) * one); this.bind()
        if (this.layers) gl.compressedTexSubImage3D(this.target, i, 0, y * 4, l, m.width, h, 1, this.internal, at); else gl.compressedTexSubImage2D(this.target, i, 0, y * 4, m.width, h, this.internal, at)
        this.unbind(); if ((sent += at.byteLength) > 1e6) { sent = 0; await drawn() }
      }
    }
  }
  mips(): void { this.bind(); this.gl.generateMipmap(this.target); this.unbind() }
  dispose(): void { this.gl.deleteTexture(this.handle) }
}

class Pool {
  private w: Worker[] = []; private next = 0; private wait = new Map<number, { ok: (v: any) => void; no: (e: any) => void }>(); private id = 0
  constructor(n: number) {
    for (let i = 0; i < n; i++) {
      const k = new Worker(new URL('./decode.worker.ts', import.meta.url), { type: 'module' })
      k.onmessage = e => { const j = this.wait.get(e.data.id)!; this.wait.delete(e.data.id); e.data.error ? j.no(new Error(e.data.error)) : j.ok(e.data) }
      k.onerror = e => { for (const j of this.wait.values()) j.no(new Error('valley worker: ' + e.message)); this.wait.clear() }
      this.w.push(k)
    }
  }
  run(m: any, t: Transferable[]): Promise<any> { const id = ++this.id; return new Promise((ok, no) => { this.wait.set(id, { ok, no }); this.w[this.next++ % this.w.length].postMessage({ ...m, id }, t) }) }
  end(): void { this.w.forEach(k => k.terminate()) }
}

const dummy = () => { const t = new THREE.DataTexture(new Uint8Array([90, 90, 90, 255]), 1, 1); t.needsUpdate = true; return t }
const LOG = (n: number) => Math.floor(Math.log2(n)) + 1

export class ValleyStore {
  uniforms: Record<string, THREE.IUniform>
  ground: FarGround
  hull: { pos: Float32Array; idx: Uint16Array }[] = []
  waiting = 0
  private tex: Record<string, Tex> = {}
  private rows = new Int32Array(12)
  private dirty = false
  private pool = new Pool(3)
  readonly tiles: number

  constructor(private r: THREE.WebGLRenderer, private assets: Assets, readonly index: ValleyIndex) {
    this.tiles = 12288 / index.tile; this.ground = new FarGround(index.z0, index.zs)
    const L = index.levels, v = (l: number[], n: number) => new THREE.Vector4(l[0], l[3], 1 / (l[2] - l[0]), (l[2] - l[0]) / n)
    const none = { value: null as THREE.Texture | null }
    this.uniforms = {
      vG0: { ...none }, vG12: { ...none }, vC0: { ...none }, vC1: { ...none }, vC2: { ...none }, vA0: { ...none }, vA12: { ...none }, vK0: { ...none }, vK1: { ...none }, vS: { ...none }, vM: { ...none },
      vL: { value: [v(L.L0, 6144), v(L.L1, 4096), v(L.L2, 4096)] }, vHave: { value: this.rows }, vNew: { value: new Int32Array(12) }, vCome: { value: 1 }, vShow: { value: 0 }, vTrees: { value: new THREE.Vector4(index.trees[0], index.trees[1], index.trees[2], index.trees[3]) },
    }
  }

  private url(p: string): string { return `valley/${p}?v=${this.index.stamp}` }
  private forget(p: string): void { (this.assets as any).forget?.(p) }

  private async height(name: string, n: number): Promise<{ q: Uint16Array; h: Uint16Array }> {
    const buf = await this.assets.bin(this.url(name + '.bin.z')); return this.pool.run({ kind: 'height', buf, n, z0: this.index.z0, zs: this.index.zs }, [buf])
  }
  private async picture(p: string): Promise<ImageBitmap> {
    const t = await this.assets.image(this.url(p), { mips: false }), b = t.image as ImageBitmap; for (const k of [`${this.url(p)}|000`]) this.forget(k)
    return b
  }

  /** The canopy pictures, in the size the map has: small machines get files of half size. */
  private async grey(p: string): Promise<Uint8Array> { const buf = await this.assets.bin(this.url(p)); return (await this.pool.run({ kind: 'grow', buf, n: 4096 }, [buf])).out }

  /** Everything the first picture needs: ground, coarse canopy and colour, the hull. */
  async base(progress: (f: number) => void): Promise<void> {
    const gl = this.r.getContext() as WebGL2RenderingContext, L = this.index.levels, t = this.tex; let done = 0; const step = <T>(p: Promise<T>) => p.then(v => { progress(++done / 11); return v })
    gl.getExtension('EXT_color_buffer_float'); gl.getExtension('EXT_color_buffer_half_float')
    t.g12 = new Tex(this.r, 2048, 2048, 2, gl.R16F, LOG(2048)); t.g0 = new Tex(this.r, 3072, 3072, 0, gl.R16F, LOG(3072)); t.c0 = new Tex(this.r, 6144, 6144, 0, gl.R8, LOG(6144)); t.c1 = new Tex(this.r, 4096, 4096, 0, gl.R8, LOG(4096)); t.c2 = new Tex(this.r, 4096, 4096, 0, gl.R8, LOG(4096))
    t.m = new Tex(this.r, 3072, 1024, 0, gl.R8, 1, { linear: false })
    const c1 = step(this.grey('c1.webp')), c2 = step(this.grey('c2.webp')), sk = this.picture('m.webp')
    const G = Promise.all([step(this.height('g0', 3072)), step(this.height('g1', 2048)), step(this.height('g2', 2048))])
    const packed = (p: string, name: string, w: number, layers: number, drop = 0) => step(this.assets.ktx2(this.url(p))).then(async k => {
      const has = (k.image as any).width as number; w >>= drop; for (let q = has; q > w; q >>= 1) k.mipmaps = k.mipmaps!.slice(1) as any; w = Math.min(w, has)     // the file may already come without its finest levels
      const f = new THREE.WebGLUtils(gl, (this.r as any).extensions).convert(k.format as any, k.colorSpace as any) as number, internal = (k.format as number) === THREE.RGBAFormat ? (k.colorSpace === THREE.SRGBColorSpace ? gl.SRGB8_ALPHA8 : gl.RGBA8) : f
      const x = t[name] = new Tex(this.r, w, w, layers, internal, Math.min(k.mipmaps!.length, LOG(w)), { aniso: 8 }); await x.compressedSlow(k); this.forget(this.url(p)); k.dispose(); return x
    })
    const A = packed('a12.ktx2', 'a12', 4096, 2), K = Promise.all([packed('k0.ktx2', 'k0', 3072, 0), packed('k1.ktx2', 'k1', 2048, 0)]), S = packed('s.ktx2', 's', 2048, 12, 1)
    const M = step(this.assets.bin(this.url('mesh.bin.z'))).then(buf => this.pool.run({ kind: 'mesh', buf, head: this.index.mesh }, [buf]))
    const [g0, g1, g2] = await G
    await t.g0.rows(3072, gl.RED, gl.HALF_FLOAT, g0.h); await t.g12.rows(2048, gl.RED, gl.HALF_FLOAT, g1.h, 0); await t.g12.rows(2048, gl.RED, gl.HALF_FLOAT, g2.h, 1); t.g0.mips(); await drawn(); t.g12.mips()
    this.ground.add(L.L0[0], L.L0[3], L.L0[2] - L.L0[0], 3072, g0.q); this.ground.add(L.L1[0], L.L1[3], L.L1[2] - L.L1[0], 2048, g1.q); this.ground.add(L.L2[0], L.L2[3], L.L2[2] - L.L2[0], 2048, g2.q)
    const b1 = await c1, b2 = await c2, bm = await sk; t.m.put(0, 0, 3072, 1024, gl.RED, gl.UNSIGNED_BYTE, bm); bm.close()
    await t.c1.rows(4096, gl.RED, gl.UNSIGNED_BYTE, b1); await t.c2.rows(4096, gl.RED, gl.UNSIGNED_BYTE, b2); t.c1.mips(); await drawn(); t.c2.mips(); await drawn()
    this.seed(); await drawn(); await A; await K; await S; this.hull = (await M).out
    const u = this.uniforms; u.vG0.value = t.g0.tex; u.vG12.value = t.g12.tex; u.vC0.value = t.c0.tex; u.vC1.value = t.c1.tex; u.vC2.value = t.c2.tex; u.vA12.value = t.a12.tex; u.vK0.value = t.k0.tex; u.vK1.value = t.k1.tex; u.vS.value = t.s.tex; u.vM.value = t.m.tex; u.vA0.value = dummy()
  }

  /** The 2 m canopy starts as a copy of the 8 m one, so that nothing is ever missing. */
  private seed(): void {
    const L = this.index.levels, gl = this.r.getContext() as WebGL2RenderingContext, st = this.r.state as any, x = (L.L0[0] - L.L1[0]) / 8, y = (L.L1[3] - L.L0[3]) / 8, n = (L.L0[2] - L.L0[0]) / 8
    const a = gl.createFramebuffer()!, b = gl.createFramebuffer()!
    st.bindFramebuffer(gl.READ_FRAMEBUFFER, a); gl.framebufferTexture2D(gl.READ_FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, this.tex.c1.handle, 0)
    st.bindFramebuffer(gl.DRAW_FRAMEBUFFER, b); gl.framebufferTexture2D(gl.DRAW_FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, this.tex.c0.handle, 0)
    gl.blitFramebuffer(x, y, x + n, y + n, 0, 0, 6144, 6144, gl.COLOR_BUFFER_BIT, gl.LINEAR)
    st.bindFramebuffer(gl.READ_FRAMEBUFFER, null); st.bindFramebuffer(gl.DRAW_FRAMEBUFFER, null); st.bindFramebuffer(gl.FRAMEBUFFER, null); gl.deleteFramebuffer(a); gl.deleteFramebuffer(b)
    this.r.setRenderTarget(this.r.getRenderTarget()); this.tex.c0.mips()
  }

  /** Fine tiles, in groups: the slopes to the west first, for that is where one looks out of the quad, then what is nearest. A group arrives unseen and then fades in, so no patch of trees jumps out of the hill. */
  async fine(eye: () => THREE.Vector3): Promise<void> {
    const gl = this.r.getContext() as WebGL2RenderingContext, T = this.index.tile, [X0, , , Y1] = this.index.levels.L0, t = this.tex, u = this.uniforms, C = new Set(this.index.canopy), A = new Set(this.index.colour)
    const left = [...new Set([...C, ...A])].map(n => { const [c, r] = n.split('_').map(Number); return { n, c, r, x: X0 + (c + 0.5) * T, z: -(Y1 - (r + 0.5) * T) } })
    this.waiting = C.size + A.size
    const get = async (j: { n: string; c: number; r: number }, k: 'c' | 'a') => {
      try {
        if (k === 'c') { const n = T / 2, p = await this.picture(`c/${j.n}.webp`); t.c0.put(j.c * n, j.r * n, n, n, gl.RED, gl.UNSIGNED_BYTE, p); p.close(); this.dirty = true }
        else {
          const p = this.url(`a/${j.n}.ktx2`), q = await this.assets.ktx2(p)
          if (!t.a0) { const f = new THREE.WebGLUtils(gl, (this.r as any).extensions).convert(q.format as any, q.colorSpace as any) as number; t.a0 = new Tex(this.r, 6144, 6144, 0, (q.format as number) === THREE.RGBAFormat ? gl.SRGB8_ALPHA8 : f, 8, { aniso: 8 }); this.uniforms.vA0.value = t.a0.tex }
          q.mipmaps = q.mipmaps!.slice(1) as any; t.a0.compressed(q, j.c * T / 2, j.r * T / 2)      // 2 m a texel: the nearest of this land is 600 m away. The finest level took 150 MB more
          this.forget(p); q.dispose(); this.rows[j.r] |= 1 << j.c
        }
      } catch (err: any) { console.warn('[valley]', k, j.n, err?.message ?? err) }
      this.waiting--
    }
    while (left.length) {
      const e = eye(), far = (j: { x: number; z: number }) => Math.hypot(j.x - e.x, j.z - e.z) + (j.x < -1000 ? 0 : 5000); left.sort((a, b) => far(a) - far(b))
      const group = left.splice(0, 18), fresh = u.vNew.value as Int32Array; u.vCome.value = 0; for (const j of group) fresh[j.r] |= 1 << j.c
      const jobs = group.flatMap(j => [...(C.has(j.n) ? [() => get(j, 'c')] : []), ...(A.has(j.n) ? [() => get(j, 'a')] : [])]), one = async () => { for (let q = jobs.shift(); q; q = jobs.shift()) await q() }
      await Promise.all([one(), one(), one(), one(), one(), one()]); this.flush()
      const t0 = performance.now(); for (;;) { const k = Math.min(1, (performance.now() - t0) / 2000); u.vCome.value = k * k * (3 - 2 * k); if (k >= 1) break; await new Promise(z => requestAnimationFrame(z)) }
      fresh.fill(0)
    }
    this.pool.end()
  }
  private last = 0
  /** Rebuilds the canopy's mips after new tiles, a few times a second at most. */
  flush(now = Infinity): void { if (this.dirty && now - this.last > 0.4) { this.tex.c0.mips(); this.dirty = false; this.last = now } }
  dispose(): void { Object.values(this.tex).forEach(x => x.dispose()); this.pool.end() }
}
