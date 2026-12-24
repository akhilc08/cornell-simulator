// Flying, like handling a map with depth: grab the ground and it stays under the pointer, grab the sky and you look around,
// right button or a modifier key turns around what is in the middle, the wheel goes to what is under the pointer.
import type { Hands, Input, Ptr } from './input'
import type { P3, Space } from './space'
import { clamp, DEG, ease, ramp, wrap, type Rig } from './rig'

export interface Eyes {
  size(): { w: number; h: number }
  /** Surface under a point of the picture, null for sky. */
  hit(x: number, y: number): P3 | null
  /** Surface in the middle of the picture. */
  centre(): P3 | null
}
type Act = 'none' | 'pan' | 'look' | 'orbit' | 'pair' | 'tilt'
const GRAZE = Math.sin(10 * DEG), LOW = -89.6 * DEG, HIGH = 62 * DEG

export class Fly implements Hands {
  act: Act = 'none'
  /** Movement that carries on by itself, m/s and rad/s. */
  v = { x: 0, y: 0, z: 0 }
  w = { yaw: 0, pitch: 0 }
  /** Set when the visitor zooms right down to the grass: the director lands them. */
  onGround: () => void = () => {}
  private a: P3 | null = null            // what the hand holds
  private wall = false
  private pivot: P3 | null = null
  private cur = { x: 0, y: 0, dx: 0, dy: 0 }
  private zq = 0; private za: P3 | null = null; private zx = -1; private zy = -1; private zt = -1e9; private sq = 0; private tq = 0
  private kv = { x: 0, y: 0, z: 0, turn: 0 }
  private rise = 0
  private idle = 0
  private pair = { d: 0, a: 0, x: 0, y: 0, d0: 0, x0: 0, y0: 0, a0: 0, sure: false, zv: 0, tv: 0 }

  constructor(public rig: Rig, private input: Input, private space: Space, private eyes: Eyes) {}

  get busy(): boolean { return this.act !== 'none' || Math.abs(this.zq) > 1e-3 || Math.hypot(this.v.x, this.v.y, this.v.z) > 0.02 || Math.abs(this.w.yaw) + Math.abs(this.w.pitch) > 1e-3 || Math.hypot(this.kv.x, this.kv.y, this.kv.z) > 0.02 }

  /** Takes over a moving camera. */
  enter(v?: P3, w?: { yaw: number; pitch: number }): void {
    this.rest(); if (v) { this.v.x = v.x; this.v.y = v.y; this.v.z = v.z } if (w) { this.w.yaw = w.yaw; this.w.pitch = w.pitch }
  }
  rest(): void { this.act = 'none'; this.a = this.pivot = this.za = null; this.v.x = this.v.y = this.v.z = this.w.yaw = this.w.pitch = this.zq = this.sq = this.tq = this.kv.x = this.kv.y = this.kv.z = this.kv.turn = this.rise = this.pair.zv = this.pair.tv = 0 }

  private height(): number { return Math.max(0.5, this.rig.y - this.space.floor(this.rig.x, this.rig.z, this.rig.y + 1)) }
  /** Radians per CSS pixel in the middle of the picture. */
  private px(): number { return (2 * Math.tan((this.rig.fov * DEG) / 2)) / this.eyes.size().h }

  private dir(x: number, y: number): P3 {
    const r = this.rig, { w, h } = this.eyes.size(), t = Math.tan((r.fov * DEG) / 2), nx = ((x / w) * 2 - 1) * t * (w / h), ny = (1 - (y / h) * 2) * t
    const cy = Math.cos(r.yaw), sy = Math.sin(r.yaw), cp = Math.cos(r.pitch), sp = Math.sin(r.pitch)
    const dx = sy * cp + cy * nx - sy * sp * ny, dy = sp + cp * ny, dz = -cy * cp + sy * nx + cy * sp * ny, l = Math.hypot(dx, dy, dz)
    return { x: dx / l, y: dy / l, z: dz / l }
  }
  private far(p: P3): number { return Math.hypot(p.x - this.rig.x, p.y - this.rig.y, p.z - this.rig.z) }

  // ---- hands

  down(p: Ptr, all: Ptr[]): void {
    this.v.x = this.v.y = this.v.z = this.w.yaw = this.w.pitch = 0; this.zq = this.sq = 0; this.pair.zv = this.pair.tv = 0
    const touch = all.filter(q => q.touch); if (touch.length === 2) return this.pairStart(touch[0], touch[1])
    if (touch.length > 2) return
    this.cur.x = p.x; this.cur.y = p.y; this.cur.dx = this.cur.dy = 0
    if (this.input.axes().any) { this.act = 'look'; return }
    if (p.turn) { this.act = 'orbit'; this.pivot = this.middle(); this.top = Math.max(this.rig.pitch, -2.5 * DEG); return }
    this.grab(p.x, p.y)
  }

  /** Takes hold of what is under x,y: ground and roofs drag the camera along, the sky and the far hills turn the head. */
  private grab(x: number, y: number): void {
    const a = this.eyes.hit(x, y), h = this.height()
    if (!a || this.far(a) > Math.max(500, 45 * h)) { this.act = 'look'; this.a = null; return }
    this.act = 'pan'; this.a = a
    const steep = -this.dir(x, y).y; this.wall = steep < Math.sin(12 * DEG) && a.y - this.space.floor(a.x, a.z, a.y + 1) > 1.8
  }

  /** The point that everything turns around: what is in the middle of the picture, if it is within reach. Otherwise null: turn on the spot. */
  private middle(): P3 | null {
    const h = this.height(), c = this.eyes.centre(), lim = Math.max(140, 6.5 * h), r = this.rig
    if (c && this.far(c) < lim) return c
    if (r.pitch > -7 * DEG) return null
    const { w, h: H } = this.eyes.size(), d = this.dir(w / 2, H / 2), D = Math.min(h / -d.y, lim); return { x: r.x + d.x * D, y: r.y + d.y * D, z: r.z + d.z * D }
  }
  /** Turning around something far away moves the camera fast. Hold the angle back so that the ground does not race by. */
  private calm(a: number, dt: number): number {
    const p = this.pivot; if (!p || dt <= 0) return a
    const v = (Math.hypot(p.x - this.rig.x, p.z - this.rig.z) * Math.abs(a)) / dt, top = 30 + 5.5 * this.height(); return v > top ? (a * top) / v : a
  }
  private top = HIGH

  move(p: Ptr, all: Ptr[]): void {
    const touch = all.filter(q => q.touch); if (touch.length >= 2) return
    this.cur.x = p.x; this.cur.y = p.y; this.cur.dx += p.dx; this.cur.dy += p.dy; this.idle = 0
  }

  up(p: Ptr, all: Ptr[]): void {
    const touch = all.filter(q => q.touch)
    if (touch.length === 1 && (this.act === 'pair' || this.act === 'tilt')) { this.act = 'none'; this.cur.x = touch[0].x; this.cur.y = touch[0].y; this.cur.dx = this.cur.dy = 0; this.grab(touch[0].x, touch[0].y); return }
    if (all.length) return
    // A hand that stopped before letting go leaves things where they are.
    if (this.idle > 0.06) { this.v.x = this.v.y = this.v.z = this.w.yaw = this.w.pitch = 0; this.pair.zv = this.pair.tv = 0 }
    this.act = 'none'; this.a = null
  }

  look(dx: number, dy: number): void { this.rig.yaw += dx * 0.0021; this.rig.pitch = clamp(this.rig.pitch - dy * 0.0021, LOW, HIGH) }

  wheel(x: number, y: number, dz: number, dx: number): void {
    const now = performance.now()
    if (dz) {
      if (now - this.zt > 260 || Math.hypot(x - this.zx, y - this.zy) > 6) { this.za = this.eyes.hit(x, y); this.zx = x; this.zy = y }
      this.zt = now; this.zq = clamp(this.zq + dz, -1.6, 1.6); this.v.x *= 0.6; this.v.y *= 0.6; this.v.z *= 0.6
    }
    if (dx) { if (Math.abs(this.sq) < 1e-3) this.pivot = this.middle(); this.sq += dx * 0.0019 }
  }
  twist(x: number, y: number, a: number): void { if (Math.abs(this.tq) < 1e-4) this.pivot = this.eyes.hit(x, y) ?? this.middle(); this.tq -= a }

  private pairStart(p: Ptr, q: Ptr): void {
    this.act = 'pair'; const s = this.pair; s.sure = false
    s.x = s.x0 = (p.x + q.x) / 2; s.y = s.y0 = (p.y + q.y) / 2; s.d = s.d0 = Math.max(20, Math.hypot(p.x - q.x, p.y - q.y)); s.a = s.a0 = Math.atan2(q.y - p.y, q.x - p.x)
    this.a = this.eyes.hit(s.x, s.y); this.wall = false; this.cur.dx = this.cur.dy = 0; this.fingers = [p, q]
  }
  private fingers: Ptr[] = []

  // ---- one frame

  update(dt: number): void {
    const r = this.rig, c = this.cur, px = this.px(), x0 = r.x, y0 = r.y, z0 = r.z, yaw0 = r.yaw, pitch0 = r.pitch, h = this.height()
    let mx = 0, my = 0, mz = 0; this.idle += dt
    const k = ease(dt, 0.034), hand = this.act !== 'none'

    if (this.act === 'pan' && this.a) {
      const g = this.slide(c.x, c.y, c.dx * k, c.dy * k, px), q = g.exact ? k : 1, go = Math.hypot(g.x, g.z) * q, most = (30 + 9 * h) * dt, f = go > most ? most / go : 1
      // Faster than this and the ground is a blur: it catches up with the hand a moment later instead.
      mx += g.x * q * f; my += g.y; mz += g.z * q * f; if (g.exact) c.dx = c.dy = 0; else { c.dx = clamp(c.dx * (1 - k * f), -160, 160); c.dy = clamp(c.dy * (1 - k * f), -160, 160) }
    } else if (this.act === 'look') {
      const f = this.input.axes().any ? 1.35 : 1, sx = c.dx * k, sy = c.dy * k; c.dx -= sx; c.dy -= sy   // the scene goes with the hand
      const stretch = 1 / Math.max(0.35, Math.cos(r.pitch)); r.yaw -= sx * px * f * Math.min(stretch, 1.8); r.pitch = clamp(r.pitch + sy * px * f, LOW, HIGH)
    } else if (this.act === 'orbit') {
      const ax = this.calm(c.dx * k * 0.0044, dt), sy = c.dy * k; c.dx = clamp(c.dx - ax / 0.0044, -140, 140); c.dy -= sy; this.swing(ax, -sy * 0.0036, this.top)
    } else if (this.act === 'pair' || this.act === 'tilt') this.pairMove(dt, px)

    if (!hand) {
      const d = Math.exp(-dt / 0.34), e = Math.exp(-dt / 0.22)
      mx += this.v.x * dt; my += this.v.y * dt; mz += this.v.z * dt; this.v.x *= d; this.v.y *= d; this.v.z *= d; if (Math.hypot(this.v.x, this.v.y, this.v.z) < 0.012 * Math.max(1, h * 0.1)) this.v.x = this.v.y = this.v.z = 0      // come to a true rest, a settling picture depends on it
      if (this.w.yaw || this.w.pitch) { this.swing(this.w.yaw * dt, this.w.pitch * dt, this.top); this.w.yaw *= e; this.w.pitch *= e; if (Math.abs(this.w.yaw) + Math.abs(this.w.pitch) < 2e-3) { this.w.yaw = this.w.pitch = 0 } }
      const s = this.pair; if (Math.abs(s.zv) > 0.01) { this.zoom(this.a ?? this.za, s.zv * dt); s.zv *= e }
    }

    // Wheel and sideways swipe
    if (this.zq) { const s = Math.abs(this.zq) < 5e-4 ? this.zq : this.zq * ease(dt, 0.095); this.zq -= s; this.zoom(this.za, s) }
    if (this.sq) { const s = Math.abs(this.sq) < 2e-4 ? this.sq : this.calm(this.sq * ease(dt, 0.08), dt); this.sq = clamp(this.sq - s, -0.5, 0.5); this.swing(s, 0) }
    if (this.tq) { const s = Math.abs(this.tq) < 2e-4 ? this.tq : this.tq * ease(dt, 0.05); this.tq -= s; this.swing(s, 0) }

    // Keys: the higher you are, the faster you go.
    const q = this.input.axes(), sp = clamp(0.85 * h + 5, 8, 420) * (q.run ? 3 : 1), n = Math.hypot(q.x, q.z) || 1, cy = Math.cos(r.yaw), sy = Math.sin(r.yaw), e = ease(dt, q.any ? 0.2 : 0.26)
    this.kv.x += (((cy * q.x + sy * q.z) / n) * sp - this.kv.x) * e; this.kv.z += (((sy * q.x - cy * q.z) / n) * sp - this.kv.z) * e; this.kv.y += (q.y * sp * 0.55 - this.kv.y) * e; this.kv.turn += (q.turn * 52 * DEG - this.kv.turn) * ease(dt, 0.12)
    for (const a of ['x', 'y', 'z', 'turn'] as const) if (!q.any && Math.abs(this.kv[a]) < (a === 'turn' ? 4e-4 : 0.01)) this.kv[a] = 0
    mx += this.kv.x * dt; my += this.kv.y * dt; mz += this.kv.z * dt; r.yaw += this.kv.turn * dt

    // Everything that moved the camera so far (turning and zooming wrote to the rig) goes through the same gate.
    mx += r.x - x0; my += r.y - y0; mz += r.z - z0; r.x = x0; r.y = y0; r.z = z0
    if (mx || my || mz || this.rise) {
      // Sink towards the ground ever more slowly instead of hitting it.
      if (my < 0) { const room = Math.max(0, h - 1.6); my = Math.max(my, -room * ease(dt, 0.13) - 0.002) }
      const lift = this.lift(mx, my, mz, dt, h); my += lift
      if (h > 260 && r.y + my > 520) { r.x += mx; r.y += my; r.z += mz } else this.space.glide(r, mx, my, mz, 1.3, 1.5 + Math.min(3.5, (Math.hypot(mx, mz) / dt) * 0.03))
      const R = Math.hypot(r.x, r.z); if (R > 9000) { r.x *= 9000 / R; r.z *= 9000 / R } r.y = Math.min(r.y, 5200)
    }
    r.yaw = wrap(r.yaw)
    if (hand && dt > 0) {
      const s = ease(dt, 0.045), t = this.v; t.x += ((r.x - x0) / dt - t.x) * s; t.y += ((r.y - y0) / dt - t.y) * s; t.z += ((r.z - z0) / dt - t.z) * s
      this.w.yaw += (wrap(r.yaw - yaw0) / dt - this.w.yaw) * s; this.w.pitch += ((r.pitch - pitch0) / dt - this.w.pitch) * s
      if (this.act === 'orbit' || this.act === 'tilt') t.x = t.y = t.z = 0; else if (this.act === 'pan') this.w.yaw = this.w.pitch = 0; else if (this.act === 'look') { t.x = t.y = t.z = 0; this.pivot = null; this.top = HIGH }
    }
  }

  /** How far to move so that the held point is under the pointer again. */
  private slide(x: number, y: number, dx: number, dy: number, px: number): P3 & { exact: boolean } {
    const a = this.a!, r = this.rig, d = this.dir(x, y), cy = Math.cos(r.yaw), sy = Math.sin(r.yaw), cp = Math.cos(r.pitch), sp = Math.sin(r.pitch)
    const deep = Math.max(1, (a.x - r.x) * sy * cp + (a.y - r.y) * sp - (a.z - r.z) * cy * cp)
    if (this.wall) { const s = -dx * px * deep, u = dy * px * deep; a.x += 0; return { x: cy * s, y: u, z: sy * s, exact: false } }
    if (-d.y > GRAZE && a.y < r.y - 0.5) { const t = (a.y - r.y) / d.y; return { x: a.x - (r.x + d.x * t), y: 0, z: a.z - (r.z + d.z * t), exact: true } }
    // Nearly level view: the exact answer runs off to the horizon, so go forward by a measured amount and take a new hold.
    // What lies far off counts as if it were nearer, or a flick of the hand would cross the county.
    const near = Math.min(deep, 7 * this.height() + 40), s = -dx * px * near, f = ((dy * px * near) / GRAZE) * 0.55
    const m = { x: cy * s + sy * f, y: 0, z: sy * s - cy * f, exact: false }, D = this.far(a); a.x = r.x + m.x + d.x * D; a.y = r.y + d.y * D; a.z = r.z + m.z + d.z * D; return m
  }

  private swing(yaw: number, pitch: number, top = HIGH): void {
    const r = this.rig; if (this.pivot) this.turn(this.pivot, yaw, pitch, top); else { r.yaw += yaw; r.pitch = clamp(r.pitch + pitch, LOW, Math.max(top, HIGH)) }
  }

  /** Turns camera and view together around a point, so the point stays where it is in the picture. */
  private turn(p: P3, yaw: number, pitch: number, top = HIGH): void {
    const r = this.rig; pitch = clamp(r.pitch + pitch, LOW, Math.max(top, r.pitch)) - r.pitch
    let ox = r.x - p.x, oy = r.y - p.y, oz = r.z - p.z
    if (yaw) { const c = Math.cos(yaw), s = Math.sin(yaw), x = ox * c - oz * s; oz = ox * s + oz * c; ox = x; r.yaw += yaw }
    if (pitch) {
      const cy = Math.cos(r.yaw), sy = Math.sin(r.yaw), f = ox * sy - oz * cy, c = Math.cos(pitch), s = Math.sin(pitch), f2 = f * c - oy * s, u = f * s + oy * c
      // At the ground the camera stays and only looks up.
      if (pitch < 0 || p.y + u > this.space.floor(r.x, r.z, r.y + 1) + 1.7) { ox += sy * (f2 - f); oz -= cy * (f2 - f); oy = u }
      r.pitch += pitch
    }
    r.x = p.x + ox; r.y = p.y + oy; r.z = p.z + oz
  }

  private zoom(a: P3 | null, dz: number): void {
    const r = this.rig, h = this.height()
    if (!a) {                                   // into the sky: along the pointer's line of sight, by height
      const d = this.dir(this.zx < 0 ? this.eyes.size().w / 2 : this.zx, this.zy < 0 ? this.eyes.size().h / 2 : this.zy), s = clamp(2.2 * h, 18, 900) * dz; r.x += d.x * s; r.y += d.y * s * (s > 0 ? 1 : -0.2); r.z += d.z * s; if (s < 0) { r.y -= s * 0.35; const want = -(6 + 12 * ramp(h, 40, 300)) * DEG; if (r.pitch > want) r.pitch += Math.max(want - r.pitch, 0.4 * dz) } return
    }
    const ox = r.x - a.x, oy = r.y - a.y, oz = r.z - a.z, d = Math.hypot(ox, oy, oz) || 1, near = 3.2
    const d2 = dz > 0 ? (d <= near ? d : Math.max(near, d * Math.exp(-dz))) : Math.min(d * Math.exp(-dz), 9000), k = d2 / d
    r.x = a.x + ox * k; r.y = a.y + oy * k; r.z = a.z + oz * k
    if (dz < 0) {                               // backing off: rise into a view from above instead of reversing along the ground
      const el = Math.asin(clamp((r.y - a.y) / d2, -1, 1)), want = (14 * ramp(d2, 12, 90) + 20 * ramp(d2, 80, 900)) * DEG
      if (el < want) this.turn(a, 0, -Math.min(want - el, 0.42 * -dz))
    } else if (h < 22) {                        // the last metres down: raise the eyes to the horizon, then stand
      const w = (1 - ramp(h, 5, 22)) * ease(dz, 0.7); if (r.pitch < -3 * DEG) r.pitch += (-3 * DEG - r.pitch) * w
      if (h < 3.4 && this.zq > 0.02) { this.zq = 0; this.onGround() }
    }
  }

  private pairMove(dt: number, px: number): void {
    const [p, q] = this.fingers, s = this.pair, x = (p.x + q.x) / 2, y = (p.y + q.y) / 2, d = Math.max(20, Math.hypot(p.x - q.x, p.y - q.y)), a = Math.atan2(q.y - p.y, q.x - p.x)
    if (!s.sure) {
      const my = y - s.y0, mx = x - s.x0, zoomed = Math.abs(Math.log(d / s.d0)), twisted = Math.abs(wrap(a - s.a0))
      if (Math.abs(my) > 14 && Math.abs(my) > Math.abs(mx) * 1.6 && zoomed < 0.1 && twisted < 0.12) { this.act = 'tilt'; this.pivot = this.middle(); this.top = Math.max(this.rig.pitch, -2.5 * DEG); s.sure = true }
      else if (zoomed > 0.06 || twisted > 0.08 || Math.abs(mx) > 14) { s.sure = true; s.x = x; s.y = y; s.d = d; s.a = a; this.a = this.eyes.hit(x, y) }
      else return
    }
    if (x !== s.x || y !== s.y || d !== s.d || a !== s.a) this.idle = 0
    if (this.act === 'tilt') { this.swing(0, -(y - s.y) * 0.0046, this.top); s.x = x; s.y = y; s.d = d; s.a = a; return }
    const z = Math.log(d / s.d), t = wrap(a - s.a), k = ease(dt, 0.05); s.zv += (z / Math.max(dt, 1e-3) - s.zv) * k
    if (this.a) {
      const o = { ...this.a }; if (t) this.turn(this.a, -t, 0); if (z) this.zoom(this.a, z); this.a = o
      const g = this.slide(x, y, x - s.x, y - s.y, px); this.rig.x += g.x; this.rig.y += g.y; this.rig.z += g.z
    } else { this.rig.yaw -= (x - s.x) * px + t; this.rig.pitch = clamp(this.rig.pitch + (y - s.y) * px, LOW, HIGH); this.zx = x; this.zy = y; if (z) this.zoom(null, z) }
    s.x = x; s.y = y; s.d = d; s.a = a
  }

  /** Fast and low: rise in time over roofs and trees ahead. Slow flight may go between them. */
  private lift(mx: number, my: number, mz: number, dt: number, h: number): number {
    const v = Math.hypot(mx, mz) / Math.max(dt, 1e-3); let need = 0
    if (v > 14 && h < 140) {
      const r = this.rig, vx = mx / dt, vz = mz / dt, w = ramp(v, 14, 34)
      for (const t of [0.18, 0.4, 0.7, 1.05, 1.4]) { const up = this.space.crest(r.x + vx * t, r.z + vz * t) + 5 - r.y; if (up > 0) need = Math.max(need, up / Math.max(t, 0.25)) }
      need = Math.min(need * w, v * 0.9)
    }
    this.rise += (need - this.rise) * ease(dt, need > this.rise ? 0.12 : 0.3); if (this.rise < 0.03 && !need) this.rise = 0
    return Math.max(0, this.rise * dt - Math.max(0, my))
  }
}
