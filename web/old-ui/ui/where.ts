// Where one stands, in words: the quarter first, then what is close by.
import type { Place, PlaceBook } from './places'
import { each, type Chart } from './cartographer'

/** Quarters by outline, first match wins. Campus metres. */
const ZONES: { name: string; at: string; p: [number, number][]; weak?: boolean }[] = [
  { name: 'Arts Quad', at: 'on', p: [[-50, 62], [122, 62], [122, 346], [-50, 346]] },
  { name: 'Ho Plaza', at: 'on', p: [[-22, -206], [44, -206], [44, -22], [-22, -22]] },
  { name: 'Libe Slope', at: 'on', p: [[-216, -72], [-54, -72], [-50, 330], [-150, 336], [-212, 210]] },
  { name: 'Engineering Quad', at: 'on', p: [[44, -428], [224, -428], [224, -262], [44, -262]] },
  { name: 'Ag Quad', at: 'on', p: [[500, 90], [704, 90], [704, 178], [500, 178]] },
  { name: 'Schoellkopf Field', at: 'on', p: [[500, -482], [646, -482], [646, -298], [500, -298]] },
  { name: 'Fall Creek Gorge', at: 'over', p: [[-570, 516], [-380, 490], [-80, 452], [150, 486], [452, 440], [452, 528], [250, 588], [-60, 560], [-400, 606], [-570, 642]] },
  { name: 'Cascadilla Gorge', at: 'over', p: [[-640, -660], [-420, -606], [-100, -526], [90, -530], [90, -446], [-100, -446], [-420, -530], [-640, -590]] },
  { name: 'Beebe Lake', at: 'by', p: [[452, 330], [980, 300], [1010, 500], [700, 566], [452, 552]] },
  { name: 'West Campus', at: 'on', p: [[-480, -176], [-216, -176], [-212, 206], [-480, 206]] },
  { name: 'North Campus', at: 'on', p: [[190, 566], [950, 566], [950, 1040], [380, 1040], [190, 730]] },
  { name: 'Collegetown', at: 'in', p: [[-330, -1010], [360, -1010], [360, -532], [-330, -532]] },
  { name: 'Botanic Gardens', at: 'in', p: [[960, -60], [1720, -60], [1720, 640], [960, 640]] },
  { name: 'Downtown Ithaca', at: 'in', p: [[-2400, -1500], [-640, -1500], [-640, -430], [-1500, 300], [-2400, 300]] },
  { name: 'Cayuga Heights', at: 'in', p: [[-900, 1060], [420, 1060], [420, 2600], [-1200, 2600]] },
  { name: 'Cayuga Lake', at: 'over', p: [[-3600, 1760], [-1500, 1760], [-1300, 9000], [-9000, 9000], [-9000, 5000]] },
  { name: 'Central Campus', at: 'on', weak: true, p: [[-50, -470], [960, -470], [960, 330], [440, 430], [-150, 430], [-50, 60]] },
]
const inside = (e: number, n: number, p: [number, number][] | Float64Array): boolean => {
  let c = false; if (p instanceof Float64Array) { for (let i = 0, j = p.length - 2; i < p.length; j = i, i += 2) if ((p[i + 1] > n) !== (p[j + 1] > n) && e < (p[j] - p[i]) * (n - p[i + 1]) / (p[j + 1] - p[i + 1]) + p[i]) c = !c }
  else for (let i = 0, j = p.length - 1; i < p.length; j = i++) if ((p[i][1] > n) !== (p[j][1] > n) && e < (p[j][0] - p[i][0]) * (n - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]) c = !c
  return c
}
/** Distance from a point to a closed outline, metres. */
const reach = (e: number, n: number, q: Float64Array): number => { let b = 1e9; for (let i = 0, j = q.length - 2; i < q.length; j = i, i += 2) { const dx = q[i] - q[j], dy = q[i + 1] - q[j + 1], t = Math.max(0, Math.min(1, ((e - q[j]) * dx + (n - q[j + 1]) * dy) / (dx * dx + dy * dy || 1))); b = Math.min(b, Math.hypot(e - q[j] - dx * t, n - q[j + 1] - dy * t)) } return b }

export class Whereabouts {
  outlines = new Map<string, Float64Array[]>()
  constructor(private book: PlaceBook) {}
  learn(c: Chart): void { const sl = c.layers.hall?.slugs ?? []; each(c, 'hall', (q, i) => { const a = this.outlines.get(sl[i]); a ? a.push(q) : this.outlines.set(sl[i], [q]) }) }
  zone(e: number, n: number): { name: string; at: string; weak?: boolean } | null { return ZONES.find(z => inside(e, n, z.p)) ?? null }
  /** The named building within reach, or the thing one stands next to. */
  beside(e: number, n: number, max = 22): Place | null {
    let b: Place | null = null, d = max; for (const [slug, rings] of this.outlines) for (const q of rings) { if (Math.abs(q[0] - e) > 220 || Math.abs(q[1] - n) > 220) continue; const x = inside(e, n, q) ? 0 : reach(e, n, q); if (x < d) { const p = this.book.get(slug); if (p) { d = x; b = p } } }
    const s = this.book.nearest(e, n, Math.min(d, 16), p => ['statue', 'bridge', 'falls', 'gate', 'viewpoint', 'garden'].includes(p.kind)); return s ?? b
  }
  /** What the pointer is on: a building by its outline. */
  at(e: number, n: number): Place | null { for (const [slug, rings] of this.outlines) for (const q of rings) if (inside(e, n, q)) return this.book.get(slug) ?? null; return null }
}
