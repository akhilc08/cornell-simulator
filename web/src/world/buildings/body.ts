// Walls with real openings, and the mouldings that run along them.
import type { Building, Block, Edge, Wall } from './format.ts'
import { Fr, Geo } from './geo.ts'

export const R = { wall: 0, gable: 1, base: 2, trim: 3, sash: 4, roof: 5, roof2: 6, door: 7, accent: 8, chimney: 9, soffit: 10, metal: 11, deck: 12, stone: 13, flat: 14, rail: 15 }

export interface WallX extends Wall { F: Fr; ma: number[]; mb: number[]; ca: number; cb: number; uo: number; holes: number[][]; op: number[][]; B: Block; i: number; zt: number }
export interface EdgeX extends Edge { F: Fr; L: number; ma: number[]; mb: number[]; pa: boolean; pb: boolean }

/** Sets the material of a role. shade varies the tint a little. */
export function role(O: Geo, b: Building, r: number, shade = 1, w = -1): void { const m = b.mats[r] ?? b.mats[0]; O.m = m.id; O.r = Math.min(255, m.r * shade); O.g = Math.min(255, m.g * shade); O.b = Math.min(255, m.b * shade); O.w = w >= 0 ? w : m.w }

export function rand(seed: number): () => number { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296 } }

const mitre = (ax: number, ay: number, bx: number, by: number): number[] => { const k = 1 + ax * bx + ay * by; return k < .25 ? [bx, by] : [(ax + bx) / k, (ay + by) / k] }
const near = (a: number, b: number, c: number, d: number, e = .015) => Math.abs(a - c) < e && Math.abs(b - d) < e

/** Frames, corner mitres and running lengths for the walls and roof edges of a building. */
export function prepare(b: Building): { walls: WallX[]; edges: EdgeX[][] } {
  const walls: WallX[] = [], edges: EdgeX[][] = []
  b.blocks.forEach((B, k) => {
    const W = B.walls as WallX[]; let run = (b.num % 97) * .037 + k * 1.7
    for (const w of W) { w.F = Fr.ab(w.au, w.av, w.bu, w.bv); w.holes = []; w.op = []; w.B = B; w.i = walls.length; w.uo = run; run += w.L; w.zt = Math.max(...w.top.filter((_, i) => i & 1)); walls.push(w) }
    W.forEach((w, i) => {
      const n = W[(i + 1) % W.length], p = W[(i + W.length - 1) % W.length], own = [w.F.nu, w.F.nv]
      const cr = (a: Fr, c: Fr) => a.tu * c.tv - a.tv * c.tu
      if (near(w.bu, w.bv, n.au, n.av)) { w.mb = mitre(w.F.nu, w.F.nv, n.F.nu, n.F.nv); w.cb = cr(w.F, n.F) } else { w.mb = own; w.cb = 9 }
      if (near(w.au, w.av, p.bu, p.bv)) { w.ma = mitre(p.F.nu, p.F.nv, w.F.nu, w.F.nv); w.ca = cr(p.F, w.F) } else { w.ma = own; w.ca = 9 }
    })
    const E = B.edges as EdgeX[]
    for (const e of E) { e.F = Fr.ab(e.au, e.av, e.bu, e.bv); e.L = Math.hypot(e.bu - e.au, e.bv - e.av) }
    for (const e of E) {
      const n = E.find(q => q !== e && near(q.au, q.av, e.bu, e.bv)), p = E.find(q => q !== e && near(q.bu, q.bv, e.au, e.av)), own = [e.F.nu, e.F.nv]
      e.pb = !!n && n.nb !== 2; e.pa = !!p && p.nb !== 2
      e.mb = e.pb && n ? mitre(e.F.nu, e.F.nv, n.F.nu, n.F.nv) : own; e.ma = e.pa && p ? mitre(p.F.nu, p.F.nv, e.F.nu, e.F.nv) : own
    }
    edges.push(E)
  })
  return { walls, edges }
}

export function topAt(top: number[], s: number): number { const n = top.length; for (let i = 2; i < n; i += 2) if (s <= top[i] || i === n - 2) { const a = top[i - 2], c = top[i]; return c - a < 1e-6 ? top[i + 1] : top[i - 1] + (top[i + 1] - top[i - 1]) * (s - a) / (c - a) } return top[1] }

const uniq = (a: number[], e = .004): number[] => { a.sort((x, y) => x - y); const o: number[] = []; for (const x of a) if (!o.length || x - o[o.length - 1] > e) o.push(x); return o }

/** One wall: rows and columns from its openings, everything cut to the roof line. bands: [z from, role] from the bottom up. */
export function wallFace(O: Geo, b: Building, w: WallX, bands: [number, number][], z0: number, lift: number, rows: number[], wet: boolean): void {
  const F = w.F, top = lift ? w.top.map((x, i) => i & 1 ? x + lift : x) : w.top, zmax = w.zt + lift
  const S = uniq([0, w.L, ...top.filter((_, i) => !(i & 1)), ...w.holes.flatMap(h => [h[0], h[1]])].map(s => Math.min(w.L, Math.max(0, s))))
  const Z = uniq([z0, zmax, ...bands.map(q => q[0]), ...rows, ...w.holes.flatMap(h => [h[2], h[3]])].filter(z => z >= z0 && z <= zmax))
  if (Z.length < 2 || S.length < 2) return
  O.du = w.uo; const outdoors = w.on === 0
  const gz = (s: number) => w.g0 + (w.g1 - w.g0) * s / w.L
  let ids: Int32Array | null = null, last = -1, w0 = 0
  const node = (i: number, j: number) => { const k = i * Z.length + j; let v = ids![k]; if (v < 0) { v = ids![k] = put(S[i], Z[j]) } return v }
  const put = (s: number, z: number) => {
    let a = w0
    if (wet && outdoors) { const h = z - gz(s); if (h < .7) a = Math.max(a, .72 - (.72 - w0) * Math.max(0, h) / .7) }
    if (wet) for (const h of w.holes) if (Math.abs(z - h[2]) < .01 && s >= h[0] - .01 && s <= h[1] + .01) a = Math.max(a, Math.min(.8, w0 + .3))
    return O.vert(F.u(s, 0), F.v(s, 0), z, F.nu, F.nv, 0, s, z - bandAt.z, a)
  }
  const bandAt = { z: 0, r: 0 }
  for (let j = 0; j + 1 < Z.length; j++) {
    const lo = Z[j], hi = Z[j + 1], mid = (lo + hi) / 2; let k = 0; while (k + 1 < bands.length && bands[k + 1][0] <= mid) k++
    if (k !== last) { last = k; role(O, b, bands[k][1]); w0 = O.w; bandAt.z = bands[k][0]; bandAt.r = bands[k][1]; ids = new Int32Array(S.length * Z.length).fill(-1) }
    for (let i = 0; i + 1 < S.length; i++) {
      const a = S[i], c = S[i + 1], m = (a + c) / 2, ta = topAt(top, a + 1e-5), tc = topAt(top, c - 1e-5)
      if (lo >= Math.max(ta, tc) - 1e-4 || w.holes.some(h => m > h[0] && m < h[1] && mid > h[2] && mid < h[3])) continue
      if (hi <= Math.min(ta, tc) + 1e-4) { const p = node(i, j), q = node(i + 1, j), r = node(i + 1, j + 1), t = node(i, j + 1); O.tri(p, q, r); O.tri(p, r, t); continue }
      // the roof line crosses this cell
      const P: number[] = [], add = (s: number, z: number) => { P.push(s, z) }, sl = (tc - ta) / (c - a), at = (z: number) => a + (z - ta) / sl
      if (lo < ta) add(a, lo); if (lo < ta !== lo < tc) add(at(lo), lo); if (lo < tc) add(c, lo)
      if (hi < tc) { add(c, hi); if (hi >= ta) add(at(hi), hi) } else if (tc > lo) add(c, tc)
      if (hi < ta) { if (hi >= tc) add(at(hi), hi); add(a, hi) } else if (ta > lo) add(a, ta)
      const v: number[] = []; for (let q = 0; q < P.length; q += 2) v.push(put(P[q], P[q + 1])); for (let q = 1; q + 1 < v.length; q++) O.tri(v[0], v[q], v[q + 1])
    }
  }
  O.du = 0
}

/** A profile [d, z, d, z ...] (d outwards, from the bottom up as seen from outside) carried along a line with mitred ends. z is added to za and zb. */
export function sweep(O: Geo, au: number, av: number, bu: number, bv: number, za: number, zb: number, ma: number[], mb: number[], nu: number, nv: number, prof: number[], caps = 0, wet?: number[]): void {
  const L = Math.hypot(bu - au, bv - av); if (L < .02) return; const tu = (bu - au) / L, tv = (bv - av) / L; let run = 0
  for (let i = 0; i + 3 < prof.length; i += 2) {
    const d0 = prof[i], z0 = prof[i + 1], d1 = prof[i + 2], z1 = prof[i + 3], l = Math.hypot(d1 - d0, z1 - z0); if (l < 1e-5) continue
    let nd = (z1 - z0) / l, nz = -(d1 - d0) / l; if (nz > .8 && l < .13 && Math.max(d0, d1) > .001) { nd = .8; nz = .6 }
    const w0 = wet ? wet[i / 2] : O.w, w1 = wet ? wet[i / 2 + 1] : O.w
    const p = O.vert(au + ma[0] * d0, av + ma[1] * d0, za + z0, nu * nd, nv * nd, nz, (ma[0] * tu + ma[1] * tv) * d0, run, w0), q = O.vert(bu + mb[0] * d0, bv + mb[1] * d0, zb + z0, nu * nd, nv * nd, nz, L + (mb[0] * tu + mb[1] * tv) * d0, run, w0)
    const r = O.vert(bu + mb[0] * d1, bv + mb[1] * d1, zb + z1, nu * nd, nv * nd, nz, L + (mb[0] * tu + mb[1] * tv) * d1, run + l, w1), t = O.vert(au + ma[0] * d1, av + ma[1] * d1, za + z1, nu * nd, nv * nd, nz, (ma[0] * tu + ma[1] * tv) * d1, run + l, w1)
    O.tri(p, q, r); O.tri(p, r, t); run += l
  }
  for (const end of [1, 2]) if (caps & end) {
    const u = end === 1 ? au : bu, v = end === 1 ? av : bv, z = end === 1 ? za : zb, m = end === 1 ? ma : mb, q = end === 1 ? -1 : 1, i0 = O.n, n = prof.length / 2
    for (let i = 0; i < n; i++) O.vert(u + m[0] * prof[2 * i], v + m[1] * prof[2 * i], z + prof[2 * i + 1], tu * q, tv * q, 0, prof[2 * i], prof[2 * i + 1])
    for (let i = 1; i + 1 < n; i++) if (end === 1) O.tri(i0, i0 + i, i0 + i + 1); else O.tri(i0, i0 + i + 1, i0 + i)
  }
}
export const sweepWall = (O: Geo, w: WallX, za: number, zb: number, prof: number[], caps = 0, s0 = 0, s1 = w.L) => {
  const a = s0 <= .001, c = s1 >= w.L - .001, n = [w.F.nu, w.F.nv]
  sweep(O, w.F.u(s0, 0), w.F.v(s0, 0), w.F.u(s1, 0), w.F.v(s1, 0), za, zb, a ? w.ma : n, c ? w.mb : n, n[0], n[1], prof, caps | (a && w.ca !== 9 ? 0 : 1) | (c && w.cb !== 9 ? 0 : 2))
}
/** round thing standing upright: profile [r, z ...] from the bottom up */
export function lathe(O: Geo, u: number, v: number, prof: number[], seg: number, z0 = 0): void {
  let run = 0
  for (let i = 0; i + 3 < prof.length; i += 2) {
    const r0 = prof[i], a0 = prof[i + 1] + z0, r1 = prof[i + 2], a1 = prof[i + 3] + z0, l = Math.hypot(r1 - r0, a1 - a0); if (l < 1e-5) continue
    const nr = (a1 - a0) / l, nz = -(r1 - r0) / l, R2 = Math.max(r0, r1), i0 = O.n
    for (let k = 0; k <= seg; k++) { const t = k / seg * Math.PI * 2, c = Math.cos(t), s = Math.sin(t); O.vert(u + c * r0, v + s * r0, a0, c * nr, s * nr, nz, t * R2, run); O.vert(u + c * r1, v + s * r1, a1, c * nr, s * nr, nz, t * R2, run + l) }
    for (let k = 0; k < seg; k++) { const p = i0 + k * 2; if (r0 > 1e-4) O.tri(p, p + 2, p + 1); if (r1 > 1e-4) O.tri(p + 1, p + 2, p + 3) }
    run += l
  }
}
