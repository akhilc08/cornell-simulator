// All water: Cayuga Lake, Beebe Lake, the ponds, the creeks in their gorges and the falls.
import * as THREE from 'three'
import type { Ctx, WorldModule } from '../core/types'
import { Waves, waterNoise } from './water/waves'
import { openMaterial, type OpenKind, type Shared } from './water/open'
import { Mirror } from './water/mirror'
import { Creek } from './water/creek'

interface Body { name: string; kind: OpenKind; level: number; start: number; count: number; box: [number, number, number, number]; area: number }
interface Bodies { vertices: number; indices: number; stride: number; lake: number; beebe: number; bodies: Body[]; horizon: { w: number; h: number; x0: number; y0: number; step: number; max: number } }

let creek: Creek | null = null
let waves: Waves, mirror: Mirror, shared: Shared, group: THREE.Group, still: Level[] = [], now: Level | null = null, fade = 0, hidden: THREE.Object3D[] = [], tick = 0
/** Level water that could be the mirror. */
interface Level { y: number; area: number; box: THREE.Box3; seen?: () => boolean }
let turn = 0
/** Tells whether any pixel of these meshes was in the picture in the last few frames. The card's own count, so walls and trees in front are taken into account; the answer is a frame or two late. */
function watch(ctx: Ctx, meshes: THREE.Object3D[]): () => boolean {
  const gl = ctx.renderer.getContext() as WebGL2RenderingContext, T = gl.ANY_SAMPLES_PASSED_CONSERVATIVE, list = meshes.map(m => {
    const s = { q: gl.createQuery()!, state: 0, at: -99 }
    m.onBeforeRender = (_r, _s, c) => { if (c === ctx.camera && s.state === 0) { gl.beginQuery(T, s.q); s.state = 1 } }
    m.onAfterRender = () => { if (s.state === 1) { gl.endQuery(T); s.state = 2 } }
    return s
  })
  return () => { let last = -99; for (const s of list) { if (s.state === 2 && gl.getQueryParameter(s.q, gl.QUERY_RESULT_AVAILABLE)) { if (gl.getQueryParameter(s.q, gl.QUERY_RESULT)) s.at = turn; s.state = 0 } last = Math.max(last, s.at) } return turn - last < 8 }
}
const lakeOwn: Shared = {}, seasonHill = [new THREE.Color(0.05, 0.07, 0.03), new THREE.Color(0.03, 0.052, 0.02), new THREE.Color(0.1, 0.068, 0.028), new THREE.Color(0.24, 0.24, 0.25)]
const frustum = new THREE.Frustum(), pv = new THREE.Matrix4()

function part(all: { pos: THREE.BufferAttribute; shore: THREE.BufferAttribute; idx: Uint32Array }, list: Body[]): THREE.BufferGeometry {
  const g = new THREE.BufferGeometry(), n = list.reduce((s, b) => s + b.count, 0), i = new Uint32Array(n); let k = 0
  for (const b of list) { i.set(all.idx.subarray(b.start, b.start + b.count), k); k += b.count }
  g.setAttribute('position', all.pos); g.setAttribute('shore', all.shore); g.setIndex(new THREE.BufferAttribute(i, 1))
  const box = new THREE.Box3(); for (const b of list) { box.expandByPoint(new THREE.Vector3(b.box[0], b.level - 5, -b.box[1])); box.expandByPoint(new THREE.Vector3(b.box[2], b.level + 1, -b.box[3])) }
  g.boundingBox = box; g.boundingSphere = box.getBoundingSphere(new THREE.Sphere()); return g
}

/** Frames for which the waves still move after water was last drawn; pieces of water that already report. */
let wet = 3, seen = -1
const marked = new WeakSet<THREE.Object3D>()

const mod: WorldModule & { still: boolean } = {
  name: 'water',
  async load(ctx: Ctx, progress) {
    group = new THREE.Group(); group.name = 'water'
    const [meta, bin, hor] = await Promise.all([ctx.assets.json<Bodies>('water/bodies.json'), ctx.assets.bin('water/bodies.bin'), ctx.assets.bin('water/horizon.bin')]); progress(0.4)
    waves = new Waves(ctx.renderer); mirror = new Mirror(ctx)
    const wind = ctx.globals.uWind.value, wl = Math.hypot(wind.x, wind.z) || 1
    shared = {
      uWaveA: { value: waves.a }, uWaveB: { value: waves.b }, uNoise: { value: waterNoise(Math.min(16, ctx.renderer.capabilities.getMaxAnisotropy())) },
      uWindAx: { value: new THREE.Vector2(wind.x / wl, wind.z / wl) }, uWindS: { value: wl }, uEnv: { value: null }, uEnvK: { value: new THREE.Vector2(0, 0) }, uIce: { value: 0 },
      uMir: { value: mirror.rt.texture }, uMirM: { value: mirror.matrix }, uMirOn: { value: new THREE.Vector2(0, 0) }, uMirPx: { value: new THREE.Vector2() },
    }
    const H = meta.horizon, ht = new THREE.DataArrayTexture(new Uint8Array(hor), H.w, H.h, 4); ht.format = THREE.RGBAFormat; ht.minFilter = ht.magFilter = THREE.LinearFilter; ht.needsUpdate = true; ht.name = 'water-horizon'
    Object.assign(lakeOwn, { uHor: { value: ht }, uHorK: { value: new THREE.Vector4(H.x0, H.y0, 1 / (H.w * H.step), 1 / (H.h * H.step)) }, uHill: { value: new THREE.Color() }, uDeep: { value: new THREE.Color(0.0035, 0.0145, 0.0155) }, uShelf: { value: new THREE.Color(0.013, 0.034, 0.024) }, uCalm: { value: new THREE.Vector4(0.115, 0.075, 0.16, 90) } })
    const f = new Float32Array(bin, 0, meta.vertices * 4), pos = new Float32Array(meta.vertices * 3), shore = new Float32Array(meta.vertices)
    for (let i = 0; i < meta.vertices; i++) { pos[i * 3] = f[i * 4]; pos[i * 3 + 1] = f[i * 4 + 1]; pos[i * 3 + 2] = f[i * 4 + 2]; shore[i] = f[i * 4 + 3] }
    const all = { pos: new THREE.BufferAttribute(pos, 3), shore: new THREE.BufferAttribute(shore, 1), idx: new Uint32Array(bin, meta.vertices * 16, meta.indices) }
    const add = (kind: OpenKind, own: Shared) => {
      const list = meta.bodies.filter(b => b.kind === kind); if (!list.length) return null
      const m = new THREE.Mesh(part(all, list), openMaterial(ctx, kind, shared, own)); m.name = 'water-' + kind; m.renderOrder = 50; group.add(m); return Object.assign(list, { mesh: m })
    }
    add('lake', lakeOwn)
    const pondLook = { uDeep: { value: new THREE.Color(0.0065, 0.0105, 0.0055) }, uShelf: { value: new THREE.Color(0.02, 0.021, 0.0095) } }
    const b = add('beebe', { ...pondLook, uCalm: { value: new THREE.Vector4(0.06, 0.012, 0.13, 6) } })
    add('pond', { ...pondLook, uCalm: { value: new THREE.Vector4(0.06, 0.012, 0.2, 8) } })
    still = []; if (b) still.push({ y: b[0].level, area: b[0].area, box: new THREE.Box3(new THREE.Vector3(b[0].box[0], b[0].level - 0.2, -b[0].box[3]), new THREE.Vector3(b[0].box[2], b[0].level + 0.2, -b[0].box[1])), seen: watch(ctx, [b.mesh]) })
    ctx.scene.add(group); progress(0.7)
    try { const c = new Creek(); await c.load(ctx, shared); group.add(c.group); creek = c; const eye = c.blocks.map(b => ({ box: b.box, seen: watch(ctx, [b.mesh]) })); still.push(...c.pools.map(p => { const e = eye.filter(q => q.box.intersectsBox(p.box)); return { y: p.level, area: p.area, box: p.box, seen: () => e.map(q => q.seen()).includes(true) } })) } catch (e) { console.warn('water: no creek yet,', e) }
    progress(1)
  },
  still: new URLSearchParams(location.search).has('shot'),
  update(ctx: Ctx, dt: number) {
    const g = ctx.globals, sc = ctx.scene, env = sc.environment as any, S = g.uSeason.value
    // Two pictures of waves with all their mips are a dozen passes for the card: only while some water is really drawn. Each piece says so itself; things out of sight are not drawn (core/hidden.ts).
    if (wet > 0 || this.still) { waves.update(g.uTime.value); wet-- } creek?.update(ctx)
    if (seen !== group.children.length) { seen = group.children.length; group.traverse(o => { const m = o as THREE.Mesh; if (!m.isMesh || marked.has(m)) return; marked.add(m); const was = m.onBeforeRender; m.onBeforeRender = function (...a) { wet = 3; was.apply(this, a) } }) }
    shared.uWindS.value = Math.hypot(g.uWind.value.x, g.uWind.value.z)
    if (env) { shared.uEnv.value = env; shared.uEnvK.value.set(sc.environmentIntensity, Math.max(0, (env.mipmaps?.length ?? 1) - 1)) }
    shared.uIce.value = S.w
    const h = lakeOwn.uHill.value as THREE.Color; h.setRGB(0, 0, 0); [S.x, S.y, S.z, S.w].forEach((w, i) => { h.r += seasonHill[i].r * w; h.g += seasonHill[i].g * w; h.b += seasonHill[i].b * w })
    // One mirror for the one piece of level water that fills most of this view. It fades when the choice changes, so nothing jumps.
    const cam = ctx.camera, on = shared.uMirOn.value as THREE.Vector2; cam.updateMatrixWorld(); frustum.setFromProjectionMatrix(pv.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse), THREE.WebGLCoordinateSystem, (cam as any).reversedDepth)
    let best: Level | null = null, top = 0; turn++
    for (const l of still) {
      const h = cam.position.y - l.y; if (l.seen && !l.seen()) continue; if (h < 0.05) continue; const d = Math.max(2, l.box.distanceToPoint(cam.position)); if (d > 1500 || !frustum.intersectsBox(l.box)) continue
      const score = (l.area * Math.min(1, (h + 1) / d)) / (d * d) * (l === now ? 1.5 : 1); if (score > top) { top = score; best = l }
    }
    if (top < 2e-4 || S.w > 0.98 || ctx.quality === 'low') best = null
    const step = this.still ? 1 : Math.min(1, dt * 4); if (best !== now && fade > 0 && now) { fade = Math.max(0, fade - step) } else { now = best; fade = now ? Math.min(1, fade + step) : 0 }
    if (now) {
      if (tick++ % 60 === 0) hidden = [group, ...['grass', 'life', 'people'].map(n => sc.getObjectByName(n)).filter((o): o is THREE.Object3D => !!o)]
      mirror.render(now.y, hidden); (shared.uMirPx.value as THREE.Vector2).set(mirror.rt.width, mirror.rt.height * 0.5 * cam.projectionMatrix.elements[5]); on.set(fade, now.y)
    } else on.set(0, 0)
  },
}
export default mod
