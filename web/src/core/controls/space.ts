// What the visitor's body and camera can bump into. Answers come from the ground functions, the registered solids and a
// coarse map of everything tall (gen/nav/top.bin, roofs and crowns from the lidar), never from the drawn triangles.
import type { Colliders, Ground } from '../ground'
import type { Assets, Surface } from '../types'
import { clamp } from './rig'

export interface P3 { x: number; y: number; z: number }
export interface RayHit extends P3 { distance: number; solid: number }     // solid = collider number, -1 for ground

export class Space {
  private top?: { x0: number; z0: number; step: number; w: number; h: number; y0: number; dy: number; d: Uint16Array }
  constructor(public ground: Ground, public solids: Colliders) {}

  /** The drawn quad under foot. Without it everything works as it did, from the ground functions alone. */
  async loadMap(assets: Assets): Promise<void> { const j = await assets.json<any>('nav/quad.json'); await this.ground.map.load(j, await assets.bin('nav/quad.bin.z?' + j.v)) }

  async load(assets: Assets): Promise<void> {
    const b = await assets.bin('nav/top.bin'), v = new DataView(b)
    if (v.getUint32(0, true) !== 0x504f5446) throw new Error('nav/top.bin: bad magic')
    const w = v.getUint16(4, true), h = v.getUint16(6, true)
    this.top = { w, h, x0: v.getFloat32(8, true), z0: v.getFloat32(12, true), step: v.getFloat32(16, true), y0: v.getFloat32(20, true), dy: v.getFloat32(24, true), d: new Uint16Array(b, 28, w * h) }
  }

  floor(x: number, z: number, fromY = Infinity): number { return this.ground.sample(x, z, fromY).y }
  surface(x: number, z: number, fromY = Infinity): Surface { return this.ground.sample(x, z, fromY).surface }

  /** Highest thing in the cell: roof, crown or ground. */
  crest(x: number, z: number): number {
    const t = this.top; if (!t) return Math.max(this.floor(x, z), this.roof(x, z, 2))
    const i = Math.floor((x - t.x0) / t.step), j = Math.floor((z - t.z0) / t.step)
    if (i < 0 || j < 0 || i >= t.w || j >= t.h) return this.floor(x, z) + 24
    return t.y0 + t.d[j * t.w + i] * t.dy
  }

  /** Top of the solids whose outline, grown by r, covers the point. */
  roof(x: number, z: number, r: number): number {
    let y = -Infinity
    for (const id of this.solids.near(x, z, r)) { const c = this.solids.list[id]; if (c.y1 > y && this.depth(id, x, z) < r) y = c.y1 }
    return y
  }

  /** Signed distance to the outline of a solid: negative inside. Also gives the way out. */
  n = { x: 0, z: 0 }
  depth(id: number, x: number, z: number): number {
    const c = this.solids.list[id], q = c.poly; let inside = false, bd = Infinity, bx = 0, bz = 0
    for (let i = 0, j = q.length - 1; i < q.length; j = i++) {
      const ax = q[j][0], az = q[j][1], ex = q[i][0] - ax, ez = q[i][1] - az
      if ((q[i][1] > z) !== (az > z) && x < ((ax - q[i][0]) * (z - q[i][1])) / (az - q[i][1]) + q[i][0]) inside = !inside
      const t = clamp(((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez || 1), 0, 1), cx = ax + ex * t, cz = az + ez * t, d = (x - cx) ** 2 + (z - cz) ** 2
      if (d < bd) { bd = d; bx = cx; bz = cz }
    }
    const d = Math.sqrt(bd) || 1e-6, s = inside ? -1 : 1
    this.n.x = ((x - bx) / d) * s; this.n.z = ((z - bz) / d) * s
    return d * s
  }

  /** Nearest ground or solid along a ray, without the graphics card. dir must be a unit vector. Solids that cover less than `thin` m2 do not count. */
  ray(o: P3, d: P3, max = 6000, thin = 0): RayHit | null {
    let best: RayHit | null = null
    const at = (t: number, solid: number): RayHit => ({ x: o.x + d.x * t, y: o.y + d.y * t, z: o.z + d.z * t, distance: t, solid })
    // Ground: stride by the height above it, then close in.
    let t = 0, ot = 0
    for (let i = 0; i < 400 && t < max; i++) {
      const x = o.x + d.x * t, y = o.y + d.y * t, z = o.z + d.z * t, h = y - this.floor(x, z, y + 0.5)
      if (h <= 0) { let a = ot, b = t; for (let k = 0; k < 14; k++) { const m = (a + b) / 2; if (o.y + d.y * m - this.floor(o.x + d.x * m, o.z + d.z * m, o.y + d.y * m + 0.5) <= 0) b = m; else a = m } best = at(b, -1); break }
      if (y > 420 && d.y >= 0) break
      ot = t; t += Math.max(0.4 + t * 0.002, (h / (Math.max(-d.y, 0) + 0.5)) * 0.8)
    }
    // What stands from the chest to above the head in the drawn quad, close by: the camera must not go in there. A ledge overhead alone is not a wall.
    const M = this.ground.map, near = Math.min(max, 9, best ? best.distance : 9); if (thin && M.ready) for (let a = 0.3; a < near; a += 0.08) if ((M.flags(o.x + d.x * a, o.z + d.z * a) & 3) === 3) { best = at(a, -1); break }
    // Solids: cells crossed by the ray, up to the ground hit.
    const lim = best ? best.distance : Math.min(max, 3000), hl = Math.hypot(d.x, d.z), C = 16, seen = new Set<number>(); let bt = lim, bid = -1
    for (let s = 0; ; s += C * 0.5) {
      const u = hl > 1e-6 ? s / hl : 0; if (u > bt) break
      for (const id of this.solids.near(o.x + d.x * u, o.z + d.z * u, C * 0.5)) {
        if (seen.has(id)) continue; seen.add(id)
        const c = this.solids.list[id], q = c.poly; if (thin && (c.x1 - c.x0) * (c.z1 - c.z0) < thin) continue
        if (d.y < 0 && o.y > c.y1) { const a = (c.y1 - o.y) / d.y; if (a < bt && this.depth(id, o.x + d.x * a, o.z + d.z * a) <= 0) { bt = a; bid = id } }
        for (let i = 0, j = q.length - 1; i < q.length; j = i++) {
          const ex = q[i][0] - q[j][0], ez = q[i][1] - q[j][1], den = d.x * ez - d.z * ex; if (Math.abs(den) < 1e-9) continue
          const wx = q[j][0] - o.x, wz = q[j][1] - o.z, a = (wx * ez - wz * ex) / den, b = (wx * d.z - wz * d.x) / den
          if (a > 0 && a < bt && b >= 0 && b <= 1) { const y = o.y + d.y * a; if (y >= c.y0 && y <= c.y1) { bt = a; bid = id } }
        }
      }
      if (hl <= 1e-6) break
    }
    return bid >= 0 ? at(bt, bid) : best
  }

  /** A spot near x,z where a person can stand: dry, not too steep, nothing solid within reach. */
  stand(x: number, z: number, reach = 60, fromY = Infinity): P3 | null {
    for (let r = 0, k = 0; r <= reach; r += r < 6 ? 0.75 : 2) {
      const n = r === 0 ? 1 : Math.max(8, Math.ceil((r * 6.283) / 2.5))
      for (let i = 0; i < n; i++, k++) {
        const a = (i / n) * 6.283 + r, px = x + Math.cos(a) * r, pz = z + Math.sin(a) * r, g = this.ground.sample(px, pz, fromY)
        if (g.surface === 'water' || g.surface === 'roof') continue
        const e = 0.6, s = Math.max(Math.abs(this.floor(px + e, pz, g.y + 1) - g.y), Math.abs(this.floor(px - e, pz, g.y + 1) - g.y), Math.abs(this.floor(px, pz + e, g.y + 1) - g.y), Math.abs(this.floor(px, pz - e, g.y + 1) - g.y))
        if (s > 0.55) continue
        let free = true
        for (const id of this.solids.near(px, pz, 0.7)) { const c = this.solids.list[id]; if (c.y1 > g.y + 0.4 && c.y0 < g.y + 1.9 && this.depth(id, px, pz) < 0.6) { free = false; break } }
        if (free) return { x: px, y: g.y, z: pz }
      }
    }
    return null
  }

  /**
   * Moves the flying camera from p by d and keeps it out of the ground and out of buildings. It slides along walls,
   * and what a wall takes away of the way forward is given back as height, so it climbs over instead of getting stuck.
   */
  glide(p: P3, dx: number, dy: number, dz: number, r = 1.3, clear = 1.5): boolean {
    const len = Math.hypot(dx, dy, dz), n = clamp(Math.ceil(len / 0.7), 1, 40), hx = dx / n, hy = dy / n, hz = dz / n; let hit = false
    // Never corrected by much more than it moved: a camera that starts inside something drifts out instead of popping out.
    const most = Math.max(0.08, (len / n) * 1.05)
    for (let s = 0; s < n; s++) {
      const was = p.y; p.x += hx; p.y += hy; p.z += hz
      for (let pass = 0; pass < 3; pass++) {
        let moved = false
        for (const id of this.solids.near(p.x, p.z, r)) {
          const c = this.solids.list[id]
          if (p.y >= c.y1 + r || p.y <= c.y0 - r || (c.x1 - c.x0) * (c.z1 - c.z0) < 2) continue
          const d = this.depth(id, p.x, p.z); if (d >= r) continue
          const out = r - d, up = c.y1 + r - p.y, down = p.y - (c.y0 - r)
          if (was >= c.y1 + r - 0.02 || (up <= out && up <= down)) p.y += Math.min(up, most)
          else if (was <= c.y0 - r + 0.02 || down < out) p.y -= Math.min(down, most)          // under a bridge, an arcade or an overhanging storey
          else { const nx = this.n.x, nz = this.n.z, lost = Math.max(0, -(hx * nx + hz * nz)), along = Math.hypot(hx - nx * -lost, hz - nz * -lost); p.x += nx * Math.min(out, most); p.z += nz * Math.min(out, most); if (lost > along * 0.6 && hy > -lost * 0.5) p.y += lost * 0.9 }
          moved = hit = true
        }
        if (!moved) break
      }
      const e = 0.9, y = p.y + 0.6, b = clear - 0.3, f = Math.max(this.floor(p.x, p.z, y) + clear, this.floor(p.x + e, p.z, y) + b, this.floor(p.x - e, p.z, y) + b, this.floor(p.x, p.z + e, y) + b, this.floor(p.x, p.z - e, y) + b)
      if (p.y < f) { p.y = Math.min(f, p.y + Math.max(most, 0.5)); if (p.y < f - 1.1) p.y = f - 1.1; hit = true }
    }
    return hit
  }
}
