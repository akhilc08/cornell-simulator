// What glows on the landmarks at night: the dials and the belfry of McGraw Tower, the slits of its stair, wall lamps, the portico of Goldwin Smith.
// Everything that glows is one mesh, one draw call, and only there at dusk and at night. By day a lamp is what the model says it is.
// The light that falls on the belfry is in core/arch/lamps.ts; here the lamps are put into the table of core/lamps.ts.
import * as THREE from 'three'
import type { Ctx } from '../../core/types'
import { BELFRY_UNIFORMS as U } from '../../core/arch/lamps'
import { lampLevel, lamps } from '../../core/lamps'
import { FOG_GLOW } from '../../core/fog-glow'

export interface LampIn { p: number[]; power: number; warm: boolean; r?: number }
export interface ClockIn { p: number[]; n: number[]; up: number[]; r: number; glow: boolean; glass?: number }
export interface LitHero { slug: string; at: THREE.Vector3; clocks: ClockIn[]; lamps: LampIn[] }

/** Colours in the scene's own unit (0.18 = grey), found by running the film curve backwards from the photographs. At night the light meter adds nearly a stop to them. */
const DIAL: V3 = [.66, .325, 0], LAMP: V3 = [11, 5.6, 1.7], BELFRY: V3 = [.8, .36, .02]
/** A lantern's body. up: from the lamp's point in the manifest to the middle of its glass. r0, r1: foot and head, to the corners. turn: degrees of the first corner. */
interface Body { sides: number; r0: number; r1: number; h: number; up: number; turn: number; out?: number }
type V3 = [number, number, number]

const TURN = Math.PI / 180 * 2.25                                     // every building of the quad stands 2.2 to 2.35 degrees off north
const hex = (k: number): Body => ({ sides: 6, r0: .1 * k + .002, r1: .155 * k + .001, h: .31 * k, up: 0, turn: 0 })
/** The lamps whose models carry a lantern or globes of their own. Sizes from art/heroes and art/kit_ext, checked in the finished files. */
function bodyOf(slug: string, l: LampIn): Body | V3[] | number | null {
  const [x, y, z] = l.p
  switch (slug) {
    // Small flat lamps in the arches of the side doors; the lantern over the middle one. Its lamp point was once at the bracket's top (z 5.0) and is a hand below the hood in newer builds.
    case 'morrill-hall': return Math.abs(y) > 2 ? .05 : { sides: 4, r0: .1495, r1: .2595, h: .445, up: z > 4.7 ? -.984 : .025, out: z > 4.7 ? -.105 : 0, turn: 45 }
    case 'mcgraw-hall': return hex(x > 10 ? 1.2 : .62)
    case 'white-hall': return z > 4.6 ? hex(1.15) : .078
    case 'tjaden-hall': return y < 0 ? { sides: 6, r0: .0835, r1: .1435, h: .272, up: -.0575, turn: 30 } : .055
    case 'lincoln-hall': return z > 5.3 ? { sides: 6, r0: .1285, r1: .2445, h: .43, up: .135, turn: 0 } : z > 3.5 && z < 4 ? .152 : .05
    // Three globes on each bronze bracket: along the wall, up, out from the lamp's point.
    case 'goldwin-smith-hall': return x < -10 ? [[0, -.07, .07], [-.24, -.16, -.05], [.24, -.16, -.05]] : .05
    case 'uris-library': return Array.from({ length: 6 }, (_, i): V3 => [.44 * Math.cos(i * Math.PI / 3), .19, .44 * Math.sin(i * Math.PI / 3)])
    case 'sibley-hall': return z > 5.5 ? null : .05                   // the two in the porch have no body to see
    case 'olin-library': case 'stimson-hall': return .05
  }
  return l.r ?? .07
}

/** Which way the wall behind a lamp looks, as the angle of "along the wall" in the plan (data axes). */
function along(slug: string, l: LampIn): number { return slug === 'tjaden-hall' ? TURN : TURN + (l.p[0] > 0 ? Math.PI / 2 : -Math.PI / 2) }

export class NightLights {
  private mesh: THREE.Mesh | null = null
  private dials: THREE.Mesh | null = null
  private glass = new THREE.MeshBasicMaterial({ vertexColors: true })
  private beacon: THREE.Mesh | null = null
  private mat = new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide })
  private tower = -1
  constructor(private ctx: Ctx, root: THREE.Group, private heroes: LitHero[]) {
    const P: number[] = [], C: number[] = [], I: number[] = [], D: [number[], number[], number[]] = [[], [], []]; this.mat.name = 'hero lights'; this.glass.name = 'lit dials'
    const dialVert = (x: number, y: number, z: number, k: number) => { D[0].push(x, y, z); D[1].push(k, k, k); return D[0].length / 3 - 1 }
    const vert = (x: number, y: number, z: number, c: V3, k = 1) => { P.push(x, y, z); C.push(c[0] * k, c[1] * k, c[2] * k); return P.length / 3 - 1 }
    const ball = (c: THREE.Vector3, r: number, k: number) => {
      const g = new THREE.SphereGeometry(r, 12, 8), p = g.attributes.position, i0 = P.length / 3; for (let i = 0; i < p.count; i++) vert(c.x + p.getX(i), c.y + p.getY(i), c.z + p.getZ(i), LAMP, k)
      for (const i of g.index!.array) I.push(i0 + i); g.dispose()
    }
    for (const [n, h] of heroes.entries()) {
      for (const c of h.clocks) if (c.glow) this.dial(h, c, dialVert, D[2])
      for (const l of h.lamps) {
        const w = along(h.slug, l), at = new THREE.Vector3(h.at.x + l.p[0], h.at.y + l.p[2], h.at.z - l.p[1]), b = bodyOf(h.slug, l)
        const X = new THREE.Vector3(Math.cos(w), 0, -Math.sin(w)), O = new THREE.Vector3(Math.sin(w), 0, Math.cos(w))      // along the wall, out of it
        let mid = at.clone()
        if (typeof b === 'number') ball(at, b, h.slug === 'lincoln-hall' && b > .1 ? .35 : .8)
        else if (Array.isArray(b)) for (const q of b) ball(at.clone().addScaledVector(X, q[0]).addScaledVector(O, q[2]).add(new THREE.Vector3(0, q[1], 0)), h.slug === 'uris-library' ? .057 : .1135, h.slug === 'uris-library' ? .6 : .4)
        else if (b) {
          // Panes of a lantern: brightest at the height of the bulb, darker at head and foot, so that the glass has depth and the bars stand out.
          mid.y += b.up; mid.addScaledVector(O, b.out ?? 0); const rows = [[0, .3], [.3, .8], [.55, 1], [.8, .7], [1, .3]]
          for (let s = 0; s < b.sides; s++) {
            const i0 = P.length / 3
            for (const [t, k] of rows) for (const e of [0, 1]) { const a = THREE.MathUtils.degToRad(b.turn) + (s + e) / b.sides * Math.PI * 2, r = b.r0 + (b.r1 - b.r0) * t, q = mid.clone().addScaledVector(X, r * Math.cos(a)).addScaledVector(O, r * Math.sin(a)); vert(q.x, q.y + (t - .5) * b.h, q.z, LAMP, k * .42) }
            for (let j = 0; j < rows.length - 1; j++) { const q = i0 + j * 2; I.push(q, q + 1, q + 3, q, q + 3, q + 2) }
          }
        }
        if (h.slug !== 'goldwin-smith-hall' || l.p[0] > -10) /* its brackets hang in the light of the portico */ lamps.add({ a: mid, power: .13 * l.power, reach: 14, soft: 2 })
      }
      if (h.slug === 'goldwin-smith-hall') {
        // Uplights along the foot of the wall behind the columns. x, y, z in the building's own axes: wall at -13.66, columns at -18.78, floor at 0.92.
        const p = (x: number, y: number, z: number) => { const c = Math.cos(TURN), s = Math.sin(TURN); return new THREE.Vector3(h.at.x + x * c - y * s, h.at.y + z, h.at.z - (x * s + y * c)) }
        lamps.add({ a: p(-15.5, -7.1, 1.35), b: p(-15.5, 7.5, 1.35), power: .125, reach: 17, soft: .35, lead: 60 })
        lamps.add({ a: p(-17.3, -7.1, 4.2), b: p(-17.3, 7.5, 4.2), power: .17, reach: 24, soft: 1, lead: 60 })   // what the walls throw back: on the backs of the columns, the ceiling, the steps and the lawn
      }
      if (h.slug === 'mcgraw-tower') {
        this.tower = n; const e = h.clocks.find(c => c.n[0] > .7) ?? { n: [1, 0, 0] }
        U.uBelfry.value.set(h.at.x, h.at.y, h.at.z, 0); U.uBelfryX.value.set(e.n[0], -e.n[1]); this.farBelfry(h, e.n, root)
      }
    }
    if (I.length) root.add(this.mesh = this.make('hero lights', P, C, I)); if (D[2].length) root.add(this.dials = this.make('lit dials', ...D, this.glass))
  }
  private make(name: string, P: number[], C: number[], I: number[], mat: THREE.Material = this.mat): THREE.Mesh {
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I)
    const m = new THREE.Mesh(g, mat); m.name = name; m.visible = false; m.matrixAutoUpdate = false; m.frustumCulled = false; return m
  }
  /** Milk glass lit from behind, in front of the model's own white glass and behind its iron. */
  private dial(h: LitHero, c: ClockIn, vert: (x: number, y: number, z: number, k: number) => number, I: number[]): void {
    const n = new THREE.Vector3(c.n[0], c.n[2], -c.n[1]), up = new THREE.Vector3(c.up[0], c.up[2], -c.up[1]), x = new THREE.Vector3().crossVectors(up, n), o = new THREE.Vector3(h.at.x + c.p[0], h.at.y + c.p[2], h.at.z - c.p[1]).addScaledVector(n, c.glass ?? -.047)
    const rings = [0, .3, .6, .85, .97], S = 48, i0 = vert(o.x, o.y, o.z, .97)
    for (const [j, r] of rings.slice(1).entries()) for (let s = 0; s < S; s++) {
      const a = s / S * Math.PI * 2, q = o.clone().addScaledVector(x, Math.cos(a) * r * c.r).addScaledVector(up, Math.sin(a) * r * c.r).addScaledVector(n, h.slug === 'mcgraw-tower' ? Math.max(0, 3.69 - .0093 * (c.p[2] + Math.sin(a) * r * c.r) - 3.41) : 0) /* the shaft leans in, and its glass with it */, lamps = .5 + .5 * Math.cos(a * 4 + .8)
      vert(q.x, q.y, q.z, [1.02, 1.08, 1, .74][j] * (1 + .07 * (lamps - .5)))
      const b = i0 + 1 + j * S, t = (s + 1) % S; if (j === 0) I.push(i0, b + s, b + t); else I.push(b - S + s, b + s, b + t, b - S + s, b + t, b - S + t)
    }
  }
  /** The massing model has dark plates for the openings of the belfry. From half a mile away they are what one sees, so they get light of their own. */
  private farBelfry(h: LitHero, e: number[], root: THREE.Group): void {
    const P: number[] = [], C: number[] = [], I: number[] = [], E = new THREE.Vector3(e[0], 0, -e[1]), N = new THREE.Vector3(-e[1], 0, -e[0])
    for (const [X, O] of [[E, N], [E, N.clone().negate()], [N, E], [N, E.clone().negate()]]) for (const c of [-1.25, 0, 1.25]) {
      const i0 = P.length / 3, rows: [number, number, number][] = [[33.29, .43, 1.3], [34.6, .43, .8], [36.2, .43, .6], [37.16, .43, .85], [37.45, .3, 1.1], [37.59, .02, 1.1]]
      for (const [y, w, k] of rows) for (const s of [-1, 1]) { const u = c + s * w; P.push(h.at.x + X.x * u + O.x * 3.45, h.at.y + y, h.at.z + X.z * u + O.z * 3.45); C.push(BELFRY[0] * k, BELFRY[1] * k, BELFRY[2] * k) }
      for (let j = 0; j < rows.length - 1; j++) { const q = i0 + j * 2; I.push(q, q + 1, q + 3, q, q + 3, q + 2) }
    }
    this.beacon = this.make('belfry from afar', P, C, I); root.add(this.beacon)
  }
  /** night: 0..1. far: the tower is showing its massing model. */
  update(night: number, far: boolean): void {
    const on = night > .01; if (this.mesh) this.mesh.visible = on; if (this.dials) this.dials.visible = on; if (this.beacon) this.beacon.visible = on && far
    if (!on) { U.uBelfry.value.w = 0; FOG_GLOW.color.setScalar(0); return }
    // Real lamps grow stronger in the picture as the evening darkens; what the picture can show of them has a ceiling.
    const u = this.ctx.globals.uNits.value, level = lampLevel(night, u); this.mat.color.setScalar(level)   // the last factor: at dusk the light meter looks at the bright sky and leaves less for the lamps
    const E = this.ctx.globals.uSkyE.value as THREE.Color, w = .12 / Math.PI, T = this.heroes[this.tower], glare = T ? 1 + .7 * THREE.MathUtils.smoothstep(this.ctx.camera.position.distanceTo(T.at), 150, 1200) : 1, fog = Math.min(1 / Math.max(FOG_GLOW.through, .03), 12) /* far brighter in life than the picture can show: fog takes its share first */; /* a small bright thing far away dazzles more than its few pixels can show */ this.glass.color.setRGB(E.r * w + DIAL[0] * level * glare * fog, E.g * w + DIAL[1] * level * glare * fog, E.b * w + DIAL[2] * level * glare * fog)   // the milk glass still shows the evening sky
    if (T) { FOG_GLOW.at.set(T.at.x, T.at.y + 32.5, T.at.z); FOG_GLOW.color.setRGB(DIAL[0] * level, DIAL[1] * level, DIAL[2] * level) }
    U.uBelfry.value.w = 25 * level * Math.min(fog, 5)
  }
  get towerIndex(): number { return this.tower }
}
