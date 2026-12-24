// Flights: the planner for "take me there" and the curve through hand-set keys for tours.
import type { PathSample, PathTrack } from '../../ui/host'
import type { Space } from './space'
import { aim, clamp, forward, lerp, ramp, smoother, wrap, type Rig } from './rig'

export interface Flight { duration: number; at(t: number): Rig & { hour?: number } }
export interface Key { t: number; p: [number, number, number]; l: [number, number, number]; fov?: number; hour?: number }

/** Campus samples (east, north, up, look-at point) to a rig. */
export function fromTrack(track: PathTrack): Flight {
  let yaw = 0; return { duration: track.duration, at(t) { const s = track.sample(clamp(t, 0, track.duration)), a = aim(s.le - s.e, s.lz - s.z, -(s.ln - s.n), yaw); yaw = a.yaw; return { x: s.e, y: s.z, z: -s.n, yaw: a.yaw, pitch: a.pitch, fov: s.fov, hour: s.hour } } }
}

/** A curve through keys with steady speed and acceleration (natural cubic spline in time). At rest at both ends unless `moving`. */
export function trackFromKeys(keys: Key[], o: { moving?: boolean } = {}): PathTrack {
  const k = [...keys].sort((a, b) => a.t - b.t), t = k.map(q => q.t - k[0].t), n = k.length, get = (f: (q: Key) => number) => spline(t, k.map(f), !o.moving)
  const c = [get(q => q.p[0]), get(q => q.p[1]), get(q => q.p[2]), get(q => q.l[0]), get(q => q.l[1]), get(q => q.l[2]), get(q => q.fov ?? 50)], hrs = k.every(q => q.hour !== undefined) ? get(q => q.hour!) : null
  return { duration: t[n - 1], sample: s => { const v = c.map(f => f(s)); const r: PathSample = { e: v[0], n: v[1], z: v[2], le: v[3], ln: v[4], lz: v[5], fov: v[6] }; if (hrs) r.hour = hrs(s); return r } }
}

/** Cubic spline with continuous acceleration. `rest`: no speed at the ends, otherwise no curvature there. */
export function spline(t: number[], y: number[], rest: boolean): (s: number) => number {
  const n = t.length; if (n === 1) return () => y[0]
  const a = new Float64Array(n), b = new Float64Array(n), c = new Float64Array(n), d = new Float64Array(n), h = (i: number) => Math.max(1e-6, t[i + 1] - t[i])
  if (rest) { b[0] = 1; d[0] = 0; b[n - 1] = 1; d[n - 1] = 0 } else { b[0] = 2; c[0] = 1; d[0] = (3 * (y[1] - y[0])) / h(0); a[n - 1] = 1; b[n - 1] = 2; d[n - 1] = (3 * (y[n - 1] - y[n - 2])) / h(n - 2) }
  for (let i = 1; i < n - 1; i++) { const p = h(i - 1), q = h(i); a[i] = 1 / p; b[i] = 2 * (1 / p + 1 / q); c[i] = 1 / q; d[i] = 3 * ((y[i] - y[i - 1]) / (p * p) + (y[i + 1] - y[i]) / (q * q)) }
  for (let i = 1; i < n; i++) { const m = a[i] / b[i - 1]; b[i] -= m * c[i - 1]; d[i] -= m * d[i - 1] }
  const v = new Float64Array(n); v[n - 1] = d[n - 1] / b[n - 1]; for (let i = n - 2; i >= 0; i--) v[i] = (d[i] - c[i] * v[i + 1]) / b[i]
  return s => { s = clamp(s, t[0], t[n - 1]); let i = 0; while (i < n - 2 && s > t[i + 1]) i++; const w = h(i), u = (s - t[i]) / w, u2 = u * u, u3 = u2 * u; return y[i] * (2 * u3 - 3 * u2 + 1) + v[i] * w * (u3 - 2 * u2 + u) + y[i + 1] * (3 * u2 - 2 * u3) + v[i + 1] * w * (u3 - u2) }
}

/** Rounds a row of values without moving its ends: a few passes of a small binomial filter. */
function round(v: Float64Array, passes: number): void { const n = v.length - 1; for (let k = 0; k < passes; k++) { let p = v[0]; for (let i = 1; i < n; i++) { const q = v[i]; v[i] = (p + 2 * q + v[i + 1]) / 4; p = q } } }
/** Reads a row at a fraction of its length, with smooth speed between the samples (uniform cubic B-spline of slightly rounded values). */
function read(v: Float64Array, u: number): number {
  const n = v.length - 1, f = clamp(u, 0, 1) * n, i = Math.min(n - 1, f | 0), t = f - i, a = i > 0 ? v[i - 1] : 2 * v[0] - v[1], b = v[i], c = v[i + 1], d = i + 2 <= n ? v[i + 2] : 2 * v[n] - v[n - 1], t2 = t * t, t3 = t2 * t
  return (a * (1 - 3 * t + 3 * t2 - t3) + b * (4 - 6 * t2 + 3 * t3) + c * (1 + 3 * t + 3 * t2 - 3 * t3) + d * t3) / 6
}

/**
 * An eased flight from a to b that goes over what stands between. The height profile is a string pulled tight over roofs
 * and crowns, then rounded. The eyes find the destination early and stay on it, so the visitor always sees where they are going.
 */
export function plan(space: Space, a: Rig, b: Rig, seconds?: number): Flight {
  const dx = b.x - a.x, dz = b.z - a.z, flat = Math.hypot(dx, dz), N = 128, need = new Float64Array(N + 1), want = new Float64Array(N + 1), y = new Float64Array(N + 1), margin = clamp(4 + flat * 0.012, 4, 16)
  for (let i = 0; i <= N; i++) {
    const s = i / N, x = a.x + dx * s, z = a.z + dz * s, from = Math.min(s, 1 - s) * flat
    // Free at both ends, where people may stand under a tree or beside a wall; full clearance after some metres.
    const c = Math.max(space.crest(x, z), space.crest(x + 3, z + 3), space.crest(x - 3, z - 3), space.crest(x + 3, z - 3), space.crest(x - 3, z + 3)) + margin
    want[i] = i === 0 ? a.y : i === N ? b.y : from < 2 ? -1e4 : lerp(Math.min(c, lerp(a.y, b.y, s)), c, ramp(from, 2, 15))
    // Long ways are flown higher, so that the visitor sees where they are going.
    if (i && i < N) want[i] = Math.max(want[i], lerp(a.y, b.y, s) + clamp(flat * 0.11, 0, 130) * 4 * s * (1 - s) * ramp(flat, 60, 400))
  }
  need.set(want)
  for (let turn = 0; turn < 5; turn++) {
    const hull: number[] = []                                                          // tight string: upper hull of the needed heights
    for (let i = 0; i <= N; i++) { if (need[i] < -9e3) continue; while (hull.length > 1) { const p = hull[hull.length - 2], q = hull[hull.length - 1]; if ((need[q] - need[p]) * (i - p) <= (need[i] - need[p]) * (q - p)) hull.pop(); else break } hull.push(i) }
    for (let k = 0; k < hull.length - 1; k++) for (let i = hull[k]; i <= hull[k + 1]; i++) y[i] = lerp(need[hull[k]], need[hull[k + 1]], (i - hull[k]) / (hull[k + 1] - hull[k]))
    round(y, 40); let short = 0; for (let i = 1; i < N; i++) { const d = want[i] - margin * 0.55 - y[i]; if (d > 0 && want[i] > -9e3) { need[i] += d * 1.6 + 0.3; short = Math.max(short, d) } } if (short < 0.2) break
  }
  const len = new Float64Array(N + 1); for (let i = 1; i <= N; i++) len[i] = len[i - 1] + Math.hypot(flat / N, y[i] - y[i - 1]); const L = len[N]
  const along = (u: number) => { const g = u * L; let i = 0, j = N; while (j - i > 1) { const m = (i + j) >> 1; if (len[m] <= g) i = m; else j = m } return (i + (g - len[i]) / Math.max(1e-9, len[j] - len[i])) / N }
  // Sampled in time: place along the curve, and the direction of the eyes.
  const M = 160, X = new Float64Array(M + 1), Yt = new Float64Array(M + 1), Z = new Float64Array(M + 1), yaw = new Float64Array(M + 1), pitch = new Float64Array(M + 1), f = { x: 0, y: 0, z: 0 }; forward(b, f)
  // Short hops: turn straight from the first look to the last. Long ways: find the destination, stay on it, arrive in the last look.
  const D = clamp(flat * 0.2, 12, 90), lx = b.x + f.x * D, ly = b.y + f.y * D, lz = b.z + f.z * D, near = wrap(b.yaw - a.yaw); let last = 0, W = ramp(flat, 90, 260)
  for (let i = 0; i <= M; i++) {
    const u = i / M, s = L > 1e-3 ? along(smoother(u)) : 0, q = Math.min(N - 1, (s * N) | 0); X[i] = a.x + dx * s; Z[i] = a.z + dz * s; Yt[i] = lerp(y[q], y[q + 1], s * N - q)
    const g = aim(lx - X[i], ly - Yt[i], lz - Z[i], b.yaw), e = smoother(u / 0.62); last = i ? last + wrap(g.yaw - a.yaw - last) : wrap(g.yaw - a.yaw); yaw[i] = last * e
    pitch[i] = lerp(lerp(a.pitch, b.pitch, smoother(u)), lerp(lerp(a.pitch, clamp(g.pitch, -0.75, 0.5), e), b.pitch, smoother((u - 0.55) / 0.45)), W)
  }
  // The last look is exactly the wanted one, whichever way round the eyes came.
  const over = near - yaw[M], fix = over - Math.round(over / (2 * Math.PI)) * 2 * Math.PI, all = yaw[M] + fix
  // Following the destination must not cost a pirouette. If it does, turn the short way and back off with the view in front, as a film crew would.
  let sweep0 = 0; for (let i = 1; i <= M; i++) sweep0 += Math.abs(yaw[i] - yaw[i - 1]); W *= 1 - ramp(Math.max(sweep0, Math.abs(all)) - Math.abs(near), 1, 2.4); if (Math.abs(all - near) > 0.1 && W < 0.6) W = 0
  for (let i = 0; i <= M; i++) { const e = smoother(i / M); yaw[i] = W > 0 ? lerp(all * e, yaw[i] + fix * e, W) : near * e }
  for (const v of [X, Yt, Z]) round(v, 6); round(yaw, 60); round(pitch, 60)
  let spin = 0, sweep = 0; const rate = () => { spin = sweep = 0; for (let i = 1; i <= M; i++) { const w = Math.abs(yaw[i] - yaw[i - 1]) + 0.7 * Math.abs(pitch[i] - pitch[i - 1]); spin = Math.max(spin, w * M); sweep += w } }
  rate(); for (let k = 0; k < 6 && spin > 8; k++) { round(yaw, 160); round(pitch, 160); rate() }      // straight over the target: begin the turn sooner, end it later
  // Long enough that nothing races by and the head never turns faster than about 75 degrees a second.
  const T = seconds ?? clamp(Math.max(0.6 + 0.36 * Math.pow(L, 0.44) + 0.25 * sweep, spin / 1.3), 0.7, 9.5)
  return { duration: T, at(t) { const u = clamp(t / T, 0, 1), e = smoother(u); if (u >= 1) return { ...b, yaw: b.yaw }; if (u <= 0) return { ...a }; return { x: read(X, u), y: read(Yt, u), z: read(Z, u), yaw: a.yaw + read(yaw, u), pitch: read(pitch, u), fov: lerp(a.fov, b.fov, e) } } }
}
