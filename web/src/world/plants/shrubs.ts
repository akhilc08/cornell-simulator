// Shrubs and hedges, one by one as the lidar measured them. Each is a lumpy form covered with sprigs of real scanned leaves. Sprigs are not stored: the vertex
// shader works them out from the shrub and a number. Far shrubs carry fewer, larger sprigs, and the last one always fades, so nothing pops.
import * as THREE from 'three'
import type { Ctx } from '../../core/types'
import { inflate } from '../terrain/ground-data'
import { seeThrough } from './see'

export interface ShrubData { n: number; x: Float32Array; y: Float32Array; z: Float32Array; a: Float32Array; b: Float32Array; h: Float32Array; yaw: Float32Array; kind: Uint8Array; flags: Uint8Array; seed: Uint8Array; mass: Uint8Array; kinds: string[] }

/** Scene axes: x east, y up, z south. */
export async function loadShrubs(ctx: Ctx): Promise<ShrubData> {
  const j = await ctx.assets.json<any>('plants/shrubs.json'), u = await inflate(await ctx.assets.bin('plants/' + j.file)), v = new DataView(u.buffer, u.byteOffset, u.byteLength), n = j.count, S = j.stride, f = () => new Float32Array(n), b = () => new Uint8Array(n)
  const d: ShrubData = { n, x: f(), y: f(), z: f(), a: f(), b: f(), h: f(), yaw: f(), kind: b(), flags: b(), seed: b(), mass: b(), kinds: j.kinds }
  for (let i = 0, o = 0; i < n; i++, o += S) {
    d.x[i] = v.getUint16(o, true) / 10 - 1500; d.z[i] = 1500 - v.getUint16(o + 2, true) / 10; d.y[i] = v.getUint16(o + 4, true) / 100 + 100 - 0
    d.a[i] = u[o + 6] / 50; d.b[i] = u[o + 7] / 50; d.h[i] = u[o + 8] / 50; d.yaw[i] = (u[o + 9] / 256) * Math.PI; d.kind[i] = u[o + 10]; d.flags[i] = u[o + 11]; d.seed[i] = u[o + 12]; d.mass[i] = u[o + 13]
  }
  // y in the file is north, turn it south.
  clear(d); solid(ctx, d); return d
}
/** Hedges and bushes that reach the hips stop a walker. Outline a little inside the leaves, so that he brushes them. */
function solid(ctx: Ctx, d: ShrubData): void {
  for (let i = 0; i < d.n; i++) {
    if (d.h[i] < .6 || Math.min(d.a[i], d.b[i]) < .2 || d.x[i] < -500 || d.x[i] > 700 || d.z[i] < -700 || d.z[i] > 400) continue
    const c = Math.cos(d.yaw[i]), s = Math.sin(d.yaw[i]), a = d.a[i] * .82, b = d.b[i] * .82, k = d.flags[i] & 1 ? 1 : .72, at = (u: number, v: number): [number, number] => [d.x[i] + u * c + v * s, d.z[i] - u * s + v * c]
    ctx.addCollider({ poly: k === 1 ? [at(-a, -b), at(a, -b), at(a, b), at(-a, b)] : [at(-a, 0), at(-a * k, -b * k), at(0, -b), at(a * k, -b * k), at(a, 0), at(a * k, b * k), at(0, b), at(-a * k, b * k)], y0: d.y[i] - .5, y1: d.y[i] + d.h[i] * .9 })
  }
}
/** Places where photographs show plain lawn: x0, x1 east, y0, y1 north, and whether what stands at a wall goes too. */
const PLAIN: [number, number, number, number, boolean][] = [[33, 95, 57, 66, true], [8, 96, 66, 335, false], [115, 137, 47.9, 60, true], [143, 160, 48.4, 58.5, true]]     // north front of Olin; the open lawns of the Arts Quad; round the four skylights in Stimson's lawn: shrubs in 2018, mown grass in the flight of 2023 and the photographs of 2025
function clear(d: ShrubData): ShrubData {
  let n = 0; const A = [d.x, d.y, d.z, d.a, d.b, d.h, d.yaw, d.kind, d.flags, d.seed, d.mass]
  for (let i = 0; i < d.n; i++) { const x = d.x[i], y = -d.z[i]; if (PLAIN.some(r => x > r[0] && x < r[1] && y > r[2] && y < r[3] && (r[4] || !(d.flags[i] & 4)))) continue; for (const a of A) a[n] = a[i]; n++ }
  if (n < d.n) console.info(`shrubs: ${d.n - n} taken off lawns that are plain in photographs`)
  return Object.assign(d, { n }, Object.fromEntries(Object.entries(d).filter(([, v]) => ArrayBuffer.isView(v)).map(([k, v]) => [k, (v as any).subarray(0, n)])))
}

type V3 = [number, number, number]
/** Seasons in the order of uSeason. tint = multiplier of the scan, or with `is` the colour itself (linear). cover = share of leaves that are out. */
interface Look { tint: V3; is?: boolean; cover?: number }
interface Kind {
  name: string; dens: number; shine: number; lumps: number; round: number; up: number; vase: number; stems: boolean; seasons: [Look, Look, Look, Look]
  sprig(b: SprigBuilder): void
}

/** The part of each atlas cell that holds something: u0, v0 (base), u1, v1 (tip), in cell units. */
const RECT: Record<number, [number, number, number, number]> = {
  0: [0.35, 0.0, 0.65, 1], 1: [0.33, 0, 0.68, 1], 2: [0.18, 0, 0.82, 0.96], 3: [0.18, 0, 0.82, 0.96], 4: [0.27, 0, 0.73, 1], 5: [0.28, 0, 0.72, 1], 6: [0.32, 0, 0.68, 1], 7: [0.3, 0, 0.7, 1], 8: [0.15, 0, 0.85, 1], 9: [0.28, 0, 0.72, 1], 10: [0.2, 0, 0.8, 1], 11: [0.22, 0, 0.78, 1],
  12: [0.05, 0, 0.95, 0.97], 13: [0, 0, 1, 1], 14: [0.05, 0.05, 0.95, 0.95], 15: [0, 0.05, 1, 1],
}

export class SprigBuilder {
  p: number[] = []; n: number[] = []; uv: number[] = []; idx: number[] = []
  private r: () => number
  constructor(seed: number) { let s = seed * 7919 + 17; this.r = () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646 } }
  rnd(a = 0, b = 1): number { return a + (b - a) * this.r() }
  /** One leaf or spray: base at `at`, pointing along `dir`, upper side towards `face`, len x wid metres, drooping by `droop` radians over its length, folded by `fold`. */
  leaf(cell: number, at: V3, dir: V3, face: V3, len: number, wid: number, o: { droop?: number; seg?: number; fold?: number; flower?: boolean } = {}): void {
    const D = new THREE.Vector3(...dir).normalize(), F = new THREE.Vector3(...face), X = new THREE.Vector3().crossVectors(D, F).normalize(); F.crossVectors(X, D).normalize()
    const seg = o.seg ?? 2, droop = o.droop ?? 0.5, fold = o.fold ?? 0.25, [u0, v0, u1, v1] = RECT[cell], cx = cell % 4, cy = Math.floor(cell / 4), base = this.p.length / 3, P = new THREE.Vector3(...at), q = new THREE.Vector3()
    for (let i = 0; i <= seg; i++) {
      const t = i / seg, a = -droop * t, d = D.clone().multiplyScalar(Math.cos(a)).addScaledVector(F, Math.sin(a)), f = F.clone().multiplyScalar(Math.cos(a)).addScaledVector(D, -Math.sin(a))
      if (i) P.addScaledVector(d, len / seg)
      for (const s of [-1, 1]) {
        q.copy(P).addScaledVector(X, (s * wid) / 2).addScaledVector(f, Math.abs(s) * fold * wid * 0.25); this.p.push(q.x, q.y, q.z)
        const n = f.clone().addScaledVector(X, -s * fold).normalize(); this.n.push(n.x, n.y, n.z)
        this.uv.push((cx + (s < 0 ? u0 : u1)) / 4, (cy + 1 - (v0 + (v1 - v0) * t)) / 4)
      }
      if (i < seg) { const k = base + i * 2; this.idx.push(k, k + 1, k + 2, k + 1, k + 3, k + 2) }
    }
  }
  /** Leaves along a twig. */
  twig(cells: number[], n: number, len: number, leafLen: number, leafWid: number, o: { open?: number; droop?: number; opposite?: boolean; seg?: number; fold?: number } = {}): void {
    for (let i = 0; i < n; i++) {
      const pair = o.opposite ? Math.floor(i / 2) : i, t = o.opposite ? (pair + 0.5) / (n / 2) : (i + 0.6) / n, turn = o.opposite ? pair * 1.571 + (i % 2) * Math.PI + this.rnd(-0.25, 0.25) : i * 2.4 + this.rnd(-0.3, 0.3), open = (o.open ?? 1.0) * (1 - 0.55 * t) + this.rnd(-0.1, 0.1), s = this.rnd(0.78, 1.12) * (1 - 0.25 * t)
      const dir: V3 = [Math.sin(open) * Math.cos(turn), Math.cos(open), Math.sin(open) * Math.sin(turn)], face: V3 = [-Math.cos(open) * Math.cos(turn), Math.sin(open), -Math.cos(open) * Math.sin(turn)]
      this.leaf(cells[Math.floor(this.rnd() * cells.length)], [Math.sin(t * 2) * 0.004, len * t, 0], dir, face, leafLen * s, leafWid * s, { droop: (o.droop ?? 0.5) * this.rnd(0.6, 1.3), seg: o.seg ?? 1, fold: o.fold })
    }
  }
}

const same = (tint: V3, cover = 1): Look => ({ tint, cover }), is = (tint: V3, cover = 1): Look => ({ tint, is: true, cover })
const KINDS: Record<string, Kind> = {
  yew: { name: 'yew', dens: 420, shine: 0.45, lumps: 0.16, round: 2.6, up: 0.5, vase: 0, stems: false, seasons: [same([1.05, 1.12, 0.85]), same([1, 1, 1]), same([0.95, 0.95, 0.95]), same([1.0, 0.92, 0.88])],
    sprig(b) { for (let i = 0; i < 2; i++) { const a = i * 1.35 + b.rnd(-0.3, 0.3), t = b.rnd(0.15, 0.6); b.leaf(2 + i, [0, -0.03, 0], [Math.sin(t) * Math.cos(a), Math.cos(t), Math.sin(t) * Math.sin(a)], [-Math.cos(t) * Math.cos(a), Math.sin(t), -Math.cos(t) * Math.sin(a)], 0.125, 0.092, { droop: 0.5, fold: 0.35 }) } } },
  boxwood: { name: 'boxwood', dens: 900, shine: 0.7, lumps: 0.07, round: 3.2, up: 0.35, vase: 0, stems: false, seasons: [same([1.0, 1.18, 0.7]), same([1, 1, 1]), same([1, 0.98, 0.95]), same([1.18, 0.98, 0.7])],
    sprig(b) { for (let i = 0; i < 2; i++) { const a = i * 1.5 + b.rnd(-0.3, 0.3), t = b.rnd(0.05, 0.35); b.leaf(i, [0, -0.02, 0], [Math.sin(t) * Math.cos(a), Math.cos(t), Math.sin(t) * Math.sin(a)], [-Math.cos(t) * Math.cos(a), Math.sin(t), -Math.cos(t) * Math.sin(a)], 0.082, 0.03, { droop: 0.25, seg: 1, fold: 0.5 }) } } },
  rhododendron: { name: 'rhododendron', dens: 95, shine: 0.75, lumps: 0.26, round: 2.1, up: 0.45, vase: 0.15, stems: true, seasons: [same([1.0, 1.05, 0.9]), same([1, 1, 1]), same([0.95, 0.97, 0.95]), same([0.95, 0.9, 0.85])],
    sprig(b) { for (let i = 0; i < 8; i++) { const a = (i / 8) * 6.283 + b.rnd(-0.2, 0.2), t = b.rnd(0.9, 1.45), s = b.rnd(0.8, 1.1); b.leaf(4 + (i % 2), [0, 0, 0], [Math.sin(t) * Math.cos(a), Math.cos(t), Math.sin(t) * Math.sin(a)], [-Math.cos(t) * Math.cos(a), Math.sin(t), -Math.cos(t) * Math.sin(a)], 0.125 * s, 0.047 * s, { droop: 0.7, fold: 0.45 }) } } },
  juniper: { name: 'juniper', dens: 330, shine: 0.2, lumps: 0.3, round: 2.2, up: 0.1, vase: 0, stems: false, seasons: [same([1, 1.05, 0.95]), same([1, 1, 1]), same([1, 0.95, 0.95]), same([1.25, 0.9, 0.95])],
    sprig(b) { for (let i = 0; i < 2; i++) { const a = i * 1.4 + b.rnd(-0.4, 0.4), t = b.rnd(0.2, 0.7); b.leaf(6 + i, [0, -0.03, 0], [Math.sin(t) * Math.cos(a), Math.cos(t), Math.sin(t) * Math.sin(a)], [-Math.cos(t) * Math.cos(a), Math.sin(t), -Math.cos(t) * Math.sin(a)], 0.17, 0.062, { droop: 0.6, fold: 0.3 }) } } },
  burning_bush: { name: 'burning_bush', dens: 210, shine: 0.3, lumps: 0.2, round: 2.3, up: 0.45, vase: 0.35, stems: true, seasons: [same([0.95, 1.25, 0.55], 0.75), same([0.95, 1, 0.9]), is([0.3, 0.026, 0.034], 0.92), same([1, 1, 1], 0)],
    sprig(b) { b.twig([8], 8, 0.13, 0.05, 0.026, { opposite: true, open: 1.1 }) } },
  forsythia: { name: 'forsythia', dens: 170, shine: 0.25, lumps: 0.32, round: 2.0, up: 0.6, vase: 0.4, stems: true, seasons: [same([1.05, 1.35, 0.5], 0.5), same([1, 1.05, 0.85]), is([0.24, 0.2, 0.04], 0.85), same([1, 1, 1], 0)],
    sprig(b) { b.twig([9], 7, 0.17, 0.085, 0.034, { opposite: true, open: 0.95, droop: 0.7 }) } },
  viburnum: { name: 'viburnum', dens: 150, shine: 0.25, lumps: 0.26, round: 2.2, up: 0.4, vase: 0.3, stems: true, seasons: [same([1.05, 1.3, 0.6], 0.7), same([0.92, 1, 0.9]), is([0.17, 0.042, 0.03], 0.8), same([1, 1, 1], 0.01)],
    sprig(b) { b.twig([11, 8], 7, 0.14, 0.085, 0.052, { opposite: true, open: 1.05, droop: 0.6 }) } },
  hydrangea: { name: 'hydrangea', dens: 80, shine: 0.2, lumps: 0.18, round: 2.4, up: 0.6, vase: 0.1, stems: true, seasons: [same([1.0, 1.3, 0.6], 0.6), same([1, 1.05, 0.9]), is([0.2, 0.15, 0.04], 0.7), is([0.16, 0.1, 0.055], 0.05)],
    sprig(b) { b.twig([11], 6, 0.12, 0.14, 0.09, { opposite: true, open: 1.15, droop: 0.6, seg: 2 }) } },
  spirea: { name: 'spirea', dens: 380, shine: 0.15, lumps: 0.14, round: 2.4, up: 0.6, vase: 0.15, stems: true, seasons: [same([1.15, 1.3, 0.45], 0.9), same([1.05, 1.1, 0.8]), is([0.42, 0.15, 0.03], 0.85), same([1, 1, 1], 0)],
    sprig(b) { b.twig([9], 8, 0.11, 0.038, 0.014, { open: 0.85 }) } },
  lilac: { name: 'lilac', dens: 130, shine: 0.3, lumps: 0.24, round: 2.1, up: 0.55, vase: 0.4, stems: true, seasons: [same([1, 1.25, 0.65], 0.75), same([1, 1, 1]), is([0.19, 0.19, 0.045], 0.7), same([1, 1, 1], 0)],
    sprig(b) { b.twig([10], 7, 0.13, 0.095, 0.062, { opposite: true, open: 1.0, droop: 0.5 }) } },
}

/** Where a point of the form lies: used by sprigs and cores, so they always fit. d = direction on the unit sphere. */
const FORM = /* glsl */`
uniform float uTime, uLens; uniform vec3 uWind, uEye; uniform vec4 uSeason; uniform float uLeaf, uSnow; uniform vec4 uForm; // lumps, roundness, -, vase
attribute vec4 iA, iB; attribute vec2 iC;  // x y z turn / half length, half width, height, seed / first number, how many
float fH(vec3 p) { p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
float fN(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(mix(fH(i), fH(i + vec3(1, 0, 0)), f.x), mix(fH(i + vec3(0, 1, 0)), fH(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(fH(i + vec3(0, 0, 1)), fH(i + vec3(1, 0, 1)), f.x), mix(fH(i + vec3(0, 1, 1)), fH(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
vec3 form(vec3 d, vec4 B, bool hedge, out vec3 n) {
  float p = hedge ? 7. : uForm.y, lump = hedge ? .05 : uForm.x; vec3 q = abs(d); float s = pow(pow(q.x, p) + pow(q.z, p) + pow(q.y, p), -1. / p);
  vec3 u = d * s, seedv = vec3(B.w * 37.1, B.w * 11.7, B.w * 71.3); n = sign(d) * pow(abs(u), vec3(p - 1.)) / vec3(B.x, B.z, B.y); n = normalize(n);
  float L = max(B.x, B.z), wob = (fN(d * 1.7 + seedv) - .5) * 1.3 + (fN(d * 4.3 + seedv * 1.7) - .5) * .8; u *= 1. + lump * wob;
  if (!hedge) { float y = clamp(u.y, 0., 1.); u.xz *= 1. - uForm.w * .75 * (1. - y) * (1. - y); }
  return vec3(u.x * B.x, u.y * B.z, u.z * B.y);
}
`
const SPRIG_VERT = /* glsl */`
  float num = aId + iC.x, keep = clamp(iC.y - num, 0., 1.); bool hedge = iB.w >= 1.; vec4 B = vec4(iB.xyz, fract(iB.w)); vec3 sk = vec3(num * .137 + 1.3, B.w * 91.7, num * .0113 + B.w * 7.);
  float r1 = fH(sk), r2 = fH(sk + 5.1), r3 = fH(sk + 9.7), r4 = fH(sk + 14.3), r5 = fH(sk + 20.9);
  // Even points over the dome, down to the ground.
  float cy = mix(-.12, 1., r1), sy = sqrt(max(1. - cy * cy, 0.)), ph = r2 * 6.28318; vec3 nn, sd = vec3(sy * cos(ph), max(cy, .0) + .02, sy * sin(ph)), P = form(normalize(sd), B, hedge, nn); if (cy < 0.) P.y *= .5;
  float ct = cos(iA.w), st = sin(iA.w); mat2 turn = mat2(ct, -st, st, ct); P.xz = turn * P.xz; nn.xz = turn * nn.xz;
  float cover = dot(uCover, uSeason), out_ = step(r3, cover); keep *= out_ > .5 ? 1. : 0.; vec3 W = iA.xyz + P; float d = distance(uEye, W) * uLens, big = (clamp(d / 8., 1., 2.5) + 2. * smoothstep(45., 110., d)) * mix(.75, 1.2, r4) * (1. - smoothstep(125., 150., d));
  // Leaves come out small in spring.
  big *= mix(1., mix(.6, .9, r5), uSeason.x * step(.5, uDecid)); P *= mix(1., .86 + .16 * r5, step(.02, uForm.x));
  vec3 ax = normalize(nn + vec3(0., uUp, 0.) + (vec3(r3, r4, r5) - .5) * .9), tx = normalize(cross(ax, abs(ax.y) < .9 ? vec3(0., 1., 0.) : vec3(1., 0., 0.))), bx = cross(ax, tx); float ro = r5 * 6.28318, cr = cos(ro), sr = sin(ro); vec3 X = tx * cr + bx * sr, Z = cross(X, ax);
  vec3 lp = position * big * keep, bp = P + X * lp.x + ax * lp.y + Z * lp.z; float sway = sin(uTime * (1.7 + r4) + r1 * 6.3 + W.x) * .5 + .5; bp += vec3(uWind.x, 0., uWind.z) * sway * .012 * (P.y + .1);
  vec3 objectNormal = normalize(X * normal.x + ax * normal.y + Z * normal.z); objectNormal = normalize(mix(objectNormal, nn, clamp(d / 60., 0., .6)));
  vUv2 = uv; vNs = nn; vS = vec4(clamp(P.y / max(B.z, .1), 0., 1.), r4, r5, clamp((d - 8.) / 50., 0., 1.)); vec3 transformed = iA.xyz + bp;
`

export class ShrubField {
  readonly group = new THREE.Group()
  private sets: { k: Kind; id: number; sprigs: THREE.Mesh; core: THREE.Mesh; stems?: THREE.Mesh; tris: number; nS: number; nC: number; nT: number }[] = []
  private cells = new Map<number, Int32Array>()
  private uEye = { value: new THREE.Vector3() }
  private uLens = { value: 1 }
  private fr = new THREE.Frustum(); private m = new THREE.Matrix4(); private sph = new THREE.Sphere()
  private area: Float32Array
  detail = 1
  static readonly CELL = 32
  static readonly PER = 256

  constructor(private ctx: Ctx, readonly d: ShrubData, atlas: THREE.Texture) {
    this.group.name = 'shrubs'
    const by = new Map<number, number[]>()
    this.area = new Float32Array(d.n)
    for (let i = 0; i < d.n; i++) { const k = this.key(d.x[i], d.z[i]); let c = by.get(k); if (!c) by.set(k, c = []); c.push(i); const r = (d.a[i] + d.b[i]) / 2; this.area[i] = Math.PI * r * r * 0.9 + 2 * Math.PI * r * d.h[i] * 0.78 }
    for (const [k, v] of by) this.cells.set(k, Int32Array.from(v))
    d.kinds.forEach((n, id) => { const k = KINDS[n]; if (k) this.make(k, id, atlas) })
  }
  private key(x: number, z: number): number { return (Math.floor(x / ShrubField.CELL) + 512) * 1024 + Math.floor(z / ShrubField.CELL) + 512 }

  private make(k: Kind, id: number, atlas: THREE.Texture): void {
    const b = new SprigBuilder(id + 1), variants: SprigBuilder[] = []; for (let v = 0; v < 4; v++) { const q = new SprigBuilder(id * 10 + v + 1); k.sprig(q); variants.push(q) } void b
    const N = ShrubField.PER, vs = variants.map(v => v.p.length / 3), total = Array.from({ length: N }, (_, i) => vs[i % 4]).reduce((a, c) => a + c, 0), ni = Array.from({ length: N }, (_, i) => variants[i % 4].idx.length).reduce((a, c) => a + c, 0)
    const pos = new Float32Array(total * 3), nor = new Float32Array(total * 3), uv = new Float32Array(total * 2), idn = new Float32Array(total), idx = total > 65535 ? new Uint32Array(ni) : new Uint16Array(ni)
    for (let i = 0, o = 0, q = 0; i < N; i++) { const v = variants[i % 4], n = vs[i % 4]; pos.set(v.p, o * 3); nor.set(v.n, o * 3); uv.set(v.uv, o * 2); idn.fill(i, o, o + n); for (const e of v.idx) idx[q++] = e + o; o += n }
    const inst = (g: THREE.InstancedBufferGeometry, max: number) => { for (const [n, s] of [['iA', 4], ['iB', 4], ['iC', 2]] as const) { const a = new THREE.InstancedBufferAttribute(new Float32Array(max * s), s); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, a) } g.instanceCount = 0; return g }
    const g = inst(new THREE.InstancedBufferGeometry(), 1400); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setAttribute('aId', new THREE.BufferAttribute(idn, 1)); g.setIndex(new THREE.BufferAttribute(idx, 1))
    const U = {
      uForm: { value: new THREE.Vector4(k.lumps, k.round, 0, k.vase) }, uUp: { value: k.up }, uDecid: { value: k.seasons[3].cover === undefined || k.seasons[3].cover > 0.5 ? 0 : 1 }, uShine: { value: k.shine }, tLeaves: { value: atlas }, uEye: this.uEye, uLens: this.uLens,
      uCover: { value: new THREE.Vector4(...k.seasons.map(s => s.cover ?? 1) as [number, number, number, number]) }, uTint: { value: k.seasons.map(s => new THREE.Vector4(...s.tint, s.is ? 1 : 0)) },
    }
    const VPARS = `${FORM}\nattribute float aId; uniform vec4 uCover; uniform float uUp, uDecid; varying vec2 vUv2; varying vec3 vNs; varying vec4 vS;`
    const mat = new THREE.MeshLambertMaterial({ side: THREE.DoubleSide })
    const wire = (m: THREE.Material, depth: boolean) => {
      m.onBeforeCompile = s => {
        Object.assign(s.uniforms, this.ctx.globals, U)
        s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + VPARS)
        if (depth) { s.vertexShader = s.vertexShader.replace('#include <begin_vertex>', SPRIG_VERT); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vUv2; uniform sampler2D tLeaves;').replace('#include <map_fragment>', 'if (texture2D(tLeaves, vUv2).a < .45) discard;') } else {
          s.vertexShader = s.vertexShader.replace('#include <beginnormal_vertex>', SPRIG_VERT).replace('#include <begin_vertex>', '')
          s.fragmentShader = s.fragmentShader.replace('#include <lights_lambert_pars_fragment>', `#include <lights_lambert_pars_fragment>
            varying vec2 vUv2; varying vec3 vNs; varying vec4 vS; uniform sampler2D tLeaves; uniform vec4 uTint[4], uSeason; uniform float uShine; vec3 gThru;
            #undef RE_Direct
            #undef RE_IndirectDiffuse
            void RE_Direct_Shrub(const in IncidentLight L, const in vec3 P, const in vec3 N, const in vec3 V, const in vec3 cN, const in LambertMaterial m, inout ReflectedLight r) {
              float mu = dot(N, L.direction), side = smoothstep(-.45, .35, dot(normalize((viewMatrix * vec4(vNs, 0.)).xyz), L.direction)); vec3 E = L.color * side * RECIPROCAL_PI;
              r.directDiffuse += E * (m.diffuseColor * max(mu, 0.) + gThru * max(-mu, 0.));
              vec3 H = normalize(L.direction + V); float nh = max(dot(N, H), 0.), f = .04 + .96 * pow(1. - max(dot(V, H), 0.), 5.), a = .13, d = nh * nh * (a - 1.) + 1.; r.directDiffuse += L.color * side * max(mu, 0.) * f * a / (PI * d * d) * .3 * uShine * (1. - vS.w * .8);
            }
            void RE_Indirect_Shrub(const in vec3 E, const in vec3 P, const in vec3 N, const in vec3 V, const in vec3 cN, const in LambertMaterial m, inout ReflectedLight r) {
              float open = mix(.35, 1., smoothstep(0., .7, vS.x)) * mix(.55, 1., .5 + .5 * vNs.y), nv = max(dot(N, V), 0.); r.indirectDiffuse += E * RECIPROCAL_PI * open * (m.diffuseColor + gThru * .4 + (.03 + .35 * pow(1. - nv, 4.)) * uShine * (1. - vS.w * .8));
            }
            #define RE_Direct(a, b, c, d, e, f, g) { RE_Direct_Shrub(a, b, c, d, e, f, g); a.color = vec3(0.); }
            #define RE_IndirectDiffuse RE_Indirect_Shrub`)
            .replace('#include <color_fragment>', `{ vec4 q = texture2D(tLeaves, vUv2); if (q.a < .45) discard; vec3 c = vec3(0.); float l = dot(q.rgb, vec3(.3, .6, .1)) / .075;
              for (int i = 0; i < 4; i++) c += uSeason[i] * mix(q.rgb * uTint[i].rgb, uTint[i].rgb * l * mix(.7, 1.25, vS.y), uTint[i].a);
              c *= mix(.72, 1.3, vS.y) * mix(vec3(1.12, 1., .85), vec3(.92, 1., 1.05), vS.z); diffuseColor.rgb = c; gThru = c * vec3(1., .95, .4) * .7; }`)
          seeThrough(s, this.ctx.globals)
        }
      }
    }
    wire(mat, false); mat.customProgramCacheKey = () => 'shrub-sprig'; this.ctx.shade(mat, { snow: 0.95, translucent: 0.45 })
    const sprigs = new THREE.Mesh(g, mat); sprigs.name = 'shrub-' + k.name; sprigs.frustumCulled = false; sprigs.receiveShadow = true; sprigs.castShadow = true; sprigs.userData.shadow = { max: 0.02 }
    const dm = new THREE.MeshDepthMaterial({ side: THREE.DoubleSide }); wire(dm, true); dm.customProgramCacheKey = () => 'shrub-sprig-depth'; sprigs.customDepthMaterial = dm
    // The dark inside: keeps the light from shining through and carries the shape far away.
    const ico = new THREE.IcosahedronGeometry(1, 3), cg = inst(new THREE.InstancedBufferGeometry(), 2600); cg.setAttribute('position', ico.getAttribute('position')); if (ico.index) cg.setIndex(ico.index)
    const cm = new THREE.MeshLambertMaterial({ side: THREE.FrontSide }), CORE = /* glsl */`
      bool hedge = iB.w >= 1.; vec4 B = vec4(iB.xyz, fract(iB.w)); vec3 nn, dd = position; dd.y = max(dd.y, -.02); vec3 P = form(normalize(dd + 1e-4), B, hedge, nn); float ct = cos(iA.w), st = sin(iA.w); mat2 turn = mat2(ct, -st, st, ct); P.xz = turn * P.xz; nn.xz = turn * nn.xz;
      float far_ = clamp((distance(uEye, iA.xyz) * uLens - 60.) / 80., 0., 1.), cover = dot(uCover, uSeason); P *= mix(mix(.52, .8, smoothstep(.45, .95, cover)), .95, far_) * smoothstep(.12, .45, cover); { vec3 q = dd * 9. + B.w * 31.; P *= 1. + far_ * .2 * (fN(q) - .5); } vec3 objectNormal = nn, transformed = iA.xyz + P; if (position.y < 0.) transformed.y -= .15; vNs = nn; vS = vec4(clamp(P.y / max(B.z, .1), 0., 1.), far_, 0., 0.);`
    const wireCore = (m: THREE.Material, depth: boolean) => { m.onBeforeCompile = s => {
      Object.assign(s.uniforms, this.ctx.globals, U); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + VPARS.replace('attribute float aId;', ''))
      if (depth) s.vertexShader = s.vertexShader.replace('#include <begin_vertex>', CORE); else { s.vertexShader = s.vertexShader.replace('#include <beginnormal_vertex>', CORE).replace('#include <begin_vertex>', '')
        s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vNs; varying vec4 vS; uniform vec4 uTint[4], uSeason;').replace('#include <color_fragment>', `{ vec3 c = vec3(0.); for (int i = 0; i < 4; i++) c += uSeason[i] * mix(vec3(.05, .085, .03) * uTint[i].rgb, uTint[i].rgb, uTint[i].a);
          float n = faNoise(vFaPos.xz * 9. + vFaPos.y * 7.) * .6 + faNoise(vFaPos.zy * 23. + vFaPos.x * 17.) * .4; diffuseColor.rgb = c * mix(.24, .75 + 1. * n, vS.y) * mix(.45, 1., vS.x); }`).replace('#include <normal_fragment_begin>', `#include <normal_fragment_begin>
{ vec3 q = vFaPos * 6.; vec3 b = vec3(faNoise(q.yz), faNoise(q.zx + 7.), faNoise(q.xy + 13.)) + .6 * vec3(faNoise(q.zy * 2.7), faNoise(q.xz * 2.7 + 3.), faNoise(q.yx * 2.7 + 9.)) - .8; normal = normalize(normal + (viewMatrix * vec4(b, 0.)).xyz * 1.1 * vS.y); }`); seeThrough(s, this.ctx.globals) } } }
    wireCore(cm, false); cm.customProgramCacheKey = () => 'shrub-core'; this.ctx.shade(cm, { snow: 0.9, pale: true })
    const core = new THREE.Mesh(cg, cm); core.name = 'shrub-core-' + k.name; core.frustumCulled = false; core.castShadow = core.receiveShadow = true; const cd = new THREE.MeshDepthMaterial(); wireCore(cd, true); cd.customProgramCacheKey = () => 'shrub-core-depth'; core.customDepthMaterial = cd
    const set: (typeof this.sets)[0] = { k, id, sprigs, core, tris: idx.length / 3 / N, nS: 0, nC: 0, nT: 0 }
    if (k.stems) set.stems = this.stems(k, U, inst)
    this.group.add(sprigs, core); if (set.stems) this.group.add(set.stems); this.sets[id] = set
  }

  /** Bare branches: ribbons that turn to the eye, thick ones first. Seen in winter, and through thin leaves. */
  private stems(k: Kind, U: Record<string, THREE.IUniform>, inst: (g: THREE.InstancedBufferGeometry, max: number) => THREE.InstancedBufferGeometry): THREE.Mesh {
    const b = new SprigBuilder(99 + k.name.length), pos: number[] = [], tan: number[] = [], w: number[] = [], idx: number[] = []
    const line = (p: THREE.Vector3, d: THREE.Vector3, len: number, r0: number, depth: number) => {
      const seg = depth === 0 ? 5 : 3, base = pos.length / 3; let q = p.clone(), v = d.clone()
      for (let i = 0; i <= seg; i++) { const t = i / seg, r = r0 * (1 - 0.65 * t); for (const s of [-1, 1]) { pos.push(q.x, q.y, q.z); tan.push(v.x, v.y, v.z); w.push(s * r) } if (i < seg) { const o = base + i * 2; idx.push(o, o + 1, o + 2, o + 1, o + 3, o + 2) }
        if (depth < 3 && i >= (depth === 0 ? 1 : 1) && i < seg + 1) for (let c = 0; c < (depth === 0 ? 2 : 1); c++) { const a = b.rnd(0, 6.283), o = b.rnd(0.35, 0.8), u = new THREE.Vector3(Math.cos(a), 0.35, Math.sin(a)).normalize(); line(q, v.clone().multiplyScalar(Math.cos(o)).addScaledVector(u, Math.sin(o)).normalize(), len * b.rnd(0.35, 0.6), r * 0.62, depth + 1) }
        q = q.clone().addScaledVector(v, len / seg); v.addScaledVector(new THREE.Vector3(v.x * 0.25 + b.rnd(-0.18, 0.18), b.rnd(-0.12, 0.05), v.z * 0.25 + b.rnd(-0.18, 0.18)), 1).normalize() }
    }
    for (let i = 0; i < 13; i++) { const a = i * 2.4 + b.rnd(-0.3, 0.3), o = 0.12 + 0.6 * Math.sqrt((i + 0.5) / 13), e = 0.16 * Math.sqrt((i + 0.5) / 13); line(new THREE.Vector3(Math.cos(a) * e, -0.03, Math.sin(a) * e), new THREE.Vector3(Math.sin(o) * Math.cos(a), Math.cos(o), Math.sin(o) * Math.sin(a)), b.rnd(0.8, 1.02), 0.011, 0) }
    // Order by thickness so that far shrubs can stop early.
    const tri: [number, number, number, number][] = []; for (let i = 0; i < idx.length; i += 3) tri.push([idx[i], idx[i + 1], idx[i + 2], Math.abs(w[idx[i]])]); tri.sort((p, q) => q[3] - p[3])
    const g = inst(new THREE.InstancedBufferGeometry(), 900), n = pos.length / 3; g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(tan, 3)); g.setAttribute('aW', new THREE.Float32BufferAttribute(w, 1)); g.setIndex(new THREE.BufferAttribute(n > 65535 ? new Uint32Array(tri.flatMap(t => t.slice(0, 3))) : new Uint16Array(tri.flatMap(t => t.slice(0, 3))), 1))
    const m = new THREE.MeshLambertMaterial({ side: THREE.DoubleSide }), V = /* glsl */`
      vec4 B = vec4(iB.xyz, fract(iB.w)); float ct = cos(iA.w), st = sin(iA.w); mat2 turn = mat2(ct, -st, st, ct); vec3 P = vec3(position.x * B.x * 1.25, position.y * B.z, position.z * B.y * 1.25), T = vec3(normal.x * B.x, normal.y * B.z, normal.z * B.y); P.xz = turn * P.xz; T.xz = turn * T.xz; T = normalize(T);
      vec3 W = iA.xyz + P, V = normalize(uEye - W), S = normalize(cross(T, V)); float px = distance(uEye, W) * uPx, r = max(abs(aW) * (.6 + .5 * B.z), px * .45) * step(px * .16, abs(aW)); vec3 transformed = W + S * sign(aW) * r, objectNormal = normalize(V + S * sign(aW) * .9);`
    m.onBeforeCompile = s => { Object.assign(s.uniforms, this.ctx.globals, U, { uPx: this.uPx }); s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${FORM}\nattribute float aW; uniform float uPx;`).replace('#include <beginnormal_vertex>', V).replace('#include <begin_vertex>', '')
      s.fragmentShader = s.fragmentShader.replace('#include <color_fragment>', 'diffuseColor.rgb = mix(vec3(.12, .092, .068), vec3(.17, .145, .115), faNoise(vFaPos.xy * 40.));') }
    m.customProgramCacheKey = () => 'shrub-stems'; this.ctx.shade(m, { snow: 0.6 })
    const me = new THREE.Mesh(g, m); me.name = 'shrub-stems-' + k.name; me.frustumCulled = false; me.receiveShadow = true; me.castShadow = false; return me
  }
  private uPx = { value: 0.0008 }

  update(): void {
    const c = this.ctx.camera, p = c.position, D = this.d, C = ShrubField.CELL, lens = Math.tan(THREE.MathUtils.degToRad(c.fov / 2)) / 0.57735, R = Math.min(260, 170 / lens), G = this.ctx.globals, s = G.uSeason.value
    this.uEye.value.copy(p); this.uLens.value = lens; this.uPx.value = 1.1547 * lens / Math.max(1, this.ctx.renderer.domElement.height)
    this.fr.setFromProjectionMatrix(this.m.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse), (c as any).coordinateSystem, (c as any).reversedDepth)
    for (const q of this.sets) if (q) q.nS = q.nC = q.nT = 0
    const x0 = Math.floor((p.x - R) / C), x1 = Math.floor((p.x + R) / C), z0 = Math.floor((p.z - R) / C), z1 = Math.floor((p.z + R) / C)
    for (let cx = x0; cx <= x1; cx++) for (let cz = z0; cz <= z1; cz++) {
      const L = this.cells.get((cx + 512) * 1024 + cz + 512); if (!L) continue
      this.sph.center.set((cx + 0.5) * C, D.y[L[0]] + 1, (cz + 0.5) * C); this.sph.radius = C * 0.75 + 4; const seen = this.fr.intersectsSphere(this.sph)
      for (const i of L) {
        const dx = D.x[i] - p.x, dy = D.y[i] + D.h[i] / 2 - p.y, dz = D.z[i] - p.z, d = Math.sqrt(dx * dx + dy * dy + dz * dz), q = this.sets[D.kind[i]]; if (d > R || !q) continue
        const r = Math.max(D.a[i], D.b[i], D.h[i] / 2) * 1.3; this.sph.center.set(D.x[i], D.y[i] + D.h[i] / 2, D.z[i]); this.sph.radius = r; const vis = seen && this.fr.intersectsSphere(this.sph); if (!vis && d > 22) continue
        this.put(q.core, q.nC++, i, 0, 0); if (!vis) continue
        const dl = d * lens, near = 1 / (Math.min(Math.max(dl / 8, 1), 2.5) + 2 * THREE.MathUtils.smoothstep(dl, 45, 110)) ** 2, n = Math.min(this.area[i] * q.k.dens * near * this.detail, 9000)
        if (dl < 150) for (let o = 0; o < n; o += ShrubField.PER) if (!this.put(q.sprigs, q.nS++, i, o, n)) { q.nS--; break }
        if (q.stems && dl < 90) this.put(q.stems, q.nT++, i, 0, 0)
      }
    }
    for (const q of this.sets) { if (!q) continue
      const cover = (q.k.seasons[0].cover ?? 1) * s.x + (q.k.seasons[1].cover ?? 1) * s.y + (q.k.seasons[2].cover ?? 1) * s.z + (q.k.seasons[3].cover ?? 1) * s.w
      this.commit(q.sprigs, cover > 0.004 ? q.nS : 0); this.commit(q.core, cover > 0.12 ? q.nC : 0); if (q.stems) this.commit(q.stems, cover < 0.97 || q.k.vase > 0.2 ? q.nT : 0) }
  }
  private put(m: THREE.Mesh, k: number, i: number, first: number, n: number): boolean {
    const g = m.geometry as THREE.InstancedBufferGeometry, A = g.getAttribute('iA') as THREE.InstancedBufferAttribute, D = this.d; if (k >= A.count) return false
    const a = A.array as Float32Array, b = (g.getAttribute('iB') as any).array as Float32Array, c = (g.getAttribute('iC') as any).array as Float32Array
    a[k * 4] = D.x[i]; a[k * 4 + 1] = D.y[i]; a[k * 4 + 2] = D.z[i]; a[k * 4 + 3] = D.yaw[i]; b[k * 4] = D.a[i]; b[k * 4 + 1] = D.b[i]; b[k * 4 + 2] = D.h[i]; b[k * 4 + 3] = (D.seed[i] + 0.5) / 257 + (D.flags[i] & 1 ? 1 : 0); c[k * 2] = first; c[k * 2 + 1] = n; return true
  }
  private commit(m: THREE.Mesh, n: number): void {
    const g = m.geometry as THREE.InstancedBufferGeometry; n = Math.min(n, (g.getAttribute('iA') as any).count); g.instanceCount = n; m.visible = n > 0; if (!n) return
    for (const [k, s] of [['iA', 4], ['iB', 4], ['iC', 2]] as const) { const a = g.getAttribute(k) as THREE.InstancedBufferAttribute; a.clearUpdateRanges(); a.addUpdateRange(0, n * s); a.needsUpdate = true }
  }
  stats(): Record<string, number> { const o: Record<string, number> = {}; for (const q of this.sets) if (q && q.nC) o[q.k.name] = Math.round(q.nS * ShrubField.PER * q.tris / 1000); return o }
}
