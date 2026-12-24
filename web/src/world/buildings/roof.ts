// Roof surfaces, eaves, gutters, parapets, and what stands on roofs.
import type { Building, Block } from './format.ts'
import { Fr, Geo, Glass, ALL, NOBACK, FRONT, LEFT, RIGHT, TOP, BOTTOM } from './geo.ts'
import { R, role, sweep, lathe, type EdgeX } from './body.ts'

export interface Look { corner: number; frieze: number; fascia: number; gutter: number; edge: number; parapet: number; base: number; coping: number; boxed: number; table: number; flags: number }

export function roofs(O: Geo, b: Building, B: Block, E: EdgeX[], L: Look, lod: number, rnd: () => number): void {
  const du = rnd() * 4, dv = 0
  for (const f of B.faces) {
    role(O, b, f.role); O.du = du; O.dv = dv
    const g = Math.hypot(f.gu, f.gv), l = Math.hypot(g, 1), nu = -f.gu / l, nv = -f.gv / l, nz = 1 / l, tilt = g > .05, xu = tilt ? f.gu / g : 0, xv = tilt ? f.gv / g : 1
    const map = new Map<number, number>()
    // texture runs up the slope from the lowest corner, so that courses start whole at the eaves
    let low = 1e9; for (const i of f.tri) low = Math.min(low, B.v[i * 3] * xu + B.v[i * 3 + 1] * xv)
    const id = (i: number) => { let k = map.get(i); if (k === undefined) { const u = B.v[i * 3], v = B.v[i * 3 + 1], z = B.v[i * 3 + 2]; k = O.vert(u, v, z, nu, nv, nz, u * xv - v * xu, tilt ? ((u * xu + v * xv) - low) * l : v); map.set(i, k) } return k }
    for (let i = 0; i < f.tri.length; i += 3) O.tri(id(f.tri[i]), id(f.tri[i + 1]), id(f.tri[i + 2]))
  }
  // upright gaps between faces of one roof
  if (B.steps.length) { role(O, b, R.gable); O.du = du; for (const [ua, va, ub, vb, la, lb, ha, hb] of B.steps) O.four([ua, va, la - .02], [ub, vb, lb - .02], [ub, vb, hb], [ua, va, ha]) }
  O.du = O.dv = 0
  for (const e of E) edge(O, b, B, e, L, lod)
}

function edge(O: Geo, b: Building, B: Block, e: EdgeX, L: Look, lod: number): void {
  if (e.nb === 2 || e.L < .03) return
  const F = e.F, S = (p: number[], caps = 0, wet?: number[]) => sweep(O, e.au, e.av, e.bu, e.bv, e.az, e.bz, e.ma, e.mb, F.nu, F.nv, p, caps, wet)
  const capA = e.pa ? 0 : 1, capB = e.pb ? 0 : 2, cap = capA | capB
  if (e.kind === 3 && (L.edge === 1 || L.edge === 2)) {                                       // parapet: outside is the wall itself, here come coping and inside
    const h = L.parapet, k = .32
    role(O, b, L.coping); if (lod < 2) S([.0, h, .035, h, .035, h + .07, -k - .03, h + .09, -k - .03, h + .02, -k, h + .02], cap); else S([.02, h, .02, h + .07, -k, h + .07])
    role(O, b, R.flat, .8); S([-k, h + .02, -k, -.05])
    if (L.edge === 2 && lod < 2) { role(O, b, R.trim); S([0, h - .95, .05, h - .93, .05, h - .75, .12, h - .7, .14, h - .45, .34, h - .3, .36, h - .16, .44, h - .05, .44, h, 0, h + .01], cap) }
    return
  }
  const t = e.kind === 3 ? .22 : L.fascia, o = e.o, inA = [e.iau, e.iav], inB = [e.ibu, e.ibv], f = B.faces[e.face], g = f ? [f.gu, f.gv] : [0, 0]
  const flatSoffit = L.boxed && e.kind === 0
  const zi = (p: number[], u: number, v: number, z: number) => flatSoffit ? z : z + (p[0] - u) * g[0] + (p[1] - v) * g[1]
  // fascia or bargeboard, then the underside
  role(O, b, e.kind === 3 ? R.metal : R.trim); S(lod === 0 ? [0, -t, 0, -.012] : [0, -t, 0, 0])
  if (o > .02) {
    role(O, b, R.soffit); const a = [e.au, e.av, e.az - t], c = [e.bu, e.bv, e.bz - t], d = [inB[0], inB[1], zi(inB, e.bu, e.bv, e.bz) - t], h = [inA[0], inA[1], zi(inA, e.au, e.av, e.az) - t]
    O.four(c, a, h, d)
  }
  if (e.kind === 3 && L.edge === 3) {                                      // wooden cornice on brackets, 1850 to 1900
    role(O, b, R.trim); S([0, -t, .05, -.1, .06, -.03, .06, .02, -.2, .05], cap); const I = Fr.ab(e.iau, e.iav, e.ibu, e.ibv), Li = Math.hypot(e.ibu - e.iau, e.ibv - e.iav), n = Math.max(1, Math.round(Li / .85)), z = e.az - t
    if (lod < 2) { O.box(I, 0, Li, z - .5, z, 0, .035, FRONT); if (lod === 0) O.box(I, 0, Li, z - .54, z - .48, .035, .07, FRONT | TOP | BOTTOM); for (let i = 0; i <= n; i++) { const s = Math.min(Li - .13, Math.max(.03, Li * i / n - .05)); O.box(I, s, s + .1, z - .4, z, .035, .13, FRONT | LEFT | RIGHT | BOTTOM); O.box(I, s, s + .1, z - .17, z, .13, o - .05, FRONT | LEFT | RIGHT | BOTTOM) } }
    return
  }
  if (e.kind === 3) { role(O, b, R.metal); S([0, -.012, .012, -.012, .012, .07, -.09, .07, -.09, -.02]); return }
  if (lod === 0) {
    role(O, b, B.role); S([0, -.012, .028, -.016, .03, .004, -.02, .006], cap)                      // the shingles run a little past the board
    if (e.kind === 1) { role(O, b, R.trim); S([.0, -.055, .018, -.055, .018, -.016], cap) }        // drip strip on the verge
  }
  if (e.kind === 0 && L.gutter && lod < 2 && e.L > .7) {
    role(O, b, R.metal); const y = -.025
    if (lod === 0) {
      if (L.gutter === 1) S([.0, y - .115, .078, y - .115, .088, y - .062, .118, y - .036, .118, y, .108, y, .104, y - .034, .006, y - .05], cap)
      else S([.0, y - .06, .018, y - .095, .055, y - .11, .092, y - .095, .11, y - .06, .112, y, .102, y, .09, y - .05, .055, y - .075, .01, y - .04], cap)
    } else S([.0, y - .115, .085, y - .11, .115, y, .02, y - .02])
  }
}

/** ridge and hip caps: a shingle strip over the line where two faces meet */
export function ridges(O: Geo, b: Building, B: Block): void {
  const E = new Map<string, { a: number; b: number; f: number }>()
  B.faces.forEach((f, k) => { const seen = new Map<string, [number, number]>(); for (let i = 0; i < f.tri.length; i += 3) for (let j = 0; j < 3; j++) { const p = f.tri[i + j], q = f.tri[i + (j + 1) % 3], key = p < q ? p + '_' + q : q + '_' + p; if (seen.has(key)) seen.delete(key); else seen.set(key, [p, q]) }
    for (const [key, [p, q]] of seen) { const o = E.get(key); if (!o) { E.set(key, { a: p, b: q, f: k }); continue }
      const f1 = B.faces[o.f], f2 = f, V = B.v, x0 = V[p * 3], y0 = V[p * 3 + 1], z0 = V[p * 3 + 2], x1 = V[q * 3], y1 = V[q * 3 + 1], z1 = V[q * 3 + 2], L = Math.hypot(x1 - x0, y1 - y0); if (L < .5) continue
      const nx = (y1 - y0) / L, ny = -(x1 - x0) / L; let d2 = f2.gu * nx + f2.gv * ny, d1 = f1.gu * -nx + f1.gv * -ny         // slope away from the line on either side: f2 lies on the left of p->q
      d2 = -(f2.gu * -nx + f2.gv * -ny) * -1; const s2 = f2.gu * -nx + f2.gv * -ny, s1 = f1.gu * nx + f1.gv * ny; if (s1 > -.06 || s2 > -.06) continue                                        // only where both fall away
      role(O, b, B.role, .92); const h = .14, up = .022, mk = (s: number, n: number, sg: number) => [[x0 + n * nx * h, y0 + n * ny * h, z0 + s * h + up], [x1 + n * nx * h, y1 + n * ny * h, z1 + s * h + up]]
      const l = mk(s2, -1, 1), r = mk(s1, 1, 1), c0 = [x0, y0, z0 + up + .012], c1 = [x1, y1, z1 + up + .012]
      O.four(c0, c1, l[1], l[0]); O.four(c1, c0, r[0], r[1]); O.four(l[0], l[1], [l[1][0], l[1][1], l[1][2] - up], [l[0][0], l[0][1], l[0][2] - up]); O.four(r[1], r[0], [r[0][0], r[0][1], r[0][2] - up], [r[1][0], r[1][1], r[1][2] - up]) } })
}

/** [u, v, along u, along v, z bottom, z top, kind, flues] kind 0 brick with corbel, 1 plain, 2 stone, 3 rendered, 4 metal pipe */
export function chimney(O: Geo, b: Building, a: number[], lod: number): void {
  const [u, v, w, d, z0, z1] = a.map(x => x / 100), kind = a[6], fl = a[7], F = new Fr(u - w / 2, v - d / 2, 1, 0)
  if (kind === 4) { role(O, b, R.metal); lathe(O, u, v, [w / 2, z0, w / 2, z1, w / 2 + .03, z1, w / 2 + .03, z1 + .05, .01, z1 + .12], lod ? 6 : 12); return }
  role(O, b, R.chimney); O.du = u % 1; const m = FRONT | LEFT | RIGHT
  const ring = (g: number, a0: number, a1: number, top = false, bottom = false) => { const G = new Fr(u - w / 2 - g, v - d / 2 - g, 1, 0), W = w + 2 * g, D = d + 2 * g; O.box(G, 0, W, a0, a1, -D, 0, m | 32 | (top ? TOP : 0) | (bottom ? BOTTOM : 0)) }
  if (lod === 2) { ring(0, z0, z1, true); O.du = 0; return }
  if (kind === 0) { ring(0, z0, z1 - .26); ring(.028, z1 - .26, z1 - .19, false, true); ring(.055, z1 - .19, z1 - .06, true, true) } else { ring(0, z0, z1 - .08); ring(.04, z1 - .08, z1 - .06, true, true) }
  O.du = 0; role(O, b, R.stone, .8); ring(.02, z1 - .06, z1, true, true)
  if (lod === 0) {
    O.m = 68; O.r = O.g = O.b = 230; O.w = .5; const long = w > d, n = Math.max(1, fl), l = (long ? w : d) / n
    for (let i = 0; i < n; i++) { const c = -((long ? w : d) / 2) + l * (i + .5), cu = u + (long ? c : 0), cv = v + (long ? 0 : c), r = Math.min(.11, l * .32, Math.min(w, d) * .3), G = new Fr(cu - r, cv - r, 1, 0), h = .16 + ((a[0] * 7 + i * 13) % 10) * .012; O.box(G, 0, 2 * r, z1, z1 + h, -2 * r, 0, m | 32); O.r = O.g = O.b = 12; O.level(G, 0, 2 * r, -2 * r, 0, z1 + h - .02, true); O.r = O.g = O.b = 230 }
    O.m = 73; O.r = O.g = O.b = 255; ring(.012, z0, z0 + .22, true)
  }
}

/** roof plant: [u0, u1, v0, v1, z bottom, z top, kind] kind 0 packaged air handler, 1 stair or lift head, 2 screen, 3 tank */
export function plant(O: Geo, b: Building, a: number[], lod: number): void {
  const [u0, u1, v0, v1, z0, z1] = a.map(x => x / 100), k = a[6], F = new Fr(u0, v0, 1, 0), W = u1 - u0, D = v1 - v0, side = FRONT | LEFT | RIGHT | 32
  if (k === 1) { role(O, b, R.wall); O.box(F, 0, W, z0, z1, -D, 0, side); role(O, b, R.flat); O.level(F, 0, W, -D, 0, z1, true); role(O, b, R.metal); if (lod < 2) { const G = new Fr(u0 - .04, v0 - .04, 1, 0); O.box(G, 0, W + .08, z1 - .12, z1 + .06, -D - .08, 0, side); O.level(G, 0, W + .08, -D - .08, 0, z1 + .06, true) } return }
  O.m = k === 2 ? 23 : 22; O.r = O.g = k === 2 ? 190 : 170; O.b = k === 2 ? 188 : 166; O.w = .4
  if (lod === 2 || k === 2) { O.box(F, 0, W, z0, z1, -D, 0, side | TOP); return }
  O.m = 26; O.r = O.g = O.b = 60; O.box(new Fr(u0 + .08, v0 + .08, 1, 0), 0, W - .16, z0, z0 + .25, -D + .16, 0, side)
  O.m = 41; O.r = 176; O.g = 178; O.b = 172; O.box(F, 0, W, z0 + .25, z1, -D, 0, side | TOP | BOTTOM)
  if (lod === 0) {
    O.r = O.g = O.b = 70; O.m = 24; for (const [G, l] of [[F, W], [F.side(W, 0, true), D], [F.back(W, -D), W], [F.side(0, -D, false), D]] as [Fr, number][]) { const n = Math.max(1, Math.round(l / 1.1)), s = l / n; for (let i = 0; i < n; i++) if ((i + a[0]) % 3 !== 1) O.quad(G, i * s + .1, (i + 1) * s - .1, z0 + .38, z0 + .25 + (z1 - z0 - .25) * .72, .008) }
    O.m = 24; O.r = O.g = O.b = 60; const r = Math.min(W, D) * .3, n = Math.max(1, Math.floor(W / (2.6 * r))); for (let i = 0; i < n; i++) lathe(O, u0 + W * (i + .5) / n, v0 + D / 2, [r, z1, r, z1 + .14, r * .9, z1 + .14, r * .86, z1 + .04, .001, z1 + .05], 14)
  }
}

/** small things on roofs: [u, v, z, kind] 0 vent pipe, 1 box vent, 2 mushroom fan, 3 hatch, 4 dish, 5 drain hood */
export function vent(O: Geo, b: Building, a: number[]): void {
  const u = a[0] / 100, v = a[1] / 100, z = a[2] / 100, k = a[3], q = FRONT | LEFT | RIGHT | 32 | TOP; O.w = .4
  if (k === 0) { O.m = 41; O.r = O.g = O.b = (a[0] % 3) ? 30 : 190; lathe(O, u, v, [.05, z - .3, .05, z + .32, .038, z + .32, .036, z + .2], 8); O.m = 73; O.r = O.g = O.b = 220; lathe(O, u, v, [.13, z - .12, .07, z + .06], 8) }
  else if (k === 1) { O.m = 41; O.r = O.g = O.b = 40; const F = new Fr(u - .2, v - .2, 1, 0); O.box(F, 0, .4, z - .25, z + .12, -.4, 0, q) }
  else if (k === 2) { O.m = 26; O.r = O.g = O.b = 210; lathe(O, u, v, [.22, z - .05, .22, z + .3, .4, z + .32, .42, z + .42, .25, z + .6, .001, z + .64], 12) }
  else if (k === 3) { O.m = 26; O.r = O.g = O.b = 180; const F = new Fr(u - .45, v - .4, 1, 0); O.box(F, 0, .9, z - .05, z + .32, -.8, 0, q) }
  else if (k === 4) { O.m = 41; O.r = O.g = O.b = 150; const F = new Fr(u - .3, v, .82, .57); O.box(F, .27, .33, z - .2, z + .3, -.05, .05, ALL); lathe(O, u, v, [.03, z + .3, .3, z + .42, .31, z + .43, .03, z + .33], 10) }
}
