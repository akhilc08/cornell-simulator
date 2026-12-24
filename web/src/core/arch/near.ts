// Which wall materials are needed soon. Every shape says on arrival which it uses and where it stands; its fine pictures are fetched when one comes near.
// Until then the coarse copy stands in, and from farther off than `reach` nothing finer than that copy could be seen anyway.
import * as THREE from 'three'
import type { Ctx } from '../types'
import { pace } from '../uploads'
import { pace17, soon } from '../ahead'
import { ARCH_N, MATERIALS } from './table'

const wanted = new Uint8Array(ARCH_N), users: { ids: number[]; box: THREE.Box3 }[] = [], sharp: Promise<void>[] = []
/** The first ones are all here. Before that nothing waits: at the start shapes and pictures come in together. */
let calm = false
let fetchOne: ((id: number, d: number) => void) | null = null, gave: (() => void)[] = []

/** The materials a list of vertices names. */
export function idsOf(a: THREE.BufferAttribute | THREE.InterleavedBufferAttribute | undefined | null): number[] {
  if (!a) return []; const on = new Uint8Array(ARCH_N), v = (a as any).data?.array ?? a.array, step = (a as any).data?.stride ?? a.itemSize; for (let i = 0, k = (a as any).offset ?? 0; i < a.count; i++, k += step) on[Math.round(v[k])] = 1
  const out: number[] = []; on.forEach((v, i) => { if (v) out.push(i) }); return out
}
function want(id: number, d: number): void { if (wanted[id] || !MATERIALS[id]) return; wanted[id] = 1; sharp[id] = new Promise(ok => { gave[id] = ok }); fetchOne?.(id, d) }
/** A shape is here: these materials, inside this box in the world. Without a box: they lie all over the place, fetch them anyway. */
export function usesMaterials(ids: number[], box?: THREE.Box3): void {
  if (!box) { for (const i of ids) want(i, 0); return } const left = ids.filter(i => !wanted[i]); if (left.length) users.push({ ids: left, box: box.clone() })
}
/** Material and its own box: least and greatest x, y, z. Made in the workers (`extents`), so no frame pays for it. */
export type Extent = [id: number, x0: number, y0: number, z0: number, x1: number, y1: number, z1: number]
/** The same with a box for each material: that much closer to the truth for a landmark or a block of houses. at: where the shape stands, k: its scale. */
export function usesAt(list: Extent[], at: { x: number; y: number; z: number }, k = 1): void {
  for (const [i, a, b, c, d, e, f] of list) usesMaterials([i], new THREE.Box3(new THREE.Vector3(at.x + a * k, at.y + b * k, at.z + c * k), new THREE.Vector3(at.x + d * k, at.y + e * k, at.z + f * k)))
}
/** The same, read from finished meshes. */
export function meshUses(o: THREE.Object3D): void {
  o.updateWorldMatrix(true, true); o.traverse(s => { const g = (s as THREE.Mesh).geometry, a = g?.getAttribute?.('_matid'); if (!a) return; if (!g.boundingBox) g.computeBoundingBox(); usesMaterials(idsOf(a), g.boundingBox!.clone().applyMatrix4(s.matrixWorld)) })
}
/** Settles when these are sharp. For a finer shape on its way in: it waits, so that no wall gets sharp before one's eyes. Never longer than `most`, and not before one walks. */
export function materialsSharp(ids: number[], most = 5000): Promise<unknown> {
  if (!pace.walking || !calm || !fetchOne) return Promise.resolve(); const wait = ids.map(i => { want(i, 0); return sharp[i] }).filter(Boolean)
  return Promise.race([Promise.all(wait), new Promise(r => setTimeout(r, most))])
}
/** From here on the coarse copy (256 dots a tile) could be told from the fine one: half a dot of the picture. Fifty metres more for fetching it. */
const reach = (id: number, dot: number): number => Math.min(260, (MATERIALS[id].tile[0] / 256) / (dot * .5)) + 50
/** By the loader (set.ts). fetch: asked once for each material; done(id) when it is sharp. */
export function watchMaterials(ctx: Ctx, fetch: (id: number, d: number) => void): { done(id: number): void; calm(): void } {
  fetchOne = fetch; wanted.forEach((v, i) => { if (v) fetch(i, 0) })
  const size = new THREE.Vector2(), look = () => {
    const eye = ctx.camera.position, dot = 2 * Math.tan(ctx.camera.fov * Math.PI / 360) / ctx.renderer.getSize(size).y / ctx.renderer.getPixelRatio()
    for (let k = users.length - 1; k >= 0; k--) {
      const u = users[k]; u.ids = u.ids.filter(i => !wanted[i]); if (!u.ids.length) { users[k] = users[users.length - 1]; users.pop(); continue }
      const d = pace17.speed > 3 ? soon(u.box, eye) : u.box.distanceToPoint(eye); for (const i of u.ids) if (d < reach(i, dot)) want(i, d)
    }
  }
  ;(globalThis as any).__walls = { wanted, users, reach, sharp }; look(); setInterval(look, 200)
  return { done: i => { if (wanted[i]) gave[i]?.(); else wanted[i] = 1 }, calm: () => { calm = true } }
}
