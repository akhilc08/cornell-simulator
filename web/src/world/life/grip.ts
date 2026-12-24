// Hands that hold a bar. The fist is turned so that the bar runs through it, the wrist goes where that puts it, and the fingers close round the grip. (Before, the wrist was set above the bar and the hand hovered there.)
import type { Vector3 } from 'three'
import { reach, solve, type ClipSet, type Pose } from './clips'

type V = [number, number, number]
const dot = (a: V, b: V) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cross = (a: V, b: V): V => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], sub = (a: V, b: V): V => [a[0] - b[0], a[1] - b[1], a[2] - b[2]]
const unit = (a: V): V => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l] }, off = (a: V, n: V): V => { const d = dot(a, n); return unit([a[0] - n[0] * d, a[1] - n[1] * d, a[2] - n[2] * d]) }
/** How far the hand points down from level (as a slope), where the bar lies in it (metres ahead of the knuckles and under them), and how far the three joints of each finger close, radians. */
const DOWN = .45, AHEAD = .012, UNDER = .027, CURL = [.45, .75, .5]
const fingers = new WeakMap<ClipSet, number[][][]>()

/** One hand on the bar. s: 1 left, -1 right. a: the grip under this hand, b: the grip of the other one, both seen from the person (same units as the pose). Needs the pose as solve() left it, with a fist (hands()); leaves the wrist where it now is in a. */
export function hold(P: Pose, C: ClipSet, s: number, arm: number, fore: number, hand: number, a: Vector3, b: Vector3): void {
  let all = fingers.get(C); if (!all) fingers.set(C, all = ['L', 'R'].map(S => [1, 2, 3, 4].map(n => [0, 1, 2].map(j => C.B[`f${S}${n}${j}`])))); const L = all[s > 0 ? 0 : 1], p = P.p, d = P.d, q = P.q, n = hand * 4
  const at = (i: number): V => [p[i * 3], p[i * 3 + 1], p[i * 3 + 2]], w = at(hand), k: V = [0, 0, 0]; for (const f of L) for (let i = 0; i < 3; i++) k[i] += p[f[0] * 3 + i] / L.length
  // The hand as it is: along the knuckles, along the fingers, and the way the palm looks.
  const A = unit(sub(at(L[0][0]), at(L[3][0]))), F0 = sub(k, w), F = off(F0, A), N = cross(A, F), c: V = [0, 1, 2].map(i => F0[i] + F[i] * AHEAD - s * N[i] * UNDER) as V
  for (const f of L) for (let j = 0; j < 3; j++) {      // each joint bends about the line of the knuckles, seen from the bone before it
    const m = (j ? f[j - 1] : hand) * 4, X = -d[m], Y = -d[m + 1], Z = -d[m + 2], W = d[m + 3], v: V = [-s * A[0], -s * A[1], -s * A[2]], t: V = [2 * (Y * v[2] - Z * v[1]), 2 * (Z * v[0] - X * v[2]), 2 * (X * v[1] - Y * v[0])], h = CURL[j] / 2, S = Math.sin(h)
    const bx = (v[0] + W * t[0] + Y * t[2] - Z * t[1]) * S, by = (v[1] + W * t[1] + Z * t[0] - X * t[2]) * S, bz = (v[2] + W * t[2] + X * t[1] - Y * t[0]) * S, bw = Math.cos(h), o = f[j] * 4, x = q[o], y = q[o + 1], z = q[o + 2], u = q[o + 3]
    q[o] = bw * x + bx * u + by * z - bz * y; q[o + 1] = bw * y - bx * z + by * u + bz * x; q[o + 2] = bw * z + bx * y - by * x + bz * u; q[o + 3] = bw * u - bx * x - by * y - bz * z
  }
  // The hand as it has to be: knuckles along the bar, fingers ahead and a little down.
  const A1 = unit([b.x - a.x, b.y - a.y, b.z - a.z]), F1 = off([0, -DOWN, 1], A1), N1 = cross(A1, F1), M = [0, 1, 2].map(i => [0, 1, 2].map(j => A1[i] * A[j] + F1[i] * F[j] + N1[i] * N[j]) as V), T: number[] = [0, 0, 0, 1], tr = M[0][0] + M[1][1] + M[2][2]
  const X = d[n], Y = d[n + 1], Z = d[n + 2], W = d[n + 3]; a.set(a.x - dot(M[0], c), a.y - dot(M[1], c), a.z - dot(M[2], c)); reach(P, arm, fore, hand, a.x, a.y, a.z, s * .7, -.5, -.6)
  if (tr > 0) { const e = Math.sqrt(tr + 1) * 2; T[0] = (M[2][1] - M[1][2]) / e; T[1] = (M[0][2] - M[2][0]) / e; T[2] = (M[1][0] - M[0][1]) / e; T[3] = e / 4 }
  else { const i = M[0][0] > M[1][1] && M[0][0] > M[2][2] ? 0 : M[1][1] > M[2][2] ? 1 : 2, j = (i + 1) % 3, l = (i + 2) % 3, e = Math.sqrt(1 + M[i][i] - M[j][j] - M[l][l]) * 2; T[3] = (M[l][j] - M[j][l]) / e; T[i] = e / 4; T[j] = (M[j][i] + M[i][j]) / e; T[l] = (M[l][i] + M[i][l]) / e }
  // Turned in the world, then written down as a turn from the forearm, so that whoever works on from here (a waving hand) starts from it.
  const [x, y, z, u] = T, hx = u * X + x * W + y * Z - z * Y, hy = u * Y - x * Z + y * W + z * X, hz = u * Z + x * Y - y * X + z * W, hw = u * W - x * X - y * Y - z * Z, m = C.parents[hand] * 4, fx = -d[m], fy = -d[m + 1], fz = -d[m + 2], fw = d[m + 3]
  q[n] = fw * hx + fx * hw + fy * hz - fz * hy; q[n + 1] = fw * hy - fx * hz + fy * hw + fz * hx; q[n + 2] = fw * hz + fx * hy - fy * hx + fz * hw; q[n + 3] = fw * hw - fx * hx - fy * hy - fz * hz; solve(P, hand + 1, hand)
}
