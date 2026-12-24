// Dormers, bays, bands and the many small things that hang on walls.
import type { Building } from './format.ts'
import { Fr, Geo, Glass, NOBACK, FRONT, LEFT, RIGHT, TOP, BOTTOM } from './geo.ts'
import { R, role, sweep, wallFace, sweepWall, topAt, lathe, type WallX } from './body.ts'
import type { Look } from './roof.ts'
import { cuts, window_, type Win } from './parts.ts'
import { rail } from './porch.ts'

/** a stand-in wall, so that dormers and bays are built with the same tools as houses */
export function facet(F: Fr, L: number, top: number[], r: number, uo = 0): WallX { const n = [F.nu, F.nv]; return { au: F.ou, av: F.ov, bu: F.u(L, 0), bv: F.v(L, 0), L, kind: 1, nb: 0, role: r, top, g0: -99, g1: -99, on: 1, F, ma: n, mb: n, ca: 9, cb: 9, uo, holes: [], op: [], B: null as any, i: -1, zt: Math.max(...top.filter((_, i) => i & 1)) } }

/** ints: u, v of the middle of the front, direction (1e-3 rad), width, base, eave, top, plan depth to where the eaves and the ridge meet the roof, kind (0 gable 1 shed 2 hipped), window style, windows, sill above base, window width, height, overhang, front role, cheek role */
export function dormer(O: Geo, G: Glass, b: Building, a: number[], lod: number, rnd: () => number, L: Look, style: (i: number) => Win): void {
  const th = a[2] / 1000, nu = Math.cos(th), nv = Math.sin(th), w = a[3] / 100, zb = a[4] / 100, ze = a[5] / 100, zt = a[6] / 100, DE = a[7] / 100, DR = a[8] / 100, kind = a[9], n = a[11], ov = a[15] / 100
  const F = new Fr(a[0] / 100 + nv * w / 2, a[1] / 100 - nu * w / 2, -nv, nu), top = kind === 0 ? [0, ze, w / 2, zt, w, ze] : [0, ze, w, ze], f = facet(F, w, top, a[16], 1.3), P = (s: number, d: number, z: number) => [F.u(s, d), F.v(s, d), z], t = .13
  if (lod < 2 || n) { const S = style(a[10]), ww = a[13] / 100, wh = a[14] / 100, gap = (w - n * ww) / (n + 1), z = zb + a[12] / 100, xs: number[] = []; for (let i = 0; i < n; i++) { const s = gap + (ww + gap) * i; xs.push(s); if (cuts(S, lod)) f.holes.push([s, s + ww, z, z + wh]) } wallFace(O, b, f, [[zb - .3, a[16]]], zb - .3, 0, [], false); for (const s of xs) window_(O, G, b, f, s, z, ww, wh, S, lod, rnd) } else wallFace(O, b, f, [[zb - .3, a[16]]], zb - .3, 0, [], false)
  role(O, b, a[17]); const m = (ze - zb) / Math.max(.05, DE)
  O.poly(F.side(0, -DE, false), [DE, zb - .1, DE, ze, 0, ze], 0); O.poly(F.side(w, 0, true), [0, zb - .1, DE, ze, 0, ze], 0)
  role(O, b, R.roof); const up = (p: number[], q: number[], r: number[], s: number[]) => O.facing(p, q, r, s, 0, 0, 1)
  if (kind === 0) {
    const gs = (zt - ze) / (w / 2), z = ze - ov * gs, D2 = Math.max(.02, (z - zb) / m); up(P(-ov, ov, z), P(-ov, -D2, z), P(w / 2, -DR, zt), P(w / 2, ov, zt)); up(P(w + ov, ov, z), P(w + ov, -D2, z), P(w / 2, -DR, zt), P(w / 2, ov, zt))
    if (lod < 2) { role(O, b, R.trim); O.facing(P(-ov, ov, z - t), P(w / 2, ov, zt - t), P(w / 2, ov, zt), P(-ov, ov, z), nu, nv, 0); O.facing(P(w / 2, ov, zt - t), P(w + ov, ov, z - t), P(w + ov, ov, z), P(w / 2, ov, zt), nu, nv, 0); for (const [s, k] of [[-ov, -1], [w + ov, 1]]) O.facing(P(s, -D2, z - t), P(s, ov, z - t), P(s, ov, z), P(s, -D2, z), F.tu * k, F.tv * k, 0); if (!lod) { role(O, b, R.soffit); O.facing(P(-ov, 0, z - t), P(-ov, ov, z - t), P(w / 2, ov, zt - t), P(w / 2, 0, zt - t), 0, 0, -1); O.facing(P(w + ov, 0, z - t), P(w + ov, ov, z - t), P(w / 2, ov, zt - t), P(w / 2, 0, zt - t), 0, 0, -1); for (const s of [-ov, w]) O.facing(P(s, -D2, z - t), P(s, ov, z - t), P(s + ov, ov, z - t), P(s + ov, -D2, z - t), 0, 0, -1) } }
  } else if (kind === 2) {
    const gs = (zt - ze) / (w / 2), z = ze - ov * gs, D2 = Math.max(.02, (z - zb) / m), k = -(w / 2) + 0; up(P(-ov, ov, z), P(-ov, -D2, z), P(w / 2, -DR, zt), P(w / 2, k, zt)); up(P(w + ov, ov, z), P(w + ov, -D2, z), P(w / 2, -DR, zt), P(w / 2, k, zt)); up(P(-ov, ov, z), P(w + ov, ov, z), P(w / 2, k, zt), P(w / 2, k, zt))
    if (lod < 2) { role(O, b, R.trim); O.box(F, -ov, w + ov, z - t, z, ov - .02, ov, FRONT | LEFT | RIGHT); for (const [s, q] of [[-ov, -1], [w + ov, 1]]) O.facing(P(s, -D2, z - t), P(s, ov, z - t), P(s, ov, z), P(s, -D2, z), F.tu * q, F.tv * q, 0); role(O, b, R.soffit); O.level(F, -ov, w + ov, -.02, ov, z - t, false) }
  } else {
    const zr = zb + m * DR, sl = (zr - ze) / DR, z = ze - ov * sl; up(P(-ov, ov, z), P(w + ov, ov, z), P(w + ov, -DR, zr), P(-ov, -DR, zr))
    // the cheeks of a shed dormer go on up to its own roof
    role(O, b, a[17]); O.facing(P(0, -DE, ze), P(0, 0, ze), P(0, 0, ze + .01), P(0, -DR, zr), -F.tu, -F.tv, 0); O.facing(P(w, -DE, ze), P(w, 0, ze), P(w, 0, ze + .01), P(w, -DR, zr), F.tu, F.tv, 0)
    if (lod < 2) { role(O, b, R.trim); O.facing(P(-ov, ov, z - t), P(w + ov, ov, z - t), P(w + ov, ov, z), P(-ov, ov, z), nu, nv, 0); for (const [s, q] of [[-ov, -1], [w + ov, 1]]) O.facing(P(s, -DR, zr - t), P(s, ov, z - t), P(s, ov, z), P(s, -DR, zr), F.tu * q, F.tv * q, 0); role(O, b, R.soffit); O.facing(P(-ov, 0, ze - t), P(-ov, ov, z - t), P(w + ov, ov, z - t), P(w + ov, 0, ze - t), 0, 0, -1) }
  }
  if (lod === 0 && L.corner) { role(O, b, R.trim); const c = .08; O.box(F, 0, c, zb, ze - .02, 0, .018, FRONT | RIGHT); O.box(F, w - c, w, zb, ze - .02, 0, .018, FRONT | LEFT) }
}

/** ints: wall, s0, s1, depth, z0, z1, kind (0 box 1 canted), roof rise, side window style, front window style, windows in front, role, storeys, then sill and height of each storey's windows */
export function bay(O: Geo, G: Glass, b: Building, w: WallX, a: number[], lod: number, rnd: () => number, L: Look, style: (i: number) => Win): void {
  const [s0, s1, D, z0, z1] = a.slice(1, 6).map(x => x / 100), cant = a[6] === 1, rs = a[7] / 100, nf = a[10], n = a[12], F = w.F, c = cant ? Math.min(D * .8, (s1 - s0) * .3) : 0, r = a[11]
  const P = [[s0, 0], [s0 + c, D], [s1 - c, D], [s1, 0]].map(([s, d]) => [F.u(s, d), F.v(s, d)]), E = [0, 1, 2].map(i => Fr.ab(P[i][0], P[i][1], P[i + 1][0], P[i + 1][1])), Ls = [0, 1, 2].map(i => Math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]))
  const gm = w.on ? -99 : Math.min(w.g0 + (w.g1 - w.g0) * s0 / w.L, w.g0 + (w.g1 - w.g0) * s1 / w.L), grounded = z0 < gm + .3, zb = grounded ? gm - .5 : z0
  E.forEach((q, i) => {
    const f = facet(q, Ls[i], [0, z1, Ls[i], z1], r, w.uo + s0 + i * 1.1), S = style(i === 1 ? a[9] : a[8]), m = i === 1 ? nf : 1, todo: number[][] = []
    if (Ls[i] > .62) for (let k = 0; k < n; k++) { const zs = a[13 + 2 * k] / 100, h = a[14 + 2 * k] / 100, room = Ls[i] - .24, ww = Math.min(i === 1 ? room / m - .1 : room, i === 1 ? 1.15 : .8), g = (Ls[i] - m * ww) / (m + 1); for (let j = 0; j < m; j++) { const s = g + (ww + g) * j; todo.push([s, zs, ww, h]); if (cuts(S, lod)) f.holes.push([s, s + ww, zs, zs + h]) } }
    wallFace(O, b, f, grounded && L.base > gm ? [[zb, R.base], [L.base, r]] : [[zb, r]], zb, 0, [], false); for (const q2 of todo) window_(O, G, b, f, q2[0], q2[1], q2[2], q2[3], S, lod, rnd)
    if (L.corner && lod === 0) { role(O, b, R.trim); const k = .07; O.box(q, 0, k, Math.max(zb, L.base), z1, 0, .02, FRONT | RIGHT); O.box(q, Ls[i] - k, Ls[i], Math.max(zb, L.base), z1, 0, .02, FRONT | LEFT) }
  })
  const mit = [0, 1, 2, 3].map(k => { if (k === 0) return [E[0].nu, E[0].nv]; if (k === 3) return [E[2].nu, E[2].nv]; const p = E[k - 1], q = E[k], g = 1 + p.nu * q.nu + p.nv * q.nv; return [(p.nu + q.nu) / g, (p.nv + q.nv) / g] }), along = (z: number, prof: number[]) => E.forEach((q, k) => sweep(O, P[k][0], P[k][1], P[k + 1][0], P[k + 1][1], z, z, mit[k], mit[k + 1], q.nu, q.nv, prof))
  if (!grounded) { role(O, b, R.soffit); O.facing([...P[0], zb], [...P[1], zb], [...P[2], zb], [...P[3], zb], 0, 0, -1); if (lod < 2) { role(O, b, R.trim); along(zb, [0, -.01, .03, -.01, .03, .16, 0, .19]) } }
  if (rs < 0) return
  const ov = .14, zo = z1 + .02; role(O, b, R.trim); if (lod < 2) along(zo, [0, -.2, .03, -.2, .05, -.12, ov - .02, -.09, ov, -.07, ov, 0]); else along(zo, [0, -.1, ov, -.08, ov, 0])
  const Q = P.map((p, k) => [p[0] + mit[k][0] * ov, p[1] + mit[k][1] * ov, zo]), tl = [F.u(s0 + c * .8 + .05, 0), F.v(s0 + c * .8 + .05, 0), zo + rs], tr = [F.u(s1 - c * .8 - .05, 0), F.v(s1 - c * .8 - .05, 0), zo + rs]
  role(O, b, rs > .1 ? R.roof2 : R.flat); if (rs > .1) { O.facing(Q[0], Q[1], tl, tl, 0, 0, 1); O.facing(Q[1], Q[2], tr, tl, 0, 0, 1); O.facing(Q[2], Q[3], tr, tr, 0, 0, 1) } else O.facing(Q[0], Q[1], Q[2], Q[3], 0, 0, 1)
}

/** ints: block, z, height, projection mm, profile, role. Runs round the whole block, stops at openings. profiles: 0 square, 1 weathered top, 2 cornice, 3 drip */
export function band(O: Geo, b: Building, w: WallX, a: number[], lod: number): void {
  const z = a[1] / 100, h = a[2] / 100, p = a[3] / 1000, k = a[4]; if (w.on && z < Math.max(w.g0, w.g1) + .05 || z + h < Math.min(w.g0, w.g1)) return
  let S: [number, number][] = [[0, w.L]]
  for (const o of w.op) if (o[2] < z + h - .02 && o[3] > z + .02) S = S.flatMap(([x, y]) => (o[1] <= x || o[0] >= y ? [[x, y]] : [[x, o[0]], [o[1], y]]) as [number, number][])
  role(O, b, a[5]); O.du = w.uo; const q = k === 0 ? [0, 0, p, 0, p, h, 0, h] : k === 1 ? [0, 0, p, 0, p, h * .6, 0, h] : k === 3 ? [0, h * .2, p * .8, h * .2, p, 0, p, h * .7, 0, h] : [0, 0, p * .15, 0, p * .2, h * .22, p * .45, h * .3, p * .55, h * .45, p * .9, h * .62, p, h * .7, p, h * .95, 0, h]
  for (let [x, y] of S) { if (y - x < .08) continue; if (topAt(w.top, (x + y) / 2) < z + h && w.kind === 1) { const t = w.top; let lo = y, hi = x; for (let i = 0; i <= 24; i++) { const s = x + (y - x) * i / 24; if (topAt(t, s) > z + h) { lo = Math.min(lo, s); hi = Math.max(hi, s) } } x = lo; y = hi; if (y - x < .1) continue } sweepWall(O, w, z, z, lod ? [0, 0, p, 0, p, h, 0, h] : q, 3 & ((x > .01 ? 1 : 0) | (y < w.L - .01 ? 2 : 0)), x, y) }
  O.du = 0
}

/** ints: wall, s0, s1, z0, z1, projection mm, role. A second material on part of a wall, cut round the openings in it */
export function panel(O: Geo, b: Building, w: WallX, a: number[], lod: number): void {
  const s0 = a[1] / 100, s1 = a[2] / 100, z0 = a[3] / 100, z1 = a[4] / 100, p = Math.max(a[5] / 1000, lod === 2 ? .012 : .004), F = w.F.at(s0, p), cut = w.holes.filter(h => h[0] < s1 && h[1] > s0 && h[2] < z1 && h[3] > z0)
  const f = facet(F, s1 - s0, [0, z1, s1 - s0, z1], a[6], w.uo + s0); f.holes = cut.map(h => [h[0] - s0, h[1] - s0, h[2], h[3]]); wallFace(O, b, f, [[z0, a[6]]], z0, 0, [], false)
  if (lod === 0 && p > .008) { role(O, b, a[6]); O.box(w.F, s0, s1, z0, z1, 0, p, LEFT | RIGHT | TOP | BOTTOM); for (const h of cut) { const x = Math.max(h[0], s0), y = Math.min(h[1], s1); O.cheek(w.F, x, 0, p, h[2], h[3], true); O.cheek(w.F, y, 0, p, h[2], h[3], false); O.level(w.F, x, y, 0, p, h[3], false); O.level(w.F, x, y, 0, p, h[2], true) } }
}

/** ints: wall, s0, s1, top, drop, depth, r, g, b, valance */
export function awning(O: Geo, b: Building, w: WallX, a: number[], lod: number): void {
  const [s0, s1, z, h, D] = a.slice(1, 6).map(x => x / 100), v = a[9] / 100, F = w.F, p = (s: number, d: number, y: number) => [F.u(s, d), F.v(s, d), y]; O.m = 71; O.r = a[6]; O.g = a[7]; O.b = a[8]; O.w = .25
  O.facing(p(s0, D, z - h), p(s1, D, z - h), p(s1, .02, z), p(s0, .02, z), 0, 0, 1); O.facing(p(s0, D, z - h), p(s1, D, z - h), p(s1, .02, z), p(s0, .02, z), 0, 0, -1); O.quad(F, s0, s1, z - h - v, z - h, D); if (lod < 2) { const B = F.back(s1, D - .01); O.quad(B, 0, s1 - s0, z - h - v, z - h, 0) }
  for (const [s, k] of [[s0, -1], [s1, 1]]) { O.facing(p(s, .02, z - h - v), p(s, D, z - h - v), p(s, D, z - h), p(s, .02, z), F.tu * k, F.tv * k, 0); if (lod < 2) O.facing(p(s, .02, z - h - v), p(s, D, z - h - v), p(s, D, z - h), p(s, .02, z), -F.tu * k, -F.tv * k, 0) }
}

/** ints: wall, s, top, bottom, overhang to the gutter, kind (0 rectangular, 1 round) */
export function downpipe(O: Geo, b: Building, w: WallX, a: number[]): void {
  const s = a[1] / 100, z1 = a[2] / 100, z0 = a[3] / 100, o = a[4] / 100, F = w.F, h = .035, p = (q: number, d: number, z: number) => [F.u(s + q, d), F.v(s + q, d), z]; role(O, b, R.metal); const zt = z1 - Math.max(.12, o * .8)
  const run = (d0: number, y0: number, d1: number, y1: number) => { const e = .055, vx = d1 - d0, vy = y1 - y0, l = Math.hypot(vx, vy), nx = -vy / l * e / 2, ny = vx / l * e / 2, c = [[-h, 1], [h, 1], [h, -1], [-h, -1]].map(([q, k]) => [p(q, d0 + nx * k, y0 + ny * k), p(q, d1 + nx * k, y1 + ny * k)]); const N = [[F.nu * nx, F.nv * nx, ny], [F.tu, F.tv, 0], [-F.nu * nx, -F.nv * nx, -ny], [-F.tu, -F.tv, 0]]; for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; O.facing(c[i][0], c[i][1], c[j][1], c[j][0], N[i][0], N[i][1], N[i][2]) } }
  if (o > .08) { run(o + .05, z1, o + .05, z1 - .1); run(o + .05, z1 - .1, .055, zt) } run(.055, zt, .055, z0 + .22); run(.055, z0 + .22, .2, z0 + .08); for (let z = z0 + 1; z < zt - .3; z += 2.2) O.box(F, s - .05, s + .05, z, z + .03, 0, .09, NOBACK)
}

/** ints: wall, shape (0 rectangle 1 half round 2 round), s, z, w, h */
export function louvre(O: Geo, b: Building, w: WallX, a: number[], lod: number): void {
  const s = a[2] / 100, z = a[3] / 100, W = a[4] / 100, H = a[5] / 100, F = w.F; role(O, b, R.trim); O.box(F, s - .07, s + W + .07, z - .07, z + H + .07, 0, .022, lod ? FRONT : NOBACK); O.r = O.g = O.b = 14; O.quad(F, s, s + W, z, z + H, .024); if (lod) return
  role(O, b, R.trim, .92); const n = Math.max(3, Math.round(H / .07)), h = H / n; for (let i = 0; i < n; i++) O.level(F, s, s + W, .026, .05, z + h * (i + .9), true, O.w, z + h * i + .01)
}

/** ints: wall, s of the middle, z of the sill */
export function aircon(O: Geo, w: WallX, a: number[]): void {
  const s = a[1] / 100, z = a[2] / 100, F = w.F; O.m = 41; O.r = O.g = 196; O.b = 186; O.w = .5; O.box(F, s - .25, s + .25, z + .03, z + .38, -.12, .3, NOBACK); O.r = O.g = O.b = 60; for (let i = 0; i < 9; i++) O.quad(F, s - .21, s + .21, z + .065 + i * .033, z + .08 + i * .033, .302); O.r = O.g = O.b = 215; O.quad(F, s - .42, s + .42, z + .38, z + .42, -.02)
}

/** steel fire escape. ints: wall, s0, s1, depth, n, floor heights from the top down, ground */
export function escape_(O: Geo, G: Glass, b: Building, w: WallX, a: number[], lod: number): void {
  const s0 = a[1] / 100, s1 = a[2] / 100, D = a[3] / 100, n = a[4], Z = a.slice(5, 5 + n).map(x => x / 100), g = a[5 + n] / 100, F = w.F, col = () => { O.m = 42; O.r = O.g = O.b = 255; O.w = .45 }, save = b.mats[R.metal]; b.mats[R.metal] = { id: 42, r: 255, g: 255, b: 255, w: .45 }
  Z.forEach((z, i) => {
    col(); O.box(F, s0, s1, z - .05, z, .02, D, FRONT | LEFT | RIGHT | TOP | BOTTOM); rail(O, G, b, new Fr(F.u(0, D), F.v(0, D), F.tu, F.tv), s0, s1, z, 1.0, 3, lod); rail(O, G, b, F.side(s0, 0, false), 0, D, z, 1.0, 3, lod); rail(O, G, b, F.side(s1, D, true), 0, D, z, 1.0, 3, lod)
    const to = i + 1 < n ? Z[i + 1] : g + 2.4, L = Math.min(s1 - s0 - .8, (z - to) * .9), x0 = i % 2 ? s1 - .2 : s0 + .2, k = i % 2 ? -1 : 1, m = Math.max(3, Math.round((z - to) / .22)); if (to < z - 1) for (let j = 1; j < m; j++) { col(); const q = j / m, s = x0 + k * L * q, y = z - (z - to) * q; O.box(F, Math.min(s, s + k * .22), Math.max(s, s + k * .22), y - .02, y, D - .62, D - .06, NOBACK) }
    if (to < z - 1) for (const d of [D - .62, D - .06]) { col(); const p = (s: number, y: number) => [F.u(s, d), F.v(s, d), y]; for (const q of [1, -1]) O.facing(p(x0, z - .16), p(x0 + k * L, to - .16), p(x0 + k * L, to), p(x0, z), F.nu * q, F.nv * q, 0) }
  })
  b.mats[R.metal] = save; void lathe
}

/** ints: wall, s0, s1, z0, z1, depth mm, picture, kind (0 board on the wall, 1 hanging out over the pavement). S is the lettering, on its own picture */
export function sign(O: Geo, S: Geo, b: Building, w: WallX, a: number[], R_: number[][]): void {
  const [s0, s1, z0, z1] = a.slice(1, 5).map(x => x / 100), d = a[5] / 1000, r = R_[a[6]], F = w.F; if (!r) return
  const face = (E: Fr, p: number, q: number, y: number) => { const v = [[p, z0, r[0], r[3]], [q, z0, r[2], r[3]], [q, z1, r[2], r[1]], [p, z1, r[0], r[1]]].map(([s, z, tu, tv]) => S.vert(E.u(s, y), E.v(s, y), z, E.nu, E.nv, 0, tu, tv)); S.tri(v[0], v[1], v[2]); S.tri(v[0], v[2], v[3]) }
  if (a[7] === 1) {
    const L = s1 - s0, E = F.side(s0, .22, false), B = F.side(s0 + .07, .22 + L, true); face(E, 0, L, .002); face(B, 0, L, .002)
    O.m = 42; O.r = O.g = O.b = 255; O.w = .3; O.box(F, s0 - .01, s0 + .08, z0 - .02, z0, .2, .24 + L, 31); O.box(F, s0 - .01, s0 + .08, z1, z1 + .02, .2, .24 + L, 31); O.box(F, s0 + .02, s0 + .05, z1 + .02, z1 + .07, 0, .24 + L, 31); O.box(F, s0 - .01, s0 + .08, z0, z1, .22 + L, .24 + L, FRONT); return
  }
  O.m = 24; O.r = O.g = O.b = 200; O.w = .2; O.box(F, s0 - .03, s1 + .03, z0 - .03, z1 + .03, .04, d - .012, 31); face(F, s0, s1, d)
}
