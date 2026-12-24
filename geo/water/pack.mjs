// Step 6. Creek surface for the browser: gen/water/creek.{json,bin}. Two levels per tile. Vertex, 16 bytes:
// u16 x, y, z over the box, u16 depth in mm, i8 velocity east and south (signed square root over 9 m/s), u8 foam, u8 falling, 4 spare
import { readFileSync, writeFileSync, readdirSync } from 'node:fs'
import { homedir } from 'node:os'
const { MeshoptEncoder: E, MeshoptSimplifier: S } = await import(homedir() + '/far-above/web/node_modules/meshoptimizer/index.js'); await E.ready; await S.ready
const W = homedir() + '/scratch/gorge/creek/', OUT = homedir() + '/far-above/web/public/gen/water/', out = [], parts = []; let off = 0, sum = [0, 0]
const root = v => Math.round(Math.sign(v) * Math.sqrt(Math.min(1, Math.abs(v) / 9)) * 127)
for (const f of readdirSync(W).filter(f => f.endsWith('.raw')).sort()) {
  const b = readFileSync(W + f), ab = b.buffer.slice(b.byteOffset, b.byteOffset + b.length), [n, t] = new Uint32Array(ab, 0, 2), P = new Float32Array(ab, 8, n * 3), A = new Float32Array(ab, 8 + n * 12, n * 5); let I = new Uint32Array(ab, 8 + n * 32, t * 3)
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (let i = 0; i < n; i++) [P[i * 3], P[i * 3 + 2], -P[i * 3 + 1]].forEach((q, k) => { lo[k] = Math.min(lo[k], q); hi[k] = Math.max(hi[k], q) })
  const s = Math.max(...hi.map((q, k) => q - lo[k])) / 65535, lod = []
  for (const [k, L] of [{ e: 0.012, w: [0.15, 0.03, 0.03, 0.12, 0.1] }, { e: 0.09, w: [0.1, 0.02, 0.02, 0.1, 0.1] }].entries()) {
    I = S.simplifyWithAttributes(I, P, 3, A, 5, L.w, null, 0, L.e, ['LockBorder', 'ErrorAbsolute'])[0]; const J = new Uint32Array(I), [remap, m] = E.reorderMesh(J, true, false), v = new DataView(new ArrayBuffer(m * 16))
    for (let i = 0; i < n; i++) { const j = remap[i]; if (j === 0xffffffff) continue; const o = j * 16, u = q => Math.max(0, Math.min(65535, Math.round(q)))
      v.setUint16(o, u((P[i * 3] - lo[0]) / s), true); v.setUint16(o + 2, u((P[i * 3 + 2] - lo[1]) / s), true); v.setUint16(o + 4, u((-P[i * 3 + 1] - lo[2]) / s), true); v.setUint16(o + 6, u(A[i * 5] * 1000), true)
      v.setInt8(o + 8, root(A[i * 5 + 1])); v.setInt8(o + 9, root(-A[i * 5 + 2])); v.setUint8(o + 10, Math.round(A[i * 5 + 3] * 255)); v.setUint8(o + 11, Math.round(A[i * 5 + 4] * 255)) }
    const vb = E.encodeVertexBuffer(new Uint8Array(v.buffer), m, 16), small = m < 65536, ix = small ? new Uint16Array(J) : J, ib = E.encodeIndexBuffer(new Uint8Array(ix.buffer), J.length, small ? 2 : 4), pad = q => Buffer.concat([Buffer.from(q), Buffer.alloc((4 - q.length % 4) % 4)])
    const d = Buffer.concat([pad(vb), pad(ib)]); parts.push(d); lod.push([m, J.length, vb.length, ib.length, off]); off += d.length; sum[k] += J.length / 3
  }
  out.push({ name: f.replace('.raw', ''), box: [...lo, ...hi].map(q => +q.toFixed(3)), at: [...lo, s], lod })
}
const pools = [], spray = []; let sn = 0
for (const f of readdirSync(W)) { if (f.endsWith('.pools')) pools.push(...JSON.parse(readFileSync(W + f))); if (f.endsWith('.spray')) { const b = readFileSync(W + f); spray.push(b); sn += b.length / 24 } }
const sprayAt = off; parts.push(...spray); off += sn * 24
writeFileSync(OUT + 'creek.bin', Buffer.concat(parts)); writeFileSync(OUT + 'creek.json', JSON.stringify({ stride: 16, tiles: out, pools, spray: { at: sprayAt, count: sn } })); console.log(out.length, 'tiles', sum.map(q => q | 0).join(' / '), 'triangles', (off / 1e6).toFixed(1), 'MB')
