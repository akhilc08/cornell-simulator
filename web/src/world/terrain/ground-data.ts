// Whole-campus ground grids that any module may read: how high the ground is and what it is made of.
//   const g = await loadGround(ctx.assets)
//   g.height(x, z)    metres, scene coordinates (z south). Bilinear on a 1 m grid. ctx.heightAt() is finer near the visitor and knows stairs.
//   g.cls(x, z)       ground class number, see gen/ground/classes.json or CLASS below. 0.5 m cells.
//   g.surface(x, z)   the engine's Surface word for it.
//   g.classTexture()  R8 texture for shaders: uv = ((x + 1500) / 3500, (z + 1500) / 3000), row 0 = north, use NEAREST or texelFetch.
//   g.heightTexture() R16F texture of (height - 240), linear filter, nodes at every metre: uv = ((x + 1500.5) / 3501, (z + 1500.5) / 3001).
import { unpack } from '../../core/unpack'
import * as THREE from 'three'
import type { Assets, Surface } from '../../core/types'

export const CLASS = {
  none: 0, lawn: 1, rough: 2, meadow: 3, woodland: 4, bed: 5, dirt: 6, rock: 7, gravel: 8, concrete: 9, asphaltpath: 10, road: 11, parking: 12, brick: 13, bluestone: 14,
  slab: 15, turf: 16, track: 17, court: 18, infield: 19, sand: 20, green: 21, water: 22, building: 23, steps: 24, deck: 25, crop: 26, paver: 27,
} as const
const SURF: Surface[] = ['grass', 'grass', 'grass', 'grass', 'dirt', 'dirt', 'dirt', 'stone', 'path', 'path', 'path', 'road', 'road', 'path', 'stone', 'road', 'grass', 'path', 'path', 'dirt', 'dirt', 'grass', 'water', 'stone', 'stone', 'wood', 'dirt', 'path']
/** True where real grass blades should stand. */
export const GRASSY = new Set<number>([CLASS.lawn, CLASS.rough, CLASS.meadow, CLASS.green])
export const surfaceOf = (c: number): Surface => SURF[c] ?? 'grass'

interface GridInfo { file: string; x0: number; y1: number; step: number; w: number; h: number; zMin?: number; zStep?: number; encoding: string }
export interface GroundData {
  x0: number; z0: number
  heightInfo: GridInfo; surfaceInfo: GridInfo
  height(x: number, z: number): number
  cls(x: number, z: number): number
  surface(x: number, z: number): Surface
  heights: Uint16Array; classes: Uint8Array
  classTexture(): THREE.DataTexture
  heightTexture(): THREE.DataTexture
}

export async function inflate(buf: ArrayBuffer): Promise<Uint8Array> {
  return await unpack(buf)
}

let shared: Promise<GroundData> | null = null
export function loadGround(assets: Assets): Promise<GroundData> { return shared ??= load(assets).catch(e => { shared = null; throw e }) }

async function load(assets: Assets): Promise<GroundData> {
  const [hi, si] = await Promise.all([assets.json<GridInfo>('ground/height.json'), assets.json<GridInfo>('ground/surface.json')])
  const [hb, sb] = await Promise.all([assets.bin('ground/' + hi.file).then(inflate), assets.bin('ground/' + si.file).then(inflate)])
  const n = hi.w * hi.h, H = new Uint16Array(n)
  for (let j = 0, k = 0; j < hi.h; j++) {
    let left = 0
    for (let i = 0; i < hi.w; i++, k++) {
      const zz = hb[k] | (hb[n + k] << 8); left = (left + ((zz >>> 1) ^ -(zz & 1))) & 65535
      H[k] = j ? (left + H[k - hi.w]) & 65535 : left
    }
  }
  let C = sb
  if (si.encoding.includes('left')) {
    C = new Uint8Array(si.w * si.h)
    for (let j = 0, k = 0; j < si.h; j++) { let left = 0; for (let i = 0; i < si.w; i++, k++) { left = (left + sb[k]) & 255; C[k] = j ? (left + C[k - si.w]) & 255 : left } }
  }
  const x0 = hi.x0, z0 = -hi.y1, zm = hi.zMin!, zs = hi.zStep!
  let ct: THREE.DataTexture | null = null, ht: THREE.DataTexture | null = null
  const cls = (x: number, z: number): number => {
    const i = Math.floor((x - x0) / si.step), j = Math.floor((z - z0) / si.step)
    return i < 0 || j < 0 || i >= si.w || j >= si.h ? 0 : C[j * si.w + i]
  }
  return {
    x0, z0, heightInfo: hi, surfaceInfo: si, heights: H, classes: C,
    height(x, z) {
      const fx = Math.min(Math.max((x - x0) / hi.step, 0), hi.w - 1.0001), fz = Math.min(Math.max((z - z0) / hi.step, 0), hi.h - 1.0001)
      const i = fx | 0, j = fz | 0, u = fx - i, v = fz - j, k = j * hi.w + i
      return zm + zs * ((H[k] * (1 - u) + H[k + 1] * u) * (1 - v) + (H[k + hi.w] * (1 - u) + H[k + hi.w + 1] * u) * v)
    },
    cls,
    surface: (x, z) => surfaceOf(cls(x, z)),
    classTexture() {
      if (!ct) { ct = new THREE.DataTexture(C, si.w, si.h, THREE.RedFormat, THREE.UnsignedByteType); ct.minFilter = ct.magFilter = THREE.NearestFilter; ct.unpackAlignment = 1; ct.needsUpdate = true; ct.name = 'ground-class' }
      return ct
    },
    heightTexture() {
      if (!ht) {
        const f = new Uint16Array(n); for (let k = 0; k < n; k++) f[k] = THREE.DataUtils.toHalfFloat(zm + H[k] * zs - 240)
        ht = new THREE.DataTexture(f, hi.w, hi.h, THREE.RedFormat, THREE.HalfFloatType); ht.minFilter = ht.magFilter = THREE.LinearFilter; ht.unpackAlignment = 1; ht.needsUpdate = true; ht.name = 'ground-height'
      }
      return ht
    },
  }
}
