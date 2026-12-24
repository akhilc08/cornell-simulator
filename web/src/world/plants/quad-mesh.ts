// Builds the geometry of one real tree of the Arts Quad from its skeleton file (gen/trees/quad/<id>.qt, written by art/trees/quad/pack.py).
// No three.js in here: this runs in a worker (quad-worker.ts). Everything is in metres from the foot of the trunk, x east, y up, z south.
// Vertex formats are listed at Part. The materials that read them are in quad-material.ts.

export interface Head { id: string; key: string; h: number; r: number; dbh: number; base: number; foot: [number, number, number]; chains: number; nodes: number; arrays: [string, string, number, number][] }
export interface Skeleton {
  head: Head; nc: number; nn: number
  start: Uint32Array; count: Uint16Array; pr: Float32Array; pd: Float32Array; limb: Uint8Array; order: Uint8Array   // chains, thick to thin
  p: Float32Array; r: Float32Array; ao: Uint8Array; swing: Uint8Array; n: Int8Array                                  // nodes; n = direction of the light, octahedral
}
/** pos: x y z in mm, w = see part.  nrm: direction, w = see part.  col: sky seen, random, limb phase, swing.  uv: see part.
 *  bark   w = thickness in 0.1 mm (up to 3.2 m), nrm.w = how far up a buttress or knot (0..127), uv = tiles * 1024
 *  twigs  w = side (sign) * radius in 0.01 mm, nrm = direction of the twig
 *  leaves w = 0 stalk .. 1000 tip (flutter), nrm = way to the light from the crown, nrm.w = kind of sheet cell, uv = 0..65535 in the sheet */
export interface Part { index: Uint32Array; pos: Int16Array; nrm: Int8Array; col: Uint8Array; uv?: Int16Array | Uint16Array; count: number }
export interface Kind {                       // how leaves sit on a species, from gen/trees/quad/index.json
  leaf: { len: number; cells: number; cover: number; per: number; droop: number; fold: number; ang: [number, number]; face: number; petiole: number; opp: boolean; size: [number, number] }
  spray: { diag: number; cover: number }; bough: { diag: number; cover: number }; lai: number; tile: number; flare: number; needle: boolean
  haze: { area: number; w: number; l: number; depth: number }     // sprays of fine twigs: twig area of one, its size, how much of the light the fine twigs of a bare crown stop (optical depth)
}

export function decode(buf: ArrayBuffer): Skeleton {
  const n = new DataView(buf).getUint32(0, true), head: Head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n))), base = 4 + n, A: Record<string, any> = {}
  for (const [k, t, o, c] of head.arrays) A[k] = t === '<u2' ? new Uint16Array(buf, base + o, c) : t === '<i2' ? new Int16Array(buf, base + o, c) : t === '|i1' ? new Int8Array(buf, base + o, c) : new Uint8Array(buf, base + o, c)
  const nc = head.chains, nn = head.nodes, start = new Uint32Array(nc + 1); for (let i = 0; i < nc; i++) start[i + 1] = start[i] + A.count[i]
  const p = new Float32Array(nn * 3), r = new Float32Array(nn), pr = new Float32Array(nc), pd = new Float32Array(nc * 3), o: number[] = [0, 0, 0]
  for (let c = 0; c < nc; c++) {
    let x = 0, y = 0, z = 0
    for (let i = start[c]; i < start[c + 1]; i++) { x += A.x[i]; y += A.y[i]; z += A.z[i]; p[i * 3] = x * 1e-3; p[i * 3 + 1] = y * 1e-3; p[i * 3 + 2] = z * 1e-3; r[i] = A.r[i] * 2e-5 }
    pr[c] = A.pr[c] * 2e-5; oct(A.pd[c * 2], A.pd[c * 2 + 1], o); pd.set(o, c * 3)
  }
  return { head, nc, nn, start, count: A.count, pr, pd, limb: A.limb, order: A.order, p, r, ao: A.ao, swing: A.swing, n: A.n }
}
/** Packs of format 2: byte planes over all trees of a file, steps instead of values (art/trees/quad/repack.py). */
export function unpack2(buf: ArrayBuffer): Skeleton[] {
  const n = new DataView(buf).getUint32(0, true), H = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n))), A: Record<string, Uint8Array> = {}; let at = 4 + n; for (const [k, l] of H.planes) { A[k] = new Uint8Array(buf, at, l); at += l }
  const un = (v: number) => v & 1 ? -(v + 1 >> 1) : v >> 1, C = A.count.length, N = A.r.length, up = (8 >> 3) << H.sh, rad = Float32Array.from({ length: 256 }, (_, v) => 2 ** (v / 16) * 2e-5), S = H.s, res: Skeleton[] = [], o = [0, 0, 0]; let c0 = 0, n0 = 0
  for (const [head, nc, nn] of H.trees) {
    const start = new Uint32Array(nc + 1), p = new Float32Array(nn * 3), r = new Float32Array(nn), pr = new Float32Array(nc), pd = new Float32Array(nc * 3), ao = new Uint8Array(nn), swing = new Uint8Array(nn), nr = new Int8Array(nn * 2); let fx = 0, fy = 0, fz = 0, i = 0
    for (let c = 0; c < nc; c++) {
      const g = c0 + c, m = A.count[g]; start[c] = i; fx += un(A.f0[g] | A.f1[g] << 8); fy += un(A.f0[C + g] | A.f1[C + g] << 8); fz += un(A.f0[2 * C + g] | A.f1[2 * C + g] << 8); let x = fx, y = fy, z = fz, q = 0, a = 0, w = 0, u = 0, v = 0
      for (let j = 0; j < m; j++, i++) {
        const h = n0 + i; x += un(A.d0[h] | A.d1[h] << 8); y += un(A.d0[N + h] | A.d1[N + h] << 8); z += un(A.d0[2 * N + h] | A.d1[2 * N + h] << 8); q = q + A.r[h] & 255; a += un(A.ao[h]); w += un(A.swing[h]); u += un(A.n[h]); v += un(A.n[N + h])
        p[i * 3] = x * S; p[i * 3 + 1] = y * S; p[i * 3 + 2] = z * S; r[i] = rad[q]; ao[i] = Math.min(255, a * up + (up >> 1)); swing[i] = Math.min(255, w * up); nr[i * 2] = Math.max(-127, Math.min(127, u * H.nq)); nr[i * 2 + 1] = Math.max(-127, Math.min(127, v * H.nq))
      }
      pr[c] = A.pr[g] ? rad[A.pr[g]] : 0;       // 0: no parent, this is the trunk
      oct(un(A.pd[g]) * 4, un(A.pd[C + g]) * 4, o); pd.set(o, c * 3)
    }
    start[nc] = i; res.push({ head, nc, nn, start, count: A.count.subarray(c0, c0 + nc) as any, pr, pd, limb: A.limb.subarray(c0, c0 + nc) as any, order: A.order.subarray(c0, c0 + nc) as any, p, r, ao: ao as any, swing: swing as any, n: nr as any }); c0 += nc; n0 += nn
  }
  return res
}
/** Some thin trees beside walls came out of the photographs with trunks of up to 2.5 m: the wall was taken for wood. No wood may be thicker than the measured trunk allows, less and less with height.
 *  Trees that are right already stay as they are. */
export function slim(s: Skeleton): Skeleton {
  const D = s.head.dbh, h = s.head.h; let most = 0; for (let i = 0; i < s.nn; i++) if (s.p[i * 3 + 1] > 1.1 && s.r[i] > most) most = s.r[i]
  if (most * 2 <= D * 1.6 + .06) return s
  const cap = (y: number) => Math.max(.012, D * .5 * (y < 1.1 ? 1.15 + .7 * (1 - Math.max(y, 0) / 1.1) ** 2 : 1.15 - .95 * Math.min(1, (y - 1.1) / (h * .85))))
  for (let c = 0; c < s.nc; c++) { const a = s.start[c]; if (s.pr[c]) s.pr[c] = Math.min(s.pr[c], cap(s.p[a * 3 + 1])); const k = s.order[c] ? .62 ** Math.min(s.order[c], 3) : 1; for (let i = a; i < s.start[c + 1]; i++) s.r[i] = Math.min(s.r[i], Math.max(.004, cap(s.p[i * 3 + 1]) * k)) }
  return s
}
export function oct(a: number, b: number, o: number[]): void {
  let x = a / 127, y = b / 127; const z = 1 - Math.abs(x) - Math.abs(y)
  if (z < 0) { const u = (1 - Math.abs(y)) * (x >= 0 ? 1 : -1), v = (1 - Math.abs(x)) * (y >= 0 ? 1 : -1); x = u; y = v }
  const l = 1 / Math.max(Math.hypot(x, y, z), 1e-6); o[0] = x * l; o[1] = y * l; o[2] = z * l
}
export function random(seed: number): () => number { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296 } }
export function hash(s: string): number { let h = 2166136261; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return h >>> 0 }

class Buf {
  pos: Int16Array; nrm: Int8Array; col: Uint8Array; uv: Int16Array | Uint16Array | null; idx: Uint32Array; v = 0; i = 0
  constructor(nv: number, ni: number, uv: 'i' | 'u' | '') { this.pos = new Int16Array(nv * 4); this.nrm = new Int8Array(nv * 4); this.col = new Uint8Array(nv * 4); this.uv = uv === 'i' ? new Int16Array(nv * 2) : uv === 'u' ? new Uint16Array(nv * 2) : null; this.idx = new Uint32Array(ni) }
  room(nv: number, ni: number): void {
    if ((this.v + nv) * 4 > this.pos.length) { const n = Math.max(this.pos.length * 1.6, (this.v + nv) * 4) + 16 & ~7, g = <T extends Int16Array | Int8Array | Uint8Array | Uint16Array>(a: T, m: number): T => { const b = new (a.constructor as any)(m); b.set(a); return b }; this.pos = g(this.pos, n); this.nrm = g(this.nrm, n); this.col = g(this.col, n); if (this.uv) this.uv = g(this.uv as any, n / 2) }
    if (this.i + ni > this.idx.length) { const b = new Uint32Array(Math.max(this.idx.length * 1.6, this.i + ni) + 16 | 0); b.set(this.idx); this.idx = b }
  }
  done(): Part { return { index: this.idx.slice(0, this.i), pos: this.pos.slice(0, this.v * 4), nrm: this.nrm.slice(0, this.v * 4), col: this.col.slice(0, this.v * 4), uv: this.uv ? (this.uv as any).slice(0, this.v * 2) : undefined, count: this.i } }
}
const clamp = (x: number, a: number, b: number) => x < a ? a : x > b ? b : x

// ------------------------------------------------------------------------------------------------ bark
export interface BarkOpts { rmin: number; sides: (r: number) => number; step: (r: number) => number; flare: number; tile: number; fine: boolean }
/** Tubes for everything thicker than rmin. The stem gets a root flare with buttresses that runs into the ground; limbs leave their parent through a collar. */
export function bark(s: Skeleton, o: BarkOpts): Part {
  const B = new Buf(60000, 240000, 'i'), R = random(hash(s.head.id)), { p, r } = s, dbh = s.head.dbh
  const nb = Math.round(clamp(4 + dbh * 3.2, 4, 9)), lobes = Array.from({ length: nb }, (_, k) => ({ a: (k + (R() - .5) * .7) * 2 * Math.PI / nb, w: 5 + R() * 9, h: .45 + R() * .75 })), wob = [R() * 6.3, R() * 6.3, R() * 6.3, R() * 6.3]
  // points of one chain, with extra rings where they are needed
  const X: number[] = [], Y: number[] = [], Z: number[] = [], Q: number[] = [], AO: number[] = [], SW: number[] = [], K: number[] = []
  for (let c = 0; c < s.nc; c++) {
    const a = s.start[c], b = s.start[c + 1]; if (r[a] <= o.rmin) break
    X.length = Y.length = Z.length = Q.length = AO.length = SW.length = K.length = 0; const root = s.pr[c] === 0
    const push = (x: number, y: number, z: number, q: number, i: number, k = 0) => { X.push(x); Y.push(y); Z.push(z); Q.push(q); AO.push(s.ao[i]); SW.push(s.swing[i]); K.push(k) }
    let i0 = a, from = 0
    if (root) { // into the ground, then closely spaced rings through the flare
      const x0 = p[a * 3], y0 = p[a * 3 + 1], z0 = p[a * 3 + 2], q = r[a], H = o.fine ? [-.45, -.2, -.06, .02, .08, .15, .23, .33, .45, .6, .78, 1, 1.25, 1.55, 1.9, 2.3] : [-.3, .05, .3, .8, 1.6], sc = clamp(dbh / .8, .45, 1.3); let top = -9
      for (const h0 of H) { const h = h0 * sc; let i = a; while (i < b - 2 && p[(i + 1) * 3 + 1] < h) i++; const t = clamp((h - p[i * 3 + 1]) / Math.max(p[(i + 1) * 3 + 1] - p[i * 3 + 1], 1e-3), h < y0 ? 0 : 0, 1), l = (k: number) => p[i * 3 + k] + (p[(i + 1) * 3 + k] - p[i * 3 + k]) * t; push(h < y0 ? x0 : l(0), h, h < y0 ? z0 : l(2), h < y0 ? q : r[i] + (r[i + 1] - r[i]) * t, i); top = h }
      while (i0 < b - 1 && p[i0 * 3 + 1] < top + .15) i0++
    } else {
      const P = s.pr[c], dx = p[a * 3 + 3] - p[a * 3], dy = p[a * 3 + 4] - p[a * 3 + 1], dz = p[a * 3 + 5] - p[a * 3 + 2], L = Math.hypot(dx, dy, dz) || 1e-3, q = r[a]
      if (P > .018 && q > .008) { // leaves the parent through its surface
        const cs = Math.abs((dx * s.pd[c * 3] + dy * s.pd[c * 3 + 1] + dz * s.pd[c * 3 + 2]) / L), sn = Math.sqrt(Math.max(1 - cs * cs, .12)), out = P / sn, fat = clamp(1.55 - q / P * .5, 1.12, 1.5)
        const at = (d: number, f: number, k: number) => { let i = a, e = d; for (;;) { const l = Math.hypot(p[i * 3 + 3] - p[i * 3], p[i * 3 + 4] - p[i * 3 + 1], p[i * 3 + 5] - p[i * 3 + 2]); if (e <= l || i >= b - 2) { const t = clamp(e / Math.max(l, 1e-4), 0, 1); push(p[i * 3] + (p[i * 3 + 3] - p[i * 3]) * t, p[i * 3 + 1] + (p[i * 3 + 4] - p[i * 3 + 1]) * t, p[i * 3 + 2] + (p[i * 3 + 5] - p[i * 3 + 2]) * t, Math.min(r[i] * f, P * .97), i + 1, k); i0 = i + 1; return } e -= l; i++ } }
        at(0, Math.min(1.1, .9 * P / q), 1); at(Math.min(out * .8, 1.6 * P), fat, 1); at(Math.min(out, 2.2 * P), fat, .9); const o2 = Math.min(out, 2.2 * P); at(o2 + q * .7, 1 + (fat - 1) * .5, .5); at(o2 + q * 2.2, 1.04, .15); from = o2 + q * 2.2
        let l = 0; i0 = a; while (i0 < b - 1) { l += Math.hypot(p[i0 * 3 + 3] - p[i0 * 3], p[i0 * 3 + 4] - p[i0 * 3 + 1], p[i0 * 3 + 5] - p[i0 * 3 + 2]); i0++; if (l > from + q) break }
        if (l <= from) i0 = b
      } else { push(p[a * 3], p[a * 3 + 1], p[a * 3 + 2], Math.min(q, s.pr[c]), a); i0 = a + 1 }
    }
    for (let i = i0; i < b; i++) { push(p[i * 3], p[i * 3 + 1], p[i * 3 + 2], r[i], i); if (r[i] <= o.rmin) break }
    const m = X.length; if (m < 2) continue
    // frames, carried along
    let tx = X[1] - X[0], ty = Y[1] - Y[0], tz = Z[1] - Z[0], l = 1 / Math.max(Math.hypot(tx, ty, tz), 1e-6); tx *= l; ty *= l; tz *= l
    let ux = ty * .23 - tz * .92, uy = tz * .31 - tx * .23, uz = tx * .92 - ty * .31; l = 1 / Math.max(Math.hypot(ux, uy, uz), 1e-6); ux *= l; uy *= l; uz *= l
    const big = Q[root ? Math.min(m - 1, 8) : Math.min(m - 1, 4)], rep = Math.max(1, Math.round(2 * Math.PI * big / o.tile)), lp = s.limb[c]; let v = R() * 3, n = 0, prev = -1
    for (let k = 0; k < m; k++) {
      const e = Math.min(k + 1, m - 1), f = Math.max(k - 1, 0); tx = X[e] - X[f]; ty = Y[e] - Y[f]; tz = Z[e] - Z[f]; l = 1 / Math.max(Math.hypot(tx, ty, tz), 1e-6); tx *= l; ty *= l; tz *= l
      if (root && Y[k] < .3) { tx *= .2; tz *= .2; ty = 1; l = 1 / Math.hypot(tx, ty, tz); tx *= l; ty *= l; tz *= l }
      const d = ux * tx + uy * ty + uz * tz; ux -= tx * d; uy -= ty * d; uz -= tz * d; l = 1 / Math.max(Math.hypot(ux, uy, uz), 1e-6); ux *= l; uy *= l; uz *= l; const wx = ty * uz - tz * uy, wy = tz * ux - tx * uz, wz = tx * uy - ty * ux
      if (k) v += Math.hypot(X[k] - X[k - 1], Y[k] - Y[k - 1], Z[k] - Z[k - 1]) / Math.max(2 * Math.PI * Math.max(Q[k], Q[k - 1] * .7) / rep, .05)
      const want = Math.max(3, o.sides(Q[k])); let rows = 1
      if (k === 0) n = want
      else if (want < n * .72 && k < m - 1) rows = 2        // thinner now: end this tube here and go on with fewer sides
      for (let q = 0; q < rows; q++) {
        if (q === 1) n = want
        const y = Y[k], fl = root ? Math.exp(-Math.max(y, -.4 * dbh) / (dbh * .30)) * o.flare : 0; B.room(n + 1, n * 6); const v0 = B.v
        for (let j = 0; j <= n; j++) {
          const th = (j % n) * 2 * Math.PI / n, cs = Math.cos(th), sn = Math.sin(th); let rr = Q[k], up = 0
          if (root && fl > .01) { let g = 0; for (const b_ of lobes) g += b_.h * Math.exp(b_.w * (Math.cos(th - b_.a) - 1)); rr *= 1 + fl * (.42 + .62 * g); up = clamp(fl * g, 0, 1) }
          if (Q[k] > .07) rr *= 1 + .028 * Math.cos(2 * th + wob[0] + v * .6) + .022 * Math.cos(3 * th + wob[1] - v * .5) + .014 * Math.cos(5 * th + wob[2] + v * .9)
          if (q === 1) rr *= .985
          const nx = ux * cs + wx * sn, ny = uy * cs + wy * sn, nz = uz * cs + wz * sn, w = B.v++, w4 = w * 4
          B.pos[w4] = Math.round((X[k] + nx * rr) * 1000); B.pos[w4 + 1] = Math.round((y + ny * rr) * 1000); B.pos[w4 + 2] = Math.round((Z[k] + nz * rr) * 1000); B.pos[w4 + 3] = Math.min(32767, Math.round(Q[k] * 1e4))
          B.nrm[w4] = nx * 127; B.nrm[w4 + 1] = ny * 127; B.nrm[w4 + 2] = nz * 127; B.nrm[w4 + 3] = Math.max(up, K[k]) * 127
          B.col[w4] = AO[k]; B.col[w4 + 1] = lp ^ 91; B.col[w4 + 2] = lp; B.col[w4 + 3] = SW[k]; B.uv![w * 2] = Math.round(j / n * rep * 1024); B.uv![w * 2 + 1] = Math.round(((v % 16) + (v < 0 ? 16 : 0)) * 1024)
        }
        if (k && q === 0) {
          const t0 = prev, t1 = v0, wrap = B.uv![t1 * 2 + 1] < B.uv![t0 * 2 + 1] // the texture coordinate started over: repeat the lower ring one lap down
          let lo = t0; if (wrap) { B.room(n + 1, 0); lo = B.v; for (let j = 0; j <= n; j++) { const f4 = (t0 + j) * 4, w = B.v++; for (let g = 0; g < 4; g++) { B.pos[w * 4 + g] = B.pos[f4 + g]; B.nrm[w * 4 + g] = B.nrm[f4 + g]; B.col[w * 4 + g] = B.col[f4 + g] } B.uv![w * 2] = B.uv![(t0 + j) * 2]; B.uv![w * 2 + 1] = B.uv![(t0 + j) * 2 + 1] - 16384 } }
          for (let j = 0; j < n; j++) { B.idx[B.i++] = lo + j; B.idx[B.i++] = lo + j + 1; B.idx[B.i++] = t1 + j; B.idx[B.i++] = lo + j + 1; B.idx[B.i++] = t1 + j + 1; B.idx[B.i++] = t1 + j }
        }
        prev = v0
      }
    }
  }
  const P = B.done(); if (o.fine) smoothNormals(P, true); return P
}
/** Normals from the surface itself, so that flares, buttresses and collars catch the light. Copies of a vertex at a seam share one normal. */
function smoothNormals(P: Part, blend: boolean): void {
  const n = P.pos.length / 4, N = new Float32Array(n * 3), I = P.index, p = P.pos
  for (let t = 0; t < P.count; t += 3) {
    const a = I[t] * 4, b = I[t + 1] * 4, c = I[t + 2] * 4, ax = p[b] - p[a], ay = p[b + 1] - p[a + 1], az = p[b + 2] - p[a + 2], bx = p[c] - p[a], by = p[c + 1] - p[a + 1], bz = p[c + 2] - p[a + 2], x = ay * bz - az * by, y = az * bx - ax * bz, z = ax * by - ay * bx
    for (const q of [a, b, c]) { const k = q / 4 * 3; N[k] += x; N[k + 1] += y; N[k + 2] += z }
  }
  const seen = new Map<number, number>(), first = new Int32Array(n)
  for (let i = 0; i < n; i++) { const k = (p[i * 4] + 32768) * 4294967296 + ((p[i * 4 + 1] + 32768) * 65536 + p[i * 4 + 2] + 32768), f = seen.get(k); if (f === undefined) { seen.set(k, i); first[i] = i } else { first[i] = f; N[f * 3] += N[i * 3]; N[f * 3 + 1] += N[i * 3 + 1]; N[f * 3 + 2] += N[i * 3 + 2] } }
  for (let i = 0; i < n; i++) { const f = first[i] * 3, l = Math.hypot(N[f], N[f + 1], N[f + 2]); if (l < 1e-6) continue; let x = N[f] / l, y = N[f + 1] / l, z = N[f + 2] / l; const q = i * 4; if (x * P.nrm[q] + y * P.nrm[q + 1] + z * P.nrm[q + 2] < 0) { if (!blend) { x = -x; y = -y; z = -z } else continue } P.nrm[q] = Math.round(x * 127); P.nrm[q + 1] = Math.round(y * 127); P.nrm[q + 2] = Math.round(z * 127) }
}

// ------------------------------------------------------------------------------------------------ twigs
/** Ribbons for everything thinner than rmax, thick to thin. keep: share of the thin shoots drawn (the others are made up for by width), ends: only first and last point of a shoot, unless it is thicker than whole. */
export function twigs(s: Skeleton, o: { rmax: number; keep: number; ends: boolean; max: number; whole: number }): Part {
  const B = new Buf(120000, 360000, ''), { p, r } = s, R = random(hash(s.head.id) ^ 77), w = 1 / Math.max(o.keep, .02)
  for (let c = 0; c < s.nc && B.i < o.max * 3; c++) {
    let a = s.start[c]; const b = s.start[c + 1]; while (a < b && r[a] > o.rmax) a++
    if (a > s.start[c]) a--; if (b - a < 2) continue
    const rnd = R(), thin = r[Math.min(a + 1, b - 1)] < .0035; if (thin && rnd > o.keep) continue
    const f = thin ? w : 1, ends = o.ends && r[Math.min(a + 1, b - 1)] < o.whole, n = ends ? 2 : b - a, h = (R() * 255) | 0; B.room(n * 2, n * 6)
    for (let k = 0; k < n; k++) {
      const i = ends ? (k ? b - 1 : a) : a + k, e = ends ? b - 1 : Math.min(i + 1, b - 1), g = ends ? a : Math.max(i - 1, a); let tx = p[e * 3] - p[g * 3], ty = p[e * 3 + 1] - p[g * 3 + 1], tz = p[e * 3 + 2] - p[g * 3 + 2]; const l = 127 / Math.max(Math.hypot(tx, ty, tz), 1e-6); tx *= l; ty *= l; tz *= l
      for (let q = -1; q < 2; q += 2) {
        const v = B.v++ * 4; B.pos[v] = Math.round(p[i * 3] * 1000); B.pos[v + 1] = Math.round(p[i * 3 + 1] * 1000); B.pos[v + 2] = Math.round(p[i * 3 + 2] * 1000); B.pos[v + 3] = clamp(Math.round(q * Math.min(r[i], o.rmax * 1.15) * f * 1e5), -32767, 32767)
        B.nrm[v] = tx; B.nrm[v + 1] = ty; B.nrm[v + 2] = tz; B.nrm[v + 3] = 0; B.col[v] = s.ao[i]; B.col[v + 1] = h; B.col[v + 2] = s.limb[c]; B.col[v + 3] = s.swing[i]
      }
      if (k) { const v = B.v - 4; B.idx[B.i++] = v; B.idx[B.i++] = v + 1; B.idx[B.i++] = v + 2; B.idx[B.i++] = v + 1; B.idx[B.i++] = v + 3; B.idx[B.i++] = v + 2 }
    }
  }
  return B.done()
}

/** Sprays of the finest twigs for a bare crown: ribbons 0.4 m wide that turn to the camera, with a picture of a branching shoot on them. They are blended, so a crown closes softly.
 *  w = side * half width in mm, nrm = direction, uv = 0..65535 in the sheet of 4 x 2 sprays. want is counted for scale 1; at scale 2 a quarter of them does the same. */
export function haze(s: Skeleton, K: Kind, scale: number, max: number): Part {
  const { p } = s, R = random(hash(s.head.id) ^ 4711), g = () => (R() + R() + R() - 1.5) * 1.15, H = K.haze, need = H.depth * Math.PI * s.head.r ** 2 * .85 / H.area / (scale * scale), want = Math.min(max, need) | 0, big = scale * Math.sqrt(Math.max(1, need / Math.max(want, 1))), ends: number[] = []; let W = 0
  for (let c = 0; c < s.nc; c++) { ends.push(c); W += .45 + s.ao[s.start[c + 1] - 1] / 255 }
  const B = new Buf(want * 4 + 8, want * 6 + 8, 'u'), per = want / W, d = [0, 0, 0], l = [0, 0, 0]; let carry = R()
  for (const c of ends) {
    const b = s.start[c + 1] - 1, x = per * (.45 + s.ao[b] / 255) + carry, m = Math.floor(x); carry = x - m
    for (let k = 0; k < m; k++) {
      d[0] = p[b * 3] - p[b * 3 - 3]; d[1] = p[b * 3 + 1] - p[b * 3 - 2]; d[2] = p[b * 3 + 2] - p[b * 3 - 1]; nrm3(d); oct(s.n[b * 2], s.n[b * 2 + 1], l); const sp = m > 1 ? .55 : .3
      d[0] += g() * sp + l[0] * .15; d[1] += g() * sp * .8 + .16; d[2] += g() * sp + l[2] * .15; nrm3(d); const L = H.l * big * (.75 + .5 * R()), w = L * H.w / H.l * .5, o = L * (.42 + .3 * R()), cell = (R() * 8) | 0, u0 = (cell % 4) / 4, v0 = (cell >> 2) / 2, flip = R() < .5, h = (R() * 255) | 0, sw = s.swing[b]; B.room(4, 6); const v = B.v
      for (let q = 0; q < 4; q++) {
        const e = q >> 1, sd = q & 1 ? 1 : -1, i = B.v++, i4 = i * 4, t = e * L - o
        B.pos[i4] = Math.round((p[b * 3] + d[0] * t) * 1000); B.pos[i4 + 1] = Math.round((p[b * 3 + 1] + d[1] * t) * 1000); B.pos[i4 + 2] = Math.round((p[b * 3 + 2] + d[2] * t) * 1000); B.pos[i4 + 3] = Math.round(sd * w * 1000)
        B.nrm[i4] = d[0] * 127; B.nrm[i4 + 1] = d[1] * 127; B.nrm[i4 + 2] = d[2] * 127; B.nrm[i4 + 3] = 0; B.col[i4] = s.ao[b]; B.col[i4 + 1] = h; B.col[i4 + 2] = s.limb[c]; B.col[i4 + 3] = clamp(sw + e * 12, 0, 255)
        B.uv![i * 2] = Math.min(65535, Math.round((u0 + ((sd > 0) !== flip ? .25 : 0)) * 65535)); B.uv![i * 2 + 1] = Math.min(65535, Math.round((v0 + e * .5) * 65535))
      }
      B.idx[B.i++] = v; B.idx[B.i++] = v + 1; B.idx[B.i++] = v + 2; B.idx[B.i++] = v + 1; B.idx[B.i++] = v + 3; B.idx[B.i++] = v + 2
    }
  }
  return B.done()
}

// ------------------------------------------------------------------------------------------------ leaves
/** One folded blade (or spray, or bough): base at b, along d, upper side n, length L from corner to corner of its square picture. */
function blade(B: Buf, bx: number, by: number, bz: number, dx: number, dy: number, dz: number, nx: number, ny: number, nz: number, L: number, fold: number, sag: number, cell: number, cells: number, flip: boolean, lx: number, ly: number, lz: number, c0: number, c1: number, c2: number, c3: number): void {
  const sx = ny * dz - nz * dy, sy = nz * dx - nx * dz, sz = nx * dy - ny * dx, h = L * .5, f = h * fold, v = B.v, cu = (cell % cells) / cells, cv = ((cell / cells) | 0) / cells, S = 65535, e = 1 / cells
  for (let k = 0; k < 4; k++) {
    const t = k === 0 ? 0 : k === 3 ? 1 : .5, q = k === 1 ? 1 : k === 2 ? -1 : 0, w = B.v++, w4 = w * 4, g = q ? f : 0, y = by + dy * L * t + sy * h * q + ny * g - sag * L * t * t
    B.pos[w4] = Math.round((bx + dx * L * t + sx * h * q + nx * g) * 1000); B.pos[w4 + 1] = Math.round(y * 1000); B.pos[w4 + 2] = Math.round((bz + dz * L * t + sz * h * q + nz * g) * 1000); B.pos[w4 + 3] = t * 1000
    B.nrm[w4] = lx * 127; B.nrm[w4 + 1] = ly * 127; B.nrm[w4 + 2] = lz * 127; B.nrm[w4 + 3] = 0; B.col[w4] = c0; B.col[w4 + 1] = c1; B.col[w4 + 2] = c2; B.col[w4 + 3] = c3
    let a = k === 1 || k === 3 ? 1 : 0, b = k === 2 || k === 3 ? 1 : 0; if (flip) { const x = a; a = b; b = x }
    B.uv![w * 2] = Math.min(S, Math.round((cu + a * e) * S)); B.uv![w * 2 + 1] = Math.min(S, Math.round((cv + b * e) * S))
  }
  const I = B.idx; I[B.i++] = v; I[B.i++] = v + 2; I[B.i++] = v + 1; I[B.i++] = v + 1; I[B.i++] = v + 2; I[B.i++] = v + 3
}
const nrm3 = (o: number[]) => { const l = 1 / Math.max(Math.hypot(o[0], o[1], o[2]), 1e-6); o[0] *= l; o[1] *= l; o[2] *= l }
const ortho = (u: number[], d: number[]) => { const q = u[0] * d[0] + u[1] * d[1] + u[2] * d[2]; u[0] -= q * d[0]; u[1] -= q * d[1]; u[2] -= q * d[2]; nrm3(u) }

/** Single leaves on the youngest shoots. In drop order: the first ones fall last, so a draw range is a thinner crown. */
export function leaves(s: Skeleton, K: Kind, max: number, fine = false): Part {
  const { p, r } = s, R = random(hash(s.head.id) ^ 1234), g = () => (R() + R() + R() - 1.5) * 1.15, l = K.leaf, A = l.len * l.len * .5 * l.cover, full = K.lai * Math.PI * s.head.r ** 2 / A, need = full * (1 + (fine ? .5 : 0) * clamp((20000 - full) / 12000, 0, 1)) /* seen from further off, a young crown of single leaves lets more light through than one of cards */, want = Math.min(max, need), grow = Math.sqrt(Math.max(1, Math.min(95000, need) / want)), ends: number[] = []
  let W = 0; for (let c = 0; c < s.nc; c++) { const b = s.start[c + 1]; if (r[s.start[c]] < .05 || b - s.start[c] > 2) { ends.push(c); W += .35 + s.ao[b - 1] / 255 } }
  const per = want / W, B = new Buf(want * 4.4 | 0, want * 6.6 | 0, 'u'), ld = [0, 0, 0], d = [0, 0, 0], n = [0, 0, 0], e = [0, 0, 0], t = [0, 0, 0], D = [0, 0, 0]; let carry = 0
  for (const c of ends) {
    const a = s.start[c], b = s.start[c + 1] - 1, x = per * (.35 + s.ao[b] / 255) + carry, m = Math.floor(x); carry = x - m; let az = R() * 6.283; if (!m) continue
    for (let k = 0; k < m; k++) {
      // the first ones crowd round the tip, the others sit further back along the shoot
      const back = k < l.per ? R() * .035 : .035 + (k - l.per + R()) * .045; let i = b, q = back; let f = 0
      while (i > a) { const L = Math.hypot(p[i * 3] - p[i * 3 - 3], p[i * 3 + 1] - p[i * 3 - 2], p[i * 3 + 2] - p[i * 3 - 1]); if (q <= L) { f = q / Math.max(L, 1e-4); break } q -= L; i-- } if (i === a) { i = a + 1; f = 1 }
      for (let g_ = 0; g_ < 3; g_++) { t[g_] = p[i * 3 + g_] + (p[i * 3 - 3 + g_] - p[i * 3 + g_]) * f; D[g_] = p[i * 3 + g_] - p[i * 3 - 3 + g_] } nrm3(D)
      oct(s.n[i * 2], s.n[i * 2 + 1], ld); az += l.opp ? (k % 2 ? 3.1416 : 1.5708) : 2.39996 + g() * .3; e[0] = .31; e[1] = -.27; e[2] = .91; ortho(e, D); const ex = D[1] * e[2] - D[2] * e[1], ey = D[2] * e[0] - D[0] * e[2], ez = D[0] * e[1] - D[1] * e[0], ca = Math.cos(az), sa = Math.sin(az), an = l.ang[0] + (l.ang[1] - l.ang[0]) * (k < l.per ? R() : .5 + R() * .5), si = Math.sin(an), co = Math.cos(an)
      for (let g_ = 0; g_ < 3; g_++) d[g_] = D[g_] * co + (e[g_] * ca + [ex, ey, ez][g_] * sa) * si; d[1] -= l.droop * (.5 + R()); d[0] += ld[0] * .15; d[2] += ld[2] * .15; nrm3(d)
      const pt = l.petiole * (.6 + R() * .8); for (let g_ = 0; g_ < 3; g_++) t[g_] += d[g_] * pt
      n[0] = ld[0] * l.face + g() * .42; n[1] = ld[1] * l.face + .55 + g() * .36; n[2] = ld[2] * l.face + g() * .42; ortho(n, d)
      const L = grow * l.len * (l.size[0] + (l.size[1] - l.size[0]) * R()) * (.82 + .3 * (1 - s.ao[i] / 255)); B.room(4, 6)
      blade(B, t[0], t[1], t[2], d[0], d[1], d[2], n[0], n[1], n[2], L, l.fold * (.3 + 1.3 * R()), .10 * R(), (R() * l.cells * l.cells) | 0, l.cells, R() < .5, ld[0], ld[1], ld[2], clamp(s.ao[i] + g() * 14, 0, 255), (R() * 255) | 0, s.limb[c], s.swing[i])
    }
  }
  return B.done()
}
/** Pictures of whole sprays, for the middle distance. */
export function sprays(s: Skeleton, K: Kind, max: number, fine = false, gain = 1): Part {
  const { p, r } = s, R = random(hash(s.head.id) ^ 555), g = () => (R() + R() + R() - 1.5) * 1.15, S = fine ? Math.min(K.spray.diag * .59, .42) : K.spray.diag * .72 /* fine: smaller than on the sheet: read as leaves, not as one big star */, A = S * S * .5 * K.spray.cover, want = Math.min(max, K.lai * Math.PI * s.head.r ** 2 / A * gain), ends: number[] = []
  let W = 0; for (let c = 0; c < s.nc; c++) { ends.push(c); W += .3 + s.ao[s.start[c + 1] - 1] / 255 }
  const per = want / W, scale = Math.sqrt(Math.max(1, K.lai * Math.PI * s.head.r ** 2 / A * gain / want)), B = new Buf(want * 4.4 | 0, want * 6.6 | 0, 'u'), ld = [0, 0, 0], d = [0, 0, 0], n = [0, 0, 0]; let carry = R()
  for (const c of ends) {
    const b = s.start[c + 1] - 1, a = s.start[c], x = per * (.3 + s.ao[b] / 255) + carry, m = Math.floor(x); carry = x - m
    for (let k = 0; k < m; k++) {
      d[0] = p[b * 3] - p[b * 3 - 3]; d[1] = p[b * 3 + 1] - p[b * 3 - 2]; d[2] = p[b * 3 + 2] - p[b * 3 - 1]; nrm3(d); oct(s.n[b * 2], s.n[b * 2 + 1], ld); d[0] += g() * .5 + ld[0] * .2; d[1] += g() * .35 - K.leaf.droop * .5; d[2] += g() * .5 + ld[2] * .2; nrm3(d)
      n[0] = ld[0] * .7 + g() * .45; n[1] = ld[1] * .7 + .5 + g() * .3; n[2] = ld[2] * .7 + g() * .45; ortho(n, d); const L = S * scale * (.78 + .4 * R()), o = L * (.62 + .2 * R()); B.room(4, 6)
      blade(B, p[b * 3] - d[0] * o, p[b * 3 + 1] - d[1] * o, p[b * 3 + 2] - d[2] * o, d[0], d[1], d[2], n[0], n[1], n[2], L, .26, .08, (R() * 4) | 0, 2, R() < .5, ld[0], ld[1], ld[2], s.ao[b], (R() * 255) | 0, s.limb[c], s.swing[b])
    }
  }
  void r; return B.done()
}
/** Puts an even two thirds of the cards first, so that a shadow can take them from the front of the list. Cards right beside the trunk come last: so close, they would throw hard, jagged patches on it. */
function sampled(p: Part): Part {
  const n = p.count / 6 | 0, X = p.index.slice(0, n * 6), order: number[] = [], rest: number[] = [], late: number[] = []; let o = 0
  for (let k = 0; k < n; k++) { const v = X[k * 6] * 4; (Math.hypot(p.pos[v], p.pos[v + 2]) < 1900 ? late : k % 3 === 2 ? rest : order).push(k) }
  for (const k of [...order, ...rest, ...late]) for (let j = 0; j < 6; j++) p.index[o++] = X[k * 6 + j]
  return p
}
/** Pictures of whole boughs, for far away: shoots gathered in cells of the crown. */
export function boughs(s: Skeleton, K: Kind, want: number): Part {
  const { p } = s, R = random(hash(s.head.id) ^ 999), g = () => (R() + R() + R() - 1.5) * 1.15, S = K.bough.diag, area = K.lai * Math.PI * s.head.r ** 2, need = area / (S * S * .5 * K.bough.cover) * 1.05; want = Math.max(24, Math.min(want, need * 1.6)); let cs = Math.cbrt(4.2 * s.head.r ** 2 * (s.head.h - s.head.base) * .5 / want), G = new Map<number, number[]>()
  for (let it = 0; it < 6; it++) {
    G = new Map(); for (let c = 0; c < s.nc; c++) { const b = s.start[c + 1] - 1, k = (((p[b * 3] / cs + 512) | 0) * 1024 + ((p[b * 3 + 1] / cs + 16) | 0)) * 1024 + ((p[b * 3 + 2] / cs + 512) | 0); let q = G.get(k); if (!q) G.set(k, q = [0, 0, 0, 0, 0, 0, 0, 0, 0]); q[0]++; q[1] += p[b * 3]; q[2] += p[b * 3 + 1]; q[3] += p[b * 3 + 2]; q[4] += s.ao[b]; oct(s.n[b * 2], s.n[b * 2 + 1], T3); q[5] += T3[0]; q[6] += T3[1]; q[7] += T3[2]; q[8] = c }
    const e = G.size / want; if (e > .85 && e < 1.15) break; cs *= Math.cbrt(e)
  }
  let sum = 0; const mean = s.nc / G.size; for (const q of G.values()) sum += clamp(Math.sqrt(q[0] / mean), .5, 1.3) ** 2
  const L0 = Math.sqrt(area / (.5 * K.bough.cover * sum)), B = new Buf(G.size * 4 + 8, G.size * 6 + 8, 'u'), d = [0, 0, 0], n = [0, 0, 0]
  for (const q of G.values()) {
    const m = q[0], x = q[1] / m, y = q[2] / m, z = q[3] / m, l = [q[5], q[6], q[7]], c = q[8], b = s.start[c + 1] - 1; nrm3(l); n[0] = l[0] + g() * .55; n[1] = l[1] + g() * .55; n[2] = l[2] + g() * .55; nrm3(n); d[0] = g(); d[1] = g(); d[2] = g(); ortho(d, n); const L = L0 * clamp(Math.sqrt(m / mean), .5, 1.3); B.room(4, 6)
    blade(B, x - d[0] * L * .5, y - d[1] * L * .5, z - d[2] * L * .5, d[0], d[1], d[2], n[0], n[1], n[2], L, .2, 0, (R() * 4) | 0, 2, R() < .5, l[0], l[1], l[2], q[4] / m, (R() * 255) | 0, s.limb[c], s.swing[b])
  }
  return B.done()
}
const T3 = [0, 0, 0]

// ------------------------------------------------------------------------------------------------ levels of detail
export type Built = { bark: Part; twigs: Part; haze: Part | null; leaves: Part | null }
/** 0 near (up to 25 m), 1 middle (to about 60 m), 2 far (the rest of the quad), 3 from the slope and from the air */
export function build(s: Skeleton, K: Kind, lod: number, leafy: boolean, bare: boolean, fine = false): Built {
  const t = K.tile, f = K.flare, q = clamp(s.head.dbh / .6, .25, 1), w = Math.sqrt(q)     // small trees: thinner limits, fewer pieces
  if (lod === 0) return { bark: bark(s, { rmin: .010, sides: r => r > .3 ? 32 : r > .18 ? 20 : r > .1 ? 13 : r > .05 ? 8 : r > .025 ? 5 : r > .015 ? 4 : 3, step: () => .5, flare: f, tile: t, fine: true }), twigs: twigs(s, { rmax: .010, keep: .75, ends: false, max: leafy ? 44000 : 72000, whole: 0 }), haze: bare ? haze(s, K, 1, 7000) : null, leaves: leafy ? leaves(s, K, 50000, fine) : null }
  if (lod === 1) return { bark: bark(s, { rmin: .035 * w, sides: r => r > .3 ? 12 : r > .15 ? 8 : r > .06 ? 5 : 3, step: () => 1, flare: f, tile: t, fine: true }), twigs: twigs(s, { rmax: .035 * w, keep: .4, ends: true, max: leafy ? 7500 : 15000, whole: .006 }), haze: bare ? haze(s, K, 1.2, 4200) : null, leaves: leafy ? sampled(sprays(s, K, fine ? 32000 : 15500, fine)) : null }
  if (lod === 2) return { bark: bark(s, { rmin: .05 * q, sides: r => r > .3 ? 7 : r > .12 ? 4 : 3, step: () => 2, flare: f, tile: t, fine: false }), twigs: twigs(s, { rmax: .05 * q, keep: 1, ends: true, max: leafy ? 3600 : 5000, whole: .012 }), haze: bare ? haze(s, K, 1.6, 2400) : null, leaves: leafy ? boughs(s, K, 1500) : null }
  return { bark: bark(s, { rmin: .10 * q, sides: r => r > .3 ? 5 : 3, step: () => 3, flare: 0, tile: t, fine: false }), twigs: twigs(s, { rmax: .10 * q, keep: 1, ends: true, max: leafy ? 600 : 900, whole: .05 }), haze: bare ? haze(s, K, 2.6, 800) : null, leaves: leafy ? boughs(s, K, 300) : null }
}
