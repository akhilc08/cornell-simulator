// Monuments: statues, sundial, gate, dam, hydro plant. Stone and structures come from art/monuments/build.py, the bronzes from art/monuments/bronze.py,
// inscriptions from art/monuments/engrave.py. Every piece has three levels and streams with distance.
import { behindFirst } from '../core/uploads'
import * as THREE from 'three'
import type { Ctx, Surface, WorldModule } from '../core/types'
import { createArchMaterials, type ArchMaterials } from '../core/arch-material'
import { idsOf, usesMaterials } from '../core/arch/near'
import { bronzeMaterial, type BronzeSpec } from './monuments/bronze'
import { stains } from './monuments/stains'
import { engravedMaterial, engravedQuad, type Engraving } from './monuments/engraved'

interface Piece {
  name: string; id: string; pos: [number, number, number]; rot: number; radius: number; reach: number; near: number; mid: number; box: [number[], number[]]
  colliders: { poly: [number, number][]; y0: number; y1: number }[]; walks: { poly: [number, number][]; z: number; surface: Surface }[]
  lods: { file: string; tris: number }[]; built: string
}
interface Index { pieces: Record<string, Piece> }
interface Live { p: Piece; root: THREE.Group; centre: THREE.Vector3; lods: (THREE.Object3D | null)[]; asked: boolean[]; want: number; reach: number; near: number; mid: number; load: (k: number) => Promise<THREE.Object3D>; drop?: () => void }

const inside = (P: [number, number][], x: number, y: number) => {
  let c = false
  for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const [a, b] = P[i], [d, e] = P[j]; if (b > y !== e > y && x < ((d - a) * (y - b)) / (e - b) + a) c = !c }
  return c
}

const live: Live[] = []; let busy = 0, arch: ArchMaterials, last = new THREE.Vector3(1e9, 0, 0)

function choose(ctx: Ctx, force = false) {
  const c = ctx.camera.position; if (!force && last.distanceToSquared(c) < 1) return
  last.copy(c); const zoom = Math.min(1, ctx.camera.fov / 55)
  for (const l of live) {
    const d = Math.max(0, l.centre.distanceTo(c) - l.p.radius * .5) * zoom, k = d > l.reach ? -1 : d < l.near ? 0 : d < l.mid ? 1 : 2; l.want = k; l.root.visible = k >= 0
    if (l.drop && l.lods[0] && d > l.near * 2.5 && l.lods[k < 0 ? 2 : k]) { l.root.remove(l.lods[0]); l.lods[0] = null; l.asked[0] = false; l.drop() }                                     // the full pictures leave the card with the visitor
    if (k >= 0 && !l.asked[k]) { l.asked[k] = true; busy++; l.load(k).then(async o => { await ctx.prepare(o); l.lods[k] = o; l.root.add(o); show(l) }).catch(e => console.warn('monuments:', l.p.id, 'level', k, e)).finally(() => busy--) }
    show(l)
  }
}
/** The level we want, or the nearest one that is here. */
function show(l: Live) {
  const o = l.lods, k = l.want < 0 ? -1 : [l.want, l.want + 1, l.want - 1, l.want + 2, l.want - 2].find(i => o[i]) ?? -1
  for (let i = 0; i < o.length; i++) if (o[i]) o[i]!.visible = i === k
}

const mod: WorldModule = {
  name: 'monuments',
  async load(ctx, progress) {
    const [ix, A] = await Promise.all([ctx.assets.json<Index>('monuments/index.json'), createArchMaterials(ctx)]); arch = A; progress(.2)
    const root = new THREE.Group(); root.name = 'monuments'; ctx.scene.add(root)
    const add = (p: Piece, load: Live['load'], reach = p.reach, near = p.near, mid = p.mid) => {
      const g = new THREE.Group(); g.name = p.id; g.position.set(p.pos[0], p.pos[2], -p.pos[1]); root.add(g)
      live.push({ p, root: g, centre: new THREE.Vector3(p.pos[0], p.pos[2] + 1.5, -p.pos[1]), lods: [null, null, null], asked: [false, false, false], want: 2, reach, near, mid, load }); return live[live.length - 1]
    }
    for (const p of Object.values(ix.pieces)) {
      add(p, async k => {
        const g = (await ctx.assets.gltf(`${p.lods[k].file}?${p.built.replace(/\D/g, '')}`)).scene, o = new THREE.Group()
        g.traverse(s => { const m = s as THREE.Mesh; if (!m.isMesh) return; const n = new THREE.Mesh(m.geometry, m.name === 'glass' ? arch.glass : arch.opaque); n.position.copy(m.position); n.scale.copy(m.scale); n.castShadow = m.name !== 'glass'; n.receiveShadow = true; o.add(n); usesMaterials(idsOf(m.geometry.getAttribute('_matid') as THREE.BufferAttribute), new THREE.Box3().setFromCenterAndSize(new THREE.Vector3(p.pos[0], p.pos[2], -p.pos[1]), new THREE.Vector3(8, 8, 8))) })
        return o
      })
      for (const c of p.colliders) ctx.addCollider({ poly: c.poly.map(([x, y]) => [x, -y]), y0: c.y0, y1: c.y1 })
      if (p.walks.length) {
        const X = p.walks.flatMap(w => w.poly.map(q => q[0])), Y = p.walks.flatMap(w => w.poly.map(q => q[1])), b = [Math.min(...X), Math.max(...X), Math.min(...Y), Math.max(...Y)]
        ctx.addGround((x, z, from) => {
          const y = -z; if (x < b[0] || x > b[1] || y < b[2] || y > b[3]) return null
          let best: { y: number; surface: Surface } | null = null
          for (const w of p.walks) if (w.z <= from && (!best || w.z > best.y) && inside(w.poly, x, y)) best = { y: w.z, surface: w.surface }
          return best
        })
      }
      const [lo, hi] = p.box; ctx.addPickable({ id: p.id, name: p.name, box: new THREE.Box3(new THREE.Vector3(p.pos[0] + lo[0], p.pos[2] + lo[2], -p.pos[1] - hi[1]), new THREE.Vector3(p.pos[0] + hi[0], p.pos[2] + hi[2] + (p.id.startsWith('statue') ? 2.8 : 0), -p.pos[1] - lo[1])) })
    }
    if (await ctx.assets.exists('monuments/bronze.json')) {
      const B = await ctx.assets.json<Record<string, BronzeSpec>>('monuments/bronze.json')
      for (const s of Object.values(B)) {
        const mats = [0, 1, 2].map(k => bronzeMaterial(ctx, s, k)), p = { ...ix.pieces[s.on], id: `${s.on}-bronze`, pos: s.pos, radius: 2 } as Piece, file = (k: number) => `${s.lods[k]}?${s.v}`; let near: THREE.BufferGeometry[] = []
        add(p, async k => {
          const [g] = await Promise.all([ctx.assets.gltf(file(k)), mats[k].fetch()]), o = new THREE.Group()
          g.scene.traverse(q => { const m = q as THREE.Mesh; if (!m.isMesh) return; const n = new THREE.Mesh(m.geometry, mats[k].material); n.position.copy(m.position); n.quaternion.copy(m.quaternion); n.scale.copy(m.scale); n.castShadow = n.receiveShadow = true; o.add(n); if (!k) near.push(m.geometry) })
          return o
        }, 900, 14, 60).drop = () => { mats[0].free(); (ctx.assets as any).forget?.(file(0)); for (const g of near) g.dispose(); near = [] }
      }
    }
    root.add(stains(ctx))
    // Nobody can read them from where one begins: they come right behind the first picture.
    void behindFirst(ctx, 2900).then(async () => {
      if (await ctx.assets.exists('monuments/engraved.json')) {
        const E = await ctx.assets.json<{ v: number; atlas: string; size: [number, number]; range: number; items: Engraving[] }>('monuments/engraved.json'), m = await engravedMaterial(ctx, E)
        const all = E.items.map(e => { const q = new THREE.Mesh(engravedQuad(e, E.size), m); q.name = `text-${e.id}`; q.renderOrder = 2; q.receiveShadow = true; return q }); await ctx.prepare(...all); root.add(...all)
      }
    }).catch(e => console.warn('inscriptions: ' + e.message))
    progress(.5); choose(ctx, true); progress(1)
  },
  update(ctx) { choose(ctx) },
  pending() { return busy },
}
export default mod
