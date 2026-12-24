// How the open air of the campus answers the bells: first echoes from the real walls that can throw the sound to the listener,
// then what trees, roofs and the valley scatter back. Walls come from the OpenStreetMap footprints in /data/map.json.
export interface Echo { delay: number; gain: number; pan: number }
const V = 343, TOWER = { e: 0, n: 0, z: 288 }

/** Sound lost to the air on the way, as a corner frequency: 3 dB at 3.8 kHz over 100 m, 1.5 kHz over 500 m (ISO 9613, 10 degrees, 70 percent). */
export const airCorner = (d: number) => Math.min(19000, Math.max(500, 3800 * (Math.max(d, 4) / 100) ** -.57))

export class Walls {
  private w: Float32Array = new Float32Array(0)
  constructor(map: any) { const a: number[] = []; for (const [ring] of map?.building ?? []) for (let i = 0; i + 3 < ring.length; i += 2) if (Math.hypot(ring[i + 2] - ring[i], ring[i + 3] - ring[i + 1]) > 9) a.push(ring[i], ring[i + 1], ring[i + 2], ring[i + 3]); this.w = Float32Array.from(a) }
  /** Mirror the belfry in every wall; keep the mirrors the listener could see it in. Delays count from the direct sound. */
  echoes(e: number, n: number, z: number, ground: number, most = 10): Echo[] {
    const w = this.w, S = TOWER, d0 = Math.hypot(e, n, z - S.z), out: Echo[] = [], az0 = Math.atan2(-e, -n)
    for (let i = 0; i < w.length; i += 4) {
      const ax = w[i], ay = w[i + 1], ex = w[i + 2] - ax, ey = w[i + 3] - ay, L2 = ex * ex + ey * ey, L = Math.sqrt(L2), nx = -ey / L, ny = ex / L, s = (S.e - ax) * nx + (S.n - ay) * ny, l = (e - ax) * nx + (n - ay) * ny
      if (s * l <= 0 || Math.abs(l) > 420) continue                                                     // the wall stands between them, or is too far off
      const mx = S.e - 2 * s * nx, my = S.n - 2 * s * ny, dx = e - mx, dy = n - my, u = s / (s + l), px = mx + dx * u, py = my + dy * u, t = ((px - ax) * ex + (py - ay) * ey) / L2
      if (t < 0 || t > 1) continue
      const path = Math.hypot(dx, dy, z - S.z), h = S.z + (z - S.z) * u; if (h > ground + 17 || h < ground - 6) continue
      const delay = (path - d0) / V; if (delay < .012 || delay > 1.6) continue
      out.push({ delay, gain: .62 * d0 / path * Math.min(1, L / 24), pan: Math.sin(Math.atan2(px - e, py - n) - az0) * .85 })
    }
    out.sort((a, b) => b.gain - a.gain); const keep: Echo[] = []; for (const q of out) { if (keep.length >= most) break; if (keep.every(k => Math.abs(k.delay - q.delay) > .009)) keep.push(q) } return keep
  }
}

/** The answer as a stereo impulse response. `soft` 0..1: leaves and snow swallow it. */
export function impulse(rate: number, echoes: Echo[], soft = 0, seed = 4242): [Float32Array<ArrayBuffer>, Float32Array<ArrayBuffer>] {
  const N = Math.floor(rate * 3.2), ch: [Float32Array<ArrayBuffer>, Float32Array<ArrayBuffer>] = [new Float32Array(N), new Float32Array(N)]; const r = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 2147483648 - 1 }
  for (const { delay, gain, pan } of echoes) {
    // A stone front is rough: the echo is a short scatter, duller than the bell.
    const n0 = Math.floor(delay * rate), M = Math.floor(rate * .022), gl = Math.cos((pan + 1) * Math.PI / 4), gr = Math.sin((pan + 1) * Math.PI / 4); let y = 0, e = 0; const s = new Float32Array(M)
    for (let k = 0; k < M; k++) { y += .34 * (r() * Math.exp(-k / (rate * .0032)) - y); s[k] = y; e += y * y } const g = gain * (1 - .45 * soft) / Math.sqrt(e); for (let k = 0; k < M && n0 + k < N; k++) { ch[0][n0 + k] += s[k] * g * gl; ch[1][n0 + k] += s[k] * g * gr }
  }
  const T1 = 1.5 - .6 * soft, T2 = 4.6 - 1.4 * soft, build = .09
  for (let c = 0; c < 2; c++) { let y = 0; for (let n = Math.floor(.014 * rate); n < N; n++) { const t = n / rate, a = .34 - .26 * Math.min(1, t / 1.6); y += a * (r() - y); ch[c][n] += y * (1 - Math.exp(-t / build)) * (.026 * Math.exp(-6.908 * t / T1) + .0036 * Math.exp(-6.908 * t / T2)) * (1 - .35 * soft) } const F = Math.floor(rate * .4); for (let n = 0; n < F; n++) ch[c][N - 1 - n] *= n / F }
  return ch
}
