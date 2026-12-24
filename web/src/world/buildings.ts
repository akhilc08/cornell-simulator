// Every building of the core that is not a hand-made landmark. Tiles of 250 m hold recipes (gen/buildings, made by geo/buildings/facades);
// workers turn them into geometry at the detail the distance asks for: blocks of tiles far away, 250 m tiles nearer, 125 m cells in the middle, 62 m cells up close.
import * as THREE from 'three'
import type { Ctx, Quality, WorldModule } from '../core/types'
import { createArchMaterials, type ArchMaterials } from '../core/arch-material'

interface Node { key: string; cell: string; lod: number; x: number; y: number; size: number; box: THREE.Box3; kids: Node[]; group: THREE.Group | null; state: 0 | 1 | 2; used: number; tris: number; /** the same quarter as massing, for when only a neighbour is near */ alt?: Node }
interface Tile { key: string; i: number; j: number; n: number; state: 0 | 1 | 2; root: Node; cx: number; cy: number; cz: number; w: number; far: boolean; block: Block; bad?: boolean }
/** Tiles that are drawn together while they are far away. on: which of them, one letter each. */
interface Block { x: number; y: number; w: number; tiles: Tile[]; state: 0 | 1 | 2; on: string; parts: { mesh: THREE.BatchedMesh; ids: number[] }[]; group: THREE.Group | null; seen: string; probes: Probe[] }
/** An invisible box round a far tile: did it leave a pixel in the picture? */
interface Probe { mesh: THREE.Mesh; q: WebGLQuery | null; state: 0 | 1 | 2; none: number; out: boolean; turn: number }

/** distance in metres below which a node is replaced by its four children: whole tile -> LOD1 cells, LOD1 cell -> LOD0 cells */
const REACH: Record<Quality, [number, number]> = { low: [220, 45], medium: [330, 70], high: [430, 95], ultra: [650, 150] }
/** Beyond this a house is a few pixels high and drawn from the block's own geometry (lod 3). */
const FAR: Record<Quality, number> = { low: 450, medium: 600, high: 800, ultra: 1200 }
/** Tiles along a block's side, and the height its positions are counted from. */
const SIDE = 3, BLOCK_Z = 240
const KEEP = 20000

let ctx: Ctx, mats: ArchMaterials, signMat: THREE.MeshStandardMaterial | null = null, index: any, reach = REACH.high, away = FAR.high, frame = 0, jobs = 0, nextId = 1
const tiles = new Map<string, Tile>(), workers: Worker[] = [], waiting = new Map<number, Node>(), blocks = new Map<string, Block>(), asked = new Map<number, Block>(), root = new THREE.Group(), queue: { n: Node; d: number }[] = [], stats = { ms: 0, built: 0, tris: 0, bad: [] as string[] }
const names = new Map<string, { slug: string; name: string }>()

function node(t: Tile, cell: string, lod: number, x: number, y: number, size: number): Node { return { key: t.key, cell, lod, x, y, size, box: new THREE.Box3(new THREE.Vector3(x, -1e3, -y - size), new THREE.Vector3(x + size, 1e3, -y)), kids: [], group: null, state: 0, used: 0, tris: 0 } }

function geometry(a: Record<string, any>, item: Record<string, [number, boolean]>): THREE.BufferGeometry {
  const g = new THREE.BufferGeometry()
  for (const [k, [n, norm]] of Object.entries(item)) g.setAttribute(k, new THREE.BufferAttribute(a[k], n, norm))
  g.setIndex(new THREE.BufferAttribute(a.index, 1)); g.computeBoundingSphere(); g.computeBoundingBox(); return g
}

function receive(e: MessageEvent): void {
  const m = e.data
  if (m.t === 'error') { console.error('[buildings]', m.key ?? '', m.error); if (m.id) { waiting.delete(m.id); asked.delete(m.id); jobs-- } return }
  if (m.t === 'far') { arrive(m); return }
  if (m.t === 'tile') {
    const t = tiles.get(m.key)!; t.state = 2; t.root.box.min.y = m.z0 - 4; t.root.box.max.y = m.z1 + 2; t.cz = Math.round(m.z0); const X = index.origin[0] + t.i * index.tile, Y = index.origin[1] + t.j * index.tile
    for (const s of m.solid) {
      let big: [number, number][] | null = null, area = 0
      for (const q of s.polys) { const poly: [number, number][] = []; for (let i = 0; i < q.p.length; i += 2) poly.push([X + q.p[i], -(Y + q.p[i + 1])]); ctx.addCollider({ poly, y0: q.y0, y1: q.y1 }); let a = 0; poly.forEach((p, i) => { const r = poly[(i + 1) % poly.length]; a += p[0] * r[1] - r[0] * p[1] }); if (Math.abs(a) > area) { area = Math.abs(a); big = poly } }
      const n = names.get(s.id); if (n && big) ctx.addPickable({ id: n.slug, name: n.name, poly: big, y0: s.z, y1: s.z + s.h })
    }
    return
  }
  const n = waiting.get(m.id)!; waiting.delete(m.id); jobs--; const t = tiles.get(n.key)!, g = new THREE.Group(); stats.ms += m.ms; stats.built++; if (m.bad) { stats.bad.push(m.bad); console.warn('[buildings]', m.bad) }
  if (m.o.index.length) { const x = new THREE.Mesh(geometry(m.o, { position: [3, false], normal: [4, true], uv: [2, false], color: [4, true], _matid: [1, false] }), mats.opaque); x.castShadow = x.receiveShadow = true; g.add(x); n.tris += m.o.index.length / 3 }
  if (m.g.index.length) { const x = new THREE.Mesh(geometry(m.g, { position: [3, false], normal: [4, true], uv: [2, false], uv1: [2, false], color: [4, true], _lights: [4, false], _frame: [4, true] }), mats.glass); x.receiveShadow = true; g.add(x); n.tris += m.g.index.length / 3 }
  if (m.x && signMat) { const x = new THREE.Mesh(geometry(m.x, { position: [3, false], normal: [4, true], uv: [2, false] }), signMat); x.receiveShadow = true; g.add(x); n.tris += m.x.index.length / 3 }
  g.position.set(t.cx, t.cz, -t.cy); g.name = `buildings ${n.key} ${n.cell || 'all'} lod${n.lod}`; g.visible = false; root.add(g); g.updateMatrixWorld(true); g.traverse(o => { o.matrixAutoUpdate = false }); n.group = g; n.state = 2; n.used = performance.now()
}

function arrive(m: any): void {
  const b = asked.get(m.id)!, g = new THREE.Group(); asked.delete(m.id); jobs--; stats.ms += m.ms; stats.built++; if (m.bad) { stats.bad.push(m.bad); console.warn('[buildings]', m.bad) }
  const add = (a: any, item: Record<string, [number, boolean]>, mat: THREE.Material, at: number[], cast: boolean) => {
    if (!a.index.length) return
    const x = new THREE.BatchedMesh(b.tiles.length, a.position.length / 3, a.index.length, mat), ids: number[] = []; x.sortObjects = false; x.castShadow = cast; x.receiveShadow = true
    b.tiles.forEach((_, i) => {                                               // one instance for each tile, so that each can stay away by itself
      if (at[i + 1] === at[i]) { ids.push(-1); return } const ix = a.index.subarray(at[i], at[i + 1]); let lo = Infinity, hi = 0; for (const v of ix) { if (v < lo) lo = v; if (v > hi) hi = v }
      const part: any = {}; for (const [k, [n]] of Object.entries(item)) part[k] = a[k].subarray(lo * n, (hi + 1) * n); part.index = ix.map((v: number) => v - lo); const one = geometry(part, item), id = x.addInstance(x.addGeometry(one)); x.setVisibleAt(id, false); ids.push(id); one.dispose()
    })
    x.computeBoundingSphere(); x.computeBoundingBox(); g.add(x); b.parts.push({ mesh: x, ids })
  }
  add(m.o, { position: [3, false], normal: [4, true], uv: [2, false], color: [4, true], _matid: [1, false] }, mats.opaque, m.ro, true); add(m.g, { position: [3, false], normal: [4, true], uv: [2, false], uv1: [2, false], color: [4, true], _lights: [4, false], _frame: [4, true] }, mats.glass, m.rg, false)
  g.position.set(b.x, BLOCK_Z, -b.y); g.name = `buildings block ${b.tiles[0].key} lod3`; g.visible = false; root.add(g); g.updateMatrixWorld(true); g.traverse(o => { o.matrixAutoUpdate = false }); b.group = g; b.state = 2; b.on = ''
}
/** Draws just these tiles of a block, but for those that stand behind something. */
function choose(b: Block, on: string): void {
  if (!b.group) return; let now = ''; for (let i = 0; i < on.length; i++) now += on[i] === '1' && !b.probes[i]?.out ? '1' : '0'
  b.seen = on; if (b.on === now) return; b.on = now; b.group.visible = now.includes('1')
  for (const p of b.parts) p.ids.forEach((id, i) => { if (id >= 0) p.mesh.setVisibleAt(id, now[i] === '1') })
}
const TURN = 8, frustum = new THREE.Frustum(), M4 = new THREE.Matrix4(); let tick = 0
let boxMat: THREE.MeshBasicMaterial, boxGeo: THREE.BoxGeometry
/** A few boxes a frame, each tile every eighth: hidden twice running, it is left out; one pixel, or a turn of the head, and it is back. */
function look(b: Block): void {
  if (!b.group) return; const gl = ctx.renderer.getContext() as WebGL2RenderingContext, T_ = gl.ANY_SAMPLES_PASSED_CONSERVATIVE
  b.tiles.forEach((t, i) => {
    let p = b.probes[i]
    if (!p) {
      const mesh = new THREE.Mesh(boxGeo, boxMat), B = t.root.box; B.getCenter(mesh.position); B.getSize(mesh.scale); mesh.scale.addScalar(6); mesh.name = 'buildings probe'; mesh.renderOrder = 40; mesh.updateMatrixWorld(true); mesh.matrixAutoUpdate = false; mesh.raycast = () => {}; mesh.visible = false; root.add(mesh); p = b.probes[i] = { mesh, q: null, state: 0, none: 0, out: false, turn: (t.i * 3 + t.j * 5) % TURN }; const P = p
      mesh.onBeforeRender = (_r, _s, c) => { if (c === ctx.camera && P.state === 0) { P.q ??= gl.createQuery(); gl.beginQuery(T_, P.q!); P.state = 1 } }; mesh.onAfterRender = () => { if (P.state === 1) { gl.endQuery(T_); P.state = 2 } }
    }
    if (p.state === 2 && gl.getQueryParameter(p.q!, gl.QUERY_RESULT_AVAILABLE)) { p.state = 0; p.none = gl.getQueryParameter(p.q!, gl.QUERY_RESULT) ? 0 : p.none + 1; p.out = p.none > 1 }
    const view = b.seen[i] === '1' && frustum.intersectsBox(t.root.box); if (!view) { p.none = 0; p.out = false }
    p.mesh.visible = view && p.state === 0 && (tick + p.turn) % TURN === 0
  })
}

function ask(n: Node, d: number): void { if (n.state === 0) { n.state = 1; queue.push({ n, d }) } }
function pump(): void {
  nodes(); for (const b of blocks.values()) if (jobs < workers.length * 2 && b.state === 0 && b.tiles.some(t => t.far) && b.tiles.every(t => t.state === 2 || t.bad)) { b.state = 1; const id = nextId++; asked.set(id, b); jobs++; workers[b.w].postMessage({ t: 'far', id, cz: BLOCK_Z, keys: b.tiles.map(t => [t.key, b.x - index.origin[0] - t.i * index.tile, b.y - index.origin[1] - t.j * index.tile]) }) }
}
function nodes(): void {
  if (!queue.length) return; queue.sort((a, b) => a.d - b.d || a.n.lod - b.n.lod)
  while (queue.length && jobs < workers.length * 2) { const i = queue.findIndex(q => tiles.get(q.n.key)!.state === 2); if (i < 0) return; const { n } = queue.splice(i, 1)[0], t = tiles.get(n.key)!, id = nextId++; waiting.set(id, n); jobs++; workers[t.w].postMessage({ t: 'build', id, key: n.key, cell: n.cell, lod: n.lod, cx: t.cx - index.origin[0] - t.i * index.tile, cy: t.cy - index.origin[1] - t.j * index.tile, cz: t.cz }) }
}

const v = new THREE.Vector3()
function show(n: Node, on: boolean): void { if (n.group) n.group.visible = on }
function hideAll(n: Node): void { show(n, false); if (n.alt) show(n.alt, false); n.kids.forEach(hideAll) }
/** Shows the finest level that is wanted and complete. Returns false while nothing can be drawn for this node. */
function pick(t: Tile, n: Node): boolean {
  n.used = performance.now(); const d = n.box.distanceToPoint(ctx.camera.position), want = n.lod === 2 ? reach[0] : n.lod === 1 ? reach[1] : 0, split = want > 0 && d < want * (n.kids.length && n.kids[0].group?.parent && !n.group?.visible ? 1.08 : 1)
  if (split) {
    if (!n.kids.length) { const h = n.size / 2, a = n.lod === 2 ? 2 : 4; for (let j = 0; j < 2; j++) for (let i = 0; i < 2; i++) { const x = n.x + i * h, y = n.y + j * h, ci = Math.round((x - t.root.x) / (index.tile / a)), cj = Math.round((y - t.root.y) / (index.tile / a)), k = node(t, (a === 2 ? 'a' : 'b') + (cj * a + ci), n.lod - 1, x, y, h); k.box.min.y = t.root.box.min.y; k.box.max.y = t.root.box.max.y; if (a === 2) { k.alt = node(t, k.cell, 2, x, y, h); k.alt.box = k.box } n.kids.push(k) } }
    // Only the quarters that are near themselves get finer.
    const best = n.kids.map(k => k.alt && k.box.distanceToPoint(ctx.camera.position) > reach[0] * (k.alt.group?.visible ? 1 : 1.08) ? k.alt : k)
    for (const k of best) ask(k, k.box.distanceToPoint(ctx.camera.position))
    if (best.every(k => k.state === 2)) { show(n, false); n.kids.forEach((k, i) => { if (best[i] === k) { if (k.alt) show(k.alt, false); pick(t, k) } else { show(k, false); k.kids.forEach(hideAll); show(best[i], true); best[i].used = n.used } }); return true }
  }
  n.kids.forEach(hideAll); if (n.state === 0) ask(n, d); show(n, true); return n.state === 2
}
function forget(k: Node, now: number): void { if (k.group && !k.group.visible && now - k.used > KEEP) { k.group.traverse((o: any) => o.geometry?.dispose()); root.remove(k.group); k.group = null; k.state = 0; k.tris = 0 } }
function sweep(n: Node, now: number): void { for (const k of n.kids) { sweep(k, now); forget(k, now); if (k.alt) forget(k.alt, now) } }

function blockOf(i: number, j: number, worker: () => number): Block {
  const a = Math.floor(i / SIDE), c = Math.floor(j / SIDE), key = `${a}_${c}`; let b = blocks.get(key)
  if (!b) blocks.set(key, b = { x: index.origin[0] + (a + .5) * SIDE * index.tile, y: index.origin[1] + (c + .5) * SIDE * index.tile, w: worker(), tiles: [], state: 0, on: '', parts: [], group: null, seen: '', probes: [] }); return b
}

const mod: WorldModule = {
  name: 'buildings',
  async load(c, progress) {
    ctx = c; reach = REACH[c.quality]; away = FAR[c.quality]; root.name = 'buildings'; c.scene.add(root)
    const [ix, heroes, m] = await Promise.all([c.assets.json('buildings/index.json'), c.assets.exists('heroes/manifest.json').then(y => y ? c.assets.json('heroes/manifest.json') : { heroes: {} }).catch(() => ({ heroes: {} })), createArchMaterials(c)])
    index = ix; mats = m; boxGeo = new THREE.BoxGeometry(); boxMat = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false, transparent: true }); boxMat.name = 'buildings-probe'; const hide: string[] = c.flags.get('heroes') === '0' ? [] : Object.values<any>(heroes.heroes ?? {}).flatMap(h => (h.osm ?? []).map((x: any) => String(x).replace(/\D/g, "")))
    for (const [id, slug, name] of ix.named) names.set(id, { slug, name })
    const nw = Math.max(1, Math.min(4, (navigator.hardwareConcurrency || 4) - 2)); for (let i = 0; i < nw; i++) { const w = new Worker(new URL('./buildings/worker.ts', import.meta.url), { type: 'module' }); w.onmessage = receive; w.onerror = e => console.error('[buildings] worker', e.message, e.filename, e.lineno); w.postMessage({ t: 'init', size: ix.tile, hidden: hide, signs: ix.signs }); workers.push(w) }
    if (ix.signs?.length) await c.assets.ktx2('buildings/signs.ktx2').then(tx => { const q = new THREE.MeshStandardMaterial({ map: tx, emissiveMap: tx, emissive: 0x000000, roughness: .45 }); q.name = 'shop-signs'; signMat = c.shade(q, { snow: 0 }) }).catch(e => console.warn(e.message))
    const p = c.camera.position; let k = 0
    for (const [i, j, n] of ix.tiles) { const key = `${i}_${j}`, x = ix.origin[0] + i * ix.tile, y = ix.origin[1] + j * ix.tile, t: any = { key, i, j, n, state: 0, far: false, cx: x + ix.tile / 2, cy: y + ix.tile / 2, cz: 0, w: 0 }; t.block = blockOf(i, j, () => k++ % nw); t.w = t.block.w; t.block.tiles.push(t); t.root = node(t, '', 2, x, y, ix.tile); tiles.set(key, t) }
    const list = [...tiles.values()].sort((a, b) => a.root.box.distanceToPoint(p) - b.root.box.distanceToPoint(p)); let done = 0
    const get = async (t: Tile) => { t.state = 1; const buf = await c.assets.bin(`buildings/t_${t.key}.bin`); workers[t.w].postMessage({ t: 'tile', key: t.key, buf }, [buf]); progress(Math.min(1, ++done / 40) * .6) }
    const run = (l: Tile[], n: number) => Promise.all(Array.from({ length: n }, async () => { for (;;) { const t = l.shift(); if (!t) return; await get(t).catch(e => { t.bad = true; console.warn(e.message) }) } }))
    // The neighbourhood first. The rest of the town follows behind the first picture: 150 files that nobody misses from the quad.
    const near = list.filter(t => t.root.box.distanceToPoint(p) < 450), rest = list.slice(near.length), first = [...near]; await run(near, 8); c.on('near', () => { void ((c.assets as any).rest?.() ?? Promise.resolve()).then(() => run(rest, 3)) })
    // first useful picture: every tile at its coarsest
    await new Promise<void>(ok => { const step = () => { let n = 0; for (const t of first) { if (t.state === 2) ask(t.root, t.root.box.distanceToPoint(p)); if (t.root.state === 2) n++ } pump(); progress(.6 + .4 * n / first.length); if (n >= first.length) ok(); else setTimeout(step, 8) }; step() })
    ;(window as any).__buildings = { stats, tiles, blocks, info }
  },
  update() {
    if (signMat) signMat.emissive.setScalar(120 * ctx.globals.uNight.value)                // cd/m2: a lit shop sign
    const now = performance.now(); const eye = ctx.camera.position; tick++; frustum.setFromProjectionMatrix(M4.multiplyMatrices(ctx.camera.projectionMatrix, ctx.camera.matrixWorldInverse), THREE.WebGLCoordinateSystem, ctx.renderer.capabilities.reversedDepthBuffer)
    for (const b of blocks.values()) {
      let on = ''
      for (const t of b.tiles) {
        if (t.state !== 2) { on += '0'; continue }
        t.far = t.root.box.distanceToPoint(eye) > away * (t.far ? 0.95 : 1)
        if (t.far && b.state === 2) { hideAll(t.root); on += '1' } else if (t.far && t.root.state !== 2) on += '0'      // its block is on the way
        else on += pick(t, t.root) || b.state !== 2 ? '0' : '1'                                                          // until the nearer level is there the far one stays
      }
      choose(b, on); look(b)
    }
    pump(); if (++frame % 240 === 0) for (const t of tiles.values()) { sweep(t.root, now); if (t.far && t.block.state === 2) forget(t.root, now) }
  },
  setQuality(q) { reach = REACH[q]; away = FAR[q] },
  pending() { return queue.length + jobs + [...tiles.values()].filter(t => t.state === 1).length },
}
/** what is on screen, for tools/shot --print '__buildings.info()' */
function info(): any { const o = { lod0: 0, lod1: 0, lod2: 0, lod3: 0, tris: 0, ms: Math.round(stats.ms), built: stats.built, bad: stats.bad.length }; const go = (n: Node) => { if (n.group?.visible) { (o as any)['lod' + n.lod]++; o.tris += n.tris } if (n.alt) go(n.alt); n.kids.forEach(go) }; for (const b of blocks.values()) if (b.group?.visible) { o.lod3++; for (const p of b.parts) for (let i = 0; i < (p.mesh as any)._multiDrawCount; i++) o.tris += (p.mesh as any)._multiDrawCounts[i] / 3 } for (const t of tiles.values()) go(t.root); return o }
void v
export default mod
