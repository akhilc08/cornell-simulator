// Writes copies without their finest level for machines that begin on a low step (AssetStore.lean): a quarter of the bytes and of the memory.
//   node art/materials/halve.mjs [gen folder]      run again after the originals change. Out: gen/half/<same path>, gen/half/all.json { path: 1 }
// Leaf sheets: tree-material.ts takes the size of a sheet from the picture that came. The sheets of the quad trees (trees/quad/tex) are not here: their shaders know the size.
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; import { cut, open } from './ktx2cut.mjs'
const GEN = process.argv[2] ?? path.join(path.dirname(fileURLToPath(import.meta.url)), '../../web/public/gen'), list = {}; let a = 0, b = 0
const files = [...fs.readdirSync(path.join(GEN, 'trees/tex')).filter(f => /\.ktx2$/.test(f) && !/^twig/.test(f)).map(f => 'trees/tex/' + f), 'trees/impostor-a.ktx2', 'trees/impostor-b.ktx2', 'trees/impostor-c.ktx2', 'valley/a12.ktx2', 'valley/s.ktx2', 'valley/k0.ktx2', 'valley/k1.ktx2']
for (const f of files) { const p = path.join(GEN, f), o = path.join(GEN, 'half', f); if (!fs.existsSync(p)) { console.log('missing', f); continue } const k = open(p), d = cut(k, 0, k.layers, 1); fs.mkdirSync(path.dirname(o), { recursive: true }); fs.writeFileSync(o, d); a += k.b.length; b += d.length; list[f] = 1 }
for (const f of ['valley/c1.webp', 'valley/c2.webp']) if (fs.existsSync(path.join(GEN, 'half', f))) list[f] = 1      // from halve.py
fs.writeFileSync(path.join(GEN, 'half/all.json'), JSON.stringify(list)); console.log(files.length, 'files', (a / 1e6).toFixed(1), '->', (b / 1e6).toFixed(1), 'MB')
