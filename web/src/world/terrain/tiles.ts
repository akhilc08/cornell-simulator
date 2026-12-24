// The ground's shape: three levels of tiles, finer near the eye, streamed. Also answers how high the drawn ground is.
import * as THREE from 'three'
import type { Assets, Quality } from '../../core/types'
import type { GroundData } from './ground-data'
import type { TerrainIndex, TileLevel } from './pages'
import { GROUND_LAYER } from '../plants/grass-ground'
import { breather, pace } from '../../core/uploads'
import { fill } from './fills'

interface Tile { L: number; ix: number; jz: number; mesh: THREE.Mesh | null; state: 0 | 1 | 2 | 3; kids: Tile[]; box: THREE.Box3; used: number; grid?: TriGrid }
const SPLIT: Record<Quality, [number, number]> = { low: [90, 300], medium: [130, 400], high: [170, 520], ultra: [240, 700] }
const DIRT = new THREE.Vector3()

export class TerrainTiles {
  readonly group = new THREE.Group()
  private roots: Tile[] = []
  private frame = 0
  private want = 0
  private flight = 0
  private split = SPLIT.high
  private fine = new Map<string, Tile>()
  private warned = false

  constructor(private assets: Assets, private index: TerrainIndex, private g: GroundData, private material: THREE.Material, private real: boolean) {
    this.group.name = 'terrain'
    const L2 = index.levels[2]
    for (let jz = 0; jz < L2.ny; jz++) for (let ix = 0; ix < L2.nx; ix++) this.roots.push(this.make(2, ix, jz))
  }

  private make(L: number, ix: number, jz: number): Tile {
    const lv = this.index.levels[L], x0 = -1500 + ix * lv.size, z0 = -1500 + jz * lv.size, z = this.index.tiles[`${L}/${ix}_${lv.ny - 1 - jz}`]
    let lo = z?.[0] ?? Infinity, hi = z?.[1] ?? -Infinity
    if (!z) for (let j = 0; j <= 8; j++) for (let i = 0; i <= 8; i++) { const h = this.g.height(x0 + (i / 8) * lv.size, z0 + (j / 8) * lv.size); lo = Math.min(lo, h - 2); hi = Math.max(hi, h + 2) }
    const t: Tile = { L, ix, jz, mesh: null, state: 0, kids: [], used: 0, box: new THREE.Box3(new THREE.Vector3(x0, lo, z0), new THREE.Vector3(x0 + lv.size, hi, z0 + lv.size)) }
    if (L === 0) this.fine.set(`${ix}_${jz}`, t)
    return t
  }

  setQuality(q: Quality): void { this.split = SPLIT[q] }
  /** The real material, for the tiles that are here and for all to come. */
  use(m: THREE.Material): void { this.material = m; for (const o of this.group.children as THREE.Mesh[]) o.material = m }
  async loadBase(progress: (f: number) => void): Promise<void> { let n = 0; await Promise.all(this.roots.map(t => this.load(t).then(() => progress(++n / this.roots.length)))) }

  private async load(t: Tile): Promise<void> {
    t.state = 1; this.flight++
    try {
      let geo: THREE.BufferGeometry, lv = this.index.levels[t.L], m = new THREE.Matrix4()
      if (this.real) {
        const path = `terrain/${t.L}/${t.ix}_${lv.ny - 1 - t.jz}.glb`, gltf = await this.assets.gltf(path); let src: THREE.Mesh | null = null
        gltf.scene.updateMatrixWorld(true); gltf.scene.traverse(o => { if ((o as THREE.Mesh).isMesh && !src) src = o as THREE.Mesh })
        if (!src) throw new Error(path + ' has no mesh')
        geo = (src as THREE.Mesh).geometry; m.copy((src as THREE.Mesh).matrixWorld); (this.assets as any).forget?.(path)
        if (t.L === 0) { const f = await fill(geo, m, t.box, breather(4)); if (f) { geo.dispose(); geo = f } }
      } else { await new Promise(r => setTimeout(r)); geo = gridTile(this.g, t.box.min.x, t.box.min.z, lv.size, [1, 2.5, 5][t.L]) }
      const mesh = new THREE.Mesh(geo, this.material); mesh.matrixAutoUpdate = false; mesh.matrix.copy(m); mesh.updateMatrixWorld(true); mesh.castShadow = mesh.receiveShadow = true
      mesh.name = `ground ${t.L}/${t.ix}_${t.jz}`; mesh.layers.enable(GROUND_LAYER); mesh.visible = false; mesh.renderOrder = 30; /* after all that stands on it: this shader is dear, and hidden ground need not be shaded */ if (!geo.boundingSphere) geo.computeBoundingSphere()
      this.group.add(mesh); t.mesh = mesh; t.state = 2
    } catch (e: any) { t.state = 3; if (!this.warned) { this.warned = true; console.warn('[terrain] tile', e.message) } } finally { this.flight-- }
  }

  update(eye: THREE.Vector3, zoom: number): void {
    this.frame++; this.want = 0
    const queue: [number, Tile][] = []
    const show = (t: Tile, on: boolean) => { if (t.mesh) t.mesh.visible = on }
    const hide = (t: Tile) => { show(t, false); t.kids.forEach(hide) }
    // Returns true when the tile's ground is fully on screen, by itself or by its children.
    const visit = (t: Tile): boolean => {
      t.used = this.frame; const d = t.box.distanceToPoint(eye) / zoom
      if (t.L > 0 && d < this.split[t.L - 1]) {
        if (!t.kids.length) { const n = 2; for (let b = 0; b < n; b++) for (let a = 0; a < n; a++) t.kids.push(this.make(t.L - 1, t.ix * 2 + a, t.jz * 2 + b)) }
        let all = true
        for (const k of t.kids) { k.used = this.frame; if (k.state === 0) queue.push([k.box.distanceToPoint(eye), k]); if (k.state < 2) { all = false; this.want++ } else if (k.state === 3) all = false }
        if (all) { show(t, false); for (const k of t.kids) visit(k); return true }
      }
      t.kids.forEach(hide); show(t, true); return !!t.mesh
    }
    this.roots.forEach(visit)
    queue.sort((a, b) => a[0] - b[0]); for (const [, t] of queue) { if (this.flight >= (pace.walking ? 6 : 90)) break; void this.load(t) }
    if (this.frame % 120 === 0) this.sweep()
  }

  /** Frees fine tiles not used for a while. */
  private sweep(): void {
    const walk = (t: Tile) => {
      t.kids.forEach(walk)
      if (t.L < 2 && t.mesh && this.frame - t.used > 900) { this.group.remove(t.mesh); t.mesh.geometry.dispose(); t.mesh = null; t.state = 0; t.grid = undefined }
    }
    this.roots.forEach(walk)
  }
  pending(): number { return this.want }

  /** A copy of the triangles of a loaded level 0 tile in world metres, for the snow worker. jz counts from the north. */
  triangles(ix: number, jz: number): { pos: Float32Array; idx: Uint32Array } | null {
    const m = this.fine.get(`${ix}_${jz}`)?.mesh; if (!m) return null
    const a = m.geometry.getAttribute('position'), pos = new Float32Array(a.count * 3), v = DIRT
    for (let i = 0; i < a.count; i++) { v.fromBufferAttribute(a, i).applyMatrix4(m.matrixWorld); pos[i * 3] = v.x; pos[i * 3 + 1] = v.y; pos[i * 3 + 2] = v.z }
    return { pos, idx: m.geometry.index ? Uint32Array.from(m.geometry.index.array) : Uint32Array.from({ length: a.count }, (_, i) => i) }
  }

  /** Height of the finest ground that is loaded here, or null. */
  height(x: number, z: number): number | null {
    const t = this.fine.get(`${Math.floor((x + 1500) / 125)}_${Math.floor((z + 1500) / 125)}`)
    if (!t?.mesh) return null
    if (t.grid?.of !== t.mesh.geometry) t.grid = new TriGrid(t.mesh.geometry, t.mesh.matrixWorld, t.box)      // a place may have cut the tile since
    return t.grid.height(x, z)
  }
}

/** Triangles of one tile sorted into 2.5 m cells, for asking heights. */
class TriGrid {
  private n = 50
  private start: Uint32Array
  private list: Uint32Array
  private p: Float32Array
  private ix: ArrayLike<number>
  constructor(readonly of: THREE.BufferGeometry, m: THREE.Matrix4, private box: THREE.Box3) {
    const geo = of
    const a = geo.getAttribute('position'), v = DIRT, p = this.p = new Float32Array(a.count * 3), n = this.n, s = n / (box.max.x - box.min.x)
    for (let i = 0; i < a.count; i++) { v.fromBufferAttribute(a, i).applyMatrix4(m); p[i * 3] = v.x; p[i * 3 + 1] = v.y; p[i * 3 + 2] = v.z }
    const ix = this.ix = geo.index ? geo.index.array : Uint32Array.from({ length: a.count }, (_, i) => i), T = ix.length / 3, count = new Uint32Array(n * n + 1)
    const span = (t: number, f: (c: number) => void) => {
      const A = ix[t * 3] * 3, B = ix[t * 3 + 1] * 3, C = ix[t * 3 + 2] * 3
      const area = (p[B] - p[A]) * (p[C + 2] - p[A + 2]) - (p[C] - p[A]) * (p[B + 2] - p[A + 2]); if (Math.abs(area) < 1e-7) return // skirts and slivers
      const c = (q: number, o: number) => Math.min(n - 1, Math.max(0, Math.floor((q - o) * s)))
      const x0 = c(Math.min(p[A], p[B], p[C]), box.min.x), x1 = c(Math.max(p[A], p[B], p[C]), box.min.x), z0 = c(Math.min(p[A + 2], p[B + 2], p[C + 2]), box.min.z), z1 = c(Math.max(p[A + 2], p[B + 2], p[C + 2]), box.min.z)
      for (let j = z0; j <= z1; j++) for (let i = x0; i <= x1; i++) f(j * n + i)
    }
    for (let t = 0; t < T; t++) span(t, c => { count[c + 1]++ })
    for (let i = 0; i < n * n; i++) count[i + 1] += count[i]
    this.start = count; const at = count.slice(); this.list = new Uint32Array(count[n * n]); for (let t = 0; t < T; t++) span(t, c => { this.list[at[c]++] = t })
  }
  height(x: number, z: number): number | null {
    const n = this.n, s = n / (this.box.max.x - this.box.min.x), i = Math.min(n - 1, Math.max(0, Math.floor((x - this.box.min.x) * s))), j = Math.min(n - 1, Math.max(0, Math.floor((z - this.box.min.z) * s))), p = this.p, ix = this.ix
    let best: number | null = null
    for (let k = this.start[j * n + i]; k < this.start[j * n + i + 1]; k++) {
      const t = this.list[k] * 3, A = ix[t] * 3, B = ix[t + 1] * 3, C = ix[t + 2] * 3, x0 = p[A], z0 = p[A + 2], ux = p[B] - x0, uz = p[B + 2] - z0, vx = p[C] - x0, vz = p[C + 2] - z0, d = ux * vz - vx * uz
      const a = ((x - x0) * vz - vx * (z - z0)) / d, b = (ux * (z - z0) - (x - x0) * uz) / d
      if (a < -1e-4 || b < -1e-4 || a + b > 1.0002) continue
      const y = p[A + 1] + a * (p[B + 1] - p[A + 1]) + b * (p[C + 1] - p[A + 1]); if (best === null || y > best) best = y
    }
    return best
  }
}

/** Stand-in tile straight from the height grid, with a skirt. Normals from the grid itself. */
function gridTile(g: GroundData, x0: number, z0: number, size: number, step: number): THREE.BufferGeometry {
  const n = Math.round(size / step) + 1, m = n + 2, pos = new Float32Array(m * m * 3), nor = new Float32Array(m * m * 3), idx = new Uint32Array((m - 1) * (m - 1) * 6)
  for (let j = 0, k = 0; j < m; j++) for (let i = 0; i < m; i++, k += 3) {
    const a = Math.min(n - 1, Math.max(0, i - 1)), b = Math.min(n - 1, Math.max(0, j - 1)), x = x0 + a * step, z = z0 + b * step, edge = a !== i - 1 || b !== j - 1
    pos[k] = x; pos[k + 1] = g.height(x, z) - (edge ? 1.5 : 0); pos[k + 2] = z
    const gx = (g.height(x + 1, z) - g.height(x - 1, z)) / 2, gz = (g.height(x, z + 1) - g.height(x, z - 1)) / 2, l = 1 / Math.hypot(gx, gz, 1); nor[k] = -gx * l; nor[k + 1] = l; nor[k + 2] = -gz * l
  }
  for (let j = 0, k = 0; j < m - 1; j++) for (let i = 0; i < m - 1; i++) { const a = j * m + i, b = a + 1, c = a + m, d = c + 1; idx[k++] = a; idx[k++] = c; idx[k++] = b; idx[k++] = b; idx[k++] = c; idx[k++] = d }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); geo.setIndex(new THREE.BufferAttribute(idx, 1)); geo.computeBoundingSphere()
  return geo
}
export type { TileLevel }
