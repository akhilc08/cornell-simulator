// Numbers that fill space evenly. Each question a sub-frame asks (where in the pixel, where on the sun, which part of the sky, where in the lens)
// gets its own Sobol pair, Owen-scrambled and shuffled, so that every prefix of the sequence is well spread and the questions do not lock step.
const rev = (x: number): number => {
  x = ((x >>> 1) & 0x55555555) | ((x & 0x55555555) << 1); x = ((x >>> 2) & 0x33333333) | ((x & 0x33333333) << 2)
  x = ((x >>> 4) & 0x0f0f0f0f) | ((x & 0x0f0f0f0f) << 4); x = ((x >>> 8) & 0x00ff00ff) | ((x & 0x00ff00ff) << 8); return (x >>> 16) | (x << 16)
}
const mix = (x: number, s: number): number => { x = (x + s) | 0; x ^= Math.imul(x, 0x6c50b47c); x ^= Math.imul(x, 0xb82f1e52); x ^= Math.imul(x, 0xc7afe638); x ^= Math.imul(x, 0x8d22f6e6); return x }
/** Nested uniform scramble (Laine and Karras 2011, Burley 2020). */
const owen = (x: number, s: number): number => rev(mix(rev(x), s))
const second = (i: number): number => { let y = 0, v = 0x80000000; for (let n = i >>> 0; n; n >>>= 1, v = (v ^ (v >>> 1)) >>> 0) if (n & 1) y ^= v; return y }
const seedOf = (a: number, b: number): number => { let h = Math.imul(a ^ 0x9e3779b9, 0x85ebca6b) ^ Math.imul(b + 0x165667b1, 0xc2b2ae35); h ^= h >>> 15; h = Math.imul(h, 0x2c1b3c6d); h ^= h >>> 13; return h | 0 }
const unit = (x: number): number => (x >>> 0) / 4294967296

/** Point i of the pair called `what`. Different seeds give independent sequences (for error estimates and for film frames). */
export function pair(i: number, what: number, seed = 0): [number, number] {
  const a = seedOf(what * 4 + 1, seed), n = owen(i | 0, a)
  return [unit(owen(rev(n), seedOf(what * 4 + 2, seed))), unit(owen(second(n), seedOf(what * 4 + 3, seed)))]
}
export const ASK = { pixel: 0, key: 1, sky: 2, turn: 3, lens: 4, time: 5, lamp: 6, mirror: 7, sky2: 8, sky3: 9, sky4: 10 } as const

/** Offsets in pixels that together make a Blackman-Harris filter of the given width: sharp, no ringing, no jagged edge left. */
export class PixelFilter {
  private x: Float64Array
  constructor(width = 1.8, n = 1024) {
    const f = (t: number) => { const a = 2 * Math.PI * (t + 0.5); return 0.35875 - 0.48829 * Math.cos(a) + 0.14128 * Math.cos(2 * a) - 0.01168 * Math.cos(3 * a) }
    const c = new Float64Array(n + 1); for (let i = 0; i < n; i++) c[i + 1] = c[i] + f((i + 0.5) / n - 0.5)
    this.x = new Float64Array(n + 1); let k = 0
    for (let i = 0; i <= n; i++) { const t = (i / n) * c[n]; while (k < n - 1 && c[k + 1] < t) k++; this.x[i] = ((k + (t - c[k]) / Math.max(c[k + 1] - c[k], 1e-12)) / n - 0.5) * width }
  }
  at(u: number): number { const n = this.x.length - 1, q = Math.min(u, 0.999999) * n, i = Math.floor(q); return this.x[i] + (this.x[i + 1] - this.x[i]) * (q - i) }
}

/** Radius (0..1) of a point on the sun's disc for a uniform number, brighter towards the middle as the real disc is. */
export function sunRadius(u: number): number {
  // Share of light inside radius r for limb darkening 1 - 0.6 (1 - sqrt(1 - r^2)): (0.4 r^2 + 0.4 (1 - (1 - r^2)^1.5)) / 0.8
  let a = 0, b = 1; for (let i = 0; i < 24; i++) { const r = (a + b) / 2, q = 1 - r * r; if (0.5 * r * r + 0.5 * (1 - q * Math.sqrt(q)) < u) a = r; else b = r } return (a + b) / 2
}

/** A point in the opening of a lens with n straight blades, slightly rounded, as offsets of -1..1. */
export function aperture(u: number, v: number, blades = 7, round = 0.35, turn = 0.3): [number, number] {
  // concentric map to the disc, then pull the rim in to the polygon
  const x = 2 * u - 1, y = 2 * v - 1; if (x === 0 && y === 0) return [0, 0]
  const [r, a] = Math.abs(x) > Math.abs(y) ? [x, (Math.PI / 4) * (y / x)] : [y, Math.PI / 2 - (Math.PI / 4) * (x / y)]
  const R = Math.abs(r), A = r < 0 ? a + Math.PI : a, w = (2 * Math.PI) / blades, q = (((A + turn) % w) + w) % w - w / 2, edge = Math.cos(w / 2) / Math.cos(q), k = R * (edge + (1 - edge) * round)
  return [Math.cos(A) * k, Math.sin(A) * k]
}
