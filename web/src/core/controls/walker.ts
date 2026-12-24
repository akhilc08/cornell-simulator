// A body that walks: feet on whatever the ground functions say, pushed out of solids, eyes carried smoothly above.
// No DOM and no three.js in here, so the same code runs in the app and in thousands of simulated walks (tools/walktest).
import type { Surface } from '../types'
import type { Space } from './space'
import { clamp, ease, lerp, ramp } from './rig'

export const EYE = 1.68, RADIUS = 0.3, TALL = 1.78, STEP = 0.42
/** In the air: speed at take-off for half a metre, gravity on the way up and down (a little more than real, or it feels like floating), how far below an edge the feet may be and still get onto it. */
const LEAP = 3.4, UP_G = 11.5, DOWN_G = 15, EDGE = 0.22
/** Seconds: a press shortly before landing counts, and so does one shortly after walking over an edge. */
const EARLY = 0.15, LATE = 0.11
const STEEP_UP = 0.62, DROP = 1.05          // rise and fall that are still walkable, metres over half a metre

export class Walker {
  x = 0; y = 0; z = 0                       // feet
  vx = 0; vz = 0; vy = 0
  eye = EYE                                 // elevation of the eyes
  surface: Surface = 'grass'
  grounded = true
  bob = { y: 0, x: 0, roll: 0 }
  bobbing = 1                               // 0 turns head motion off
  onStep: (foot: number, speed: number, surface: Surface) => void = () => {}
  /** What legs (or wheels) get over: a step up, a drop down. */
  climb = STEP; fall = DROP
  /** Jump was pressed. */
  jump(): void { this.asked = EARLY }
  private asked = 0; private loose = 0; private leapt = false
  private ev = 0; private slope = 0; private stride = 0; private amp = 0; private dip = 0; private dv = 0; private going = 0; private front = 0; private hx = 0; private hz = -1
  private out = { x: 0, z: 0 }

  constructor(private s: Space) {}

  place(x: number, y: number, z: number): void { this.x = x; this.y = y; this.z = z; this.vx = this.vz = this.vy = this.ev = this.slope = this.amp = this.dip = this.dv = this.going = this.front = this.asked = this.loose = 0; this.leapt = false; this.grounded = true; this.eye = y + EYE; this.bob.x = this.bob.y = this.bob.roll = 0; this.surface = this.s.surface(x, z, y + STEP) }
  /** Walking and running speeds, first and after a while, metres per second. */
  pace = { walk: [1.9, 2.75], run: [4.6, 7.2] }
  /** Rise of the ground along the way. */
  get rise(): number { return this.slope }
  get speed(): number { return Math.hypot(this.vx, this.vz) }

  /** wx, wz: wanted direction, length 0..1. */
  step(dt: number, wx: number, wz: number, run: boolean): void {
    // Legs: quick to start, quicker to stop. A long straight walk gets a little brisker.
    const want = Math.min(1, Math.hypot(wx, wz)); this.going = want > 0.1 ? this.going + dt : Math.max(0, this.going - dt * 4)
    const P = this.pace, top = run ? lerp(P.run[0], P.run[1], ramp(this.going, 0.2, 2.2)) : lerp(P.walk[0], P.walk[1], ramp(this.going, 1.6, 4.5)), l = Math.hypot(wx, wz) || 1
    // Slower uphill, and nobody takes stairs faster than legs can lift or catch: the pace drops as they come up ahead.
    const steep = Math.max(this.front, this.slope), fall = Math.max(-this.front, -this.slope), hill = clamp(Math.min(1 - Math.max(0, this.slope) * 0.5, 2 / (top * Math.max(steep, 0.01)), 2.7 / (top * Math.max(fall, 0.01))), 0.25, 1)
    const tx = (wx / l) * want * top * hill, tz = (wz / l) * want * top * hill, k = ease(dt, !this.grounded ? (want > 0.1 ? 0.4 : 1.2) : want > 0.1 ? (run ? 0.2 : 0.13) : 0.09)
    this.vx += (tx - this.vx) * k; this.vz += (tz - this.vz) * k; if (want < 0.05 && this.speed < 0.02) this.vx = this.vz = 0

    // Take-off. A jump at a run carries a little further.
    this.asked -= dt; this.loose = this.grounded ? 0 : this.loose + dt
    if (this.asked > 0 && !this.leapt && (this.grounded || this.loose < LATE)) { this.asked = 0; this.leapt = true; this.grounded = false; this.vy = LEAP * (1 + 0.05 * ramp(this.speed, 2.5, 5)); this.ev = this.vy }
    const x0 = this.x, z0 = this.z, d = this.speed * dt, n = clamp(Math.ceil(d / 0.09), 1, 24), h = dt / n
    if (d > 1e-5 || !this.grounded) for (let i = 0; i < n; i++) this.advance(h)
    else this.settle()
    const went = Math.hypot(this.x - x0, this.z - z0), v = went / Math.max(dt, 1e-4); this.slip = Math.max(0, this.slip - dt); this.jam = want > 0.1 && v < 0.2 && this.grounded ? this.jam + dt : 0
    // What a wall took away is gone: the body does not keep pushing.
    if (v < this.speed * 0.98) { const c = v / Math.max(this.speed, 1e-3), m = Math.max(c, 0.12); if (went > 1e-5) { const a = (this.x - x0) / went, b = (this.z - z0) / went; this.vx = lerp(this.vx * m, a * v, 0.6); this.vz = lerp(this.vz * m, b * v, 0.6) } else { this.vx *= m; this.vz *= m } }
    this.head(dt, v, run)
  }

  /** One step on wheels, at the speed that is set: no legs in it. */
  glide(h: number): void {
    this.asked -= h; this.loose = this.grounded ? 0 : this.loose + h
    if (this.asked > 0 && !this.leapt && (this.grounded || this.loose < LATE)) { this.asked = 0; this.leapt = true; this.grounded = false; this.vy = LEAP * (0.68 + 0.3 * ramp(this.speed, 4, 15)); this.ev = this.vy }
    const x = this.x, z = this.z; if (this.speed > 1e-4 || !this.grounded) { const n = Math.max(1, Math.ceil(this.speed * h / 0.09)); for (let i = 0; i < n; i++) this.advance(h / n) } else this.settle()
    this.head(h, Math.hypot(this.x - x, this.z - z) / h, false, 0)
  }

  /** Pushed a little by somebody else's elbow: never into a wall, up a step or over an edge. */
  shove(dx: number, dz: number): boolean {
    const x = this.x + dx, z = this.z + dz; if (this.inside(x, z) || this.hit(x, z) > this.hit(this.x, this.z) || (this.grounded && Math.abs(this.ground(x, z) - this.y) > this.climb + 0.02)) return false
    this.x = x; this.z = z; return true
  }

  private ground(x: number, z: number, y = this.y): number { return this.s.floor(x, z, y + this.climb + 0.05) }

  private advance(h: number): void {
    const mx = this.vx * h, mz = this.vz * h; let nx = this.x + mx, nz = this.z + mz
    if (this.grounded && !this.open(nx, nz, mx, mz)) {
      // Along the edge of what cannot be walked: take out the part of the step that goes into it, try both ways round.
      const m = Math.hypot(mx, mz); let ok = false
      for (const a of [0.35, -0.35, 0.8, -0.8, 1.25, -1.25, 1.5, -1.5]) { const c = Math.cos(a), s = Math.sin(a), qx = (mx * c - mz * s) * c, qz = (mx * s + mz * c) * c; if (this.open(this.x + qx, this.z + qz, qx, qz)) { nx = this.x + qx; nz = this.z + qz; ok = m > 0; break } }
      // Head-on against the last hand's breadth of a post or a corner: step round it, if the way is free there. A flat wall stays a wall.
      if (m > 1e-6 && Math.hypot(nx - this.x, nz - this.z) < m * 0.45 || !ok && m > 1e-6) for (const t of [1, -1]) { const px = (-mz / m) * t, pz = (mx / m) * t, q = 0.34; if (!this.hit(this.x + px * q + (mx / m) * 0.2, this.z + pz * q + (mz / m) * 0.2) && this.open(this.x + px * m * 0.6, this.z + pz * m * 0.6, px * m, pz * m)) { nx = this.x + px * m * 0.6; nz = this.z + pz * m * 0.6; ok = true; break } }
      if (!ok) { nx = this.x; nz = this.z }
    }
    const p = this.out; p.x = nx; p.z = nz; this.s.solids.resolve(p, this.y, RADIUS, TALL, this.climb)
    // Pushed far out of something that closed around the body: leave it at a run, not in a jump.
    const ox = p.x - nx, oz = p.z - nz, o = Math.hypot(ox, oz), lim = 0.02 + 9 * h; if (o > lim) { p.x = nx + (ox / o) * lim; p.z = nz + (oz / o) * lim }
    // A push must not end over a drop or in the water either.
    if (this.grounded && o > 1e-4 && !this.open(p.x, p.z, p.x - this.x, p.z - this.z)) { p.x = this.x; p.z = this.z }
    if (!this.grounded && (this.inside(p.x, p.z) || this.hit(p.x, p.z) > this.hit(this.x, this.z))) { p.x = this.x; p.z = this.z; this.vx *= 0.5; this.vz *= 0.5 }      // in the air: against a wall, not into it
    this.x = p.x; this.z = p.z; this.settle(h)
  }

  private settle(h = 0): void {
    const g = this.s.ground.sample(this.x, this.z, this.y + (this.grounded ? this.climb + 0.05 : EDGE)); this.surface = g.surface
    // Below the drawn surface: up onto it, quickly but not in a jump.
    const top = this.s.ground.map.ready ? this.s.ground.map.height(this.x, this.z) - this.y : 0; if (this.grounded && top > STEP && top < 1.35 && !(this.s.ground.map.flags(this.x, this.z) & 7)) { this.y += Math.min(top, 3 * h + 0.002); this.surface = g.surface; return }
    if (this.grounded) { if (this.y - g.y > 0.3) { this.grounded = false; this.vy = 0 } else this.y = g.y }
    if (!this.grounded) { this.vy -= (this.vy > 0 ? UP_G : DOWN_G) * h; this.y += this.vy * h; if (this.y <= g.y && this.vy <= 0) { this.leapt = false; this.vx *= 0.88; this.vz *= 0.88; this.dv -= Math.min(1.1, -this.vy * 0.22); this.y = g.y; this.vy = 0; this.grounded = true; this.onStep(0, 3, this.surface) } }
  }

  /** How much of the body's outline would be in something drawn: a wall, a post, a bench, a surface too high to step on. 0 to 9. */
  private hit(x: number, z: number): number {
    const m = this.s.ground.map; if (!m.ready) return 0; let n = 0; const low = this.grounded ? this.climb + 0.02 : EDGE
    for (let i = 0; i < 9; i++) { const r = i ? 0.24 : 0, a = i * 0.7854, px = x + Math.cos(a) * r, pz = z + Math.sin(a) * r, up = m.height(px, pz) - this.y; if ((up > low && up < 1.35) || (m.flags(px, pz) & 1 && up < 0.9)) n++ }
    return n
  }

  /** Would the middle of the body be inside a wall or a post, where it is not yet? That never happens, whoever pushes. */
  private inside(x: number, z: number): boolean {
    const m = this.s.ground.map; if (!m.ready) return false; const w = (x: number, z: number) => !!(m.flags(x, z) & 1) && m.height(x, z) - this.y < 0.9 && m.height(x, z) - this.y > -0.5
    return w(x, z) && !w(this.x, this.z)
  }

  /** Wedged against something thin, a railing say, that lies between the points of hit(): then every way out looks like a way further in. Who pushes for a moment and has
   *  free ground a step ahead, with nothing in the middle of the way, gets out. Never through the thing itself. */
  private squeeze(mx: number, mz: number): boolean {
    if (this.slip <= 0 && this.jam < 0.3) return false
    const m = this.s.ground.map, l = Math.hypot(mx, mz); if (!m.ready || l < 1e-7) return false; const dx = mx / l, dz = mz / l
    for (let k = 0.04; k < 0.44; k += 0.04) { const x = this.x + dx * k, z = this.z + dz * k, up = m.height(x, z) - this.y; if (m.flags(x, z) & 1 || !(Math.abs(up) <= this.climb)) return false }
    if (this.hit(this.x + dx * 0.44, this.z + dz * 0.44)) return false
    if (this.slip <= 0) this.slip = 0.7; return true
  }
  /** Seconds he has pushed without getting on, and seconds left to get out. */
  private jam = 0; private slip = 0

  /** Can a person take this step? Not up a wall or a cliff, not over a drop, not into the water. */
  private open(x: number, z: number, mx: number, mz: number): boolean {
    if (this.inside(x, z)) return false
    const n = this.hit(x, z); if (n && n > this.hit(this.x, this.z) && !this.squeeze(mx, mz)) return false          // never further in; along and out of a tight spot is always allowed
    const g = this.s.ground.sample(x, z, this.y + this.climb + 0.05), l = Math.hypot(mx, mz) || 1
    if (g.y - this.y > this.climb + 0.02) return false
    if (g.surface === 'water' && this.surface !== 'water') return false
    const a = this.ground(x + (mx / l) * 0.45, z + (mz / l) * 0.45), r = a - this.y
    if (r > (this.climb < STEP ? 0.3 : STEEP_UP)) return false
    if (this.y - g.y > this.fall || (r < -this.fall && this.y - this.ground(x + (mx / l) * 0.9, z + (mz / l) * 0.9) > this.fall * 1.5)) return false
    return true
  }

  /** Eyes: a level line over steps and kerbs, never late on a slope, a small nod with each footfall. */
  private head(dt: number, v: number, run: boolean, nod = 1): void {
    const sp = this.speed; if (sp > 0.15) { this.hx = this.vx / sp; this.hz = this.vz / sp }
    // The line of the ground along the way, from nine points under and around the body. Walls and drops beside the way fade out of it.
    let sum = this.y, w = 1, sd = 0, dd = 0, front = 0; const R = run ? 1.15 : 0.66
    for (let i = 1; i <= 4; i++) for (const s of [1, -1]) {
      const d = (R * i) / 4, g = this.ground(this.x + this.hx * d * s, this.z + this.hz * d * s) - this.y, q = (1 - (0.72 * i) / 4) * (1 - ramp(Math.abs(g) - d * 0.95 - 0.1, 0, 0.35))
      sum += (g + this.y) * q; w += q; sd += g * d * s * q; dd += d * d * q; if (s > 0 && i > 1 && q > 0.05) front = Math.abs(g / d) > Math.abs(front) ? g / d : front
    }
    this.front += (front - this.front) * ease(dt, 0.05); const lie = dd > 0.02 ? sd / dd : 0, slope = lie - clamp(lie, -0.025, 0.025); this.slope += (slope - this.slope) * ease(dt, 0.15)        // less than that is unevenness, not a slope
    const goal = sum / w + EYE, rate = this.slope * v
    if (!this.grounded) { this.eye += this.vy * dt; this.ev = this.vy } else {
      // Critically damped, with the slope fed forward so that stairs do not press the head down.
      const n = Math.max(1, Math.ceil(dt / 0.008)), q = dt / n, W = 9
      for (let i = 0; i < n; i++) { this.ev += (W * W * (goal - this.eye) + 2 * W * (rate - this.ev)) * q; this.eye += this.ev * q }
      if (v < 0.01 && Math.abs(goal - this.eye) < 3e-4 && Math.abs(this.ev) < 2e-3) { this.eye = goal; this.ev = 0 }
      const lo = this.y + EYE - 0.6, hi = this.y + EYE + 0.6; if (this.eye < lo) { this.eye = lo; this.ev = Math.max(0, this.ev) } else if (this.eye > hi) { this.eye = hi; this.ev = Math.min(0, this.ev) }
    }
    const n = Math.max(1, Math.ceil(dt / 0.008)); for (let i = 0; i < n; i++) { const q = dt / n; this.dv += (-this.dip * 180 - this.dv * 22) * q; this.dip += this.dv * q }
    const pace = v < 0.3 ? 0 : v < 3 ? 1.3 + 0.34 * v : 2.32 + 0.09 * (v - 3), size = !nod || v < 0.3 || !this.grounded ? 0 : run ? 1 : clamp(v / 2.2, 0.3, 1)
    if (Math.abs(this.dip) < 2e-4 && Math.abs(this.dv) < 2e-3) this.dip = this.dv = 0
    this.amp += (size - this.amp) * ease(dt, 0.18); if (!size && this.amp < 0.004) this.amp = 0; const was = this.stride; this.stride += pace * dt
    if (nod && Math.floor(was) !== Math.floor(this.stride) && this.grounded && v > 0.3) this.onStep(Math.floor(this.stride) & 1, v, this.surface)
    const b = this.amp * this.bobbing, fast = ramp(v, 3, 6.5), p = this.stride * Math.PI
    this.bob.y = -Math.cos(p * 2) * lerp(0.0125, 0.026, fast) * b + this.dip * 0.1; this.bob.x = Math.sin(p) * lerp(0.011, 0.016, fast) * b; this.bob.roll = Math.sin(p) * lerp(0.0009, 0.0018, fast) * b
  }
}
