// Turns building tiles into geometry away from the main thread. One worker keeps the tiles it was given.
import { inflate, parse, type Building } from './format.ts'
import { Geo, Glass } from './geo.ts'
import { build, signs } from './build.ts'
const tiles = new Map<string, Building[]>(), hidden = new Set<string>(), O = new Geo(), G = new Glass(), S = new Geo()
let SIZE = 250

/** cells: '' the whole tile, 'a' + n quarter, 'b' + n sixteenth */
export function inCell(b: Building, cell: string): boolean { if (!cell) return true; const n = cell[0] === 'a' ? 2 : 4, i = Math.min(n - 1, Math.max(0, Math.floor(b.x / SIZE * n))), j = Math.min(n - 1, Math.max(0, Math.floor(b.y / SIZE * n))); return +cell.slice(1) === j * n + i }

self.onmessage = async (e: MessageEvent) => {
  const m = e.data
  try {
    if (m.t === 'init') { SIZE = m.size; signs.rects = m.signs ?? []; for (const h of m.hidden) hidden.add(h); return }
    if (m.t === 'tile') {
      const list = parse(await inflate(m.buf)).filter(b => !hidden.has(String(b.num))); tiles.set(m.key, list)
      // footprints for walking into and clicking on, campus metres from the tile corner
      const solid = list.map(b => ({ id: b.id, z: b.z, h: Math.max(...b.blocks.map(k => k.ridge)), polys: b.blocks.filter(k => !k.open && k.walls.length > 2).map(k => { const p: number[] = []; for (const w of k.walls) p.push(b.x + b.c * w.au - b.s * w.av, b.y + b.s * w.au + b.c * w.av); return { p, y0: b.z + Math.min(...k.walls.map(w => Math.min(w.g0, w.g1))) - 1, y1: b.z + k.ridge } }) }))
      const z = list.map(b => b.z); (self as any).postMessage({ t: 'tile', key: m.key, solid, z0: Math.min(...z), z1: Math.max(...list.map((b, i) => z[i] + solid[i].h)) }); return
    }
    if (m.t === 'far') {                                                     // a block of tiles at the farthest level, one geometry; ranges: where each tile's triangles begin
      const t0 = performance.now(); O.reset(); G.reset(); const ro = [0], rg = [0]; let n = 0, bad = ''
      for (const [key, cx, cy] of m.keys) { for (const b of tiles.get(key) ?? []) { O.place(b, cx, cy, m.cz); G.place(b, cx, cy, m.cz); n++; const s = [O.n, O.k, G.n, G.k]; try { build(b, 3, O, G, S) } catch (err: any) { O.n = s[0]; O.k = s[1]; G.n = s[2]; G.k = s[3]; bad ||= b.id + ': ' + (err?.stack ?? err) } } ro.push(O.k); rg.push(G.k) }
      const o = O.out(), g = G.out(); (self as any).postMessage({ t: 'far', id: m.id, o, g, ro, rg, n, ms: performance.now() - t0, bad }, [...Object.values(o), ...Object.values(g)].map((a: any) => a.buffer)); return
    }
    if (m.t === 'build') {
      const t0 = performance.now(), list = (tiles.get(m.key) ?? []).filter(b => inCell(b, m.cell)); O.reset(); G.reset(); S.reset(); let bad = ''
      for (const b of list) { O.place(b, m.cx, m.cy, m.cz); G.place(b, m.cx, m.cy, m.cz); S.place(b, m.cx, m.cy, m.cz); const s = [O.n, O.k, G.n, G.k]; try { build(b, m.lod, O, G, S) } catch (err: any) { O.n = s[0]; O.k = s[1]; G.n = s[2]; G.k = s[3]; bad ||= b.id + ': ' + (err?.stack ?? err) } }
      const o = O.out(), g = G.out(), x = S.n ? S.out() : null, tr = [...Object.values(o), ...Object.values(g), ...Object.values(x ?? {})].map((a: any) => a.buffer); (self as any).postMessage({ t: 'build', id: m.id, o, g, x, n: list.length, ms: performance.now() - t0, bad }, tr)
    }
  } catch (err: any) { (self as any).postMessage({ t: 'error', id: m.id, key: m.key, error: String(err?.stack ?? err) }) }
}
