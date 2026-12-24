// Things people stand on: porches, stoops, steps, balconies. A porch is an open line of points from the house wall out and back.
import type { Building } from './format.ts'
import { Fr, Geo, Glass, ALL, FRONT, LEFT, RIGHT, TOP, BOTTOM } from './geo.ts'
import { R, role, sweep, lathe } from './body.ts'

const box4 = (O: Geo, u: number, v: number, F: Fr, w: number, z0: number, z1: number, caps = 0, d = w) => { const G = new Fr(u - F.tu * w / 2 + F.nu * d / 2, v - F.tv * w / 2 + F.nv * d / 2, F.tu, F.tv); O.box(G, 0, w, z0, z1, -d, 0, FRONT | LEFT | RIGHT | 32 | caps) }

/** kinds: 0 boxed square post, 1 round Tuscan, 2 turned, 3 tapered on a pier, 4 thin steel, 5 plain 4x4 */
export function column(O: Geo, b: Building, u: number, v: number, F: Fr, w: number, z0: number, z1: number, kind: number, lod: number): void {
  role(O, b, R.trim)
  if (lod === 2) { box4(O, u, v, F, w * .8, z0, z1); return }
  if (kind === 1) { const r = w / 2, h = z1 - z0; box4(O, u, v, F, w * 1.35, z0, z0 + .06, TOP); box4(O, u, v, F, w * 1.35, z1 - .06, z1, BOTTOM); lathe(O, u, v, [r * 1.25, .06, r * 1.3, .09, r * 1.2, .13, r, .16, r, h * .35, r * .84, h - .2, r * .84, h - .17, r * .95, h - .165, r * .95, h - .145, r * .84, h - .14, r * .86, h - .11, r * 1.2, h - .06], lod ? 8 : 18, z0); return }
  if (kind === 2) { const r = w / 2, h = z1 - z0; box4(O, u, v, F, w, z0, z0 + .75, TOP); box4(O, u, v, F, w, z1 - .42, z1, BOTTOM); lathe(O, u, v, [r * .9, .75, r * .62, .79, r * .95, .84, r * .6, .9, r * .72, 1.0, r * .92, (h + .4) / 2 - .1, r * .74, h - .62, r * .6, h - .54, r * .95, h - .49, r * .62, h - .45, r * .9, h - .42], lod ? 6 : 12, z0); return }
  if (kind === 3) { const zp = z0 + .95; role(O, b, R.base); box4(O, u, v, F, w * 1.7, z0, zp); role(O, b, R.stone); box4(O, u, v, F, w * 1.9, zp, zp + .07, TOP | BOTTOM); role(O, b, R.trim); const a = w * .62, t = w * .42, p = (q: number, s: number, z: number) => [u + F.tu * q + F.nu * s, v + F.tv * q + F.nv * s, z], z = zp + .07; for (const [x, y, X, Y] of [[-1, 1, 1, 1], [1, 1, 1, -1], [1, -1, -1, -1], [-1, -1, -1, 1]]) O.four(p(x * a, y * a, z), p(X * a, Y * a, z), p(X * t, Y * t, z1 - .07), p(x * t, y * t, z1 - .07)); box4(O, u, v, F, w * 1.05, z1 - .07, z1, BOTTOM); return }
  if (kind === 4) { role(O, b, R.metal); box4(O, u, v, F, w * .6, z0, z1); return }
  if (kind === 5) { box4(O, u, v, F, w * .7, z0, z1); return }
  box4(O, u, v, F, w, z0, z1); if (!lod) { box4(O, u, v, F, w + .05, z0, z0 + .16, TOP); box4(O, u, v, F, w + .02, z0 + .16, z0 + .19, TOP); box4(O, u, v, F, w + .05, z1 - .11, z1, BOTTOM); box4(O, u, v, F, w + .02, z1 - .15, z1 - .11, BOTTOM) }
}

/** railing on a frame between s0 and s1. kinds: 1 square balusters, 2 solid boarded, 3 thin metal pickets, 4 glass, 5 horizontal rails */
export function rail(O: Geo, G: Glass, b: Building, F: Fr, s0: number, s1: number, z: number, h: number, kind: number, lod: number, z1 = z): void {
  const L = s1 - s0; if (L < .15 || !kind) return; const y = (s: number) => z + (z1 - z) * (s - s0) / L, bar = (h0: number, t: number, d: number) => { const a = [F.u(s0, d / 2), F.v(s0, d / 2)], c = [F.u(s1, d / 2), F.v(s1, d / 2)], n = [F.nu, F.nv]; sweep(O, a[0], a[1], c[0], c[1], z + h0, z1 + h0, n, n, n[0], n[1], [-d, 0, 0, 0, 0, t, -d, t, -d, 0]) }
  if (kind === 2) { role(O, b, R.wall); O.four([F.u(s0, .05), F.v(s0, .05), y(s0)], [F.u(s1, .05), F.v(s1, .05), y(s1)], [F.u(s1, .05), F.v(s1, .05), y(s1) + h - .05], [F.u(s0, .05), F.v(s0, .05), y(s0) + h - .05]); O.four([F.u(s1, -.05), F.v(s1, -.05), y(s1)], [F.u(s0, -.05), F.v(s0, -.05), y(s0)], [F.u(s0, -.05), F.v(s0, -.05), y(s0) + h - .05], [F.u(s1, -.05), F.v(s1, -.05), y(s1) + h - .05]); role(O, b, R.trim); bar(h - .05, .05, .16); return }
  const metal = kind >= 3; role(O, b, metal ? R.metal : R.rail)
  if (kind === 4) { bar(h - .04, .04, .05); if (lod < 2) bar(.06, .03, .04); G.seed = .5; G.lit = 0; G.blind = 0; G.frost = .35; G.nx = Math.max(1, Math.round(L / 1.2)); G.ny = 1; G.bar = .03; G.frame = 0; G.open(s0, z, L, h); G.pane(F, s0, s1, z + .1, z + h - .05, 0); G.frost = 0; G.bar = 0; return }
  if (lod === 2) { bar(h - .06, .06, .06); return }
  bar(h - .045, .045, metal ? .04 : .085); if (kind !== 5) bar(.07, metal ? .03 : .045, metal ? .03 : .06)
  if (kind === 5) { for (let k = 1; k < 6; k++) bar(h * k / 6.4, .012, .012); return }
  if (lod === 0) { const p = metal ? .115 : .125, w = metal ? .016 : .036, n = Math.max(1, Math.round(L / p)); for (let i = 0; i < n; i++) { const s = s0 + L * (i + .5) / n, q = y(s) + .1, t = y(s) + h - .045; O.box(F, s - w / 2, s + w / 2, q, t, -w / 2, w / 2, FRONT | LEFT | RIGHT | 32) } }
}

/** flight of steps running outwards from depth d0 on a frame; top step level with z1. solid: masonry, otherwise open wooden stringers */
export function steps(O: Geo, G: Glass, b: Building, F: Fr, s0: number, s1: number, d0: number, z1: number, z0: number, solid: boolean, railKind: number, lod: number): number {
  const n = Math.max(1, Math.round((z1 - z0) / .175)), h = (z1 - z0) / n, t = .29; role(O, b, solid ? R.stone : R.deck, solid ? .85 : 1, .45)
  if (lod === 2) { O.four([F.u(s0, d0 + n * t), F.v(s0, d0 + n * t), z0], [F.u(s1, d0 + n * t), F.v(s1, d0 + n * t), z0], [F.u(s1, d0), F.v(s1, d0), z1], [F.u(s0, d0), F.v(s0, d0), z1]); return n * t }
  for (let i = 1; i < n; i++) {
    const z = z1 - h * i, a = d0 + (i - 1) * t, e = d0 + i * t
    if (solid) { O.quad(F, s0, s1, z - h - (i === n - 1 ? .25 : 0), z, e); O.level(F, s0, s1, a, e, z, true); O.cheek(F, s0, a, e, z0 - .3, z, false); O.cheek(F, s1, a, e, z0 - .3, z, true) }
    else { const i0 = O.n; O.box(F, s0, s1, z - .04, z, a - .02, e, TOP); for (let q = i0; q < O.n; q++) { const x = O.T[2 * q]; O.T[2 * q] = O.T[2 * q + 1] + i * .37; O.T[2 * q + 1] = x } O.box(F, s0, s1, z - .04, z, a - .02, e, ALL & ~32 & ~TOP); role(O, b, R.trim, .9); O.quad(F, s0 + .03, s1 - .03, z - h, z - .04, e - .035); role(O, b, R.deck, 1, .45) }
  }
  if (n > 0) { role(O, b, solid ? R.stone : R.trim, .85); O.quad(F, s0, s1, z1 - h - (n === 1 ? .3 : 0), z1 - .001, d0) }
  if (!solid) { role(O, b, R.trim, .9); const D = d0 + (n - 1) * t; for (const [s, r] of [[s0 + .02, false], [s1 - .02, true]] as [number, boolean][]) { const q = r ? 1 : -1, P = (d: number, z: number) => [F.u(s, d), F.v(s, d), z]; const a = P(d0, z1 - h - .32), c = P(D + .04, z0 - .1), e = P(D + .04, z0 + h - .02), f = P(d0, z1 - .04); if (q > 0) O.four(c, a, f, e); else O.four(a, c, e, f) } }
  if (railKind && n >= 3) { const D = d0 + (n - 1) * t; for (const s of [s0 + .04, s1 - .04]) { const E = new Fr(F.u(s, d0), F.v(s, d0), F.nu, F.nv); rail(O, G, b, E, 0, D - d0, z1, .88, railKind, lod, z0 + h); role(O, b, railKind >= 3 ? R.metal : R.trim); const w = railKind >= 3 ? .04 : .1; box4(O, F.u(s, D), F.v(s, D), F, w, z0 - .05, z0 + h + .98, TOP) } }
  return n * t
}

/** triangles of a simple outline, any shape, wound like the outline */
export function ears(P: number[][]): number[][] {
  const n = P.length, I = P.map((_, i) => i), out: number[][] = [], cr = (a: number[], b: number[], c: number[]) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); let A = 0; for (let i = 0; i < n; i++) { const a = P[i], b = P[(i + 1) % n]; A += a[0] * b[1] - b[0] * a[1] } const w = A > 0 ? 1 : -1
  for (let guard = 0; I.length > 3 && guard < 200; guard++) { let done = false; for (let k = 0; k < I.length; k++) { const a = I[(k + I.length - 1) % I.length], b = I[k], c = I[(k + 1) % I.length]; if (cr(P[a], P[b], P[c]) * w <= 1e-9) continue; if (I.some(q => q !== a && q !== b && q !== c && cr(P[a], P[b], P[q]) * w >= -1e-9 && cr(P[b], P[c], P[q]) * w >= -1e-9 && cr(P[c], P[a], P[q]) * w >= -1e-9)) continue; out.push([a, b, c]); I.splice(k, 1); done = true; break } if (!done) { let k = I.findIndex((b, i) => Math.abs(cr(P[I[(i + I.length - 1) % I.length]], P[b], P[I[(i + 1) % I.length]])) < 1e-6); if (k < 0) k = 0; I.splice(k, 1) } }
  if (I.length === 3) out.push([I[0], I[1], I[2]]); return out
}

/** ints: n points, u v each, floor, beam bottom, beam height, column kind, column width, spacing, rail kind, step edge (-1 none), step centre, step width, ground at the steps, roof kind, roof at the wall, roof at the edge, overhang, skirt, solid, wall of the house
 *  roof kinds: 0 lean-to, 1 hipped, 2 flat, 3 gable to the front, 4 flat with a balustrade, 9 none (the measured roof is above) */
export function porch(O: Geo, G: Glass, b: Building, a: number[], lod: number): void {
  const n = a[0], P: number[][] = []; let i = 1; for (let k = 0; k < n; k++) { P.push([a[i] / 100, a[i + 1] / 100]); i += 2 }
  const [zf, zb, bh, , cw, sp] = a.slice(i, i + 6).map(x => x / 100), ck = a[i + 3], rk = a[i + 6], se = a[i + 7], [ss, sw, zg] = a.slice(i + 8, i + 11).map(x => x / 100), rf = a[i + 11], [zw, zo, ov] = a.slice(i + 12, i + 15).map(x => x / 100), skirt = a[i + 15], solid = a[i + 16] === 1
  const E = P.slice(0, -1).map((p, k) => Fr.ab(p[0], p[1], P[k + 1][0], P[k + 1][1])), Ls = P.slice(0, -1).map((p, k) => Math.hypot(P[k + 1][0] - p[0], P[k + 1][1] - p[1]))
  const mit = (k: number): number[] => { if (k === 0) return [E[0].nu, E[0].nv]; if (k === n - 1) return [E[n - 2].nu, E[n - 2].nv]; const p = E[k - 1], q = E[k], c = 1 + p.nu * q.nu + p.nv * q.nv; return c < .2 ? [q.nu, q.nv] : [(p.nu + q.nu) / c, (p.nv + q.nv) / c] }, M = P.map((_, k) => mit(k))
  const along = (prof: number[], z: number) => E.forEach((F, k) => sweep(O, P[k][0], P[k][1], P[k + 1][0], P[k + 1][1], z, z, M[k], M[k + 1], F.nu, F.nv, prof))
  const Q = P.map((p, k) => [p[0], p[1]]), tr = ears(Q); let area = 0; Q.forEach((a, k) => { const c = Q[(k + 1) % n]; area += a[0] * c[1] - c[0] * a[1] })
  const lg = Ls.indexOf(Math.max(...Ls)), H = E[lg]                      // boards run away from the longest side
  const flat = (z: number, up: boolean, d = 0) => { const v = P.map((p, k) => { const u = p[0] + M[k][0] * d, w = p[1] + M[k][1] * d; return O.vert(u, w, z, 0, 0, up ? 1 : -1, u * H.tu + w * H.tv, u * H.nu + w * H.nv) }); for (const [a, b_, c] of tr) if (up === area > 0) O.tri(v[a], v[b_], v[c]); else O.tri(v[a], v[c], v[b_]) }
  if (lod === 3) { if (ck < 0) return; role(O, b, R.trim); along([0, 0, 0, bh], zb); if (rf !== 9) porchRoof(O, G, b, P, E, Ls, M, zb + bh, zw, zo, ov, rf, 3); return }      // from afar: a roof with an edge
  // floor
  const lip = .06; role(O, b, solid ? R.stone : R.deck); flat(zf, true, lip); role(O, b, solid ? R.stone : R.trim); along([lip - .02, -.03, lip, -.03, lip, 0], zf); along(solid ? [0, zg - zf - .4, 0, -.03] : [0, -.24, 0, -.03], zf); if (!solid && lod < 2) { role(O, b, R.deck, .3); flat(zf - .24, false) }
  if (!solid && skirt && zf - zg > .3) { if (skirt === 2) { role(O, b, R.base); along([-.05, zg - zf - .5, -.05, -.24], zf) } else { O.m = 41; O.r = O.g = O.b = 10; O.w = 0; along([-.1, zg - zf - .3, -.1, -.24], zf); role(O, b, R.trim, .92, .5); if (lod === 0) E.forEach((F, k) => { const c = Math.max(1, Math.round(Ls[k] / .14)), q = Ls[k] / c; for (let j = 0; j < c; j++) O.quad(F, j * q + .012, (j + 1) * q - .03, zg - .15, zf - .24, -.03); O.quad(F, 0, Ls[k], zf - .34, zf - .24, -.02) }); else along([-.04, zg - zf - .2, -.04, -.24], zf) } }
  // columns, beam, ceiling, rails
  const back = cw / 2 + .02
  E.forEach((F, k) => {
    const L = Ls[k], pos: number[] = [], first = k === 0, lastE = k === n - 2, lo = first ? .06 : -0, hi = L - (lastE ? .06 : 0)
    const pt = (s: number) => [F.u(s, -back), F.v(s, -back)]
    const free = [lo + (first ? 0 : back), hi - (lastE ? 0 : back)]
    if (k === se) { const c0 = Math.max(free[0], ss - sw / 2 - cw * .6), c1 = Math.min(free[1], ss + sw / 2 + cw * .6); pos.push(free[0]); for (const [p, q] of [[free[0], c0], [c1, free[1]]]) { const m = Math.floor((q - p) / sp + .35); if (p !== free[0]) pos.push(p); for (let j = 1; j < m; j++) pos.push(p + (q - p) * j / m); if (q !== free[1] && q - p > .5) pos.push(q) } pos.push(free[1]) }
    else { const m = Math.max(1, Math.round((free[1] - free[0]) / sp)); for (let j = 0; j <= m; j++) pos.push(free[0] + (free[1] - free[0]) * j / m) }
    pos.sort((x, y) => x - y); const Q = pos.filter((s, j) => !j || s - pos[j - 1] > cw * 1.4)
    if (ck >= 0) Q.forEach((s, j) => { if (!(first && j === 0) && !(j === Q.length - 1)) { const p = pt(s); column(O, b, p[0], p[1], F, cw, zf, zb, ck, lod) } else if (j === Q.length - 1 && !lastE) { const p = pt(s); column(O, b, p[0], p[1], F, cw, zf, zb, ck, lod) } else if (lod < 2) { const p = pt(s); column(O, b, p[0], p[1], F, cw * .7, zf, zb, ck === 1 || ck === 2 || ck === 3 ? 0 : ck, 1) } })
    if (rk) for (let j = 0; j + 1 < Q.length; j++) { const s0 = Q[j] + cw / 2, s1 = Q[j + 1] - cw / 2; if (k === se && (s0 + s1) / 2 > ss - sw / 2 && (s0 + s1) / 2 < ss + sw / 2) continue; const H = new Fr(F.u(0, -back), F.v(0, -back), F.tu, F.tv); rail(O, G, b, H, s0, s1, zf, .86, rk, lod) }
    if (k === se) steps(O, G, b, F, ss - sw / 2, ss + sw / 2, lip, zf, zg, solid, zf - zg > .55 ? (solid ? 3 : rk || 1) : 0, lod)
  })
  if (ck < 0) return
  const o = 0; role(O, b, R.trim); along([o - cw - .02, 0, o, 0, o, bh, o - cw - .02, bh, o - cw - .02, 0], zb); role(O, b, R.soffit); if (lod < 2) flat(zb + bh * .8, false)
  if (rf === 9) return
  porchRoof(O, G, b, P, E, Ls, M, zb + bh, zw, zo, ov, rf, lod)
}

function porchRoof(O: Geo, G: Glass, b: Building, P: number[][], E: Fr[], Ls: number[], M: number[][], z: number, zw: number, zo: number, ov: number, rf: number, lod: number): void {
  const n = P.length, out = P.map((p, k) => [p[0] + M[k][0] * ov, p[1] + M[k][1] * ov]), t = .15, S = (prof: number[]) => { if (lod < 3) E.forEach((F, k) => sweep(O, P[k][0], P[k][1], P[k + 1][0], P[k + 1][1], zo, zo, M[k], M[k + 1], F.nu, F.nv, prof)) }
  role(O, b, R.soffit); S([0, -t, ov, -t]); role(O, b, R.trim); S([ov, -t, ov, -.01]); if (z < zo - t) S([0, z - zo, 0, -t])
  if (rf === 2 || rf === 4) { role(O, b, R.flat); const v = out.map(p => O.vert(p[0], p[1], zo + .02, 0, 0, 1, p[0], p[1])); for (let k = 1; k + 1 < n; k++) O.tri(v[0], v[k], v[k + 1]); role(O, b, R.trim); S([ov, -.01, ov + .03, 0, ov + .03, .05, ov - .05, .05]); if (rf === 4) E.forEach((F, k) => { const m = Math.max(1, Math.round(Ls[k] / 2)); rail(O, G, b, new Fr(F.u(0, -.12), F.v(0, -.12), F.tu, F.tv), .1, Ls[k] - .1, zo + .04, .8, 1, lod); for (let j = 0; j <= m; j++) { role(O, b, R.trim); const s = .06 + (Ls[k] - .12) * j / m; box4(O, F.u(s, -.12), F.v(s, -.12), F, .13, zo, zo + .92, TOP) } }); return }
  const a = P[0], c = P[n - 1], W = Math.hypot(c[0] - a[0], c[1] - a[1]), T = [(c[0] - a[0]) / W, (c[1] - a[1]) / W], N = [T[1], -T[0]], up = (p: number[], q: number[], r: number[], s: number[]) => O.facing(p, q, r, s, 0, 0, 1), dn = (p: number[], q: number[], r: number[], s: number[]) => O.facing(p, q, r, s, 0, 0, -1)
  let D = 0; for (const p of P) D = Math.max(D, (p[0] - a[0]) * N[0] + (p[1] - a[1]) * N[1]); const q = (s: number, d: number, h: number) => [a[0] + T[0] * s + N[0] * d, a[1] + T[1] * s + N[1] * d, h], g = zo + .004, lo = q(-ov, D + ov, g), ro = q(W + ov, D + ov, g)
  role(O, b, R.roof2)
  if (rf === 0) {
    up(lo, ro, q(W + ov, 0, zw), q(-ov, 0, zw)); const sl = (zw - zo) / (D + ov)
    for (const r of [false, true]) {
      const s = r ? W : 0, x = r ? W + ov : -ov, k = r ? 1 : -1; role(O, b, R.gable); O.facing(q(s, 0, z), q(s, D, z), q(s, D, zo + sl * ov - .03), q(s, 0, zw - .03), T[0] * k, T[1] * k, 0)
      role(O, b, R.trim); O.facing(q(x, 0, zw - t), q(x, D + ov, zo - t), q(x, D + ov, zo), q(x, 0, zw), T[0] * k, T[1] * k, 0); dn(q(x, 0, zw - t), q(x, D + ov, zo - t), q(s, D + ov, zo - t), q(s, 0, zw - t))
    }
  } else if (rf === 1) {
    const m = Math.min((D + ov) * .95, (W + 2 * ov) / 2 - .05), l = q(-ov + m, 0, zw), r = q(W + ov - m, 0, zw); up(lo, ro, r, l); up(q(-ov, 0, g), lo, l, l); up(ro, q(W + ov, 0, g), r, r)
  } else if (rf === 3) {
    const m = W / 2, f = q(m, D + ov, zw), k = q(m, -.6, zw); up(q(-ov, -.02, g), lo, f, k); up(ro, q(W + ov, -.02, g), k, f)
    role(O, b, R.gable); O.poly(new Fr(q(0, D, 0)[0], q(0, D, 0)[1], T[0], T[1]), [0, z, W, z, W, zo - .02, m, zw - .1, 0, zo - .02], 0)
    role(O, b, R.trim); O.facing(q(-ov, D + ov, zo - t), q(m, D + ov, zw - t), q(m, D + ov, zw), q(-ov, D + ov, zo), N[0], N[1], 0); O.facing(q(m, D + ov, zw - t), q(W + ov, D + ov, zo - t), q(W + ov, D + ov, zo), q(m, D + ov, zw), N[0], N[1], 0)
    role(O, b, R.soffit); dn(q(m, D, zw - t), q(m, D + ov, zw - t), q(-ov, D + ov, zo - t), q(-ov, D, zo - t)); dn(q(W + ov, D, zo - t), q(W + ov, D + ov, zo - t), q(m, D + ov, zw - t), q(m, D, zw - t))
  }
}

/** balcony: frame of the wall, s0..s1, floor height, depth, rail kind, kind 0 concrete slab 1 wood 2 steel */
export function balcony(O: Geo, G: Glass, b: Building, F: Fr, s0: number, s1: number, z: number, D: number, rk: number, kind: number, lod: number): void {
  role(O, b, kind === 1 ? R.deck : kind === 0 ? R.stone : R.metal); const t = kind === 0 ? .2 : .16; O.box(F, s0, s1, z - t, z, 0, D, FRONT | LEFT | RIGHT | TOP | BOTTOM); const e = .06
  rail(O, G, b, new Fr(F.u(0, D - e), F.v(0, D - e), F.tu, F.tv), s0 + e, s1 - e, z, 1.05, rk, lod); rail(O, G, b, F.side(s0 + e, 0, false), .0, D - e, z, 1.05, rk, lod); const Q = F.side(s1 - e, D - e, true); rail(O, G, b, Q, 0, D - e, z, 1.05, rk, lod)
  role(O, b, kind === 1 ? R.trim : R.metal); for (const s of [s0 + e, s1 - e]) box4(O, F.u(s, D - e), F.v(s, D - e), F, kind === 1 ? .1 : .05, z, z + 1.08, TOP)
  if (kind === 1 && lod === 0) for (const s of [s0 + .1, s1 - .18]) { const f = (d: number, h: number) => [F.u(s, d), F.v(s, d), h], g = (d: number, h: number) => [F.u(s + .08, d), F.v(s + .08, d), h]; O.four(f(0, z - 1.0), f(D * .8, z - t), f(D * .8 - .12, z - t), f(0, z - .86)); O.four(g(D * .8, z - t), g(0, z - 1.0), g(0, z - .86), g(D * .8 - .12, z - t)); O.four(f(0, z - 1.0), g(0, z - 1.0), g(D * .8, z - t), f(D * .8, z - t)) }
}
