// Turns the state of a person into a pose: clip, layers, head and eyes, and feet that stand on the real ground.
import { tread } from '../../core/treads'
import type { Ctx } from '../../core/types'
import { clamp, ease, frac, type Agent } from './agent'
import { Pose, hands, reach, sample, solve, tilt, turn, type Clip, type ClipSet, type Sex } from './clips'
import type { Figures } from './figures'

type Mask = Uint8Array
export class Body {
  poses: Record<Sex, Pose>; private upper: Mask; private right: Mask; B: Record<string, number>
  /** where each foot is, seen from the hips, at the moment it comes down */
  private land = new Map<Clip, { t: number; x: number; z: number; off: number; swing: number }[]>()
  /** For checks: joint positions of one person every frame. */
  trace: number[][] | null = null; traced = -1

  constructor(private ctx: Ctx, private F: Figures, private C: ClipSet) {
    this.poses = { m: new Pose(C, C.rig.m), f: new Pose(C, C.rig.f) }; const B = this.B = C.B
    const mask = (o: Record<string, number>) => { const m = new Uint8Array(C.count); for (const k in o) m[B[k]] = o[k]; return m }
    this.right = mask({ clavR: 200, armR: 255, foreR: 255, handR: 255 }); this.upper = mask({ spine1: 60, chest: 130, neck: 255, head: 255, clavL: 255, armL: 255, foreL: 255, handL: 255, clavR: 255, armR: 255, foreR: 255, handR: 255 })
    for (const c of C.all) if (c.plant) {
      const P = this.poses[c.sex]; this.land.set(c, c.plant.map((T, i) => {
        const [a0, al, t0, tl] = T, lead = frac(a0 - t0) < .5 && tl > .02 ? t0 : a0, end = frac((t0 + tl) - lead) > frac((a0 + al) - lead) ? t0 + tl : a0 + al, n = i ? B.footR : B.footL; sample(P, c, lead * c.frames); solve(P, C.body); return { t: lead, x: P.p[n * 3], z: P.p[n * 3 + 2], off: frac(end), swing: Math.max(.05, frac(lead - end)) }
      }))
    }
  }

  /** Writes the pose of a near person into the palette. px = height of the person on screen in pixels. */
  pose(a: Agent, lod: number, px: number, dt: number): number {
    const P = this.poses[a.sex], C = this.C, B = this.B, n = lod === 0 ? C.count : C.body; a.t += dt; a.t2 += dt
    const walking = a.mode === 'walk'; sample(P, a.clip, walking ? a.phase * a.clip.frames : a.t * a.clip.fps)
    if (a.clip2 && a.mix > 0) sample(P, a.clip2, a.t2 * a.clip2.fps, ease(a.mix))
    if (lod === 0) hands(P, a.clip2 && a.mix > .5 ? a.clip2 : a.clip)
    if (a.upper) { const one = a.hold !== 'phone'; sample(P, a.upper, a.t * a.upper.fps, 1, one ? this.right : this.upper); if (lod === 0) hands(P, a.upper, one ? 1 : 2) }
    if (px > 60) this.head(a, P, dt)
    if (a.mode === 'ground') this.lean(a, P)
    solve(P, n)
    if (px > 75) { if (walking) { if (a.clip.kind === 'walk' && a.speed < 2.1) this.plant(a, P, dt) } else if (a.mode !== 'ground') this.rest(a, P) }
    if (lod === 0) this.face(a, P, dt)
    if (this.trace && a.id === this.traced) { const s = Math.sin(a.yaw), c = Math.cos(a.yaw), o = [a.phase, a.x, a.y, a.z]; for (const j of ['footL', 'toeL', 'footR', 'toeR']) { const i = B[j] * 3; o.push(a.x + (c * P.p[i] + s * P.p[i + 2]) * a.scale, a.y + P.p[i + 1] * a.scale, a.z + (-s * P.p[i] + c * P.p[i + 2]) * a.scale) } this.trace.push(o) }
    return this.F.row(P, n)
  }

  /** People glance about, and at whoever comes close. */
  private head(a: Agent, P: Pose, dt: number): void {
    const B = this.B, c = this.ctx.camera.position; a.lookFor -= dt
    if (a.lookFor < 0) {
      const dx = c.x - a.x, dz = c.z - a.z, d = Math.hypot(dx, dz), side = Math.atan2(dx * Math.cos(a.yaw) - dz * Math.sin(a.yaw), dx * Math.sin(a.yaw) + dz * Math.cos(a.yaw)), low = c.y - a.y < 2.4, r = Math.random()
      if (d < 6 && low && Math.abs(side) < 1.1 && r < .45 && a.hold !== 'phone') { a.wantLook = clamp(side, -.95, .95); a.wantNod = clamp(Math.atan2(a.y + 1.62 * a.scale - c.y, d), -.3, .3); a.lookFor = .7 + Math.random() * 1.1 }
      else if (a.mode === 'walk' && a.hold !== 'phone') { a.wantLook = a.group && r < .5 ? 0 : (Math.random() - .5) * (r < .3 ? 1.1 : .35); a.wantNod = (Math.random() - .35) * .16; a.lookFor = 1 + Math.random() * 3.5 } else { a.wantLook = a.wantNod = 0; a.lookFor = 2 + Math.random() * 3 }
      a.eye = (Math.random() - .5) * .3
    }
    const k = 1 - Math.exp(-5.5 * dt); a.look += (a.wantLook - a.look) * k; a.nod += (a.wantNod - a.nod) * k
    if (Math.abs(a.look) + Math.abs(a.nod) > .01) { turn(P, B.chest, 0, a.look * .12, 0); turn(P, B.neck, a.nod * .4, a.look * .36, 0); turn(P, B.head, a.nod * .6, a.look * .52, 0) }
  }
  /** Blinks, eye movements, talking. */
  face(a: Agent, P: Pose, dt: number): void {
    const B = this.B, { d, p } = P, r = P.rig.rest, h = B.head * 4; a.blink -= dt; if (a.blink < -.16) a.blink = 1.2 + Math.random() * 4.5
    const shut = a.blink < 0 ? Math.sin(-a.blink / .16 * Math.PI) : a.hold === 'phone' ? .22 : 0
    for (const [lid, eye] of [[B.lidL, B.eyeL], [B.lidR, B.eyeR]]) {
      // the lid slides over the ball of the eye: turn about the eye's centre, not about the lid
      const s = Math.sin(shut * .36), c = Math.cos(shut * .36), n = lid * 4, ax = d[h], ay = d[h + 1], az = d[h + 2], aw = d[h + 3]; d[n] = aw * s + ax * c; d[n + 1] = ay * c + az * s; d[n + 2] = az * c - ay * s; d[n + 3] = aw * c - ax * s
      const x = r[lid * 3] - r[eye * 3], y = r[lid * 3 + 1] - r[eye * 3 + 1], z = r[lid * 3 + 2] - r[eye * 3 + 2], qx = d[n], qy = d[n + 1], qz = d[n + 2], qw = d[n + 3], tx = 2 * (qy * z - qz * y), ty = 2 * (qz * x - qx * z), tz = 2 * (qx * y - qy * x)
      p[lid * 3] = p[eye * 3] + x + qw * tx + qy * tz - qz * ty; p[lid * 3 + 1] = p[eye * 3 + 1] + y + qw * ty + qz * tx - qx * tz; p[lid * 3 + 2] = p[eye * 3 + 2] + z + qw * tz + qx * ty - qy * tx
    }
    const e = clamp(a.eye + (a.wantLook - a.look) * .6, -.4, .4); tilt(P, B.eyeL, a.hold === 'phone' ? .3 : 0, e, 0); tilt(P, B.eyeR, a.hold === 'phone' ? .3 : 0, e, 0)
    if (a.talk > 0) { const t = a.t; tilt(P, B.jaw, Math.max(0, .035 + .05 * Math.sin(t * 17.3 + a.r * 9) * Math.sin(t * 6.1) + .035 * Math.sin(t * 29.7)) * a.talk, 0, 0) }
  }

  /** Height for a whole foot with its ankle at x, z (world) and its toes at tx, tz from there: the step under the toes counts too, so that no shoe goes through the edge of a stair. A wall ahead does not. */
  under(x: number, z: number, from: number, tx: number, tz: number): number {
    let h = this.ctx.heightAt(x, z, from); const t = this.ctx.heightAt(x + tx, z + tz, from); if (h < from - 1.1) h = from - .5          // inside a wall or a post: what is found there lies far below, stay level
    return t > h && t - h < .27 ? t : h
  }
  /** The ground at a place as somebody walking there from the body would find it: every hand's breadth no higher than one step. Looked up straight from above, a tread further on is out of reach, and what is found is the ground under the staircase. */
  floor(a: Agent, x: number, z: number): number {
    const dx = x - a.x, dz = z - a.z, n = Math.max(1, Math.ceil(Math.hypot(dx, dz) / .2)), R = a.reach! + .05; let y = a.base!
    for (let i = 1; i <= n; i++) { const px = a.x + dx * i / n, pz = a.z + dz * i / n; if (a.wall!(px, pz)) continue; const h = this.ctx.heightAt(px, pz, y + R); if (h > y - 1.1) y = h }       // far below: inside a wall or a post, stay level
    return y
  }
  private tread(a: Agent, x: number, z: number, tx: number, tz: number): number { if (a.base === undefined) return this.under(x, z, a.y + .5, tx, tz); const h = this.floor(a, x, z); if (a.speed <= 2.2) return h; const t = this.floor(a, x + tx, z + tz); return t > h && t - h < a.reach! + .03 ? t : h }
  /** A shoe belongs on one tread. How far it has to move along itself, metres, when an edge lies under it. Going up: back if only the toes are over it, forward if most of the shoe is. Going down the toes may hang over an edge, but the heel may not be in the step behind. */
  fit(a: Agent, x: number, z: number, tx: number, tz: number, back = false): number {      // back: somebody who stands steps back from a riser, never forward through it
    const L = Math.hypot(tx, tz) || 1, ux = tx / L, uz = tz / L, from = -.08, to = L + .08, at = (m: number) => a.wall!(x + ux * m, z + uz * m) ? 9 : this.floor(a, x + ux * m, z + uz * m), here = at(0)
    const edge = (lo: number, hi: number, h0: number) => { for (let i = 0; i < 5; i++) { const m = (lo + hi) / 2; if (Math.abs(at(m) - h0) > .04) hi = m; else lo = m } return (lo + hi) / 2 }
    if (at(to) - here > .05) { const e = edge(0, to, here); if (a.speed > 2.2) return e > L ? e - to : 0       // who runs comes down on the ball of the foot: with that on the higher tread all is well, only the tip must not be in the riser
      return back || e > to / 2 ? e - to : e + .03 }                                                            // the heel may hang out behind: many treads are shorter than a shoe
    const h = at(from); return h - here > .05 ? edge(from, 0, h) - from : 0                                   // on the way down: the heel is not in the step behind
  }
  /** Feet come down on whatever is there, stay exactly where they came down, and leave late when going down and early when going up. */
  plant(a: Agent, P: Pose, dt: number): void {
    const B = this.B, ctx = this.ctx, s = Math.sin(a.yaw), c = Math.cos(a.yaw), k = a.scale, p = P.p, L = this.land.get(a.clip)!, T = a.clip.plant!, want: number[] = [], R = P.rig, max = (R.thigh + R.shin) * .998; let drop = 0
    for (let i = 0; i < 2; i++) {
      const f = a.feet[i], fo = i ? B.footR : B.footL, th = fo - 2, to = fo + 1, W = (j: number) => [a.x + (c * p[j * 3] + s * p[j * 3 + 2]) * k, a.z + (-s * p[j * 3] + c * p[j * 3 + 2]) * k], [wx, wz] = W(fo), [vx, vz] = W(to), [a0, al, t0, tl] = T[i], A = frac(a.phase - a0) < al, Q = frac(a.phase - t0) < tl, l = L[i], ex = p[to * 3] - p[fo * 3], ez = p[to * 3 + 2] - p[fo * 3 + 2], tx = (c * ex + s * ez) * k * 1.06, tz = (-s * ex + c * ez) * k * 1.06
      if (a.fresh) { f.a = f.t = false; f.ox = f.oz = 0; f.h = f.h0 = a.base === undefined ? ctx.heightAt(wx, wz, a.y + .7) : this.floor(a, wx, wz) }
      const was = f.a || f.t
      if (A) { if (!f.a) { f.x = wx + f.ox; f.z = wz + f.oz } f.ox = f.x - wx; f.oz = f.z - wz }
      if (Q) { if (!f.t) { f.tx = vx + f.ox; f.tz = vz + f.oz } if (!A) { f.ox = f.tx - vx; f.oz = f.tz - vz } }
      if ((A || Q) && !was && a.base !== undefined) {      // it lands: where it really is counts, then the last centimetres, and only then its height
        const n = Math.hypot(tx, tz) || 1, ux = tx / n, uz = tz / n, y = f.shy ?? 0, e = this.fit(a, wx + f.ox + ux * y, wz + f.oz + uz * y, tx, tz), g = y + (Math.abs(e) < .2 ? e : 0); f.shy = 0; f.ox += ux * g; f.oz += uz * g; f.x += ux * g; f.z += uz * g; f.tx += ux * g; f.tz += uz * g
      }
      if ((A || Q) && !was && !a.fresh) tread(wx + f.ox, a.y, wz + f.oz, a.speed, a.id === this.F.visitor); f.a = A; f.t = Q; const m = Math.hypot(f.ox, f.oz); const far = a.base === undefined ? .2 : .28; if (m > far) { f.ox *= far / m; f.oz *= far / m }
      if (A || Q) { if (!was) f.h = this.tread(a, wx + f.ox, wz + f.oz, tx, tz); f.h0 = f.h }
      else {
        const q = Math.exp(-6 * dt), u = clamp(frac(a.phase - l.off) / l.swing, 0, 1); const rest = frac(l.t - a.phase) * a.clip.dist * k, lx = a.x + s * rest + (c * l.x + s * l.z) * k, lz = a.z + c * rest + (-s * l.x + c * l.z) * k, fit = a.base === undefined ? 0 : this.fit(a, lx, lz, tx, tz), len = Math.hypot(tx, tz) || 1, gx = tx / len * fit, gz = tz / len * fit, h = this.tread(a, lx + gx, lz + gz, tx, tz), up = h > f.h0; f.ox = gx + (f.ox - gx) * q; f.oz = gz + (f.oz - gz) * q; f.h = f.h0 + (h - f.h0) * ease(up ? u * 1.45 : (u - .3) / .7) + (Math.abs(h - f.h0) > .09 ? Math.sin(u * Math.PI) * .035 : 0)
        // The swinging foot goes over the edges of steps, not through them: it starts to rise a hand's breadth before each.
        if (Math.abs(a.grade) > .06 || h > f.h0 + .06) { const up0 = Math.min(p[fo * 3 + 1] - R.ankle, p[to * 3 + 1] - R.rest[to * 3 + 1]) * k;            // whichever hangs lower, ankle or toes
          for (let d = 0; d < .31; d += .1) { const need = this.tread(a, wx + f.ox + s * d, wz + f.oz + c * d, tx, tz) - d * 1.3 - up0 + .008; if (need > f.h) f.h = need } }
      }
      const py = A ? Math.min(p[fo * 3 + 1], R.ankle + .03) : p[fo * 3 + 1]; let lx = p[fo * 3] + (c * f.ox - s * f.oz) / k, lz = p[fo * 3 + 2] + (s * f.ox + c * f.oz) / k; const ly = py + (f.h - a.y) / k; f.px = wx + f.ox; f.pz = wz + f.oz
      if (a.base !== undefined) {      // the shoe as it really is: as soon as it comes down lower than the tread in front of it or behind it, it is held off that step
        const sole = a.y + (ly - R.ankle) * k, n = Math.hypot(tx, tz) || 1, now = f.shy ?? 0, x0 = f.px, z0 = f.pz, in1 = (m: number) => { const X = x0 + tx / n * m, Z = z0 + tz / n * m; return a.wall!(X, Z) || this.floor(a, X, Z) > sole - .1 }; let e = 0; if (!a.fresh && !f.a && !f.t && (in1(n + .08) || in1(-.08))) e = this.fit(a, x0, z0, tx, tz)
        f.shy = a.fresh ? 0 : now + (e - now) * (1 - Math.exp(-dt / (Math.abs(e) > Math.abs(now) ? .035 : .08))); f.px += tx / n * f.shy; f.pz += tz / n * f.shy; lx += (c * tx - s * tz) / n * f.shy / k; lz += (s * tx + c * tz) / n * f.shy / k
      }
       want.push(lx, ly, lz)
      const hx = p[th * 3] - lx, hz = p[th * 3 + 2] - lz; drop = Math.max(drop, p[th * 3 + 1] - ly - Math.sqrt(Math.max(.01, max * max - hx * hx - hz * hz)))
    }
    if (drop > 0) { drop = Math.min(drop, .24); for (let b = 0; b < P.set.count; b++) p[b * 3 + 1] -= drop }
    const g = clamp(a.grade, -.3, .3); for (let i = 0; i < 2; i++) this.leg(P, i ? B.footR : B.footL, want[i * 3], want[i * 3 + 1], want[i * 3 + 2], Math.abs(g) > .02 ? -Math.atan(g) * .8 : 0)
  }
  /** Moves an ankle to a point; the foot keeps the direction it had, tipped by the slope. */
  leg(P: Pose, fo: number, x: number, y: number, z: number, pitch: number): void {
    const d = P.d, p = P.p, o = P.rig.off, to = fo + 1, q = [d[fo * 4], d[fo * 4 + 1], d[fo * 4 + 2], d[fo * 4 + 3], d[to * 4], d[to * 4 + 1], d[to * 4 + 2], d[to * 4 + 3]]; reach(P, fo - 2, fo - 1, fo, x, y, z); d.set(q, fo * 4)
    if (pitch) { tilt(P, fo, pitch, 0, 0); tilt(P, to, pitch, 0, 0) }
    const n = fo * 4, ax = o[to * 3], ay = o[to * 3 + 1], az = o[to * 3 + 2], qx = d[n], qy = d[n + 1], qz = d[n + 2], qw = d[n + 3], tx = 2 * (qy * az - qz * ay), ty = 2 * (qz * ax - qx * az), tz = 2 * (qx * ay - qy * ax)
    p[to * 3] = p[fo * 3] + ax + qw * tx + qy * tz - qz * ty; p[to * 3 + 1] = p[fo * 3 + 1] + ay + qw * ty + qz * tx - qx * tz; p[to * 3 + 2] = p[fo * 3 + 2] + az + qw * tz + qx * ty - qy * tx
  }
  /** Standing or sitting: both feet on the ground below them. Heights are looked up now and then, not every frame. */
  private rest(a: Agent, P: Pose): void {
    const B = this.B, s = Math.sin(a.yaw), c = Math.cos(a.yaw), k = a.scale, p = P.p
    for (let i = 0; i < 2; i++) { const f = a.feet[i], fo = i ? B.footR : B.footL, x = p[fo * 3], y = p[fo * 3 + 1], z = p[fo * 3 + 2]; if (a.fresh || a.age <= 0) f.h = this.ctx.heightAt(a.x + (c * x + s * z) * k, a.z + (-s * x + c * z) * k, a.y + .45); const dy = (f.h - a.y) / k; if (Math.abs(dy) > .004) this.leg(P, fo, x, y + clamp(dy, -.5, .3), z, 0) }
  }
  /** Somebody on the grass lies with the slope. */
  private lean(a: Agent, P: Pose): void {
    if (Math.abs(a.grade) < .015) return
    const t = -Math.atan(a.grade) * .85, s = Math.sin(t), c = Math.cos(t), y = P.root[1], z = P.root[2]; turn(P, this.B.pelvis, t, 0, 0); P.root[1] = y * c - z * s; P.root[2] = y * s + z * c
  }
}
