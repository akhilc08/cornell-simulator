// The town in the valley and everything built outside the campus core: 16,900 real buildings with measured roofs.
// Made by geo/buildings (roofs.py valley, colours.py valley, export.py valley, town_pack.py). Shapes in town/build.ts, looks in town/material.ts.
import * as THREE from 'three'
import type { Ctx, WorldModule } from '../core/types'
import { inflate } from './terrain/ground-data'
import { buildTile, type TownIndex, type TownTile } from './town/build'
import { townMaterial } from './town/material'
import { townLights, type TownLights } from './town/lights'

interface Live { t: TownTile; mesh?: THREE.Mesh; level: number; c: THREE.Vector3; r: number }
const NEAR = 3200
let live: Live[] = [], data: Int16Array | null = null, index: TownIndex, mat: THREE.MeshStandardMaterial, root: THREE.Group, waiting = 0, lights: TownLights | null = null
const P = new THREE.Vector3(), F = new THREE.Frustum(), M = new THREE.Matrix4(), B = new THREE.Sphere()

function make(l: Live, level: number): void {
  const g = buildTile(data!, l.t, index.tile, level === 1)
  if (l.mesh) { l.mesh.geometry.dispose(); l.mesh.geometry = g } else {
    l.mesh = new THREE.Mesh(g, mat); l.mesh.name = `town_${l.t.x}_${l.t.y}`; l.mesh.position.set(l.t.x + index.tile / 2, 0, -(l.t.y + index.tile / 2)); l.mesh.castShadow = l.mesh.receiveShadow = true; l.mesh.matrixAutoUpdate = false; l.mesh.updateMatrix(); root.add(l.mesh)
  }
  l.level = level
}
/** The tile that matters most now: in view first, then near. */
function next(ctx: Ctx): { l: Live; level: number } | null {
  ctx.camera.getWorldPosition(P); F.setFromProjectionMatrix(M.multiplyMatrices(ctx.camera.projectionMatrix, ctx.camera.matrixWorldInverse), THREE.WebGLCoordinateSystem, true); let best: { l: Live; level: number } | null = null, bs = 1e12; waiting = 0
  for (const l of live) {
    const d = Math.max(0, P.distanceTo(l.c) - l.r), want = d < NEAR ? 1 : l.level === 1 && d < NEAR * 1.25 ? 1 : 0; if (l.level === want) continue
    const seen = F.intersectsSphere(B.set(l.c, l.r)); if (seen) waiting++
    const s = d + (seen ? 0 : 1e6) + (l.level < 0 ? 0 : 5e4); if (s < bs) { bs = s; best = { l, level: want } }
  }
  return best
}

const mod: WorldModule = {
  name: 'town',
  async load(ctx, progress) {
    const [i, b] = await Promise.all([ctx.assets.json<TownIndex>('town/town.json'), ctx.assets.bin('town/town.bin').then(inflate)]); index = i; data = new Int16Array(b.buffer, b.byteOffset, b.byteLength >> 1); progress(.4)
    mat = townMaterial(ctx); root = new THREE.Group(); root.name = 'town'; ctx.scene.add(root); live = i.tiles.map(t => { const h = i.tile / 2, z = (t.z0 + t.z1) / 2; return { t, level: -1, c: new THREE.Vector3(t.x + h, z, -(t.y + h)), r: Math.hypot(h, h, (t.z1 - t.z0) / 2) } })
    ctx.assets.bin('town/lamps.bin').then(l => { lights = townLights(ctx, new Float32Array(l)); root.add(lights.group) }).catch(e => console.warn(e.message))
    for (let k = 0; k < 24; k++) { const n = next(ctx); if (!n) break; make(n.l, n.level); progress(.4 + .6 * k / 24); await new Promise(r => setTimeout(r)) }
  },
  update(ctx) {
    lights?.update(ctx)
    const t0 = performance.now(), budget = ctx.flags.has('shot') ? 60 : 3.5
    do { const n = next(ctx); if (!n) break; make(n.l, n.level) } while (performance.now() - t0 < budget)
  },
  pending: () => waiting,
  dispose(ctx) { for (const l of live) l.mesh?.geometry.dispose(); mat?.dispose(); ctx.scene.remove(root); live = []; data = null },
}
export default mod
