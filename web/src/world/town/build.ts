// Turns the packed town (gen/town/town.bin, written by geo/buildings/town_pack.py) into meshes, one per square kilometre.
// The file is a stream of int16. Keep reader and writer in step.
import * as THREE from 'three'

export interface TownTile { x: number; y: number; n: number; at: number; len: number; tri: number; z0: number; z1: number }
export interface TownIndex { version: number; tile: number; count: number; triangles: number; tiles: TownTile[] }

/** What a surface is: matches the `kind` switch in material.ts. */
export const KIND = { slope: 0, flat: 1, trim: 2, chimney: 3, plant: 4, wall: 16 } // walls are 16 + skin

const DROP = 1 / 14.9e6 // curve of the earth, refraction included
const EXT = (v: number, i: number) => ((v >> (10 - 5 * i)) & 31) * 255 / 31

/** Growing buffers for one tile. Positions are metres from the tile's middle. */
class Out {
  n = 0; m = 0
  pos: Float32Array; nor: Int8Array; wal: Int16Array; tag: Uint8Array; col: Uint8Array; idx: Uint32Array
  constructor(v: number, i: number) { this.pos = new Float32Array(v * 3); this.nor = new Int8Array(v * 4); this.wal = new Int16Array(v * 4); this.tag = new Uint8Array(v * 4); this.col = new Uint8Array(v * 4); this.idx = new Uint32Array(i) }
  room(v: number, i: number): void {
    const g = (a: any, need: number) => { if (a.length >= need) return a; const b = new a.constructor(Math.max(need, a.length * 1.5 | 0)); b.set(a); return b }
    this.pos = g(this.pos, (this.n + v) * 3); this.nor = g(this.nor, (this.n + v) * 4); this.wal = g(this.wal, (this.n + v) * 4); this.tag = g(this.tag, (this.n + v) * 4); this.col = g(this.col, (this.n + v) * 4); this.idx = g(this.idx, this.m + i)
  }
  v(x: number, y: number, z: number, nx: number, ny: number, nz: number, s: number, h: number, L: number, H: number, t0: number, t1: number, t2: number, t3: number, r: number, g: number, b: number, a: number): number {
    const i = this.n++, p = i * 3, q = i * 4
    this.pos[p] = x; this.pos[p + 1] = y; this.pos[p + 2] = z; this.nor[q] = nx * 127; this.nor[q + 1] = ny * 127; this.nor[q + 2] = nz * 127
    this.wal[q] = s; this.wal[q + 1] = h; this.wal[q + 2] = L; this.wal[q + 3] = H; this.tag[q] = t0; this.tag[q + 1] = t1; this.tag[q + 2] = t2; this.tag[q + 3] = t3; this.col[q] = r; this.col[q + 1] = g; this.col[q + 2] = b; this.col[q + 3] = a
    return i
  }
  t(a: number, b: number, c: number): void { const m = this.m; this.idx[m] = a; this.idx[m + 1] = b; this.idx[m + 2] = c; this.m = m + 3 }
}
const DIR = [[1, 0], [0, 1], [-1, 0], [0, -1]]

/** One tile's geometry. Adds every building's outline to `each` for picking and collisions. */
export function buildTile(a: Int16Array, T: TownTile, size: number, detail: boolean, each?: (x: number, z: number, y: number, top: number) => void): THREE.BufferGeometry {
  const cx = T.x + size / 2, cy = T.y + size / 2, o = new Out(Math.max(600, T.tri * 2.6 | 0), Math.max(900, T.tri * 3.3 | 0)); let p = T.at
  for (let b = 0; b < T.n; b++) {
    const X = T.x + a[p] / 20, Y = T.y + a[p + 1] / 20, d2 = X * X + Y * Y, Z = a[p + 2] / 20 - d2 * DROP, rot = a[p + 3] * 1e-4, use = a[p + 4], sto = a[p + 5], seed = a[p + 6] * 255 / 32000 | 0, skin = a[p + 7], win = a[p + 8]
    const cw = a[p + 9], ct = a[p + 10], cr = a[p + 11], cf = a[p + 12], lit = a[p + 13], nf = a[p + 14], nw = a[p + 15], nb = a[p + 16], nd = a[p + 17], np = a[p + 18]; p += 19
    const C = Math.cos(rot), S = Math.sin(rot), bx = X - cx, by = Y - cy
    const E = (u: number, v: number) => bx + C * u - S * v, N = (u: number, v: number) => -(by + S * u + C * v) // scene x and z
    const w0 = EXT(cw, 0), w1 = EXT(cw, 1), w2 = EXT(cw, 2), t0 = EXT(ct, 0), t1 = EXT(ct, 1), t2 = EXT(ct, 2), r0 = EXT(cr, 0), r1 = EXT(cr, 1), r2 = EXT(cr, 2), f0 = EXT(cf, 0), f1 = EXT(cf, 1), f2 = EXT(cf, 2)
    let top = 0
    /** flat-sided box, no bottom */
    const box = (u0: number, u1: number, v0: number, v1: number, z0: number, z1: number, kind: number, r: number, g: number, bl: number) => {
      o.room(20, 30)
      const q = (pu: number, pv: number, qu: number, qv: number, nu: number, nv: number) => {
        const nx = C * nu - S * nv, nz = -(S * nu + C * nv), L = Math.hypot(qu - pu, qv - pv) * 100, i = o.v(E(pu, pv), Z + z0, N(pu, pv), nx, 0, nz, 0, 0, L, (z1 - z0) * 100, kind, seed, 0, 0, r, g, bl, 0)
        o.v(E(qu, qv), Z + z0, N(qu, qv), nx, 0, nz, L, 0, L, (z1 - z0) * 100, kind, seed, 0, 0, r, g, bl, 0); o.v(E(qu, qv), Z + z1, N(qu, qv), nx, 0, nz, L, (z1 - z0) * 100, L, (z1 - z0) * 100, kind, seed, 0, 0, r, g, bl, 0); o.v(E(pu, pv), Z + z1, N(pu, pv), nx, 0, nz, 0, (z1 - z0) * 100, L, (z1 - z0) * 100, kind, seed, 0, 0, r, g, bl, 0)
        o.t(i, i + 1, i + 2); o.t(i, i + 2, i + 3)
      }
      q(u0, v0, u1, v0, 0, -1); q(u1, v0, u1, v1, 1, 0); q(u1, v1, u0, v1, 0, 1); q(u0, v1, u0, v0, -1, 0)
      const i = o.v(E(u0, v0), Z + z1, N(u0, v0), 0, 1, 0, 0, 0, 0, 0, kind, seed, 0, 0, r, g, bl, 0); o.v(E(u1, v0), Z + z1, N(u1, v0), 0, 1, 0, 0, 0, 0, 0, kind, seed, 0, 0, r, g, bl, 0); o.v(E(u1, v1), Z + z1, N(u1, v1), 0, 1, 0, 0, 0, 0, 0, kind, seed, 0, 0, r, g, bl, 0); o.v(E(u0, v1), Z + z1, N(u0, v1), 0, 1, 0, 0, 0, 0, 0, kind, seed, 0, 0, r, g, bl, 0); o.t(i, i + 1, i + 2); o.t(i, i + 2, i + 3)
    }
    // roof
    for (let f = 0; f < nf; f++) {
      const flat = a[p], nv = a[p + 1], nt = a[p + 2]; p += 3; o.room(nv, nt * 3); const base = o.n, q = p, k = p + nv * 3
      const P = (i: number, c: number) => a[q + i * 3 + c] / 100
      let nu = 0, nv_ = 0, nn = 0, up = 1 // from the biggest triangle: slivers have no direction
      for (let i = 0; i < nt; i++) {
        const i0 = a[k + i * 3], i1 = a[k + i * 3 + 1], i2 = a[k + i * 3 + 2], ax = P(i1, 0) - P(i0, 0), ay = P(i1, 1) - P(i0, 1), az = P(i1, 2) - P(i0, 2), qx = P(i2, 0) - P(i0, 0), qy = P(i2, 1) - P(i0, 1), qz = P(i2, 2) - P(i0, 2), c = ax * qy - ay * qx
        if (Math.abs(c) > Math.abs(nn)) { nu = ay * qz - az * qy; nv_ = az * qx - ax * qz; nn = c }
      }
      if (nn === 0) { p = k + nt * 3; continue }
      up = nn < 0 ? -1 : 1; { const l = up / Math.hypot(nu, nv_, nn); nu *= l; nv_ *= l; nn *= l }
      const nx = C * nu - S * nv_, nz = -(S * nu + C * nv_), sl = Math.hypot(nu, nv_) || 1, gu = nu / sl, gv = nv_ / sl // downhill in plan
      for (let i = 0; i < nv; i++) {
        const u = P(i, 0), v = P(i, 1), h = P(i, 2); if (h > top) top = h
        const along = (-gv * u + gu * v) * 100, down = (gu * u + gv * v) / Math.max(nn, .2) * 100
        o.v(E(u, v), Z + h, N(u, v), nx, nn, nz, along, down, 0, 0, flat ? 1 : 0, seed, use, 0, flat ? f0 : r0, flat ? f1 : r1, flat ? f2 : r2, 0)
      }
      for (let i = 0; i < nt; i++) { const A = base + a[k + i * 3], B = base + a[k + i * 3 + 1], D = base + a[k + i * 3 + 2]; if (up > 0) o.t(A, B, D); else o.t(A, D, B) }
      p = k + nt * 3
    }
    // walls: slices between the points of the top line, standing 1.6 m in the ground
    for (let w = 0; w < nw; w++) {
      const au = a[p] / 100, av = a[p + 1] / 100, bu = a[p + 2] / 100, bv = a[p + 3] / 100, step = a[p + 4], h0 = a[p + 5] / 100, h1 = a[p + 6] / 100, ev = a[p + 7] / 100, n = a[p + 8]; p += 9
      const L = Math.hypot(bu - au, bv - av) || 1, du = (bu - au) / L, dv = (bv - av) / L, nu = dv, nv = -du, nx = C * nu - S * nv, nz = -(S * nu + C * nv), ref = step ? Math.min(h0, h1) : 0
      o.room(n * 2, (n - 1) * 6); const base = o.n
      for (let i = 0; i < n; i++) {
        const s = a[p + i * 2] / 100, t = a[p + i * 2 + 1] / 100, g = h0 + (h1 - h0) * s / L - (step ? .3 : 1.6), u = au + du * s, v = av + dv * s, x = E(u, v), z = N(u, v), H = (ev - ref) * 100, k = KIND.wall + skin
        o.v(x, Z + g, z, nx, 0, nz, s * 100, (g - ref) * 100, L * 100, H, k, (seed + w * 37) & 255, step ? 0 : win, sto | (step ? 64 : 0), w0, w1, w2, lit); o.v(x, Z + t, z, nx, 0, nz, s * 100, (t - ref) * 100, L * 100, H, k, (seed + w * 37) & 255, step ? 0 : win, sto | (step ? 64 : 0), w0, w1, w2, lit)
      }
      for (let i = 0; i < n - 1; i++) { const q = base + i * 2; o.t(q, q + 2, q + 3); o.t(q, q + 3, q + 1) }
      p += n * 2
    }
    for (let i = 0; i < nb; i++, p += 7) if (detail) { const ch = a[p + 6] === 0; box(a[p] / 100, a[p + 1] / 100, a[p + 2] / 100, a[p + 3] / 100, a[p + 4] / 100, a[p + 5] / 100, ch ? KIND.chimney : KIND.plant, ch ? 122 : 168, ch ? 72 : 170, ch ? 56 : 168) }
    for (let i = 0; i < nd; i++, p += 9) {
      if (!detail) continue
      const u = a[p] / 100, v = a[p + 1] / 100, [ou, ov] = DIR[a[p + 2]], w = a[p + 3] / 200, D = a[p + 4] / 100, zb = a[p + 5] / 100, ze = a[p + 6] / 100, zt = a[p + 7] / 100, gable = a[p + 8] === 1, tu = -ov, tv = ou // t: to the left seen from outside is -t
      o.room(26, 40); const nx = C * ou - S * ov, nz = -(S * ou + C * ov), sx = C * tu - S * tv, sz = -(S * tu + C * tv), k = KIND.wall + skin
      const V = (c: number, d: number, z: number, x_: number, y_: number, z_: number, s: number, h: number, kind: number, q0: number, q1: number, q2: number, W: number) => o.v(E(u + tu * c - ou * d, v + tv * c - ov * d), Z + z, N(u + tu * c - ou * d, v + tv * c - ov * d), x_, y_, z_, s * 100, h * 100, w * 200, (ze - zb) * 100, kind, seed, W, 1, q0, q1, q2, W ? lit : 0)
      let i0 = V(-w, 0, zb - .3, nx, 0, nz, 0, -.3, k, w0, w1, w2, 9); V(w, 0, zb - .3, nx, 0, nz, 2 * w, -.3, k, w0, w1, w2, 9); V(w, 0, ze, nx, 0, nz, 2 * w, ze - zb, k, w0, w1, w2, 9); V(-w, 0, ze, nx, 0, nz, 0, ze - zb, k, w0, w1, w2, 9); o.t(i0, i0 + 1, i0 + 2); o.t(i0, i0 + 2, i0 + 3)
      if (gable) { i0 = V(-w, 0, ze, nx, 0, nz, 0, ze - zb, k, w0, w1, w2, 0); V(w, 0, ze, nx, 0, nz, 2 * w, ze - zb, k, w0, w1, w2, 0); V(0, 0, zt, nx, 0, nz, w, zt - zb, k, w0, w1, w2, 0); o.t(i0, i0 + 1, i0 + 2) }
      for (const sd of [-1, 1]) { i0 = V(sd * w, 0, zb - .3, sx * sd, 0, sz * sd, 0, 0, k, w0, w1, w2, 0); V(sd * w, D, zb - .3, sx * sd, 0, sz * sd, 0, 0, k, w0, w1, w2, 0); V(sd * w, D, ze, sx * sd, 0, sz * sd, 0, 0, k, w0, w1, w2, 0); V(sd * w, 0, ze, sx * sd, 0, sz * sd, 0, 0, k, w0, w1, w2, 0); if (sd > 0) { o.t(i0, i0 + 1, i0 + 2); o.t(i0, i0 + 2, i0 + 3) } else { o.t(i0, i0 + 2, i0 + 1); o.t(i0, i0 + 3, i0 + 2) } }
      const e = .14, bk = D + .4
      if (gable) for (const sd of [-1, 1]) { const g = zt - ze, l = Math.hypot(g, w), q = g / l, ny = w / l; i0 = V(sd * (w + e), -e, ze - e * g / w, sx * sd * q, ny, sz * sd * q, 0, 0, 0, r0, r1, r2, 0); V(0, -e, zt, sx * sd * q, ny, sz * sd * q, 0, 0, 0, r0, r1, r2, 0); V(0, bk, zt, sx * sd * q, ny, sz * sd * q, 0, 0, 0, r0, r1, r2, 0); V(sd * (w + e), bk, ze - e * g / w, sx * sd * q, ny, sz * sd * q, 0, 0, 0, r0, r1, r2, 0); if (sd > 0) { o.t(i0, i0 + 1, i0 + 2); o.t(i0, i0 + 2, i0 + 3) } else { o.t(i0, i0 + 2, i0 + 1); o.t(i0, i0 + 3, i0 + 2) } }
      else { const g = zt - ze, l = Math.hypot(g, D), q = g / l, ny = D / l; i0 = V(-w - e, -e, ze, nx * q, ny, nz * q, 0, 0, 0, r0, r1, r2, 0); V(w + e, -e, ze, nx * q, ny, nz * q, 0, 0, 0, r0, r1, r2, 0); V(w + e, bk, zt, nx * q, ny, nz * q, 0, 0, 0, r0, r1, r2, 0); V(-w - e, bk, zt, nx * q, ny, nz * q, 0, 0, 0, r0, r1, r2, 0); o.t(i0, i0 + 1, i0 + 2); o.t(i0, i0 + 2, i0 + 3) }
    }
    for (let i = 0; i < np; i++, p += 7) if (detail) { const hi = a[p + 5] / 100, lo = a[p + 6] / 100; box(a[p] / 100, a[p + 1] / 100, a[p + 2] / 100, a[p + 3] / 100, Math.max(1.9, (hi + lo) / 2 - .22), Math.max(2.1, (hi + lo) / 2), KIND.trim, r0, r1, r2) }
    each?.(X, -Y, Z, top)
  }
  const g = new THREE.BufferGeometry(), n = o.n
  g.setAttribute('position', new THREE.BufferAttribute(o.pos.slice(0, n * 3), 3)); g.setAttribute('normal', new THREE.BufferAttribute(o.nor.slice(0, n * 4), 4, true)); g.setAttribute('aWal', new THREE.BufferAttribute(o.wal.slice(0, n * 4), 4)); g.setAttribute('aTag', new THREE.BufferAttribute(o.tag.slice(0, n * 4), 4)); g.setAttribute('aCol', new THREE.BufferAttribute(o.col.slice(0, n * 4), 4, true))
  g.setIndex(new THREE.BufferAttribute(n < 65536 ? new Uint16Array(o.idx.subarray(0, o.m)) : o.idx.slice(0, o.m), 1)); g.computeBoundingSphere(); g.computeBoundingBox()
  return g
}
