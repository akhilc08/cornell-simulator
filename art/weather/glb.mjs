// GLB with EXT_meshopt_compression <-> raw arrays on disk, so that Python can add a second UV set and nothing else changes.
//   node glb.mjs unpack in.glb dir              dir/spec.json + dir/<mesh>.<ATTRIBUTE>.bin (values exactly as stored, integers stay integers)
//   node glb.mjs pack   dir out.glb             reads the same files back; spec.json may name new attributes and extras
import { readFileSync, writeFileSync, existsSync, mkdirSync, renameSync } from 'node:fs'
import { execSync } from 'node:child_process'
const root = process.env.NPM_ROOT || execSync('npm root -g').toString().trim()
const at = [`${root}/@gltf-transform/cli/node_modules/meshoptimizer/index.js`, `${root}/@gltf-transform/cli/node_modules/meshoptimizer/index.module.js`].find(existsSync)
const { MeshoptEncoder: E, MeshoptDecoder: D } = await import(at); await E.ready; await D.ready
const TYPES = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array }, NAME = { 5120: 'i1', 5121: 'u1', 5122: 'i2', 5123: 'u2', 5125: 'u4', 5126: 'f4' }, CODE = Object.fromEntries(Object.entries(NAME).map(([k, v]) => [v, +k])), N = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 }
const bytes = (a) => new Uint8Array(a.buffer, a.byteOffset, a.byteLength)

function unpack(file, dir) {
  const b = readFileSync(file), jl = b.readUInt32LE(12), g = JSON.parse(b.subarray(20, 20 + jl).toString()), bin = b.subarray(28 + jl); mkdirSync(dir, { recursive: true }); const cache = new Map()
  const view = (i) => {
    if (cache.has(i)) return cache.get(i); const v = g.bufferViews[i], x = v.extensions?.EXT_meshopt_compression; let r
    if (x) { const out = new Uint8Array(x.count * x.byteStride); D.decodeGltfBuffer(out, x.count, x.byteStride, bin.subarray(x.byteOffset ?? 0, (x.byteOffset ?? 0) + x.byteLength), x.mode, x.filter); r = { data: out, stride: x.byteStride } }
    else r = { data: bin.subarray(v.byteOffset ?? 0, (v.byteOffset ?? 0) + v.byteLength), stride: v.byteStride ?? 0 }
    cache.set(i, r); return r
  }
  const read = (i) => {
    const a = g.accessors[i], v = view(a.bufferView), n = N[a.type], T = TYPES[a.componentType], s = v.stride || n * T.BYTES_PER_ELEMENT, out = new T(a.count * n), dv = new Uint8Array(v.data), o0 = a.byteOffset ?? 0, sz = n * T.BYTES_PER_ELEMENT, ob = bytes(out)
    for (let k = 0; k < a.count; k++) ob.set(dv.subarray(o0 + k * s, o0 + k * s + sz), k * sz)
    return { out, n, t: NAME[a.componentType], normalized: !!a.normalized, count: a.count }
  }
  const spec = { asset: g.asset, meshes: [] }
  for (const nd of g.nodes) { if (nd.mesh === undefined) continue; const m = g.meshes[nd.mesh], p = m.primitives[0], q = { name: m.name, extras: m.extras ?? {}, translation: nd.translation ?? [0, 0, 0], scale: nd.scale ?? [1, 1, 1], count: g.accessors[p.attributes.POSITION].count, attributes: {} }
    for (const [k, i] of Object.entries(p.attributes)) { const r = read(i); q.attributes[k] = { n: r.n, t: r.t, normalized: r.normalized }; writeFileSync(`${dir}/${m.name}.${k}.bin`, bytes(r.out)) }
    const ix = read(p.indices), w = Uint32Array.from(ix.out); q.indices = w.length; writeFileSync(`${dir}/${m.name}.index.bin`, bytes(w)); spec.meshes.push(q) }
  writeFileSync(`${dir}/spec.json`, JSON.stringify(spec))
}

function pack(dir, file) {
  const spec = JSON.parse(readFileSync(`${dir}/spec.json`)), load = (f, T) => { const b = readFileSync(f); return new T(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)) }
  const g = { asset: spec.asset, extensionsUsed: ['EXT_meshopt_compression', 'KHR_mesh_quantization'], extensionsRequired: ['EXT_meshopt_compression', 'KHR_mesh_quantization'], scene: 0, scenes: [{ nodes: [] }], nodes: [], meshes: [], accessors: [], bufferViews: [], buffers: [] }, parts = []; let len = 0, full = 0
  const view = (data, count, stride, mode, filter, target) => { const pad = (4 - data.length % 4) % 4; parts.push(data, new Uint8Array(pad)); g.bufferViews.push({ buffer: 1, byteOffset: full, byteLength: count * stride, ...(mode === 'ATTRIBUTES' ? { byteStride: stride } : {}), target, extensions: { EXT_meshopt_compression: { buffer: 0, byteOffset: len, byteLength: data.length, byteStride: stride, count, mode, ...(filter ? { filter } : {}) } } }); len += data.length + pad; full += count * stride + (4 - count * stride % 4) % 4; return g.bufferViews.length - 1 }
  const acc = (o) => g.accessors.push(o) - 1
  for (const m of spec.meshes) {
    const idx = load(`${dir}/${m.name}.index.bin`, Uint32Array), [remap, n] = E.reorderMesh(idx, true, true), A = {}
    for (const [k, a] of Object.entries(m.attributes)) {
      const T = TYPES[CODE[a.t]], src = load(`${dir}/${m.name}.${k}.bin`, T), size = a.n * T.BYTES_PER_ELEMENT, stride = Math.ceil(size / 4) * 4, w = stride / T.BYTES_PER_ELEMENT, v = new T(n * w)
      for (let i = 0; i < m.count; i++) { const j = remap[i]; if (j !== 0xffffffff) for (let c = 0; c < a.n; c++) v[j * w + c] = src[i * a.n + c] }
      let bv
      if (k === 'NORMAL') { const f = new Float32Array(n * 4); for (let i = 0; i < n; i++) { const x = v[i * 4], y = v[i * 4 + 1], z = v[i * 4 + 2], l = Math.hypot(x, y, z) || 1; f[i * 4] = x / l; f[i * 4 + 1] = y / l; f[i * 4 + 2] = z / l } bv = view(E.encodeVertexBuffer(E.encodeFilterOct(f, n, 4, 8), n, 4), n, 4, 'ATTRIBUTES', 'OCTAHEDRAL', 34962) }
      else if (a.t === 'f4') bv = view(E.encodeVertexBuffer(E.encodeFilterExp(v, n, stride, 15), n, stride), n, stride, 'ATTRIBUTES', 'EXPONENTIAL', 34962)
      else bv = view(E.encodeVertexBuffer(bytes(v), n, stride), n, stride, 'ATTRIBUTES', null, 34962)
      const o = { bufferView: bv, componentType: k === 'NORMAL' ? 5120 : CODE[a.t], count: n, type: Object.keys(N).find((q) => N[q] === a.n) }; if (a.normalized) o.normalized = true
      if (k === 'POSITION') { const mn = Array(3).fill(Infinity), mx = Array(3).fill(-Infinity); for (let i = 0; i < n; i++) for (let c = 0; c < 3; c++) { mn[c] = Math.min(mn[c], v[i * w + c]); mx[c] = Math.max(mx[c], v[i * w + c]) } o.min = mn; o.max = mx }
      A[k] = acc(o)
    }
    const small = n < 65536, w = small ? new Uint16Array(idx) : idx, s = small ? 2 : 4, ix = acc({ bufferView: view(E.encodeIndexBuffer(bytes(w), w.length, s), w.length, s, 'TRIANGLES', null, 34963), componentType: small ? 5123 : 5125, count: w.length, type: 'SCALAR' })
    g.meshes.push({ name: m.name, primitives: [{ attributes: A, indices: ix, mode: 4 }], ...(Object.keys(m.extras ?? {}).length ? { extras: m.extras } : {}) }); g.nodes.push({ name: m.name, mesh: g.meshes.length - 1, translation: m.translation, scale: m.scale }); g.scenes[0].nodes.push(g.nodes.length - 1)
  }
  g.buffers = [{ byteLength: len }, { byteLength: full, extensions: { EXT_meshopt_compression: { fallback: true } } }]
  let js = Buffer.from(JSON.stringify(g)); js = Buffer.concat([js, Buffer.alloc((4 - js.length % 4) % 4, 32)]); const bin = Buffer.concat(parts.map((p) => Buffer.from(p.buffer, p.byteOffset, p.byteLength))), head = Buffer.alloc(20), h2 = Buffer.alloc(8)
  head.writeUInt32LE(0x46546c67, 0); head.writeUInt32LE(2, 4); head.writeUInt32LE(28 + js.length + bin.length, 8); head.writeUInt32LE(js.length, 12); head.writeUInt32LE(0x4e4f534a, 16); h2.writeUInt32LE(bin.length, 0); h2.writeUInt32LE(0x004e4942, 4)
  writeFileSync(file + '.tmp', Buffer.concat([head, js, h2, bin])); renameSync(file + '.tmp', file)
}
const [cmd, a, b] = process.argv.slice(2); if (cmd === 'unpack') unpack(a, b); else if (cmd === 'pack') pack(a, b); else { console.error('unpack | pack'); process.exit(1) }
