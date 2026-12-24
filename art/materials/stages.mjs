// The people's pictures in two steps: everything but the finest level for the first picture (gen/life/low/), the finest level alone for later (gen/life/top/).
//   node art/materials/stages.mjs [gen folder]      run again when gen/life/*.ktx2 change
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; import { cut, open } from './ktx2cut.mjs'
const G = path.join(process.argv[2] ?? path.join(path.dirname(fileURLToPath(import.meta.url)), '../../web/public/gen'), 'life')
for (const f of ['body', 'head', 'hair', 'normal']) { const k = open(path.join(G, f + '.ktx2')), a = cut(k, 0, k.layers, 1), b = cut(k, 0, k.layers, 0, 1); for (const [d, x] of [['low', a], ['top', b]]) { fs.mkdirSync(path.join(G, d), { recursive: true }); fs.writeFileSync(path.join(G, d, f + '.ktx2'), x) } console.log(f, (k.b.length / 1e6).toFixed(1), '->', (a.length / 1e6).toFixed(1), '+', (b.length / 1e6).toFixed(1), 'MB') }
