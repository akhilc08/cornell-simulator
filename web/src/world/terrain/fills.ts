// Places where the measured ground lies in a trench along a building (the lidar saw roof there) although the real ground meets the steps. Read off tools/walkmap: campus metres, box and height.
import type * as THREE from 'three'
import { cutPieces, cutTileSoon } from '../sites/cut'

/** e0, n0, e1, n1; soft: metres over which it runs out into the ground around it, on the west, south, east and north side (0: a wall or a step stands there). */
type Fill = { box: [number, number, number, number]; soft: [number, number, number, number]; z: (e: number, n: number) => number; /** takes a hump away instead of filling a trench */ lower?: true }
const FILLS: Fill[] = [
  { box: [-42.6, 185, -34.5, 238.2], soft: [1.2, 1.5, 0, 1.5], z: (_e, n) => 243.3 - 0.35 * Math.max(0, Math.min(1, (200 - n) / 14)) },   // McGraw Hall, back
  { box: [-46.6, 201.8, -41.4, 212.6], soft: [1.2, 1.2, 0, 1.2], z: () => 243.35 },                                                      // its middle door
  { box: [121.4, 226.4, 133, 231.8], soft: [3.6, 0, 2, 2.8], z: () => 248.76 },                                                      // Goldwin Smith, north door
  { box: [-20, 185, -15, 238.5], soft: [0, 1, 0.8, 1], z: (_e, n) => 243.27 + 0.1 * Math.max(0, Math.min(1, (n - 205) / 20)) },               // McGraw Hall, front, along the wall
  { box: [107.6, 171.4, 116, 247], soft: [0.8, 0, 0, 1], z: () => 247.17 },                                                               // Goldwin Smith, front, north of the portico
  { box: [-8.95, 30.9, -7.35, 34.7], soft: [0, 0, 0, 0], z: () => 245.03 },                                                              // Uris Library: landing between the two flights
  { box: [153, 47.4, 161.8, 56], soft: [1, 1.2, 1.4, 1.6], z: (e) => 252.32 + 0.045 * (e - 153), lower: true },                          // Stimson's lawn, round the easternmost skylight: the lidar of 2020 saw bushes that are mown grass today
  { box: [-6.7, 29, -4.9, 36.9], soft: [0, 0.6, 0.5, 0.6], z: () => 244.46 },                                                            // and the walk at its foot
]
const ramp = (v: number, w: number) => { if (!w) return 1; v = Math.max(0, Math.min(1, v / w)); return v * v * (3 - 2 * v) }
/** The tile with its trenches filled, or null when it has none. In slices, see cutTileSoon. */
export async function fill(geo: THREE.BufferGeometry, m: THREE.Matrix4, box: THREE.Box3, rest: () => Promise<void> | void): Promise<THREE.BufferGeometry | null> {
  let out: THREE.BufferGeometry | null = null
  for (const f of FILLS) {
    const [e0, n0, e1, n1] = f.box, [w, s, e, n] = f.soft; if (e1 < box.min.x || e0 > box.max.x || -n0 < box.min.z || -n1 > box.max.z) continue
    // Cut into squares first, so that there are corners enough to bend. At the rim the height is what it was: no gap opens.
    const cells: [number, number][][] = [], a = Math.ceil((e1 - e0) / 0.6), b = Math.ceil((n1 - n0) / 0.6), X = (i: number) => e0 + ((e1 - e0) * i) / a, Y = (j: number) => n0 + ((n1 - n0) * j) / b
    for (let j = 0; j < b; j++) for (let i = 0; i < a; i++) cells.push([[X(i), Y(j)], [X(i + 1), Y(j)], [X(i + 1), Y(j + 1)], [X(i), Y(j + 1)]])
    const g = await cutTileSoon(rest, out ?? geo, m, cutPieces(cells), (x, y, z) => { const N = -z, k = Math.min(ramp(x - e0, w), ramp(e1 - x, e), ramp(N - n0, s), ramp(n1 - N, n)); return f.lower ? Math.max(0, (y - f.z(x, N)) * k) : Math.min(0, (y - f.z(x, N)) * k) }); if (g) { out?.dispose(); out = g }
  }
  return out
}
