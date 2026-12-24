// Repeated things: bollards, bins, racks, bicycles, grates, signs. One small file each, drawn as instances over all places at once.
import * as THREE from 'three'
import type { Ctx, Quality } from '../../core/types'
import type { PartInfo } from './format'

interface Kind { name: string; info: PartInfo; at: THREE.Matrix4[]; loose: { m: THREE.Matrix4; z: number; up: number }[]; state: 0 | 1 | 2 | 3; levels: { geo: THREE.BufferGeometry; mat: THREE.Material; shadow: boolean }[][]; live: THREE.InstancedMesh[][]; room: number; dirty: boolean }
const SCALE: Record<Quality, number> = { low: 0.55, medium: 0.8, high: 1, ultra: 1.4 }
const UP = new THREE.Vector3(0, 1, 0)

export class Parts {
  readonly group = new THREE.Group()
  busy = 0
  private kinds = new Map<string, Kind>()
  private last = new THREE.Vector3(1e9, 0, 0)
  private changed = false
  constructor(private ctx: Ctx, private index: Record<string, PartInfo>, private material: (mesh: string, info: PartInfo) => Promise<THREE.Material>) { this.group.name = 'site-parts' }

  /** Copies of a part: x, y, ground z, yaw, scale, height above it, campus metres. lift moves a copy to today's ground. */
  add(name: string, list: number[], lift: (x: number, y: number) => number): void {
    const info = this.index[name]; if (!info) { console.warn(`[sites] no part "${name}"`); return }
    let k = this.kinds.get(name); if (!k) this.kinds.set(name, k = { name, info, at: [], loose: [], state: 0, levels: [], live: [], room: 0, dirty: false })
    for (let i = 0; i + 5 < list.length; i += 6) {
      const [x, y, z, yaw, s, up] = list.slice(i, i + 6), a = (yaw * Math.PI) / 180, h = z + lift(x, y), m = new THREE.Matrix4().compose(new THREE.Vector3(x, h + up, -y), new THREE.Quaternion().setFromAxisAngle(UP, a), new THREE.Vector3(s, s, s))
      k.at.push(m); k.loose.push({ m, z: h, up })
      for (const c of info.solids ?? []) this.ctx.addCollider({ poly: c.poly.map(([u, v]) => [x + s * (u * Math.cos(a) - v * Math.sin(a)), -(y + s * (u * Math.sin(a) + v * Math.cos(a)))]), y0: h - 0.3, y1: h + c.h * s })
    }
    k.dirty = this.changed = true
  }

  /** Stands every copy on the ground that is really drawn under it, once the fine tile is there. */
  seat(here: (x: number, z: number) => boolean): void {
    for (const k of this.kinds.values()) {
      if (!k.loose.length) continue; const n = k.loose.length
      k.loose = k.loose.filter(({ m, z, up }) => { const e = m.elements; if (!here(e[12], e[14])) return true; const h = this.ctx.heightAt(e[12], e[14], z + 0.4); if (Math.abs(h - z) < 0.3) e[13] = h + up; return false })
      if (k.loose.length !== n) this.changed = true
    }
  }

  private async load(k: Kind): Promise<void> {
    k.state = 1; this.busy++
    try {
      const path = `sites/parts/${k.name}.glb?${k.info.v}`, g = (await this.ctx.assets.gltf(path)).scene; (this.ctx.assets as any).forget?.(path); const jobs: Promise<void>[] = []
      g.updateMatrixWorld(true); g.traverse(o => {
        const m = o as THREE.Mesh, q = /^([a-z]+)(\d)$/.exec(m.name); if (!m.isMesh || !q) return
        const geo = m.geometry, what = q[1], lv = +q[2]; bake(geo, m.matrixWorld)
        jobs.push(this.material(what, k.info).then(mat => { (k.levels[lv] ??= []).push({ geo, mat, shadow: what === 'opaque' }) }))
      })
      await Promise.all(jobs); for (let i = 0; i < k.levels.length; i++) k.levels[i] ??= []
      k.state = 2; k.dirty = this.changed = true
    } catch (e: any) { k.state = 3; console.warn(`[sites] part ${k.name}: ${e.message}`) } finally { this.busy-- }
  }

  private grow(k: Kind): void {
    for (const l of k.live) for (const m of l) { this.group.remove(m); m.dispose() }
    k.room = Math.ceil(k.at.length * 1.25) + 4
    k.live = k.levels.map((l, i) => l.map(q => { const m = new THREE.InstancedMesh(q.geo, q.mat, k.room); m.name = `${k.name} ${i}`; m.count = 0; m.frustumCulled = false; m.castShadow = q.shadow; m.receiveShadow = true; m.visible = false; this.group.add(m); return m }))
  }

  update(eye: THREE.Vector3, zoom: number, quality: Quality): void {
    if (!this.changed && this.last.distanceToSquared(eye) < 2) return
    this.last.copy(eye); this.changed = false; const f = SCALE[quality] / zoom
    for (const k of this.kinds.values()) {
      const near = k.info.near * f, mid = k.info.mid * f, reach = k.info.reach * f, want: THREE.Matrix4[][] = [[], [], []]; let any = false
      for (const m of k.at) { const e = m.elements, d = Math.hypot(e[12] - eye.x, e[13] - eye.y, e[14] - eye.z); if (d > reach) continue; any = true; want[d < near ? 0 : d < mid ? 1 : 2].push(m) }
      if (any && k.state === 0) void this.load(k)
      if (k.state !== 2) continue
      if (k.dirty || k.room < k.at.length) { this.grow(k); k.dirty = false }
      const top = k.levels.length - 1; for (let i = 2; i > top; i--) { want[top].push(...want[i]); want[i] = [] }
      k.live.forEach((l, i) => { const w = want[i]; for (const m of l) { m.count = w.length; m.visible = w.length > 0; if (w.length) { w.forEach((q, j) => m.setMatrixAt(j, q)); m.instanceMatrix.needsUpdate = true } } })
    }
  }

  /** Something in reach is not here yet. */
  pending(): number { return this.busy }
}

/** Puts the node's scale and shift into the vertices, so that an instance matrix is all that is left to apply. */
export function bake(geo: THREE.BufferGeometry, m: THREE.Matrix4): THREE.BufferGeometry {
  const a = geo.getAttribute('position'), p = new Float32Array(a.count * 3), v = new THREE.Vector3()
  for (let i = 0; i < a.count; i++) { v.fromBufferAttribute(a, i).applyMatrix4(m); p[i * 3] = v.x; p[i * 3 + 1] = v.y; p[i * 3 + 2] = v.z }
  geo.setAttribute('position', new THREE.BufferAttribute(p, 3)); geo.boundingBox = null; geo.boundingSphere = null; geo.computeBoundingSphere(); return geo
}
