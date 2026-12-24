// One building -> triangles, at four levels of detail. lod 0 real construction, 1 silhouette with flat windows, 2 massing, 3 for houses that are a few pixels high: walls, roofs, windows.
import type { Building } from './format.ts'
import { Fr, Geo, Glass, NOBACK, FRONT, LEFT, RIGHT, TOP, BOTTOM } from './geo.ts'
import { R, role, rand, prepare, wallFace, sweepWall, topAt, sweep, type WallX } from './body.ts'
import { roofs, ridges, chimney, plant, vent, type Look } from './roof.ts'
import { win, cuts, window_, door, shop, type Win } from './parts.ts'
import { porch, steps, balcony, rail } from './porch.ts'
import { dormer, bay, awning, panel, band, downpipe, louvre, aircon, escape_, sign } from './extras.ts'

/** element types, the same numbers as geo/buildings/facades/parts.py */
export const T = { window: 1, door: 2, shop: 3, louvre: 5, bands: 9, band: 10, panel: 11, bay: 12, balcony: 13, escape: 14, awning: 15, sign: 16, downpipe: 17, pier: 18, aircon: 19, chimney: 20, dormer: 21, plant: 22, vent: 23, fit: 24, porch: 30, stoop: 31 }

export const signs: { rects: number[][] } = { rects: [] }
/** What a house of a few pixels still shows. Everything else is thinner than one. */
const FAR = new Set([T.window, T.door, T.shop, T.bands, T.bay, T.chimney, T.dormer, T.plant, T.porch, T.panel])
export function build(b: Building, lod: number, O: Geo, G: Glass, S: Geo): void {
  const far = lod === 3; if (far) lod = 2
  const a = b.styles[0] ?? [], L: Look = { corner: (a[0] ?? 0) / 100, frieze: (a[1] ?? 0) / 100, fascia: (a[2] || 18) / 100, gutter: a[3] ?? 0, edge: a[4] ?? 0, parapet: (a[5] ?? 0) / 100, base: (a[6] ?? 40) / 100, coping: a[7] ?? R.metal, boxed: a[8] ?? 0, table: a[9] ?? 0, flags: a[10] ?? 0 }
  const { walls, edges } = prepare(b), rnd = rand(b.num), W = new Map<number, Win>(), style = (i: number) => { let w = W.get(i); if (!w) W.set(i, w = win(b.styles[i])); return w }, bands = new Map<number, number[]>()
  for (const { t, a } of b.elements) {
    if (t === T.window || t === T.door) walls[a[0]]?.op.push([a[2] / 100, (a[2] + a[4]) / 100, a[3] / 100, (a[3] + a[5]) / 100]); else if (t === T.shop || t === T.bay) walls[a[0]]?.op.push(t === T.shop ? [a[1] / 100, a[2] / 100, a[3] / 100, a[4] / 100] : [a[1] / 100, a[2] / 100, a[4] / 100, a[5] / 100])
    if (t === T.window) { const s = style(a[1]); if (cuts(s, lod)) walls[a[0]]?.holes.push([a[2] / 100, (a[2] + a[4]) / 100, a[3] / 100, (a[3] + a[5]) / 100]) }
    else if (t === T.door && lod === 0 || t === T.shop && lod < 2) walls[a[0]]?.holes.push(t === T.door ? [a[2] / 100, (a[2] + a[4]) / 100, a[3] / 100, (a[3] + a[5]) / 100] : [a[1] / 100, a[2] / 100, a[3] / 100, a[4] / 100])
    else if (t === T.bands) bands.set(a[0], a.slice(1))
  }
  b.blocks.forEach((B, k) => {
    roofs(O, b, B, far ? [] : edges[k], L, lod, rnd); if (lod === 0 && !B.flat) ridges(O, b, B)
    const q = bands.get(k)
    for (const w of B.walls as WallX[]) {
      const g = Math.min(w.g0, w.g1), z0 = w.on ? g - .12 : g - .6, base = L.base > g + .02 && !w.on && !far, bs: [number, number][] = base ? [[z0, R.base], [L.base, w.role]] : [[z0, w.role]]
      if (q) { const from = bs.length - 1; for (let i = 0; i < q.length; i += 2) { const z = q[i] / 100; if (z <= bs[from][0]) bs[from][1] = q[i + 1]; else bs.push([z, q[i + 1]]) } }
      const lift = w.kind === 3 && L.edge >= 1 ? L.parapet + .01 : 0, rows = lod === 0 && !w.on ? [Math.max(w.g0, w.g1) + .65] : []
      wallFace(O, b, w, bs, z0, lift, rows, lod === 0)
      if (lod < 2 && !B.open) trims(O, b, w, L, lod, lift)
    }
  })
  // From afar two windows beside each other are one pane: as much glass, in the middle of the two.
  const pair = new Map<number, number>(), skip = new Set<number>()
  if (far) { const open = new Map<string, number>(); b.elements.forEach(({ t, a }, i) => { if (t !== T.window) return; const k = `${a[0]} ${a[1]} ${a[3]} ${a[4]} ${a[5]}`, j = open.get(k); if (j !== undefined && Math.abs(a[2] - b.elements[j].a[2]) < 450) { pair.set(j, i); skip.add(i); open.delete(k) } else open.set(k, i) }) }
  b.elements.forEach(({ t, a }, i) => {
    if (far && (!FAR.has(t) || skip.has(i))) return
    const r = rand(b.num * 31 + i * 977), w = walls[a[0]], m = (k: number) => a[k] / 100
    switch (t) {
      case T.window: if (w && far) { const S = style(a[1]), q = pair.get(i), s = q === undefined ? m(2) : (a[2] + b.elements[q].a[2]) / 200 - m(4) / 2, k = q === undefined ? 1 : 2; window_(O, G, b, w, s, m(3), m(4) * k, m(5), { ...S, group: 1, ux: S.ux * S.group * k }, lod, r) } else if (w) window_(O, G, b, w, m(2), m(3), m(4), m(5), style(a[1]), lod, r); break
      case T.door: if (w) door(O, G, b, w, m(2), m(3), m(4), m(5), b.styles[a[1]], lod, r); break
      case T.shop: if (w) shop(O, G, b, w, m(1), m(2), m(3), m(4), a.slice(5), lod, r); break
      case T.louvre: if (w && lod < 2) louvre(O, b, w, a, lod); break
      case T.band: if (lod < 2) for (const q of b.blocks[a[0]]?.walls as WallX[] ?? []) band(O, b, q, a, lod); break
      case T.panel: if (w) panel(O, b, w, a, lod); break
      case T.bay: if (w) bay(O, G, b, w, a, lod, r, L, style); break
      case T.balcony: if (w) balcony(O, G, b, w.F, m(1), m(2), m(3), m(4), a[5], a[6], lod); break
      case T.escape: if (w && lod < 2) escape_(O, G, b, w, a, lod); break
      case T.sign: if (w && lod < 2) sign(O, S, b, w, a, signs.rects); break
      case T.awning: if (w) awning(O, b, w, a, lod); break
      case T.downpipe: if (w && lod === 0) downpipe(O, b, w, a); break
      case T.aircon: if (w && lod === 0) aircon(O, w, a); break
      case T.chimney: chimney(O, b, a, lod); break
      case T.dormer: dormer(O, G, b, a, lod, r, L, style); break
      case T.plant: plant(O, b, a, lod); break
      case T.vent: if (lod === 0) vent(O, b, a); break
      case T.porch: porch(O, G, b, a, far ? 3 : lod); break
      case T.stoop: if (w) { const F = w.F, s = m(1), h = m(2) / 2, D = m(3), z = m(4), g = m(5); role(O, b, a[7] ? R.stone : R.deck, a[7] ? .85 : 1); O.box(F, s - h, s + h, a[7] ? g - .4 : z - .2, z, 0, D, NOBACK); steps(O, G, b, F, s - h, s + h, D, z, g, a[7] === 1, a[6], lod); if (a[6] && D > .5 && lod < 2 && z - g > .5) for (const q of [s - h + .04, s + h - .04]) rail(O, G, b, new Fr(F.u(q, 0), F.v(q, 0), F.nu, F.nv), 0, D, z, .88, a[6], lod) } break
    }
  })
}

/** corner boards and the board under the eaves, for wooden houses */
function trims(O: Geo, b: Building, w: WallX, L: Look, lod: number, lift: number): void {
  if (!L.corner && !L.frieze) return
  const e = w.B.edges.find(q => q.kind === w.kind && Math.hypot(q.iau - w.au, q.iav - w.av) < .02), o = e ? e.o : 0, f = e ? w.B.faces[e.face] : null, g = f ? Math.hypot(f.gu, f.gv) : 0, drop = lift ? .0 : L.fascia + (L.boxed && w.kind === 0 ? o * g : 0), p = .022, F = w.F, z0 = w.on ? Math.max(w.g0, w.g1) : Math.max(L.base, Math.min(w.g0, w.g1)), m = lod ? FRONT : NOBACK & ~TOP
  role(O, b, R.trim)
  if (L.corner && w.L > L.corner * 2) {
    const c = L.corner
    if (w.ca > .3 && w.ca < 2) O.box(F, 0, c, z0, topAt(w.top, 0) + lift - drop, 0, p, m & ~LEFT); if (w.cb > .3 && w.cb < 2) O.box(F, w.L - c, w.L + p, z0, topAt(w.top, w.L) + lift - drop, 0, p, m)
  }
  if (L.frieze && !lift) for (let i = 0; i + 3 < w.top.length; i += 2) { const s0 = w.top[i], y0 = w.top[i + 1] - drop, s1 = w.top[i + 2], y1 = w.top[i + 3] - drop, h = L.frieze; O.poly(F, [s0, y0 - h, s1, y1 - h, s1, y1, s0, y0], p + .004); if (!lod) O.four([F.u(s0, 0), F.v(s0, 0), y0 - h], [F.u(s1, 0), F.v(s1, 0), y1 - h], [F.u(s1, p + .004), F.v(s1, p + .004), y1 - h], [F.u(s0, p + .004), F.v(s0, p + .004), y0 - h]) }
  if (L.table && !w.on && !lod && L.base > Math.min(w.g0, w.g1)) sweepWall(O, w, L.base, L.base, [0, -.05, .03, -.05, .03, .12, .05, .13, .05, .15, 0, .17])
}
