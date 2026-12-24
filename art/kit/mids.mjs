// Middle level of every landmark, made from its finest one: same materials, texture places and windows, fewer triangles. Runs on the build machine:  node art/kit/mids.mjs [slug...]
// Writes gen/heroes/<slug>.mid.glb and mids.json { slug: { file, tris, kb, hash } }. heroes.ts uses an entry only while its hash is that of the landmark, so a rebuilt landmark falls back until this has run again.
import { readFileSync, writeFileSync, existsSync, statSync, unlinkSync } from 'node:fs'; import { execFileSync } from 'node:child_process'; import { createRequire } from 'node:module'; import path from 'node:path'
const root = path.join(path.dirname(new URL(import.meta.url).pathname), '../..'), D = root + '/web/public/gen/heroes/', { MeshoptDecoder: C, MeshoptSimplifier: S } = await import('file://' + createRequire(root + '/web/package.json').resolve('meshoptimizer')); await C.ready; await S.ready
const TARGET = 80000, ERROR = .03, T = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array }, N = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 }
const man = JSON.parse(readFileSync(D + 'manifest.json')).heroes, out = existsSync(D + 'mids.json') ? JSON.parse(readFileSync(D + 'mids.json')) : {}, want = process.argv.slice(2)
for (const [slug, i] of Object.entries(man)) {
  if (want.length && !want.includes(slug)) continue; const src = `${D}${slug}.lod0.glb`; if (!i.lods?.[0] || i.lods[0].tris < 90000 || !existsSync(src)) continue
  const hash = i.hash ?? String(i.lods[0].tris); if (out[slug]?.hash === hash && existsSync(`${D}${slug}.mid.glb`) && !want.length) continue
  const b = readFileSync(src), jl = b.readUInt32LE(12), g = JSON.parse(b.subarray(20, 20 + jl)), bin = 28 + jl, view = k => { const e = g.bufferViews[k].extensions.EXT_meshopt_compression, d = new Uint8Array(e.count * e.byteStride); C.decodeGltfBuffer(d, e.count, e.byteStride, b.subarray(bin + (e.byteOffset ?? 0), bin + (e.byteOffset ?? 0) + e.byteLength), e.mode, e.filter); return { d, s: e.byteStride } }
  const raw = [], spec = { out: `${D}${slug}.mid.glb`, meshes: [] }; let at = 0, tris = 0; const by = []; const put = a => { const o = at; raw.push(Buffer.from(a.buffer, a.byteOffset, a.byteLength)); at += a.byteLength; const p = (4 - at % 4) % 4; if (p) { raw.push(Buffer.alloc(p)); at += p } return o }
  for (const n of g.nodes) {
    const p = g.meshes[n.mesh].primitives[0], A = {}, attrs = {}; let count = 0
    for (const [k, a] of Object.entries(p.attributes)) { const c = g.accessors[a], { d, s } = view(c.bufferView), Q = T[c.componentType], v = new Q(d.buffer, 0, d.byteLength / Q.BYTES_PER_ELEMENT), st = s / Q.BYTES_PER_ELEMENT, m = N[c.type]; count = c.count
      const flat = k === 'POSITION' || k === 'NORMAL' || Q === Float32Array, o = flat ? new Float32Array(count * m) : new Uint8Array(count * m); for (let q = 0; q < count; q++) for (let c2 = 0; c2 < m; c2++) { const x = v[q * st + c2]; o[q * m + c2] = k === 'POSITION' ? x * n.scale[0] + n.translation[c2] : k === 'NORMAL' ? x / 127 : x } A[k] = { o, m, t: flat ? 'float32' : 'uint8' } }
    const ic = g.accessors[p.indices], iv = view(ic.bufferView); let idx = new Uint32Array(new T[ic.componentType](iv.d.buffer, 0, ic.count))
    if (n.name === 'opaque') {
      const uv = A.TEXCOORD_0.o, nr = A.NORMAL.o, at5 = new Float32Array(count * 5); for (let q = 0; q < count; q++) { at5.set([nr[q * 3], nr[q * 3 + 1], nr[q * 3 + 2], uv[q * 2], uv[q * 2 + 1]], q * 5) }
      // Across hard edges, but never where two materials or two pieces of texture meet: there the wall would smear. Normals are made new afterwards.
      const seen = new Map(), lock = new Uint8Array(count), id = A._MATID.o, P = A.POSITION.o, key = q => P[q * 3].toFixed(4) + P[q * 3 + 1].toFixed(4) + P[q * 3 + 2].toFixed(4), keys = Array.from({ length: count }, (_, q) => key(q))
      for (let q = 0; q < count; q++) { const k = keys[q], o = seen.get(k); if (o === undefined) seen.set(k, { m: id[q], u: uv[q * 2], v: uv[q * 2 + 1], x: false }); else if (o.m !== id[q] || Math.abs(o.u - uv[q * 2]) > .004 || Math.abs(o.v - uv[q * 2 + 1]) > .004) o.x = true }
      for (let q = 0; q < count; q++) if (seen.get(keys[q]).x) lock[q] = 2
      ;[idx] = S.simplifyWithAttributes(idx, P, 3, at5, 5, [.012, .012, .012, .05, .05], lock, TARGET * 3, ERROR, ['ErrorAbsolute', 'Prune', 'Permissive'])
      // A corner keeps its smooth normal only where that still fits the face it lies on.
      const add = { q: [], n: [] }, made = new Map(); let next = count
      for (let t = 0; t < idx.length; t += 3) { const [a, b2, c] = [idx[t] * 3, idx[t + 1] * 3, idx[t + 2] * 3], ux = P[b2] - P[a], uy = P[b2 + 1] - P[a + 1], uz = P[b2 + 2] - P[a + 2], vx = P[c] - P[a], vy = P[c + 1] - P[a + 1], vz = P[c + 2] - P[a + 2]; let x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx; const l = Math.hypot(x, y, z); if (l < 1e-12) continue; x /= l; y /= l; z /= l
        for (let k = 0; k < 3; k++) { const q = idx[t + k]; if (nr[q * 3] * x + nr[q * 3 + 1] * y + nr[q * 3 + 2] * z > .94) continue; const kk = `${q}|${Math.round(x * 20)}|${Math.round(y * 20)}|${Math.round(z * 20)}`; let m = made.get(kk); if (m === undefined) { m = next++; made.set(kk, m); add.q.push(q); add.n.push(x, y, z) } idx[t + k] = m } }
      for (const [k, a] of Object.entries(A)) { const o = new a.o.constructor(next * a.m); o.set(a.o); add.q.forEach((q, h) => { for (let c = 0; c < a.m; c++) o[(count + h) * a.m + c] = k === 'NORMAL' ? add.n[h * 3 + c] : a.o[q * a.m + c] }); a.o = o }
      count = next
    }
    // only the vertices that are left
    const map = new Int32Array(count).fill(-1); let k2 = 0; const ix = new Uint32Array(idx.length); idx.forEach((q, j) => { if (map[q] < 0) map[q] = k2++; ix[j] = map[q] }); tris += ix.length / 3; by.push(n.name + ' ' + ix.length / 3)
    for (const [k, a] of Object.entries(A)) { const o = new a.o.constructor(k2 * a.m); for (let q = 0; q < count; q++) if (map[q] >= 0) for (let c = 0; c < a.m; c++) o[map[q] * a.m + c] = a.o[q * a.m + c]; attrs[k] = { t: a.t, n: a.m, offset: put(o) } }
    spec.meshes.push({ name: n.name, count: k2, attributes: attrs, index: { t: 'uint32', offset: put(ix), count: ix.length } })
  }
  const f = `/tmp/fa-mid-${slug}.raw`; writeFileSync(f, Buffer.concat(raw)); writeFileSync(f + '.json', JSON.stringify(spec)); execFileSync(process.execPath, [root + '/art/kit/pack.mjs', f]); unlinkSync(f); unlinkSync(f + '.json')
  // the weather maps are named in the meshes' extras
  { const o = readFileSync(spec.out), l = o.readUInt32LE(12), j = JSON.parse(o.subarray(20, 20 + l)), rest = o.subarray(20 + l); j.meshes.forEach(m => { const e = g.meshes.find(q => q.name === m.name)?.extras; if (e) m.extras = e }); let s = Buffer.from(JSON.stringify(j)); s = Buffer.concat([s, Buffer.alloc((4 - s.length % 4) % 4, 32)]); const h = Buffer.alloc(20); o.copy(h, 0, 0, 20); h.writeUInt32LE(20 + s.length + rest.length, 8); h.writeUInt32LE(s.length, 12); writeFileSync(spec.out, Buffer.concat([h, s, rest])) }
  out[slug] = { file: `heroes/${slug}.mid.glb`, tris, kb: Math.round(statSync(spec.out).size / 1024), hash }; writeFileSync(D + 'mids.json', JSON.stringify(out)); console.log(slug.padEnd(28), i.lods[0].tris, '->', tris, `${i.lods[0].kb} -> ${out[slug].kb} kB`, by.join(', '))
}
