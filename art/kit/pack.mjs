// raw vertex buffers -> GLB with EXT_meshopt_compression. node pack.mjs <file.raw>
import { readFileSync, writeFileSync, existsSync } from 'node:fs'
import { execSync } from 'node:child_process'
const root = process.env.NPM_ROOT || execSync('npm root -g').toString().trim()
const at = [`${root}/@gltf-transform/cli/node_modules/meshoptimizer/index.js`, `${root}/@gltf-transform/cli/node_modules/meshoptimizer/index.module.js`].find(existsSync)
const { MeshoptEncoder: E } = await import(at); await E.ready
const raw = readFileSync(process.argv[2]), spec = JSON.parse(readFileSync(process.argv[2] + '.json')), T = { float32: Float32Array, uint8: Uint8Array, uint32: Uint32Array }
const get = (a, count) => new T[a.t](raw.buffer.slice(raw.byteOffset + a.offset, raw.byteOffset + a.offset + count * a.n * T[a.t].BYTES_PER_ELEMENT))
const g = { asset: { version: '2.0', generator: 'far-above kit' }, extensionsUsed: ['EXT_meshopt_compression', 'KHR_mesh_quantization'], extensionsRequired: ['EXT_meshopt_compression', 'KHR_mesh_quantization'], scene: 0, scenes: [{ nodes: [] }], nodes: [], meshes: [], accessors: [], bufferViews: [], buffers: [] }
const parts = []; let len = 0, full = 0
const view = (data, count, stride, mode, filter, target) => {
  const pad = (4 - data.length % 4) % 4; parts.push(data, new Uint8Array(pad))
  g.bufferViews.push({ buffer: 1, byteOffset: full, byteLength: count * stride, ...(mode === 'ATTRIBUTES' ? { byteStride: stride } : {}), target, extensions: { EXT_meshopt_compression: { buffer: 0, byteOffset: len, byteLength: data.length, byteStride: stride, count, mode, ...(filter ? { filter } : {}) } } })
  len += data.length + pad; full += count * stride + (4 - count * stride % 4) % 4; return g.bufferViews.length - 1
}
const bytes = (a) => new Uint8Array(a.buffer, a.byteOffset, a.byteLength)
let lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]
for (const m of spec.meshes) { const p = get(m.attributes.POSITION, m.count); for (let i = 0; i < p.length; i++) { lo[i % 3] = Math.min(lo[i % 3], p[i]); hi[i % 3] = Math.max(hi[i % 3], p[i]) } }
const scale = Math.max(...hi.map((h, i) => h - lo[i])) / 65535
for (const m of spec.meshes) {
  const idx = get({ ...m.index, n: 1 }, m.index.count), [remap, n] = E.reorderMesh(idx, true, true), map = (a, k) => { const o = new a.constructor(n * k); for (let i = 0; i < m.count; i++) { const j = remap[i]; if (j !== 0xffffffff) for (let c = 0; c < k; c++) o[j * k + c] = a[i * k + c] } return o }
  const at = {}, acc = (o) => g.accessors.push(o) - 1
  for (const [k, a] of Object.entries(m.attributes)) {
    let v = map(get(a, m.count), a.n)
    if (k === 'POSITION') { const q = new Uint16Array(n * 4), mn = [65535, 65535, 65535], mx = [0, 0, 0]; for (let i = 0; i < n; i++) for (let c = 0; c < 3; c++) { const w = Math.round((v[i * 3 + c] - lo[c]) / scale); q[i * 4 + c] = w; mn[c] = Math.min(mn[c], w); mx[c] = Math.max(mx[c], w) } at[k] = acc({ bufferView: view(E.encodeVertexBuffer(bytes(q), n, 8), n, 8, 'ATTRIBUTES', null, 34962), componentType: 5123, count: n, type: 'VEC3', min: mn, max: mx }) }
    else if (k === 'NORMAL') { const q = new Float32Array(n * 4); for (let i = 0; i < n; i++) for (let c = 0; c < 3; c++) q[i * 4 + c] = v[i * 3 + c]; at[k] = acc({ bufferView: view(E.encodeVertexBuffer(E.encodeFilterOct(q, n, 4, 8), n, 4), n, 4, 'ATTRIBUTES', 'OCTAHEDRAL', 34962), componentType: 5120, normalized: true, count: n, type: 'VEC3' }) }
    else if (a.t === 'float32') { const s = a.n * 4; at[k] = acc({ bufferView: view(E.encodeVertexBuffer(E.encodeFilterExp(v, n, s, 15), n, s), n, s, 'ATTRIBUTES', 'EXPONENTIAL', 34962), componentType: 5126, count: n, type: a.n === 1 ? 'SCALAR' : 'VEC' + a.n }) }
    else { const q = new Uint8Array(n * 4); for (let i = 0; i < n; i++) for (let c = 0; c < a.n; c++) q[i * 4 + c] = v[i * a.n + c]; at[k] = acc({ bufferView: view(E.encodeVertexBuffer(q, n, 4), n, 4, 'ATTRIBUTES', null, 34962), componentType: 5121, normalized: k !== '_MATID', count: n, type: a.n === 1 ? 'SCALAR' : 'VEC' + a.n }) }
  }
  const small = n < 65536, w = small ? new Uint16Array(idx) : idx, s = small ? 2 : 4
  const ix = acc({ bufferView: view(E.encodeIndexBuffer(bytes(w), w.length, s), w.length, s, 'TRIANGLES', null, 34963), componentType: small ? 5123 : 5125, count: w.length, type: 'SCALAR' })
  g.meshes.push({ name: m.name, primitives: [{ attributes: at, indices: ix, mode: 4 }] }); g.nodes.push({ name: m.name, mesh: g.meshes.length - 1, translation: lo, scale: [scale, scale, scale] }); g.scenes[0].nodes.push(g.nodes.length - 1)
}
g.buffers = [{ byteLength: len }, { byteLength: full, extensions: { EXT_meshopt_compression: { fallback: true } } }]
let js = Buffer.from(JSON.stringify(g)); js = Buffer.concat([js, Buffer.alloc((4 - js.length % 4) % 4, 32)]); const bin = Buffer.concat(parts.map((p) => Buffer.from(p.buffer, p.byteOffset, p.byteLength))), head = Buffer.alloc(20), h2 = Buffer.alloc(8)
head.writeUInt32LE(0x46546c67, 0); head.writeUInt32LE(2, 4); head.writeUInt32LE(28 + js.length + bin.length, 8); head.writeUInt32LE(js.length, 12); head.writeUInt32LE(0x4e4f534a, 16); h2.writeUInt32LE(bin.length, 0); h2.writeUInt32LE(0x004e4942, 4)
writeFileSync(spec.out, Buffer.concat([head, js, h2, bin]))
