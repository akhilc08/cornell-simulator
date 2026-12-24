// Turns the few moments that arrive of somebody into a smooth walk: played back a little late, so that the next moment is there before it is needed, and later still on a bad line.
import type { Say } from './wire'

interface Moment extends Say { T: number }
export interface Now { x: number; y: number; z: number; vx: number; vz: number; v: number; yaw: number; pose: number; wave: boolean }
const wrap = (a: number) => { a %= Math.PI * 2; return a > Math.PI ? a - Math.PI * 2 : a < -Math.PI ? a + Math.PI * 2 : a }
/** Faster than this between two moments is another place, not a way, m/s. */
const LEAP = 24
/** How far ahead of the last news somebody goes on, ms. */
const HOLD = 200

export class Play {
  now: Now = { x: 0, y: 0, z: 0, vx: 0, vz: 0, v: 0, yaw: 0, pose: 0, wave: false }
  /** Counts how often they were suddenly somewhere else. */ jumps = 0
  /** How late they are shown, ms. */ delay = 180
  private m: Moment[] = []; private clock = 0; private lag = Infinity; private late = 0; private step = 100; private got = 0; private started = false; private leapt: Moment | null = null
  /** What is left of a wrong guess about where they were going. It melts away. */ private ex = 0; private ey = 0; private ez = 0

  push(s: Say, now: number): void {
    const m = this.m, l = m[m.length - 1]; let T = s.t
    if (l) {
      let d = (s.t - l.t) & 65535; const gap = now - this.got; if (d > 60000 && gap < 5000) return      // older than what is known, or the same
      d += Math.max(0, Math.round((gap - d) / 65536)) * 65536; if (!d) return; T = l.T + d
      if (d < this.step || (d < 3500 && Math.abs(l.v) > .05 && Math.abs(s.v) > .05)) this.step += (Math.min(d, 2500) - this.step) * (d < this.step ? .34 : .2)
      const far = Math.hypot(s.x - l.x, s.z - l.z)
      // Stood for a while and only now walks off: it began shortly before this moment, not back then.
      if (Math.abs(l.v) < .05 && d > Math.max(500, this.step * 2.2) && far > .02 && far < LEAP * d / 1000) { const T1 = T - Math.min(d * .5, Math.max(120, Math.min(this.step, 1600))); m.push({ ...l, T: T1, t: (s.t - Math.round(T - T1)) & 65535, wave: false, v: 0 }) }
    }
    const lag = now - T; this.lag = Math.min(this.lag, lag); this.late = Math.max(this.late, lag - this.lag); this.got = now
    const e = l && this.clock > l.T ? this.at(this.clock) : null, b = e && { x: e.x, y: e.y, z: e.z }
    m.push({ ...s, T }); if (m.length > 48) m.splice(0, m.length - 48)
    if (b) { const a = this.at(this.clock), dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z; if (Math.hypot(dx, dz) < 6) { this.ex += dx; this.ey += dy; this.ez += dz } }
  }
  get known(): boolean { return this.m.length > 0 }

  /** One frame on. */
  update(now: number, dt: number): Now {
    this.lag += dt * 3; this.late *= Math.exp(-dt / 6)      // clocks drift, and a line gets better again
    const goal = Math.min(2600, Math.max(130, this.step * 1.25 + 25 + this.late * 1.05)); this.delay += (goal - this.delay) * (1 - Math.exp(-dt / (goal > this.delay ? .3 : 1.5)))
    const to = now - this.lag - this.delay, d = to - this.clock; if (!this.started || Math.abs(d) > 3500) { this.clock = to; this.started = true } else this.clock += dt * 1000 * (1 + Math.max(-.35, Math.min(.5, d / 600)))
    // Nothing new of somebody on the move: time waits for them, and is caught up with a quicker step afterwards, not with a leap.
    const l = this.m[this.m.length - 1]; if (l && Math.abs(l.v) > .05 && this.clock > l.T + HOLD && d < 3500) this.clock = l.T + HOLD
    const k = Math.exp(-dt / .16); this.ex *= k; this.ey *= k; this.ez *= k
    const o = this.at(this.clock); o.x += this.ex; o.y += this.ey; o.z += this.ez; while (this.m.length > 3 && this.m[2].T < this.clock) this.m.shift(); return o
  }

  private at(T: number): Now {
    const m = this.m, o = this.now, n = m.length; let i = n - 1; while (i > 0 && m[i].T > T) i--
    const a = m[i], b = m[i + 1]; o.pose = a.pose; o.wave = a.wave
    if (!b || T <= a.T) {      // nothing newer is known: on as before for a moment, then they stand
      o.x = a.x; o.y = a.y; o.z = a.z; o.yaw = a.yaw; o.v = a.v; o.vx = o.vz = 0; const p = m[i - 1]; if (T <= a.T || !p) return o
      const h = a.T - p.T, s = Math.max(0, T - a.T), k = h > 0 && Math.abs(a.v) > .05 && Math.hypot(a.x - p.x, a.z - p.z) / h * 1000 < LEAP ? 1 / h : 0, run = 260 * (1 - Math.exp(-s / 260)), left = Math.exp(-s / 260)
      const vx = (a.x - p.x) * k, vz = (a.z - p.z) * k; o.x += vx * run; o.z += vz * run; o.y += (a.y - p.y) * k * run * (a.pose & 1 ? 0 : 1); o.vx = vx * 1000 * left; o.vz = vz * 1000 * left; o.v = a.v * left; return o
    }
    const h = b.T - a.T, u = (T - a.T) / h, dx = (b.x - a.x) / h, dz = (b.z - a.z) / h
    if (Math.hypot(dx, dz) * 1000 > LEAP) { if (this.leapt !== b) { this.leapt = b; this.jumps++; this.ex = this.ey = this.ez = 0 } o.x = b.x; o.y = b.y; o.z = b.z; o.yaw = b.yaw; o.v = b.v; o.vx = o.vz = 0; o.pose = b.pose; return o }
    // A curve through the moments with the speed they had there; where somebody stops or turns on the spot it does not swing past.
    const p = m[i - 1], q = m[i + 2], tan = (x0: number, x1: number, h0: number, x2: number, h1: number) => { const s0 = (x1 - x0) / h0, s1 = (x2 - x1) / h1; return s0 * s1 <= 0 ? 0 : Math.sign(s0) * Math.min(Math.abs((s0 * h1 + s1 * h0) / (h0 + h1)), 3 * Math.abs(s0), 3 * Math.abs(s1)) }
    const h0 = p ? a.T - p.T : 0, h2 = q ? q.T - b.T : 0, u2 = u * u, u3 = u2 * u
    for (const c of ['x', 'z', 'y'] as const) {
      const s = (b[c] - a[c]) / h, t0 = h0 > 0 ? tan(p![c], a[c], h0, b[c], h) : s, t1 = h2 > 0 ? tan(a[c], b[c], h, q![c], h2) : s
      o[c] = (2 * u3 - 3 * u2 + 1) * a[c] + (u3 - 2 * u2 + u) * h * t0 + (3 * u2 - 2 * u3) * b[c] + (u3 - u2) * h * t1
      if (c !== 'y') { const v = ((6 * u2 - 6 * u) * a[c] / h + (3 * u2 - 4 * u + 1) * t0 + (6 * u - 6 * u2) * b[c] / h + (3 * u2 - 2 * u) * t1) * 1000; if (c === 'x') o.vx = v; else o.vz = v }
    }
    o.yaw = a.yaw + wrap(b.yaw - a.yaw) * u; o.v = a.v + (b.v - a.v) * u; if (b.wave && u > .5) o.wave = true; return o
  }
}
