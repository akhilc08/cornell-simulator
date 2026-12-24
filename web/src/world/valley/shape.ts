// Where the far land is and how it bends. Other parts of the world that put things outside CORE (houses, water, roads) use drop().
/** The earth curves away: metres to lower anything at scene x,z. Zero over the campus and the town, full beyond 4.2 km. Refraction included. */
export function drop(x: number, z: number): number {
  const d2 = x * x + z * z, t = Math.min(1, Math.max(0, (Math.sqrt(d2) - 2400) / 1800))
  return (d2 / 14.9e6) * t * t * (3 - 2 * t)
}
export const DROP_GLSL = /* glsl */`
float valleyDrop(vec2 p) { float d2 = dot(p, p), t = clamp((sqrt(d2) - 2400.) / 1800., 0., 1.); return d2 / 14.9e6 * t * t * (3. - 2. * t); }
`

export interface HeightInfo { x0: number; y1: number; size: number; n: number }
/** Bare ground outside CORE for walking and flying, from the same data the picture uses (4 m, then 16 m, then 64 m). */
export class FarGround {
  levels: { x0: number; y1: number; r: number; n: number; a: Uint16Array }[] = []
  constructor(private z0: number, private zs: number) {}
  add(x0: number, y1: number, size: number, n: number, a: Uint16Array): void { this.levels.push({ x0, y1, r: size / n, n, a }) }
  height(x: number, z: number): number | null {
    for (const l of this.levels) {
      const fx = (x - l.x0) / l.r - 0.5, fy = (z + l.y1) / l.r - 0.5
      if (fx < 0 || fy < 0 || fx >= l.n - 1.001 || fy >= l.n - 1.001) continue
      const i = fx | 0, j = fy | 0, u = fx - i, v = fy - j, k = j * l.n + i, a = l.a
      return this.z0 + this.zs * ((a[k] * (1 - u) + a[k + 1] * u) * (1 - v) + (a[k + l.n] * (1 - u) + a[k + l.n + 1] * u) * v) - drop(x, z)
    }
    return null
  }
}
