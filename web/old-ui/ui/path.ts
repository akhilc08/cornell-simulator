// Camera paths made of keys. The curve is copied from geo/places/path.mjs, which the tours are checked against walls with: keep the two alike.
import type { PathSample, Season, Weather } from './host'

export interface Key { t: number; p: number[]; l: number[]; fov: number }
export interface Caption { t: number; d: number; text: string; place?: string }
export interface Cue { t: number; sound: string }
export interface Shot { seconds: number; into?: 'fade' | 'dissolve' | 'cut'; season?: Season; weather?: Weather; hour: [number, number] | number; ease?: 'both' | 'in' | 'out' | 'none'; keys: Key[]; captions?: Caption[]; cues?: Cue[] }
export interface Tour { slug: string; name: string; about: string; seconds: number; shots: Shot[] }

const h = (x0: number, x1: number, m0: number, m1: number, dt: number, s: number) => { const a = s * s, b = a * s; return (2 * b - 3 * a + 1) * x0 + (b - 2 * a + s) * dt * m0 + (3 * a - 2 * b) * x1 + (b - a) * dt * m1 }
function slopes(ts: number[], xs: number[], startsAtRest: boolean, endsAtRest: boolean): number[] {
  const n = xs.length, d: number[] = [], m: number[] = new Array(n).fill(0); for (let i = 0; i < n - 1; i++) d.push((xs[i + 1] - xs[i]) / (ts[i + 1] - ts[i])); if (n < 2) return m
  for (let i = 1; i < n - 1; i++) { const a = ts[i] - ts[i - 1], b = ts[i + 1] - ts[i]; m[i] = d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] * b + d[i] * a) / (a + b); const lim = 3 * Math.min(Math.abs(d[i - 1]), Math.abs(d[i])); if (Math.abs(m[i]) > lim) m[i] = Math.sign(m[i]) * lim }
  m[0] = startsAtRest ? 0 : d[0]; m[n - 1] = endsAtRest ? 0 : d[n - 2]; return m
}
/** Prepare a shot once, then ask it for any moment. */
export function track(shot: Shot): (t: number) => PathSample {
  const K = shot.keys, ts = K.map(k => k.t), e = shot.ease ?? 'both', a = e === 'both' || e === 'in', b = e === 'both' || e === 'out'
  const chan = [0, 1, 2].map(i => K.map(k => k.p[i])).concat([0, 1, 2].map(i => K.map(k => k.l[i])), [K.map(k => k.fov)]), ms = chan.map(xs => slopes(ts, xs, a, b)), [h0, h1] = Array.isArray(shot.hour) ? shot.hour : [shot.hour, shot.hour]
  return t => {
    const x = Math.min(ts[ts.length - 1], Math.max(ts[0], t)); let i = 0; while (i < ts.length - 2 && x > ts[i + 1]) i++
    const v = chan.map((xs, c) => { if (xs.length < 2) return xs[0]; const dt = ts[i + 1] - ts[i]; return h(xs[i], xs[i + 1], ms[c][i], ms[c][i + 1], dt, (x - ts[i]) / dt) })
    return { e: v[0], n: v[1], z: v[2], le: v[3], ln: v[4], lz: v[5], fov: fit(v[6]), hour: h0 + (h1 - h0) * Math.min(1, Math.max(0, t / shot.seconds)) }
  }
}
/** Shots are framed for a wide screen. On an upright phone the lens opens so that the subject keeps two thirds of its width. */
export function fit(fov: number, aspect = innerWidth / innerHeight): number { if (aspect >= 1.05) return fov; return Math.min(100, 2 * Math.atan(Math.tan(fov * Math.PI / 360) * 1.05 / Math.max(.4, aspect) * (.66 + .34 * Math.min(1, aspect))) * 180 / Math.PI) }
