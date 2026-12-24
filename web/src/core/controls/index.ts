// The director: owns the camera, decides who moves it (walking, flying, a flight along a path) and hands over without a jump.
import type * as THREE from 'three'
import type { Mode, PathTrack } from '../../ui/host'
import type { P3, Space } from './space'
import { Fly, type Eyes } from './fly'
import { Input, type Hands, type Tap } from './input'
import { fromTrack, plan, type Flight } from './path'
import { clamp, DEG, ease, forward, readCamera, smoother, wrap, writeCamera, type Rig } from './rig'
import { Walk } from './walk'
import { EYE } from './walker'

export type { Rig } from './rig'
interface Run { flight: Flight; t: number; done: (ok: boolean) => void; onTime?: (t: number) => void; from: Rig; blend: number; then: 'walk' | 'fly' | 'auto'; track: boolean; v: { x: number; y: number; z: number; yaw: number; pitch: number } }

export class Controls {
  rig: Rig = { x: 0, y: 300, z: 0, yaw: 0, pitch: 0, fov: 50 }
  mode: Mode = 'fly'
  input: Input; fly: Fly; walk: Walk
  onMode: (m: Mode) => void = () => {}
  onTap: (t: Tap) => void = () => {}
  onHour: (h: number) => void = () => {}
  /** One click while walking locks the pointer for looking about. */
  lockOnClick = true
  /** Field of view of someone on foot. */
  groundFov = 62
  still = matchMedia('(prefers-reduced-motion: reduce)').matches
  private run: Run | null = null
  private base: 'walk' | 'fly' = 'fly'
  private last = new Float64Array(8)
  private vel = { x: 0, y: 0, z: 0, yaw: 0, pitch: 0 }
  /** What is left of a difference between two controllers. It melts away instead of showing as a jump. */
  private off = { x: 0, y: 0, z: 0, yaw: 0, pitch: 0, t: 1, T: 1 }

  constructor(private camera: THREE.PerspectiveCamera, el: HTMLElement, private space: Space, eyes: Eyes) {
    this.input = new Input(el); this.fly = new Fly(this.rig, this.input, space, eyes); this.walk = new Walk(this.rig, this.input, space, () => eyes.size())
    this.walk.body.bobbing = this.still ? 0 : 0.4; this.input.hands = this.hands(); this.eyes = eyes
    // On the way down to the ground keys and looks wait for the landing; everything else ends a flight at once.
    this.input.onAct = w => { const n = this.run; if (n && !(n.then === 'walk' && w !== 'wheel')) this.interrupt(w) }
    this.input.onTap = t => {
      const plain = !t.locked && t.button === 0, look = this.mode === 'walk' && !t.touch && plain && (this.lockOnClick || t.double)
      this.onTap(t); if (look) void this.input.lock(); else if (this.mode === 'fly' && plain && t.double) this.approach(t.x, t.y)
    }
    this.input.onJump = () => this.jump(); this.input.onRide = () => this.scooter()
    this.fly.onGround = () => { this.land(); this.input.pauseWheel(900) }
    document.addEventListener('pointerlockchange', () => { if (this.mode !== 'walk') this.input.unlock() })
  }
  private eyes: Eyes
  private get now(): Hands { return this.base === 'walk' ? this.walk : this.fly }
  private hands(): Hands { const c = this; return { down: (p, a) => c.now.down(p, a), move: (p, a) => c.now.move(p, a), up: (p, a) => { c.now.up(p, a) }, look: (x, y) => c.now.look(x, y), wheel: (x, y, z, d, q) => c.now.wheel(x, y, z, d, q), twist: (x, y, a) => c.now.twist(x, y, a) } }

  /** True while the camera moves or is about to. */
  get moving(): boolean { return !!this.run || this.off.t < this.off.T || (this.base === 'walk' ? this.walk.busy : this.fly.busy) || this.input.axes().any || this.input.dragging }
  get flying(): boolean { return !!this.run }

  // ---- one frame

  update(dt: number): void {
    const c = this.camera, l = this.last, moved = c.position.x !== l[0] || c.position.y !== l[1] || c.position.z !== l[2] || c.quaternion.x !== l[3] || c.quaternion.y !== l[4] || c.quaternion.z !== l[5] || c.quaternion.w !== l[6]
    if (moved || c.fov !== l[7]) this.adopt()                                           // somebody else placed the camera
    if (dt <= 0) return
    dt = this.even(dt); const r = this.rig, x = r.x, y = r.y, z = r.z, yaw = r.yaw, pitch = r.pitch; let roll = 0, dx = 0, dy = 0
    if (this.run) this.play1(dt)
    else if (this.base === 'walk') { this.walk.update(dt); const b = this.walk.now, q = 1 - this.walk.follow.share; roll = b.roll * q; dx = b.bx * q; dy = b.by * q }
    else this.fly.update(dt)
    const k = this.run ? 1 : ease(dt, 0.05), v = this.vel; v.x += ((r.x - x) / dt - v.x) * k; v.y += ((r.y - y) / dt - v.y) * k; v.z += ((r.z - z) / dt - v.z) * k; v.yaw += (wrap(r.yaw - yaw) / dt - v.yaw) * k; v.pitch += ((r.pitch - pitch) / dt - v.pitch) * k
    const o = this.off; if (o.t < o.T) { o.t += dt; const f = 1 - smoother(o.t / o.T); this.write({ x: r.x + o.x * f, y: r.y + o.y * f, z: r.z + o.z * f, yaw: r.yaw + o.yaw * f, pitch: r.pitch + o.pitch * f, fov: r.fov }, roll, dx, dy) } else this.write(r, roll, dx, dy)
  }

  /** The browser tells how long the frame before took, not how long this one will be seen. When they are uneven the mean of the last few is the better guess;
   *  what that leaves over or owes is paid back a little at a time, so nothing runs slow or fast in the end. */
  private past: number[] = []; private debt = 0
  private even(dt: number): number {
    const p = this.past; if (dt > 0.09) { p.length = 0; this.debt = 0; return dt } p.push(dt); if (p.length > 9) p.shift(); const m = p.reduce((a, v) => a + v, 0) / p.length
    this.debt += dt - m; const pay = clamp(this.debt * 0.12, -m * 0.1, m * 0.1); this.debt -= pay; return m + pay
  }

  private write(r: Rig, roll = 0, dx = 0, dy = 0): void {
    writeCamera(this.camera, r, roll, dx, dy); const c = this.camera, l = this.last
    l[0] = c.position.x; l[1] = c.position.y; l[2] = c.position.z; l[3] = c.quaternion.x; l[4] = c.quaternion.y; l[5] = c.quaternion.z; l[6] = c.quaternion.w; l[7] = c.fov
  }

  /** Takes the camera as it stands, for example after setView(). At eye level that means walking. */
  adopt(): void {
    this.camera.updateMatrixWorld(); Object.assign(this.rig, readCamera(this.camera, this.rig.yaw)); this.end(false); this.off.t = this.off.T; this.fly.rest(); this.walk.rest()
    const r = this.rig, h = r.y - this.space.floor(r.x, r.z, r.y + 0.3)
    if (h > 0.9 && h < 2.6) { this.base = 'walk'; this.walk.enter(r.x, r.y - h, r.z); this.walk.lens = clamp(r.fov, 40, 75); this.walk.body.eye = r.y } else this.base = 'fly'
    this.setName(this.base); this.write(r)
  }
  private setName(m: Mode): void { this.input.walking = m === 'walk'; if (m === this.mode) return; this.mode = m; if (m !== 'walk' && this.walk.ride.on) this.walk.scooter(); if (m !== 'walk') this.input.unlock(); this.onMode(m) }

  // ---- flights

  private play1(dt: number): void {
    const n = this.run!; n.t = Math.min(n.t + dt, n.flight.duration); const s = n.flight.at(n.t), r = this.rig, b = n.blend > 0 ? 1 - smoother(n.t / n.blend) : 0
    // The speed the camera had when the flight began runs out softly on top of it.
    const g = 0.4 * (1 - Math.exp(-n.t / 0.4)) * (1 - smoother(n.t / Math.min(n.flight.duration, 2.5))), v = n.v
    r.x = s.x + n.from.x * b + v.x * g; r.y = s.y + n.from.y * b + v.y * g; r.z = s.z + n.from.z * b + v.z * g; r.yaw = wrap(s.yaw + n.from.yaw * b + v.yaw * g); r.pitch = s.pitch + n.from.pitch * b + v.pitch * g; r.fov = s.fov + n.from.fov * b
    // A planned flight never dips below the eyes of someone standing there.
    if (!n.track && n.t < n.flight.duration) { const lo = this.space.floor(r.x, r.z, r.y + 1.2) + 1.62; if (r.y < lo) r.y = lo }
    if (s.hour !== undefined) this.onHour(s.hour); n.onTime?.(n.t)
    if (n.t >= n.flight.duration && this.run === n) this.handOver(n.then, false), this.finish(n, true)
  }
  private finish(n: Run, ok: boolean): void { if (this.run === n) this.run = null; n.done(ok) }
  private end(ok: boolean): void { const n = this.run; if (n) { this.run = null; n.done(ok) } }

  private start(flight: Flight, o: { onTime?: (t: number) => void; then?: Run['then']; blend?: number; cut?: boolean } = {}): Promise<boolean> {
    this.end(false); this.input.settleWheel(); this.off.t = this.off.T; this.fly.rest()
    const s = flight.at(0), r = this.rig, from: Rig = { x: r.x - s.x, y: r.y - s.y, z: r.z - s.z, yaw: wrap(r.yaw - s.yaw), pitch: r.pitch - s.pitch, fov: r.fov - s.fov }, gap = Math.hypot(from.x, from.y, from.z)
    // Near the start of the path: flow into it. Far away: cut.
    const blend = o.blend ?? (gap < 1e-3 && Math.abs(from.yaw) < 1e-3 ? 0 : gap < 25 ? clamp(0.6 + gap * 0.06, 0.6, Math.min(2.2, flight.duration * 0.5)) : 0)
    return new Promise(done => { this.run = { flight, t: 0, done, onTime: o.onTime, from, blend, then: o.then ?? 'auto', track: !!o.cut, v: o.cut ? { x: 0, y: 0, z: 0, yaw: 0, pitch: 0 } : { ...this.vel } }; this.setName('path') })
  }

  play(track: PathTrack, onTime?: (t: number) => void): Promise<boolean> { return this.start(fromTrack(track), { onTime, blend: 0, cut: true }) }

  /** Double click or double tap in the air: most of the way to that spot, still looking at it. */
  private approach(x: number, y: number): void {
    const a = this.eyes.hit(x, y), r = this.rig; if (!a) return
    const dx = r.x - a.x, dy = r.y - a.y, dz = r.z - a.z, d = Math.hypot(dx, dy, dz), k = Math.max(0.4, Math.min(1, 9 / d)), to = { x: a.x + dx * k, y: a.y + dy * k, z: a.z + dz * k }; to.y = Math.max(to.y, this.space.floor(to.x, to.z, to.y + 2) + 2.5)
    void this.travel(to, clamp(0.5 + d * 0.0012, 0.5, 1.3), 'fly')
  }

  stop(): void { if (this.run) this.interrupt('key') }

  /** The visitor took hold: go on from exactly here, with the speed the flight had. */
  private interrupt(_why: string): void { const n = this.run!; this.run = null; this.handOver(n.then === 'walk' ? 'auto' : n.then, true); n.done(false) }

  private handOver(to: Run['then'], carry: boolean): void {
    const r = this.rig, g = this.space.floor(r.x, r.z, r.y + 0.3), h = r.y - g, v = this.vel, walk = to === 'walk' || (to === 'auto' && h > 0.6 && h < 3 && Math.hypot(v.x, v.y, v.z) < 4.5)
    if (walk) { const y = r.y; this.base = 'walk'; this.walk.enter(r.x, g, r.z, true); this.walk.body.eye = clamp(y, g + 0.6, g + 3); if (carry) { this.walk.body.vx = v.x; this.walk.body.vz = v.z } }
    else { this.base = 'fly'; this.fly.enter(carry ? { x: v.x, y: v.y, z: v.z } : undefined, carry ? { yaw: v.yaw * 0.7, pitch: v.pitch * 0.7 } : undefined) }
    this.setName(this.base)
  }

  /** An eased flight to a pose. Resolves false when the visitor interrupts it. */
  travel(to: Partial<Rig>, seconds?: number, then: Run['then'] = 'auto'): Promise<boolean> {
    const b: Rig = { ...this.rig, ...to }; b.yaw = this.rig.yaw + wrap(b.yaw - this.rig.yaw)
    if (this.still || seconds === 0) { this.place(b); return Promise.resolve(true) }
    return this.start(plan(this.space, { ...this.rig }, b, seconds), { then, blend: 0 })
  }
  place(p: Partial<Rig>): void { this.end(false); Object.assign(this.rig, p); this.write(this.rig); this.adopt() }
  setFov(f: number): void { this.rig.fov = f; this.walk.setLens(f) }

  // ---- walking and flying

  setMode(m: 'walk' | 'fly', seconds?: number): void {
    if (m === 'walk') { if (this.base === 'walk' && !this.run) return; this.land(seconds) } else { if (this.base === 'fly' && !this.run) return; this.lift(seconds) }
  }

  /** Down to the ground. The body stands there at once and can walk; the camera sinks into it. */
  private land(seconds?: number): void {
    const r = { ...this.rig }, h = r.y - this.space.floor(r.x, r.z, r.y + 0.5), f = forward(r, { x: 0, y: 0, z: 0 }); let x = r.x + this.vel.x * 0.35, z = r.z + this.vel.z * 0.35
    if (h > 7) { const c = this.eyes.centre(), d = c ? Math.hypot(c.x - r.x, c.z - r.z) : Infinity, want = c && d < 700 ? d : clamp(h * 1.6, 0, 160), back = clamp(want * 0.12, 0, 14), l = Math.hypot(f.x, f.z) || 1; x += (f.x / l) * Math.max(0, want - back); z += (f.z / l) * Math.max(0, want - back) }
    const p = this.space.stand(x, z, 90) ?? this.space.stand(r.x, r.z, 200) ?? { x, y: this.space.floor(x, z), z }
    const to: Rig = { x: p.x, y: p.y + EYE, z: p.z, yaw: r.yaw, pitch: clamp(r.pitch, -4 * DEG, 14 * DEG), fov: this.walk.lens = this.groundFov }
    if (this.still || seconds === 0) { this.end(false); Object.assign(this.rig, to); this.base = 'walk'; this.walk.enter(p.x, p.y, p.z); this.setName('walk'); this.write(this.rig); return }
    void this.start(plan(this.space, r, to, seconds), { then: 'walk', blend: 0 })
  }

  /** Up into the air, back and above, still looking at the place. */
  private lift(seconds?: number): void {
    const r = { ...this.rig }, back = 26, up = 24, cy = Math.cos(r.yaw), sy = Math.sin(r.yaw), x = r.x - sy * back, z = r.z + cy * back, y = Math.max(this.space.crest(x, z) + 6, this.space.crest(r.x, r.z) + 5, r.y + up)
    void this.travel({ x, z, y, pitch: -Math.atan2(y - r.y - 2, back + 26), fov: 52 }, seconds, 'fly')
  }

  scooter(): void { if (this.mode === 'walk') this.walk.scooter() }
  jump(): void { if (this.mode === 'walk') this.walk.body.jump() }

  /** Third person or first. The camera moves over; while flying it only remembers. */
  get third(): boolean { return this.walk.follow.third }
  setThird(on: boolean): void { this.walk.setThird(on) }

  /** For the start of a frame-by-frame capture or a test. */
  reset(): void { this.input.release(); this.adopt() }
}
