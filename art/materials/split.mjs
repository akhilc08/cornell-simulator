// Splits the big wall texture arrays into one small file per material, so that a slow line brings the walls in view first.
//   node art/materials/split.mjs [gen folder]        run it again whenever art/materials/pack.py has run
// In:  gen/tex/arrays.json, {color,normal,orh}-1024.ktx2       Out: gen/tex/w/<material>.bin and gen/tex/packs.json
// A pack = three KTX2 files in a row, their lengths as three uint32 first: colour at full size, relief (normal) and occlusion/roughness/height from half size down.
// packs.json: { version, order: [material, ...] nearest to the visitor's start first, mb: {material: size} }
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; import { createRequire } from 'node:module'; import { cut, open } from './ktx2cut.mjs'
const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), '../..'), GEN = process.argv[2] ?? path.join(ROOT, 'web/public/gen'), T = path.join(GEN, 'tex'), man = JSON.parse(fs.readFileSync(path.join(T, 'arrays.json')))
const pad = (b, n) => Buffer.concat([b, Buffer.alloc((n - b.length % n) % n)])

/** Which materials the landmarks use, nearest landmark first. Small ones still count by how much of the building they cover. */
async function order() {
  const table = JSON.parse(fs.readFileSync(path.join(ROOT, 'art/materials.json'))).materials, name = i => table.find(m => m.id === i)?.name ?? table[i]?.name, H = JSON.parse(fs.readFileSync(path.join(GEN, 'heroes/manifest.json'))).heroes, start = [52.75, 204.75], score = new Map()
  const { MeshoptDecoder: D } = await import(createRequire(path.join(ROOT, 'web/package.json')).resolve('three/examples/jsm/libs/meshopt_decoder.module.js')); await D.ready
  for (const [slug, h] of Object.entries(H)) {
    const c = h.pos, box = h.box, p = [0, 1].map(k => Math.max(c[k] + box[0][k], Math.min(start[k], c[k] + box[1][k]))), d = Math.hypot(p[0] - start[0], p[1] - start[1]), f = path.join(GEN, `heroes/${slug}.lod1.glb`); if (!fs.existsSync(f)) continue
    const b = fs.readFileSync(f), jl = b.readUInt32LE(12), g = JSON.parse(b.subarray(20, 20 + jl)), bin = 28 + jl
    for (const n of g.nodes) { const a = g.meshes[n.mesh].primitives[0].attributes._MATID; if (a === undefined) continue; const v = g.bufferViews[g.accessors[a].bufferView], e = v.extensions?.EXT_meshopt_compression; if (!e) continue; const out = new Uint8Array(e.count * e.byteStride); D.decodeGltfBuffer(out, e.count, e.byteStride, new Uint8Array(b.buffer, b.byteOffset + bin + (e.byteOffset ?? 0), e.byteLength), e.mode, e.filter)
      const A = { 5121: Uint8Array, 5123: Uint16Array, 5126: Float32Array }[g.accessors[a].componentType], m = new A(out.buffer), s = e.byteStride / A.BYTES_PER_ELEMENT, cnt = new Map(); for (let i = 0; i < e.count; i++) { const q = Math.round(m[i * s]); cnt.set(q, (cnt.get(q) ?? 0) + 1) } for (const [q, k] of cnt) { const nm = name(q); if (nm) score.set(nm, (score.get(nm) ?? 0) + (k / e.count) / (1 + (d / 60) ** 2)) } }
  }
  const ground = ['concrete_walk', 'grass_lawn', 'bluestone_paver', 'asphalt_path', 'leaf_litter', 'dirt', 'mulch', 'iron_black']      // under the visitor's feet from the first step
  return [...new Set([...ground, ...[...score].sort((a, b) => b[1] - a[1]).map(x => x[0]), ...Object.keys(man.materials)])].filter(n => man.materials[n])
}

const K = Object.fromEntries(['color', 'normal', 'orh'].map(c => [c, open(path.join(T, man.files[c].at(-1).split('?')[0].replace(/^tex\//, '')))])), out = path.join(T, 'w'), mb = {}; fs.mkdirSync(out, { recursive: true })
for (const [n, { layer, variants }] of Object.entries(man.materials)) {
  const v = Math.max(1, variants), f = [cut(K.color, layer, v, 0), cut(K.normal, layer, v, 1), cut(K.orh, layer, v, 1)].map(x => pad(x, 8)), h = Buffer.alloc(16); f.forEach((x, i) => h.writeUInt32LE(x.length, i * 4)); const all = Buffer.concat([h, ...f]); fs.writeFileSync(path.join(out, n + '.bin'), all); mb[n] = +(all.length / 1e6).toFixed(2)
}
const list = await order(); fs.writeFileSync(path.join(T, 'packs.json'), JSON.stringify({ version: man.version, order: list, mb })); let s = 0
console.log(Object.keys(mb).length, 'packs,', Object.values(mb).reduce((a, b) => a + b, 0).toFixed(0), 'MB'); console.log(list.slice(0, 30).map(n => `${n} ${(s += mb[n]).toFixed(1)}`).join(', '))
