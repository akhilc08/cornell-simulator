// Street furniture, instanced: places from gen/props/placements.json (geo/props/place.py), shapes from gen/props/furniture.glb (art/props/furniture.py).
// Three levels per kind, one material for everything (the architecture shader), one more for what shines. The lamps nearest to the eye light their surroundings:
// `faLamps` in core/light-volume.ts, for which this module names the places.
import * as THREE from 'three'
import type { Ctx, WorldModule } from '../core/types'
import { createArchMaterials } from '../core/arch-material'
import { idsOf, usesMaterials } from '../core/arch/near'
import { lamps, WARM, type Lamp } from '../core/lamps'
import { SHADOW_ONLY_LAYER } from '../core/shadows'
import { bake } from './sites/parts'

interface Item { x: number; y: number; z: number; yaw: number; src: string; kind?: string; h?: number; capacity?: string }
interface Spot { m: THREE.Matrix4; x: number; y: number; z: number; seated: boolean; lamp?: Lamp }
interface Kind { name: string; spots: Spot[]; near: number; mid: number; reach: number; live: THREE.InstancedMesh[]; shade: THREE.InstancedMesh; glow: (THREE.InstancedMesh | null)[] }
/** near, mid, reach in metres; what a walker or the scooter runs into: half sizes along x and y (or a radius), height. */
const KINDS: Record<string, { d: [number, number, number]; hit?: [number, number, number] | [number, number] }> = {
  lamp: { d: [12, 40, 360], hit: [0.3, 4] }, street: { d: [14, 60, 620], hit: [0.2, 4] }, bluelight: { d: [12, 40, 400], hit: [0.2, 3] }, benchwood: { d: [13, 40, 200], hit: [0.34, 0.92, 0.9] }, bench: { d: [12, 38, 200], hit: [0.36, 0.95, 0.9] },
  bins: { d: [12, 36, 180], hit: [0.3, 0.6, 1.1] }, rack: { d: [12, 38, 160], hit: [0.05, 0.43, 0.88] }, stop: { d: [12, 45, 350], hit: [0.06, 2.7] }, busstop: { d: [12, 45, 300], hit: [0.06, 2.8] }, board: { d: [13, 45, 220], hit: [0.12, 1.05, 2.2] },
  hydrant: { d: [10, 34, 170], hit: [0.17, 0.75] }, postbox: { d: [12, 40, 200], hit: [0.28, 0.28, 1.2] }, flagpole: { d: [16, 80, 1200], hit: [0.36, 3] }, picnic: { d: [13, 42, 200], hit: [0.92, 0.75, 0.75] },
}
const GLOW = 2600, UP = new THREE.Vector3(0, 1, 0)

let seenFov = 0, lit = false, kinds: Kind[] = [], shine: THREE.MeshStandardMaterial | null = null
const look = new THREE.Vector3(), facing = new THREE.Vector3(), last = new THREE.Vector3(1e9, 0, 0)

function place(ctx: Ctx, P: Record<string, Item[]>): Map<string, Spot[]> {
  const out = new Map<string, Spot[]>()
  const put = (kind: string, o: Item, turn = 0, side = 0, along = 0) => {
    const a = (o.yaw * Math.PI) / 180, x = o.x - Math.sin(a) * side + Math.cos(a) * along, y = o.y + Math.cos(a) * side + Math.sin(a) * along, r = a + turn, z = side || along ? ctx.heightAt(x, -y) : o.z
    const s: Spot = { m: new THREE.Matrix4().compose(new THREE.Vector3(x, z - 0.02, -y), new THREE.Quaternion().setFromAxisAngle(UP, r), new THREE.Vector3(1, 1, 1)), x, y, z, seated: false }
    if (!out.has(kind)) out.set(kind, []); out.get(kind)!.push(s)
    const h = KINDS[kind].hit; if (!h) return
    const poly: [number, number][] = h.length === 2 ? Array.from({ length: 8 }, (_, i) => [h[0] * Math.cos((i * Math.PI) / 4), h[0] * Math.sin((i * Math.PI) / 4)]) : [[-h[0], -h[1]], [h[0], -h[1]], [h[0], h[1]], [-h[0], h[1]]]
    ctx.addCollider({ poly: poly.map(([u, v]) => [x + u * Math.cos(r) - v * Math.sin(r), -(y + u * Math.sin(r) + v * Math.cos(r))]), y0: z - 0.6, y1: z + h[h.length - 1] })
  }
  const Q = -Math.PI / 2                    // the front turned from "along the path" to "towards it"
  for (const l of P.lamps ?? []) put(l.kind === 'street' ? 'street' : 'lamp', l, l.kind === 'street' ? Math.PI / 2 : 0)
  for (const o of P.bikeracks ?? []) { const n = Math.min(6, Math.max(3, Math.round(+(o.capacity ?? 0) / 2) || 3)); for (let i = 0; i < n; i++) put('rack', o, 0, 0, (i - (n - 1) / 2) * 0.85) }
  for (const o of P.stops ?? []) put('stop', o, 0, -4.6)
  for (const o of P.benches ?? []) put('benchwood', o, Q, 1.6)
  for (const o of P.bluelights ?? []) put('bluelight', o, Q, 1.5)
  for (const [k, n, side] of [['bins', 'bins', 1.6], ['boards', 'board', 1.7], ['postboxes', 'postbox', 0], ['picnic', 'picnic', 0], ['busstops', 'busstop', 0], ['hydrants', 'hydrant', 0], ['flagpoles', 'flagpole', 0]] as [string, string, number][]) for (const o of P[k] ?? []) put(n, o, side ? Q : 0, side)
  return out
}

const mod: WorldModule = {
  name: 'props',
  async load(ctx, progress) {
    const [P, g, arch] = await Promise.all([ctx.assets.json<Record<string, Item[]>>('props/placements.json'), ctx.assets.gltf('props/furniture.glb'), createArchMaterials(ctx)]); progress(0.6)
    const geo = new Map<string, THREE.BufferGeometry>(); g.scene.updateMatrixWorld(true); g.scene.traverse(o => { const m = o as THREE.Mesh; if (m.isMesh) geo.set(m.name.replace('.', ''), bake(m.geometry, m.matrixWorld)) })
    // Frosted glass by day, the light behind it by night. Drawn from both sides: one looks through a lantern.
    shine = ctx.shade(new THREE.MeshStandardMaterial({ color: 0xc9c6bd, roughness: 0.4, emissive: new THREE.Color(...WARM), emissiveIntensity: 0, side: THREE.DoubleSide }), { snow: 0, wet: 0.2 })
    for (const q of geo.values()) usesMaterials(idsOf(q.getAttribute('_matid') as THREE.BufferAttribute))      // benches and lamps stand everywhere
    const spots = place(ctx, P); kinds = []
    for (const s of spots.get('lamp') ?? []) lamps.add(s.lamp = { a: new THREE.Vector3(s.x, s.m.elements[13] + 4.12, -s.y), power: 1, reach: 22, post: true })
    for (const [name, list] of spots) {
      const mk = (q: THREE.BufferGeometry | undefined, m: THREE.Material, shadow: boolean): THREE.InstancedMesh | null => {
        if (!q) return null; const i = new THREE.InstancedMesh(q, m, list.length); i.name = 'props ' + name; i.frustumCulled = false; i.castShadow = shadow; i.receiveShadow = true; i.count = 0; i.visible = false; i.userData.shadow = { max: 0.2 }; ctx.scene.add(i); return i
      }
      const live = [0, 1, 2].map(l => mk(geo.get(name + l), arch.opaque, true)); if (live.some(l => !l)) { console.warn(`[props] no shape for "${name}"`); continue }
      const [near, mid, reach] = KINDS[name].d; live[0]!.castShadow = false; const shade = mk(geo.get(name + 1), arch.opaque, true)!; shade.layers.set(SHADOW_ONLY_LAYER)      // the finest shape never goes into a shadow map: the middle one stands in for it
      kinds.push({ name, spots: list, near, mid, reach, shade, live: live as THREE.InstancedMesh[], glow: [0, 1, 2].map(l => mk(geo.get(`${name}glow${l}`), shine!, false)) })
    }
    last.set(1e9, 0, 0); progress(1)
  },
  update(ctx) {
    const eye = ctx.camera.position, night = ctx.globals.uNight.value, n = night > 0.001
    if (shine) shine.emissiveIntensity = GLOW * night
    // Chosen anew every three metres and every eight degrees. What is outside the picture and too far away to throw a shadow into it is not drawn at all.
    const cam = ctx.camera as THREE.PerspectiveCamera; cam.getWorldDirection(look)
    if (last.distanceToSquared(eye) > 9 || look.dot(facing) < 0.99 || cam.fov !== seenFov || n !== lit) {
      last.copy(eye); facing.copy(look); seenFov = cam.fov; lit = n
      const t = Math.tan((cam.fov * Math.PI) / 360), wide = Math.cos(Math.min(1.5, Math.atan(t * Math.hypot(1, cam.aspect)) + 0.2))
      for (const k of kinds) {
        const c = [0, 0, 0], far = n && k.glow[2] ? 900 : k.reach; let glow = 0
        for (const s of k.spots) {
          const dx = s.x - eye.x, dy = s.z - eye.y, dz = -s.y - eye.z, d = Math.hypot(dx, dy, dz); if (d > far) continue
          // Once the ground under it is really drawn, a thing is stood on it.
          if (!s.seated && d < 60) { const y = ctx.heightAt(s.x, -s.y, s.z + 0.5); if (Math.abs(y - s.z) < 0.5) { s.m.elements[13] = y - 0.01; if (s.lamp) s.lamp.a.y = y + 4.11 } s.seated = d < 40 }
          if (d > 45 && dx * look.x + dy * look.y + dz * look.z < d * wide) continue
          const l = d < k.near ? 0 : d < k.mid ? 1 : 2
          if (l === 2) k.glow[2]?.setMatrixAt(glow++, s.m); else k.glow[l]?.setMatrixAt(c[l], s.m)
          if (d > k.reach) continue                 // so far away only the light is left of it
          if (!l) k.shade.setMatrixAt(c[0], s.m); k.live[l].setMatrixAt(c[l]++, s.m)
        }
        const put = (m: THREE.InstancedMesh | null, q: number) => { if (m) { m.count = q; m.visible = q > 0; if (q) m.instanceMatrix.needsUpdate = true } }
        c.forEach((q, l) => { put(k.live[l], q); put(k.glow[l], l === 2 ? glow : q) }); put(k.shade, c[0])
      }
    }
  },
}
export default mod
