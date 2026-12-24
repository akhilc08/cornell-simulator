// The real trees of the Arts Quad, one by one (docs/notes/quad/trees.md). Each one is grown from its own lidar returns and photographs into a small skeleton file; a worker turns it into
// bark, twigs and leaves at four levels of detail. trees.ts leaves these trees to this module.
// Drawing: all trees share one set of buffers per part. Levels 2 and 3 of every tree lie in them from the start, near trees get a place in a pool behind. What is seen from here is a list of
// ranges, drawn in one multi-draw call per part; every shadow level has its own list, taken from light models. So walking about uploads nothing but the odd near tree, a megabyte a frame.
import * as THREE from 'three'
import { GEN_BASE } from '../../core/assets'
import type { Ctx, Quality } from '../../core/types'
import { SHADOW_ONLY_LAYER } from '../../core/shadows'
import type { Kind, Part } from './quad-mesh'
import { QuadLook, ROWS, type Look } from './quad-material'
import type { TreeSet } from './placement'
import type { Group, Merged } from './quad-worker'

export interface QuadTree { id: string; at: [number, number]; foot: [number, number, number]; key: string; h: number; r: number; dbh: number; base: number; seed: number; time: number; cover: number; fall: number[]; tone?: number; lichen?: number }
export interface QuadIndex { version: number; kinds: Record<string, Kind & { look: Look }>; trees: QuadTree[] }

/** Shadow levels reaching less far than this (metres from their middle) use level 1 of near trees. */
const START = 'start2.qp', REST = 'rest2.qp', INDEX = 'trees/quad/index2.json';
/** Every tree is built once for all seasons: leaves, twigs and the haze of fine shoots. What a season shows is chosen when drawing. Twigs lie thick to thin, and a crown in leaf shows only the first of them (triangles, by level). */
const LEAFY_TWIGS = [44000, 7500, 2400, 500], TWIGS_FULL = [5, 18, 48, 100]
/** Triangles of twigs of a crown in leaf: they lie thick to thin, so further away than TWIGS_FULL (metres at 62 degrees) the thinnest go first, one by one. The fewer leaves (c), the more of them show. */
const leafyTwigs = (i: number, d: number, c: number) => Math.floor(LEAFY_TWIGS[i] * Math.min(1, TWIGS_FULL[i] / Math.max(d, .1)) ** 1.5 * (1 + 2 * (1 - c)) / 2) * 6
/** Under this leaf cover a tree counts as bare: only then its twigs leave a depth too. */
const BARE = .3
/** Pictures that come at a quarter of their size first and at half once the first picture stands: bark first, one may walk up to a trunk. */
const SMALL = ['bark', 's1', 's0']
type Leaves = 'full' | 'young' | 'none'
/** Size of the leaves near by. full: every tree with smaller spray cards and more of them, and small trees with single leaves for longer; young: only the small trees; none: as it was before 23 December. ?leaves= compares. */
const LEAVES: Leaves = 'young'
/** Trees that keep their leaves this much longer than a big one count as young. */
const YOUNG = 1.3
const HIDE = 1e-4, CHUNK = 5e5, NEAR_SHADE = 45
const smooth = (a: number, b: number, x: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t) }
/** How far each of the three hand-overs moves. The second one, from sprays to whole boughs, stays put: nearer than about 55 m the bough pictures read as flat painted clumps. */
const DETAIL: Record<Quality, [number, number, number]> = { low: [.7, 1, .75], medium: [.85, 1, .85], high: [1, 1, 1], ultra: [1.35, 1.35, 1.35] }
/** Room for near trees: vertices and indices. */
const POOL: Record<Group, [number, number]> = { bark: [220e3, 840e3], twigs: [500e3, 1300e3], haze: [230e3, 350e3], leaves0: [1000e3, 1500e3], leaves1: [900e3, 1350e3], leaves2: [0, 0] }

interface Range { v: number; nv: number; i: number; ni: number }
/** First free stretch that is long enough. */
class Free {
  private list: [number, number][]
  constructor(at: number, n: number) { this.list = [[at, n]] }
  take(n: number): number { const k = this.list.findIndex(q => q[1] >= n); if (k < 0) return -1; const q = this.list[k], a = q[0]; q[0] += n; q[1] -= n; if (!q[1]) this.list.splice(k, 1); return a }
  give(a: number, n: number): void { this.list.push([a, n]); this.list.sort((x, y) => x[0] - y[0]); for (let k = this.list.length - 1; k > 0; k--) { const x = this.list[k - 1], y = this.list[k]; if (x[0] + x[1] === y[0]) { x[1] += y[1]; this.list.splice(k, 1) } } }
}
/** three draws a mesh that looks like a BatchedMesh with one multi-draw call; the materials undo the rest of it. */
function many(g: THREE.BufferGeometry, m: THREE.Material, max: number): any {
  const o = new THREE.Mesh(g, m) as any; o.raycast = () => {}; o.isBatchedMesh = true; o._multiDrawStarts = new Int32Array(max); o._multiDrawCounts = new Int32Array(max); o._multiDrawCount = 0; o._multiDrawInstances = null; o._colorsTexture = null; o._matricesTexture = null; o._indirectTexture = null; o.frustumCulled = false; o.matrixAutoUpdate = false; return o
}
/** The shared buffers of one part. They live on the card only: pieces are written straight into them and the page keeps no copy. */
class Store {
  mesh: any; shade: any = null; at = new Map<string, Range>(); private fv: Free; private fi: Free; private A: { b: WebGLBuffer; n: number; size: number }[] = []; private ix: WebGLBuffer
  constructor(private gl: WebGL2RenderingContext, readonly group: Group, M: Merged | null, material: THREE.Material, depth: THREE.Material | null, root: THREE.Object3D, sphere: THREE.Sphere, trees: number, jobs: (() => void)[], pool: [number, number]) {
    const g = new THREE.BufferGeometry(), v0 = M?.verts ?? 0, i0 = M?.inds ?? 0, V = v0 + pool[0], I = i0 + pool[1]
    // COPY_WRITE leaves the bindings alone that three keeps track of, and is the only way to write an index buffer without touching a vertex array
    // (a buffer's first binding settles for good whether it may hold indices, so those are bound as such once, outside every vertex array)
    const make = (bytes: number, index = false) => { const b = gl.createBuffer()!; if (index) { const vao = gl.getParameter(gl.VERTEX_ARRAY_BINDING); gl.bindVertexArray(null); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, b); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, null); gl.bindVertexArray(vao) } gl.bindBuffer(gl.COPY_WRITE_BUFFER, b); gl.bufferData(gl.COPY_WRITE_BUFFER, bytes, gl.STATIC_DRAW); return b }
    const mk = (name: string, type: number, n: number, size: number, norm = false) => { const b = make(V * n * size), a = new (THREE.GLBufferAttribute as any)(b, type, n, size, V, norm); g.setAttribute(name, a); this.A.push({ b, n, size }); return a }
    mk('qPos', gl.SHORT, 4, 2); g.setAttribute('normal', mk('qNrm', gl.BYTE, 4, 1)); mk('qCol', gl.UNSIGNED_BYTE, 4, 1, true); mk('qId', gl.UNSIGNED_SHORT, 1, 2); if (group === 'bark') mk('qUv', gl.SHORT, 2, 2); else if (group !== 'twigs') mk('qUv', gl.UNSIGNED_SHORT, 2, 2, true)
    this.ix = make(I * 4, true); g.setIndex(new (THREE.GLBufferAttribute as any)(this.ix, gl.UNSIGNED_INT, 1, 4, I)); g.boundingSphere = sphere; this.bytes = V * this.A.reduce((s, a) => s + a.n * a.size, 0) + I * 4
    if (M) { [M.pos, M.nrm, M.col, M.id, M.uv].forEach((d, k) => { if (d) this.write(this.A[k].b, 0, d, jobs) }); this.write(this.ix, 0, M.index, jobs); for (const [k, i, ni] of M.ranges) this.at.set(k, { v: 0, nv: 0, i, ni }) }
    this.fv = new Free(v0, V - v0); this.fi = new Free(i0, I - i0)
    this.mesh = many(g, material, trees * 2); this.mesh.name = 'quad ' + group; this.mesh.receiveShadow = group !== 'haze'; /* blended wood comes after everything else that is blended and may stand behind it */ this.mesh.renderOrder = group === 'haze' ? 80 : group === 'twigs' ? 81 : 0; root.add(this.mesh)
    if (depth) { const o = this.shade = many(g, material, trees); o.name = `quad ${group} shadow`; o.layers.set(SHADOW_ONLY_LAYER); o.castShadow = true; o.customDepthMaterial = depth; root.add(o) }
  }
  bytes = 0
  /** A second look at the same ranges that only leaves its depth. */
  deep: any = null
  addDepth(m: THREE.Material, root: THREE.Object3D, trees: number): void { const o = this.deep = many(this.mesh.geometry, m, trees * 2); o.name = this.mesh.name + ' depth'; o.renderOrder = 82; o.visible = false; root.add(o) }
  /** Leaves: the same ranges, drawn before them for their depth only. */
  first: any = null
  addFirst(m: THREE.Material, root: THREE.Object3D, list: () => void): void { const o = this.first = many(this.mesh.geometry, m, 0), M = this.mesh; o.name = M.name + ' first'; o.renderOrder = 1; M.renderOrder = 2; o._multiDrawStarts = M._multiDrawStarts; o._multiDrawCounts = M._multiDrawCounts; o.onBeforeRender = () => { if (!M.visible) { o._multiDrawCount = 0; return } list(); o._multiDrawCount = M._multiDrawCount }; root.add(o) }
  private write(b: WebGLBuffer, at: number, d: any, jobs: (() => void)[]): void { const gl = this.gl, e = d.BYTES_PER_ELEMENT, step = Math.floor(CHUNK / e); for (let o = 0; o < d.length; o += step) { const n = Math.min(step, d.length - o); jobs.push(Object.assign(() => { gl.bindBuffer(gl.COPY_WRITE_BUFFER, b); gl.bufferSubData(gl.COPY_WRITE_BUFFER, at + o * e, d, o, n); gl.bindBuffer(gl.COPY_WRITE_BUFFER, null) }, { bytes: n * e })) } }
  /** Finds room for a part and lists the writes as jobs of half a megabyte. False: no room. */
  put(key: string, id: number, p: Part, jobs: (() => void)[]): boolean {
    const nv = p.pos.length / 4, v = this.fv.take(nv); if (v < 0) return false; const i = this.fi.take(p.count); if (i < 0) { this.fv.give(v, nv); return false }
    this.at.set(key, { v, nv, i, ni: p.count }); [p.pos, p.nrm, p.col, new Uint16Array(nv).fill(id), this.A[4] ? p.uv : null].forEach((d, k) => { if (d) this.write(this.A[k].b, v * this.A[k].n * this.A[k].size, d, jobs) })
    jobs.push(() => { const X = p.index; for (let q = 0; q < p.count; q++) X[q] += v }); this.write(this.ix, i * 4, p.index.subarray(0, p.count), jobs); return true
  }
  drop(key: string): void { const r = this.at.get(key); if (r?.nv) { this.fv.give(r.v, r.nv); this.fi.give(r.i, r.ni); this.at.delete(key) } }
  dispose(): void { this.mesh.geometry.dispose(); this.mesh.removeFromParent(); this.shade?.removeFromParent(); this.deep?.removeFromParent(); this.first?.removeFromParent(); for (const a of this.A) this.gl.deleteBuffer(a.b); this.gl.deleteBuffer(this.ix) }
}
interface Tree { young: boolean; /** how much further than a big one this tree keeps its single leaves: a card with a whole spray on it reads as one giant leaf on a young tree */ keep: number; t: QuadTree; n: number; pos: THREE.Vector3; mid: THREE.Vector3; R: number; near: [Near, Near]; fade: number[]; d: number }
interface Near { state: 0 | 1 | 2; d: number; /** frame before which it is not asked for again, after it found no room */ wait: number; /** number of the request on its way */ job: number }

export class QuadTrees {
  root = new THREE.Group(); trees: Tree[] = []; look!: QuadLook
  /** metres at 62 degrees field of view where one level hands over to the next */
  bands = [16, 55, 110]
  stats = { drawn: [0, 0, 0, 0], mb: 0, uploads: 0 }
  private stores: Partial<Record<Group, Store>> = {}; private workers: Worker[] = []; private replies = new Map<number, (m: any) => void>(); private no = 0; private waiting = 0; private detail = DETAIL.high; private frame = 0; private dirty = true; private last = new Float64Array(20)
  private jobs: { run: (() => void)[]; done: () => void }[] = []; private frustum = new THREE.Frustum(); private pm = new THREE.Matrix4(); private ball = new THREE.Sphere(); private asked = ''; private v = new THREE.Vector3(); private version = 1; private kinds: string[]; private covers = new Map<string, number>(); private phase = ''; private busy = 0; private first = true; private ticks: (() => void)[] = []; private again = 0; private asks = 0; private late: Partial<Record<Group, Store>> = {}; private whole = false; private fetching = false; private opened = false
  private all = new THREE.Sphere(new THREE.Vector3(63, 255, -190), 290)
  constructor(private ctx: Ctx, public index: QuadIndex) {
    this.root.name = 'quad trees'; this.root.matrixAutoUpdate = false; this.kinds = [...new Set(index.trees.map(t => t.key))]; const looks: Record<string, Look> = {}; for (const [k, v] of Object.entries(index.kinds)) looks[k] = v.look
    this.look = new QuadLook(ctx, looks, index.trees.map(t => t.key)); const N = index.trees.length, d = this.look.data.image.data as unknown as Float32Array, near = (): Near => ({ state: 0, d: 1e9, wait: 0, job: 0 }); void ROWS
    index.trees.forEach((t, n) => {
      const pos = new THREE.Vector3(t.foot[0], t.foot[2], -t.foot[1]); this.trees.push({ young: this.isYoung(t), keep: this.keep(t), t, n, pos, mid: new THREE.Vector3(pos.x, pos.y + t.h * .5, pos.z), R: Math.hypot(t.h * .5, t.r * 1.2) + .6, near: [near(), near()], fade: [HIDE, HIDE, HIDE, HIDE], d: 1e9 })
      const set = (row: number, v: number[]) => d.set(v, (row * N + n) * 4); set(0, [pos.x, pos.y, pos.z, t.seed]); set(1, [t.time, t.cover, t.tone ?? .5, t.lichen ?? .5]); set(2, t.fall.slice(0, 4)); set(3, [HIDE, HIDE, HIDE, HIDE])
    })
    for (let i = 0; i < 2; i++) { const w = new Worker(new URL('./quad-worker.ts', import.meta.url), { type: 'module' }); w.onmessage = e => { const f = this.replies.get(e.data.job); this.replies.delete(e.data.job); f?.(e.data) }; w.onerror = e => console.warn('quad trees, worker:', e.message); this.workers.push(w) }
    for (const k of ['s2', 'bark', 'twigs', 's1', 's0']) { this.waiting++; void this.look.load(k, SMALL.includes(k) ? 'small' : 'half').finally(() => this.waiting--) }
    ctx.on('season', () => { this.dirty = true })
    // What the first picture does not need comes after it.
    const open = () => { if (this.opened) return; this.opened = true; this.dirty = true; void this.others(); this.sharpen() }; try { (ctx.on as any)('near', open) } catch { /* older engine */ } ctx.on('ready', () => setTimeout(open, 9000))
  }
  private ask(w: number, m: any): Promise<any> { const job = ++this.no; return new Promise((ok, no) => { this.replies.set(job, r => r.error ? no(new Error(r.error)) : ok(r)); this.workers[w].postMessage({ job, ...m }) }) }
  private url(f: string): string { return new URL(GEN_BASE + 'trees/quad/' + f, location.href).href }
  setQuality(q: Quality): void { this.detail = DETAIL[q]; this.fine = q === 'ultra'; this.dirty = true; if (this.opened) this.sharpen() }
  private fine = false
  /** Leaf and bark pictures come at half size first; full ones follow only at the highest level: swapping them holds up a frame, and the difference shows only with the nose at the bark. */
  private sharpen(): void { if (this.ctx.flags.get('small') === '1') return; /* to look at the small ones */ void (this.better ??= (async () => { await new Promise(r => setTimeout(r, 3000)); /* 'near' comes about two seconds before one can walk, and the line is needed until then */ if (!this.fine) for (const k of SMALL) await this.look.load(k, 'half', true) })()).then(async () => { if (this.fine) for (const k of ['s1', 'bark', 's0', 's2']) await this.look.load(k, 'full') }) }
  private better?: Promise<void>
  /** What the picture that is on now still waits for. */
  pending(): number { return this.waiting }
  /** Puts every trunk on the ground as it is drawn now. */
  seat(heightAt: (x: number, z: number, fromY?: number) => number): void {
    const d = this.look.data.image.data as unknown as Float32Array
    for (const q of this.trees) { const y = heightAt(q.pos.x, q.pos.z, q.pos.y + 1.5); if (Number.isFinite(y) && Math.abs(y - q.pos.y) < 1.5) { q.pos.y = y; q.mid.y = y + q.t.h * .5; d[q.n * 4 + 1] = y } }
    this.look.data.needsUpdate = true; this.dirty = true
  }
  /** Levels 2 and 3 of all trees: once, and again when leaves come or go. */
  private async forest(all: boolean): Promise<void> {
    this.waiting++
    try {
      const r = await this.ask(0, { far: all ? [this.url(START), this.url(REST)] : [this.url(START)], kinds: Object.fromEntries(Object.entries(this.index.kinds).map(([k, { look: _, ...K }]) => [k, K])), trees: this.trees.map(q => [q.t.id, q.t.key, q.n, true, true]) })
      const run: (() => void)[] = [], fresh: Partial<Record<Group, Store>> = {}, gl = this.ctx.renderer.getContext() as WebGL2RenderingContext
      for (const g of ['bark', 'twigs', 'haze', 'leaves0', 'leaves1', 'leaves2'] as Group[]) {
        const M = (r.groups[g] ?? null) as Merged | null; if (!M && g !== 'leaves0' && g !== 'leaves1') continue
        if (!this.first) await new Promise<void>(ok => this.ticks.push(ok))      // new buffers one part a frame
        fresh[g] = this.store(gl, g, M, run, POOL[g])
      }
      this.whole = all; const old = [...Object.values(this.stores), ...Object.values(this.late)]; this.late = {}; for (const j of this.jobs) j.done(); this.jobs = []; for (const q of this.trees) for (const n of q.near) { n.state = 0; n.job = 0; n.wait = 0 }
      this.stores = fresh; this.stats.mb = Math.round(Object.values(fresh).reduce((n, s) => n + s!.bytes, 0) / 1e6)
      await new Promise<void>(done => this.jobs.push({ run, done })); for (const s of old) s!.dispose(); if (this.stores !== fresh) { for (const s of Object.values(fresh)) s!.dispose(); return } for (const s of Object.values(fresh)) { s!.mesh.visible = true; if (s!.shade) s!.shade.visible = true }
      this.dirty = true
    } catch (e: any) { console.warn('quad trees:', e?.message ?? e) } finally { this.waiting-- }
  }

  /** The trees that the start view did not need: a second set of buffers beside the first, so that nothing which stands is touched. */
  private async others(): Promise<void> {
    if (this.whole || !this.stores.bark || this.fetching) return; this.fetching = true; const asked = this.asked
    try {
      const r = await this.ask(0, { far: [this.url(REST)], kinds: Object.fromEntries(Object.entries(this.index.kinds).map(([k, { look: _, ...K }]) => [k, K])), trees: this.trees.map(q => [q.t.id, q.t.key, q.n, true, true]) })
      if (this.whole || asked !== this.asked) return; const run: (() => void)[] = [], gl = this.ctx.renderer.getContext() as WebGL2RenderingContext, L: Partial<Record<Group, Store>> = {}
      for (const [g, M] of Object.entries(r.groups) as [Group, Merged][]) { await new Promise<void>(ok => this.ticks.push(ok)); L[g] = this.store(gl, g, M, run, [0, 0]) }
      await new Promise<void>(done => this.jobs.push({ run, done })); if (this.whole || asked !== this.asked) { for (const s of Object.values(L)) s!.dispose(); return }
      this.late = L; for (const s of Object.values(L)) { s!.mesh.visible = true; if (s!.shade) s!.shade.visible = true } this.whole = true; this.dirty = true; this.stats.mb += Math.round(Object.values(L).reduce((n, s) => n + s!.bytes, 0) / 1e6)
    } catch (e: any) { console.warn('quad trees:', e?.message ?? e); this.again = this.frame + 600 } finally { this.fetching = false }
  }
  private store(gl: WebGL2RenderingContext, g: Group, M: Merged | null, run: (() => void)[], pool: [number, number]): Store {
    const cast = g === 'bark' || g === 'leaves1' || g === 'leaves2', s = new Store(gl, g, M, this.look.material(g), cast ? this.look.depth(g) : null, this.root, this.all, this.trees.length, run, pool); s.mesh.visible = false
    s.mesh.onBeforeRender = () => this.eye(s); if (g === 'twigs' || g === 'haze') s.addDepth(this.look.solid(g), this.root, this.trees.length); if (g.startsWith('leaves') && this.look.leavesFirst) s.addFirst(this.look.material(g, true), this.root, () => this.eye(s)); if (s.shade) { s.shade.visible = false; s.shade.count = ++this.version; s.shade.onBeforeShadow = (_r: any, _o: any, _c: any, cam: THREE.OrthographicCamera) => this.light(s, cam) } return s
  }
  private async want(q: Tree, lod: 0 | 1): Promise<void> {
    const l = q.near[lod]; if (l.state !== 0 || l.wait > this.frame || !this.stores.bark) return
    const mine = l.job = ++this.asks; l.state = 1; const seen = this.seen.includes(q); if (seen) this.waiting++; this.busy++; const stores = this.stores
    try {
      const { look: _, ...K } = this.index.kinds[q.t.key], m = await this.ask(1, { near: this.url('near2/' + q.t.id + '.qt'), id: q.t.id, kind: K, lod, leafy: true, bare: true, fine: this.small(q) }); if (l.job !== mine) return
      const run: (() => void)[] = [], key = `${q.n}|${lod}`, parts = Object.entries(m.parts).filter(e => e[1]) as [string, Part][]
      for (const [name, p] of parts) { const s = this.stores[(name === 'leaves' ? 'leaves' + lod : name) as Group]; if (!s) continue; while (!s.put(key, q.n * 4 + lod, p, run)) if (!this.evict(q, l.d + .12)) { this.leave(q, lod); l.wait = this.frame + 90; return } }
      await new Promise<void>(done => this.jobs.push({ run, done })); if (l.job === mine) { l.state = 2; this.dirty = true }
    } catch (e: any) { console.warn('quad trees:', q.t.id, e?.message ?? e); if (l.job === mine) { l.state = 0; l.wait = this.frame + 600 } } finally { if (seen) this.waiting--; this.busy--; this.dirty = true }
  }
  private leave(q: Tree, lod: 0 | 1): void { for (const s of Object.values(this.stores)) s!.drop(`${q.n}|${lod}`); q.near[lod].state = 0 }
  /** Frees the place of the near tree that is furthest beyond its band, and only of one that is further than the new one: otherwise two trees would push each other out for ever. */
  private evict(forQ: Tree, than: number): boolean { let best = than, b: [Tree, 0 | 1] | null = null; for (const q of this.trees) for (const lod of [0, 1] as const) if (q !== forQ && q.near[lod].state === 2 && q.fade[lod] === HIDE && q.near[lod].d > best) { best = q.near[lod].d; b = [q, lod] } if (!b) return false; this.leave(...b); return true }

  /** What the eye sees of one part: set just before it is drawn. */
  private eye(s: Store): void {
    const o = s.mesh, g = s.group, leaf = g.startsWith('leaves'), D = s.deep, z = this.zoom(this.ctx.camera); let n = 0, m = 0
    for (const q of this.seen) {
      const c = this.covers.get(q.t.key) ?? 1; if (leaf ? c <= 0 : g === 'haze' && c >= .8) continue
      for (let i = 0; i < 4; i++) { if (q.fade[i] === HIDE) continue; const r = s.at.get(`${q.n}|${i}`); if (r) {
        const k = g === 'twigs' && c > 0 ? Math.min(r.ni, leafyTwigs(i, q.d / z, c)) : r.ni; if (k < 3) continue; o._multiDrawStarts[n] = r.i * 4; o._multiDrawCounts[n++] = k
        if (D && c < BARE) { D._multiDrawStarts[m] = r.i * 4; D._multiDrawCounts[m++] = k }
      } }
    }
    o._multiDrawCount = n; if (D) D._multiDrawCount = m
  }
  /** With ?leafpre=1: depth pass of the leaves on or off while running, to measure one against the other. False if the page was opened without it. */
  leavesFirst(on: boolean): boolean { let any = false; for (const S of [this.stores, this.late]) for (const s of Object.values(S)) if (s!.first) { s!.first.visible = on; s!.mesh.material.depthWrite = !on; any = true } return any }
  private seen: Tree[] = []
  /** What throws a shadow into one level: always a light model, never what the eye sees of a near tree. */
  private light(s: Store, cam: THREE.OrthographicCamera): void {
    const o = s.shade, W = cam.right, M = cam.matrixWorldInverse, lod = W < NEAR_SHADE ? 1 : W < 130 ? 2 : 3, leaf = s.group.startsWith('leaves'); let n = 0
    for (const q of this.trees) {
      if (leaf && !((this.covers.get(q.t.key) ?? 1) > 0)) continue
      const v = this.v.copy(q.mid).applyMatrix4(M); if (Math.abs(v.x) > W + q.R || Math.abs(v.y) > W + q.R || v.z < -cam.far - q.R) continue
      // Leaves lie where level 1 has them only in level 1: with coarser ones a near crown would stand in its own shadow.
      const k = lod === 1 && (q.near[1].state !== 2 || q.near[1].d > 1.3) ? 2 : lod, r = s.at.get(`${q.n}|${k}`); if (r) { o._multiDrawStarts[n] = r.i * 4; o._multiDrawCounts[n++] = s.group === 'leaves1' ? Math.floor(r.ni / 9) * 6 : r.ni }
    }
    o._multiDrawCount = n
  }
  /** How fine the leaves are: full, young or none, see LEAVES. */
  get leaves(): Leaves { const f = this.ctx.flags.get('leaves'); return f === 'full' || f === 'young' || f === 'none' ? f : LEAVES }
  /** Crowns of up to a few thousand leaves can show them singly for longer; from 30,000 leaves on a tree changes over like all others. */
  private keep(t: QuadTree): number { if (this.leaves === 'none') return 1; const K = this.index.kinds[t.key], n = K.lai * Math.PI * t.r ** 2 / (K.leaf.len ** 2 * .5 * K.leaf.cover), k = Math.min(3.2, Math.max(1, Math.sqrt(30000 / Math.max(n, 1)))); return this.leaves === 'young' && k <= YOUNG ? 1 : k }
  private small(q: Tree): boolean { return this.leaves === 'full' || q.keep > YOUNG }
  /** Young trees: few leaves, quick to fetch, and worst to look at without them. */
  private isYoung(t: QuadTree): boolean { const K = this.index.kinds[t.key]; return K.lai * Math.PI * t.r ** 2 / (K.leaf.len ** 2 * .5 * K.leaf.cover) < 17500 }
  private zoom(c: THREE.PerspectiveCamera): number { return Math.min(3.2, Math.max(.6, Math.tan(31 * Math.PI / 180) / Math.tan(c.fov / 2 * Math.PI / 180))) }

  update(): void {
    this.look.frame.value = this.frame++ % 64; this.look.season(); this.ticks.shift()?.(); if (this.first && this.opened) this.first = false; if (this.opened && !this.whole && !this.fetching && this.frame % 60 === 0) void this.others(); 
    let phase = ''; for (const k of this.kinds) { const c = this.look.cover(k); this.covers.set(k, c); phase += +(c > 0) + 2 * +(c < .8) }
    let bareNow = false; for (const c of this.covers.values()) if (c < BARE) bareNow = true; for (const S of [this.stores, this.late]) for (const s of Object.values(S)) if (s!.deep) s!.deep.visible = bareNow && s!.mesh.visible
    if (phase !== this.phase) { this.phase = phase; this.dirty = true; this.version++; for (const S of [this.stores, this.late]) for (const s of Object.values(S)) if (s!.shade) s!.shade.count = this.version }      // other parts throw shadows now
    if (!this.asked) { this.asked = 'built'; const e = this.ctx.camera.position; void this.forest(this.opened || Math.hypot(e.x - 56, e.z + 205) > 40) }
    // half a megabyte a frame, so that no frame waits for the card: one big piece, or as many small ones as fit (a young tree is two dozen of them); more while the first picture is being made
    for (let k = this.first ? 14 : 12, left = this.first ? Infinity : CHUNK; k > 0 && this.jobs.length; k--) {
      const j = this.jobs[0], b = (j.run[0] as any)?.bytes ?? 0; if (b > left) break; left -= b; j.run.shift()?.(); this.stats.uploads++; if (!j.run.length) { this.jobs.shift(); j.done() } }
    if (!this.stores.bark) return
    const cam = this.ctx.camera, L = this.last, e = cam.matrixWorld.elements; cam.updateMatrixWorld(); let same = !this.dirty && !(this.again && this.frame > this.again); for (let i = 0; i < 16; i++) if (L[i] !== e[i]) { same = false; L[i] = e[i] } if (L[16] !== cam.fov || L[17] !== cam.aspect) { L[16] = cam.fov; L[17] = cam.aspect; same = false } if (same) return
    this.dirty = false; this.again = 0; this.frustum.setFromProjectionMatrix(this.pm.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse), (cam as any).coordinateSystem, (cam as any).reversedDepth)
    const z = this.zoom(cam), B = this.bands.map((b, i) => b * z * this.detail[i]), N = this.trees.length, D = this.look.data.image.data as unknown as Float32Array, st = this.stats; st.drawn = [0, 0, 0, 0]; const wants: [Tree, 0 | 1][] = []; let changed = false; this.seen.length = 0
    for (const q of this.trees) {
      const dx = q.pos.x - cam.position.x, dz = q.pos.z - cam.position.z, dy = cam.position.y < q.pos.y ? q.pos.y - cam.position.y : Math.max(0, cam.position.y - q.pos.y - q.t.h), d = q.d = Math.sqrt(dx * dx + dy * dy + dz * dz), size = Math.min(1.2, Math.max(.6, Math.max(q.t.h, 2 * q.t.r) / 16))
      const near0 = size * q.keep, sizes = [near0, Math.max(size, .85, near0 * .36), Math.max(size, .85)], k = B.map((b, i) => smooth(b * sizes[i] * .86, b * sizes[i] * 1.14, d)), f = [1 - k[0], k[0] * (1 - k[1]), k[1] * (1 - k[2]), k[2]], ok = (i: number) => i > 1 || q.near[i].state === 2; q.near[0].d = d / (B[0] * near0); q.near[1].d = d / (B[1] * sizes[1])
      // near levels are asked for ahead of need; a young tree goes straight to its leaves
      for (const i of [0, 1] as const) if (!(i === 1 && q.keep > YOUNG && q.near[0].d < .9 && q.near[0].state !== 0) && q.near[i].d < (i ? 1.25 : 1.45) && q.near[i].state === 0) wants.push([q, i])
      let a = -1, b = -1; for (let i = 0; i < 4; i++) if (f[i] > 0) { if (a < 0) a = i; else b = i } const w = a < 0 ? 1 : f[a]; if (a < 0) a = 3; let ra = a, rb = b < 0 ? a : b; while (!ok(ra)) ra++; while (!ok(rb)) rb++
      const o0 = ra === 0 ? (rb === 0 ? 1 : w) : HIDE, out = [o0, HIDE, HIDE, HIDE]; if (ra === rb) out[ra] = 1; else { out[ra] = w; out[rb] = w - 1 }
      for (let i = 0; i < 4; i++) if (out[i] !== q.fade[i]) { q.fade[i] = out[i]; D[(3 * N + q.n) * 4 + i] = out[i]; changed = true }
      this.ball.center.copy(q.mid); this.ball.radius = q.R; if (this.frustum.intersectsSphere(this.ball)) { this.seen.push(q); for (let i = 0; i < 4; i++) if (out[i] !== HIDE) st.drawn[i]++ }
    }
    // the nearest first, two at a time; level 1 before level 0, which stands in for it
    if (this.busy < (this.leaves === 'none' ? 2 : 3) && wants.length) { const cost = ([q, i]: [Tree, 0 | 1]) => q.near[i].d + (i || q.young ? 0 : .4) - (q.young ? .6 : 0) + (this.seen.includes(q) ? 0 : 2), W = this.opened ? wants : wants.filter(w => this.seen.includes(w[0])); W.sort((a, b) => cost(a) - cost(b)); for (const w of W) if (this.busy < (this.leaves === 'none' ? 2 : 3)) void this.want(...w) }
    if (wants.some(([q, i]) => q.near[i].state === 0)) this.again = this.frame + 45      // somebody is still without: ask again although the camera may stand still
    if (changed) this.look.data.needsUpdate = true
  }
  dispose(): void { for (const w of this.workers) w.terminate(); for (const s of [...Object.values(this.stores), ...Object.values(this.late)]) s!.dispose(); this.root.removeFromParent() }
}

/** For trees.ts: the same trees without those that this module draws. */
/** Entries of the general tree list that photographs disprove, as east,north in decimetres: three thin conifers against the south wall of Tjaden Hall (bare wall in photograph 2651 of 2010 and in the client's views of 2019; the lidar has ground or a low shrub there). */
const WRONG = ['-147,3575', '-393,3564', '-315,3566', '-222,1758', '-384,1995', '-298,1148']
export function withoutQuad(T: TreeSet, index: QuadIndex | null): TreeSet {
  if (!index?.trees.length) return T
  const keep: number[] = [], start = new Uint32Array(T.start.length), gone = new Set(index.trees.map(q => `${Math.round(q.at[0] * 10)},${Math.round(q.at[1] * 10)}`).concat(WRONG)), nc = T.start.length - 1
  for (let c = 0; c < nc; c++) { start[c] = keep.length; for (let i = T.start[c]; i < T.start[c + 1]; i++) if (!gone.has(`${Math.round(T.x[i] * 10)},${Math.round(-T.z[i] * 10)}`)) keep.push(i) } start[nc] = keep.length
  const out: any = { ...T, n: keep.length, start }
  for (const [k, v] of Object.entries(T) as [string, any][]) { if (!ArrayBuffer.isView(v) || k === 'start') continue; const a = v as Float32Array, m = a.length / T.n; if (m !== 1 && m !== 4) continue; const b = new (a.constructor as any)(keep.length * m); for (let q = 0; q < keep.length; q++) for (let g = 0; g < m; g++) b[q * m + g] = a[keep[q] * m + g]; out[k] = b }
  return out
}
/** Trees that would stand inside a building: walls and roof edges that the lidar list took for trees. McGraw's south-west corner and west wall, Morrill's west wall. They must not come back from the general forest either, see WRONG. */
const INSIDE = ['w0222n1758', 'w0384n1995', 'w0298n1148']
let indexP: Promise<QuadIndex | null> | undefined
/** The list of quad trees, or null (none made yet, or ?quadtrees=0). */
export function quadIndex(ctx: Ctx): Promise<QuadIndex | null> { return indexP ??= ctx.flags.get('quadtrees') === '0' ? Promise.resolve(null) : ctx.assets.json<QuadIndex>(INDEX).then(j => ({ ...j, trees: j.trees.filter(t => !INSIDE.includes(t.id)) })).catch(() => null) }
/** Resolves to null when there are no quad trees on this machine. */
export async function loadQuadTrees(ctx: Ctx): Promise<QuadTrees | null> { const j = await quadIndex(ctx); if (!j?.trees?.length) return null; const q = new QuadTrees(ctx, j); (globalThis as any).__quad = q; return q }
