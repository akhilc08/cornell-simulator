// Unpacks landmark GLBs away from the main thread: meshopt buffers in, plain typed arrays out. Format: art/kit/pack.mjs.
import { extents } from '../../core/arch/extents'
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js'

export interface Part { name: 'opaque' | 'glass' | 'pane' | 'tint' | 'indoor'; count: number; min: [number, number, number]; scale: number; attrs: Record<string, { a: any; n: number; norm: boolean }>; index: Uint16Array | Uint32Array; sphere: [number, number, number, number]; mats: ReturnType<typeof extents>; weather?: { map: string; age?: number; tone?: number } }
const T: Record<number, any> = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array }
const NAME: Record<string, string> = { POSITION: 'position', NORMAL: 'normal', TEXCOORD_0: 'uv', TEXCOORD_1: 'uv1', COLOR_0: 'color', _MATID: '_matid', _LIGHTS: '_lights', _FRAME: '_frame' }

export async function unpack(buf: ArrayBuffer): Promise<Part[]> {
  await MeshoptDecoder.ready
  const v = new DataView(buf); if (v.getUint32(0, true) !== 0x46546c67) throw new Error('not a GLB')
  const jl = v.getUint32(12, true), g = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 20, jl))), bin = 28 + jl, out: Part[] = []
  const view = (i: number) => { const e = g.bufferViews[i].extensions.EXT_meshopt_compression, d = new Uint8Array(e.count * e.byteStride); MeshoptDecoder.decodeGltfBuffer(d, e.count, e.byteStride, new Uint8Array(buf, bin + (e.byteOffset ?? 0), e.byteLength), e.mode, e.filter); return { d, stride: e.byteStride as number } }
  for (const n of g.nodes) {
    const p = g.meshes[n.mesh].primitives[0], attrs: Part['attrs'] = {}; let count = 0
    for (const [k, i] of Object.entries<number>(p.attributes)) { const c = g.accessors[i], A = T[c.componentType], { d, stride } = view(c.bufferView); count = c.count; attrs[NAME[k] ?? k.toLowerCase()] = { a: new A(d.buffer, 0, d.byteLength / A.BYTES_PER_ELEMENT), n: stride / A.BYTES_PER_ELEMENT, norm: !!c.normalized } }
    const c = g.accessors[p.indices], ix = view(c.bufferView), index = new T[c.componentType](ix.d.buffer, 0, c.count), P = attrs.position.a, pn = attrs.position.n
    let lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9], r = 0; for (let i = 0; i < count; i++) for (let k = 0; k < 3; k++) { const q = P[i * pn + k]; if (q < lo[k]) lo[k] = q; if (q > hi[k]) hi[k] = q }
    const m = lo.map((q, k) => (q + hi[k]) / 2); for (let i = 0; i < count; i++) { const a = P[i * pn] - m[0], b = P[i * pn + 1] - m[1], e = P[i * pn + 2] - m[2]; r = Math.max(r, a * a + b * b + e * e) }
    const im = attrs._matid; out.push({ mats: im ? extents(im.a, im.n, P, pn, null, 0, count) : [], name: n.name, count, min: n.translation, scale: n.scale[0], attrs, index, sphere: [m[0], m[1], m[2], Math.sqrt(r)], weather: g.meshes[n.mesh].extras?.weather })
  }
  return out
}

self.onmessage = async (e: MessageEvent) => {
  const { id, buf } = e.data
  try { const parts = await unpack(buf), move = new Set<ArrayBuffer>(); for (const p of parts) { move.add(p.index.buffer as ArrayBuffer); for (const a of Object.values(p.attrs)) move.add(a.a.buffer) } (self as any).postMessage({ id, parts }, [...move]) } catch (err: any) { (self as any).postMessage({ id, error: String(err?.message ?? err) }) }
}
