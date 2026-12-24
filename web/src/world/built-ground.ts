// Everything built on the ground that is not a building: staircases with their real rises, retaining and seat walls, kerbs, road paint, iron covers.
// Made by geo/ground/built.py. Near tiles (125 m) carry all of it, far tiles (250 m) plain steps and walls.
import * as THREE from 'three'
import type { Ctx, Quality, WorldModule } from '../core/types'
import { createArchMaterials } from '../core/arch-material'
import { meshUses } from '../core/arch/near'
import { paintMaterial } from './built-ground/paint'

type Stair = [number, number, number, number, number, number, number, number, number]   // foot x,y, head x,y, right edge, left edge, z low, z high, steps
type Wall = { p: number[]; w: number; lo: number[]; hi: number[] }                       // centre line x,y..., thickness, ground on the low side and top of the wall per point
interface Built { levels: { id: number; size: number }[]; origin: [number, number]; tiles: Record<string, [number, number, number, number]>; stairs?: Stair[]; walls?: Wall[] }
interface Tile { key: string; level: number; box: THREE.Box3; want: boolean; group: THREE.Group | null; busy: boolean }

const CELL = 8
let ctx: Ctx, meta: Built, root: THREE.Group, tiles: Tile[] = [], loading = 0, near = 230, far = 1100
let mats: Record<string, THREE.Material>
const last = new THREE.Vector3(1e9, 0, 0), frustumFree = new THREE.Vector3()

/** Steps under foot. Runs are found through a small grid so that a query costs a few comparisons. */
function walkable(stairs: Stair[]): void {
  const grid = new Map<number, number[]>(), key = (i: number, j: number) => (i + 4096) * 8192 + (j + 4096)
  const S = stairs.map(([ax, ay, bx, by, t0, t1, z0, z1, n]) => { const L = Math.hypot(bx - ax, by - ay); return { ax, ay, ux: (bx - ax) / L, uy: (by - ay) / L, L, t0, t1, z0, h: (z1 - z0) / n, d: n > 1 ? L / (n - 1) : L, n } })
  S.forEach((s, id) => {
    const xs: number[] = [], ys: number[] = []
    for (const q of [-0.1, s.L + 0.35]) for (const t of [s.t0, s.t1]) { xs.push(s.ax + s.ux * q - s.uy * t); ys.push(s.ay + s.uy * q + s.ux * t) }
    for (let i = Math.floor(Math.min(...xs) / CELL); i <= Math.floor(Math.max(...xs) / CELL); i++) for (let j = Math.floor(Math.min(...ys) / CELL); j <= Math.floor(Math.max(...ys) / CELL); j++) { const k = key(i, j); (grid.get(k) ?? grid.set(k, []).get(k)!).push(id) }
  })
  ctx.addGround((x, z) => {
    const y = -z, c = grid.get(key(Math.floor(x / CELL), Math.floor(y / CELL))); if (!c) return null
    for (const id of c) {
      const s = S[id], dx = x - s.ax, dy = y - s.ay, q = dx * s.ux + dy * s.uy, t = -dx * s.uy + dy * s.ux
      if (t < s.t0 || t > s.t1 || q < -0.03 || q > s.L + 0.3) continue
      return { y: s.z0 + s.h * Math.min(s.n, Math.floor((q + 0.03) / s.d) + 1), surface: 'stone' as const }
    }
    return null
  })
}

function solid(walls: Wall[]): void {
  for (const w of walls) for (let i = 0; i + 3 < w.p.length; i += 2) {
    const [ax, ay, bx, by] = [w.p[i], w.p[i + 1], w.p[i + 2], w.p[i + 3]], L = Math.hypot(bx - ax, by - ay); if (L < 0.05) continue
    const nx = (-(by - ay) / L) * w.w / 2, ny = ((bx - ax) / L) * w.w / 2, k = i / 2
    ctx.addCollider({ poly: [[ax + nx, -(ay + ny)], [bx + nx, -(by + ny)], [bx - nx, -(by - ny)], [ax - nx, -(ay - ny)]], y0: Math.min(w.lo[k], w.lo[k + 1]) - 0.5, y1: Math.max(w.hi[k], w.hi[k + 1]) })
  }
}

async function fetchTile(t: Tile): Promise<void> {
  t.busy = true; loading++
  try {
    const path = `ground/built/${t.key}.glb`, g = await ctx.assets.gltf(path), group = new THREE.Group()
    g.scene.traverse(o => {
      const m = o as THREE.Mesh; if (!m.isMesh) return
      const kind = m.name.replace(/_\d+$/, ''), mesh = new THREE.Mesh(m.geometry, mats[kind] ?? mats.opaque)
      mesh.matrixAutoUpdate = false; m.updateWorldMatrix(true, false); mesh.matrix.copy(m.matrixWorld); mesh.receiveShadow = true; mesh.castShadow = kind === 'opaque'; mesh.name = `built-${t.key}-${kind}`
      if (kind === 'paint') mesh.renderOrder = 1
      group.add(mesh)
    })
    ;(ctx.assets as any).forget?.(path); meshUses(group); t.group = group; group.visible = t.want; root.add(group)
  } catch (e) { console.warn('built-ground', t.key, e) } finally { loading--; if (t.group) t.busy = false }
}
function drop(t: Tile): void { if (!t.group) return; root.remove(t.group); t.group.traverse(o => { const m = o as THREE.Mesh; if (m.isMesh) m.geometry.dispose() }); t.group = null; t.busy = false }

/** Near tiles by distance; a far tile stands in for its four near ones until they are all here. */
function choose(p: THREE.Vector3): void {
  const byKey = new Map(tiles.map(t => [t.key, t])), show = new Set<string>()
  for (const t of tiles) {
    if (t.level !== 1) continue
    const d = t.box.distanceToPoint(p), [ix, iy] = t.key.slice(2).split('_').map(Number), kids = [0, 1, 2, 3].map(k => byKey.get(`0/${ix * 2 + (k & 1)}_${iy * 2 + (k >> 1)}`)).filter(Boolean) as Tile[]
    let split = d < near * 1.5
    if (split) for (const k of kids) { if (k.box.distanceToPoint(p) > near * 1.5) continue; if (!k.group && !k.busy) void fetchTile(k) }
    split = split && kids.every(k => k.group)
    if (split) for (const k of kids) show.add(k.key)
    else if (d < far) { show.add(t.key); if (!t.group && !t.busy) void fetchTile(t) }
  }
  for (const t of tiles) { t.want = show.has(t.key); if (t.group) { t.group.visible = t.want; if (!t.want && t.box.distanceToPoint(p) > (t.level ? far : near) * 2) drop(t) } }
}

const mod: WorldModule = {
  name: 'built-ground',
  async load(c, progress) {
    ctx = c; meta = await ctx.assets.json<Built>('ground/built.json'); progress(0.3)
    mats = { opaque: (await createArchMaterials(ctx)).opaque, paint: await paintMaterial(ctx) }; progress(0.6)
    root = new THREE.Group(); root.name = 'built-ground'; ctx.scene.add(root)
    tiles = Object.entries(meta.tiles).map(([key, v]) => {
      const level = +key[0], S = meta.levels[level].size, [ix, iy] = key.slice(2).split('_').map(Number), x = meta.origin[0] + ix * S, y = meta.origin[1] + iy * S
      return { key, level, box: new THREE.Box3(new THREE.Vector3(x, v[0], -y - S), new THREE.Vector3(x + S, v[1], -y)), want: false, group: null, busy: false }
    })
    if (meta.stairs) walkable(meta.stairs)
    if (meta.walls) solid(meta.walls)
    choose(ctx.camera.position); last.copy(ctx.camera.position); progress(1)
  },
  update(c) {
    const p = c.camera.position
    if (last.distanceToSquared(p) > 36 || loading === 0 && frustumFree.distanceToSquared(p) > 0) { choose(p); last.copy(p); frustumFree.copy(p) }
  },
  setQuality(q: Quality) { near = { low: 110, medium: 170, high: 230, ultra: 330 }[q]; far = { low: 600, medium: 900, high: 1300, ultra: 1800 }[q]; last.set(1e9, 0, 0) },
  pending() { return loading },
  dispose() { tiles.forEach(drop); root?.removeFromParent() },
}
export default mod
