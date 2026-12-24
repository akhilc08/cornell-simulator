// The crowd: who is out at this hour, where they walk, and what is drawn of them. Everybody on campus exists all the time; only those near the camera get a pose of their own.
import * as THREE from 'three'
import type { Ctx, Quality } from '../../core/types'
import { clamp, foot, frac, wrap, TINY, type Agent } from './agent'
import { Body } from './body'
import { hands, sample, solve, Pose, type ClipSet, type Sex } from './clips'
import { LOOSE, Slot, type Figures } from './figures'
import { hero } from '../../core/controls/hero'
import { LampShadow } from './lamp-shadow'
import type { Network } from './network'
import { NO_GRASS, Still, type Spots } from './still'
import { dress, equip, pick, rng, type Rand } from './wardrobe'
import type { Others } from './others'

/** share of the people who are outside, by hour */
const HOURS = [[0, .05], [2, .015], [5.5, .015], [7, .13], [8, .45], [9, .75], [10, .9], [12, 1], [13.5, 1], [15.5, .92], [17, .85], [18.5, .6], [20, .36], [22, .22], [24, .05]]
const LIMIT: Record<Quality, number> = { low: 220, medium: 420, high: 640, ultra: 900 }
/** stored phases of one stride for the far crowd */
const PH = 24
/** hair that would go through a backpack */
const LONG_HAIR = new Set(['Female_Adult_15'])

/** Things that stand in the middle of a mapped way: x, z, radius. People go round them. A. D. White on his steps. */
const ROUND: [number, number, number][] = [[95.65, -165.56, 3.2]]

export class Crowd {
  agents: Agent[] = []; still: Still; body: Body; r: Rand = rng(20261024); season = 'a'; weather = 'fair'; hour = 12
  count = { total: 0, near: 0, far: 0, ms: 0 }
  private rows = new Map<string, number>(); private cast: Record<string, number[]> = {}; private free: number[] = []; private top = 0; private clock = 0; private turn = 0; private near: Agent[] = []
  private frustum = new THREE.Frustum(); private pm = new THREE.Matrix4(); private sphere = new THREE.Sphere(); private show: { a: Agent; q: number }[] = []; private identity: number; private out = [0, 0]

  constructor(public ctx: Ctx, public F: Figures, public C: ClipSet, private N: Network, spots: Spots) {
    this.body = new Body(ctx, F, C); this.still = new Still(this, spots)
    for (const s of ['m', 'f'] as Sex[]) { for (const n of ['walk_a', 'walk_b', 'walk_fast', 'run_slow']) this.store(s, n, PH); for (const n of ['idle_a', 'talk_a', 'photo', 'sit_a', 'grass_cross', 'grass_lean', 'grass_knees', 'grass_easy', 'grass_front']) this.store(s, n, 1) }
    const P = new Pose(C, C.rig.m); P.root.set(C.rig.m.rest.subarray(0, 3)); solve(P); this.identity = F.store(P)
  }
  private lampShadow: LampShadow | null = null
  store(s: Sex, n: string, k: number): void { const P = this.body.poses[s], c = this.C.get(n, s); for (let i = 0; i < k; i++) { sample(P, c, (i / k + (k === 1 ? .4 : 0)) * c.frames); hands(P, c); solve(P); const r = this.F.store(P); if (!i) this.rows.set(s + n, r) } }
  bank(n: string): number { return this.rows.get(n) ?? 0 }
  limit(): number { return LIMIT[this.ctx.quality] }
  quantity(): number { return { low: .4, medium: .75, high: 1, ultra: 1.3 }[this.ctx.quality] }
  /** How many walkers there should be now. */
  target(): number {
    let k = 0; const h = this.hour; while (k < HOURS.length - 2 && HOURS[k + 1][0] < h) k++
    const [a, va] = HOURS[k], [b, vb] = HOURS[k + 1], day = va + (vb - va) * clamp((h - a) / (b - a), 0, 1), min = frac(h) * 60, change = h > 8 && h < 17.5 ? .82 + .5 * Math.exp(-((Math.min(min, 60 - min) / 9) ** 2)) : 1
    return Math.round(this.limit() * Math.min(1, day * change) * (({ w: .75, a: 1, s: 1, u: .5 } as any)[this.season] ?? 1) * (({ rain: .5, snow: .65, mist: .85 } as any)[this.weather] ?? 1))
  }

  // --- people come and go
  make(only?: (who: number) => boolean, role = ''): Agent {
    const r = this.r, sex: Sex = r() < .5 ? 'm' : 'f', list = this.cast[role + sex]?.length ? this.cast[role + sex] : this.cast[sex]; let who = pick(r, list); if (only) for (let i = 0; i < 14 && !only(who); i++) who = pick(r, list)
    const id = this.free.pop() ?? this.top++; dress(this.F, who, id, r); equip(this.F, id, r)
    return { id, who, sex, scale: (sex === 'm' ? .985 : .975) * (1 + (r() + r() + r() - 1.5) * .055), mode: 'walk', x: 0, y: 0, z: 0, yaw: 0, r: r(), speed: 0, want: 1.35, phase: r(), clip: this.C.get('walk_b', sex), walk: 0, step: 0, s: 0, lane: 0, push: 0, stop: false, grade: 0, lead: null, side: 0, along: 0, clip2: null, mix: 0, t: r() * 30, t2: 0, upper: null, hold: '', pack: -1, phones: false,
      look: 0, nod: 0, wantLook: 0, wantNod: 0, lookFor: r() * 3, blink: r() * 4, eye: 0, talk: 0, feet: [foot(), foot()], bank: 0, fresh: true, seen: false, fade: 1, gone: false, next: 0, seat: 0, age: 0, group: null }
  }
  /** A number of their own for somebody who is not of the crowd. */
  reserve(): number { return this.top++ }
  release(a: Agent): void { this.free.push(a.id) }
  give(a: Agent, what: Agent['hold'], clip: string): void { a.hold = what; a.upper = this.C.get(clip, a.sex); if (what === 'umbrella') this.F.tint(a.id, Slot.held, this.F.palette[pick(this.r, ['black', 'black', 'black', 'navy', 'char', 'red', 'forest', 'light'])]) }
  /** What somebody has with them. */
  equip(a: Agent, size: number): void {
    const r = this.r, p = this.F.people[a.who], student = p.role !== 'faculty', alone = size === 1
    if (student && r() < .66 && this.F.gear.pack[0][a.who] && !LONG_HAIR.has(p.name)) a.pack = r() < .72 ? 0 : 1
    if (alone && student && r() < .2 && this.F.gear.phones[a.who]) a.phones = true
    if (this.weather === 'rain' && r() < .55) this.give(a, 'umbrella', 'umbrella'); else if (alone && r() < .22) { this.give(a, 'phone', 'text'); a.want *= .92 } else if (alone && r() < .05) this.give(a, 'call', 'phone'); else if (r() < .12) this.give(a, 'cup', 'drink_idle')
  }
  private recast(): void { const P = this.F.people, S = this.season; for (const s of ['m', 'f']) { this.cast[s] = P.flatMap((p, i) => p.sex === s && p.seasons.includes(S) && p.role !== 'runner' && p.name !== LOOSE /* that is the visitor */ ? (p.role === 'faculty' ? [i] : [i, i, i, i]) : []); this.cast['run' + s] = P.flatMap((p, i) => p.sex === s && p.role === 'runner' ? [i] : []) } }

  populate(all: boolean): void {
    this.recast(); const want = this.target()
    if (all) { this.guests?.renew(); for (const a of this.agents) this.release(a); this.agents.length = 0; this.still.populate() }
    while (this.agents.length < want) this.spawn(all)
    this.vary(all)
    if (this.agents.length > want + 20) { let n = this.agents.length - want; for (const a of this.agents) if (n > 0 && !a.lead && !a.gone) { a.gone = true; n--; for (const b of this.agents) if (b.lead === a) { b.gone = true; n-- } } }
  }
  /** Nobody has a twin in sight: whoever comes near and cannot be seen at this moment is somebody else, if one like them is within 60 m. all: at the start, when nothing has been drawn yet. */
  private vary(all: boolean): void {
    const c = this.ctx.camera.position, F = this.F, r = this.r, far = (a: Agent, b: { x: number; z: number }) => Math.hypot(a.x - b.x, a.z - b.z), L = [...this.agents, ...this.still.people].filter(a => far(a, c) < 170)
    for (const a of L) {
      if (far(a, c) > 110 || (!all && (a.seen || far(a, c) < 12)) || F.people[a.who].role === 'runner') continue
      const used = new Map<number, number>(); for (const b of L) if (b !== a && far(a, b) < 60) used.set(b.who, (used.get(b.who) ?? 0) + 1); const now = used.get(a.who) ?? 0; if (!now) continue
      let best = -1, e = now - .5; for (const w of new Set(this.cast[a.sex])) { if (a.mode === 'ground' && NO_GRASS.has(F.people[w].name)) continue; const k = (used.get(w) ?? 0) + r() * .4; if (k < e) { e = k; best = w } } if (best < 0) continue
      a.who = best; dress(F, best, a.id, r); equip(F, a.id, r); if (a.pack >= 0 && (!F.gear.pack[a.pack][best] || LONG_HAIR.has(F.people[best].name))) a.pack = -1; if (a.phones && !F.gear.phones[best]) a.phones = false; if (a.hold) this.give(a, a.hold, a.upper!.name); a.fresh = true
    }
  }
  private spawn(anywhere: boolean): void {
    const r = this.r, runner = this.season !== 'w' && this.weather !== 'rain' && r() < .02, size = runner || r() < .62 ? 1 : r() < .8 ? 2 : 3, v = runner ? 2.35 + r() * .35 : size > 1 ? 1.12 + r() * .22 : 1.22 + (r() + r()) * .2, walk = Math.floor(r() * this.N.walks.length), lead = this.make(undefined, runner ? 'run' : ''); this.gait(lead, v)
    this.setOut(lead, walk, anywhere ? r() : 0); lead.fade = anywhere ? 1 : 0; this.agents.push(lead); if (!runner) this.equip(lead, size); if (size > 1) { lead.side = -.36 * (size - 1); lead.lane = Math.min(lead.lane, .45); lead.group = [lead] }
    for (let i = 1; i < size; i++) { const a = this.make(); this.gait(a, v); a.lead = lead; a.group = lead.group; lead.group!.push(a); a.walk = walk; a.side = lead.side + i * .74; a.along = (r() - .5) * .3; a.yaw = lead.yaw; a.x = lead.x; a.z = lead.z; a.speed = v; a.fade = lead.fade; this.agents.push(a); this.equip(a, size) }
  }
  /** The clip whose own speed is nearest; the rest is made up by playing it a little faster or slower. */
  private gait(a: Agent, v: number): void { let best = 'walk_b', e = 9; for (const n of ['walk_a', 'walk_b', 'walk_fast', 'run_slow']) { const c = this.C.get(n, a.sex), d = Math.abs(Math.log(v / a.scale / (c.dist * c.fps / c.frames))); if (d < e) { e = d; best = n } } a.clip = this.C.get(best, a.sex); a.want = v; a.bank = this.bank(a.sex + best) }

  // --- walking
  private setOut(a: Agent, walk: number, along: number): void {
    const N = this.N, W = N.walks[walk]; a.walk = walk; a.step = 0; let L = along * W.length; while (a.step < W.n - 1 && L > N.len[N.seq[W.at + a.step] >> 1]) { L -= N.len[N.seq[W.at + a.step] >> 1]; a.step++ }
    a.s = L; a.lane = .25 + this.r() * .6; a.push = 0; const g = this.guide(a, 0); a.x = g[0]; a.z = g[1]; const h = this.guide(a, 1.5); a.yaw = Math.atan2(h[0] - a.x, h[1] - a.z); a.speed = a.want; a.fresh = true; a.stop = false
  }
  /** Where the person should be, d metres further on, in their lane. People keep to the right. */
  private guide(a: Agent, d: number): number[] {
    const N = this.N, W = N.walks[a.walk]; let k = a.step, s = a.s + d; while (s > N.len[N.seq[W.at + k] >> 1] && k < W.n - 1) { s -= N.len[N.seq[W.at + k] >> 1]; k++ }
    const e = N.seq[W.at + k], i = e >> 1, f = e & 1, p = f ? N.b[i] : N.a[i], q = f ? N.a[i] : N.b[i], l = N.len[i] || 1, t = Math.min(s / l, 1), dx = (N.x[q] - N.x[p]) / l, dz = (N.z[q] - N.z[p]) / l, hl = f ? N.right[i] : N.left[i], hr = f ? N.left[i] : N.right[i], off = clamp(a.lane * Math.max(.1, hr - .45) + a.push, -Math.max(0, hl - .45), Math.max(.1, hr - .45) + .35)
    this.out[0] = N.x[p] + dx * l * t - dz * off; this.out[1] = N.z[p] + dz * l * t + dx * off
    for (const [x, z, r] of ROUND) { const ox = this.out[0] - x, oz = this.out[1] - z, o = Math.hypot(ox, oz); if (o < r && o > 1e-3) { this.out[0] = x + ox / o * r; this.out[1] = z + oz / o * r } }
    return this.out
  }
  private move(a: Agent, dt: number): void {
    const x = a.x, z = a.z, was = Math.hypot(x - hero.x, z - hero.z); this.go(a, dt)
    for (const [ox, oz, r] of ROUND) { const dx = a.x - ox, dz = a.z - oz, d = Math.hypot(dx, dz); if (d < r - .1 && d > 1e-3) { const m = a.fresh ? r - .1 - d : Math.min(r - .1 - d, 1.6 * dt); a.x += dx / d * m; a.z += dz / d * m } }
    // Nobody walks into the visitor: whoever would come closer than an elbow's length slides past or stands still.
    if (was > 3 || Math.hypot(a.x - x, a.z - z) > .6) return; const now = Math.hypot(a.x - hero.x, a.z - hero.z); if (now >= .56 || now >= was || Math.abs(a.y - hero.y) > 1.5 || was < 1e-3) return
    const nx = (x - hero.x) / was, nz = (z - hero.z) / was, mx = a.x - x, mz = a.z - z, cut = Math.max(0, -(mx * nx + mz * nz) - Math.max(0, was - .56)); a.x = x + mx + nx * cut; a.z = z + mz + nz * cut; (a.lead ?? a).halt = .3
  }
  private go(a: Agent, dt: number): void {
    const N = this.N, px = a.x, pz = a.z
    if (a.lead) {   // beside the leader, by walking a little faster or slower and never by sliding
      const l = a.lead, s = Math.sin(l.yaw), c = Math.cos(l.yaw), dx = a.side + (a.gap ?? 0) - l.side - (l.gap ?? 0), tx = l.x + c * dx + s * a.along, tz = l.z - s * dx + c * a.along, k = a.fresh ? 1 : 1 - Math.exp(-2.6 * dt)
      if (!a.fresh) { a.x += s * l.speed * dt; a.z += c * l.speed * dt } a.x += (tx - a.x) * k; a.z += (tz - a.z) * k; a.yaw += wrap(l.yaw - a.yaw) * (a.fresh ? 1 : 1 - Math.exp(-5 * dt)); a.speed = l.speed
    } else {
      const g = this.guide(a, 1.5), d = wrap(Math.atan2(g[0] - a.x, g[1] - a.z) - a.yaw); a.yaw += clamp(d, -2.4 * dt, 2.4 * dt) * .5 + d * (1 - Math.exp(-2.2 * dt)) * .5
      a.halt = Math.max(0, (a.halt ?? 0) - dt); a.speed += (a.want * (a.halt ? .08 : 1) * Math.max(.35, 1 - Math.abs(d) * .45) * (1 - clamp(a.grade, -.12, .25) * .9) - a.speed) * (1 - Math.exp(-(a.halt ? 9 : 3) * dt)); a.x += Math.sin(a.yaw) * a.speed * dt; a.z += Math.cos(a.yaw) * a.speed * dt
      const W = N.walks[a.walk]; for (;;) {
        const e = N.seq[W.at + a.step], i = e >> 1, p = e & 1 ? N.b[i] : N.a[i], q = e & 1 ? N.a[i] : N.b[i], l = N.len[i] || .01, t = ((a.x - N.x[p]) * (N.x[q] - N.x[p]) + (a.z - N.z[p]) * (N.z[q] - N.z[p])) / l; a.s = Math.max(a.s, t); if (a.s < l) break
        if (a.step >= W.n - 1) { a.stop = true; break } a.s = Math.min(1.5, Math.max(0, a.s - l)); a.step++
      }
    }
    if (!a.fresh) a.phase = frac(a.phase + Math.hypot(a.x - px, a.z - pz) / (a.clip.dist * a.scale))
  }
  private avoid(dt: number): void {
    const O = hero.others, fast = hero.ride ? Math.abs(hero.ride.v) : 0, seen = 3 + fast; O.length = 0; for (const a of this.near) if (Math.abs(a.x - hero.x) < seen && Math.abs(a.z - hero.z) < seen && Math.abs(a.y - hero.y) < 1.2) O.push(a.x, a.z)
    const L = this.near, c = hero.on ? { x: hero.x, y: hero.y + 1.6, z: hero.z } : this.ctx.camera.position
    // Somebody comes straight at a row of people: they wait a moment and open a gap, each to the side they are on. Without it the row pushed the visitor back along the path in front of it.
    for (const a of L) if (a.mode === 'walk') {
      const s = Math.sin(a.yaw), k = Math.cos(a.yaw), dx = hero.x - a.x, dz = hero.z - a.z, f = dx * s + dz * k, h = -dx * k + dz * s, m = Math.abs(h), near = f > -.6 && f < 1.7 + fast * .9 && m < 1 && Math.abs(hero.y - a.y) < 1.5
      if (near && f > -.2 && f < 1.3 && m < .75) (a.lead ?? a).halt = .3
      if (a.lead) a.gap = near ? clamp((a.gap ?? 0) + (h < 0 ? -1 : 1) * (.3 + 1.7 * (1 - m)) * dt, -1.5, 1.5) : (a.gap ?? 0) * Math.exp(-.7 * dt)
    }
    const M = this.met?.bodies.length ? [...L, ...this.met.bodies] : L
    for (const a of L) {
      if (a.lead || a.mode !== 'walk') continue
      const s = Math.sin(a.yaw), k = Math.cos(a.yaw); let p = 0
      const test = (x: number, z: number, room: number) => { const dx = x - a.x, dz = z - a.z, f = dx * s + dz * k, side = -dx * k + dz * s; if (f > .1 && f < 4 && Math.abs(side) < room) p += (side > 0 ? -1 : 1) * (room - Math.abs(side)) * (1.3 - f / 4) }
      let ahead = 9; for (const b of M) if (b !== a && b.lead !== a) { test(b.x, b.z, b.mode === 'walk' ? .85 : .95)
        // Behind somebody slower: keeps an arm's length instead of walking into their back.
        const dx = b.x - a.x, dz = b.z - a.z, f = dx * s + dz * k; if (b.mode === 'walk' && f > .1 && f < 1.5 && Math.abs(-dx * k + dz * s) < .55 && Math.cos(b.yaw - a.yaw) > .5) ahead = Math.min(ahead, b.speed * (f < .9 ? .8 : 1)) }
      if (ahead < a.speed) a.speed += (ahead - a.speed) * (1 - Math.exp(-6 * dt))
      if (Math.abs(c.y - 1.6 - a.y) < 1.5) test(c.x, c.z, .95)
      // A scooter coming: off its line in good time. Who walks along it goes to the side, who crosses it waits or hurries over.
      let quick = 2.4; if (fast > 3) {
        const hx = hero.vx / fast, hz = hero.vz / fast, dx = a.x - hero.x, dz = a.z - hero.z, f = dx * hx + dz * hz, off = -dx * hz + dz * hx
        if (f > -.5 && f < fast * 1.7 + 2 && Math.abs(off) < 1.5 && Math.abs(hero.y - a.y) < 2) { const g = off < 0 ? -1 : 1, ax = -hz * g, az = hx * g, room = 1.5 - Math.abs(off); p += (-ax * k + az * s) * room * 1.4; quick = 5; const on = ax * s + az * k; if (Math.abs(on) > .5) a.speed += ((on > 0 ? 2.1 : 0) - a.speed) * (1 - Math.exp(-9 * dt)) }
      }
      a.push += (clamp(p * 1.6, -1.6, 1.6) - a.push) * (1 - Math.exp(-(p ? quick : .7) * dt))
    }
  }
  private height(a: Agent, dt: number, near: boolean): void {
    const h = near && !a.fresh && a.mode === 'walk' ? (a.feet[0].h + a.feet[1].h) / 2 : this.ctx.heightAt(a.x, a.z, a.fresh ? undefined : a.y + 1.2); if (a.fresh) { a.y = h; a.grade = 0; return }
    const y = a.y; a.y += (h - a.y) * (1 - Math.exp(-9 * dt)); if (dt > 0) a.grade += (clamp((a.y - y) / (Math.max(.3, a.speed) * dt), -.6, .6) - a.grade) * (1 - Math.exp(-4 * dt))
  }

  // --- one frame
  /** The visitor's own figure, drawn with everybody else. */
  hero: { draw(dt: number, season: string, px: number): void } | null = null
  /** Real people, when there is a line to them. */
  guests: Others | null = null; /** The same while somebody is there, or people of the crowd still have to come back; null while the visitor is alone: then nothing of it runs. */ private met: Others | null = null
  update(dt: number): void {
    const t0 = performance.now(), F = this.F, cam = this.ctx.camera, c = cam.position, show = this.show; this.clock += dt; if (this.clock > .5) { this.clock = 0; this.populate(false) }
    const px = this.ctx.renderer.domElement.height / (2 * Math.tan(cam.fov * Math.PI / 360)), el = Math.max(.12, this.ctx.globals.uSunDir.value.y), shadow = Math.min(14, 1.75 * Math.sqrt(1 - el * el) / el)
    this.pm.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); this.frustum.setFromProjectionMatrix(this.pm, cam.coordinateSystem, (cam as any).reversedDepth ?? false); this.still.update(dt); this.met = this.guests?.update(dt) ? this.guests : null; this.near.length = show.length = 0; let left = false, close = 99
    const frame = dt; this.turn++; for (let k = 0; k < 2; k++) for (const a of k ? this.still.people : this.agents) {
      let dt = frame; if (a.aside && a.fade <= 0) {      // nobody sees them: they go on in longer steps, one in six a frame
        a.rest = (a.rest ?? 0) + frame; if ((this.turn + a.id) % 6) { if (a.view) this.met?.count(a.due ?? 0, false); continue } dt = a.rest; a.rest = 0 }
      if (a.mode === 'walk') this.move(a, dt)
      const d = Math.hypot(a.x - c.x, a.y - c.y, a.z - c.z), q = px * 1.75 * a.scale / Math.max(d, .5), walk = a.mode === 'walk'; if (d < 45 && !(a.aside && a.fade <= 0)) { this.near.push(a); if (d < close) close = d }
      if (a.gone || a.stop) { a.fade -= dt * 2.2; if (a.fade <= 0 || !a.seen) { if (a.gone) { left = true; a.fade = -1 } else if (!a.lead) this.arrive(a); else if (!a.lead.stop) a.stop = false; a.seen = false; continue } } else if (a.aside) a.fade = a.view ? Math.max(0, a.fade - dt * 1.4) : 0; else if (a.fade < 1) a.fade = Math.min(1, a.fade + dt * 2.2)
      a.seen = a.view = false; if (q < 2.2) { a.fresh = true; continue }
      this.sphere.center.set(a.x, a.y + .9, a.z); this.sphere.radius = d < 70 ? 1.3 + shadow : 1.6; const vis = this.frustum.intersectsSphere(this.sphere); if (walk) this.height(a, dt, vis && q > 75); if (!vis) { a.fresh = true; continue }
      a.view = true; if (this.met) { const away = !!a.aside && a.fade <= 0; this.met.count(q, !away); if (away) { a.due = q; a.fresh = true; continue } }
      a.seen = true; show.push({ a, q })
    }
    if (left) { for (const a of this.agents) if (a.fade < 0) this.release(a); this.agents = this.agents.filter(a => a.fade >= 0) }
    F.close = close; show.sort((x, y) => y.q - x.q); F.begin(); this.hero?.draw(dt, this.season === 'a' && this.weather === 'rain' ? 'r' : this.season, px); this.met?.draw(dt, this.season, px, s => this.frustum.intersectsSphere(s), shadow); let near = 0; const few = !!this.met?.people.size
    for (const { a, q } of show) {
      const lod = q > 270 ? 0 : q > 105 ? 1 : q > 36 && near < 130 ? 2 : 3; let row = -1; if (lod < 3) row = this.body.pose(a, lod, q, dt)
      if (row >= 0) { near++; F.person(a.who, lod, a.x, a.y, a.z, a.yaw, a.scale, row, a.id, a.fade) } else { row = a.bank + (a.mode === 'walk' ? Math.floor(a.phase * PH) : 0); F.person(a.who, few && q < TINY ? 4 : 3, a.x, a.y, a.z, a.yaw, a.scale, row, a.id, a.fade) }
      if (q > 11) this.gear(a, lod, row, q); a.fresh = false
    }
    for (const p of this.still.props) if (p.owner.seen && p.ids) { const q = px * .4 / Math.max(1, Math.hypot(p.x - c.x, p.y - c.y, p.z - c.z)); if (q > 5) F.item(p.ids, p.slot, q > 90 ? 0 : q > 30 ? 1 : 2, p.x, p.y, p.z, p.yaw, 1, this.identity, p.owner.id, p.owner.fade) }
    this.met?.tail()
    if (this.ctx.globals.uNight.value > .05 || this.lampShadow) {
      const L = this.lampShadow ??= new LampShadow(this.ctx, this.ctx.scene); L.begin(); if (hero.on) L.add(hero.x, hero.y, hero.z, 1.78, hero.fade)
      for (const { a, q } of show) { if (q < 70) break; L.add(a.x, a.y, a.z, (a.mode === 'walk' ? 1.75 : 1.1) * a.scale, a.fade) } this.met?.shades(L); L.end()
    }
    F.end(); this.avoid(dt); this.count = { total: this.agents.length + this.still.people.length, near, far: show.length - near, ms: this.count.ms * .95 + (performance.now() - t0) * .05 }
  }
  private gear(a: Agent, lod: number, row: number, q: number): void {
    const F = this.F, g = F.gear, put = (ids: number[] | null, slot: Slot) => F.item(ids, slot, lod, a.x, a.y, a.z, a.yaw, a.scale, row, a.id, a.fade)
    if (a.pack >= 0) put(g.pack[a.pack][a.who], Slot.pack); if (q < 34) { if (a.hold === 'umbrella') put(g.held.umbrella[a.sex], Slot.held); return }
    if (a.phones && !this.met?.people.size) put(g.phones[a.who], Slot.phones); if (a.hold) put(g.held[a.hold][a.sex], Slot.held)
  }
  /** Gone through the door. The same person, unseen, sets out on another walk, most often from that door. */
  private arrive(a: Agent): void {
    const N = this.N, W = N.walks[a.walk], e = N.seq[W.at + W.n - 1], end = e & 1 ? N.a[e >> 1] : N.b[e >> 1], go = N.from.get(end), w = go && this.r() < .7 ? pick(this.r, go) : Math.floor(this.r() * N.walks.length)
    this.setOut(a, w, 0); a.fade = 0; for (const b of this.agents) if (b.lead === a) { b.walk = w; b.x = a.x; b.z = a.z; b.yaw = a.yaw; b.fresh = true; b.fade = 0; b.stop = false }
  }
}
