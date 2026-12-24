// The real people on the quad. They come from net/link.ts as moments, are drawn with the crowd's own figures and walk with the visitor's own legs (hero.ts), and for each of them a computer person steps aside.
// What may never happen: that the picture costs more than it did with computer people alone. So triangles are counted, not heads (plan()).
import type { Ctx } from '../../../core/types'
import { hero, type Hero as Where } from '../../../core/controls/hero'
import type { Ride } from '../../../core/controls/ride'
import * as THREE from 'three'
import { company } from '../../../net/company'
import { Link } from '../../../net/link'
import type { Play } from '../../../net/play'
import { AIR, FOOT, HOP, RIDE, type Say } from '../../../net/wire'
import { clamp, wrap, TINY, type Agent } from '../agent'
import type { Crowd } from '../crowd'
import { Slot } from '../figures'
import type { LampShadow } from '../lamp-shadow'
import { Hero, type Guest } from '../hero'
import { Fleet, type Machine } from './fleet'
import { clothe, lookOf, type Look } from './look'
import { mini } from './mini'

/** How many are drawn with legs of their own at most, and the triangles that people may have however empty the place is, without the visitor's own figure. */
const LEGS = 26, FLOOR = 45000
/** What a form of somebody costs, roughly: 0 fine, 1, 2, 3 far, 4 smallest. The scooter comes on top. */
const COST = [11400, 4000, 1600, 500, 175]
/** A row of the picture this many pixels high asks for this form (crowd.ts has the same numbers). */
const wish = (q: number) => q > 270 ? 0 : q > 105 ? 1 : q > 36 ? 2 : q > 24 ? 3 : 4

type Rider = Pick<Ride, 'v' | 'yaw' | 'steer' | 'roll' | 'pitch' | 'dist' | 'push' | 'y'>
class Person implements Guest {
  x = 0; y = 0; z = 0; yaw = 0; v = 0; pose = FOOT; phase = Math.random(); fade = 0; here = true; seen = false; fresh = true; q = 0; d = 1e9; lod = 4; form = 4; rank = 0; want = 4; next = 4; turned = -9; check = Math.random(); jumps = 0
  /** Set apart from somebody who stands in the same spot, metres, only in this visitor's picture. */ ox = 0; oz = 0
  head: number; body: number; sex: Look['sex']; scale: number; pack: number; season = ''; hero: Hero | null = null; machine: Machine | null = null; ride: Rider = { v: 0, yaw: 0, steer: 0, roll: 0, pitch: 0, dist: 0, push: 0, y: 0 }; W: Where; private rate = 0; private wrong = 0
  agent: Agent
  constructor(readonly id: number, readonly look: Look, public play: Play, private F: Crowd['F'], readonly row: number, readonly own: number, wall: Where['wall']) {
    this.head = look.head; this.body = look.autumn; this.sex = look.sex; this.scale = look.scale; this.pack = look.pack
    this.W = { on: true, x: 0, y: 0, z: 0, ground: 0, climb: .42, wall, vx: 0, vz: 0, air: false, vy: 0, ride: null, dt: 0, face: 0, look: 0, up: 0, slope: 0, fade: 1, away: 3, others: [], wave: 0 }
    this.agent = { id: row, mode: 'walk', lead: null, x: 0, y: 0, z: 0, yaw: 0, speed: 0 } as unknown as Agent      // as much of an agent as people need to go round somebody
  }
  wear(season: string): void { const s = season === 'w' ? 'w' : 'a'; if (s === this.season) return; this.season = s; this.body = s === 'w' ? this.look.winter : this.look.autumn; clothe(this.F, this.look, this.body, this.row, this.own) }
  get riding(): boolean { return this.pose === RIDE || this.pose === HOP }

  /** One frame of their way. */
  step(ctx: Ctx, now: number, dt: number, cx: number, cz: number): void {
    const p = this.play.update(now, dt), W = this.W, first = this.fresh, x = p.x + this.ox, z = p.z + this.oz; if (this.play.jumps !== this.jumps) { this.jumps = this.play.jumps; this.fade = 0; this.fresh = true; this.ox = this.oz = 0 }
    const wasY = W.y, wasG = W.ground; this.d = Math.hypot(x - cx, z - cz); this.x = W.x = x; this.z = W.z = z; this.pose = p.pose; this.v = p.v; const air = p.pose === AIR || p.pose === HOP, sp = Math.hypot(p.vx, p.vz)
    // On what is drawn here, not on what somebody claims: near by the ground is looked up in every frame, further off now and then. Their own height only says which storey it is.
    let g = W.ground; if (this.fresh || first) { g = ctx.heightAt(x, z, p.y + .6); this.wrong = 0 } else if (this.d < 32) { g = ctx.heightAt(x, z, (air ? Math.max(g, p.y) : g) + .47); if (Math.abs(g - p.y) > .75 && !air) { if ((this.wrong += dt) > .5) { g = ctx.heightAt(x, z, p.y + .6); this.wrong = 0 } } else this.wrong = 0 } else { if ((this.check -= dt) < 0) { this.check = .5 + Math.random() * .5; const h = ctx.heightAt(x, z, p.y + .6); this.wrong = h - p.y } g = p.y + clamp(this.wrong, -1.5, 1.5) }
    W.ground = air ? clamp(p.y, g, g + 1.3) : g; W.air = air; W.dt = dt; W.away = this.d; W.vx = p.vx; W.vz = p.vz; const snap = this.fresh || first
    W.y = snap ? W.ground : air ? W.ground : wasY + (W.ground - wasY) * (1 - Math.exp(-dt / (this.riding ? .05 : .09))); if (Math.abs(W.y - W.ground) > .5) W.y = W.ground - Math.sign(W.ground - W.y) * .5; this.y = W.y
    W.vy = air && dt > 0 ? clamp((W.ground - wasG) / dt, -5, 5) : 0; W.slope += ((sp > .3 && !air && dt > 0 && !snap ? clamp((W.ground - wasG) / (sp * dt), -.6, .6) : 0) - W.slope) * (1 - Math.exp(-dt / .14))
    this.yaw = snap ? p.yaw : wrap(this.yaw + wrap(p.yaw - this.yaw) * (1 - Math.exp(-dt / .07))); if (snap || sp < .3) W.face = this.yaw; W.look = this.yaw; W.wave = p.wave ? 1 : 0
    const R = this.ride; if (this.riding) {      // what the bar and the lean did follows from the way
      const y = Math.PI - this.yaw, v = Math.sign(p.v || 1) * sp; if (!W.ride) { R.yaw = y; R.y = W.y; R.roll = R.steer = R.pitch = R.push = this.rate = 0; R.v = v }
      const rate = dt > 0 ? clamp(wrap(y - R.yaw) / dt, -3, 3) : 0; this.rate += (rate - this.rate) * (1 - Math.exp(-dt / .12)); R.push += (clamp(dt > 0 ? (v - R.v) / dt : 0, -9, 9) - R.push) * (1 - Math.exp(-dt / .25)); R.v = v; R.yaw = y; R.dist += v * dt; R.y = W.y
      R.steer = clamp(Math.atan(this.rate * 1.02 / Math.max(1.2, Math.abs(v))) * Math.sign(v || 1), -.6, .6); R.roll += (.244 * Math.tanh(Math.atan(v * this.rate / 9.81) * .6 / .244) - R.roll) * (1 - Math.exp(-dt / .14))
      if (this.d < 40) { const s = Math.sin(R.yaw) * .51, c = -Math.cos(R.yaw) * .51, h = (k: number) => { const f = ctx.heightAt(x + s * k, z + c * k, W.y + .42); return Math.abs(f - g) > .4 ? g : f }; if (!air) R.pitch += (Math.atan((h(1) - h(-1)) / 1.02) - R.pitch) * (1 - Math.exp(-dt / .06)) } W.ride = R as Ride
    } else W.ride = null
    this.phase = (this.phase + sp * dt / (sp > 2.6 ? 1.85 : 1.44) / this.scale) % 1; const a = this.agent; a.x = x; a.y = W.y; a.z = z; a.yaw = this.yaw; a.speed = sp; this.fresh = false
  }
}

/** Everything the others need, made while the visitor walks already, in pieces and with the shaders built aside. Then the line opens. */
export async function join(ctx: Ctx, c: Crowd): Promise<void> {
  const O = new Others(ctx, c); let walks = true; ctx.on('mode', m => { walks = m === 'walk' }); await c.F.small(mini); await ctx.prepare(O.fleet.mesh, O.fleet.pools); c.guests = O; O.link = Link.make(Others.me(() => walks || !!hero.dt))
}

export class Others {
  people = new Map<number, Person>(); /** None until the visitor stands on the quad. */ link: Link | null = null; fleet: Fleet
  /** Those near enough that computer people go round them. */ bodies: Agent[] = []
  /** For the tests. */ stats = { drawn: 0, tris: 0, solo: 0, budget: 0, aside: 0, forms: [0, 0, 0, 0, 0], ms: 0 }
  private near: Person[] = []; private idle: Hero[] = []; private made = 0; private free: number[] = []; private leaving: Person[] = []; private busy = false; private plans = 0; private time = 0; private hidden = 0; private solo = 0; private soloMax = 0; private more = 1.5; private anew = true; private paid = 0; private ride = {} as Record<Look['sex'], number>; private wall: Where['wall'] = (x, z) => hero.wall(x, z); private ball = new THREE.Sphere(); private spent = 0; private px = 0

  constructor(private ctx: Ctx, private c: Crowd) { this.fleet = new Fleet(ctx); for (const s of ['m', 'f'] as const) { this.ride[s] = Hero.seat(ctx, c.F, c.C, c.body, s); c.store(s, 'run_a', 24) } }
  /** What the visitor tells the others. */
  static me(walking: () => boolean): () => Say | null {
    const s: Say = { t: 0, x: 0, y: 0, z: 0, yaw: 0, v: 0, pose: 0, wave: false }
    return () => { if (!walking() || !hero.dt) return null; const h = hero, R = h.ride, sp = Math.hypot(h.vx, h.vz); s.x = h.x; s.y = h.ground; s.z = h.z; s.pose = R ? (h.air ? HOP : RIDE) : h.air ? AIR : FOOT; s.v = R ? R.v : sp; s.yaw = R ? Math.PI - R.yaw : sp > .3 ? Math.atan2(h.vx, h.vz) : h.on ? h.face : h.look; s.wave = h.wave > 0; return s }
  }
  /** Everybody of the crowd is new (another season): whoever has to be away is away at once. */
  renew(): void { this.anew = true }

  /** Before the crowd moves. False: nobody is here and nobody of the crowd is away for them, so there is nothing to do and nothing is done. */
  update(dt: number): boolean {
    this.link?.tick(); const known = this.link?.people ?? NOBODY
    if (!known.size && !this.people.size && !this.hidden) { this.anew = false; if (this.busy) { this.busy = false; this.bodies.length = this.near.length = this.late.length = 0; company.near = Infinity; this.fleet.begin(); this.fleet.end() } return false }
    this.busy = true; const t0 = performance.now(), c = this.ctx.camera.position, F = this.c.F; this.solo = this.paid = 0; this.time += dt
    for (const [id, play] of known) { const p = this.people.get(id); if (p) { if (p.play !== play) { p.play = play; p.jumps = play.jumps } if (!p.here) { p.here = true; const i = this.leaving.indexOf(p); if (i >= 0) this.leaving.splice(i, 1) } } else if (play.known) this.people.set(id, new Person(id, lookOf(F, id), play, F, this.free.pop() ?? this.c.reserve(), this.free.pop() ?? this.c.reserve(), this.wall)) }
    for (const p of this.people.values()) if (p.here && !known.has(p.id)) { p.here = false; this.leaving.push(p) }
    this.bodies.length = this.near.length = 0; const season = this.c.season
    for (const p of this.people.values()) {
      if (p.here) p.step(this.ctx, t0, dt, c.x, c.z); p.wear(season); this.near.push(p); if (p.d < 45 && !p.riding) this.bodies.push(p.agent)
      // They come and go as a slow dissolve; unseen, or as a dot in the distance, at once.
      const quick = !p.seen || p.d > 90 ? 1 : dt / .8; p.fade = clamp(p.fade + (p.here ? quick : -quick), 0, 1)
    }
    for (let i = this.leaving.length - 1; i >= 0; i--) { const p = this.leaving[i]; if (p.fade > 0) continue; this.leaving.splice(i, 1); this.people.delete(p.id); this.settle(p); this.fleet.drop(p.id); this.free.push(p.row, p.own) }
    this.near.sort((a, b) => a.d - b.d); this.apart(dt); if ((this.plans -= dt) < 0 || this.anew) { this.plans = .25; this.aside() } this.plan(); this.spent = performance.now() - t0; return true
  }

  /** Whoever stands in the same spot as the visitor or as each other (everybody begins at the same place) is drawn a step apart. Nobody is moved, nobody is held up. */
  private apart(dt: number): void {
    const n = Math.min(this.near.length, 48), L = this.near; if (!n || L[0].d > 30) return
    for (let i = 0; i < n; i++) {
      const p = L[i]; if (p.d > 30) break; let fx = 0, fz = 0; const push = (x: number, z: number, k: number, room: number) => { let dx = p.x - x, dz = p.z - z, d = Math.hypot(dx, dz); if (d >= room) return; if (d < .02) { const a = p.id * 2.4; dx = Math.sin(a); dz = Math.cos(a); d = 1 } const f = (room - d) / room * k; fx += dx / d * f; fz += dz / d * f }
      const slow = p.v < 1.2 ? 1 : .35; push(hero.x, hero.z, 2.6, .75); for (let j = 0; j < n; j++) if (j !== i && Math.abs(L[j].x - p.x) < .7 && Math.abs(L[j].z - p.z) < .7) push(L[j].x, L[j].z, 1.5, .7)
      const back = fx || fz ? .05 : .5, k = slow * dt * 1.7; let ox = p.ox + clamp(fx, -1, 1) * k - p.ox * back * dt, oz = p.oz + clamp(fz, -1, 1) * k - p.oz * back * dt; const m = Math.hypot(ox, oz); if (m > 2.6) { ox *= 2.6 / m; oz *= 2.6 / m } if (m > .3 && this.wall(p.x - p.ox + ox * 1.15, p.z - p.oz + oz * 1.15)) continue; p.ox = ox; p.oz = oz
    }
  }

  /** The crowd asks for each of its people in view: what would they have cost alone? */
  count(q: number, shown: boolean): void { const k = COST[q > 270 ? 0 : q > 105 ? 1 : q > 36 ? 2 : 3]; this.solo += k; if (shown) this.paid += q < TINY && this.people.size ? COST[4] : k }
  /** Soft shadows by lamplight. */
  shades(L: LampShadow): void { for (const p of this.near) { if (p.q < 70) break; if (p.seen) L.add(p.x, p.y, p.z, 1.75 * p.scale, p.fade) } }

  /** For every real person one of the crowd steps aside, with all who walk or talk with them: the nearest first, but only where nobody sees it happen. */
  private aside(): void {
    const c = this.ctx.camera.position, all = [...this.c.agents, ...this.c.still.people], now = this.anew; this.anew = false; let want = 0; for (const p of this.near) if (p.here && p.d < 260) want++; let have = 0; for (const a of all) if (a.aside) have++; this.hidden = have
    if (have === want || (have > want && have - want < 3 && want)) return
    const D = (a: Agent) => Math.hypot(a.x - c.x, a.z - c.z), unseen = (a: Agent) => now || !a.seen || D(a) > 62, heads = all.filter(a => !a.lead && (!a.group || a.group[0] === a) && !!a.aside === have > want).map(a => ({ a, d: D(a) })).sort((x, y) => x.d - y.d); if (have > want) heads.reverse()
    for (const { a } of heads) { const G = a.group ?? [a]; if (!G.every(unseen) || (have > want && !now && G.some(b => !b.seen && D(b) < 14))) continue; for (const b of G) b.aside = have < want; have += have < want ? G.length : -G.length; if (have > want ? have - want < G.length + 3 : have === want) break }
  }

  /** Who is drawn how finely, until the triangles are used up that the crowd alone would have cost here. In rounds, each from the nearest on: a real figure for as many as possible, then one with a face and headphones, and only what is left makes the nearest finer. All round, not only in view, so that nobody changes when the visitor turns. */
  private plan(): void {
    const px = this.px, L = this.near; let left = this.stats.budget * this.more - L.length * COST[4], legs = LEGS, r = 0
    for (const p of L) { p.rank = r++; p.q = px * 1.75 * p.scale / Math.max(p.d, .5); let f = wish(p.q); if (f > p.form && wish(p.q * 1.1) <= p.form) f = p.form; /* not to and fro at a border */ p.want = p.rank < 3 && p.d < 9 ? Math.min(f, 1) : f; p.next = 4 }
    for (let k = 0; k < 4; k++) {
      const f = 3 - k; let room = left * [.5, .75, .7, 1][k]; for (const p of L) {
        if (p.want > f || p.next !== f + 1) continue; if (f === 2 && legs <= 0) break; const c = COST[f] - COST[f + 1], must = f && p.rank < 3 && p.d < 9      // whoever stands right in front is never a doll
        if (c > room * (p.form <= f ? 1 : .92) && !must) { if (p.form > f) break; continue } room -= c; left -= c; p.next = f; if (f === 2) legs-- }
    }
    // A form is kept for a while: every change is a small jump in the picture.
    for (const p of L) { if (p.next === p.form) continue; if (p.seen && this.time - p.turned < (p.next > p.form ? 4 : 1.2)) continue; p.form = p.next; p.turned = this.time }
  }

  private settle(p: Person): void { const h = p.hero; if (h) { h.leave(); this.idle.push(h); p.hero = null } if (p.machine) { p.machine.free(); p.machine = null } }

  /** After the crowd: those far off in their smallest form. They throw no shadow, or hundreds of them would cost twice. */
  tail(): void { this.c.F.dim(); for (const p of this.late) this.simple(p, p.W.fade, this.dark); this.fleet.end() }
  private late: Person[] = []; private dark = 0
  /** In one piece, with a stored pose. */
  private simple(p: Person, fade: number, dark: number): void {
    const F = this.c.F, C = this.c, s = p.sex, f = p.form, walk = Math.hypot(p.W.vx, p.W.vz), row = p.riding ? this.ride[s] : walk > 2.7 ? C.bank(s + 'run_a') + Math.floor(p.phase * 24) : walk > .25 ? C.bank(s + 'walk_b') + Math.floor(p.phase * 24) : C.bank(s + 'idle_a')
    F.person(p.body, Math.max(3, f), p.x, p.y, p.z, p.yaw, p.scale, row, p.own, fade); if (p.pack >= 0 && f === 3) F.item(F.gear.pack[p.pack][p.body], Slot.pack, 2, p.x, p.y, p.z, p.yaw, p.scale, row, p.row, fade); if (p.riding) this.fleet.put(p.id, p.x, p.y, p.z, p.yaw, dark)
  }

  /** Between Figures.begin() and end(), after the visitor's own figure. */
  draw(dt: number, season: string, px: number, inView: (s: THREE.Sphere) => boolean, shadow: number): void {
    const t0 = performance.now(), F = this.c.F, C = this.c, B = this.ball, g = this.ctx.globals, wet = g.uWet.value, dark = Math.max(g.uNight.value, smooth(.22 - g.uSunDir.value.y, 0, .2), wet > .5 ? .5 : 0), forms = this.stats.forms; forms.fill(0); let n = 0, tris = 0, close = Infinity; this.px = px; const fine = F as { close?: number }; this.fleet.begin(); this.late.length = 0
    for (const p of this.near) {
      B.center.set(p.x, p.y + .9, p.z); B.radius = p.d < 70 ? 1.3 + shadow : 1.6; const vis = p.fade > .01 && inView(B), was = p.seen; p.seen = vis; if (!vis) { if (p.hero && p.form > 2) this.settle(p); if (p.hero) p.hero.unseen(); continue }
      if (fine.close !== undefined) fine.close = Math.min(fine.close, p.d - 8.6)      // figures.ts fetches the finest skin when somebody is within 3.4 m; real people may come at 60 km/h, so from 12 m
      if (p.d < close && p.d > 1) { B.radius = .5; if (inView(B)) close = p.d }
      // Right on top of the visitor's own figure, or of the lens: half there.
      const me = Math.hypot(p.x - hero.x, p.z - hero.z), thin = Math.min(hero.on ? .4 + .6 * smooth(me, .25, .6) : 1, .15 + .85 * smooth(Math.hypot(p.d, this.ctx.camera.position.y - p.y - 1.2), .5, 1.1)), fade = p.fade * thin, f = p.form; forms[f]++; n++; tris += COST[f]
      if (f < 3) {
        if (!p.hero) { const h = this.idle.pop() ?? (this.made < LEGS + 6 ? (this.made++, Hero.guest(this.ctx, F, C.C, C.body)) : null); if (h) { h.take(p, p.W, p.phase); p.hero = h } }
        if (p.riding && !p.machine) { p.machine = this.fleet.take(); if (p.machine) this.fleet.drop(p.id) }
        if (p.hero) { p.lod = f; p.W.fade = fade; p.hero.ride(p.riding || p.hero.folding ? p.machine : null); p.hero.draw(dt, season, px); if (p.machine && !p.riding && !p.hero.folding) { p.machine.free(); p.machine = null } if (p.riding && p.machine) tris += this.fleet.tris[0]; else if (p.riding) this.fleet.put(p.id, p.x, p.y, p.z, p.yaw, dark); continue }
      } else if (p.hero) this.settle(p)
      if (!was) p.phase = Math.random(); if (p.riding) tris += this.fleet.tris[1]; if (f > 3 && p.d > 55) { p.W.fade = fade; this.late.push(p) } else this.simple(p, fade, dark)
    }
    this.dark = dark; this.soloMax = Math.max(this.solo, this.soloMax * Math.exp(-dt / 4)); const S = this.stats, budget = Math.max(FLOOR, this.soloMax) - this.paid; S.budget = Math.max(12000, budget)
    // `more`: how much more than the budget may be dealt out all round, since most of it is out of view. It goes down quickly and up slowly.
    this.more = clamp(this.more + (tris > S.budget ? -dt * .7 : tris < S.budget * .8 ? dt * .15 : 0), .7, 2.2)
    company.near = close; S.drawn = n; S.tris = tris; S.solo = this.solo; S.aside = this.hidden; S.ms += (this.spent + performance.now() - t0 - S.ms) * .05
  }
}
const NOBODY: Map<number, Play> = new Map()
const smooth = (v: number, a: number, b: number) => { v = clamp((v - a) / (b - a), 0, 1); return v * v * (3 - 2 * v) }
