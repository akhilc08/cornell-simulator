// Growable vertex buffers in the shared architecture format, plus the few shapes everything on a building is made of.
// A building is written in its own axes (u, v, z up). Geo turns it into scene axes relative to the tile: x east, y up, z south.
import type { Building } from './format.ts'

/** An upright plane with its own axes: s along the wall, z up, d outwards. */
export class Fr {
  ou: number; ov: number; tu: number; tv: number; nu: number; nv: number
  constructor(ou: number, ov: number, tu: number, tv: number) { this.ou = ou; this.ov = ov; this.tu = tu; this.tv = tv; this.nu = tv; this.nv = -tu }
  static ab(au: number, av: number, bu: number, bv: number): Fr { const L = Math.hypot(bu - au, bv - av) || 1; return new Fr(au, av, (bu - au) / L, (bv - av) / L) }
  u(s: number, d: number): number { return this.ou + this.tu * s + this.nu * d }
  v(s: number, d: number): number { return this.ov + this.tv * s + this.nv * d }
  /** the same plane, moved */
  at(s: number, d = 0): Fr { return new Fr(this.u(s, d), this.v(s, d), this.tu, this.tv) }
  /** plane whose outside looks along +s (right) or -s (left) of this one, starting at (s, d) */
  side(s: number, d: number, right: boolean): Fr { return right ? new Fr(this.u(s, d), this.v(s, d), -this.nu, -this.nv) : new Fr(this.u(s, d), this.v(s, d), this.nu, this.nv) }
  back(s: number, d: number): Fr { return new Fr(this.u(s, d), this.v(s, d), -this.tu, -this.tv) }
}
export const FRONT = 1, LEFT = 2, RIGHT = 4, TOP = 8, BOTTOM = 16, BACK = 32, ALL = 63, NOBACK = 31

function grow<T extends Float32Array | Uint8Array | Uint32Array | Int8Array>(a: T, n: number): T { if (n <= a.length) return a; const b = new (a.constructor as any)(Math.max(n, a.length * 2)); b.set(a); return b }

class Base {
  n = 0; k = 0
  P = new Float32Array(12288); N = new Int8Array(16384); T = new Float32Array(8192); C = new Uint8Array(16384); I = new Uint32Array(12288)
  c = 1; s = 0; ox = 0; oy = 0; oz = 0
  place(b: Building, cx: number, cy: number, cz: number): void { this.c = b.c; this.s = b.s; this.ox = b.x - cx; this.oy = b.y - cy; this.oz = b.z - cz }
  reset(): void { this.n = this.k = 0 }
  tri(a: number, b: number, c: number): void { if (this.k + 3 > this.I.length) this.I = grow(this.I, this.k + 3); this.I[this.k++] = a; this.I[this.k++] = b; this.I[this.k++] = c }
}

export class Geo extends Base {
  M = new Float32Array(4096)
  m = 0; r = 255; g = 255; b = 255; w = 0
  /** material shift, so that no two walls start on the same brick */
  du = 0; dv = 0
  vert(u: number, v: number, z: number, nu: number, nv: number, nz: number, s: number, t: number, w = this.w): number {
    const i = this.n++; if (i * 4 + 4 > this.N.length) { const q = i + 1; this.P = grow(this.P, q * 3); this.N = grow(this.N, q * 4); this.T = grow(this.T, q * 2); this.C = grow(this.C, q * 4); this.M = grow(this.M, q) }
    if (i >= this.M.length) this.M = grow(this.M, i + 1); if (i * 3 + 3 > this.P.length) this.P = grow(this.P, i * 3 + 3); if (i * 2 + 2 > this.T.length) this.T = grow(this.T, i * 2 + 2); if (i * 4 + 4 > this.C.length) this.C = grow(this.C, i * 4 + 4)
    const c = this.c, S = this.s
    this.P[i * 3] = this.ox + c * u - S * v; this.P[i * 3 + 1] = this.oz + z; this.P[i * 3 + 2] = -(this.oy + S * u + c * v)
    this.N[i * 4] = Math.round((c * nu - S * nv) * 127); this.N[i * 4 + 1] = Math.round(nz * 127); this.N[i * 4 + 2] = Math.round(-(S * nu + c * nv) * 127)
    this.T[i * 2] = s + this.du; this.T[i * 2 + 1] = t + this.dv
    this.C[i * 4] = this.r; this.C[i * 4 + 1] = this.g; this.C[i * 4 + 2] = this.b; this.C[i * 4 + 3] = Math.max(0, Math.min(255, Math.round(w * 255)))
    this.M[i] = this.m
    return i
  }
  /** outward quad on a frame at depth d; w0 and w1 weathering at the bottom and the top */
  quad(F: Fr, s0: number, s1: number, z0: number, z1: number, d: number, w0 = this.w, w1 = w0): void {
    const a = this.vert(F.u(s0, d), F.v(s0, d), z0, F.nu, F.nv, 0, s0, z0, w0), b = this.vert(F.u(s1, d), F.v(s1, d), z0, F.nu, F.nv, 0, s1, z0, w0), c = this.vert(F.u(s1, d), F.v(s1, d), z1, F.nu, F.nv, 0, s1, z1, w1), e = this.vert(F.u(s0, d), F.v(s0, d), z1, F.nu, F.nv, 0, s0, z1, w1)
    this.tri(a, b, c); this.tri(a, c, e)
  }
  /** level quad between s0..s1 and d0..d1 (d1 further out), facing up or down */
  level(F: Fr, s0: number, s1: number, d0: number, d1: number, z: number, up: boolean, w = this.w, z1 = z): void {
    // A ledge a few centimetres deep is rounded by paint and wear. Leaning its normal outwards also keeps it dark when the sun is behind the wall, where shadow maps leak.
    const t = d1 - d0 < .13 && d1 > -.001 ? .8 : 0, nz = (up ? 1 : -1) * (t ? .6 : 1), nu = F.nu * t, nv = F.nv * t
    const a = this.vert(F.u(s0, d1), F.v(s0, d1), z1, nu, nv, nz, s0, d1, w), b = this.vert(F.u(s1, d1), F.v(s1, d1), z1, nu, nv, nz, s1, d1, w), c = this.vert(F.u(s1, d0), F.v(s1, d0), z, nu, nv, nz, s1, d0, w), e = this.vert(F.u(s0, d0), F.v(s0, d0), z, nu, nv, nz, s0, d0, w)
    if (up) { this.tri(a, b, c); this.tri(a, c, e) } else { this.tri(a, c, b); this.tri(a, e, c) }
  }
  /** cheek of a box: the plane across the wall at s, from depth d0 to d1, facing +s or -s */
  cheek(F: Fr, s: number, d0: number, d1: number, z0: number, z1: number, right: boolean, w = this.w, wt = w): void {
    const q = right ? 1 : -1, k = d1 - d0 < .07 && d1 > .001 ? .75 : 0, h = k ? .66 : 1, nu = F.tu * q * h + F.nu * k, nv = F.tv * q * h + F.nv * k
    const a = this.vert(F.u(s, d0), F.v(s, d0), z0, nu, nv, 0, d0, z0, w), b = this.vert(F.u(s, d1), F.v(s, d1), z0, nu, nv, 0, d1, z0, w), c = this.vert(F.u(s, d1), F.v(s, d1), z1, nu, nv, 0, d1, z1, wt), e = this.vert(F.u(s, d0), F.v(s, d0), z1, nu, nv, 0, d0, z1, wt)
    if (right) { this.tri(a, c, b); this.tri(a, e, c) } else { this.tri(a, b, c); this.tri(a, c, e) }
  }
  box(F: Fr, s0: number, s1: number, z0: number, z1: number, d0: number, d1: number, mask = NOBACK): void {
    if (mask & FRONT) this.quad(F, s0, s1, z0, z1, d1)
    if (mask & LEFT) this.cheek(F, s0, d0, d1, z0, z1, false)
    if (mask & RIGHT) this.cheek(F, s1, d0, d1, z0, z1, true)
    if (mask & TOP) this.level(F, s0, s1, d0, d1, z1, true)
    if (mask & BOTTOM) this.level(F, s0, s1, d0, d1, z0, false)
    if (mask & BACK) { const B = F.back(s1, d0); this.quad(B, 0, s1 - s0, z0, z1, 0) }
  }
  /** flat convex polygon given in frame coordinates (s, z) at depth d */
  poly(F: Fr, p: number[], d: number, w: (z: number) => number = () => this.w): void {
    const n = p.length / 2; if (n < 3) return
    const i0 = this.n; for (let i = 0; i < n; i++) { const s = p[2 * i], z = p[2 * i + 1]; this.vert(F.u(s, d), F.v(s, d), z, F.nu, F.nv, 0, s, z, w(z)) }
    for (let i = 1; i < n - 1; i++) this.tri(i0, i0 + i, i0 + i + 1)
  }
  /** any four points a b c e, counter-clockwise from outside, flat shaded, uv from their own plane */
  four(a: number[], b: number[], c: number[], e: number[], w0 = this.w, w1 = w0, su = 0, sv = 0): void {
    const x = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], y = [e[0] - a[0], e[1] - a[1], e[2] - a[2]], q = [c[0] - a[0], c[1] - a[1], c[2] - a[2]]
    let n = [x[1] * q[2] - x[2] * q[1], x[2] * q[0] - x[0] * q[2], x[0] * q[1] - x[1] * q[0]]; const m = [q[1] * y[2] - q[2] * y[1], q[2] * y[0] - q[0] * y[2], q[0] * y[1] - q[1] * y[0]]; n = [n[0] + m[0], n[1] + m[1], n[2] + m[2]]
    const l = Math.hypot(n[0], n[1], n[2]); if (l < 1e-9) return; n = n.map(k => k / l); let lx = Math.hypot(x[0], x[1], x[2]); let t = lx > 1e-5 ? x.map(k => k / lx) : (lx = Math.hypot(q[0], q[1], q[2]), q.map(k => k / lx))
    const o = [n[1] * t[2] - n[2] * t[1], n[2] * t[0] - n[0] * t[2], n[0] * t[1] - n[1] * t[0]], put = (p: number[], w: number) => { const d = [p[0] - a[0], p[1] - a[1], p[2] - a[2]]; return this.vert(p[0], p[1], p[2], n[0], n[1], n[2], su + d[0] * t[0] + d[1] * t[1] + d[2] * t[2], sv + d[0] * o[0] + d[1] * o[1] + d[2] * o[2], w) }
    const i = put(a, w0), j = put(b, w0), k = put(c, w1), h = put(e, w1); this.tri(i, j, k); this.tri(i, k, h)
  }
  /** the same four points in whichever order looks towards (x, y, z) */
  facing(a: number[], b: number[], c: number[], e: number[], x: number, y: number, z: number, w0 = this.w, w1 = w0): void {
    const p = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], q = [e[0] - b[0], e[1] - b[1], e[2] - b[2]], k = (p[1] * q[2] - p[2] * q[1]) * x + (p[2] * q[0] - p[0] * q[2]) * y + (p[0] * q[1] - p[1] * q[0]) * z
    if (k >= 0) this.four(a, b, c, e, w0, w1); else this.four(b, a, e, c, w0, w1)
  }
  out() { return { position: this.P.slice(0, this.n * 3), normal: this.N.slice(0, this.n * 4), uv: this.T.slice(0, this.n * 2), color: this.C.slice(0, this.n * 4), _matid: this.M.slice(0, this.n), index: this.n > 65535 ? this.I.slice(0, this.k) : Uint16Array.from(this.I.subarray(0, this.k)) } }
}

/** Panes. One opening is one room: uv, size and seed run through all its panes. */
export class Glass extends Base {
  S = new Float32Array(8192); L = new Float32Array(16384); K = new Uint8Array(16384)
  seed = 0; lit = 0; blind = 0; frost = 0; w = 1; h = 1; s0 = 0; z0 = 0; nx = 0; ny = 0; bar = 0; frame = 0; fr = 230; fg = 230; fb = 225
  /** opening: lower left corner on the frame, and its size */
  open(s0: number, z0: number, w: number, h: number): void { this.s0 = s0; this.z0 = z0; this.w = w; this.h = h }
  private put(u: number, v: number, z: number, nu: number, nv: number, nz: number, s: number, t: number): number {
    const i = this.n++, q = i + 1; this.P = grow(this.P, q * 3); this.N = grow(this.N, q * 4); this.T = grow(this.T, q * 2); this.C = grow(this.C, q * 4); this.S = grow(this.S, q * 2); this.L = grow(this.L, q * 4); this.K = grow(this.K, q * 4)
    const c = this.c, S = this.s
    this.P[i * 3] = this.ox + c * u - S * v; this.P[i * 3 + 1] = this.oz + z; this.P[i * 3 + 2] = -(this.oy + S * u + c * v)
    this.N[i * 4] = Math.round((c * nu - S * nv) * 127); this.N[i * 4 + 1] = Math.round(nz * 127); this.N[i * 4 + 2] = Math.round(-(S * nu + c * nv) * 127)
    this.T[i * 2] = s - this.s0; this.T[i * 2 + 1] = t - this.z0; this.S[i * 2] = this.w; this.S[i * 2 + 1] = this.h
    this.C[i * 4] = Math.round(this.seed * 255); this.C[i * 4 + 1] = Math.round(this.lit * 255); this.C[i * 4 + 2] = Math.round(this.blind * 255); this.C[i * 4 + 3] = Math.round(this.frost * 255)
    this.L[i * 4] = this.nx; this.L[i * 4 + 1] = this.ny; this.L[i * 4 + 2] = this.bar; this.L[i * 4 + 3] = this.frame; this.K[i * 4] = this.fr; this.K[i * 4 + 1] = this.fg; this.K[i * 4 + 2] = this.fb
    return i
  }
  pane(F: Fr, s0: number, s1: number, z0: number, z1: number, d: number): void {
    const a = this.put(F.u(s0, d), F.v(s0, d), z0, F.nu, F.nv, 0, s0, z0), b = this.put(F.u(s1, d), F.v(s1, d), z0, F.nu, F.nv, 0, s1, z0), c = this.put(F.u(s1, d), F.v(s1, d), z1, F.nu, F.nv, 0, s1, z1), e = this.put(F.u(s0, d), F.v(s0, d), z1, F.nu, F.nv, 0, s0, z1)
    this.tri(a, b, c); this.tri(a, c, e)
  }
  poly(F: Fr, p: number[], d: number): void { const n = p.length / 2, i0 = this.n; for (let i = 0; i < n; i++) this.put(F.u(p[2 * i], d), F.v(p[2 * i], d), p[2 * i + 1], F.nu, F.nv, 0, p[2 * i], p[2 * i + 1]); for (let i = 1; i < n - 1; i++) this.tri(i0, i0 + i, i0 + i + 1) }
  /** sloping pane: skylights and greenhouse roofs. Corners counter-clockwise from outside, with their place in the opening */
  tilt(p: number[][], n: number[], uv: number[][]): void { const i0 = this.n; p.forEach((q, i) => this.put(q[0], q[1], q[2], n[0], n[1], n[2], this.s0 + uv[i][0], this.z0 + uv[i][1])); for (let i = 1; i < p.length - 1; i++) this.tri(i0, i0 + i, i0 + i + 1) }
  out() { return { position: this.P.slice(0, this.n * 3), normal: this.N.slice(0, this.n * 4), uv: this.T.slice(0, this.n * 2), uv1: this.S.slice(0, this.n * 2), color: this.C.slice(0, this.n * 4), _lights: this.L.slice(0, this.n * 4), _frame: this.K.slice(0, this.n * 4), index: this.n > 65535 ? this.I.slice(0, this.k) : Uint16Array.from(this.I.subarray(0, this.k)) } }
}
