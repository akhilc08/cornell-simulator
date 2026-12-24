// What fills an opening: windows, doors, garage doors, shopfronts. All sizes in metres, all recipes by position (see WIN and DOOR).
import type { Building } from './format.ts'
import { Fr, Geo, Glass, FRONT, LEFT, RIGHT, TOP, BOTTOM } from './geo.ts'
import { R, role, sweep, type WallX } from './body.ts'

/** style ints: kind, lights across and up of the upper sash, of the lower sash, depth, frame, bar, casing, casing projection (mm), head, sill, shutters, shape, lit %, blinds %, group (panes side by side), mullion mm, transom % */
export interface Win { kind: number; ux: number; uy: number; lx: number; ly: number; D: number; fr: number; bar: number; cas: number; pr: number; head: number; sill: number; shut: number; shape: number; lit: number; blind: number; group: number; mul: number; tr: number }
export const win = (a: number[]): Win => ({ kind: a[0], ux: a[1], uy: a[2], lx: a[3], ly: a[4], D: a[5] / 1000, fr: a[6] / 1000, bar: a[7] / 1000, cas: a[8] / 1000, pr: a[9] / 1000, head: a[10], sill: a[11], shut: a[12], shape: a[13], lit: a[14] / 100, blind: a[15] / 100, group: a[16] || 1, mul: (a[17] || 60) / 1000, tr: (a[18] || 0) / 100 })

/** four boards round a rectangle: fronts, and the edges that look at the glass */
function ring(O: Geo, F: Fr, s0: number, s1: number, z0: number, z1: number, l: number, r: number, b: number, t: number, d: number, back: number, outer = false): void {
  O.quad(F, s0, s0 + l, z0, z1, d); O.quad(F, s1 - r, s1, z0, z1, d); O.quad(F, s0 + l, s1 - r, z0, z0 + b, d); O.quad(F, s0 + l, s1 - r, z1 - t, z1, d)
  if (back > 0) { O.cheek(F, s0 + l, d - back, d, z0 + b, z1 - t, true); O.cheek(F, s1 - r, d - back, d, z0 + b, z1 - t, false); O.level(F, s0 + l, s1 - r, d - back, d, z0 + b, true); O.level(F, s0 + l, s1 - r, d - back, d, z1 - t, false) }
  if (outer) { O.cheek(F, s0, d - outer_(back), d, z0, z1, false); O.cheek(F, s1, d - outer_(back), d, z0, z1, true); O.level(F, s0, s1, d - outer_(back), d, z1, true); O.level(F, s0, s1, d - outer_(back), d, z0, false) }
}
const outer_ = (b: number) => Math.max(b, .02)
function bars(O: Geo, F: Fr, s0: number, s1: number, z0: number, z1: number, nx: number, ny: number, w: number, d: number, back: number): void {
  for (let i = 1; i < nx; i++) { const s = s0 + (s1 - s0) * i / nx; O.quad(F, s - w / 2, s + w / 2, z0, z1, d); O.cheek(F, s - w / 2, d - back, d, z0, z1, false); O.cheek(F, s + w / 2, d - back, d, z0, z1, true) }
  for (let j = 1; j < ny; j++) { const z = z0 + (z1 - z0) * j / ny; O.quad(F, s0, s1, z - w / 2, z + w / 2, d - .001); O.level(F, s0, s1, d - back, d - .001, z + w / 2, true); O.level(F, s0, s1, d - back, d - .001, z - w / 2, false) }
}

const rise = (sh: number, w: number) => sh === 1 ? w * .13 : sh === 2 ? w * .5 : sh === 3 ? w * .72 : 0
/** curve of an arched head from left to right: [s, z ...], z above the springing */
export function archLine(sh: number, w: number, n: number): number[] {
  const p: number[] = [], h = rise(sh, w); if (!h) return [0, 0, w, 0]
  if (sh === 3) { const r = (w * w / 4 + h * h) / w, a = Math.asin(Math.min(1, h / r)); for (let i = 0; i <= n; i++) { const t = i / n; if (t <= .5) { const q = a * t * 2; p.push(r - r * Math.cos(q), r * Math.sin(q)) } else { const q = a * (1 - t) * 2; p.push(w - r + r * Math.cos(q), r * Math.sin(q)) } } return p }
  const r = (w * w / 4 + h * h) / (2 * h), a = Math.asin(w / 2 / r) * (sh === 2 ? 1 : 1), A = sh === 2 ? Math.PI / 2 : a; for (let i = 0; i <= n; i++) { const q = -A + 2 * A * i / n; p.push(w / 2 + r * Math.sin(q), h - r + r * Math.cos(q)) } return p
}

/** The hole a window needs in its wall, or null when it lies flat on it. */
export const cuts = (W: Win, lod: number) => lod === 0 || (lod === 1 && W.D >= .07 && W.cas < .03)

export function window_(O: Geo, G: Glass, b: Building, w: WallX, s0: number, z0: number, W_: number, H: number, S: Win, lod: number, rnd: () => number): void {
  const F = w.F, s1 = s0 + W_, z1 = z0 + H, n = S.group
  const t = b.mats[R.sash]; G.fr = t.r; G.fg = t.g; G.fb = t.b
  const seeds: number[][] = []; for (let i = 0; i < n; i++) { const r = rnd(), q = rnd(); seeds.push([r, q < S.blind ? .15 + rnd() * .75 : 0, rnd()]) }
  G.lit = S.lit; G.frost = 0
  if (!cuts(S, lod)) {                                                     // far away: one flat pane, frame and bars drawn by the shader
    const c = S.cas, d = lod === 2 ? .03 : .012, cell = W_ / n
    if (lod === 1 && c > .03) { role(O, b, R.trim); O.quad(F, s0 - c, s1 + c, z0 - .05, z1 + c, S.pr); }
    for (let i = 0; i < n; i++) {
      const a = s0 + cell * i, e = a + cell, g = lod === 2 ? c : 0, k = lod === 1 && c > .03 ? S.pr + .008 : d
      G.seed = seeds[i][0]; G.blind = seeds[i][1]; G.nx = S.kind === 0 ? S.ux : S.kind === 2 ? 2 : S.ux; G.ny = S.kind === 0 ? S.uy + S.ly : S.uy; G.bar = Math.max(.022, S.bar); G.frame = S.fr + g * .8 + (n > 1 ? S.mul / 2 : 0)
      G.open(a - g, z0 - g * .4, cell + 2 * g, H + 1.4 * g); G.pane(F, a - g, e + g, z0 - g * .4, z1 + g, k)
    }
    if (lod === 1 && S.shut) shutters(O, b, F, s0, s1, z0, z1, S, 1)
    return
  }
  const h = rise(S.shape, W_), zs = z1 - h, D = S.D, seg = lod ? 5 : S.shape === 1 ? 7 : 12, back = D + (S.kind === 0 || S.kind === 2 ? .085 : .05)
  // the sides of the hole
  if (S.cas > .03) role(O, b, R.trim); else { role(O, b, w.role); O.du = w.uo; if (w.role === R.wall) O.w = Math.min(.8, O.w + .05) }
  O.cheek(F, s0, -back, 0, z0, zs, true); O.cheek(F, s1, -back, 0, z0, zs, false); const line = archLine(S.shape, W_, seg)
  if (!h) O.level(F, s0, s1, -back, 0, z1, false)
  else {
    for (let i = 0; i + 3 < line.length; i += 2) O.four([F.u(s0 + line[i], -back), F.v(s0 + line[i], -back), zs + line[i + 1]], [F.u(s0 + line[i + 2], -back), F.v(s0 + line[i + 2], -back), zs + line[i + 3]], [F.u(s0 + line[i + 2], 0), F.v(s0 + line[i + 2], 0), zs + line[i + 3]], [F.u(s0 + line[i], 0), F.v(s0 + line[i], 0), zs + line[i + 1]])
    // wall between the arch and the square head of the hole
    role(O, b, w.role); O.du = w.uo; for (let i = 0; i + 3 < line.length; i += 2) O.poly(F, [s0 + line[i], zs + line[i + 1], s0 + line[i + 2], zs + line[i + 3], s0 + line[i + 2], z1, s0 + line[i], z1], 0)
  }
  O.du = 0; head(O, b, w, F, s0, s1, z0, z1, zs, S, line, lod); sill(O, b, w, F, s0, s1, z0, S, back, lod)
  if (S.shut) shutters(O, b, F, s0, s1, z0, z1, S, lod)
  // sashes
  const cell = W_ / n
  for (let i = 0; i < n; i++) {
    const a = s0 + cell * i + (i ? S.mul / 2 : 0), e = s0 + cell * (i + 1) - (i < n - 1 ? S.mul / 2 : 0); G.seed = seeds[i][0]; G.blind = seeds[i][1]; G.open(a, z0, e - a, H)
    if (i) { role(O, b, S.cas > .03 ? R.trim : R.sash); O.quad(F, s0 + cell * i - S.mul / 2, s0 + cell * i + S.mul / 2, z0, z1, -D + .012); if (!lod) { O.cheek(F, s0 + cell * i - S.mul / 2, -back, -D + .012, z0, z1, false); O.cheek(F, s0 + cell * i + S.mul / 2, -back, -D + .012, z0, z1, true) } }
    if (lod) { G.nx = S.kind === 0 ? S.ux : S.kind === 2 ? 2 : S.ux; G.ny = S.kind === 0 ? S.uy + S.ly : S.uy; G.bar = Math.max(.02, S.bar); G.frame = S.fr; if (h) archPane(G, F, a, zs, z0, line, -D - .02); else G.pane(F, a, e, z0, z1, -D - .02); G.bar = G.frame = 0; continue }
    role(O, b, R.sash); const f = S.fr, m = S.bar; G.bar = G.frame = 0
    if (S.kind === 0) {
      const zm = z0 + H * .49, d1 = -D, d2 = -D - .038; G.nx = S.ux; G.ny = 2
      if (h) { arched(O, F, a, line, zs, zm, f, d1, .016); archPane(G, F, a, zs, zm, line, d1 - .016) } else { ring(O, F, a, e, zm, z1, f, f, f * .85, f, d1, .016); bars(O, F, a + f, e - f, zm + f * .85, z1 - f, S.ux, S.uy, m, d1 - .004, .012); G.pane(F, a + f * .6, e - f * .6, zm + f * .5, z1 - f * .6, d1 - .016) }
      O.level(F, a, e, d2, d1, zm, false); ring(O, F, a, e, z0, zm + f * .7, f, f, f * 1.6, f * .85, d2, .016); bars(O, F, a + f, e - f, z0 + f * 1.6, zm - f * .15, S.lx, S.ly, m, d2 - .004, .012); G.pane(F, a + f * .6, e - f * .6, z0 + f, zm + f * .3, d2 - .016)
    } else if (S.kind === 2) {
      const sm = (a + e) / 2, d1 = -D, d2 = -D - .03; G.nx = 2; G.ny = 1; ring(O, F, a, sm + f * .6, z0, z1, f, f, f, f, d1, .014); G.pane(F, a + f * .6, sm, z0 + f * .6, z1 - f * .6, d1 - .014); O.cheek(F, sm + f * .6, d2, d1, z0, z1, true); ring(O, F, sm - f * .4, e, z0, z1, f, f, f, f, d2, .014); G.pane(F, sm, e - f * .6, z0 + f * .6, z1 - f * .6, d2 - .014)
    } else {
      G.nx = S.ux; G.ny = S.uy; const zt = S.tr ? z0 + H * S.tr : 0
      if (h) { arched(O, F, a, line, zs, z0, f, -D, .03); bars(O, F, a + f, e - f, z0 + f, zs, S.ux, S.uy, m, -D - .004, .02); archPane(G, F, a, zs, z0, line, -D - .025) }
      else {
        ring(O, F, a, e, z0, z1, f, f, f, f, -D, .03); G.pane(F, a + f * .6, e - f * .6, z0 + f * .6, z1 - f * .6, -D - .025)
        if (zt) { O.quad(F, a + f, e - f, zt - f / 2, zt + f / 2, -D); O.level(F, a + f, e - f, -D - .03, -D, zt + f / 2, true); O.level(F, a + f, e - f, -D - .03, -D, zt - f / 2, false); bars(O, F, a + f, e - f, zt + f / 2, z1 - f, S.ux, S.uy, m, -D - .004, .02); if (S.kind === 4) ring(O, F, a + f, e - f, z0 + f, zt - f / 2, f * .8, f * .8, f * .8, f * .8, -D - .006, .018); else bars(O, F, a + f, e - f, z0 + f, zt - f / 2, S.lx, S.ly, m, -D - .004, .02) }
        else bars(O, F, a + f, e - f, z0 + f, z1 - f, S.ux, S.uy, m, -D - .004, .02)
        if (S.kind === 3) for (let k = 0; k < S.ux; k++) { const q0 = a + f + (e - a - 2 * f) * k / S.ux, q1 = a + f + (e - a - 2 * f) * (k + 1) / S.ux; ring(O, F, q0 + m / 2, q1 - m / 2, z0 + f, (zt || z1) - f, f * .7, f * .7, f * .7, f * .7, -D - .008, .016) }
      }
    }
  }
}

function archPane(G: Glass, F: Fr, s: number, zs: number, z0: number, line: number[], d: number): void { const n = line.length / 2, p = [s, z0, s + line[2 * n - 2], z0]; for (let i = n - 1; i >= 0; i--) p.push(s + line[2 * i], zs + line[2 * i + 1]); G.poly(F, p, d) }
/** sash with an arched head */
function arched(O: Geo, F: Fr, s: number, line: number[], zs: number, z0: number, f: number, d: number, back: number): void {
  const n = line.length / 2, w = line[2 * n - 2], cx = w / 2, inn: number[] = []; let cz = 1e9; for (let i = 0; i < n; i++) cz = Math.min(cz, line[2 * i + 1])
  for (let i = 0; i < n; i++) { const x = line[2 * i], z = line[2 * i + 1], k = Math.max(0, 1 - f / Math.max(.05, Math.hypot(x - cx, z - cz + .02))); inn.push(cx + (x - cx) * k, cz + (z - cz) * k) }
  inn[0] = f; inn[2 * n - 2] = w - f
  for (let i = 0; i + 1 < n; i++) { const o = [s + line[2 * i], zs + line[2 * i + 1], s + line[2 * i + 2], zs + line[2 * i + 3]], q = [s + inn[2 * i], zs + inn[2 * i + 1], s + inn[2 * i + 2], zs + inn[2 * i + 3]]; O.poly(F, [q[0], q[1], q[2], q[3], o[2], o[3], o[0], o[1]], d); O.four([F.u(q[0], d - back), F.v(q[0], d - back), q[1]], [F.u(q[2], d - back), F.v(q[2], d - back), q[3]], [F.u(q[2], d), F.v(q[2], d), q[3]], [F.u(q[0], d), F.v(q[0], d), q[1]]) }
  O.quad(F, s, s + f, z0, zs, d); O.quad(F, s + w - f, s + w, z0, zs, d); O.quad(F, s + f, s + w - f, z0, z0 + f, d); O.cheek(F, s + f, d - back, d, z0 + f, zs, true); O.cheek(F, s + w - f, d - back, d, z0 + f, zs, false); O.level(F, s + f, s + w - f, d - back, d, z0 + f, true)
}

/** 1 flat board with a drip cap, 2 crown, 3 pediment (wood); 4 stone lintel, 5 soldier course, 6 segmental or round arch in brick, 7 the same in stone, 8 stone lintel with keystone */
function head(O: Geo, b: Building, w: WallX, F: Fr, s0: number, s1: number, z0: number, z1: number, zs: number, S: Win, line: number[], lod: number): void {
  const c = S.cas, p = S.pr
  if (c > .03) {                                                           // wooden casing
    role(O, b, R.trim); const top = z1 + c * (S.head >= 2 ? 1.25 : 1.05)
    O.box(F, s0 - c, s0, z0 - .01, z1, 0, p, FRONT | LEFT); O.box(F, s1, s1 + c, z0 - .01, z1, 0, p, FRONT | RIGHT); O.box(F, s0 - c, s1 + c, z1, top, 0, p + .002, FRONT | LEFT | RIGHT | BOTTOM)
    const a = s0 - c, e = s1 + c, n = [F.nu, F.nv], sw = (q: number[]) => sweep(O, F.u(a, 0), F.v(a, 0), F.u(e, 0), F.v(e, 0), top, top, [n[0] - F.tu, n[1] - F.tv], [n[0] + F.tu, n[1] + F.tv], n[0], n[1], q, 3)
    if (S.head === 1) sw([p, 0, p + .018, 0, p + .018, .012, 0, .022]); else if (S.head >= 2) sw([p, 0, p + .012, .012, p + .03, .035, p + .055, .05, p + .055, .068, 0, .085])
    if (S.head === 3) { const m = (a + e) / 2, h = (e - a) * .2, y = top + .06; O.poly(F, [a, y, e, y, m, y + h], p); for (const q of [[a - .05, y, m, y + h + .02], [m, y + h + .02, e + .05, y]]) O.four([F.u(q[0], p), F.v(q[0], p), q[1]], [F.u(q[0], p + .07), F.v(q[0], p + .07), q[1]], [F.u(q[2], p + .07), F.v(q[2], p + .07), q[3]], [F.u(q[2], p), F.v(q[2], p), q[3]]) }
    return
  }
  if (S.head === 4 || S.head === 8) { role(O, b, R.stone); const h = Math.min(.24, .12 + (s1 - s0) * .06); O.box(F, s0 - .11, s1 + .11, z1, z1 + h, 0, .014, lod ? FRONT : FRONT | LEFT | RIGHT | TOP); O.level(F, s0, s1, -S.D, .014, z1, false); if (S.head === 8 && !lod) { const m = (s0 + s1) / 2; O.box(F, m - .09, m + .09, z1, z1 + h + .06, 0, .035, FRONT | LEFT | RIGHT | TOP | BOTTOM) } }
  if (S.head === 5 || (S.head === 6 && !(S.shape))) {                        // bricks on end
    role(O, b, w.role, .94); const h = .2, i = O.n; O.quad(F, s0 - .02, s1 + .02, z1, z1 + h, .004); turn(O, i, s0, z1); if (!lod) { O.cheek(F, s0 - .02, 0, .004, z1, z1 + h, false) } }
  else if ((S.head === 6 || S.head === 7) && S.shape) {
    role(O, b, S.head === 7 ? R.stone : w.role, S.head === 7 ? 1 : .93); const n = line.length / 2, wd = S.head === 7 ? .24 : .22, d = S.head === 7 ? .02 : .006, cx = (s1 - s0) / 2; let run = 0
    const h = z1 - zs, wdt = s1 - s0, r = S.shape === 3 ? wdt : (wdt * wdt / 4 + h * h) / (2 * h), nor = (i: number) => { const x = line[2 * i] - cx, z = line[2 * i + 1] - (S.shape === 3 ? 0 : h - r), l = Math.hypot(x, z) || 1; return [x / l, z / l] }
    for (let i = 0; i + 1 < n; i++) { const a = nor(i), e = nor(i + 1), x0 = s0 + line[2 * i], y0 = zs + line[2 * i + 1], x1 = s0 + line[2 * i + 2], y1 = zs + line[2 * i + 3], l = Math.hypot(x1 - x0, y1 - y0)
      const q = (x: number, y: number, uu: number, vv: number) => O.vert(F.u(x, d), F.v(x, d), y, F.nu, F.nv, 0, uu, vv), A = q(x0, y0, 0, run), B = q(x1, y1, 0, run + l), C = q(x1 + e[0] * wd, y1 + e[1] * wd, wd, run + l), E = q(x0 + a[0] * wd, y0 + a[1] * wd, wd, run); O.tri(A, B, C); O.tri(A, C, E); run += l
      if (S.head === 7 && !lod) O.four([F.u(x1 + e[0] * wd, 0), F.v(x1 + e[0] * wd, 0), y1 + e[1] * wd], [F.u(x0 + a[0] * wd, 0), F.v(x0 + a[0] * wd, 0), y0 + a[1] * wd], [F.u(x0 + a[0] * wd, d), F.v(x0 + a[0] * wd, d), y0 + a[1] * wd], [F.u(x1 + e[0] * wd, d), F.v(x1 + e[0] * wd, d), y1 + e[1] * wd]) }
    if (S.head === 7 && !lod) { const m = (s0 + s1) / 2; O.poly(F, [m - .08, z1 - .02, m + .08, z1 - .02, m + .12, z1 + .32, m - .12, z1 + .32], .045); O.level(F, m - .12, m + .12, 0, .045, z1 + .32, true); O.level(F, m - .08, m + .08, 0, .045, z1 - .02, false) }
  }
}
/** swaps the texture axes of the last quad, so that bricks stand on end */
export function turn(O: Geo, i: number, s0: number, z0: number): void { for (let k = i; k < O.n; k++) { const s = O.T[2 * k] - s0, z = O.T[2 * k + 1] - z0; O.T[2 * k] = z; O.T[2 * k + 1] = s } }

/** 1 wood, 2 stone, 3 brick on edge, 4 metal */
function sill(O: Geo, b: Building, w: WallX, F: Fr, s0: number, s1: number, z0: number, S: Win, back: number, lod: number): void {
  if (!S.sill) { role(O, b, S.cas > .03 ? R.trim : w.role); O.level(F, s0, s1, -back, 0, z0, true); return }
  const k = S.sill, h = k === 1 ? .045 : k === 2 ? .13 : k === 3 ? .1 : .03, x = k === 1 ? S.cas + .025 : k === 2 ? .09 : 0, d = k === 1 ? .055 : k === 2 ? .045 : k === 3 ? .025 : .03
  role(O, b, k === 1 ? R.trim : k === 2 ? R.stone : k === 3 ? w.role : R.metal, 1, k === 2 ? .6 : -1); const sl = .02
  O.box(F, s0 - x, s1 + x, z0 - h, z0 - sl * .6, 0, d, FRONT | LEFT | RIGHT | BOTTOM); O.level(F, s0 - x, s1 + x, 0, d, z0, true, O.w, z0 - sl * .6); O.level(F, s0, s1, -back, 0, z0 + .004, true, O.w, z0)
  if (k === 1 && !lod) { O.box(F, s0 - S.cas, s1 + S.cas, z0 - h - .085, z0 - h, 0, S.pr * .8, FRONT | LEFT | RIGHT | BOTTOM) }        // apron
}

function shutters(O: Geo, b: Building, F: Fr, s0: number, s1: number, z0: number, z1: number, S: Win, lod: number): void {
  role(O, b, R.accent); const w = Math.min(.42, (s1 - s0) / 2 - .01), g = S.cas + .01
  for (const [a, e] of [[s0 - g - w, s0 - g], [s1 + g, s1 + g + w]]) {
    if (lod) { O.quad(F, a, e, z0, z1, .03); continue }
    O.box(F, a, e, z0, z1, 0, .034, LEFT | RIGHT | TOP | BOTTOM); const zm = z0 + (z1 - z0) * .46; ring(O, F, a, e, z0, z1, .05, .05, .08, .06, .034, .014); O.quad(F, a + .05, e - .05, zm - .035, zm + .035, .034)
    for (const [y0, y1] of [[z0 + .08, zm - .035], [zm + .035, z1 - .06]]) {
      if (S.shut === 1) { const n = Math.max(3, Math.round((y1 - y0) / .055)), q = (y1 - y0) / n; for (let i = 0; i < n; i++) O.level(F, a + .05, e - .05, .012, .03, y0 + q * (i + 1), true, O.w, y0 + q * i) }
      else { O.quad(F, a + .05, e - .05, y0, y1, .02); O.box(F, a + .09, e - .09, y0 + .05, y1 - .05, .02, .03, 31) }
    }
  }
}

/** style ints: kind, leaves, transom, sidelight (cm), casing, depth (mm), surround, hood, lit %. kinds: 0 panels, 1 half glass, 2 glass, 3 flush, 4 sectional garage, 5 carriage garage */
export function door(O: Geo, G: Glass, b: Building, w: WallX, s0: number, z0: number, W: number, H: number, a: number[], lod: number, rnd: () => number): void {
  const F = w.F, kind = a[0], leaves = Math.max(1, a[1]), tr = a[2] / 100, sl = a[3] / 100, c = a[4] / 1000, D = a[5] / 1000, s1 = s0 + W, z1 = z0 + H; G.lit = a[8] / 100; G.seed = rnd(); G.blind = 0; G.frost = 0; G.bar = G.frame = 0; G.nx = G.ny = 1
  if (kind >= 4) return garage(O, G, b, w, F, s0, s1, z0, z1, kind, c, D, lod, rnd)
  const t = b.mats[R.door], fl = () => { O.m = t.id; O.r = t.r; O.g = t.g; O.b = t.b; O.w = t.w }
  if (lod === 2) { fl(); O.quad(F, s0, s1, z0, z1, .02); return }
  const d = lod ? .006 : -D
  if (!lod) { role(O, b, c > .03 ? R.trim : w.role); O.du = w.uo; O.cheek(F, s0, -D - .05, 0, z0, z1, true); O.cheek(F, s1, -D - .05, 0, z0, z1, false); O.level(F, s0, s1, -D - .05, 0, z1, false); O.du = 0; role(O, b, R.stone, .8); O.box(F, s0, s1, z0 - .06, z0 + .02, -D - .05, .04, FRONT | TOP) }
  if (c > .03) { role(O, b, R.trim); const p = .025; O.box(F, s0 - c, s0, z0, z1, 0, p, FRONT | LEFT); O.box(F, s1, s1 + c, z0, z1, 0, p, FRONT | RIGHT); O.box(F, s0 - c, s1 + c, z1, z1 + c * 1.2, 0, p, FRONT | LEFT | RIGHT | TOP) }
  else if (!lod) { role(O, b, R.stone); O.box(F, s0 - .12, s1 + .12, z1, z1 + .22, 0, .015, FRONT | LEFT | RIGHT | TOP) }
  const x0 = s0 + sl, x1 = s1 - sl, zt = z1 - tr, fw = .05
  role(O, b, R.sash); if (tr > .05) { ring(O, F, s0, s1, zt, z1, fw, fw, fw, fw, d, lod ? 0 : .03); G.open(s0, zt, W, tr); G.pane(F, s0 + fw * .6, s1 - fw * .6, zt + .03, z1 - .03, d - (lod ? -.002 : .025)) }
  if (sl > .05) for (const [p, q] of [[s0, x0], [x1, s1]]) { ring(O, F, p, q, z0, zt, fw, fw, .3, fw, d, lod ? 0 : .03); G.open(p, z0 + .25, q - p, zt - z0 - .25); G.pane(F, p + fw * .6, q - fw * .6, z0 + .27, zt - .03, d - (lod ? -.002 : .025)) }
  const lw = (x1 - x0) / leaves, dd = d - (lod ? 0 : .012)
  for (let i = 0; i < leaves; i++) {
    const p = x0 + lw * i + (lod ? 0 : .004), q = x0 + lw * (i + 1) - (lod ? 0 : .004), y0 = z0 + (lod ? 0 : .02), y1 = zt - (lod ? 0 : .004); fl()
    if (kind === 2) { const f = .09; ring(O, F, p, q, y0, y1, f, f, .22, f, dd, lod ? 0 : .02); G.open(p, y0, q - p, y1 - y0); G.pane(F, p + f * .7, q - f * .7, y0 + .2, y1 - f * .7, dd - (lod ? -.002 : .018)); if (!lod) { O.m = 26; O.r = O.g = O.b = 200; O.box(F, p + .12, q - .12, y0 + 1.0, y0 + 1.03, dd + .03, dd + .055, 31); O.box(F, p + .13, p + .16, y0 + 1.0, y0 + 1.03, dd, dd + .04, 30); O.box(F, q - .16, q - .13, y0 + 1.0, y0 + 1.03, dd, dd + .04, 30) } continue }
    if (lod) { O.quad(F, p, q, y0, y1, dd); if (kind === 1) { G.open(p, y0 + 1.1, q - p, y1 - y0 - 1.1); G.pane(F, p + .14, q - .14, y0 + 1.15, y1 - .14, dd + .004) } continue }
    const st = .115, yl = y0 + .95, half = kind === 1
    if (kind === 3) { O.quad(F, p, q, y0, y1, dd); knob(O, F, i % 2 ? p + .07 : q - .07, y0 + .98, dd); continue }
    ring(O, F, p, q, y0, y1, st, st, .22, st, dd, .012); O.quad(F, p + st, q - st, yl - .07, yl + .07, dd); const m = (p + q) / 2
    const pan = (a0: number, a1: number, b0: number, b1: number) => { O.quad(F, a0, a1, b0, b1, dd - .012); O.box(F, a0 + .045, a1 - .045, b0 + .045, b1 - .045, dd - .012, dd - .003, 31) }
    O.quad(F, m - .05, m + .05, y0 + .22, yl - .07, dd); O.cheek(F, m - .05, dd - .012, dd, y0 + .22, yl - .07, false); O.cheek(F, m + .05, dd - .012, dd, y0 + .22, yl - .07, true); pan(p + st, m - .05, y0 + .22, yl - .07); pan(m + .05, q - st, y0 + .22, yl - .07)
    if (half) { G.open(p + st, yl + .07, q - p - 2 * st, y1 - st - yl - .07); G.pane(F, p + st - .01, q - st + .01, yl + .06, y1 - st + .01, dd - .014) }
    else { O.quad(F, m - .05, m + .05, yl + .07, y1 - st, dd); O.cheek(F, m - .05, dd - .012, dd, yl + .07, y1 - st, false); O.cheek(F, m + .05, dd - .012, dd, yl + .07, y1 - st, true); const y2 = y1 - st - .42; O.quad(F, p + st, q - st, y2 - .05, y2 + .05, dd + .0005); pan(p + st, m - .05, yl + .07, y2 - .05); pan(m + .05, q - st, yl + .07, y2 - .05); if (rnd() < .5) { G.open(p + st, y2, q - p - 2 * st, .37); G.pane(F, p + st + .03, m - .08, y2 + .08, y1 - st - .03, dd - .002); G.pane(F, m + .08, q - st - .03, y2 + .08, y1 - st - .03, dd - .002) } else { pan(p + st, m - .05, y2 + .05, y1 - st); pan(m + .05, q - st, y2 + .05, y1 - st) } }
    knob(O, F, leaves > 1 && i ? p + .06 : q - .06, y0 + .98, dd)
  }
  if (a[6] && !lod) surround(O, b, F, s0 - c, s1 + c, z0, z1 + c, a[6])
  if (a[7]) hood(O, b, F, s0, s1, z1 + c + .12, a[7], lod)
}
function knob(O: Geo, F: Fr, s: number, z: number, d: number): void { O.m = 43; O.r = O.g = O.b = 255; O.w = .2; O.box(F, s - .025, s + .025, z - .09, z + .09, d, d + .006, 31); O.box(F, s - .022, s + .022, z - .022, z + .022, d + .006, d + .06, 31) }

/** 1 pilasters and entablature, 2 the same with a pediment, 3 broad stone frame */
function surround(O: Geo, b: Building, F: Fr, a: number, e: number, z0: number, z1: number, k: number): void {
  const w = k === 3 ? .34 : .2, p = k === 3 ? .1 : .07, h = .42; role(O, b, k === 3 ? R.stone : R.trim)
  for (const [x, y] of [[a - w, a], [e, e + w]]) { O.box(F, x, y, z0, z1, 0, p, 15); O.box(F, x - .02, y + .02, z0, z0 + .22, 0, p + .025, 15); O.box(F, x - .02, y + .02, z1 - .12, z1, 0, p + .025, 31) }
  O.box(F, a - w - .02, e + w + .02, z1, z1 + h, 0, p + .01, 31); const n = [F.nu, F.nv], A = a - w - .02, E = e + w + .02
  sweep(O, F.u(A, 0), F.v(A, 0), F.u(E, 0), F.v(E, 0), z1 + h, z1 + h, [n[0] - F.tu, n[1] - F.tv], [n[0] + F.tu, n[1] + F.tv], n[0], n[1], [p + .01, 0, p + .05, .03, p + .06, .07, p + .13, .1, p + .13, .15, 0, .17], 3)
  if (k === 2) { const m = (A + E) / 2, y = z1 + h + .15, r = (E - A) * .24; O.poly(F, [A, y, E, y, m, y + r], p); for (const q of [[A - .13, y, m, y + r + .05], [m, y + r + .05, E + .13, y]]) { const f = (s: number, d: number, z: number) => [F.u(s, d), F.v(s, d), z]; O.four(f(q[0], 0, q[1]), f(q[0], p + .14, q[1]), f(q[2], p + .14, q[3]), f(q[2], 0, q[3])); O.four(f(q[0], p + .14, q[1] - .09), f(q[2], p + .14, q[3] - .09), f(q[2], p + .14, q[3]), f(q[0], p + .14, q[1])); O.four(f(q[0], p + .14, q[1] - .09), f(q[0], p, q[1] - .09), f(q[2], p, q[3] - .09), f(q[2], p + .14, q[3] - .09)) } }
}
/** 1 little gable on brackets, 2 flat canopy, 3 shed on brackets */
function hood(O: Geo, b: Building, F: Fr, s0: number, s1: number, z: number, k: number, lod: number): void {
  const a = s0 - .3, e = s1 + .3, D = k === 2 ? 1.3 : .95, f = (s: number, d: number, y: number) => [F.u(s, d), F.v(s, d), y], m = (a + e) / 2, r = (e - a) * .3
  if (k === 2) { role(O, b, R.metal); O.box(F, a, e, z, z + .16, 0, D, 31); return }
  role(O, b, R.roof2)
  if (k === 1) { O.four(f(a - .1, 0, z), f(a - .1, D, z), f(m, D, z + r), f(m, 0, z + r)); O.four(f(e + .1, D, z), f(e + .1, 0, z), f(m, 0, z + r), f(m, D, z + r)); role(O, b, R.trim); O.poly(F, [a, z - .02, e, z - .02, m, z + r - .06], D - .04); O.level(F, a, e, 0, D, z - .02, false); for (const [p, q] of [[[a - .1, z - .12], [m, z + r - .12]], [[m, z + r - .12], [e + .1, z - .12]]]) O.four(f(p[0], D + .002, p[1]), f(q[0], D + .002, q[1]), f(q[0], D + .002, q[1] + .12), f(p[0], D + .002, p[1] + .12)) }
  else { O.four(f(a, D, z), f(e, D, z), f(e, 0, z + .4), f(a, 0, z + .4)); role(O, b, R.trim); O.box(F, a, e, z - .12, z, D - .05, D + .002, 31); O.level(F, a, e, 0, D, z - .02, false); O.poly(F.side(a, D, false), [0, z, D, z, D, z + .4].map((v, i) => i & 1 ? v : v), 0) }
  role(O, b, R.trim); if (!lod) for (const x of [a + .06, e - .14]) { O.box(F, x, x + .08, z - .75, z - .02, 0, .07, 31); O.box(F, x, x + .08, z - .12, z - .03, .07, D - .1, 31); O.four(f(x + .08, .07, z - .7), f(x + .08, D - .2, z - .12), f(x, D - .2, z - .12), f(x, .07, z - .7)); O.four(f(x, .07, z - .62), f(x, D - .3, z - .12), f(x, D - .2, z - .12), f(x, .07, z - .7)); O.four(f(x + .08, .07, z - .7), f(x + .08, .07, z - .62), f(x + .08, D - .3, z - .12), f(x + .08, D - .2, z - .12)) }
}

function garage(O: Geo, G: Glass, b: Building, w: WallX, F: Fr, s0: number, s1: number, z0: number, z1: number, kind: number, c: number, D: number, lod: number, rnd: () => number): void {
  role(O, b, R.trim); if (c > .03 && lod < 2) { O.box(F, s0 - c, s0, z0, z1, 0, .025, FRONT | LEFT); O.box(F, s1, s1 + c, z0, z1, 0, .025, FRONT | RIGHT); O.box(F, s0 - c, s1 + c, z1, z1 + c, 0, .025, FRONT | LEFT | RIGHT | TOP | BOTTOM) }
  const d = lod ? .01 : -D; if (!lod) { O.cheek(F, s0, -D, 0, z0, z1, true); O.cheek(F, s1, -D, 0, z0, z1, false); O.level(F, s0, s1, -D, 0, z1, false) }
  role(O, b, R.door); if (lod) { O.quad(F, s0, s1, z0, z1, d); return }
  O.quad(F, s0, s1, z0, z1, d - .02, .5, O.w); const n = kind === 5 ? 2 : 4, h = (z1 - z0) / n, m = Math.max(2, Math.round((s1 - s0) / .62)), glass = rnd() < .45
  for (let i = 0; i < n; i++) {
    const y0 = z0 + h * i + .006, y1 = z0 + h * (i + 1) - .006; O.box(F, s0 + .004, s1 - .004, y0, y1, d - .02, d, FRONT | TOP | BOTTOM)
    for (let k = 0; k < m; k++) { const a = s0 + (s1 - s0) * k / m + .07, e = s0 + (s1 - s0) * (k + 1) / m - .07; if (glass && i === n - 1) { G.open(a, y0 + .1, e - a, y1 - y0 - .2); G.seed = .3; G.pane(F, a, e, y0 + .1, y1 - .1, d + .004) } else O.box(F, a, e, y0 + .09, y1 - .09, d, d + .008, 31) }
  }
}

/** ground floor shop: [bulkhead cm, bays, door bay or -1, door recess cm, transom cm, lit %] */
export function shop(O: Geo, G: Glass, b: Building, w: WallX, s0: number, s1: number, z0: number, z1: number, a: number[], lod: number, rnd: () => number): void {
  const F = w.F, D = .12, hb = a[0] / 100, n = Math.max(1, a[1]), k = a[2], rc = a[3] / 100, tr = a[4] / 100, L = s1 - s0, f = .055, u = L / n, zt = tr ? z1 - tr : z1; G.lit = a[5] / 100; G.frost = 0; G.nx = G.ny = 1; G.bar = G.frame = 0; const seed = rnd(); G.seed = seed; G.blind = 0
  if (lod === 2) { G.nx = n; G.ny = 1; G.bar = .06; G.frame = .06; const c = b.mats[R.metal]; G.fr = c.r; G.fg = c.g; G.fb = c.b; G.open(s0, z0, L, z1 - z0); G.pane(F, s0, s1, z0 + hb * .5, z1, .02); G.bar = G.frame = 0; return }
  role(O, b, w.role); O.du = w.uo; O.cheek(F, s0, -D - .04, 0, z0, z1, true); O.cheek(F, s1, -D - .04, 0, z0, z1, false); O.level(F, s0, s1, -D - .04, 0, z1, false); O.du = 0
  const pane = (E: Fr, p: number, q: number, y0: number, y1: number, d: number) => { role(O, b, R.metal); ring(O, E, p, q, y0, y1, f, f, f, f, d, lod ? 0 : .05); G.pane(E, p + f * .8, q - f * .8, y0 + f * .8, y1 - f * .8, d - (lod ? .004 : .035)) }
  G.open(s0, z0, L, z1 - z0)
  for (let i = 0; i < n; i++) {
    const p = s0 + u * i, q = p + u
    if (i === k) {
      const dw = Math.min(u - .1, 1.0), m = (p + q) / 2, q0 = m - dw / 2, q1 = m + dw / 2, y = Math.min(zt, z0 + 2.2)
      if (rc > .2 && !lod) { const e0 = -D - rc; role(O, b, R.stone, .9); O.level(F, p, q, e0, 0, z0 + .01, true); role(O, b, R.soffit); O.level(F, p, q, e0, -D, zt, false); pane(new Fr(F.u(p, -D), F.v(p, -D), -F.nu * 1, -F.nv * 1), 0, rc, z0 + hb, zt, 0); const Q = new Fr(F.u(q, e0), F.v(q, e0), F.nu, F.nv); pane(Q, 0, rc, z0 + hb, zt, 0); role(O, b, R.door); O.quad(new Fr(F.u(p, -D), F.v(p, -D), -F.nu, -F.nv), 0, rc, z0, z0 + hb, 0); O.quad(Q, 0, rc, z0, z0 + hb, 0); gdoor(O, G, b, F, q0, q1, z0, y, e0); if (q0 - p > .12) { pane(F, p, q0, z0, zt, e0); pane(F, q1, q, z0, zt, e0) } if (zt - y > .15) pane(F, q0, q1, y, zt, e0) }
      else { gdoor(O, G, b, F, q0, q1, z0, y, -D); if (q0 - p > .12) { pane(F, p, q0, z0, zt, -D); pane(F, q1, q, z0, zt, -D) } if (zt - y > .15) pane(F, q0, q1, y, zt, -D) }
    } else { if (hb > .05) { role(O, b, R.door); O.quad(F, p, q, z0, z0 + hb, -D + .01); if (!lod) { O.level(F, p, q, -D - .03, -D + .01, z0 + hb, true); O.box(F, p + .1, q - .1, z0 + .1, z0 + hb - .08, -D + .01, -D + .022, 31) } } pane(F, p, q, z0 + hb, zt, -D) }
    if (tr) pane(F, p, q, zt, z1, -D)
  }
}
function gdoor(O: Geo, G: Glass, b: Building, F: Fr, s0: number, s1: number, z0: number, z1: number, d: number): void { role(O, b, R.metal); ring(O, F, s0, s1, z0, z1, .08, .08, .2, .1, d, .03); G.pane(F, s0 + .06, s1 - .06, z0 + .18, z1 - .08, d - .02); O.m = 26; O.r = O.g = O.b = 210; O.box(F, s1 - .16, s1 - .13, z0 + .85, z0 + 1.35, d + .03, d + .055, 31) }
