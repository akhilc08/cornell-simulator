// Walking: mouse look (locked pointer, or drag when there is no lock), WASD and arrows, a thumb stick on touch screens.
import type { Hands, Input, Ptr } from './input'
import type { Space } from './space'
import { clamp, DEG, ease, lerp, ramp, wrap, type Rig } from './rig'
import { Walker } from './walker'
import { Follow } from './follow'
import { hero } from './hero'
import { Ride } from './ride'

/** The body moves in steps of its own, always the same length, and is drawn in between: the same walk at 20, 40 or 120 frames a second. */
const H = 1 / 120
const LOW = -84 * DEG, HIGH = 80 * DEG

export class Walk implements Hands {
  body: Walker; follow: Follow; ride: Ride
  /** Field of view that walking returns to. */
  lens = 62
  /** Thumb stick on touch screens: centre and thumb in CSS pixels, for whoever draws it. */
  stick: { id: number; x: number; y: number; tx: number; ty: number } | null = null
  /** Scrolling back past the normal view means: up and away. */
  onLeave: () => void = () => {}
  private lx = 0; private ly = 0          // look still to be applied, radians
  private wx = 0; private wy = 0
  private turn = 0; private idle = 0; private zq = 0; private back = 0; private hand = false; private fov = 0
  private pinch = 0
  /** The body before its last step, and as drawn now. */
  private was = { x: 0, z: 0, eye: 0, bx: 0, by: 0, roll: 0 }; private left = 0; private fresh = true
  now = { x: 0, z: 0, eye: 0, bx: 0, by: 0, roll: 0 }

  constructor(public rig: Rig, private input: Input, space: Space, private size: () => { w: number; h: number }) { this.body = new Walker(space); this.follow = new Follow(space); this.ride = new Ride(space) }

  /** fromHead: the camera comes from the eyes (after a flight) and now draws back behind the figure. */
  enter(x: number, y: number, z: number, fromHead = false): void { if (this.ride.on) this.ride.stop(this.body); this.body.place(x, y, z); this.follow.reset(this.body, fromHead); this.fresh = true; this.rest(); this.fov = this.rig.fov }
  rest(): void { this.lx = this.ly = this.wx = this.wy = this.turn = this.zq = this.back = 0; this.stick = null; this.hand = false }
  get busy(): boolean { return this.body.speed > 0.05 || this.wide > 0.01 || this.follow.busy || Math.abs(this.lx) + Math.abs(this.ly) > 1e-3 || Math.abs(this.wx) + Math.abs(this.wy) > 1e-3 || Math.abs(this.turn) > 1e-3 || Math.abs(this.zq) > 1e-3 }

  /** On or off the scooter. It comes out of nowhere and goes back there. */
  scooter(): boolean {
    const R = this.ride, b = this.body; if (R.on) { R.stop(b); const k = 0.45; b.vx *= k; b.vz *= k } else if (b.grounded) R.start(b, b.speed > 0.5 ? Math.atan2(b.vx, -b.vz) : this.rig.yaw)
    return R.on
  }
  private wide = 0

  /** Behind the figure or in its head. The figure is no quicker than its legs. */
  setThird(on: boolean): void { this.follow.third = on; this.body.pace = on ? { walk: [1.65, 2.05], run: [3.9, 4.9] } : { walk: [1.9, 2.75], run: [4.6, 7.2] } }

  /** A new normal field of view, at once. */
  setLens(f: number): void { this.lens = f; this.fov = f; this.zq = 0 }

  private px(): number { return (2 * Math.tan((this.rig.fov * DEG) / 2)) / this.size().h }

  down(p: Ptr, all: Ptr[]): void {
    this.wx = this.wy = 0; this.idle = 1; const { w, h } = this.size()
    if (p.touch && !this.stick && p.x < w * 0.42 && p.y > h * 0.45) { this.stick = { id: p.id, x: p.x, y: p.y, tx: p.x, ty: p.y }; return }
    const t = all.filter(q => q.touch && q.id !== this.stick?.id); this.pinch = t.length === 2 ? Math.hypot(t[0].x - t[1].x, t[0].y - t[1].y) : 0; this.hand = true
  }
  move(p: Ptr, all: Ptr[]): void {
    if (this.stick?.id === p.id) { const s = this.stick; s.tx = p.x; s.ty = p.y; const d = Math.hypot(s.tx - s.x, s.ty - s.y); if (d > 76) { s.x += (s.tx - s.x) * (1 - 76 / d); s.y += (s.ty - s.y) * (1 - 76 / d) } return }
    const t = all.filter(q => q.touch && q.id !== this.stick?.id)
    if (t.length === 2) { const d = Math.hypot(t[0].x - t[1].x, t[0].y - t[1].y); if (this.pinch > 0) this.wheel(0, 0, Math.log(d / this.pinch), 0); this.pinch = d; return }
    // The scene follows the hand, a little faster than one to one so that turning round takes one stroke.
    const f = this.px() * (p.touch ? 1.6 : 1.3) / Math.max(0.5, Math.cos(this.rig.pitch)); this.lx -= p.dx * f; this.ly += p.dy * this.px() * (p.touch ? 1.4 : 1.2); this.idle = 0
  }
  up(p: Ptr, all: Ptr[]): void {
    if (this.stick?.id === p.id) { this.stick = null; return }
    this.pinch = 0; if (all.some(q => q.id !== this.stick?.id)) return
    this.hand = false; if (this.idle > 0.06) this.wx = this.wy = 0
  }
  look(dx: number, dy: number): void { this.idle = 0; const s = 0.00205 * (this.rig.fov / 62); this.lx += dx * s; this.ly -= dy * s; this.wx = this.wy = 0 }

  /** Scrolling in looks closer, like raising binoculars. Scrolling back returns to the normal view, and on from there up into the air. */
  wheel(_x: number, _y: number, dz: number, dx: number): void {
    if (dx) { this.lx += dx * 0.0022; return }
    if (this.follow.third) { this.follow.zoom(dz); return }
    this.zq += dz * 0.55; if (dz < 0 && this.rig.fov > this.lens - 1 && this.zq < 0) { this.back -= dz; if (this.back > 0.9) { this.back = 0; this.zq = 0; this.onLeave() } } else if (dz > 0) this.back = 0
  }
  twist(_x: number, _y: number, a: number): void { this.lx -= a }

  /** Round people, not through them. Only his own step is bent or cut: nobody can ever move him, and a step away from somebody is always free. */
  private aside(b: Walker): void {
    const o = hero.others, R = this.ride, w = this.was, NEAR = 0.54; if (R.on) this.weave(b, R, Math.abs(R.v))
    let mx = b.x - w.x, mz = b.z - w.z; const m = Math.hypot(mx, mz); if (m < 1e-6) return; let bent = false
    for (let i = 0; i < o.length; i += 2) {
      let nx = w.x - o[i], nz = w.z - o[i + 1]; const was = Math.hypot(nx, nz), now = Math.hypot(nx + mx, nz + mz); if (now >= NEAR || now >= was || was < 1e-3) continue
      nx /= was; nz /= was; const cut = Math.max(0, -(mx * nx + mz * nz) - Math.max(0, was - NEAR)), along = -mx * nz + mz * nx; if (Math.abs(along) > m * 0.15) this.round = Math.sign(along)
      mx += nx * cut - nz * this.round * cut * 0.8; mz += nz * cut + nx * this.round * cut * 0.8; bent = true
    }
    if (!bent) return
    const x = b.x, z = b.z; b.x = w.x; b.z = w.z; let free = true
    for (let i = 0; i < o.length; i += 2) { const was = Math.hypot(w.x - o[i], w.z - o[i + 1]), now = Math.hypot(w.x + mx - o[i], w.z + mz - o[i + 1]); if (now < NEAR - 0.02 && now < was) free = false }
    if (!free || !b.shove(mx, mz)) { b.vx *= 0.85; b.vz *= 0.85; if (R.on) R.v *= 0.9 }
    if (Math.hypot(b.x - x, b.z - z) > 0.3) { b.x = x; b.z = z }        // cannot be: a step is shorter than that
  }
  private round = 1

  /** On the scooter somebody ahead is seen in time: a curve round them, and the brake if there is no room. */
  private weave(b: Walker, R: Ride, v: number): void {
    const o = hero.others; let lat = 0, stop = false; if (v > 1.5) { const g = Math.sign(R.v), s = Math.sin(R.yaw) * g, c = -Math.cos(R.yaw) * g
      for (let i = 0; i < o.length; i += 2) { const dx = o[i] - b.x, dz = o[i + 1] - b.z, f = dx * s + dz * c, side = -dx * c + dz * s, a = Math.abs(side); if (f < -0.2 || f > v * 0.9 + 1 || a > 0.95) continue
        lat -= (side < 0 ? -1 : 1) * Math.min(4.5, (0.95 - a) / Math.max(f / v, 0.12)); if (a < 0.4 && f < v * 0.3 + 0.9) stop = true }
      lat = clamp(lat, -4.5, 4.5) * g; if (stop && v > 2) R.v -= Math.sign(R.v) * 14 * H }
    R.sway += (lat - R.sway) * ease(H, 0.07); if (Math.abs(R.sway) > 0.02) b.shove(Math.cos(R.yaw) * R.sway * H, Math.sin(R.yaw) * R.sway * H)
  }

  update(dt: number): void {
    const r = this.rig, q = this.input.axes(), k = 1; this.idle += dt; this.back = Math.max(0, this.back - dt * 0.5)
    // Look
    const sx = this.lx * k, sy = this.ly * k; this.lx -= sx; this.ly -= sy; let dy = sx, dp = sy; if (Math.abs(this.lx) + Math.abs(this.ly) < 2e-6) this.lx = this.ly = 0
    if (this.hand && dt > 0) { const e = ease(dt, 0.05); this.wx += (sx / dt - this.wx) * e; this.wy += (sy / dt - this.wy) * e } else { dy += this.wx * dt; dp += this.wy * dt; const e = Math.exp(-dt / 0.2); this.wx *= e; this.wy *= e; if (Math.abs(this.wx) + Math.abs(this.wy) < 2e-3) this.wx = this.wy = 0 }
    this.turn += ((this.ride.on ? 0 : q.turn) * 82 * DEG - this.turn) * ease(dt, q.turn ? 0.14 : 0.09); if (!q.turn && Math.abs(this.turn) < 1e-3) this.turn = 0
    const tilt = (q.y * 45 * DEG) * dt   // Q and E, page keys: look down and up
    r.yaw = wrap(r.yaw + dy + this.turn * dt); const R = this.ride; if (R.on) { r.yaw = wrap(r.yaw + R.rate * dt * 0.8 + wrap(R.yaw - r.yaw) * ease(dt, 0.55) * ramp(this.idle, 0.7, 1.8) * ramp(Math.abs(R.v), 0.4, 2)) }        // the view swings round behind the ride unless the visitor looks somewhere else
    r.pitch = clamp(r.pitch + dp + tilt, LOW, this.follow.third ? 42 * DEG : HIGH)
    // Lens
    if (this.zq) { const s = Math.abs(this.zq) < 1e-3 ? this.zq : this.zq * ease(dt, 0.09); this.zq -= s; this.fov = clamp(this.fov * Math.exp(-s), 18, this.lens) }
    if (this.body.speed > 0.6 && this.fov < this.lens) this.fov += (this.lens - this.fov) * ease(dt, 0.7)      // walking off lowers the binoculars
    else if (this.fov > this.lens || (this.fov < this.lens && this.fov > this.lens - 0.4)) this.fov += (this.lens - this.fov) * ease(dt, 0.6); if (Math.abs(this.fov - this.lens) < 2e-3) this.fov = this.lens
    this.wide += ((R.on ? 10 * Math.min(1, Math.abs(R.v) / 16.7) ** 1.2 : 0) - this.wide) * ease(dt, 0.5); if (this.wide < 1e-3) this.wide = 0; r.fov = this.fov + this.wide
    // Legs
    let x = q.x, z = q.z, run = q.run; const s = this.stick
    if (s) { const ax = (s.tx - s.x) / 58, az = (s.y - s.ty) / 58, l = Math.hypot(ax, az), g = l < 0.14 ? 0 : ramp(l, 0.1, 1); if (l > 0) { x += (ax / l) * g; z += (az / l) * g } run = run || l > 1.24 }
    const c = Math.cos(r.yaw), n = Math.sin(r.yaw); const b = this.body, w = this.was, keep = () => { w.x = b.x; w.z = b.z; w.eye = b.eye; w.bx = b.bob.x; w.by = b.bob.y; w.roll = b.bob.roll }; if (this.fresh) { this.fresh = false; this.left = 0; keep() }
    this.left += dt; while (this.left >= H) { this.left -= H; keep(); if (R.on) R.step(H, b, clamp(z, -1, 1), clamp(x + q.turn, -1, 1), run); else b.step(H, c * x + n * z, n * x - c * z, run); this.aside(b); this.follow.step(H, b) }
    const u = this.left / H, d = this.now; d.x = lerp(w.x, b.x, u); d.z = lerp(w.z, b.z, u); d.eye = lerp(w.eye, b.eye, u); d.bx = lerp(w.bx, b.bob.x, u); d.by = lerp(w.by, b.bob.y, u); d.roll = lerp(w.roll, b.bob.roll, u)
    this.follow.extra += ((R.on ? 0.35 + 1.1 * Math.min(1, Math.abs(R.v) / 16.7) : 0) - this.follow.extra) * ease(dt, 0.45)
    this.follow.update(dt, r, d, u); this.follow.tell(dt, r, d, b); hero.ride = R.on ? R : null; if (R.on) hero.y = R.y
  }
}
