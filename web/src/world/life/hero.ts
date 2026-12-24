// The student the visitor walks around as. The body that moves is core/controls/walker.ts; this puts a person around it: one of the crowd's people, in the crowd's batch, so it adds no draw call of its own.
import type { Ctx } from '../../core/types'
import { tread } from '../../core/treads'
import type { Hero as Where } from '../../core/controls/hero'
import { clamp, foot, frac, wrap, type Agent } from './agent'
import type { Body } from './body'
import { Euler, Matrix4, Vector3 } from 'three'
import { Scooter, DECK, GRIP, HEAD as STEM, RAKE, WHEEL, type Riding } from './scooter'
import { hands, reach, sample, solve, tilt, turn, type Clip, type ClipSet } from './clips'
import { Reg, Slot, type Figures } from './figures'
import { LIGHTEST } from './locks'
import { dress, equip, rng } from './wardrobe'
import { hold as grasp } from './grip'

/** He is always the same person (HEAD); what he wears comes from another avatar's body, all men share one skeleton. By season (r: autumn rain): name in people.json, colours of the top and the trousers, backpack. */
interface Outfit { name: string; top?: string; bottom?: string; shoe?: string | number[]; pack: string }
/** White shoes after a term of wet paths. */
const WORN = [.23, .225, .21]
const HEAD = 'Male_Adult_02'
export const OUTFIT: Record<string, Outfit> = {
  a: { name: 'Male_Adult_02', top: 'burg', bottom: 'navy', shoe: WORN, pack: 'navy' },
  r: { name: 'Male_Adult_04', top: 'navy', bottom: 'navy', shoe: 'leather', pack: 'navy' },
  w: { name: 'Male_Adult_04', top: 'black', bottom: 'navy', shoe: 'leather', pack: 'navy' },
}
const smooth = (v: number, a: number, b: number) => { v = clamp((v - a) / (b - a), 0, 1); return v * v * (3 - 2 * v) }
/** How far a running stride can be opened beyond the recorded one before it looks like a leap. */
const OPEN = 1.42

/** A real person who borrows these legs for a while (others/index.ts). */
export interface Guest { row: number; own: number; head: number; body: number; sex: 'm' | 'f'; scale: number; pack: number; season: string; lod: number; riding: boolean; wear(season: string): void }
const grip = new Matrix4(), turned = new Matrix4()
/** From the bar of a scooter to the world, for a rider whose machine is not drawn in parts. */
const bar = (L: { x: number; y: number; z: number; yaw: number; pitch: number; roll: number; steer: number }) => grip.makeRotationFromEuler(new Euler(L.pitch, L.yaw, L.roll, 'YXZ')).setPosition(L.x, L.y, L.z).multiply(turned.makeRotationX(-RAKE).setPosition(STEM)).multiply(turned.makeRotationY(L.steer))

export class Hero {
  private a: Agent; private season = ''; private who = -1; private last = { x: 0, z: 0 }; private yawV = 0; private v = 0; private lean = 0; private tilt = 0; private seen = false; private rest = 0; private here = 1; private up = 0; private lead = 1; private stuck = 0; private flew = false; private sc: { hand: Matrix4; place(r: Riding, dark: number): void; warm?(on: boolean, at: Vector3): void } | null = null; private guest: Guest | null = null; private hi = 0; private hiT = 0; private keep: ((P: Body['poses']['m']) => void) | null = null; private open = 0; private warmth = 0; private lastRide = { x: 0, y: 0, z: 0, yaw: 0, pitch: 0, roll: 0, steer: 0, spin: 0 }; private p = new Vector3(); private m = new Matrix4()
  /** Standing about: how much of it shows, weight on the left (+1) or right foot and where it goes next, a hand on the strap of the pack, a glance to the side; seconds until the next change of each. */ private calm = 0; private weight = 0; private toWeight = 1; private strap = 0; private toStrap = 0; private strapSide = 1; private peek = 0; private peekUp = 0; private nextW = 2.5; private nextP = 2; private stance = new Float32Array(12)
  ms = 0
  /** For tools: called while the shared pose is his. A moment later it belongs to the next man of the crowd. */ probe: (() => void) | null = null
  /** For tools/playtest: how far the lower sole is above (+) or in (-) the ground, metres. NaN in the air. */ gap = NaN; /** The same for a foot that should be standing on it right now. */ held = NaN; /** Which foot, point (heel, ankle, toes), planted (ankle, toes), speed, phase, height of its ground, slope. */ why: number[] = []
  constructor(private ctx: Ctx, private F: Figures, private C: ClipSet, private body: Body, private W: Where, id: number, private own: number, private other = false) {
    if (!other) F.visitor = id      // his shadow is drawn anew in every picture
    this.a = { id, who: 0, sex: 'm', scale: 1, mode: 'walk', x: 0, y: 0, z: 0, yaw: 0, r: .37, speed: 0, want: 0, phase: 0, clip: C.get('walk_b', 'm'), walk: 0, step: 0, s: 0, lane: 0, push: 0, stop: false, grade: 0, lead: null, side: 0, along: 0, clip2: null, mix: 0, t: 0, t2: 0, upper: null, hold: '', pack: 0, phones: false, look: 0, nod: 0, wantLook: 0, wantNod: 0, lookFor: 0, blink: 2, eye: 0, talk: 0, feet: [foot(), foot()], bank: 0, fresh: true, seen: true, fade: 1, gone: false, next: 0, seat: 0, age: 0, group: null }
  }
  // ---- the same legs for a real person
  static guest(ctx: Ctx, F: Figures, C: ClipSet, body: Body): Hero { const h = new Hero(ctx, F, C, body, null as unknown as Where, -1, -1, true); h.warmth = 40; return h }
  take(g: Guest, W: Where, phase: number): void {
    const a = this.a; this.guest = g; this.W = W; this.own = g.own; a.id = g.row; a.phase = phase; a.look = a.nod = a.grade = this.v = this.yawV = this.lean = this.tilt = this.up = this.hi = this.calm = this.strap = this.weight = this.stuck = 0; this.flew = this.seen = false; this.here = 1; this.sc = null; this.open = g.riding ? 1 : 0; this.wear(g.season)
  }
  leave(): void { this.guest = null; this.sc = null }
  /** Out of the picture for a moment: the feet begin anew. */
  unseen(): void { this.seen = false }
  ride(m: NonNullable<Hero['sc']> | null): void { this.sc = m; if (!m) this.open = 0 }
  get folding(): boolean { return this.open > .01 }
  /** A rider at ease, stored for all who ride far off. */
  static seat(ctx: Ctx, F: Figures, C: ClipSet, body: Body, sex: 'm' | 'f'): number {
    const h = Hero.guest(ctx, F, C, body); let row = 0; h.keep = P => { row = F.store(P) }; h.a.sex = sex; Object.assign(h.lastRide, { x: 0, y: 0, z: 0, yaw: 0 }); h.W = { ride: { v: 7, yaw: Math.PI, steer: 0, roll: 0, pitch: 0, dist: 0, push: 0, y: 0 }, air: false, vy: 0, look: 0, up: 0, wave: 0 } as unknown as Where; h.rider(h.a, 0, 0, 1); return row
  }
  private wear(season: string): void {
    if (this.guest) { const g = this.guest, a = this.a; g.wear(season); this.season = season; this.who = g.body; a.who = g.head; a.sex = g.sex; a.scale = g.scale; a.pack = g.pack; a.fresh = true; return }
    const o = OUTFIT[season] ?? OUTFIT.a, F = this.F, a = this.a, who = F.people.findIndex(p => p.name === o.name), head = F.people.findIndex(p => p.name === HEAD), p = F.people[who], me = F.people[head], k = 1 / F.mean; this.season = season; if (who < 0 || head < 0) return
    this.who = who; a.who = head; a.sex = p.sex; dress(F, head, a.id, rng(7)); dress(F, who, this.own, rng(7)); equip(F, a.id, rng(7)); if (who !== head) {      // his own neck and hands on the body of somebody else: each brought to the colour of the same part of him, and to the tone his face has now. Hands are not faces: by the ratio of the two faces they came out twice too bright, and orange
      const mine = F.tone(a.id, Reg.skin), to = (r: Reg, his: number[], theirs: number[]) => F.tint(this.own, r, his.map((v, i) => Math.min(6, v / Math.max(theirs[i], .01)) * mine[i])); to(Reg.skin, me.skin, p.skin); to(Reg.hand, me.means.hand ?? me.skin, p.means.hand ?? p.skin) }
    if (o.top && p.modes.top === 'tint') F.tint(this.own, Reg.top, F.palette[o.top], k); if (o.bottom && p.modes.bottom === 'tint') F.tint(this.own, Reg.bottom, F.palette[o.bottom], k); if (o.shoe) F.tint(this.own, Reg.shoe, typeof o.shoe === 'string' ? F.palette[o.shoe] : o.shoe, k); F.tint(a.id, Slot.pack, F.palette[o.pack]); { const m = me.strand ?? me.hair; F.tint(a.id, Slot.spare, m.map((v, i) => (v * .75 + me.hair[i] * .25) * LIGHTEST)) } a.fresh = true
  }

  /** Between Figures.begin() and end(). */
  draw(_dt: number, season: string, px: number): void {
    const W = this.W, dt = W.dt; if (!this.other && W.wave) W.wave = Math.max(0, W.wave - dt); this.scoot(dt); if (!W.on || W.fade <= .01) { this.seen = false; return } const t0 = performance.now(), a = this.a, F = this.F, B = this.body.B; if (!(season in OUTFIT)) season = 'a'; const next = !this.guest && season !== this.season; if (this.guest && season !== this.season) this.wear(season); this.here = clamp(this.here + (next ? -dt : dt) / .22, 0, 1); if (next && (this.here <= 0 || this.who < 0)) this.wear(season); if (this.who < 0) return; const fade = W.fade * this.here   // changes clothes in a short dissolve
    if (!this.seen || Math.hypot(W.x - this.last.x, W.z - this.last.z) > 2.5) { a.fresh = true; this.last.x = W.x; this.last.z = W.z; a.yaw = W.face; this.yawV = this.v = 0 } this.seen = true
    const mx = W.x - this.last.x, mz = W.z - this.last.z, went = Math.hypot(mx, mz), wants = Math.hypot(W.vx, W.vz), vWas = this.v
    // Held up by something he cannot get onto: whoever does not get on stands, with both feet down, whatever the key says.
    const real = dt > 1e-4 ? went / dt : 0; this.stuck = W.air || W.ride || real > (this.stuck > .1 ? .3 : Math.max(.12, wants * .15)) ? 0 : this.stuck + dt; const v = this.stuck > .1 ? 0 : wants; /* until he really gets on: the body gives up pushing and tries again several times a second */  this.last.x = W.x; this.last.z = W.z
    this.v += (Math.min(v, 9) - this.v) * (1 - Math.exp(-dt / .05)); const sp = this.v
    // The body turns the way it goes: a spring without overshoot, quicker at a standstill than at a run.
    if (W.ride) { W.face = Math.PI - W.ride.yaw; a.yaw = wrap(a.yaw + wrap(W.face - a.yaw) * (1 - Math.exp(-dt / .05))); this.yawV = 0 } else if (v > .3) W.face = Math.atan2(W.vx, W.vz)
    if (dt > 1e-4 && !W.ride) { const w = sp > 2.8 ? 11 : 13, n = Math.max(1, Math.ceil(dt / .008)), h = dt / n; for (let i = 0; i < n; i++) { this.yawV += (wrap(W.face - a.yaw) * w * w - 2 * w * this.yawV) * h; a.yaw = wrap(a.yaw + this.yawV * h) } }
    if (W.ride) return this.rider(a, dt, px, fade)
    a.x = W.x; a.z = W.z; a.base = W.air || (this.guest && this.guest.lod > 1) ? undefined : W.ground; a.reach = W.climb; a.wall = W.wall; a.speed = sp; a.y = W.y
    if (dt > 1e-4) a.grade += (clamp(W.slope, -.5, .5) - a.grade) * (1 - Math.exp(-6 * dt))

    // Legs: two recorded gaits next to each other in speed, led by one phase that counts from the touch of the left foot, over a standing pose.
    const P = this.body.poses[a.sex], g = (n: string) => this.C.get(n, a.sex), own = (c: Clip) => c.dist * c.fps / c.frames, ph = (c: Clip, p: number) => frac(p + (c.plant ? c.plant[0][0] : 0))
    const L = [g('walk_b'), g('walk_fast2'), g('run_a')]; let i = sp < own(L[1]) ? 0 : 1; const lo = L[i], hi = L[i + 1], mix = i ? smooth(sp, own(lo) + .15, own(hi) - .1) : smooth(sp, own(lo), own(hi)), idle = 1 - smooth(sp, .12, .95), c = mix > .5 ? hi : lo
    const dist = lo.dist + (hi.dist - lo.dist) * mix, open = 1 + (OPEN - 1) * smooth(sp, own(L[2]), 4.6), stride = Math.max(.7, dist * (1 - .45 * idle) * open) * a.scale
    a.phase = frac(a.phase + went / stride * (W.air ? .25 : 1)); a.t += dt
    sample(P, lo, ph(lo, a.phase) * lo.frames); if (mix > 0) sample(P, hi, ph(hi, a.phase) * hi.frames, mix); if (idle > 0) sample(P, g('idle_a'), a.t * g('idle_a').fps, idle); hands(P, idle > .5 ? g('idle_a') : c)
    // Weight: into the start, back at the stop, inwards in a turn, forward uphill.
    if (dt > 1e-4) { const acc = clamp((sp - vWas) / Math.max(dt, .008), -14, 14); this.lean += (clamp(acc * .012, -.09, .11) + clamp(a.grade * .22, -.06, .1) + smooth(sp, 3, 5) * .05 - this.lean) * (1 - Math.exp(-dt / .12)); this.tilt += (clamp(-this.yawV * sp * .012, -.12, .12) - this.tilt) * (1 - Math.exp(-dt / .1)) }
    const calm = this.about(P, dt, idle > .5 && !W.air); turn(P, B.spine1, this.lean * .6, 0, this.tilt * .5); turn(P, B.chest, this.lean * .4, 0, this.tilt * .5)
    // The head goes ahead of the body into a turn and, at rest, looks where the visitor looks.
    const to = wrap(W.look - a.yaw), side = clamp((Math.abs(to) < 2 ? clamp(to, -1.05, 1.05) : 0) + this.peek * calm, -1.15, 1.15), k = 1 - Math.exp(-(sp > .3 ? 6 : 3.2) * dt); a.look += (side * (sp > .3 ? .55 : .8) - a.look) * k; a.nod += (clamp(-W.up * .6, -.25, .3) + this.peekUp * calm - a.nod) * k
    turn(P, B.chest, 0, a.look * .14, 0); turn(P, B.neck, a.nod * .4, a.look * .36, 0); turn(P, B.head, a.nod * .6, a.look * .5, 0)
    this.leap(P, sp, dt); solve(P); if (this.strap * calm > .01) this.hang(P, this.strap * calm); this.greet(P, dt)
    if (open > 1.001) for (const n of [B.footL, B.footR]) for (const j of [n, n + 1]) P.p[j * 3 + 2] *= open
    // Feet stay where they come down.
    a.clip = c; const keep = a.phase; a.phase = ph(c, keep); if (W.air) { for (const f of a.feet) { f.a = f.t = false; f.ox *= .8; f.oz *= .8; f.h = f.h0 = a.y } this.rest = .1; this.flew = true } else if (this.flew) { this.flew = false; tread(a.x, a.y, a.z, 3, !this.other, true); for (const f of a.feet) f.h = f.h0 = a.y }
    if (W.air) { /* nothing to stand on */ } else if (sp > .06) { this.rest = 0; this.body.plant(a, P, Math.max(dt, 1e-4)) } else this.stand(a, P, dt); a.phase = keep
    if (W.air || this.other) this.gap = this.held = NaN; else { const c1 = Math.cos(a.yaw), s1 = Math.sin(a.yaw); let g = 9, held = NaN; for (const [i, f] of [B.footL, B.footR].entries()) { let s = 9, w = 0, n = 0; for (const [j, rest, back] of [[f, P.rig.ankle, .05], [f, P.rig.ankle, 0], [f + 1, P.rig.rest[(f + 1) * 3 + 1], 0]]) { const x = P.p[j * 3], z = P.p[j * 3 + 2] - back; n++; const G = this.ctx.heightAt(a.x + (c1 * x + s1 * z) * a.scale, a.z + (-s1 * x + c1 * z) * a.scale, W.ground + 1.1); if (G < W.ground - 1 || G > W.ground + .95) continue /* over a wall or a post: nothing to measure against. The ruler starts at the walking body, high enough for every tread in reach: from the drawn figure it found the ground under the stairs */; const q = a.y + (P.p[j * 3 + 1] - rest) * a.scale - G; if (q < s) { s = q; w = n } } if (s < g) { g = s; this.why = [i, w, +a.feet[i].a, +a.feet[i].t, +sp.toFixed(2), +a.phase.toFixed(2), +(a.feet[i].h - a.y).toFixed(2), +a.grade.toFixed(2)] } if (a.feet[i].a || a.feet[i].t || sp <= .06) held = Number.isNaN(held) || Math.abs(s) > Math.abs(held) ? s : held } this.gap = g > 8 ? NaN : g; this.held = held > 8 ? NaN : held }
    this.probe?.(); this.body.face(a, P, dt)
    const row = F.row(P, this.C.count); if (row >= 0) { const G = this.guest, lod = G ? G.lod : px * 1.75 / Math.max(.6, W.away) > 250 ? 0 : 1; F.person(a.who, lod, a.x, a.y, a.z, a.yaw, a.scale, row, a.id, fade, this.who, this.own); if (G ? G.pack >= 0 : true) F.item(F.gear.pack[G ? G.pack : 0][this.who] ?? F.gear.pack[0][a.who], Slot.pack, lod, a.x, a.y, a.z, a.yaw, a.scale, row, a.id, fade); if (G) F.item(F.gear.phones[a.who], Slot.phones, lod, a.x, a.y, a.z, a.yaw, a.scale, row, a.id, fade); else F.item(F.gear.locks, Slot.spare, 0, a.x, a.y, a.z, a.yaw, a.scale, row, a.id, fade) } a.fresh = false; this.ms += (performance.now() - t0 - this.ms) * .05
  }

  /** The scooter itself: unfolds where he stands, folds away where he left it. Drawn in first person too. */
  private scoot(dt: number): void {
    const W = this.W, R = W.ride, L = this.lastRide; if (this.other && !this.sc) { if (R) { L.x = W.x; L.z = W.z; L.y = R.y; L.yaw = Math.PI - R.yaw; L.pitch = -R.pitch; L.roll = R.roll; L.steer = -R.steer } return } this.sc ??= new Scooter(this.ctx); if (this.warmth < 40) { this.warmth++; if (!R) { this.sc.warm?.(this.warmth < 40, this.p.set(W.x, W.y + .5, W.z)); return } } this.open = clamp(this.open + (R ? dt / .32 : -dt / .26), 0, 1)
    if (R) { L.x = W.x; L.z = W.z; L.y = R.y; L.yaw = Math.PI - R.yaw; L.pitch = -R.pitch; L.roll = R.roll; L.steer = -R.steer; L.spin = R.dist / WHEEL }
    const o = this.open, g = this.ctx.globals, wet = g.uWet.value; this.sc.place({ ...L, open: o * o * (3 - 2 * o), fade: 1 }, Math.max(g.uNight.value, smooth(.22 - g.uSunDir.value.y, 0, .2), wet > .5 ? .5 : 0))
  }
  /** Standing on it: left foot ahead, right foot behind and turned out, hands on the grips. */
  private rider(a: Agent, dt: number, px: number, fade: number): void {
    const W = this.W, R = W.ride!, F = this.F, C = this.C, B = this.body.B, P = this.body.poses[a.sex], L = this.lastRide, idle = C.get('idle_a', a.sex), hold = C.get('umbrella', a.sex), k = 1 / a.scale; a.t += dt; a.x = L.x; a.y = L.y; a.z = L.z; a.speed = R.v; this.v = 0; this.gap = this.held = NaN
    const g = clamp(R.push / 7 + .3 * Math.min(1, Math.abs(R.v) / 16.7), -1, 1), hop = W.air ? clamp(W.vy * .05, -.08, .1) : 0; this.lean += (g - this.lean) * (1 - Math.exp(-dt / .12)); this.up += ((W.air ? 1 : 0) - this.up) * (1 - Math.exp(-dt / .07))
    sample(P, idle, a.t * idle.fps); hands(P, hold, 1); P.q.set(P.q.subarray((C.body + 15) * 4, (C.body + 30) * 4), C.body * 4); for (let i = C.body; i < C.body + 15; i++) { P.q[i * 4 + 1] *= -1; P.q[i * 4 + 2] *= -1 }      // the right fist, mirrored
    const bend = .035 + .03 * Math.min(1, Math.abs(R.v) / 12) + .22 * Math.abs(L.roll) + .02 * Math.max(0, g)      // how deep the knees are, metres
    turn(P, B.pelvis, .12 + this.lean * .1 + bend * 1.2, .3, -L.roll * .3); turn(P, B.spine1, .05 + this.lean * .1, -.16, -L.roll * .3); turn(P, B.chest, .03, -.12, -L.roll * .2)
    const to = wrap(W.look - a.yaw), side = Math.abs(to) < 2 ? clamp(to, -1, 1) : 0; a.look += (side * .7 + R.steer * -.5 - a.look) * (1 - Math.exp(-6 * dt)); a.nod += (clamp(-W.up * .4, -.2, .2) - .04 - a.nod) * (1 - Math.exp(-5 * dt)); turn(P, B.neck, a.nod * .4 - .08 - bend * .6, a.look * .45, -L.roll * .1); turn(P, B.head, a.nod * .6 - .08 - bend * .6, a.look * .55, -L.roll * .1)
    P.root[1] += (DECK - .035 - bend - .05 * Math.max(0, -this.lean) - .05 * this.up + hop * .3) * k; P.root[0] += .005; P.root[2] = P.root[2] * .3 + (-.1 - .05 * this.lean - bend * .7) * k
    // everything leans with the scooter about the line of its wheels
    const Q = this.m.makeRotationFromEuler(new Euler(L.pitch, 0, L.roll, 'YXZ')), v = this.p.set(P.root[0], P.root[1], P.root[2]).applyMatrix4(Q); P.root[0] = v.x; P.root[1] = v.y; P.root[2] = v.z; turn(P, B.pelvis, L.pitch, 0, L.roll); solve(P)
    const ankle = P.rig.ankle; for (const [f, x, z] of [[B.footL, .03, .1], [B.footR, -.028, -.2]] as const) { v.set(x * k, DECK * k + ankle, z * k).applyMatrix4(Q); this.body.leg(P, f, v.x, v.y, v.z, 0) }
    // Grips from the scooter's own matrices, seen from the rider.
    const wave = this.lift(dt), inv = new Matrix4().makeRotationY(a.yaw).setPosition(a.x, a.y, a.z).invert(), held = this.sc?.hand ?? bar(L), ends = [1, -1].map(s => new Vector3(s * GRIP.x, GRIP.y, GRIP.z).applyMatrix4(held).applyMatrix4(inv).multiplyScalar(k)); for (const s of [1, -1]) {
      const [arm, fore, hand] = s > 0 ? [B.armL, B.foreL, B.handL] : [B.armR, B.foreR, B.handR]; grasp(P, C, s, arm, fore, hand, v.copy(ends[s > 0 ? 0 : 1]), ends[s > 0 ? 1 : 0]); if (s < 0 && wave > .01) this.greet(P, 0, v)
    }
    solve(P, C.count, C.body); if (this.keep) return this.keep(P); this.body.face(a, P, dt); a.fresh = true; for (const f of a.feet) { f.a = f.t = false; f.ox = f.oz = 0; f.h = f.h0 = a.y }
    const row = F.row(P, C.count); if (row >= 0) { const G = this.guest, lod = G ? G.lod : px * 1.75 / Math.max(.6, W.away) > 250 ? 0 : 1; F.person(a.who, lod, a.x, a.y, a.z, a.yaw, a.scale, row, a.id, fade, this.who, this.own); if (G ? G.pack >= 0 : true) F.item(F.gear.pack[G ? G.pack : 0][this.who] ?? F.gear.pack[0][a.who], Slot.pack, lod, a.x, a.y, a.z, a.yaw, a.scale, row, a.id, fade); if (G) F.item(F.gear.phones[a.who], Slot.phones, lod, a.x, a.y, a.z, a.yaw, a.scale, row, a.id, fade); else F.item(F.gear.locks, Slot.spare, 0, a.x, a.y, a.z, a.yaw, a.scale, row, a.id, fade) }
  }

  /** Turns the palm of the waving hand to the front and the fingers up, radians. */ static palm = [2.95, 0, -.45]
  /** How far up the waving hand is, 0 to 1. */
  private lift(dt: number): number { const up = this.W.wave > 0; this.hi = clamp(this.hi + (up ? dt / .32 : -dt / .4), 0, 1); this.hiT = this.hi ? this.hiT + dt : 0; return this.hi }
  /** A raised right hand, beside the head, that swings to and fro from the elbow. from: where the hand would be otherwise (on the grip); none: where it is. */
  private greet(P: Body['poses']['m'], dt: number, from: Vector3 | null = null): void {
    const k = from ? this.hi : this.lift(dt); if (k < .01) return; const B = this.body.B, C = this.C, p = P.p, e = k * k * (3 - 2 * k), h = B.handR * 3, s = B.armR * 3, x0 = from ? from.x : p[h], y0 = from ? from.y : p[h + 1], z0 = from ? from.z : p[h + 2], swing = Math.sin(this.hiT * 9.5) * smooth(k, .6, 1), mid = Math.sin(e * Math.PI) * .1
    const x = p[s] - .17 - swing * .1, y = p[s + 1] + .4 - Math.abs(swing) * .02, z = p[s + 2] + .16; reach(P, B.armR, B.foreR, B.handR, x0 + (x - x0) * e - mid, y0 + (y - y0) * e, z0 + (z - z0) * e + mid, -.8, -.5, -.25)
    const n = B.handR * 4; for (let i = 0; i < 3; i++) P.q[n + i] *= 1 - e; P.q[n + 3] = Math.sqrt(Math.max(0, 1 - P.q[n] ** 2 - P.q[n + 1] ** 2 - P.q[n + 2] ** 2)); solve(P, B.handR + 1, B.handR); tilt(P, B.handR, 0, Hero.palm[0] * e, 0); tilt(P, B.handR, Hero.palm[1] * e, 0, (Hero.palm[2] + swing * -.25) * e)
    const open = C.get('idle_a', P.rig.sex).hands, at = (C.body + 15) * 4; for (let i = 0; i < 60; i++) P.q[at + i] = from ? P.q[at + i] + (open[60 + i] - P.q[at + i]) * e : open[60 + i]; for (let i = 0; i < 15; i++) { let L = 0; for (let j = 0; j < 4; j++) L += P.q[at + i * 4 + j] ** 2; L = Math.sqrt(L) || 1; for (let j = 0; j < 4; j++) P.q[at + i * 4 + j] /= L } solve(P, C.count, C.body)
  }

  /** Off the ground: arms help, knees come up at the top and the legs reach down again before landing. From a run one leg leads. */
  private leap(P: Body['poses']['m'], sp: number, dt: number): void {
    const W = this.W, B = this.body.B; if (W.air && this.up < .05) this.lead = this.a.phase < .5 ? 1 : -1
    this.up += ((W.air ? 1 : 0) - this.up) * (1 - Math.exp(-dt / (W.air ? .055 : .075))); const k = this.up; if (k < .01) return
    const tuck = clamp(1 - Math.abs(W.vy) / 3.6, 0, 1), run = smooth(sp, 1.6, 4), rise = W.vy > 0 ? 1 : 0
    for (const s of [1, -1]) {
      const L = s > 0 ? 'L' : 'R', first = s === this.lead, thigh = (1 - run) * (-.18 - .62 * tuck) + run * (first ? -.75 - .25 * tuck : .28), calf = (1 - run) * (.3 + .95 * tuck) + run * (first ? .75 : .55 + .35 * tuck)
      turn(P, B['thigh' + L], thigh * k, 0, 0); turn(P, B['calf' + L], calf * k, 0, 0); turn(P, B['foot' + L], (.28 + .2 * rise) * k, 0, 0)
      turn(P, B['arm' + L], (first ? .35 * run : -.45) * k, 0, s * (.2 + .12 * tuck) * (1 - .5 * run) * k); turn(P, B['fore' + L], -.35 * k, 0, 0)
    }
    turn(P, B.spine1, (.1 + .1 * tuck) * k, 0, 0)
  }

  /** Nobody stands like a post: the weight goes from one leg to the other every few seconds, the hip on that side comes up, the other knee gives; now and then a hand goes to the strap, or he looks about. The feet stay where they are (stance). */
  private about(P: Body['poses']['m'], dt: number, still: boolean): number {
    const B = this.body.B, p = P.p, S = this.stance; this.calm += ((still ? 1 : 0) - this.calm) * (1 - Math.exp(-dt / (still ? .5 : .09))); if (this.calm < .004) { this.calm = 0; this.nextW = 1.6; this.nextP = 1.5; this.toStrap = this.peek = this.peekUp = 0; return 0 }
    const ease = (v: number, to: number, t: number) => v + (to - v) * (1 - Math.exp(-dt / t))
    if ((this.nextW -= dt) < 0) { this.toWeight = -this.toWeight * (.75 + Math.random() * .25) || 1; this.toWeight = Math.sign(this.toWeight) * Math.max(.7, Math.abs(this.toWeight)); this.nextW = 4 + Math.random() * 5; if (this.toStrap) this.toStrap = 0; else if (Math.random() < .5) { this.toStrap = 1; if (this.strap < .05) this.strapSide = Math.random() < .5 ? 1 : -1 } }
    if ((this.nextP -= dt) < 0) { if (this.peek) { this.peek = this.peekUp = 0; this.nextP = 2 + Math.random() * 5 } else { this.peek = (Math.random() < .5 ? -1 : 1) * (.25 + Math.random() * .5); this.peekUp = (Math.random() - .6) * .14; this.nextP = 1 + Math.random() * 1.6 } }
    this.weight = ease(this.weight, this.toWeight, .45); this.strap = ease(this.strap, this.toStrap, .3); const k = this.calm, w = this.weight * k
    solve(P, this.C.body); for (const [i, f] of [B.footL, B.footR].entries()) for (let j = 0; j < 6; j++) S[i * 6 + j] = p[f * 3 + j]
    P.root[0] += .042 * w; P.root[1] -= .008 * k + .006 * Math.abs(w); turn(P, B.pelvis, 0, -.05 * w, .055 * w); turn(P, B.spine1, 0, .03 * w, -.075 * w); turn(P, B.chest, .015 * k, .02 * w, -.005 * w); turn(P, B.neck, 0, 0, .025 * w)
    turn(P, B.foreL, -.16 * k, 0, 0); turn(P, B.foreR, -.12 * k, 0, 0); return k
  }
  /** A hand on the strap of the pack, at the height of the breast. */
  private hang(P: Body['poses']['m'], k: number): void {
    const B = this.body.B, C = this.C, p = P.p, q = P.q, s = this.strapSide, [arm, fore, hand] = s > 0 ? [B.armL, B.foreL, B.handL] : [B.armR, B.foreR, B.handR], c = B.chest * 3, e = k * k * (3 - 2 * k), y = p[arm * 3 + 1] - .1, x = p[c] + s * .118, z = p[arm * 3 + 2] + .115, h = hand * 3, mid = Math.sin(e * Math.PI) * .06
    reach(P, arm, fore, hand, p[h] + (x - p[h]) * e + s * mid, p[h + 1] + (y - p[h + 1]) * e, p[h + 2] + (z - p[h + 2]) * e + mid, s * .45, -1, -.1)
    // a straight wrist and a closed hand
    const n = hand * 4; for (let i = 0; i < 3; i++) q[n + i] *= 1 - e; q[n + 3] = Math.sqrt(Math.max(0, 1 - q[n] ** 2 - q[n + 1] ** 2 - q[n + 2] ** 2)); const fist = C.get('umbrella', P.rig.sex).hands, at = (C.body + (s > 0 ? 0 : 15)) * 4
    if (e > .3) for (let i = 0; i < 15; i++) { const f = (e - .3) / .7; let L = 0; for (let j = 0; j < 4; j++) { const v = fist[60 + i * 4 + j] * (s > 0 && (j === 1 || j === 2) ? -1 : 1), o = at + i * 4 + j; q[o] += (v - q[o]) * f; L += q[o] ** 2 } L = Math.sqrt(L) || 1; for (let j = 0; j < 4; j++) q[at + i * 4 + j] /= L }
    solve(P, hand + 1, hand); solve(P, C.count, C.body)
  }

  /** Come to a stop: the feet that were left in mid stride are drawn in, one short step each, and then stand on the ground below them. */
  private stand(a: Agent, P: Body['poses']['m'], dt: number): void {
    const B = this.body.B, s = Math.sin(a.yaw), c = Math.cos(a.yaw), p = P.p, R = P.rig, max = (R.thigh + R.shin) * .998, want: number[] = []; let drop = 0; this.rest += dt
    for (let i = 0; i < 2; i++) {
      const f = a.feet[i], fo = i ? B.footR : B.footL, th = fo - 2, S = this.calm ? this.stance : null, o = i * 6, x = S ? S[o] : p[fo * 3], y = S ? S[o + 1] : p[fo * 3 + 1], z = S ? S[o + 2] : p[fo * 3 + 2], tx = S ? S[o + 3] : p[fo * 3 + 3], tz = S ? S[o + 5] : p[fo * 3 + 5], go = this.rest > (i ? .11 : .02), q = go ? Math.exp(-dt / .055) : 1, ux = (c * (tx - x) + s * (tz - z)) * 1.06, uz = (-s * (tx - x) + c * (tz - z)) * 1.06, fit = a.base !== undefined ? this.body.fit(a, a.x + c * x + s * z, a.z - s * x + c * z, ux, uz, true) / (Math.hypot(ux, uz) || 1) : 0, gx = ux * fit, gz = uz * fit      // no toes in the next step or in a wall
      if (a.fresh) { f.ox = gx; f.oz = gz } else if (!go && f.px !== undefined) { f.ox = f.px - (a.x + c * x + s * z); f.oz = f.pz! - (a.z - s * x + c * z); if (a.base !== undefined) { const n = Math.hypot(ux, uz) || 1, e = this.body.fit(a, f.px, f.pz!, ux, uz, true) * (1 - Math.exp(-dt / .025)); f.ox += ux / n * e; f.oz += uz / n * e } }      // stands where it stood until it is its turn, whatever the pose does
      f.ox = gx + (f.ox - gx) * q; f.oz = gz + (f.oz - gz) * q; f.a = f.t = false; const wx = a.x + c * x + s * z + f.ox, wz = a.z - s * x + c * z + f.oz; f.px = wx; f.pz = wz; const h = this.rest < 1 || a.fresh ? a.base !== undefined ? this.body.floor(a, wx, wz) : this.body.under(wx, wz, a.y + .5, (c * (tx - x) + s * (tz - z)) * 1.06, (-s * (tx - x) + c * (tz - z)) * 1.06) : f.h; f.h = a.fresh ? h : f.h + (h - f.h) * (1 - Math.exp(-14 * dt)); f.h0 = f.h
      const lx = x + c * f.ox - s * f.oz, lz = z + s * f.ox + c * f.oz, ly = y + clamp(f.h - a.y, -.45, .45) + (go ? Math.min(.05, Math.hypot(f.ox - gx, f.oz - gz) * .35) : 0); want.push(lx, ly, lz); const hx = p[th * 3] - lx, hz = p[th * 3 + 2] - lz; drop = Math.max(drop, p[th * 3 + 1] - ly - Math.sqrt(Math.max(.01, max * max - hx * hx - hz * hz)))
    }
    if (drop > 0) { drop = Math.min(drop, .3); for (let b = 0; b < P.set.count; b++) p[b * 3 + 1] -= drop }
    for (let i = 0; i < 2; i++) this.body.leg(P, i ? B.footR : B.footL, want[i * 3], want[i * 3 + 1], want[i * 3 + 2], 0)
  }
}
