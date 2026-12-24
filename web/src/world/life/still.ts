// People who are not going anywhere: talking in small circles, sitting on lawns, steps and walls, taking a photograph. Places come from art/people/paths.py.
import { about, clamp, wrap, TAU, type Agent } from './agent'
import type { Crowd } from './crowd'
import { Slot } from './figures'
import { pick } from './wardrobe'

export interface Spots { lawn: number[][]; talk: number[][]; photo: number[][]; steps: { n: string; b: number[] }[]; zones: string[]; best: number[]
  /** chairs and benches (art/sites/seats.py): x, y, where the sitter looks in degrees from east, height of the seat above the ground, what it belongs to, height of the ground */ seats?: [number, number, number, number, string, number][] }
/** A thing left standing on the ground beside its owner. */
export interface Prop { ids: number[] | null; slot: Slot; x: number; y: number; z: number; yaw: number; owner: Agent }
/** clothes one does not sit on the lawn in */
export const NO_GRASS = new Set(['Female_Adult_02', 'Female_Adult_15', 'Business_Female_01', 'Business_Female_04', 'Business_Male_02', 'Business_Male_05'])
const TALK = ['talk_a', 'talk_b', 'talk_c', 'talk_d', 'talk_e', 'talk_f', 'talk_g'], LISTEN = ['listen_a', 'listen_b', 'listen_c', 'listen_d', 'listen_e', 'idle_a', 'idle_d', 'laugh_a'], IDLE = ['idle_a', 'idle_b', 'idle_c', 'idle_d', 'idle_e', 'idle_look', 'idle_look2', 'idle_wait', 'idle_breathe']
/** The places in seats.json lie at the front half of the seat; who sits there leans towards the back of it. */
const BACK = .17
const SIT = ['sit_a', 'sit_b', 'sit_c', 'sit_look', 'sit_think', 'sit_breathe']

export class Still {
  people: Agent[] = []; props: Prop[] = []
  private found = new Map<string, { t: number; seats: number[][] }>(); private clock = 0
  constructor(private c: Crowd, private spots: Spots) {}

  /** How inviting the lawns are, 0..1. */
  private lawn(zone: string): number {
    const { season: s, weather: w, hour: h } = this.c, bell = (a: number, b: number) => clamp((h - a) / 1.5, 0, 1) * clamp((b - h) / 1.5, 0, 1); if (w === 'rain' || w === 'snow' || s === 'w') return 0
    const warm = s === 'u' ? 1 : s === 's' ? .85 : .5, dull = w === 'overcast' || w === 'mist' ? .3 : 1, sunset = zone === 'slope' ? .5 + 1.1 * bell(s === 'a' ? 15 : 17, s === 'a' ? 18.6 : 21) : 1
    return Math.min(1.2, warm * dull * (s === 'a' ? bell(10.5, 18.3) : bell(9.5, 20.8)) * sunset)
  }

  /** Throws everybody out and starts again for the present season, hour and weather. */
  populate(): void {
    const c = this.c, r = c.r, S = this.spots; for (const a of this.people) c.release(a); this.people = []; this.props = []; this.found.clear()
    const busy = c.target() / c.limit()
    for (let z = 0; z < S.zones.length; z++) {
      const here = S.lawn.filter(l => l[2] === z), n = Math.round(S.best[z] * this.lawn(S.zones[z]) * c.quantity()); for (let i = 0; i < n && here.length; i++) this.sitDown(here.splice(Math.floor(r() * here.length), 1)[0])
    }
    const talk = [...S.talk], groups = Math.round(46 * busy * c.quantity() * (c.weather === 'rain' ? .25 : c.season === 'w' ? .45 : 1)); for (let i = 0; i < groups && talk.length; i++) this.circle(talk.splice(Math.floor(r() * talk.length), 1)[0])
    if (c.weather !== 'rain' && c.hour > 8.5 && c.hour < 18.5) for (const p of S.photo) if (r() < .45) this.photo(p)
    for (const s of S.steps) this.found.set(s.n, { t: -1, seats: [] })
    this.chairs()
  }

  private add(mode: Agent['mode'], x: number, z: number, yaw: number, clip: string, only?: (who: number) => boolean): Agent {
    const c = this.c, a = c.make(only); a.mode = mode; a.x = x; a.z = z; a.y = c.ctx.heightAt(x, z); a.yaw = yaw; a.clip = c.C.get(clip, a.sex); a.t = c.r() * 30; a.t2 = c.r() * 30; a.bank = c.bank(a.sex + (mode === 'ground' ? clip : mode === 'sit' ? 'sit_a' : clip.startsWith('talk') ? 'talk_a' : clip === 'photo' ? 'photo' : 'idle_a')); a.fresh = true; a.fade = 1; this.people.push(a); return a
  }
  private drop(a: Agent, dx: number, dz: number, what: 'pack' | 'laptop' | 'book' | 'bottle', yaw = this.c.r() * TAU): void {
    const g = this.c.F.gear, x = a.x + dx, z = a.z + dz; this.props.push({ ids: what === 'pack' ? g.ground[this.c.r() < .72 ? 0 : 1] : g.things[what], slot: what === 'pack' ? Slot.pack : what === 'bottle' ? Slot.phones : Slot.held, x, y: this.c.ctx.heightAt(x, z), z, yaw, owner: a })
  }

  private sitDown(l: number[]): void {
    const c = this.c, r = c.r, [e, n, , face] = l, k = r(), size = k < .42 ? 1 : k < .74 ? 2 : k < .9 ? 3 : 4, ok = (w: number) => !NO_GRASS.has(c.F.people[w].name), sun = Math.atan2(c.ctx.globals.uSunDir.value.x, c.ctx.globals.uSunDir.value.z), group: Agent[] = []
    const out = face >= 0 ? Math.PI - face * Math.PI / 180 : r() < .5 ? sun + (r() - .5) : r() * TAU, R = size === 1 ? 0 : size === 2 ? .62 : .5 + size * .16
    for (let i = 0; i < size; i++) {
      let x = e, z = -n, yaw = out + (r() - .5) * .5
      if (size > 1 && face >= 0) { const d = (i - (size - 1) / 2) * .85; x += Math.cos(out) * d; z -= Math.sin(out) * d } else if (size > 1) { const q = out + i / size * TAU + (r() - .5) * .3; x += Math.sin(q) * R; z += Math.cos(q) * R; yaw = q + Math.PI + (r() - .5) * .5 }
      const p = r(), clip = size === 1 && face < 0 && p < .16 ? 'grass_front' : p < .42 ? 'grass_cross' : p < .62 ? 'grass_knees' : p < .82 ? 'grass_easy' : 'grass_lean', a = this.add('ground', x, z, wrap(yaw), clip, ok); a.group = group; group.push(a); const s = Math.sin(a.yaw), q = Math.cos(a.yaw), at = (f: number, l_: number): [number, number] => [s * f + q * l_, q * f - s * l_]
      if (r() < .62) this.drop(a, ...at(-.12 - r() * .2, (r() < .5 ? -1 : 1) * (.52 + r() * .16)), 'pack', a.yaw + about(r, 3, .3))
      if (clip === 'grass_front') this.drop(a, ...at(.82, 0), r() < .5 ? 'book' : 'laptop', a.yaw); else if (clip === 'grass_cross' && size < 3 && r() < .5) this.drop(a, ...at(.62, .05), r() < .6 ? 'laptop' : 'book', a.yaw)
      if (r() < .3) this.drop(a, ...at(.25, .5), 'bottle')
    }
  }
  private circle(p: number[]): void {
    const c = this.c, r = c.r, k = r(), size = k < .5 ? 2 : k < .8 ? 3 : 4, R = size === 2 ? .5 : .42 + size * .1, turn = r() * TAU, group: Agent[] = []
    for (let i = 0; i < size; i++) { const q = turn + i / size * TAU + (r() - .5) * .35, d = R * (1 + (r() - .5) * .2), a = this.add('stand', p[0] + Math.sin(q) * d, -p[1] + Math.cos(q) * d, wrap(q + Math.PI + (r() - .5) * .4), i ? pick(r, LISTEN) : pick(r, TALK)); c.equip(a, 2); if (a.hold === 'umbrella') a.hold = ''; a.group = group; group.push(a); a.talk = i ? 0 : 1; a.next = 3 + r() * 7 }
  }
  private photo(p: number[]): void { const c = this.c, a = this.add('stand', p[0] + (c.r() - .5) * 2, -p[1] + (c.r() - .5) * 2, 0, 'photo'); a.yaw = Math.atan2(p[2] - a.x, -p[3] - a.z); if (c.r() < .5) a.pack = 0 }

  /** A few people at the cafe tables and on benches: more at noon and in fair weather, hardly anybody after dark, nobody in rain or snow. */
  private chairs(): void {
    const c = this.c, r = c.r, h = c.hour, all = this.spots.seats ?? []; if (!all.length || c.weather === 'rain' || c.weather === 'snow' || c.season === 'w' || h < 8 || h > 21.5) return
    const day = clamp((h - 8) / 2, .15, 1) * clamp((21.5 - h) / 3.5, .12, 1), warm = c.season === 'u' ? 1 : c.season === 's' ? .9 : .7, k = day * warm * Math.min(1, c.quantity()) * (c.weather === 'mist' || c.weather === 'overcast' ? .6 : 1), here = [...all], taken: number[][] = []
    for (const [kind, n] of [['cafe', 7], ['bench', 5]] as [string, number][]) for (let i = Math.round(n * k), t = 0; i > 0 && t < 60; t++) {
      const p = here[Math.floor(r() * here.length)]; if (p[4] !== kind || taken.some(q => Math.hypot(q[0] - p[0], q[1] - p[1]) < .6)) continue; taken.push([p[0], p[1]]); i--
      const a = this.add('sit', p[0], -p[1], Math.PI / 2 + p[2] * Math.PI / 180, pick(r, SIT)); a.x -= Math.sin(a.yaw) * BACK; a.z -= Math.cos(a.yaw) * BACK; a.y = p[5] - .04; a.seat = p[5] + p[3]; a.chair = p[3]; const q = r(); if (q < .3) c.give(a, 'phone', 'text'); else if (q < .45) c.give(a, 'cup', 'drink_idle')
      if (r() < .5) { const s = Math.sin(a.yaw), o = Math.cos(a.yaw), l = (r() < .5 ? -1 : 1) * .5; this.drop(a, s * .05 + o * l, o * .05 - s * l, 'pack', a.yaw) }
    }
  }

  /** Looks for treads and low walls that are the right height to sit on. Only near the visitor, where the ground knows its steps. */
  private seats(s: Spots['steps'][0]): number[][] {
    const H = (x: number, y: number) => this.c.ctx.heightAt(x, -y), [x0, y0, x1, y1] = s.b, out: number[][] = [], r = this.c.r
    for (let i = 0; i < 700 && out.length < 9; i++) {
      const x = x0 + r() * (x1 - x0), y = y0 + r() * (y1 - y0), q = Math.floor(r() * 8) / 8 * TAU, dx = Math.sin(q), dy = Math.cos(q), h = H(x, y), d = h - H(x + dx * .46, y + dy * .46); if (d < .3 || d > .56) continue
      if (Math.abs(H(x - dx * .16, y - dy * .16) - h) > .03 || Math.abs(H(x + dy * .22, y - dx * .22) - h) > .02 || Math.abs(H(x - dy * .22, y + dx * .22) - h) > .02 || h - H(x + dx * .13, y + dy * .13) < .1 || out.some(o => Math.hypot(o[0] - x, o[1] - y) < .75)) continue
      out.push([x, y, Math.atan2(dx, -dy), h])
    }
    return out
  }

  update(dt: number): void {
    const c = this.c, cam = c.ctx.camera.position, r = c.r; this.clock += dt
    if (this.clock > .7) {
      this.clock = 0
      for (const s of this.spots.steps) {
        const f = this.found.get(s.n); if (!f || f.seats.length) continue; const cx = (s.b[0] + s.b[2]) / 2, cy = (s.b[1] + s.b[3]) / 2, d = Math.hypot(cam.x - cx, cam.z + cy); if (d > 95) continue
        f.seats = this.seats(s); const want = Math.round(f.seats.length * this.lawn('steps') * .75); f.seats.slice(0, want).forEach(p => { const a = this.add('sit', p[0] - Math.sin(p[2]) * .06, -p[1] - Math.cos(p[2]) * .06, p[2] + (r() - .5) * .3, pick(r, SIT), w => !NO_GRASS.has(c.F.people[w].name) || r() < .5); a.seat = p[3]; a.fade = 0; const k = r(); if (k < .22) c.give(a, 'phone', 'text'); else if (k < .34) c.give(a, 'cup', 'drink_idle') })
        if (!f.seats.length) f.t++; if (f.t > 12) f.seats = [[0, 0, 0, 0]]
      }
    }
    for (const a of this.people) {
      const near = Math.hypot(a.x - cam.x, a.z - cam.z); a.age -= dt
      if (a.age <= 0 && near < 140) {
        // the ground gets finer as the visitor comes closer
        a.age = near < 40 ? 1 : 3; const H = c.ctx.heightAt, s = Math.sin(a.yaw), q = Math.cos(a.yaw)
        if (a.chair !== undefined) a.seat = H(a.x, a.z, a.seat - .25) + a.chair      // the ground under the chair, not the chair
        if (a.mode === 'sit') a.y = a.seat - (a.sex === 'm' ? .466 : .472) * a.scale
        else { const y = H(a.x, a.z, a.y + 1.5); if (a.mode === 'ground') { const u = H(a.x + s * .5, a.z + q * .5, a.y + 1.5), v = H(a.x - s * .4, a.z - q * .4, a.y + 1.5); a.grade = clamp((u - v) / .9, -.45, .45); a.y = (y + u + v) / 3 - (a.grade * .1) / 3 } else a.y = y }
      } else if (a.mode === 'stand' && a.group && near < 70) this.converse(a, dt)
      if (a.mix > 0 && a.clip2) { a.mix += dt * 1.8; if (a.mix >= 1) { a.clip = a.clip2; a.t = a.t2; a.clip2 = null; a.mix = 0 } }
    }
  }
  /** One speaks, the others listen, and then somebody else does. Every clip begins and ends in the same stance, so they blend without a step. */
  private converse(a: Agent, dt: number): void {
    if (a.group![0] !== a) return; a.next -= dt; if (a.next > 0) return
    const c = this.c, r = c.r, G = a.group!, who = pick(r, G); a.next = 3.5 + r() * 8; const all = r() < .1
    for (const b of G) { const n = all ? pick(r, ['laugh_a', 'laugh_b']) : b === who ? pick(r, TALK) : pick(r, LISTEN); b.talk = b === who || all ? 1 : 0; if (b.clip2 || (b !== who && !all && b.clip.name.startsWith('listen') && r() < .6)) continue; b.clip2 = c.C.get(n, b.sex); b.t2 = r() * 8; b.mix = .001 }
  }
}
void IDLE
