// The gorges of Fall Creek and Cascadilla Creek: bed by bed rock from the lidar (geo/gorge), streamed in 32 m tiles with three levels of detail.
import * as THREE from 'three'
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js'
import type { Ctx, Quality, WorldModule } from '../core/types'
import { rockMaterial } from './gorge/rock-material'
import { waterNoise } from './water/waves'

interface TileInfo { name: string; region: string; box: number[]; at: [number, number, number, number]; lod: [number, number, number, number][]; farAt: number }
interface Index { stride: number; tiles: TileInfo[] }
interface Tile { i: TileInfo; box: THREE.Box3; mesh: THREE.Mesh; geo: (THREE.BufferGeometry | null)[]; want: number; have: number; busy: boolean; d: number }

let tiles: Tile[] = [], group: THREE.Group, waiting = 0, reach: [number, number] = [55, 190]
const index16 = (n: number) => n < 65536

function build(bytes: Uint8Array, t: TileInfo, k: number): THREE.BufferGeometry {
  const [n, m, vb, ib] = t.lod[k], v = new Uint8Array(n * 16), small = index16(n), ix = new Uint8Array(m * (small ? 2 : 4)), pad = (4 - (vb % 4)) % 4
  MeshoptDecoder.decodeVertexBuffer(v, n, 16, bytes.subarray(0, vb)); MeshoptDecoder.decodeIndexBuffer(ix, m, small ? 2 : 4, bytes.subarray(vb + pad, vb + pad + ib))
  const g = new THREE.BufferGeometry(), a = new THREE.InterleavedBuffer(new Uint16Array(v.buffer), 8), b = new THREE.InterleavedBuffer(v, 16), c = new THREE.InterleavedBuffer(new Int8Array(v.buffer), 16)
  g.setAttribute('position', new THREE.InterleavedBufferAttribute(a, 3, 0, false)); g.setAttribute('rockE', new THREE.InterleavedBufferAttribute(a, 1, 3, true)); g.setAttribute('rock', new THREE.InterleavedBufferAttribute(b, 2, 8, true)); g.setAttribute('rockN', new THREE.InterleavedBufferAttribute(c, 2, 10, true)); g.setAttribute('rockX', new THREE.InterleavedBufferAttribute(b, 4, 12, true))
  g.setIndex(new THREE.BufferAttribute(small ? new Uint16Array(ix.buffer) : new Uint32Array(ix.buffer), 1))
  const s = t.at[3]; g.boundingBox = new THREE.Box3(new THREE.Vector3(), new THREE.Vector3((t.box[3] - t.box[0]) / s, (t.box[4] - t.box[1]) / s, (t.box[5] - t.box[2]) / s)); g.boundingSphere = g.boundingBox.getBoundingSphere(new THREE.Sphere())
  return g
}

async function fetchLevel(ctx: Ctx, t: Tile, k: number): Promise<void> {
  t.busy = true; waiting++
  try { t.geo[k] = build(new Uint8Array(await ctx.assets.bin(`gorge/${t.i.name}.${k}.bin`)), t.i, k) } catch (e) { console.warn('gorge tile', t.i.name, e) } finally { t.busy = false; waiting-- }
}

const mod: WorldModule = {
  name: 'gorge',
  async load(ctx: Ctx, progress) {
    const [idx, far, strata, skin] = await Promise.all([ctx.assets.json<Index>('gorge/index.json'), ctx.assets.bin('gorge/far.bin'), ctx.assets.image('gorge/strata.png', { srgb: true, repeat: true }), ctx.assets.ktx2('gorge/rock.ktx2')]); skin.wrapS = skin.wrapT = THREE.RepeatWrapping; skin.needsUpdate = true; await MeshoptDecoder.ready; progress(0.5)
    const material = await rockMaterial(ctx, strata, skin, waterNoise(8)), all = new Uint8Array(far); group = new THREE.Group(); group.name = 'gorge'
    tiles = idx.tiles.map(i => {
      const g = build(all.subarray(i.farAt), i, 2), mesh = new THREE.Mesh(g, material); mesh.position.set(i.at[0], i.at[1], i.at[2]); mesh.scale.setScalar(i.at[3]); mesh.updateMatrixWorld(); mesh.matrixAutoUpdate = false; mesh.castShadow = mesh.receiveShadow = true; mesh.name = 'gorge ' + i.name; group.add(mesh)
      return { i, box: new THREE.Box3(new THREE.Vector3(i.box[0], i.box[1], i.box[2]), new THREE.Vector3(i.box[3], i.box[4], i.box[5])), mesh, geo: [null, null, g], want: 2, have: 2, busy: false, d: 1e9 }
    })
    ctx.scene.add(group); progress(1)
  },
  update(ctx: Ctx) {
    const c = ctx.camera, zoom = Math.max(0.4, 0.5 / Math.tan((c.fov * Math.PI) / 360)); let started = waiting
    for (const t of tiles) {
      t.d = t.box.distanceToPoint(c.position) / zoom; const h = t.have === 0 ? 1.12 : 1; t.want = t.d < reach[0] * h ? 0 : t.d < reach[1] * (t.have <= 1 ? 1.1 : 1) ? 1 : 2
      const best = t.geo[t.want] ? t.want : t.want === 0 && t.geo[1] ? 1 : t.geo[2] && t.want !== 0 ? 2 : t.geo[0] ? 0 : 2
      if (best !== t.have) { t.have = best; t.mesh.geometry = t.geo[best]! }
      if (t.d > 420 && t.geo[0]) { t.geo[0].dispose(); t.geo[0] = null; if (t.have === 0) { t.have = 2; t.mesh.geometry = t.geo[2]! } }
    }
    if (started < 6) for (const t of [...tiles].filter(t => !t.busy && !t.geo[t.want]).sort((a, b) => a.d - b.d).slice(0, 6 - started)) void fetchLevel(ctx, t, t.want)
  },
  pending() { return tiles.reduce((n, t) => n + (t.geo[t.want] ? 0 : 1), 0) },
  setQuality(q: Quality) { reach = ({ low: [25, 90], medium: [40, 140], high: [55, 190], ultra: [90, 300] } as Record<Quality, [number, number]>)[q] },
}
export default mod
