// Shared tables (materials, baked light, shadow levels, ground pages) go to a shader only when they have changed for that shader.
// three.js sends every array again for every material it draws with: 7 ms of page time a frame on the quad. It skips a uniform whose `needsUpdate` is false,
// so the tables answer that question themselves. Only for objects that one name in a shader always means: a second object under the same name would go stale.
import * as THREE from 'three'

interface Table { value: any; flat: Float32Array | Uint32Array; version: number; sent: WeakMap<object, number> }
type Floats = ArrayLike<number>

export class Uploads {
  private list = new Map<THREE.IUniform, Table>()
  private program: object = {}
  constructor(r: THREE.WebGLRenderer) {
    const st = r.state as any, use = st.useProgram; st.useProgram = (p: any) => { if (p) this.program = p; return use.call(st, p) }
  }

  /** Takes every array in these uniforms under its care. Safe to call again with the same ones. */
  add(u: Record<string, THREE.IUniform>): void {
    for (const k in u) {
      const o = u[k] as any, v = o?.value; if (this.list.has(o) || !(Array.isArray(v) || ArrayBuffer.isView(v)) || (v as any).length < 2) continue
      const first = (v as any)[0]; if (typeof first !== 'number' && typeof first?.toArray !== 'function' || first?.isTexture) continue
      const n = typeof first === 'number' ? (v as any).length : (v as any).length * first.toArray([]).length
      const t: Table = { value: v, flat: v instanceof Uint32Array ? new Uint32Array(n) : new Float32Array(n), version: 1, sent: new WeakMap() }; this.read(t, v)
      this.list.set(o, t)
      Object.defineProperty(o, 'needsUpdate', { configurable: true, enumerable: false, get: () => { const p = this.program; if (t.value === o.value && t.sent.get(p) === t.version) return false; if (t.value !== o.value) { t.value = o.value; t.version++ } t.sent.set(p, t.version); return true } })
    }
  }

  /** Copies the table, true if anything in it is new. */
  private read(t: Table, v: any): boolean {
    const f = t.flat; let hit = false, i = 0
    if (typeof v[0] === 'number') { for (; i < f.length; i++) { const x = (v as Floats)[i]; if (f[i] !== x) { const was = f[i]; f[i] = x; if (f[i] !== was) hit = true } } return hit }
    for (let k = 0; k < v.length; k++) { const n = v[k].toArray(TMP).length as number; for (let j = 0; j < n; j++, i++) { const was = f[i]; f[i] = TMP[j]; if (f[i] !== was) hit = true } }
    return hit
  }

  /** Before anything is drawn from new values: looks which tables have changed. */
  check(): void { for (const [o, t] of this.list) if (this.read(t, o.value)) t.version++ }
}
const TMP: number[] = []

const waiting: Record<string, THREE.IUniform>[] = []
/** For whoever owns tables that many materials share: call once with their uniforms. */
export function shareTables(u: Record<string, THREE.IUniform>): void { waiting.push(u) }
export function takeShared(up: Uploads): void { while (waiting.length) up.add(waiting.pop()!) }

/** True once somebody walks about: from then on big things go to the card in small pieces. Behind the loading picture they may hurry. Set by the engine. */
export const pace = { walking: false }
/** Settles behind the first picture, `after` ms later. For what one does not miss in it, or what may come in softly. Everything at once made seven slow frames in the first second, so each has its turn. */
export const behindFirst = (ctx: { on(e: 'near', f: () => void): unknown }, after = 0): Promise<void> => new Promise(ok => { ctx.on('near', () => { setTimeout(ok, after) }) })
/** 0 to 1 over some seconds, once a frame. */
export async function comeIn(put: (v: number) => void, seconds = 2.5): Promise<void> { const t0 = performance.now(); for (;;) { const k = Math.min(1, (performance.now() - t0) / 1000 / seconds); put(k * k * (3 - 2 * k)); if (k >= 1) return; await new Promise(r => requestAnimationFrame(r)) } }
/** Sends a texture array a few layers a frame. Give it to materials only when this is done. */
export async function sendLayers(r: THREE.WebGLRenderer, t: THREE.Texture, walking = 1, hurry = 12): Promise<void> {
  const a = t as THREE.CompressedArrayTexture, n = (a.image as any)?.depth ?? 1; if (!a.layerUpdates || n < 2) { r.initTexture(t); return }
  const done = a.onUpdate; a.onUpdate = null
  for (let i = 0; i < n;) { const k = Math.min(n, i + (pace.walking ? walking : hurry)); for (; i < k; i++) a.addLayerUpdate(i); if (i === n) a.onUpdate = done; a.needsUpdate = true; r.initTexture(a); if (i < n) await new Promise(q => requestAnimationFrame(q)) }
}

let feed: { scene: THREE.Scene; cam: THREE.Camera; to: THREE.WebGLRenderTarget; dot: THREE.BufferAttribute; mat: THREE.Material } | null = null
/** Bytes handed over since the last breath: small arrays share a frame. */
let sent = 0
/** Puts the arrays of a big mesh on the card one a frame, before it is shown. three.js would send all of them in the frame that draws it first: 100 to 170 ms for a landmark close by. */
export async function sendGeometry(r: THREE.WebGLRenderer, g: THREE.BufferGeometry): Promise<void> {
  feed ??= { scene: new THREE.Scene(), cam: new THREE.Camera(), to: new THREE.WebGLRenderTarget(1, 1, { depthBuffer: false }), dot: new THREE.BufferAttribute(new Float32Array(9), 3), mat: new THREE.MeshBasicMaterial({ colorWrite: false, depthTest: false, depthWrite: false }) }
  const F = feed, send = (key: string | null, a: THREE.BufferAttribute) => {
    // A stand-in with this one array and nothing to draw. Freed at once, but without its arrays: with them it would take them off the card again, and left alone it would hold them there after the thing itself is gone.
    const q = new THREE.BufferGeometry(); q.setAttribute('position', F.dot); if (key === null) q.setIndex(a); else q.setAttribute(key === 'position' ? 'big' : key, a); q.setDrawRange(0, 0); const m = new THREE.Mesh(q, F.mat); m.frustumCulled = false; F.scene.add(m)
    const old = r.getRenderTarget(), auto = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false; r.setRenderTarget(F.to); try { r.render(F.scene, F.cam) } finally { r.setRenderTarget(old); r.shadowMap.autoUpdate = auto; F.scene.remove(m); for (const n of Object.keys(q.attributes)) q.deleteAttribute(n); q.setIndex(null); q.dispose() }
  }
  const list: [string | null, THREE.BufferAttribute][] = [...Object.entries(g.attributes) as [string, THREE.BufferAttribute][], ...(g.index ? [[null, g.index] as [null, THREE.BufferAttribute]] : [])]
  for (const [k, a] of list) { if ((a as any).isInterleavedBufferAttribute || !a.array?.length) continue; if (pace.walking && (sent += a.array.byteLength) > 6e5) { sent = a.array.byteLength; await new Promise(z => requestAnimationFrame(z)) } send(k, a) }
}

/** The name WebGL has for the format of a compressed texture. */
export function glFormat(gl: WebGL2RenderingContext, t: THREE.Texture): number {
  const srgb = t.colorSpace === THREE.SRGBColorSpace, x = (n: string) => gl.getExtension(n) as any
  switch (t.format as number) {
    case THREE.RGBA_BPTC_Format: { const e = x('EXT_texture_compression_bptc'); return srgb ? e.COMPRESSED_SRGB_ALPHA_BPTC_UNORM_EXT : e.COMPRESSED_RGBA_BPTC_UNORM_EXT }
    case THREE.RGBA_ASTC_4x4_Format: { const e = x('WEBGL_compressed_texture_astc'); return srgb ? e.COMPRESSED_SRGB8_ALPHA8_ASTC_4x4_KHR : e.COMPRESSED_RGBA_ASTC_4x4_KHR }
    case THREE.RGB_ETC2_Format: { const e = x('WEBGL_compressed_texture_etc'); return srgb ? e.COMPRESSED_SRGB8_ETC2 : e.COMPRESSED_RGB8_ETC2 }
    case THREE.RGBA_ETC2_EAC_Format: { const e = x('WEBGL_compressed_texture_etc'); return srgb ? e.COMPRESSED_SRGB8_ALPHA8_ETC2_EAC : e.COMPRESSED_RGBA8_ETC2_EAC }
    default: throw new Error('texture format ' + t.format)
  }
}

/** Writes the mips of t into layers from `layer` on, `off` levels down, of an array that already has its room on the card. One call per mip and layer, about a megabyte a frame once somebody walks. */
export async function putLayers(r: THREE.WebGLRenderer, to: THREE.Texture, t: THREE.Texture, layer: number, off: number): Promise<void> {
  const gl = r.getContext() as WebGL2RenderingContext, st = r.state as any, n = Math.max(1, (t.image as any).depth ?? 1), f = glFormat(gl, to), g = (r.properties.get(to) as any).__webglTexture; let sent = 0
  for (let l = t.mipmaps!.length - 1; l >= 0; l--) { const q = t.mipmaps![l] as any, s = q.data.byteLength / n
    for (let k = 0; k < n; k++) {
      if (pace.walking && s > 1.2e6) {      // a big one in strips of rows
        const rows = Math.ceil(q.height / 4), one = s / rows, most = Math.max(1, Math.floor(1.1e6 / one))
        for (let y = 0; y < rows; y += most) { const c = Math.min(most, rows - y); st.activeTexture(gl.TEXTURE0); st.bindTexture(gl.TEXTURE_2D_ARRAY, g); st.compressedTexSubImage3D(gl.TEXTURE_2D_ARRAY, l + off, 0, y * 4, layer + k, q.width, Math.min(c * 4, q.height - y * 4), 1, f, q.data.subarray(k * s + y * one, k * s + (y + c) * one)); await new Promise(z => requestAnimationFrame(z)) }
        continue
      }
      st.activeTexture(gl.TEXTURE0); st.bindTexture(gl.TEXTURE_2D_ARRAY, g); st.compressedTexSubImage3D(gl.TEXTURE_2D_ARRAY, l + off, 0, 0, layer + k, q.width, q.height, 1, f, q.data.subarray(k * s, (k + 1) * s)); sent += s
      if (sent > (pace.walking ? 1.2e6 : 2e7)) { sent = 0; await new Promise(z => requestAnimationFrame(z)) } } }
}
/** The same for a single compressed picture, before anything is drawn with it: its room first, then strips of rows, coarse levels first. In one go 2048 x 2304 pixels held up a walk for 100 to 200 ms. */
export async function sendPicture(r: THREE.WebGLRenderer, t: THREE.Texture): Promise<void> {
  const m = t.mipmaps as any[] | undefined; if (!pace.walking || !(t as any).isCompressedTexture || (t as any).isCompressedArrayTexture || !m?.length || m.some(q => !q.data?.byteLength)) { r.initTexture(t); return }
  const gl = r.getContext() as WebGL2RenderingContext, st = r.state as any, done = t.onUpdate, levels = m.map(q => ({ w: q.width, h: q.height, d: q.data as Uint8Array })), frame = () => new Promise(z => requestAnimationFrame(z)); let f = 0
  try { f = glFormat(gl, t) } catch { /* a format without a name here: in one go, then */ } if (!f) { r.initTexture(t); return }
  t.onUpdate = null; t.source.dataReady = false; t.needsUpdate = true; r.initTexture(t); await frame(); const g = (r.properties.get(t) as any).__webglTexture; let sent = 0
  for (let l = levels.length - 1; l >= 0; l--) { const { w, h, d } = levels[l], rows = Math.ceil(h / 4), s = d.byteLength / rows, k = Math.max(1, Math.floor(4e5 / s))
    for (let y = 0; y < rows; y += k) { const n = Math.min(k, rows - y); st.activeTexture(gl.TEXTURE0); st.bindTexture(gl.TEXTURE_2D, g); st.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); st.compressedTexSubImage2D(gl.TEXTURE_2D, l, 0, y * 4, w, Math.min(n * 4, h - y * 4), f, d.subarray(y * s, (y + n) * s)); if ((sent += n * s) > 6e5) { sent = 0; await frame() } } }
  t.source.dataReady = true; t.onUpdate = done; if (done) done(t)
}
/** An array texture that begins without its finest level. finish() brings that level and lets it slide in over a second: the card itself is told how fine it may read. */
export async function stagedArray(r: THREE.WebGLRenderer, low: THREE.CompressedTexture, up = 1): Promise<{ tex: THREE.CompressedArrayTexture; finish(top: THREE.CompressedTexture, at?: number): Promise<void> }> {
  const m = low.image as any, W = m.width << up, H = m.height << up, mips: any[] = []; let sharp = up; for (let w = W, h = H; mips.length < low.mipmaps!.length + up; w = Math.max(1, w >> 1), h = Math.max(1, h >> 1)) mips.push({ data: new Uint8Array(0), width: w, height: h })
  const x = new THREE.CompressedArrayTexture(mips, W, H, m.depth ?? 1, low.format as THREE.CompressedPixelFormat, low.type); x.name = low.name; x.colorSpace = low.colorSpace; x.wrapS = low.wrapS; x.wrapT = low.wrapT; x.minFilter = THREE.LinearMipmapLinearFilter; x.magFilter = THREE.LinearFilter; x.anisotropy = Math.min(4, low.anisotropy); x.source.dataReady = false; x.needsUpdate = true; r.initTexture(x)
  const gl = r.getContext() as WebGL2RenderingContext, st = r.state as any, finest = (v: number) => { st.activeTexture(gl.TEXTURE0); st.bindTexture(gl.TEXTURE_2D_ARRAY, (r.properties.get(x) as any).__webglTexture); gl.texParameterf(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MIN_LOD, v) }
  finest(up); await putLayers(r, x, low, 0, up)
  return { tex: x, async finish(top, at = 0) { if (top.format !== x.format) throw new Error(x.name + ': the finest level has another format'); await putLayers(r, x, top, 0, at); const from = sharp; sharp = at; const t0 = performance.now(); for (;;) { const a = Math.min(1, (performance.now() - t0) / 1200); finest(at + (from - at) * (1 - a * a * (3 - 2 * a))); if (a >= 1) return; await new Promise(z => requestAnimationFrame(z)) } } }
}

/** For long sums in a load(): lets the page draw when `most` ms have gone since the last pause. `const rest = breather(); for (...) { ...; await rest() }` */
export function breather(most = 6): () => Promise<void> | void { let t = performance.now(); return () => { if (!pace.walking || performance.now() - t < most) return; return new Promise<void>(r => setTimeout(() => { t = performance.now(); r() })) } }
