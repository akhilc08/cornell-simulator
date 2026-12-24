// What is under foot, what is in the way, and what can be clicked.
import { unpack } from './unpack'
import type { Surface } from './types'

export type GroundFn = (x: number, z: number, fromY: number) => { y: number; surface: Surface } | null
export interface Collider { poly: [number, number][]; y0: number; y1: number }

/** Coarse bare-earth grid from the lidar, used until the ground track registers its own terrain. */
export class LiteTerrain {
  w = 0; h = 0; x0 = 0; zN = 0; res = 1
  data: Float32Array = new Float32Array(1)
  ready = false

  /** Format: 'FATL', u16 w, u16 h, f32 x0, f32 yNorth, f32 res, f32 zMin, f32 zStep, then u16 rows from north to south. */
  parse(buf: ArrayBuffer): void {
    const v = new DataView(buf)
    if (v.getUint32(0, true) !== 0x4c544146) throw new Error('terrain-lite: bad magic')
    this.w = v.getUint16(4, true); this.h = v.getUint16(6, true)
    this.x0 = v.getFloat32(8, true); this.zN = -v.getFloat32(12, true); this.res = v.getFloat32(16, true)
    const z0 = v.getFloat32(20, true), dz = v.getFloat32(24, true)
    const q = new Uint16Array(buf, 28, this.w * this.h)
    const d = this.data = new Float32Array(q.length)
    for (let i = 0; i < q.length; i++) d[i] = z0 + q[i] * dz
    this.ready = true
  }

  /** Every second point of the survey (gen/ground/height), which is loaded anyway: the file of its own was 5.3 MB, and everything waited for it. */
  from(g: { heights: Uint16Array; heightInfo: { w: number; h: number; x0: number; y1: number; step: number; zMin?: number; zStep?: number } }): void {
    const i = g.heightInfo, H = g.heights, a = i.zMin!, b = i.zStep!, w = this.w = (i.w - 1) >> 1, h = this.h = (i.h - 1) >> 1, d = this.data = new Float32Array(w * h); this.x0 = i.x0; this.zN = -i.y1; this.res = i.step * 2
    for (let y = 0, k = 0; y < h; y++) for (let x = 0, q = (y * 2 + 1) * i.w + 1; x < w; x++, k++, q += 2) d[k] = a + b * H[q]
    this.ready = true
  }

  height(x: number, z: number): number {
    if (!this.ready) return 244
    const fx = Math.min(Math.max((x - this.x0) / this.res - 0.5, 0), this.w - 1.001), fz = Math.min(Math.max((z - this.zN) / this.res - 0.5, 0), this.h - 1.001)
    const i = fx | 0, j = fz | 0, u = fx - i, v = fz - j, k = j * this.w + i, d = this.data
    return (d[k] * (1 - u) + d[k + 1] * u) * (1 - v) + (d[k + this.w] * (1 - u) + d[k + this.w + 1] * u) * v
  }
}

/**
 * What feet find: the drawn surfaces themselves, looked at from above cell by cell (made by tools/walkmap, gen/nav/quad.*). Where it answers it is the last word,
 * so nobody sinks into paving or floats over it. It must be made again whenever buildings, paving or terrain of the quad change.
 */
export class WalkMap {
  private d = new Uint16Array(0); private w = 0; private h = 0; private x0 = 0; private z0 = 0; private k = 8; private base = 0
  get ready(): boolean { return this.w > 0 }
  async load(json: any, buf: ArrayBuffer): Promise<void> {
    const b = await unpack(buf), n = json.w * json.h, d = new Uint16Array(n)
    for (let j = 0, k = 0; j < json.h; j++) for (let i = 0, l = 0; i < json.w; i++, k++) { const zz = b[k] | (b[n + k] << 8); l = (l + ((zz >>> 1) ^ -(zz & 1))) & 65535; d[k] = j ? (l + d[k - json.w]) & 65535 : l }
    this.d = d; this.h = json.h; this.x0 = json.x0; this.z0 = json.z0; this.k = 1 / json.cell; this.base = json.base; this.w = json.w
  }
  private cell(x: number, z: number): number { const i = Math.floor((x - this.x0) * this.k), j = Math.floor((z - this.z0) * this.k); return i < 0 || j < 0 || i >= this.w || j >= this.h ? 0 : this.d[j * this.w + i] }
  /** 1 wall or post at chest height, 2 and above the head, 4 a thing: bench, bin, plinth. */
  flags(x: number, z: number): number { return this.cell(x, z) & 7 }
  /** NaN outside. Smooth on slopes, sharp at steps. */
  height(x: number, z: number): number {
    const c = this.cell(x, z) >> 3; if (!c) return NaN
    const fx = (x - this.x0) * this.k - 0.5, fz = (z - this.z0) * this.k - 0.5, i = Math.floor(fx), j = Math.floor(fz); if (i < 0 || j < 0 || i + 1 >= this.w || j + 1 >= this.h) return this.base + c * 0.01
    const u = fx - i, v = fz - j, q = j * this.w + i, f = (n: number) => { const a = this.d[n] >> 3; return a && Math.abs(a - c) < 7 ? a : c }
    return this.base + 0.01 * ((f(q) * (1 - u) + f(q + 1) * u) * (1 - v) + (f(q + this.w) * (1 - u) + f(q + this.w + 1) * u) * v)
  }
}

export class Ground {
  map = new WalkMap()
  lite = new LiteTerrain()
  private base: GroundFn[] = []
  private extra: GroundFn[] = []
  version = 0

  /** `base` functions replace the coarse terrain where they return something. Others lie on top of it: bridges, decks, stairs. */
  add(fn: GroundFn, o: { base?: boolean } = {}): void { (o.base ? this.base : this.extra).push(fn); this.version++ }

  /** Highest surface that is not above fromY. Without fromY, the topmost one that is ground (not a bench). */
  sample(x: number, z: number, fromY = Infinity): { y: number; surface: Surface } {
    const m = this.map; if (m.ready) { const y = m.height(x, z); if (y <= fromY && (fromY < Infinity || !(m.flags(x, z) & 4))) return { y, surface: this.known(x, z, y + 0.3).surface } }
    return this.known(x, z, fromY)
  }
  /** Without the map: for tools/walkmap. */
  old(x: number, z: number): number { return this.known(x, z).y }

  private known(x: number, z: number, fromY = Infinity): { y: number; surface: Surface } {
    let best: { y: number; surface: Surface } | null = null
    for (let i = this.base.length - 1; i >= 0 && !best; i--) best = this.base[i](x, z, fromY)
    if (!best) best = { y: this.lite.height(x, z), surface: 'grass' }
    for (const fn of this.extra) {
      const g = fn(x, z, fromY)
      if (g && g.y <= fromY && (g.y > best.y || best.y > fromY)) best = g
    }
    return best
  }
}

/** Footprints in scene x,z with a vertical range, kept in a hash grid so that a walker only looks at what is near. */
export class Colliders {
  list: (Collider & { x0: number; z0: number; x1: number; z1: number })[] = []
  private cell = 16
  private grid = new Map<number, number[]>()
  private key(i: number, j: number): number { return (i + 4096) * 8192 + (j + 4096) }

  add(c: Collider): void {
    if (c.poly.length < 3) return
    let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity
    for (const [x, z] of c.poly) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z) }
    const id = this.list.push({ ...c, x0, z0, x1, z1 }) - 1
    for (let i = Math.floor(x0 / this.cell); i <= Math.floor(x1 / this.cell); i++)
      for (let j = Math.floor(z0 / this.cell); j <= Math.floor(z1 / this.cell); j++) {
        const k = this.key(i, j); let a = this.grid.get(k); if (!a) this.grid.set(k, a = []); a.push(id)
      }
  }

  near(x: number, z: number, r: number): Set<number> {
    const out = new Set<number>()
    for (let i = Math.floor((x - r) / this.cell); i <= Math.floor((x + r) / this.cell); i++)
      for (let j = Math.floor((z - r) / this.cell); j <= Math.floor((z + r) / this.cell); j++)
        for (const id of this.grid.get(this.key(i, j)) ?? []) out.add(id)
    return out
  }

  /** Pushes a standing person (circle of radius r, feet at y, given height) out of anything solid. */
  resolve(p: { x: number; z: number }, y: number, r: number, height = 1.7, step = 0.45): boolean {
    let hit = false
    for (let pass = 0; pass < 3; pass++) {
      let moved = false
      for (const id of this.near(p.x, p.z, r)) {
        const c = this.list[id]
        if (c.y1 <= y + step || c.y0 >= y + height || p.x < c.x0 - r || p.x > c.x1 + r || p.z < c.z0 - r || p.z > c.z1 + r) continue
        const q = c.poly; let inside = false, bd = Infinity, bx = 0, bz = 0
        for (let i = 0, j = q.length - 1; i < q.length; j = i++) {
          const ax = q[j][0], az = q[j][1], ex = q[i][0] - ax, ez = q[i][1] - az
          if ((q[i][1] > p.z) !== (az > p.z) && p.x < ((ax - q[i][0]) * (p.z - q[i][1])) / (az - q[i][1]) + q[i][0]) inside = !inside
          const t = Math.min(1, Math.max(0, ((p.x - ax) * ex + (p.z - az) * ez) / (ex * ex + ez * ez || 1)))
          const cx = ax + ex * t, cz = az + ez * t, d = (p.x - cx) ** 2 + (p.z - cz) ** 2
          if (d < bd) { bd = d; bx = cx; bz = cz }
        }
        const d = Math.sqrt(bd)
        if (!inside && d >= r) continue
        let nx = p.x - bx, nz = p.z - bz; const l = Math.hypot(nx, nz) || 1; nx /= l; nz /= l
        if (inside) { nx = -nx; nz = -nz }
        p.x = bx + nx * (r + 0.001); p.z = bz + nz * (r + 0.001); moved = hit = true
      }
      if (!moved) break
    }
    return hit
  }
}
