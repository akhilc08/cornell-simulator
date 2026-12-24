// Builds quad trees off the main thread: it fetches, unpacks, meshes and merges, so that the page only hands finished arrays to the graphics card.
// in:  { job, far: urls, kinds, trees: [id, kind, n, leafy, bare][] }   levels 2 and 3 of every tree, merged into one set of buffers per part
//      { job, near: url, id, n, kind, lod, leafy, bare }                     one near tree
// out: { job, ... } with transferable arrays
import { build, slim, unpack2, type Kind, type Part, type Skeleton } from './quad-mesh'
export type Group = 'bark' | 'twigs' | 'haze' | 'leaves0' | 'leaves1' | 'leaves2'
export interface Merged { pos: Int16Array; nrm: Int8Array; col: Uint8Array; id: Uint16Array; uv: Uint16Array | Int16Array | null; index: Uint32Array; verts: number; inds: number; ranges: [string, number, number][] }
export const groupOf = (part: string, lod: number): Group => part === 'leaves' ? (`leaves${Math.min(lod, 2)}` as Group) : part as Group
const kept = new Map<string, Promise<Skeleton>>()
async function unzip(b: ArrayBuffer): Promise<ArrayBuffer> { return new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() }
async function get(url: string): Promise<ArrayBuffer> { const r = await fetch(url); if (!r.ok) throw new Error(url + ' ' + r.status); return unzip(await r.arrayBuffer()) }
const packs = new Map<string, Promise<Skeleton[]>>()
self.onmessage = async (e: MessageEvent<any>) => {
  const m = e.data, out = (x: any, t: Transferable[] = []) => (self as any).postMessage({ job: m.job, ...x }, t)
  try {
    if (m.far) {
      const at = new Map<string, Skeleton>(), list: Record<string, { key: string; id: number; p: Part }[]> = {}
      for (const url of m.far as string[]) { let f = packs.get(url); if (!f) { f = get(url).then(b => unpack2(b).map(slim)); packs.set(url, f); f.catch(() => packs.delete(url)) } for (const s of await f) at.set(s.head.id, s) }
      for (const [id, kind, no, leafy, bare] of m.trees as [string, string, number, boolean, boolean][]) {
        const s = at.get(id); if (!s) continue
        for (const lod of [2, 3]) { const parts = build(s, m.kinds[kind] as Kind, lod, leafy, bare); for (const [name, p] of Object.entries(parts) as [string, Part | null][]) if (p?.count) (list[groupOf(name, lod)] ??= []).push({ key: `${no}|${lod}`, id: no * 4 + lod, p }) }
      }
      const res: Record<string, Merged> = {}, move: Transferable[] = []
      for (const g of ['bark', 'twigs', 'haze', 'leaves2']) {
        const L = list[g] ?? []; let v = 0, i = 0; for (const q of L) { v += q.p.pos.length / 4; i += q.p.count } const V = v, I = i; if (!V) continue
        const uv = g === 'twigs' ? null : g === 'bark' ? new Int16Array(V * 2) : new Uint16Array(V * 2), r: Merged = { pos: new Int16Array(V * 4), nrm: new Int8Array(V * 4), col: new Uint8Array(V * 4), id: new Uint16Array(V), uv, index: new Uint32Array(I), verts: v, inds: i, ranges: [] }; v = i = 0
        for (const { key, id, p } of L) { r.pos.set(p.pos, v * 4); r.nrm.set(p.nrm, v * 4); r.col.set(p.col, v * 4); r.id.fill(id, v, v + p.pos.length / 4); if (uv && p.uv) uv.set(p.uv, v * 2); for (let k = 0; k < p.count; k++) r.index[i + k] = p.index[k] + v; r.ranges.push([key, i, p.count]); v += p.pos.length / 4; i += p.count }
        res[g] = r; move.push(r.pos.buffer, r.nrm.buffer, r.col.buffer, r.id.buffer, r.index.buffer); if (uv) move.push(uv.buffer)
      }
      out({ groups: res }, move); return
    }
    // a few skeletons stay, because level 1 and level 0 of the same tree follow each other
    let k = kept.get(m.id); if (k) kept.delete(m.id); else k = get(m.near).then(b => slim(unpack2(b)[0])); kept.set(m.id, k); while (kept.size > 5) kept.delete(kept.keys().next().value!)
    const parts = build(await k, m.kind, m.lod, m.leafy, m.bare, m.fine), move: Transferable[] = []
    for (const p of Object.values(parts)) if (p) { move.push(p.index.buffer, p.pos.buffer, p.nrm.buffer, p.col.buffer); if (p.uv) move.push(p.uv.buffer) }
    out({ parts }, move)
  } catch (err: any) { if (!m.far) kept.delete(m.id); out({ error: String(err?.message ?? err) }) }
}
