// Step 6. Raw tiles -> three levels of detail for the browser. node pack.mjs [region]
// Tile borders of the two near levels are never moved, so neighbours fit without cracks. The far level is a plain surface that reaches a little into its neighbours.
// <tx>_<ty>.0.bin and .1.bin near and middle, far.bin all tiles coarse, index.json. Each mesh: vertex buffer then index buffer, meshopt codec. Vertex, 16 bytes:
// u16 x, y, z (scene axes, over the tile's box), u16 level of the nearest water (metres = box y - 4 + v * (box size + 8) / 65535),
// u8 occlusion, u8 raggedness, i8 smooth normal x, z (y is up), u8 nearness of water, u8 spray, u8 seep, u8 spare
import { readFileSync, writeFileSync, readdirSync, mkdirSync } from 'node:fs'
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads'
import { homedir } from 'node:os'
const { MeshoptEncoder: E, MeshoptSimplifier: S } = await import(homedir() + '/far-above/web/node_modules/meshoptimizer/index.js')
await E.ready; await S.ready
const W = homedir() + '/scratch/gorge/tiles/', OUT = homedir() + '/far-above/web/public/gen/gorge/'
const LEVELS = [{ err: 0.024, ao: 0.11 }, { err: 0.12, ao: 0.09 }]
function pack(P, N, A, eta, X, I, box) {
  const [remap, n] = E.reorderMesh(I, true, false), v = new DataView(new ArrayBuffer(n * 16)), [x0, y0, z0, s] = box, size = s * 65535
  for (let i = 0; i < P.length / 3; i++) { const j = remap[i]; if (j === 0xffffffff) continue; const o = j * 16, q = a => Math.max(0, Math.min(65535, Math.round(a)))
    v.setUint16(o, q((P[i * 3] - x0) / s), true); v.setUint16(o + 2, q((P[i * 3 + 2] - y0) / s), true); v.setUint16(o + 4, q((-P[i * 3 + 1] - z0) / s), true); v.setUint16(o + 6, q((eta[i] - y0 + 4) / (size + 8) * 65535), true)
    v.setUint8(o + 8, A ? A[i * 2] : 235); v.setUint8(o + 9, A ? A[i * 2 + 1] : 128); v.setInt8(o + 10, Math.round(N[i * 3] * 127)); v.setInt8(o + 11, Math.round(-N[i * 3 + 1] * 127)); for (let k = 0; k < 4; k++) v.setUint8(o + 12 + k, X[i * 4 + k]) }
  const vb = E.encodeVertexBuffer(new Uint8Array(v.buffer), n, 16), small = n < 65536, ix = small ? new Uint16Array(I) : I, ib = E.encodeIndexBuffer(new Uint8Array(ix.buffer, ix.byteOffset, ix.byteLength), I.length, small ? 2 : 4), pad = b => Buffer.concat([b, Buffer.alloc((4 - b.length % 4) % 4)])
  return { data: Buffer.concat([pad(Buffer.from(vb)), pad(Buffer.from(ib))]), n, i: I.length, vb: vb.length, ib: ib.length }
}
const load = f => { const b = readFileSync(W + f); return b.buffer.slice(b.byteOffset, b.byteOffset + b.length) }
function one(f) {
  const ab = load(f), [nv, nt] = new Uint32Array(ab, 0, 2); let o = 8
  const P = new Float32Array(ab, o, nv * 3); o += nv * 12; const N = new Float32Array(ab, o, nv * 3); o += nv * 12; const A = new Uint8Array(ab, o, nv * 2); o += nv * 2; o += (4 - o % 4) % 4; let I = new Uint32Array(ab, o, nt * 3)
  const wb = load(f.replace('.raw', '.wet')), eta = new Float32Array(wb, 0, nv), X = new Uint8Array(wb, nv * 4)
  const fb = load(f.replace('.raw', '.far')), [fn, ft] = new Uint32Array(fb, 0, 2), FP = new Float32Array(fb, 8, fn * 3), FN = new Float32Array(fb, 8 + fn * 12, fn * 3), FE = new Float32Array(fb, 8 + fn * 24, fn), FX = new Uint8Array(fb, 8 + fn * 28, fn * 4), FI = new Uint32Array(fb, 8 + fn * 32, ft * 3)
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9], grow = (Q, i) => [Q[i * 3], Q[i * 3 + 2], -Q[i * 3 + 1]].forEach((q, k) => { lo[k] = Math.min(lo[k], q); hi[k] = Math.max(hi[k], q) }); for (let i = 0; i < nv; i++) grow(P, i); for (const i of FI) grow(FP, i)
  const size = Math.max(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]), box = [lo[0], lo[1], lo[2], size / 65535], ao = new Float32Array(nv); for (let i = 0; i < nv; i++) ao[i] = A[i * 2] / 255
  const name = f.replace('.raw', '').split('_').slice(1).join('_'), out = []
  for (const L of LEVELS) { I = S.simplifyWithAttributes(I, P, 3, ao, 1, [L.ao], null, 0, L.err, ['LockBorder', 'ErrorAbsolute', 'Prune'])[0]; out.push(pack(P, N, A, eta, X, new Uint32Array(I), box)) }
  const F = S.simplify(FI, FP, 3, 0, 0.12, ['LockBorder', 'ErrorAbsolute'])[0]; out.push(pack(FP, FN, null, FE, FX, new Uint32Array(F), box))
  writeFileSync(OUT + name + '.0.bin', out[0].data); writeFileSync(OUT + name + '.1.bin', out[1].data)
  return { name, region: f.split('_')[0], box: [...lo, ...hi].map(v => +v.toFixed(3)), at: box, lod: out.map(q => [q.n, q.i, q.vb, q.ib]), far: out[2].data, raw: nt }
}
if (isMainThread) {
  mkdirSync(OUT, { recursive: true }); const only = process.argv[2]; const files = readdirSync(W).filter(f => f.endsWith('.raw') && (!only || f.startsWith(only + '_')))
  let next = 0; const res = []; const t0 = Date.now()
  await Promise.all(Array.from({ length: 12 }, () => new Promise((ok, no) => { const w = new Worker(new URL(import.meta.url), { workerData: 1 }); w.on('error', no); const go = () => next < files.length ? w.postMessage(files[next++]) : (w.terminate(), ok()); w.on('message', r => { r.far = Buffer.from(r.far); res.push(r); go() }); go() })))
  res.sort((a, b) => a.name < b.name ? -1 : 1); let off = 0; const far = []; for (const r of res) { far.push(r.far); r.farAt = off; off += r.far.length; delete r.far }
  writeFileSync(OUT + 'far.bin', Buffer.concat(far)); writeFileSync(OUT + 'index.json', JSON.stringify({ version: Date.now(), stride: 16, tiles: res.map(({ raw, ...r }) => r) }))
  const sum = k => res.reduce((s, r) => s + r.lod[k][1] / 3, 0), by = k => res.reduce((s, r) => s + r.lod[k][2] + r.lod[k][3], 0) / 1e6
  console.log(res.length, 'tiles, raw', res.reduce((s, r) => s + r.raw, 0), 'triangles ->', [0, 1, 2].map(k => `${sum(k) | 0} (${by(k).toFixed(1)} MB)`).join(' / '), 'biggest', Math.max(...res.map(r => r.lod[0][1] / 3 | 0)), ((Date.now() - t0) / 1000).toFixed(0) + ' s')
} else { parentPort.on('message', f => parentPort.postMessage(one(f))) }
