// Reads and cuts KTX2 files (BasisLZ or zstd) without decoding the pictures. Used by split.mjs and halve.mjs.
import fs from 'node:fs'; import zlib from 'node:zlib'

export function open(file) {
  const b = fs.readFileSync(file), u = o => b.readUInt32LE(o), q = o => Number(b.readBigUInt64LE(o)), n = u(40), k = { b, head: b.subarray(0, 48), w: u(20), h: u(24), layers: Math.max(1, u(32)), array: u(32) > 0, levels: [], scheme: u(44), dfd: b.subarray(u(48), u(48) + u(52)), kvd: b.subarray(u(56), u(56) + u(60)), sgd: b.subarray(q(64), q(64) + q(72)) }
  if (u(36) !== 1 || (k.scheme !== 1 && k.scheme !== 2)) throw new Error(file + ': neither BasisLZ nor zstd')
  for (let i = 0; i < n; i++) { const o = q(80 + i * 24), l = q(88 + i * 24), raw = b.subarray(o, o + l); k.levels.push(k.scheme === 2 ? zlib.zstdDecompressSync(raw) : raw) }
  return k
}
/** A KTX2 file with layers [first, first + n) from level `drop` on, `keep` levels at most. */
export function cut(k, first, n, drop, keep = 99) {
  const L = k.levels.slice(drop, drop + keep), data = [], full = []; let sgd = Buffer.alloc(0)
  if (k.scheme === 2) for (const d of L) { const s = d.length / k.layers, x = d.subarray(first * s, (first + n) * s); full.push(x.length); data.push(zlib.zstdCompressSync(x, { params: { [zlib.constants.ZSTD_c_compressionLevel]: 19 } })) }
  else {
    const books = k.sgd.readUInt32LE(4) + k.sgd.readUInt32LE(8) + k.sgd.readUInt32LE(12) + k.sgd.readUInt32LE(16), at = (l, i) => 20 + (l * k.layers + i) * 20, all = k.levels.length * k.layers, desc = []
    L.forEach((d, l) => { const parts = []; let o = 0; for (let i = first; i < first + n; i++) { const a = at(l + drop, i), e = Buffer.from(k.sgd.subarray(a, a + 20)), put = f => { const p = k.sgd.readUInt32LE(a + f), s = k.sgd.readUInt32LE(a + f + 4); if (s) { parts.push(d.subarray(p, p + s)); e.writeUInt32LE(o, f); o += s } }; put(4); put(12); desc.push(e) } data.push(Buffer.concat(parts)); full.push(0) })
    sgd = Buffer.concat([k.sgd.subarray(0, 20), ...desc, k.sgd.subarray(20 + all * 20, 20 + all * 20 + books)])
  }
  const head = Buffer.from(k.head), idx = Buffer.alloc(32), lev = Buffer.alloc(24 * L.length); head.writeUInt32LE(Math.max(1, k.w >> drop), 20); head.writeUInt32LE(Math.max(1, k.h >> drop), 24); head.writeUInt32LE(k.array ? n : 0, 32); head.writeUInt32LE(L.length, 40)
  let o = 80 + lev.length; const dfd = o; o += k.dfd.length; const kvd = o; o += k.kvd.length; const a = Math.ceil(o / 8) * 8, sg = sgd.length ? a : 0; let p = sgd.length ? a + sgd.length : o; const body = []
  idx.writeUInt32LE(dfd, 0); idx.writeUInt32LE(k.dfd.length, 4); idx.writeUInt32LE(k.kvd.length ? kvd : 0, 8); idx.writeUInt32LE(k.kvd.length, 12); idx.writeBigUInt64LE(BigInt(sg), 16); idx.writeBigUInt64LE(BigInt(sgd.length), 24)
  for (let i = L.length - 1; i >= 0; i--) { lev.writeBigUInt64LE(BigInt(p), i * 24); lev.writeBigUInt64LE(BigInt(data[i].length), i * 24 + 8); lev.writeBigUInt64LE(BigInt(full[i]), i * 24 + 16); body.push(data[i]); p += data[i].length }
  return Buffer.concat([head, idx, lev, k.dfd, k.kvd, ...(sgd.length ? [Buffer.alloc(a - o), sgd] : []), ...body])
}

