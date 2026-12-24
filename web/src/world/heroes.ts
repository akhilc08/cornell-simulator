// The hand-made landmarks (art/heroes/*.py, built by tools/hero). Everything here comes from gen/heroes/manifest.json.
//
// Four levels: lod0 with every joint and hinge, for people standing next to it; mid, the same construction without bevels; lod1 with flat windows; lod2 massing.
// All lod2 live in one batch, so the far campus costs two draw calls. The other levels stream in by distance (measured to the walls, corrected for the lens).
// A change of level is a dissolve: both levels share one dither pattern and every pixel shows exactly one of them. The shader variant with
// `discard` is only used while a building dissolves, because it costs hidden-surface removal on Apple chips.
import { sendGeometry } from '../core/uploads'
import { soon } from '../core/ahead'
import * as THREE from 'three'
import type { Ctx, Quality, Surface, WorldModule } from '../core/types'
import { createArchMaterials, type ArchMaterials } from '../core/arch-material'
import { usesAt, materialsSharp } from '../core/arch/near'
import { SHADOW_ONLY_LAYER } from '../core/shadows'
import type { Part } from './heroes/decode'
import { NightLights } from './heroes/lights'

type P2 = [number, number]
interface File { file: string; tris: number; kb: number }
/** p: the pin of the hands. glass: where the lit dial lies in front of (+) or behind (-) it, metres. */
interface Clock { p: number[]; n: number[]; up: number[]; r: number; hands: boolean; glow: boolean; glass?: number }
interface Lamp { p: number[]; power: number; warm: boolean; r?: number }
interface Info {
  name: string; osm: (number | string)[]; pos: number[]; box: [number[], number[]]; landmark?: boolean; foot?: P2[][]; hash?: string; lods: File[]; mid?: File
  colliders: { poly: P2[]; y0: number; y1: number }[]; walks: { poly: P2[]; surface: Surface; z?: number; plane?: number[] }[]; clocks: Clock[]; lamps: Lamp[]
}
/** One level of one building. state: 0 not there, 1 on its way, 2 ready, 3 broken. */
interface Level { f: File; reach: number; state: 0 | 1 | 2 | 3; meshes: THREE.BatchedMesh[]; seen: number; tris: number }
interface Hero { slug: string; i: Info; box: THREE.Box3; at: THREE.Vector3; lv: Level[]; cur: number; to: number; t: number; d: number; want: number }

/** Up to where lod0, mid and lod1 are shown. NOT metres on the ground: wish() compares them with distance x lens / DETAIL. Only at quality high and a 50 degree lens they are metres. With the walking lens (68 degrees)
 *  one has to divide by 1.45 at high and by 3.2 at low, which is what steps 4 to 6 of the ladder use: there 75 is 23 m, 110 is 34 m, 230 is 71 m, 850 is 265 m. */
const REACH = [75, 230, 850], REACH_NO_MID = [110, 850]
const DETAIL: Record<Quality, number> = { low: .45, medium: .7, high: 1, ultra: 1.5 }
/** Triangles that all lod0 and mid together may take in the picture. The farthest step down when it gets too much. */
const BUDGET: Record<Quality, number> = { low: 5e5, medium: 1.1e6, high: 2.2e6, ultra: 4.5e6 }
const FADE = .45, KEEP = 25, LOADS = 4, COARSE_TEXEL = .3        // seconds, seconds, at a time, metres per shadow texel from which lod2 casts for everybody

let ctx: Ctx, mats: ArchMaterials, detail = 1, budget = BUDGET.high, frame = 0, flying = 0, nextId = 1, worker: Worker
const root = new THREE.Group(), heroes: Hero[] = [], waiting = new Map<number, { ok: (p: Part[]) => void; no: (e: Error) => void }>(), dither = { value: 0 }
const hands: { h: THREE.Object3D; m: THREE.Object3D }[] = []
let far: { o: THREE.BatchedMesh; g: THREE.BatchedMesh } | null = null, night: NightLights | null = null, hour = 16.9
const v = new THREE.Vector3(), v4 = new THREE.Vector4(), M = new THREE.Matrix4(), fr = new THREE.Frustum()

// ------------------------------------------------------------------ dissolve
/** Adds the dissolve to a shared material. Only batches with a colour get it (USE_COLOR_ALPHA), everybody else's program stays as it was. alpha > 0: share of pixels shown; < 0: the other share. */
function dissolve(m: THREE.Material): void {
  const a = m as any; if (a.userData.dissolve) return; a.userData.dissolve = true
  const base = a.onBeforeCompile, key = a.customProgramCacheKey
  const hook = (s: any, r: any) => {
    base.call(m, s, r); s.uniforms.uHeroFrame = dither
    s.fragmentShader = s.fragmentShader.replace('#include <color_pars_fragment>', '#include <color_pars_fragment>\nuniform float uHeroFrame;')
      .replace('#include <color_fragment>', '#include <color_fragment>\n#ifdef USE_COLOR_ALPHA\ndiffuseColor.a = 1.;\n#endif')
      .replace('#include <aomap_fragment>', `#include <aomap_fragment>
#ifdef USE_COLOR_ALPHA
  /* last, when every texture has been read: a discard leaves the derivatives of the pixels beside it undefined */
  { float f = vColor.a, n = fract(52.9829189 * fract(dot(gl_FragCoord.xy + 5.588238 * uHeroFrame, vec2(.06711056, .00583715)))); if (f >= 0. ? n >= f : n < -f) discard; }
#endif`)
  }
  Object.defineProperty(m, 'onBeforeCompile', { configurable: true, get: () => hook, set: () => {} })
  Object.defineProperty(m, 'customProgramCacheKey', { configurable: true, get: () => () => key.call(m) + '|dissolve', set: () => {} })
  m.needsUpdate = true
}
/** 1 = all there, plain shader. Otherwise see dissolve(). */
function setFade(l: Level, f: number): void {
  for (const m of l.meshes as any[]) {
    m.visible = f !== 0
    if (f === 1) { m._colorsTexture = null; continue }
    m._colorsTexture = m.userData.fade ?? null; m.setColorAt(0, v4.set(1, 1, 1, f)); m.userData.fade = m._colorsTexture
  }
  if ((l as any).caster) (l as any).caster.visible = f !== 0
}

// ------------------------------------------------------------------ loading
function unpack(buf: ArrayBuffer): Promise<Part[]> { const id = nextId++; return new Promise((ok, no) => { waiting.set(id, { ok, no }); worker.postMessage({ id, buf }, [buf]) }) }
let dir = 'heroes'   // ?herodir=heroes-dev shows a modeller's staging folder instead
async function fetchParts(h: Hero, f: File): Promise<Part[]> { return unpack(await ctx.assets.bin(f.file.replace(/^heroes/, dir) + (h.i.hash ? '?v=' + h.i.hash : ''))) }

function geometry(p: Part): THREE.BufferGeometry {
  const g = new THREE.BufferGeometry(); for (const [k, a] of Object.entries(p.attrs)) g.setAttribute(k, new THREE.BufferAttribute(a.a, a.n, a.norm))
  g.setIndex(new THREE.BufferAttribute(p.index, 1)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(p.sphere[0], p.sphere[1], p.sphere[2]), p.sphere[3]); return g
}
/** One building, one level, one material. A batch of one, because batches carry the dissolve value. */
function single(h: Hero, p: Part, k: number, mat: THREE.Material): THREE.BatchedMesh {
  mat.shadowSide = THREE.FrontSide     // the faces towards the sun throw the shadow. With the far ones, the edges of stones on a shaded wall lay in front of their own shadow and shone white
  // addGeometry() would copy every array and rewrite every index in a loop, two million of them for Lincoln Hall: 100 ms in one frame. A batch of one can use the arrays as they are, so it is set up with a stand-in of one triangle and then given the real ones.
  const g = geometry(p), stub = new THREE.BufferGeometry(); for (const [k, a] of Object.entries(g.attributes) as [string, THREE.BufferAttribute][]) stub.setAttribute(k, new THREE.BufferAttribute((a.array as any).slice(0, 3 * a.itemSize), a.itemSize, a.normalized)); stub.setIndex(new THREE.BufferAttribute(new Uint16Array(3), 1))
  const m = new THREE.BatchedMesh(1, 3, 3, mat), id = m.addGeometry(stub), info = (m as any)._geometryInfo[id]; m.addInstance(id)
  for (const [k, a] of Object.entries(g.attributes)) m.geometry.setAttribute(k, a); m.geometry.setIndex(g.index); Object.assign(info, { vertexStart: 0, vertexCount: p.count, reservedVertexCount: p.count, indexStart: 0, indexCount: p.index.length, reservedIndexCount: p.index.length, start: 0, count: p.index.length }); Object.assign(m as any, { _maxVertexCount: p.count, _maxIndexCount: p.index.length })
  m.sortObjects = false; m.perObjectFrustumCulled = false; m.boundingSphere = g.boundingSphere!.clone()
  for (const a of [...Object.values(m.geometry.attributes), m.geometry.index!] as any[]) a.onUpload(function (this: any) { this.array = new (this.array.constructor)(0) })   // the page's copy goes once the card has it
  m.userData.bounds = h.box      // in the world: after the upload the mesh no longer knows its own (core/hidden.ts)
  m.name = `hero ${h.slug} ${p.name} ${k}`; m.position.set(p.min[0], p.min[1], p.min[2]).add(h.at); m.scale.setScalar(p.scale); m.updateMatrix(); m.matrixAutoUpdate = false; m.castShadow = p.name === 'opaque' || p.name === 'glass'; m.receiveShadow = p.name !== 'indoor'; if (p.name === 'pane') m.renderOrder = 2; if (p.name === 'tint') m.renderOrder = 1.5; m.userData.shadow = { max: COARSE_TEXEL }; m.visible = false; root.add(m); m.updateMatrixWorld(true); return m
}
const says = (h: Hero, p: Part): void => usesAt(p.mats, { x: p.min[0] + h.at.x, y: p.min[1] + h.at.y, z: p.min[2] + h.at.z }, p.scale)
async function load(h: Hero, k: number): Promise<void> {
  const l = h.lv[k]; if (l.state) return; l.state = 1; flying++
  try { const parts = await fetchParts(h, l.f), own = await Promise.all(parts.map(p => p.name === 'opaque' ? mats.dress(p.weather) : mats[p.name])); const made: THREE.BatchedMesh[] = []; for (const [i, p] of parts.entries()) { const m = single(h, p, k, own[i]); made.push(m); await sendGeometry(ctx.renderer, m.geometry) } await ctx.prepare(...made); for (const p of parts) says(h, p); if (k < last(h) - 1) await materialsSharp(parts.flatMap(p => p.mats.map(m => m[0]))); l.meshes = made; if ((k === 0 || (k === 1 && h.i.mid)) && (h.i as any).shadow) await caster(h, l); l.tris = parts.reduce((n, p) => n + p.index.length / 3, 0); l.state = 2; l.seen = now() } catch (e: any) { l.state = 3; console.warn(`[heroes] ${h.slug}: ${e.message}`) } finally { flying-- }
}
/** The light shape that throws the shadow of the finest level, and of the middle one where there is one: 20,000 triangles instead of half a million, every time a near shadow map is drawn. Without its file the level throws its own, as before. */
async function caster(h: Hero, l: Level): Promise<void> {
  try {
    const [p] = await fetchParts(h, (h.i as any).shadow), m = new THREE.Mesh(geometry(p), new THREE.MeshBasicMaterial({ side: THREE.DoubleSide })); m.name = `hero ${h.slug} shadow`; m.layers.set(SHADOW_ONLY_LAYER); m.castShadow = true; m.userData.shadow = { max: COARSE_TEXEL }
    m.position.set(p.min[0], p.min[1], p.min[2]).add(h.at); m.scale.setScalar(p.scale); m.updateMatrix(); m.matrixAutoUpdate = false; m.visible = false; root.add(m); m.updateMatrixWorld(true); (l as any).caster = m; for (const q of l.meshes) q.castShadow = false
  } catch (e: any) { console.warn(`[heroes] ${h.slug} shadow: ${e.message}`) }
}
function drop(l: Level): void {
  const c = (l as any).caster as THREE.Mesh | null; if (c) { root.remove(c); c.geometry.dispose(); (l as any).caster = null }
  for (const m of l.meshes as any[]) { root.remove(m); m.userData.fade?.dispose(); mats.undress(m.material); m.dispose() } l.meshes = []; l.state = 0 }
const now = () => performance.now() / 1000

/** All massing models in two batches, and one plain mesh that throws their shadows into the coarse maps. */
function buildFar(list: { h: Hero; parts: Part[] }[]): void {
  const sum = (n: string, f: (p: Part) => number) => list.reduce((s, q) => s + q.parts.filter(p => p.name === n).reduce((a, p) => a + f(p), 0), 0)
  const make = (n: 'opaque' | 'glass') => { const m = new THREE.BatchedMesh(heroes.length, Math.max(3, sum(n, p => p.count)), Math.max(3, sum(n, p => p.index.length)), n === 'glass' ? mats.glass : mats.opaque); m.name = 'heroes far ' + n; m.frustumCulled = false; m.castShadow = m.receiveShadow = true; m.userData.shadow = { max: COARSE_TEXEL }; m.matrixAutoUpdate = false; root.add(m); return m }
  const o = make('opaque'), g = make('glass'), P: number[] = [], I: number[] = []
  for (const h of heroes) for (const [m, n] of [[o, 'opaque'], [g, 'glass']] as const) {
    const p = list.find(q => q.h === h)?.parts.find(q => q.name === n)
    // Every hero gets the same number in both batches, with an empty triangle where it has no such part.
    const id = m.addInstance(p ? m.addGeometry(geometry(p)) : 0); if (!p) { m.setVisibleAt(id, false); (h as any)['no' + n] = true; continue }
    m.setMatrixAt(id, M.makeScale(p.scale, p.scale, p.scale).setPosition(p.min[0] + h.at.x, p.min[1] + h.at.y, p.min[2] + h.at.z))
    const b = P.length / 3, a = p.attrs.position; for (let i = 0; i < p.count; i++) for (let k = 0; k < 3; k++) P.push(a.a[i * a.n + k] * p.scale + p.min[k] + h.at.getComponent(k)); for (const i of p.index) I.push(b + i)
  }
  far = { o, g }
  const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); sg.setIndex(I)
  const s = new THREE.Mesh(sg, new THREE.MeshBasicMaterial({ side: THREE.DoubleSide })); s.name = 'heroes far shadow'; s.layers.set(SHADOW_ONLY_LAYER); s.castShadow = true; s.frustumCulled = false; s.userData.shadow = { min: COARSE_TEXEL }; s.matrixAutoUpdate = false; root.add(s)
}
function showFar(h: Hero, on: boolean): void { const id = heroes.indexOf(h); if (!(h as any).noopaque) far!.o.setVisibleAt(id, on); if (!(h as any).noglass) far!.g.setVisibleAt(id, on) }

// ------------------------------------------------------------------ which level, and getting there
const last = (h: Hero) => h.lv.length - 1
function wish(h: Hero, zoom: number): void {
  h.d = h.box.distanceToPoint(ctx.camera.position) * zoom / detail; h.want = last(h)
  for (let k = 0; k < last(h); k++) if (h.lv[k].state !== 3 && h.d < h.lv[k].reach * (h.i.landmark && k ? 1.35 : 1) * (h.cur <= k ? 1.12 : 1)) { h.want = k; break }
}
function begin(h: Hero, to: number): void { if (h.cur === last(h) || to === last(h)) showFar(h, true); h.to = to; h.t = 0 }
function step(h: Hero, dt: number): void {
  const L = last(h)
  if (h.to >= 0) {
    h.t = Math.min(1, h.t + dt / FADE); const t = h.t, a = h.cur, b = h.to
    // The massing model is never dissolved itself: it stands behind the finer one while that comes or goes.
    if (b !== L) setFade(h.lv[b], t >= 1 ? 1 : Math.max(t, 1e-3)); if (a !== L) setFade(h.lv[a], t >= 1 ? 0 : b === L ? 1 - t : -t)
    if (t >= 1) { if (a === L) showFar(h, false); h.cur = b; h.to = -1 }
    return
  }
  if (h.want === h.cur) return
  if (h.want === L || h.lv[h.want].state === 2) return begin(h, h.want)
  // The wanted level is still coming: take the best one on the way there.
  if (h.want < h.cur) { for (let k = h.want + 1; k < h.cur; k++) if (h.lv[k].state === 2) return begin(h, k) } else for (let k = h.want + 1; k <= L; k++) if (k === L || h.lv[k].state === 2) return begin(h, k)
}

/** Loads what is wanted or will be soon: what is in the picture first, coarse before fine. */
function fetchNext(): void {
  if (flying >= LOADS) return
  M.multiplyMatrices(ctx.camera.projectionMatrix, ctx.camera.matrixWorldInverse); fr.setFromProjectionMatrix(M, ctx.camera.coordinateSystem, (ctx.camera as any).reversedDepth)
  const q: { h: Hero; k: number; p: number }[] = []
  for (const h of heroes) for (let k = 0; k < last(h); k++) { const l = h.lv[k]; const near = Math.min(h.d, soon(h.box, ctx.camera.position) * (h.d / Math.max(.01, h.box.distanceToPoint(ctx.camera.position)))); if (l.state || near > l.reach * 1.3) continue; q.push({ h, k, p: near * (fr.intersectsBox(h.box) ? 1 : 3) + (k < h.want ? 400 : 0) + (last(h) - k) * 15 }) }
  q.sort((a, b) => a.p - b.p); for (const { h, k } of q) { if (flying >= LOADS) break; void load(h, k) }
}
function open(): number { let n = flying; for (const h of heroes) if (h.to >= 0 || (h.want !== h.cur && h.lv[h.want].state < 3)) n++; return n }

// ------------------------------------------------------------------ ground, walls, names
const inside = (p: P2[], x: number, y: number) => { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if ((p[i][1] > y) !== (p[j][1] > y) && x < ((p[j][0] - p[i][0]) * (y - p[i][1])) / (p[j][1] - p[i][1]) + p[i][0]) c = !c; return c }
function register(h: Hero, cells: Map<number, Info['walks']>): void {
  const i = h.i, flip = (p: P2[]) => p.map(([x, y]) => [x, -y] as P2); let big: P2[] | null = i.foot?.[0] ?? null, area = 0
  for (const c of i.colliders) { ctx.addCollider({ poly: flip(c.poly), y0: c.y0, y1: c.y1 }); let a = 0; c.poly.forEach((p, k) => { const q = c.poly[(k + 1) % c.poly.length]; a += p[0] * q[1] - q[0] * p[1] }); if (!i.foot?.length && Math.abs(a) > area) { area = Math.abs(a); big = c.poly } }
  ctx.addPickable({ id: h.slug, name: i.name, ...(big ? { poly: flip(big), y0: h.box.min.y, y1: h.box.max.y } : { box: h.box.clone() }) })
  for (const w of i.walks) { const X = w.poly.map(p => p[0]), Y = w.poly.map(p => p[1]); for (let a = Math.floor(Math.min(...X) / 8); a <= Math.floor(Math.max(...X) / 8); a++) for (let b = Math.floor(Math.min(...Y) / 8); b <= Math.floor(Math.max(...Y) / 8); b++) { const k = a * 65536 + b; (cells.get(k) ?? cells.set(k, []).get(k)!).push(w) } }
}

// ------------------------------------------------------------------ clocks (what glows at night: heroes/lights.ts)
/** A hand as a flat bar with a point, a waist and a counterweight, length 1 along +y, lying in the plane z = 0 to `t`. */
function hand(w: number, tip: number, tail: number, t: number): THREE.BufferGeometry {
  const s = new THREE.Shape(); s.moveTo(-w * .55, -tail); s.lineTo(w * .55, -tail); s.lineTo(w * .42, -tail * .3); s.absarc(0, 0, w * .95, -.6, .6 + Math.PI, false); s.moveTo(w * .5, 0); s.lineTo(w * .5, .62); s.lineTo(w * tip, .74); s.lineTo(0, 1); s.lineTo(-w * tip, .74); s.lineTo(-w * .5, .62); s.lineTo(-w * .42, -tail * .3); s.closePath()
  return new THREE.ExtrudeGeometry(new THREE.Shape([[-w * .5, -tail], [w * .5, -tail], [w * .36, -.02], [w * .5, .6], [w * tip, .73], [0, 1], [-w * tip, .73], [-w * .5, .6], [-w * .36, -.02]].map(p => new THREE.Vector2(p[0], p[1]))), { depth: t, bevelEnabled: false })
}
function clocks(): void {
  const all = heroes.flatMap(h => h.i.clocks.filter(c => c.hands).map(c => ({ h, c }))); if (!all.length) return
  const iron = ctx.shade(new THREE.MeshStandardMaterial({ color: 0x0b0c0d, roughness: .5, metalness: .3 }), { snow: 0 }), gh = hand(.085, 1.5, .24, .012), gm = hand(.05, 1.3, .22, .012), hub = new THREE.CylinderGeometry(.055, .055, .05, 20).rotateX(Math.PI / 2)
  for (const { h, c } of all) {
    const f = new THREE.Group(), n = new THREE.Vector3(c.n[0], c.n[2], -c.n[1]), up = new THREE.Vector3(c.up[0], c.up[2], -c.up[1]), x = new THREE.Vector3().crossVectors(up, n)
    f.matrixAutoUpdate = false; f.matrix.makeBasis(x, up, n).setPosition(h.at.x + c.p[0], h.at.y + c.p[2], h.at.z - c.p[1])
    const mk = (g: THREE.BufferGeometry, len: number, z: number) => { const o = new THREE.Mesh(g, iron); o.scale.set(c.r, c.r * len, 1); o.position.z = z; o.castShadow = o.receiveShadow = true; const p = new THREE.Group(); p.add(o); f.add(p); return p }
    const H = mk(gh, .56, .03), Mi = mk(gm, .86, .05), b = new THREE.Mesh(hub, iron); b.scale.set(c.r, c.r, 1); b.position.z = .045; f.add(b)
    f.name = `clock ${h.slug}`; root.add(f); hands.push({ h: H, m: Mi })
  }
  setHands()
}
function setHands(): void { const h = ((hour % 12) + 12) % 12, m = (hour - Math.floor(hour)); for (const q of hands) { q.h.rotation.z = -h / 12 * Math.PI * 2; q.m.rotation.z = -m * Math.PI * 2 } }

const mod: WorldModule = {
  name: 'heroes',
  async load(c, progress) {
    dir = c.flags.get('herodir') ?? 'heroes'; if (c.flags.get('heroes') === '0' || !(await c.assets.exists(dir + '/manifest.json'))) return
    ctx = c; detail = DETAIL[c.quality]; budget = BUDGET[c.quality]; root.name = 'heroes'; c.scene.add(root)
    const [man, m] = await Promise.all([c.assets.json<{ heroes: Record<string, Info> }>(dir + '/manifest.json'), createArchMaterials(c)]); mats = m; for (const q of [m.opaque, m.glass, m.pane, m.tint, m.indoor]) dissolve(q)
    worker = new Worker(new URL('./heroes/decode.ts', import.meta.url), { type: 'module' }); worker.onmessage = e => { const { id, parts, error } = e.data, w = waiting.get(id)!; waiting.delete(id); error ? w.no(new Error(error)) : w.ok(parts) }
    worker.onerror = e => { console.error('[heroes] worker', e.message); for (const w of waiting.values()) w.no(new Error('worker failed')); waiting.clear() }
    // Middle levels made by art/kit/mids.mjs. An entry counts only for the very build it was made from.
    const mids = await c.assets.json<Record<string, File & { hash: string }>>(dir + '/mids.json').catch(() => ({} as Record<string, File & { hash: string }>))
    for (const [slug, i] of Object.entries(man.heroes)) { const q = mids[slug]; if (!i.mid && q && q.hash === (i.hash ?? String(i.lods?.[0]?.tris))) i.mid = q }
    const only = c.flags.get('hero')?.split(','), cells = new Map<number, Info['walks']>()
    for (const [slug, i] of Object.entries(man.heroes)) {
      if (!i.lods?.length || (only && !only.includes(slug))) continue
      const at = new THREE.Vector3(i.pos[0], i.pos[2], -i.pos[1]), [a, b] = i.box, box = new THREE.Box3(new THREE.Vector3(at.x + a[0], at.y + a[2], at.z - b[1]), new THREE.Vector3(at.x + b[0], at.y + b[2], at.z - a[1]))
      const files = i.mid ? [i.lods[0], i.mid, i.lods[1], i.lods[2]] : i.lods, R = i.mid ? [(i.mid as any).from ?? REACH[0], REACH[1], REACH[2]] : REACH_NO_MID, h: Hero = { slug, i, at, box, lv: files.map((f, k) => ({ f, reach: R[k] ?? Infinity, state: 0, meshes: [], seen: 0, tris: 0 })), cur: files.length - 1, to: -1, t: 0, d: 1e9, want: files.length - 1 }
      heroes.push(h); register(h, cells)
    }
    c.addGround((x, z, from) => {
      const w = cells.get(Math.floor(x / 8) * 65536 + Math.floor(-z / 8)); if (!w) return null; let best: { y: number; surface: Surface } | null = null
      for (const q of w) if (inside(q.poly, x, -z)) { const y = q.z ?? q.plane![0] * x - q.plane![1] * z + q.plane![2]; if (y <= from && (!best || y > best.y)) best = { y, surface: q.surface } }
      return best
    })
    // First useful picture: every massing model, then the levels that the first camera asks for (but not the last hinge).
    let n = 0; const list = (await Promise.all(heroes.map(async h => { try { return { h, parts: await fetchParts(h, h.lv[last(h)].f) } } catch (e: any) { console.warn(`[heroes] ${h.slug}: ${e.message}`); return null } finally { progress(++n / heroes.length * .6) } }))).filter(q => q !== null)
    for (const h of heroes) h.lv[last(h)].state = 2
    for (const q of list) for (const p of q.parts) says(q.h, p)
    if (list.length) buildFar(list); else return
    clocks(); night = new NightLights(c, root, heroes.map(h => ({ slug: h.slug, at: h.at, clocks: h.i.clocks, lamps: h.i.lamps }))); c.on('time', (h: number) => { hour = h; setHands() }); hour = (window as any).__fa?.engine?.clock?.hour ?? +(c.flags.get('hour') ?? 16.9); setHands()
    const zoom = Math.tan(c.camera.fov * Math.PI / 360) / Math.tan(25 * Math.PI / 180), near = heroes.filter(h => { wish(h, zoom); return h.want < last(h) }).sort((a, b) => a.d - b.d).slice(0, 24); n = 0
    await Promise.race([Promise.all(near.map(async h => { await load(h, h.d < 110 ? Math.min(Math.max(h.want, last(h) - 2), last(h) - 1) : last(h) - 1); progress(.6 + .4 * ++n / near.length) })), new Promise(r => setTimeout(r, 9000))])
    ;(window as any).__heroes = { heroes, info }
  },
  update(c, dt) {
    if (!far) return
    const zoom = Math.tan(c.camera.fov * Math.PI / 360) / Math.tan(25 * Math.PI / 180), t = now(); dither.value = ++frame % 64
    for (const h of heroes) wish(h, zoom)
    // Too much at once: the farthest of the fine ones step down.
    const fine = heroes.filter(h => h.want < last(h) - 1).sort((a, b) => a.d - b.d); let sum = 0
    for (const h of fine) { sum += h.lv[h.want].f.tris; while (sum > budget && h.d * detail > 28 /* the building one stands at is never simplified */ && h.want < last(h) - 1) { sum -= h.lv[h.want].f.tris; h.want++; if (h.want < last(h) - 1) sum += h.lv[h.want].f.tris } }
    for (const h of heroes) { step(h, dt); for (const k of [h.cur, h.to, h.want]) if (k >= 0) h.lv[k].seen = t }
    fetchNext()
    if (frame % 120 === 0) for (const h of heroes) for (let k = 0; k < last(h); k++) { const l = h.lv[k]; if (l.state === 2 && t - l.seen > KEEP && h.d > l.reach * 1.5) drop(l) }
    const nt = Math.max(c.globals.uNight.value, 0.3 * c.globals.uDusk.value, 1 - THREE.MathUtils.smoothstep(c.globals.uSunDir.value.y, -.1, .03))
    if (night) { const T = heroes[night.towerIndex]; night.update(nt, !!T && (T.cur === last(T) || T.to === last(T))) }
  },
  setQuality(q) { detail = DETAIL[q]; budget = BUDGET[q] },
  pending: () => (far ? open() : 0),
}
/** What is on screen, for tools/shot --print '__heroes.info()' */
function info(): any { return { shown: heroes.map(h => `${h.slug} ${h.cur}/${last(h)} ${Math.round(h.d)} m`), loads: flying, tris: heroes.reduce((n, h) => n + (h.lv[h.cur].tris || h.lv[h.cur].f.tris), 0) } }
void v
export default mod
