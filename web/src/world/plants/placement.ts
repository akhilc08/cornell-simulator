// Every real tree: reads gen/trees/trees.{json,bin} (geo/trees/c4_trees.py) and picks the model variant that fits each one best.
// Scene axes: x east, y up, z south.
import type { Assets } from '../../core/types'

export interface Variant { file: string; form: string; h: number; r: number; base: number; dbh: number; tris?: number[][]; impostor: number }
export interface SpeciesInfo { name: string; latin?: string; kind: string; evergreen?: boolean; variants: Variant[] }

export const FLAG = { inventory: 1, evergreen: 2, pink: 4, woods: 8, larch: 16, white: 32, willow: 64 } as const

export interface TreeSet {
  n: number
  species: string[]
  x: Float32Array; y: Float32Array; z: Float32Array      // foot of the trunk, y = ground
  h: Float32Array; r: Float32Array; base: Float32Array    // height, mean crown radius, lowest foliage, metres
  dbh: Float32Array; cx: Float32Array; cz: Float32Array   // trunk diameter; crown centre seen from the trunk
  sp: Uint8Array; flags: Uint8Array; seed: Float32Array
  time: Float32Array; cover: Float32Array                 // autumn timing and leaf cover bias, -1..1
  fall: Float32Array                                      // rgb leaf albedo in late October, a = how much to trust it
  lean: Float32Array; ldir: Float32Array                  // radians
  // grid of square cells, row 0 at the south edge (largest z)
  cell: number; nx: number; ny: number; x0: number; zS: number; start: Uint32Array
  // chosen model, filled by assign()
  model: Uint16Array; sxz: Float32Array; sy: Float32Array; rot: Float32Array
}

export async function loadTrees(assets: Assets): Promise<TreeSet> {
  const [J, buf] = await Promise.all([assets.json<any>('trees/trees.json'), assets.bin('trees/trees.bin')])
  const n: number = J.count, S: number = J.stride, v = new DataView(buf), f = (k: string): number => J.fields[k][1]
  const F = () => new Float32Array(n)
  const T: TreeSet = {
    n, species: J.species, x: F(), y: F(), z: F(), h: F(), r: F(), base: F(), dbh: F(), cx: F(), cz: F(), sp: new Uint8Array(n), flags: new Uint8Array(n), seed: F(), time: F(), cover: F(), fall: new Float32Array(n * 4), lean: F(), ldir: F(),
    cell: J.cell, nx: J.nx, ny: J.ny, x0: J.origin[0], zS: -J.origin[1], start: Uint32Array.from(J.start), model: new Uint16Array(n), sxz: F(), sy: F(), rot: F(),
  }
  const o = { x: f('x'), y: f('y'), z: f('z'), h: f('h'), r: f('r'), base: f('base'), sp: f('sp'), fr: f('fr'), fk: f('fk'), flags: f('flags'), time: f('time'), cover: f('cover'), ldir: f('ldir'), lean: f('lean'), seed: f('seed'), dbh: f('dbh'), cx: f('cx'), cy: f('cy') }
  for (let i = 0, p = 0; i < n; i++, p += S) {
    T.x[i] = J.origin[0] + v.getUint16(p + o.x, true) * 0.1; T.z[i] = -(J.origin[1] + v.getUint16(p + o.y, true) * 0.1); T.y[i] = 100 + v.getUint16(p + o.z, true) * 0.01
    T.h[i] = v.getUint8(p + o.h) * 0.2; T.r[i] = v.getUint8(p + o.r) * 0.06; T.base[i] = v.getUint8(p + o.base) * 0.1; T.dbh[i] = v.getUint8(p + o.dbh) * 0.01
    T.sp[i] = v.getUint8(p + o.sp); T.flags[i] = v.getUint8(p + o.flags); T.time[i] = v.getInt8(p + o.time) / 127; T.cover[i] = v.getInt8(p + o.cover) / 127
    for (let c = 0; c < 3; c++) { const q = v.getUint8(p + o.fr + c) / 255; T.fall[i * 4 + c] = q * q }
    T.fall[i * 4 + 3] = v.getUint8(p + o.fk) / 255
    T.ldir[i] = v.getUint8(p + o.ldir) / 256 * Math.PI * 2; T.lean[i] = v.getUint8(p + o.lean) * 0.1 * Math.PI / 180
    T.cx[i] = v.getInt8(p + o.cx) * 0.05; T.cz[i] = -v.getInt8(p + o.cy) * 0.05
    const s = Math.sin(i * 12.9898 + v.getUint8(p + o.seed) * 78.233) * 43758.5453; T.seed[i] = s - Math.floor(s)
  }
  return T
}

export interface Model { species: string; variant: Variant; index: number }

/** Stand-ins by habit for species that have no model yet. */
const NEAREST: Record<string, string> = { norway_maple: 'sugar_maple', linden: 'sugar_maple', beech: 'sugar_maple', pin_oak: 'red_oak', austrian_pine: 'white_pine', white_pine: 'norway_spruce', arborvitae: 'hemlock', hemlock: 'norway_spruce', cherry: 'crabapple', magnolia: 'crabapple', birch: 'honeylocust', ginkgo: 'honeylocust', ash_walnut: 'honeylocust' }

/** Which impostor to show for each model. One that has none yet borrows the closest shape among its nearest kin, rescaled to its own size. */
export function borrowImpostors(models: Model[], species: Record<string, SpeciesInfo>): (m: Model) => [number, number, number] {
  const have = Object.entries(species).flatMap(([key, s]) => s.variants.filter(v => v.impostor >= 0).map(v => ({ key, v, ever: !!s.evergreen })))
  const out = models.map((m): [number, number, number] => {
    const a = m.variant; if (a.impostor >= 0) return [a.impostor, 1, 1]
    const kin: string[] = [m.species]; for (let k = m.species, n = 0; n < 6 && NEAREST[k]; n++) kin.push(k = NEAREST[k])
    let best = have[0], bc = Infinity
    for (const q of have) {
      const i = kin.indexOf(q.key), c = (i < 0 ? 1.2 : i * 0.25) + (q.ever === !!species[m.species].evergreen ? 0 : 5) + Math.abs(Math.log((a.r / a.h) / (q.v.r / q.v.h))) * 1.5 + Math.abs(a.base / a.h - q.v.base / q.v.h) + 0.3 * Math.abs(Math.log(a.h / q.v.h))
      if (c < bc) { bc = c; best = q }
    }
    return [best.v.impostor, a.r / best.v.r, a.h / best.v.h]
  })
  return m => out[m.index]
}

/** Picks for every tree the variant whose shape is closest, and the scale that brings it to the measured height and crown. */
export function assign(T: TreeSet, species: Record<string, SpeciesInfo>): Model[] {
  const models: Model[] = [], by: Model[][] = [], seen = new Map<string, Model[]>()
  const use = (k: string): string => { let q = k; for (let n = 0; n < 6; n++) { if (species[q]?.variants?.length) return q; q = NEAREST[q] ?? 'red_maple' } return Object.keys(species)[0] }
  T.species.forEach((k, s) => {
    const key = use(k)
    let m = seen.get(key)
    if (!m) { m = species[key].variants.filter(v => v.form !== 'shrub' && v.form !== 'hedge').map(variant => { const q = { species: key, variant, index: models.length }; models.push(q); return q }); seen.set(key, m) }
    by[s] = m
  })
  const cost = new Float32Array(16)
  for (let i = 0; i < T.n; i++) {
    const c = by[T.sp[i]], h = Math.max(T.h[i], 1), r = Math.max(T.r[i], 0.3), woods = T.flags[i] & FLAG.woods
    let best = Infinity
    for (let k = 0; k < c.length; k++) {
      const v = c[k].variant, a = Math.log(h / v.h), b = Math.log(r / v.r)
      // size, proportion, how high the crown starts (leaves at eye level where the real tree is clear are seen at once), whether it grew in the open
      const low = T.base[i] / h - v.base / v.h
      cost[k] = 0.55 * Math.abs(a) + 0.45 * Math.abs(b) + 1.1 * Math.abs(a - b) + (low > 0 ? 1.5 : 0.5) * Math.abs(low) + (woods ? (v.form === 'open' ? 0.18 : 0) : (v.form === 'forest' ? 0.16 : 0)) + (v.form === 'young' && h > 11 ? 0.8 : 0)
      best = Math.min(best, cost[k])
    }
    // any variant that fits nearly as well may be used, so that neighbours differ
    let w = 0
    for (let k = 0; k < c.length; k++) { cost[k] = Math.exp(-(cost[k] - best) / 0.09); w += cost[k] }
    let u = T.seed[i] * w, k = 0
    while (k < c.length - 1 && (u -= cost[k]) > 0) k++
    const v = c[k].variant
    // the measured height is kept exactly; the width gives way where the proportions would look stretched
    const sy = h / v.h, sx = Math.min(Math.max(r / v.r, sy / 1.36), sy * 1.36)
    T.model[i] = c[k].index; T.sxz[i] = sx; T.sy[i] = sy
    const t = Math.sin(i * 91.7 + 11.3) * 9301.77; T.rot[i] = (t - Math.floor(t)) * Math.PI * 2
  }
  return models
}
