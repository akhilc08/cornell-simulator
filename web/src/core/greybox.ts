// Stand-in ground and buildings so that anyone can test a part on its own. Hidden as soon as a real terrain registers itself.
import * as THREE from 'three'
import type { Ctx } from './types'
import type { LiteTerrain } from './ground'

export function greyTerrain(ctx: Ctx, lite: LiteTerrain, step = 2): THREE.Mesh {
  const w = Math.floor((lite.w - 1) / step) + 1, h = Math.floor((lite.h - 1) / step) + 1
  const pos = new Float32Array(w * h * 3), idx = new Uint32Array((w - 1) * (h - 1) * 6)
  for (let j = 0, k = 0; j < h; j++) for (let i = 0; i < w; i++, k += 3) { pos[k] = lite.x0 + (i * step + 0.5) * lite.res; pos[k + 1] = lite.data[j * step * lite.w + i * step]; pos[k + 2] = lite.zN + (j * step + 0.5) * lite.res }
  for (let j = 0, k = 0; j < h - 1; j++) for (let i = 0; i < w - 1; i++) { const a = j * w + i; idx[k++] = a; idx[k++] = a + w; idx[k++] = a + 1; idx[k++] = a + 1; idx[k++] = a + w; idx[k++] = a + w + 1 }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setIndex(new THREE.BufferAttribute(idx, 1)); g.computeVertexNormals()
  const m = new THREE.Mesh(g, ctx.shade(new THREE.MeshStandardMaterial({ color: new THREE.Color(0.1, 0.12, 0.06), roughness: 0.95 })))
  m.name = 'grey-terrain'; m.receiveShadow = true; m.castShadow = true
  return m
}

/** gen/greybox.json: [{ p: [[east, north], ...], g: ground elevation, t: roof elevation, n?: name }] */
export async function greyBuildings(ctx: Ctx): Promise<THREE.Mesh> {
  const list = await ctx.assets.json<{ p: [number, number][]; g: number; t: number; n?: string }[]>('greybox.json')
  const pos: number[] = []
  for (const b of list) {
    const c = b.p.map(([x, y]) => new THREE.Vector2(x, y))
    if (THREE.ShapeUtils.isClockWise(c)) c.reverse()
    for (let i = 0; i < c.length; i++) {
      const a = c[i], d = c[(i + 1) % c.length], g = b.g - 1
      pos.push(a.x, g, -a.y, d.x, g, -d.y, d.x, b.t, -d.y, a.x, g, -a.y, d.x, b.t, -d.y, a.x, b.t, -a.y)
    }
    for (const [i, j, k] of THREE.ShapeUtils.triangulateShape(c, [])) for (const q of [c[i], c[j], c[k]]) pos.push(q.x, b.t, -q.y)
    ctx.addCollider({ poly: c.map(v => [v.x, -v.y] as [number, number]), y0: b.g - 2, y1: b.t })
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.computeVertexNormals()
  const m = new THREE.Mesh(g, ctx.shade(new THREE.MeshStandardMaterial({ color: new THREE.Color(0.32, 0.3, 0.27), roughness: 0.9 })))
  m.name = 'grey-buildings'; m.castShadow = m.receiveShadow = true
  return m
}
