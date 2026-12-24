// The Cornell Chimes: every bell is the sum of its own measured partials, each a slowly beating, dying sine.
// A bell is linear: struck again while it rings, the two sounds simply add. So one rendering per bell is exact for any tune.
import { BELLS } from './bell-data.ts'

export const KEYS = BELLS.map(b => b.key)
/** Three layers, so that a hard stroke can be brighter than a soft one: the long hum, the ring, and the edge with the knock of the clapper. */
export interface BellSound { low: Float32Array<ArrayBuffer>; mid: Float32Array<ArrayBuffer>; top: Float32Array<ArrayBuffer> }
export const LOW = 12000, MID = 24000

const rng = (seed: number) => () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296 }
/** What the ear makes of a level at this frequency (A weighting), as a factor. */
const aWeight = (f: number) => { const q = f * f; return 1.2589 * (148693636 * q * q) / ((q + 424.36) * Math.sqrt((q + 11599.29) * (q + 544496.41)) * (q + 148693636)) }

export function renderBell(i: number, rate: number, tail = 1): BellSound {
  const b = BELLS[i], r = rng(7919 * (i + 1)), P = b.partials
  // Loudness: the bells of the tower are heard evenly, the great bell a little stronger.
  let e = 0; for (const [q, db] of P) { const a = 10 ** (db / 20) * aWeight(b.hz * q); e += a * a }
  const level = .5 / Math.sqrt(e) * (i === 0 ? 1.15 : 1)
  const layer = (sr: number, lo: number, hi: number, secs: number) => {
    const N = Math.floor(sr * secs), out = new Float32Array(N)
    P.forEach(([q, db, T], k) => {
      const a0 = level * 10 ** (db / 20), f = b.hz * q, split = f * (.0002 + .0011 * r() ** 1.6), share = .1 + .32 * r(), sign = r() < .5 ? -1 : 1, side = r() < .5 ? -1 : 1, late = r()
      if (q < lo || q >= hi || f > sr * .46) return
      // A real casting is never quite round: each partial is a pair a fraction of a hertz apart, and the clapper wakes one more than the other.
      for (const [df, g, t60] of [[0, 1 - share, T], [side * split, share, T * (.9 + .2 * late)]] as const) {
        const w = 2 * Math.PI * (f + df) / sr, d = Math.exp(-6.9078 / (t60 * sr)), c = 2 * d * Math.cos(w), dd = d * d, n1 = Math.min(N, Math.ceil(t60 * 1.35 * sr))
        let y1 = Math.sin(-w) / d, y2 = Math.sin(-2 * w) / dd; const a = a0 * g * sign                     // starts at zero and swings out: no click
        for (let n = 0; n < n1; n++) { const y = c * y1 - dd * y2; y2 = y1; y1 = y; out[n] += a * y }
      }
      void k
    })
    const F = Math.min(N, Math.floor(sr * secs * .22)); for (let n = 0; n < F; n++) { const x = n / F; out[N - 1 - n] *= x * x * (3 - 2 * x) }
    return out
  }
  const T = (lo: number, hi: number) => Math.max(...P.filter(p => p[0] >= lo && p[0] < hi && p[1] > -34).map(p => p[2] * (1 + p[1] / 60)))
  const low = layer(LOW, 0, 1.7, Math.min(24, T(0, 1.7) * .8) * tail), mid = layer(MID, 1.7, 4.7, Math.min(8, T(1.7, 4.7) * 1.05)), top = layer(rate, 4.7, 99, Math.min(5, T(4.7, 99) * .95))
  // The clapper: iron on bronze, a few milliseconds, well under the ring.
  let l1 = 0, l2 = 0; const M = Math.floor(rate * .03), k1 = 1 - Math.exp(-2 * Math.PI * 5200 / rate), k2 = 1 - Math.exp(-2 * Math.PI * 700 / rate)
  for (let n = 0; n < M; n++) { const t = n / rate, x = r() * 2 - 1; l1 += k1 * (x - l1); l2 += k2 * (l1 - l2); top[n] += (l1 - l2) * .11 * Math.min(1, t / .0004) * Math.exp(-t * 260) }
  return { low, mid, top }
}
