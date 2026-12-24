// The places around the landmarks: paving laid stone by stone, kerbs, walls, beds, boards, racks and bins. Built by art/sites/*.py, notes in docs/notes/sites.md.
// A place is a few cells of about 40 m with three levels each, a card (what can be walked on), and a list of repeated things. Everything streams with distance.
import * as THREE from 'three'
import { pace17, soon } from '../core/ahead'
import { breather } from '../core/uploads'
import type { Ctx, Quality, WorldModule } from '../core/types'
import { createArchMaterials, type ArchMaterials } from '../core/arch-material'
import { idsOf, usesMaterials, materialsSharp } from '../core/arch/near'
import { loadGround, type GroundData } from './terrain/ground-data'
import { GROUND_LAYER } from './plants/grass-ground'
import type { Box6, CellInfo, PartInfo, PlaceInfo, SiteIndex } from './sites/format'
import { cutPieces, cutTileSoon, type CutPiece } from './sites/cut'
import { Walk } from './sites/walk'
import { Parts, bake } from './sites/parts'
import { albedoOf, cardMaterial, decalMaterial, printMaterial } from './sites/extras'

/** Metres to a cell: every joint, flat stones, only what stands up. */
const REACH: Record<Quality, [number, number, number]> = { low: [16, 70, 260], medium: [26, 110, 420], high: [38, 150, 700], ultra: [60, 210, 1100] }
/** The place itself (card, walls to bump into, repeated things) is fetched this far away. */
const FETCH = 420, KEEP = 25000, DROP = 0.16

interface Level { state: 0 | 1 | 2 | 3; group: THREE.Group | null; used: number; drape?: { geo: THREE.BufferGeometry; up: Float32Array }[] }
interface Cell { info: CellInfo; box: THREE.Box3; lv: Level[]; want: number }
interface Place { slug: string; box: THREE.Box3; v: string; state: 0 | 1 | 2 | 3; info: PlaceInfo | null; cells: Cell[]; cut: CutPiece[]; shift: ((x: number, y: number) => number) | null; root: THREE.Group; walk: Walk | null }

let ctx: Ctx, arch: ArchMaterials, ground: GroundData | null = null, parts: Parts, quality: Quality = 'high', only: string[] | null = null
const places: Place[] = [], root = new THREE.Group(), last = new THREE.Vector3(1e9, 0, 0), cutBy = new WeakMap<THREE.BufferGeometry, Set<string>>()
let flight = 0, tick = 0, stale = true, land: THREE.Object3D | undefined   // the terrain, looked up once

const box3 = (b: Box6) => new THREE.Box3(new THREE.Vector3(b[0], b[2], -b[4]), new THREE.Vector3(b[3], b[5], -b[1]))
const tag = (file: string, v: string) => `sites/${file}?${v}`

async function material(mesh: string, p: { print?: string; decal?: string }): Promise<THREE.Material> {
  if (mesh === 'glass') return arch.glass
  if (mesh === 'print' && p.print) return printMaterial(ctx, 'sites/' + p.print)
  if (mesh.endsWith('decal') && p.decal) return decalMaterial(ctx, 'sites/' + p.decal)
  return arch.opaque
}

/** How far the ground has moved since the place was built. null: not worth mentioning. */
function shiftOf(b: PlaceInfo['base']): Place['shift'] {
  if (!b || !ground) return null
  const d = new Float32Array(b.w * b.h); let worst = 0
  for (let j = 0, k = 0; j < b.h; j++) for (let i = 0; i < b.w; i++, k++) { d[k] = ground.height(b.x0 + i * b.step, -(b.y0 + j * b.step)) - (b.z0 + b.cm[k] / 100); worst = Math.max(worst, Math.abs(d[k])) }
  if (worst < 0.012) return null
  return (x, y) => {
    const u = Math.min(b.w - 1.001, Math.max(0, (x - b.x0) / b.step)), v = Math.min(b.h - 1.001, Math.max(0, (y - b.y0) / b.step)), i = u | 0, j = v | 0, f = u - i, g = v - j, k = j * b.w + i
    return (d[k] * (1 - f) + d[k + 1] * f) * (1 - g) + (d[k + b.w] * (1 - f) + d[k + b.w + 1] * f) * g
  }
}
function settle(geo: THREE.BufferGeometry, f: NonNullable<Place['shift']>): void { const p = geo.getAttribute('position') as THREE.BufferAttribute; for (let i = 0; i < p.count; i++) p.setY(i, p.getY(i) + f(p.getX(i), -p.getZ(i))) }

async function open(p: Place): Promise<void> {
  p.state = 1; flight++
  try {
    const i = p.info = await ctx.assets.json<PlaceInfo>(tag(`${p.slug}/place.json`, p.v)), f = p.shift = shiftOf(i.base), lift = f ?? (() => 0), mid = (q: [number, number][]) => lift(q.reduce((s, v) => s + v[0], 0) / q.length, q.reduce((s, v) => s + v[1], 0) / q.length)
    p.cells = i.cells.map(c => ({ info: c, box: box3(c.box), want: -1, lv: c.lods.map(() => ({ state: 0, group: null, used: 0 }) as Level) })); p.cut = cutPieces(i.cut ?? [])
    if (i.card) {
      const g = (await ctx.assets.gltf(tag(i.card, p.v))).scene; (ctx.assets as any).forget?.(tag(i.card, p.v)); g.updateMatrixWorld(true); let m: THREE.Mesh | null = null; g.traverse(o => { if ((o as THREE.Mesh).isMesh) m = o as THREE.Mesh })
      if (m) {
        const src = m as THREE.Mesh, geo = bake(src.geometry, src.matrixWorld), id = geo.getAttribute('_matid'); if (f) settle(geo, f)
        const walk = p.walk = new Walk(geo.getAttribute('position').array as Float32Array, geo.index!.array, Array.from({ length: id.count }, (_, k) => Math.round(id.getX(k)))); ctx.addGround((x, z, from) => walk.at(x, z, from))
        geo.setAttribute('albedo', new THREE.BufferAttribute(albedoOf(geo), 3)); const card = new THREE.Mesh(geo, await cardMaterial(ctx)); card.name = `${p.slug} card`; card.layers.set(GROUND_LAYER); card.castShadow = card.receiveShadow = false; p.root.add(card)
      }
    }
    for (const s of i.solids ?? []) { const d = mid(s.poly); ctx.addCollider({ poly: s.poly.map(([x, y]) => [x, -y]), y0: s.y0 + d, y1: s.y1 + d }) }
    for (const s of i.picks ?? []) ctx.addPickable({ id: s.id, name: s.name, poly: s.poly.map(([x, y]) => [x, -y]), y0: s.y0, y1: s.y1 })
    for (const [n, l] of Object.entries(i.put ?? {})) parts.add(n, l, lift)
    p.state = 2; stale = true
  } catch (e: any) { p.state = 3; console.warn(`[sites] ${p.slug}: ${e.message}`) } finally { flight-- }
}

async function fetchLevel(p: Place, c: Cell, k: number): Promise<void> {
  const l = c.lv[k]; if (!c.info.lods[k].tris) { l.group = new THREE.Group(); l.state = 2; p.root.add(l.group); stale = true; return }
  l.state = 1; flight++; const path = tag(c.info.lods[k].file, p.v)
  try {
    const g = (await ctx.assets.gltf(path)).scene, o = new THREE.Group(), jobs: Promise<void>[] = []; (ctx.assets as any).forget?.(path); o.name = `${p.slug} ${c.info.id} lod${k}`; g.updateMatrixWorld(true)
    g.traverse(s => {
      const m = s as THREE.Mesh; if (!m.isMesh) return; const what = m.name.replace(/\d+$/, '')
      jobs.push(material(what, p.info!).then(mat => {
        const n = new THREE.Mesh(m.geometry, mat); if (what.startsWith('drape')) { bake(n.geometry, m.matrixWorld); const a = n.geometry.getAttribute('position'), up = new Float32Array(a.count); for (let i = 0; i < a.count; i++) up[i] = a.getY(i); (l.drape ??= []).push({ geo: n.geometry, up }) } else if (p.shift) { bake(n.geometry, m.matrixWorld); settle(n.geometry, p.shift) } else m.matrixWorld.decompose(n.position, n.quaternion, n.scale)
        n.name = what; n.castShadow = what === 'opaque'; n.receiveShadow = true; if (what.endsWith('decal')) n.renderOrder = 2; o.add(n)
      }))
    })
    await Promise.all(jobs); { const ids: number[] = []; g.traverse(m => { ids.push(...idsOf((m as THREE.Mesh).geometry?.getAttribute('_matid') as THREE.BufferAttribute)) }); usesMaterials(ids, c.box); if (!k) await materialsSharp(ids) } o.visible = false; o.updateMatrixWorld(true); o.traverse(q => { q.matrixAutoUpdate = false }); p.root.add(o); l.group = o; l.state = 2; l.used = performance.now(); stale = true
  } catch (e: any) { l.state = 3; console.warn(`[sites] ${c.info.lods[k].file}: ${e.message}`) } finally { flight-- }
}

function choose(eye: THREE.Vector3, zoom: number): void {
  const R = REACH[quality], now = performance.now()
  for (const p of places) {
    const far = soon(p.box, eye); if (p.state === 0 && far < FETCH / Math.min(1, zoom)) void open(p); if (p.state !== 2) continue
    for (const c of p.cells) {
      const d = c.box.distanceToPoint(eye) * zoom, n = c.lv.length, then = pace17.speed > 3 ? soon(c.box, eye) * zoom : d;
      if (then < d) for (let k = 0; k < n; k++) if (then < R[k]) { if (c.lv[k].state === 0) void fetchLevel(p, c, k); break }
      const keep = (k: number) => (c.want >= 0 && c.want <= k ? 1.07 : 1); c.want = -1
      for (let k = 0; k < n; k++) if (d < R[k] * keep(k)) { c.want = k; break }
      if (c.want >= 0) { const l = c.lv[c.want]; if (l.state === 0) void fetchLevel(p, c, c.want); if (c.want === 0 && c.lv[1]?.state === 0) void fetchLevel(p, c, 1) }
      const show = c.want < 0 ? -1 : [c.want, c.want + 1, c.want - 1, c.want + 2, c.want - 2].find(k => c.lv[k]?.group) ?? -1
      c.lv.forEach((l, k) => { if (l.group) { l.group.visible = k === show; if (k === show) l.used = now; else if (now - l.used > KEEP) { l.group.traverse((o: any) => o.geometry?.dispose()); p.root.remove(l.group); l.group = null; l.state = 0 } } })
    }
  }
}

/** Terrain tiles that lie under a place which is here get cut once. New tiles are found by themselves. One after the other and in slices, so that no frame waits for it. */
let lowering = false
function lower(): void {
  if (lowering) return
  const T = land ??= ctx.scene.getObjectByName('terrain'); if (!T) return; const ready = places.filter(p => p.state === 2 && p.cut.length && p.cells.some(c => c.lv.some(l => l.group))); if (!ready.length) return
  const todo = (T.children as THREE.Mesh[]).filter(m => { if (!m.isMesh || !m.name.startsWith('ground 0/')) return false; const done = cutBy.get(m.geometry); return !done || !ready.every(p => done.has(p.slug)) }); if (!todo.length) return
  lowering = true; const rest = breather(4)
  void (async () => {
    for (const m of todo) {
      const was = m.geometry, done = new Set(cutBy.get(was)); let geo = was
      for (const p of ready) { if (done.has(p.slug)) continue; done.add(p.slug); const g = await cutTileSoon(rest, geo, m.matrixWorld, p.cut, DROP); if (g) { if (geo !== was) geo.dispose(); geo = g } }
      if (m.geometry !== was || !m.parent) { if (geo !== was) geo.dispose(); continue }      // freed in the meantime: found again if it comes back
      if (geo !== was) { m.geometry = geo; was.dispose() } cutBy.set(geo, done)
    }
  })().catch(e => console.warn('[sites] cutting: ' + e.message)).finally(() => { lowering = false })
}

/** Marks on ground that somebody else draws are laid on the very triangles on screen, as soon as the fine tiles under them are there. */
function drape(): void {
  let T: THREE.Object3D | undefined, names: Set<string> | null = null
  if (tick % 20 === 0) { T = ctx.scene.getObjectByName('terrain'); names = new Set(T ? T.children.map(o => o.name) : []); parts.seat((x, z) => !T || names!.has(`ground 0/${Math.floor((x + 1500) / 125)}_${Math.floor((z + 1500) / 125)}`)) }
  for (const p of places) for (const c of p.cells) for (const l of c.lv) {
    if (!l.drape?.length || !l.group?.visible) continue
    if (!names) { T = ctx.scene.getObjectByName('terrain'); names = new Set(T ? T.children.map(o => o.name) : []) }
    l.drape = l.drape.filter(({ geo, up }) => {
      const a = geo.getAttribute('position') as THREE.BufferAttribute; let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (let i = 0; i < a.count; i++) { const x = a.getX(i), z = a.getZ(i); x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z) }
      if (T) for (let i = Math.floor((x0 + 1500) / 125); i <= Math.floor((x1 + 1500) / 125); i++) for (let j = Math.floor((z0 + 1500) / 125); j <= Math.floor((z1 + 1500) / 125); j++) if (!names!.has(`ground 0/${i}_${j}`)) return true
      for (let i = 0; i < a.count; i++) a.setY(i, ctx.heightAt(a.getX(i), a.getZ(i)) + up[i]); a.needsUpdate = true; geo.boundingSphere = null; geo.boundingBox = null; geo.computeBoundingSphere(); return false
    })
  }
}

const mod: WorldModule = {
  name: 'sites',
  async load(c, progress) {
    ctx = c; quality = c.quality; root.name = 'sites'; c.scene.add(root); only = c.flags.get('sites')?.split(',').filter(Boolean) ?? null
    const [ix, px, a, g] = await Promise.all([c.assets.json<SiteIndex>('sites/index.json'), c.assets.json<Record<string, PartInfo>>('sites/parts.json').catch(() => ({})), createArchMaterials(c), loadGround(c.assets).catch(() => null)]); arch = a; ground = g; progress(0.4)
    parts = new Parts(c, px, material); root.add(parts.group)
    for (const [slug, p] of Object.entries(ix.places)) { if (only && !only.includes(slug)) continue; const r = new THREE.Group(); r.name = slug; root.add(r); places.push({ slug, box: box3(p.box), v: p.v, state: 0, info: null, cells: [], cut: [], shift: null, root: r, walk: null }) }
    ;(window as any).__sites = { places, parts, info }
    progress(1)
  },
  update(c) {
    const eye = c.camera.position, zoom = Math.min(1.2, Math.max(0.3, Math.tan((c.camera.fov * Math.PI) / 360) / 0.52)); tick++
    if (stale || last.distanceToSquared(eye) > 0.25 || tick % 30 === 0) { last.copy(eye); stale = false; choose(eye, zoom) }
    lower(); if (tick % 4 === 0) drape(); parts.update(eye, zoom, quality)
  },
  setQuality(q) { quality = q; stale = true },
  pending() { return flight + parts.pending() + +stale + +lowering },
}
/** What is on screen: tools/shot --print '__sites.info()' */
function info(): any { const o: any = { tris: 0, cells: [0, 0, 0], places: places.map(p => `${p.slug}:${p.state}${p.shift ? ' moved' : ''}`).join(' ') }; for (const p of places) for (const c of p.cells) c.lv.forEach((l, k) => { if (l.group?.visible) { o.cells[k]++; o.tris += c.info.lods[k].tris } }); return o }
export default mod
