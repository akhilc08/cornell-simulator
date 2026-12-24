// Draws every tree. Far trees are impostors in fixed blocks of ground, near ones are real models that take over by distance.
//
// Three bands: LOD0 up to about 34 m, LOD1 to about 230 m (less for small trees), impostors beyond. All of it scales with the field of view.
// The hand-over is a dissolve over a fifth of the distance: both levels are drawn and share one dither pattern, so every pixel shows
// exactly one of them. It depends on distance alone: the same place always looks the same, whichever way you came.
//
// Instance attributes and model formats: docs/notes/treemodels.md.
import * as THREE from 'three'
import type { Ctx, Quality } from '../../core/types'
import type { Model, TreeSet } from './placement'
import type { Impostors, Part, TreeKit } from './cells-standin'
import { SHADOW_ONLY_LAYER } from '../../core/shadows'

const PARTS: Part[] = ['bark', 'twigs', 'leaves']
const BLOCK = 5                                  // cells per side of one impostor block
const DETAIL: Record<Quality, number> = { low: 0.6, medium: 0.8, high: 1, ultra: 1.35 }
const BUDGET: Record<Quality, number> = { low: 1.6e6, medium: 2.6e6, high: 4e6, ultra: 7e6 }   // triangles of near trees in the main picture
const HIDE = 0                                    // hand-over value of an impostor whose tree is drawn as a model
const COARSE = 0.06                              // metres per shadow texel: finer levels see the models, coarser ones an impostor card of every tree
const smooth = (a: number, b: number, x: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t) }

/** All drawn copies of one model at one level of detail. The parts share the instance buffers. Trees in view come first, then those that only throw a shadow into it. */
class Bin {
  meshes: { part: Part; mesh: THREE.InstancedMesh }[] = []
  vis: number[] = []; visF: number[] = []; visD: number[] = []; shd: number[] = []
  private order: number[] = []
  tris = 0
  private cap = 0
  private M!: THREE.InstancedBufferAttribute; private A!: THREE.InstancedBufferAttribute; private F!: THREE.InstancedBufferAttribute
  private shown = 0; private total = 0; private leafless = false
  constructor(public model: Model, public lod: number, private kit: TreeKit, private root: THREE.Object3D) {}

  build(parts: Partial<Record<Part, THREE.BufferGeometry>>): void {
    for (const part of PARTS) {
      const src = parts[part]; if (!src) continue
      const g = new THREE.BufferGeometry(); for (const k of Object.keys(src.attributes)) g.setAttribute(k, src.attributes[k]); g.setIndex(src.index)
      const all = src.index ? src.index.count : src.attributes.position.count
      g.setDrawRange(0, part === 'twigs' ? this.twigs(all) : all); this.tris += g.drawRange.count / 3
      const mesh = new THREE.InstancedMesh(g, this.kit.material(this.model.species, part, this.lod), 1)
      mesh.name = `tree ${this.model.variant.file} lod${this.lod} ${part}`; mesh.frustumCulled = false; mesh.castShadow = mesh.receiveShadow = true; mesh.matrixAutoUpdate = false; mesh.count = 0
      mesh.customDepthMaterial = this.kit.depth(this.model.species, part, this.lod)
      mesh.userData.shadow = { max: COARSE }
      // the shadow pass also draws trees that stand outside the picture
      mesh.onBeforeShadow = () => { mesh.count = this.bare(part) ? 0 : this.total }
      mesh.onAfterShadow = () => { mesh.count = this.bare(part) ? 0 : this.shown }
      this.meshes.push({ part, mesh }); this.root.add(mesh)
    }
    this.reserve(8); this.season()
  }

  /** No leaf left on this species: skip the mesh altogether. */
  private bare(part: Part): boolean { return part === 'leaves' && this.leafless }
  /** Twigs are sorted thick to thin, two triangles each. How many are worth drawing follows the leaf cover. */
  private twigs(all: number): number { return Math.ceil(all / 6 * this.kit.twigFraction(this.model.species, this.lod)) * 6 }
  season(): void {
    this.tris = 0; this.leafless = (this.kit.cover?.(this.model.species) ?? 1) <= 0
    for (const { part, mesh } of this.meshes) { const g = mesh.geometry, all = g.index ? g.index.count : g.attributes.position.count; if (part === 'twigs') g.setDrawRange(0, this.twigs(all)); if (!this.bare(part)) this.tris += g.drawRange.count / 3 }
  }

  private reserve(n: number): void {
    if (n <= this.cap) return
    this.cap = Math.max(n, this.cap * 2, 8)
    const mk = (k: number) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(this.cap * k), k); a.setUsage(THREE.DynamicDrawUsage); return a }
    this.M = mk(16); this.A = mk(4); this.F = mk(4)
    for (const { mesh } of this.meshes) { mesh.instanceMatrix = this.M; mesh.geometry.setAttribute('aTree', this.A); mesh.geometry.setAttribute('aFall', this.F) }
  }

  fill(T: TreeSet, autumn: number): number {
    const n = this.vis.length, N = n + this.shd.length, order = this.order, D = this.visD
    // front to back: what is hidden behind the first leaves need not be shaded
    order.length = n; for (let q = 0; q < n; q++) order[q] = q
    if (n > 1) order.sort((a, b) => D[a] - D[b])
    if (N) {
      this.reserve(N); const M = this.M.array as Float32Array, A = this.A.array as Float32Array, F = this.F.array as Float32Array
      for (let q = 0; q < N; q++) {
        const e = q < n ? order[q] : 0, i = q < n ? this.vis[e] : this.shd[q - n], c = Math.cos(T.rot[i]), s = Math.sin(T.rot[i]), a = T.sxz[i], b = T.sy[i], l = Math.tan(Math.min(T.lean[i], 0.05)) * b, o = q * 16, p = q * 4
        M[o] = c * a; M[o + 1] = 0; M[o + 2] = -s * a; M[o + 3] = 0; M[o + 4] = l * Math.cos(T.ldir[i]); M[o + 5] = b; M[o + 6] = l * Math.sin(T.ldir[i]); M[o + 7] = 0; M[o + 8] = s * a; M[o + 9] = 0; M[o + 10] = c * a; M[o + 11] = 0
        M[o + 12] = T.x[i]; M[o + 13] = T.y[i]; M[o + 14] = T.z[i]; M[o + 15] = 1
        A[p] = T.seed[i]; A[p + 1] = T.time[i]; A[p + 2] = q < n ? this.visF[e] : 1; A[p + 3] = T.cover[i] < 0 ? T.cover[i] * autumn : T.cover[i]
        F[p] = T.fall[i * 4]; F[p + 1] = T.fall[i * 4 + 1]; F[p + 2] = T.fall[i * 4 + 2]; F[p + 3] = T.fall[i * 4 + 3]
      }
      for (const [at, k] of [[this.M, 16], [this.A, 4], [this.F, 4]] as const) { at.clearUpdateRanges(); at.addUpdateRange(0, N * k); at.needsUpdate = true }
    }
    this.shown = n; this.total = N
    for (const { part, mesh } of this.meshes) { mesh.count = this.bare(part) ? 0 : n; mesh.visible = N > 0 && !this.bare(part); if (n) mesh.renderOrder = (this.lod ? 5 : -10) + D[order[0]] * 1e-3 }
    this.vis.length = this.visF.length = D.length = this.shd.length = 0
    return n * this.tris
  }
}

interface Block { mesh: THREE.Mesh; tree: THREE.InstancedBufferAttribute }

export class Forest {
  root = new THREE.Group()
  stats = { lod0: 0, lod1: 0, shadowOnly: 0, impostors: 0, nearTris: 0, load: 1 }
  r0 = 34; r1 = 230                       // metres, at 62 degrees field of view: a tree of 18 m is then about 100 pixels tall, which an impostor can match
  private detail = 1; private budget = 4e6; private load = 1
  private blocks: Block[] = []
  private cellBlock: Int32Array; private cellOff: Int32Array; private cellY: Float32Array   // block and offset of each cell, lowest ground and highest top
  private near = new Set<number>(); private was = new Set<number>()
  private bins: (Bin | null | undefined)[] // model * 2 + lod: undefined not asked for, null loading
  private waiting = 0; private version = 0; private solid: Uint8Array
  private frustum = new THREE.Frustum(); private pm = new THREE.Matrix4(); private last = new Float64Array(40); private sphere = new THREE.Sphere()

  constructor(private ctx: Ctx, private kit: TreeKit, private imp: Impostors, public T: TreeSet, public models: Model[]) {
    this.root.name = 'trees'; this.root.matrixAutoUpdate = false
    const nc = T.nx * T.ny; this.cellBlock = new Int32Array(nc).fill(-1); this.cellOff = new Int32Array(nc); this.cellY = new Float32Array(nc * 2)
    this.bins = new Array(models.length * 2); this.solid = new Uint8Array(nc)
    for (let c = 0; c < nc; c++) { let lo = 1e9, hi = -1e9; for (let i = T.start[c]; i < T.start[c + 1]; i++) { lo = Math.min(lo, T.y[i]); hi = Math.max(hi, T.y[i] + T.h[i]) } this.cellY[c * 2] = lo; this.cellY[c * 2 + 1] = hi }
  }

  /** Impostors for the whole area. */
  buildFar(): void {
    const T = this.T, mat = this.imp.material(), depth = this.imp.depth()
    for (let bj = 0; bj < T.ny; bj += BLOCK) for (let bi = 0; bi < T.nx; bi += BLOCK) {
      let n = 0; const cs: number[] = []
      for (let j = bj; j < Math.min(bj + BLOCK, T.ny); j++) for (let i = bi; i < Math.min(bi + BLOCK, T.nx); i++) { const c = j * T.nx + i, m = T.start[c + 1] - T.start[c]; if (m) { this.cellBlock[c] = this.blocks.length; this.cellOff[c] = n; n += m; cs.push(c) } }
      if (!n) continue
      const g = this.imp.geometry(n), P = g.getAttribute('aPos') as THREE.InstancedBufferAttribute, S = g.getAttribute('aSize') as THREE.InstancedBufferAttribute, A = g.getAttribute('aTree') as THREE.InstancedBufferAttribute
      let F = g.getAttribute('aFall') as THREE.InstancedBufferAttribute | undefined; if (!F) g.setAttribute('aFall', F = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4))
      const lo = new THREE.Vector3(1e9, 1e9, 1e9), hi = new THREE.Vector3(-1e9, -1e9, -1e9); let k = 0
      for (const c of cs) for (let i = T.start[c]; i < T.start[c + 1]; i++, k++) {
        P.setXYZW(k, T.x[i], T.y[i], T.z[i], T.rot[i]); const [layer, kr, kh] = this.imp.layer(this.models[T.model[i]]); S.setXYZW(k, T.sxz[i] * kr, T.sy[i] * kh, layer, 0); A.setXYZW(k, T.seed[i], T.time[i], 1, T.cover[i]); F.setXYZW(k, T.fall[i * 4], T.fall[i * 4 + 1], T.fall[i * 4 + 2], T.fall[i * 4 + 3])
        const r = T.r[i] + 1; lo.x = Math.min(lo.x, T.x[i] - r); lo.y = Math.min(lo.y, T.y[i] - 1); lo.z = Math.min(lo.z, T.z[i] - r); hi.x = Math.max(hi.x, T.x[i] + r); hi.y = Math.max(hi.y, T.y[i] + T.h[i] + 1); hi.z = Math.max(hi.z, T.z[i] + r)
      }
      g.instanceCount = n; const b = new THREE.Box3(lo, hi); g.boundingBox = b; g.boundingSphere = b.getBoundingSphere(new THREE.Sphere()); A.setUsage(THREE.DynamicDrawUsage)
      const mesh = new THREE.Mesh(g, mat); mesh.name = `tree impostors ${bi},${bj}`; mesh.castShadow = mesh.receiveShadow = true; mesh.customDepthMaterial = depth; mesh.matrixAutoUpdate = false; mesh.userData.shadow = { max: COARSE }; mesh.renderOrder = 10
      this.blocks.push({ mesh, tree: A }); this.root.add(mesh)
      // The wide shadow levels are kept over many frames, so what they hold must not depend on the camera: a card for every tree, near ones too.
      const w = new THREE.InstancedBufferGeometry(); w.setIndex(g.index); for (const k of Object.keys(g.attributes)) w.setAttribute(k, k === 'aTree' ? new THREE.InstancedBufferAttribute((A.array as Float32Array).slice(), 4) : g.attributes[k]); w.instanceCount = n; w.boundingBox = b; w.boundingSphere = g.boundingSphere
      const wide = new THREE.Mesh(w, mat); wide.name = mesh.name + ' wide shadow'; wide.castShadow = true; wide.customDepthMaterial = depth; wide.matrixAutoUpdate = false; wide.layers.set(SHADOW_ONLY_LAYER); wide.userData.shadow = { min: COARSE }; this.root.add(wide)
    }
    this.stats.impostors = T.n
  }

  /** Puts every trunk on the ground as it is drawn now. The survey height stays where the two disagree by more than a cliff edge would explain. */
  seat(heightAt: (x: number, z: number, fromY?: number) => number): number {
    const T = this.T; let moved = 0
    for (let c = 0; c < T.nx * T.ny; c++) {
      const a = T.start[c], b = T.start[c + 1]; if (a === b) continue
      const bl = this.blocks[this.cellBlock[c]], P = bl?.mesh.geometry.getAttribute('aPos') as THREE.InstancedBufferAttribute | undefined; let any = false
      for (let i = a; i < b; i++) {
        const y = heightAt(T.x[i], T.z[i], T.y[i] + 1.5), d = y - T.y[i]
        if (Number.isFinite(y) && Math.abs(d) > 0.02 && Math.abs(d) < 3) { T.y[i] = y; P?.setY(this.cellOff[c] + i - a, y); moved++; any = true }
      }
      if (any && P) { P.addUpdateRange(this.cellOff[c] * 4, (b - a) * 4); P.needsUpdate = true }
    }
    this.version++; return moved
  }

  setQuality(q: Quality): void { this.detail = DETAIL[q]; this.budget = BUDGET[q]; this.load = 1; this.version++ }
  season(): void { for (const b of this.bins) b?.season(); this.version++ }
  pending(): number { return this.waiting }

  private bin(m: number, lod: 0 | 1): Bin | null {
    const k = m * 2 + lod, b = this.bins[k]
    if (b !== undefined) return b
    this.bins[k] = null; this.waiting++
    const n = new Bin(this.models[m], lod, this.kit, this.root)
    this.kit.model(this.models[m].variant.file, lod).then(p => { n.build(p); this.bins[k] = n; this.version++ }).catch(e => console.warn('trees:', e?.message ?? e)).finally(() => { this.waiting-- })
    return null
  }

  /** Trunks are solid. Registered the first time a visitor comes near. */
  private trunks(c: number): void {
    this.solid[c] = 1; const T = this.T
    for (let i = T.start[c]; i < T.start[c + 1]; i++) {
      const r = T.dbh[i] * 0.55; if (r < 0.05) continue
      const poly: [number, number][] = []; for (let k = 0; k < 6; k++) poly.push([T.x[i] + Math.cos(k * 1.0472) * r, T.z[i] + Math.sin(k * 1.0472) * r])
      this.ctx.addCollider({ poly, y0: T.y[i] - 1, y1: T.y[i] + Math.min(T.h[i], 4) })
    }
  }

  /** Range factor for a camera: a longer lens needs detail further out. */
  private zoom(cam: THREE.PerspectiveCamera): number { return Math.min(3.2, Math.max(0.6, Math.tan(31 * Math.PI / 180) / Math.tan(cam.fov / 2 * Math.PI / 180))) }

  update(): void {
    const cam = this.ctx.camera, T = this.T, s = this.ctx.globals.uSunDir.value, L = this.last
    cam.updateMatrixWorld()
    // nothing moved, nothing arrived: keep what is there
    let same = L[34] === this.version && L[35] === this.load; const e = cam.matrixWorld.elements, q = cam.projectionMatrix.elements
    for (let i = 0; i < 16; i++) { if (L[i] !== e[i]) { same = false; L[i] = e[i] } if (Math.abs(L[16 + i] - q[i]) > 2e-3) { same = false; L[16 + i] = q[i] } }
    if (Math.abs(L[32] - s.x) + Math.abs(L[33] - s.y) > 0.01) { same = false; L[32] = s.x; L[33] = s.y }
    if (same) return
    L[34] = this.version; L[35] = this.load
    this.frustum.setFromProjectionMatrix(this.pm.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse), (cam as any).coordinateSystem, (cam as any).reversedDepth)
    const z = this.zoom(cam) * this.detail * this.load, R0 = this.r0 * z, R1 = this.r1 * z, reach = R1 * 1.29 + 6
    const cx = cam.position.x, cy = cam.position.y, cz = cam.position.z, { cell, nx, ny, x0, zS } = T
    const i0 = Math.max(0, Math.floor((cx - reach - x0) / cell)), i1 = Math.min(nx - 1, Math.floor((cx + reach - x0) / cell)), j0 = Math.max(0, Math.floor((zS - cz - reach) / cell)), j1 = Math.min(ny - 1, Math.floor((zS - cz + reach) / cell))
    const low = Math.max(s.y, 0.12), day = s.y > 0.01, autumn = this.ctx.globals.uSeason.value.z, least = this.imp.rough ? 0.85 : 0.42; let n0 = 0, n1 = 0, ns = 0
    ;[this.near, this.was] = [this.was, this.near]; this.near.clear()
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      const c = j * nx + i, a = T.start[c], b = T.start[c + 1]; if (a === b) continue
      const bx = x0 + i * cell, bz = zS - (j + 1) * cell, dx = Math.max(bx - cx, 0, cx - bx - cell), dz = Math.max(bz - cz, 0, cz - bz - cell), dy = Math.max(this.cellY[c * 2] - cy, 0, cy - this.cellY[c * 2 + 1])
      if (dx * dx + dy * dy + dz * dz > reach * reach) continue
      this.near.add(c); if (!this.solid[c] && dx * dx + dy * dy + dz * dz < 14400) this.trunks(c)
      const at = this.blocks[this.cellBlock[c]].tree, arr = at.array as Float32Array, off = this.cellOff[c]; let changed = false
      for (let k = a; k < b; k++) {
        const h = T.h[k], y = T.y[k], ex = T.x[k] - cx, ez = T.z[k] - cz, ey = cy < y ? y - cy : cy > y + h ? cy - y - h : 0, d = Math.sqrt(ex * ex + ey * ey + ez * ez)
        const r = Math.max(R1 * Math.min(1.2, Math.max(least, Math.max(h, 2 * T.r[k]) / 16)), R0 * 1.35)
        let far = smooth(r * 0.93, r * 1.07, d), mid = 1
        if (d < r * 1.2) {
          const m = T.model[k], B1 = this.bin(m, 1)
          if (!B1) far = 1
          if (far < 1) {
            mid = smooth(R0 * 0.88, R0 * 1.12, d); const B0 = d < R0 * 1.5 ? this.bin(m, 0) : null
            if (!B0) mid = 1
            const sp = this.sphere, rad = Math.max(h * 0.5, T.r[k]) + 1; sp.center.set(T.x[k], y + h * 0.5, T.z[k]); sp.radius = rad
            if (this.frustum.intersectsSphere(sp)) {
              if (mid < 1) { B0!.vis.push(k); B0!.visF.push(mid > 0 ? 1 - mid : 1); B0!.visD.push(d); n0++ }
              if (mid > 0) { B1!.vis.push(k); B1!.visF.push(far > 0 ? 1 - far : mid < 1 ? -mid : 1); B1!.visD.push(d); n1++ }
            } else if (day) {
              // its shadow may still reach into the picture
              const len = h / low; let hit = false
              for (let t = 1; t <= 3 && !hit; t++) { const u = Math.min(len * t / 3, 140); sp.center.set(T.x[k] - s.x * u, y + h * 0.5 * (1 - t / 3), T.z[k] - s.z * u); hit = this.frustum.intersectsSphere(sp) }
              if (hit) { (mid < 0.5 ? B0! : B1!).shd.push(k); ns++ }
            }
          }
        }
        const f = far >= 1 ? 1 : far <= 0 ? HIDE : -far, o = (off + k - a) * 4 + 2
        if (arr[o] !== f) { arr[o] = f; changed = true }
      }
      if (changed) { at.addUpdateRange(off * 4, (b - a) * 4); at.needsUpdate = true }
    }
    // cells left behind go back to impostors
    for (const c of this.was) if (!this.near.has(c)) {
      const at = this.blocks[this.cellBlock[c]].tree, arr = at.array as Float32Array, off = this.cellOff[c], n = T.start[c + 1] - T.start[c]
      for (let k = 0; k < n; k++) arr[(off + k) * 4 + 2] = 1
      at.addUpdateRange(off * 4, n * 4); at.needsUpdate = true
    }
    let tris = 0; for (const b of this.bins) if (b) tris += b.fill(T, autumn)
    // too much in view: pull the bands in a little, let them out again when there is room
    if (tris > this.budget) this.load = Math.max(0.45, this.load * Math.max(0.93, Math.sqrt(this.budget / tris)))
    else if (this.load < 1 && tris < this.budget * 0.82) this.load = Math.min(1, this.load * 1.015)
    Object.assign(this.stats, { lod0: n0, lod1: n1, shadowOnly: ns, nearTris: Math.round(tris), load: +this.load.toFixed(3) })
  }

  dispose(): void { for (const b of this.blocks) b.mesh.geometry.dispose(); this.root.removeFromParent() }
}
