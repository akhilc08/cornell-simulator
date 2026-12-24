// Dry bells to a WAV file, without a browser:  node bells-wav.mjs out.wav alma-mater|evening-song|clock:HH:MM|key:C [seconds]
import fs from 'node:fs'
import { renderBell, KEYS, LOW, MID } from '../bell-render.ts'
import { TUNES, unroll } from '../tunes.ts'
const [out, what, secs] = process.argv.slice(2), SR = 48000
export function wav(ch, sr) { const n = ch[0].length, c = ch.length, b = Buffer.alloc(44 + n * c * 2); b.write('RIFF', 0); b.writeUInt32LE(36 + n * c * 2, 4); b.write('WAVEfmt ', 8); b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(c, 22); b.writeUInt32LE(sr, 24); b.writeUInt32LE(sr * c * 2, 28); b.writeUInt16LE(c * 2, 32); b.writeUInt16LE(16, 34); b.write('data', 36); b.writeUInt32LE(n * c * 2, 40); for (let i = 0; i < n; i++) for (let k = 0; k < c; k++) b.writeInt16LE(Math.max(-32768, Math.min(32767, Math.round(ch[k][i] * 32767))), 44 + (i * c + k) * 2); return b }
let S, L
if (what.startsWith('key:')) { S = [{ t: .1, key: what.slice(4), v: .85 }]; L = 20 } else { const u = unroll(TUNES.find(t => t.id === what)); S = u.strikes; L = u.length + 6 } if (secs) { L = +secs; S = S.filter(s => s.t < L) }
const N = Math.floor(L * SR), y = new Float32Array(N), cache = new Map(), t0 = performance.now()
for (const k of new Set(S.map(s => s.key))) cache.set(k, renderBell(KEYS.indexOf(k), SR)); console.log('cast', cache.size, 'bells in', Math.round(performance.now() - t0), 'ms', 'MB', [...cache.values()].reduce((a, b) => a + b.low.length + b.mid.length + b.top.length, 0) * 4 / 1e6)
const add = (d, sr, g, at) => { const r = sr / SR, n0 = Math.round(at * SR); for (let n = 0; ; n++) { const x = n * r, i = x | 0; if (i + 1 >= d.length || n0 + n >= N) break; y[n0 + n] += g * (d[i] + (d[i + 1] - d[i]) * (x - i)) } }
for (const s of S) { const b = cache.get(s.key); add(b.low, LOW, s.v ** .9, s.t); add(b.mid, MID, s.v ** 1.1, s.t); add(b.top, SR, s.v ** 1.75 * 1.05, s.t) }
let pk = 0; for (const v of y) pk = Math.max(pk, Math.abs(v)); console.log('peak before scaling', pk.toFixed(3)); const g = .7 / pk; for (let i = 0; i < N; i++) y[i] *= g
fs.writeFileSync(out, wav([y], SR)); console.log(out, L.toFixed(1), 's')
