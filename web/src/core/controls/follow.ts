// The camera behind the visitor's own figure: over the right shoulder, a little late, never through a wall, the ground or a trunk.
import type { P3, Space } from './space'
import { clamp, DEG, ease, forward, lerp, ramp, smoother, type Rig } from './rig'
import type { Walker } from './walker'
import { hero } from './hero'

/** Height of what the camera looks past, above the feet; how far it sits to the right; space it keeps from surfaces. */
const HEAD = 1.56, SIDE = 0.55, GAP = 0.2
const NEAR = 1.3, FAR = 7, START = 3.5
/** Side glances that see a wall coming before the camera swings into it: angle and how much of the way they count. */
const FEEL = [[-11, 0.45], [11, 0.45], [-24, 0.18], [24, 0.18]].map(([a, k]) => [a * DEG, k])

/** The body between two steps, as this frame shows it. */
export interface Drawn { x: number; z: number; eye: number }

export class Follow {
  /** Third person wanted. */
  third = false
  /** Further back than usual, metres: on the scooter. */
  extra = 0
  /** 0 in the head, 1 behind it. */
  private t = 1; private goal = START; private out = START; private side = SIDE; private clear = 0; private settled = true; private turn = true
  /** Point the camera follows: late along the ground, slow in height, so that kerbs and path edges do not reach it. Worked out in the fixed steps of walk.ts, drawn in between. */
  private c = { x: 0, y: 0, z: 0, vy: 0 }; private c0 = { x: 0, y: 0, z: 0 }; private f: P3 = { x: 0, y: 0, z: 0 }; private o: P3 = { x: 0, y: 0, z: 0 }; private r: P3 = { x: 0, y: 0, z: 0 }; private moving = false
  constructor(private space: Space) {}

  get share(): number { return smoother(this.t) }
  get busy(): boolean { return this.moving || (this.third ? this.t < 1 || !this.settled : this.t > 0) }
  /** The camera is somewhere new. inHead: it starts from the eyes and draws back from there. */
  reset(b: Walker, inHead: boolean): void { const c = this.c; c.x = b.x; c.y = b.eye; c.z = b.z; c.vy = 0; Object.assign(this.c0, { x: c.x, y: c.y, z: c.z }); this.t = this.third && !inHead ? 1 : 0; this.out = -1; this.turn = true; this.side = SIDE; this.clear = 0 }
  zoom(dz: number): void { this.goal = clamp(this.goal * Math.exp(-dz * 0.8), NEAR, FAR) }

  /** One fixed step. */
  step(h: number, b: Walker): void {
    const c = this.c, o = this.c0, e = ease(h, 0.085 / (1 + Math.max(0, b.speed - 4) / 6)), W = 7; o.x = c.x; o.y = c.y; o.z = c.z; c.x += (b.x - c.x) * e; c.z += (b.z - c.z) * e; c.vy += (W * W * (b.eye - c.y) - 2 * W * c.vy) * h; c.y += c.vy * h
    if (Math.abs(b.eye - c.y) > 0.5) c.y = b.eye - Math.sign(b.eye - c.y) * 0.5
    this.moving = Math.hypot(b.x - c.x, b.z - c.z) > 1e-3 || Math.abs(b.eye - c.y) > 1e-3
  }

  /** Metres the camera is raised to look over something low (a post, a parapet) that would otherwise push it into his neck. */
  private lift = 0; private gone = false

  /** How far one can go from a point before something solid or the ground is in the way. Lamp posts and the like do not count. */
  private free(o: P3, dx: number, dy: number, dz: number, max: number): number { this.r.x = dx; this.r.y = dy; this.r.z = dz; const h = this.space.ray(o, this.r, max + GAP, 0.1); return h ? Math.max(0, h.distance - GAP) : max }

  /** Moves the camera (rig) to its place for this frame. b: the body as drawn, u: how far this frame lies between the last two steps. */
  update(dt: number, r: Rig, b: Drawn, u: number): void {
    this.t = clamp(this.t + (this.third ? dt : -dt) / 0.62, 0, 1); const k = this.share; hero.on = this.third || this.t > 0
    if (!k) { hero.fade = 0; r.x = b.x; r.y = b.eye; r.z = b.z; this.moving = false; return }
    if (this.turn) { this.turn = false; hero.face = Math.PI - r.yaw }
    const cx = lerp(this.c0.x, this.c.x, u), cy = lerp(this.c0.y, this.c.y, u), cz = lerp(this.c0.z, this.c.z, u)
    const goal = this.goal + this.extra, f = forward(r, this.f), cs = Math.cos(r.yaw), sn = Math.sin(r.yaw), o = this.o, foot = cy - 1.68, was = this.out
    o.x = b.x; o.z = b.z; o.y = foot + HEAD
    const room = SIDE * (was < 0 ? 1 : ramp(was, 0.3, 2.2)), s = Math.min(room, this.free(o, cs, 0, sn, SIDE))      // close up he stays in the middle
   ; this.side += (s - this.side) * (s < this.side ? 1 : ease(dt, 0.25))
    // From beside the head backwards. Further back the camera also rises a little.
    const ox = cx + cs * this.side, oz = cz + sn * this.side, up = 0.1 * goal; o.x += cs * this.side; o.z += sn * this.side
    const flat = this.free(o, -f.x, -f.y, -f.z, goal); let over = 0
    if (flat < goal * 0.7) for (const u of [0.4, 0.8]) { const y = -f.y * goal + u, L = Math.hypot(f.x * goal, y, f.z * goal); if (this.free(o, (-f.x * goal) / L, y / L, (-f.z * goal) / L, L) > flat * 1.5 + 0.4) { over = u; break } }
    this.lift = was < 0 ? over : this.lift + (over - this.lift) * ease(dt, 0.16); if (this.lift < 1e-3) this.lift = 0
    const LY = -f.y * goal + this.lift, LL = Math.hypot(f.x * goal, LY, f.z * goal), gx = (f.x * goal) / LL, gy = -LY / LL, gz = (f.z * goal) / LL        // forwards along the camera's own line
    const hard = this.lift ? this.free(o, -gx, -gy, -gz, goal) : flat; let want = hard
    for (const [a, w] of FEEL) { const c = Math.cos(a), q = Math.sin(a), l = this.free(o, -(gx * c - gz * q), -gy, -(gx * q + gz * c), goal); want = Math.min(want, lerp(goal, l, w)) }
    // Gently closer when it can see it coming, out again only when the way has been free for a moment, and at once when it must.
    if (this.out < 0) this.out = want; else if (want < this.out) { this.clear = 0; this.out += (want - this.out) * ease(dt, 0.09) } else if ((this.clear += dt) > 0.2 || want - this.out < 0.25) this.out += (want - this.out) * ease(dt, 0.28)
    if (this.out > hard) this.out = hard
    this.settled = Math.abs(this.out - was) < 5e-4 && Math.abs(want - this.out) < 0.01 && Math.abs(over - this.lift) < 0.01
    // Squeezed against a wall it looks over his head instead of into his back.
    const y0 = o.y - gy * this.out + up * ramp(this.out, 0.8, 3) + 0.42 * (1 - ramp(this.out, 0.5, 1.5)), x = ox - gx * this.out, z = oz - gz * this.out, y = Math.max(y0, this.space.floor(x, z, y0 + 1.2) + 0.28)
    // The point it follows is a little late, so the last word is a look from the head to where the camera would really stand.
    let X = x, Y = y, Z = z; { const hx = b.x, hy = b.eye - 0.12, hz = b.z, dx = x - hx, dy = y - hy, dz = z - hz, L = Math.hypot(dx, dy, dz); if (L > 0.05) { this.o.x = hx; this.o.y = hy; this.o.z = hz; const l = this.free(this.o, dx / L, dy / L, dz / L, L); if (l < L) { const q = l / L; X = hx + dx * q; Y = hy + dy * q; Z = hz + dz * q; this.out = Math.max(0.05, this.out * Math.max(q, 0.2)) } } }
    // And never inside a drawn wall, whatever the rays said: back along the same line until it is out.
    const M = this.space.ground.map; if (M.ready) for (let i = 0; i < 24 && (M.flags(X, Z) & 3) === 3 && Y < M.height(X, Z) + 2.4; i++) { X += (b.x - X) * .12; Z += (b.z - Z) * .12; Y += (b.eye - .05 - Y) * .12; this.out *= .9 }
    r.x = lerp(b.x, X, k); r.y = lerp(b.eye, Y, k); r.z = lerp(b.z, Z, k)
    hero.away = Math.hypot(r.x - b.x, r.y - (foot + 1.3), r.z - b.z); // Too close to look at: he is left out, and the view is as good as through his own eyes. There or gone, with some room between the two so that it does not flicker.
    if (hero.away < (this.gone ? 1.12 : 0.92)) this.gone = true; else this.gone = false
    hero.fade = k < 1 ? ramp(hero.away, 0.5, 0.62) : clamp(hero.fade + (this.gone ? -dt : dt) / 0.12, 0, 1)
  }
  private wall = (x: number, z: number): boolean => { const m = this.space.ground.map; return m.ready && !!(m.flags(x, z) & 1) }
  /** What the figure needs to know. */
  tell(dt: number, r: Rig, b: Drawn, w: Walker): void { hero.dt = dt; hero.x = b.x; hero.z = b.z; hero.y = w.climb < 0.2 ? hero.y : b.eye - 1.68; hero.wall = this.wall; hero.ground = w.y; hero.climb = w.climb; hero.air = !w.grounded; hero.vy = w.vy; hero.vx = w.vx; hero.vz = w.vz; hero.slope = w.speed > 0.2 ? w.rise : 0; hero.look = Math.PI - r.yaw; hero.up = r.pitch }
}
