// The electric scooter as a thing that moves: motor, brakes, steering, lean. The body (walker.ts) still does all touching of the world, with small wheels instead of legs.
import type { Space } from './space'
import type { Walker } from './walker'
import { clamp, DEG, ease, lerp, ramp, wrap } from './rig'

const FAST = 38 / 3.6, FASTER = 60 / 3.6, BASE = 1.02, HALF = BASE / 2, REACH = 0.66, G = 9.81
/** The most it leans: a small-wheeled scooter is steered and hardly laid down. */
const LEAN = 14 * DEG
export class Ride {
  on = false
  /** Speed (backwards below zero), heading, turn of the bar, lean and pitch in radians, metres rolled, push on the rider (m/s2). */
  v = 0; yaw = 0; steer = 0; roll = 0; pitch = 0; dist = 0; push = 0; y = 0
  /** Sideways push of a rider who goes round somebody, m/s: it shows as lean. */ sway = 0
  private bite = 0
  /** Turn per second. */
  rate = 0
  private front = 0; private rear = 0; private bumpT = 0
  constructor(private s: Space) {}
  /** Would a wheel stand in a wall, a post or a step? The body is a circle, the scooter is longer than that. end: 1 ahead, -1 behind. */
  private stands(b: Walker, yaw: number, end: number, more = 0): boolean {
    const s = Math.sin(yaw) * end, c = -Math.cos(yaw) * end, x = b.x + s * (REACH + more), z = b.z + c * (REACH + more), m = this.s.ground.map
    if (m.ready) { const up = m.height(x, z) - b.y; if ((up > 0.165 && up < 1.35 && this.edge(b.x, b.z, s, c, REACH + more)) || (m.flags(x, z) & 1 && up < 0.9)) return true
      if (b.grounded && up < -0.2 && this.edge(b.x, b.z, s, c, REACH + more, -1)) return true }        // nor down into a gap beside a wall, where it would be caught
    this.p.x = x; this.p.z = z; return this.s.solids.resolve(this.p, b.y, 0.06, 1.2, 0.165)
  }
  private p = { x: 0, z: 0 }
  /** Does the ground jump on the way to the wheel (a step), or only rise (a slope)? */
  private edge(x: number, z: number, s: number, c: number, far: number, sign = 1): boolean {
    const m = this.s.ground.map; for (let k = far; k > 0.3; k -= 0.12) if ((m.height(x + s * k, z + c * k) - m.height(x + s * (k - 0.24), z + c * (k - 0.24))) * sign > (sign > 0 ? 0.12 : 0.18)) return true
    return false
  }
  /** Free way for the wheel that goes first, as far as it matters at this speed. */
  private free(b: Walker, end: number, far: number): number { const by = Math.min(0.1, 0.04 + far * 0.04); for (let k = 0; k < far; k += by) if (this.stands(b, this.yaw, end, k)) return Math.max(0, k - by); return Infinity }

  start(b: Walker, yaw: number): void {
    // Beside a wall it stands along the wall, not in it.
    for (let k = 0; k < 24; k++) { const a = yaw + Math.ceil(k / 2) * (k % 2 ? 1 : -1) * 15 * DEG; if (!this.stands(b, a, 1) && !this.stands(b, a, -1)) { yaw = a; break } }
    this.on = true; this.yaw = yaw; this.v = Math.max(0, b.vx * Math.sin(yaw) - b.vz * Math.cos(yaw)); this.steer = this.roll = this.rate = this.push = 0; this.y = this.front = this.rear = b.y; this.pitch = 0; b.climb = 0.14; b.fall = 0.32 }
  stop(b: Walker): void { this.on = false; b.climb = 0.42; b.fall = 1.05 }

  /** gas -1..1, bar -1..1 (right is positive). One fixed step. */
  step(h: number, b: Walker, gas: number, bar: number, fast: boolean): void {
    const soft = b.surface === 'grass' || b.surface === 'dirt', top = (fast ? FASTER : FAST) * (soft ? 0.92 : 1) * clamp(1 - 1.6 * Math.max(0, this.pitch), 0.45, 1), was = this.v
    let a = 0; this.bite = gas < 0 && this.v > 0.05 ? Math.min(1, this.bite + h / 0.18) : 0
    if (b.grounded) {
      if (gas > 0) a = this.v < top ? (this.v < 0 ? 5 : 7.6 * gas * (1 - (this.v / top) ** 2 * 0.86)) : -1.6
      else if (gas < 0) a = this.v > 0.05 ? -9.5 * (0.35 + 0.65 * this.bite) : this.v > -1.3 ? 1.6 * gas : 0
      else a = -Math.sign(this.v) * Math.min(Math.abs(this.v) / h, 0.55 + 0.02 * this.v * this.v + (soft ? 0.7 : 0))
      a -= G * Math.sin(this.pitch) * 0.35 * (Math.abs(this.v) > 0.3 || gas ? 1 : 0)
      if (gas < 0 && was > 0.05 && was + a * h < 0) a = -was / h                            // stands before it rolls back
    }
    this.v += a * h
    // The bar turns less the faster one goes; what limits it is how far a rider can lean.
    const sp = Math.abs(this.v), most = Math.min(38 * DEG, Math.atan((BASE * lerp(4.6, 6.4, ramp(sp, 4, 11))) / Math.max(sp * sp, 0.3))), want = bar * most
    this.steer += (want - this.steer) * ease(h, lerp(0.12, 0.24, ramp(sp, 1, 14))); if (b.grounded) this.rate = (this.v / BASE) * Math.tan(this.steer)
    const to = wrap(this.yaw + this.rate * h); if ((this.stands(b, to, 1) && !this.stands(b, this.yaw, 1)) || (this.stands(b, to, -1) && !this.stands(b, this.yaw, -1))) { this.rate = 0; this.v *= 0.9 } else this.yaw = to
    if (this.v) { const end = Math.sign(this.v), d = this.free(b, end, Math.abs(this.v) * 0.1 + 0.05), shut = d === 0 && this.stands(b, this.yaw, -end); b.climb = shut ? 0.42 : 0.14
      if (shut && end < 0) this.v = Math.max(this.v, -0.9)                               // caught in a hollow with both wheels: it can be pulled out backwards
      else if (d < Infinity) this.v = end * Math.min(Math.abs(this.v), d / 0.09) }   // rolls up to a step and stands there, also with the key held
    this.roll += (LEAN * Math.tanh((Math.atan((this.v * this.rate) / G) * 0.6 + this.sway * 0.05) / LEAN) - this.roll) * ease(h, 0.14)
    const s = Math.sin(this.yaw), c = -Math.cos(this.yaw), x = b.x, z = b.z; b.vx = s * this.v; b.vz = c * this.v; b.glide(h)
    // Slid along something until a wheel is in it: back out, away from that wheel.
    if (b.grounded) { const F = this.stands(b, this.yaw, 1, -0.05), R = this.stands(b, this.yaw, -1, -0.05); if (F !== R) { const k = (F ? -1 : 1) * 1.6 * h; b.shove(s * k, c * k) } }
    // A wall, a step or a person takes speed away; it does not throw the rider.
    const went = ((b.x - x) * s + (b.z - z) * c) / h; if (sp > 0.05 && Math.abs(went) < sp * 0.9) this.v += (went - this.v) * ease(h, 0.05)
    this.dist += went * h; this.push += ((this.v - was) / h - this.push) * ease(h, 0.1)
    // Both wheels on what is there; tyres swallow the small stuff.
    const f = (k: number) => { const y = this.s.floor(b.x + s * k, b.z + c * k, b.y + 0.42); return y - b.y > 0.4 ? b.y : y }, e = ease(h, 0.02 / (1 + sp / 4))
    if (b.grounded) { const F = f(HALF), R = f(-HALF); this.front += (clamp(F, b.y - 0.36, b.y + 0.4) - this.front) * e; this.rear += (clamp(R, b.y - 0.36, b.y + 0.4) - this.rear) * e } else { this.front = b.y + (this.front - this.rear) * 0.5 * (1 - 2 * h); this.rear = 2 * b.y - this.front }
    this.pitch += (Math.atan((this.front - this.rear) / BASE) - this.pitch) * ease(h, 0.05 / (1 + sp / 6))
    this.bumpT += sp * h; const bump = soft && b.grounded ? 0.003 * ramp(sp, 0.5, 5) * (Math.sin(this.bumpT * 9.1) + 0.7 * Math.sin(this.bumpT * 14.7 + 1.3)) : 0; this.y = (this.front + this.rear) / 2 + bump
  }
}
