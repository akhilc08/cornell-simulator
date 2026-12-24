// Motion clips and the pose evaluator. Rotations are relative to the rest pose in the person's own axes: +x left, +y up, +z forward.
// Built by art/people/clips.py from Microsoft Rocketbox motions. All men share one skeleton and all women another, so a clip is stored twice.
import type { Assets } from '../../core/types'
import { inflate } from '../terrain/ground-data'

export type Sex = 'm' | 'f'
export interface Clip { name: string; sex: Sex; kind: 'walk' | 'move' | 'stand' | 'sit'; loop: number; frames: number; fps: number; dist: number; /** per foot: ankle start and length, toe start and length, as shares of the cycle */ plant?: number[][]; path?: [number, number][]; root: Float32Array; rot: Int16Array; hands: Float32Array }
export interface Rig { sex: Sex; rest: Float32Array; off: Float32Array; hip: number; thigh: number; shin: number; ankle: number }
export interface ClipSet { bones: string[]; parents: Int16Array; body: number; count: number; rig: Record<Sex, Rig>; get(name: string, sex: Sex): Clip; all: Clip[]; B: Record<string, number> }

export async function loadClips(assets: Assets): Promise<ClipSet> {
  const [m, z] = await Promise.all([assets.json<any>('life/clips.json'), assets.bin('life/clips.bin.z').then(inflate)])
  const nb = m.body as number, N = m.bones.length, half = z.length / 2, map = new Map<string, Clip>(), all: Clip[] = []
  for (const c of m.clips) {
    const F = c.frames, root = new Float32Array(F * 3), rot = new Int16Array(F * nb * 3); let k = c.at
    for (let col = 0; col < 3 + nb * 3; col++) for (let f = 0, v = 0; f < F; f++, k++) {
      const u = z[k] | (z[half + k] << 8); v = (v + ((u >>> 1) ^ -(u & 1))) << 16 >> 16
      if (col < 3) root[f * 3 + col] = v / 10000; else rot[f * nb * 3 + col - 3] = v
    }
    const hands = new Float32Array((N - nb) * 4)
    for (let i = 0; i < c.hands.length / 3; i++) { const x = c.hands[i * 3] / 32767, y = c.hands[i * 3 + 1] / 32767, w = c.hands[i * 3 + 2] / 32767; hands.set([x, y, w, Math.sqrt(Math.max(0, 1 - x * x - y * y - w * w))], i * 4) }
    for (let i = c.hands.length / 3; i < N - nb; i++) hands[i * 4 + 3] = 1
    const o: Clip = { name: c.name, sex: c.sex, kind: c.kind, loop: c.loop, frames: F, fps: c.fps, dist: c.dist ?? 0, plant: c.plant, path: c.path, root, rot, hands }
    map.set(c.sex + c.name, o); all.push(o)
  }
  const B: Record<string, number> = Object.fromEntries(m.bones.map((n: string, i: number) => [n, i])), parents = Int16Array.from(m.parents), rig = {} as Record<Sex, Rig>
  for (const s of ['m', 'f'] as Sex[]) {
    const rest = Float32Array.from(m.rest[s].flat()), off = new Float32Array(rest)
    for (let i = 0; i < N; i++) if (parents[i] >= 0) for (let a = 0; a < 3; a++) off[i * 3 + a] = rest[i * 3 + a] - rest[parents[i] * 3 + a]
    const len = (b: string) => Math.hypot(off[B[b] * 3], off[B[b] * 3 + 1], off[B[b] * 3 + 2])
    rig[s] = { sex: s, rest, off, hip: rest[B.pelvis * 3 + 1], thigh: len('calfL'), shin: len('footL'), ankle: rest[B.footL * 3 + 1] }
  }
  return { bones: m.bones, parents, body: nb, count: N, rig, all, B, get(n, s) { const c = map.get(s + n); if (!c) throw new Error(`no clip ${s} ${n}`); return c } }
}

/** One person's pose: local rotations and pelvis position, then world rotations and joint positions after solve(). */
export class Pose {
  root = new Float32Array(3); q: Float32Array; d: Float32Array; p: Float32Array
  constructor(public set: ClipSet, public rig: Rig) { const n = set.count; this.q = new Float32Array(n * 4); this.d = new Float32Array(n * 4); this.p = new Float32Array(n * 3); for (let i = 0; i < n; i++) this.q[i * 4 + 3] = 1 }
}

/** Writes clip c at frame f (fractional, wraps) into the pose. w < 1 blends over what is there. mask: which bones (bit set per bone), null for all including the pelvis position. */
export function sample(o: Pose, c: Clip, f: number, w = 1, mask: Uint8Array | null = null): void {
  const F = c.frames, nb = o.set.body, q = o.q
  if (c.loop) { f %= F; if (f < 0) f += F } else f = Math.min(Math.max(f, 0), F - 1.001)
  const i = Math.floor(f), j = c.loop ? (i + 1) % F : Math.min(i + 1, F - 1), t = f - i, a = i * nb * 3, b = j * nb * 3, R = c.rot, s = 1 / 32767
  if (!mask) for (let k = 0; k < 3; k++) { const v = c.root[i * 3 + k] * (1 - t) + c.root[j * 3 + k] * t; o.root[k] = w >= 1 ? v : o.root[k] * (1 - w) + v * w }
  for (let k = 0; k < nb; k++) {
    let ww = w; if (mask) { if (!mask[k]) continue; ww = w * mask[k] / 255 }
    const ia = a + k * 3, ib = b + k * 3, ax = R[ia] * s, ay = R[ia + 1] * s, az = R[ia + 2] * s, aw = Math.sqrt(Math.max(0, 1 - ax * ax - ay * ay - az * az)); let bx = R[ib] * s, by = R[ib + 1] * s, bz = R[ib + 2] * s, bw = Math.sqrt(Math.max(0, 1 - bx * bx - by * by - bz * bz))
    if (ax * bx + ay * by + az * bz + aw * bw < 0) { bx = -bx; by = -by; bz = -bz; bw = -bw }
    let x = ax + (bx - ax) * t, y = ay + (by - ay) * t, z = az + (bz - az) * t, v = aw + (bw - aw) * t; const n = k * 4
    if (ww < 1) { const g = q[n] * x + q[n + 1] * y + q[n + 2] * z + q[n + 3] * v < 0 ? -ww : ww; x = q[n] * (1 - ww) + x * g; y = q[n + 1] * (1 - ww) + y * g; z = q[n + 2] * (1 - ww) + z * g; v = q[n + 3] * (1 - ww) + v * g }
    const l = 1 / Math.sqrt(x * x + y * y + z * z + v * v); q[n] = x * l; q[n + 1] = y * l; q[n + 2] = z * l; q[n + 3] = v * l
  }
}
/** Fingers have one constant shape per clip. */
export function hands(o: Pose, c: Clip, side: 0 | 1 | 2 = 2): void { const n = o.set.body; if (side === 2) o.q.set(c.hands, n * 4); else o.q.set(c.hands.subarray(side * 60, side * 60 + 60), (n + side * 15) * 4) }

/** Multiplies a local rotation by a small turn about one of the person's axes (radians). */
export function turn(o: Pose, bone: number, x: number, y: number, z: number): void {
  const n = bone * 4, q = o.q, l = Math.hypot(x, y, z); if (l < 1e-5) return
  const s = Math.sin(l / 2) / l, bx = x * s, by = y * s, bz = z * s, bw = Math.cos(l / 2), ax = q[n], ay = q[n + 1], az = q[n + 2], aw = q[n + 3]
  q[n] = bw * ax + bx * aw + by * az - bz * ay; q[n + 1] = bw * ay - bx * az + by * aw + bz * ax; q[n + 2] = bw * az + bx * ay - by * ax + bz * aw; q[n + 3] = bw * aw - bx * ax - by * ay - bz * az
}

/** Forward kinematics for bones [from, to). */
export function solve(o: Pose, to = o.set.count, from = 0): void {
  const { q, d, p } = o, P = o.set.parents, off = o.rig.off
  for (let k = from; k < to; k++) {
    const a = P[k], n = k * 4, x = q[n], y = q[n + 1], z = q[n + 2], w = q[n + 3]
    if (a < 0) { d[n] = x; d[n + 1] = y; d[n + 2] = z; d[n + 3] = w; p[k * 3] = o.root[0]; p[k * 3 + 1] = o.root[1]; p[k * 3 + 2] = o.root[2]; continue }
    const m = a * 4, ax = d[m], ay = d[m + 1], az = d[m + 2], aw = d[m + 3]
    d[n] = aw * x + ax * w + ay * z - az * y; d[n + 1] = aw * y - ax * z + ay * w + az * x; d[n + 2] = aw * z + ax * y - ay * x + az * w; d[n + 3] = aw * w - ax * x - ay * y - az * z
    const ox = off[k * 3], oy = off[k * 3 + 1], oz = off[k * 3 + 2], tx = 2 * (ay * oz - az * oy), ty = 2 * (az * ox - ax * oz), tz = 2 * (ax * oy - ay * ox)
    p[k * 3] = p[a * 3] + ox + aw * tx + ay * tz - az * ty; p[k * 3 + 1] = p[a * 3 + 1] + oy + aw * ty + az * tx - ax * tz; p[k * 3 + 2] = p[a * 3 + 2] + oz + aw * tz + ax * ty - ay * tx
  }
}

const tmp = new Float32Array(3)
function rot(d: Float32Array, k: number, x: number, y: number, z: number, out: Float32Array): void {
  const n = k * 4, ax = d[n], ay = d[n + 1], az = d[n + 2], aw = d[n + 3], tx = 2 * (ay * z - az * y), ty = 2 * (az * x - ax * z), tz = 2 * (ax * y - ay * x)
  out[0] = x + aw * tx + ay * tz - az * ty; out[1] = y + aw * ty + az * tx - ax * tz; out[2] = z + aw * tz + ax * ty - ay * tx
}
/** d[k] = (axis-angle quaternion x,y,z,w) * d[k] */
function pre(d: Float32Array, k: number, x: number, y: number, z: number, w: number): void {
  const n = k * 4, bx = d[n], by = d[n + 1], bz = d[n + 2], bw = d[n + 3]
  d[n] = w * bx + x * bw + y * bz - z * by; d[n + 1] = w * by - x * bz + y * bw + z * bx; d[n + 2] = w * bz + x * by - y * bx + z * bw; d[n + 3] = w * bw - x * bx - y * by - z * bz
}
/** Two-bone reach: moves the end joint of upper -> lower -> end to the target by bending the middle joint. World rotations only, call after solve(). bend: direction the middle joint points when the limb is straight. */
export function reach(o: Pose, upper: number, lower: number, end: number, tx: number, ty: number, tz: number, bx = 0, by = 0, bz = 1): void {
  const { p, d } = o, off = o.rig.off, hx = p[upper * 3], hy = p[upper * 3 + 1], hz = p[upper * 3 + 2]
  let ax = p[lower * 3] - hx, ay = p[lower * 3 + 1] - hy, az = p[lower * 3 + 2] - hz, cx = p[end * 3] - p[lower * 3], cy = p[end * 3 + 1] - p[lower * 3 + 1], cz = p[end * 3 + 2] - p[lower * 3 + 2]
  const la = Math.hypot(ax, ay, az), lb = Math.hypot(cx, cy, cz); let dx = tx - hx, dy = ty - hy, dz = tz - hz, L = Math.hypot(dx, dy, dz); const max = (la + lb) * 0.9985, min = Math.abs(la - lb) * 1.02 + 0.02
  if (L > max) { dx *= max / L; dy *= max / L; dz *= max / L; L = max } else if (L < min) { const k = min / (L || 1); dx *= k; dy *= k; dz *= k; L = min }
  // plane of the bend: from the present pose, or from the hint when the limb is nearly straight
  let nx = ay * cz - az * cy, ny = az * cx - ax * cz, nz = ax * cy - ay * cx; const nl = Math.hypot(nx, ny, nz) / (la * lb), k0 = Math.min(1, nl / 0.12); let mx = by * az - bz * ay, my = bz * ax - bx * az, mz = bx * ay - by * ax; const ml = Math.hypot(mx, my, mz) || 1
  nx = nx / (la * lb) * k0 + mx / ml * (1 - k0) * 0.2; ny = ny / (la * lb) * k0 + my / ml * (1 - k0) * 0.2; nz = nz / (la * lb) * k0 + mz / ml * (1 - k0) * 0.2; const n1 = Math.hypot(nx, ny, nz) || 1; nx /= n1; ny /= n1; nz /= n1
  const now = Math.acos(Math.min(1, Math.max(-1, (ax * cx + ay * cy + az * cz) / (la * lb)))), want = Math.PI - Math.acos(Math.min(1, Math.max(-1, (la * la + lb * lb - L * L) / (2 * la * lb)))), g = (want - now) / 2, s = Math.sin(g), w = Math.cos(g)
  pre(d, lower, nx * s, ny * s, nz * s, w); rot(d, lower, off[end * 3], off[end * 3 + 1], off[end * 3 + 2], tmp)
  const ex = ax + tmp[0], ey = ay + tmp[1], ez = az + tmp[2], el = Math.hypot(ex, ey, ez)
  // swing the whole limb onto the target line
  let qx = ey * dz - ez * dy, qy = ez * dx - ex * dz, qz = ex * dy - ey * dx, qw = el * L + ex * dx + ey * dy + ez * dz; const ql = Math.hypot(qx, qy, qz, qw) || 1; qx /= ql; qy /= ql; qz /= ql; qw /= ql
  pre(d, upper, qx, qy, qz, qw); pre(d, lower, qx, qy, qz, qw)
  rot(d, upper, off[lower * 3], off[lower * 3 + 1], off[lower * 3 + 2], tmp); p[lower * 3] = hx + tmp[0]; p[lower * 3 + 1] = hy + tmp[1]; p[lower * 3 + 2] = hz + tmp[2]
  rot(d, lower, off[end * 3], off[end * 3 + 1], off[end * 3 + 2], tmp); p[end * 3] = p[lower * 3] + tmp[0]; p[end * 3 + 1] = p[lower * 3 + 1] + tmp[1]; p[end * 3 + 2] = p[lower * 3 + 2] + tmp[2]
}
/** Re-derives everything below a bone whose world rotation was changed by reach(), keeping local rotations of the children. */
export function follow(o: Pose, from: number, to: number): void { solve(o, to, from) }
/** Turns a world rotation directly (used for feet on slopes). */
export function tilt(o: Pose, k: number, x: number, y: number, z: number): void { const l = Math.hypot(x, y, z); if (l < 1e-5) return; const s = Math.sin(l / 2) / l; pre(o.d, k, x * s, y * s, z * s, Math.cos(l / 2)) }

/** Skin matrices of bones [0, n) as three rows of four, at out[at...]. */
export function write(o: Pose, out: Float32Array, at: number, n: number): void {
  const { d, p } = o, r = o.rig.rest
  for (let k = 0, i = 0, j = 0, a = at; k < n; k++, i += 4, j += 3, a += 12) {
    const x = d[i], y = d[i + 1], z = d[i + 2], w = d[i + 3], xx = x * x, yy = y * y, zz = z * z, xy = x * y, xz = x * z, yz = y * z, wx = w * x, wy = w * y, wz = w * z, rx = r[j], ry = r[j + 1], rz = r[j + 2]
    const m0 = 1 - 2 * (yy + zz), m1 = 2 * (xy - wz), m2 = 2 * (xz + wy), m4 = 2 * (xy + wz), m5 = 1 - 2 * (xx + zz), m6 = 2 * (yz - wx), m8 = 2 * (xz - wy), m9 = 2 * (yz + wx), m10 = 1 - 2 * (xx + yy)
    out[a] = m0; out[a + 1] = m1; out[a + 2] = m2; out[a + 3] = p[j] - m0 * rx - m1 * ry - m2 * rz
    out[a + 4] = m4; out[a + 5] = m5; out[a + 6] = m6; out[a + 7] = p[j + 1] - m4 * rx - m5 * ry - m6 * rz
    out[a + 8] = m8; out[a + 9] = m9; out[a + 10] = m10; out[a + 11] = p[j + 2] - m8 * rx - m9 * ry - m10 * rz
  }
}
