// Builds every building at every level outside the browser and reports broken numbers, exceptions, sizes.  node geo/buildings/facades/check.mjs [--id w123]
import fs from 'node:fs'
import path from 'node:path'
import { parse, inflate } from '../../../web/src/world/buildings/format.ts'
import { Geo, Glass } from '../../../web/src/world/buildings/geo.ts'
import { build, T } from '../../../web/src/world/buildings/build.ts'
const D = path.join(import.meta.dirname, '../../../web/public/gen/buildings/'), ix = JSON.parse(fs.readFileSync(D + 'index.json', 'utf8')), O = new Geo(), G = new Glass(), X = new Geo(), only = process.argv.includes('--id') ? process.argv[process.argv.indexOf('--id') + 1] : null
const name = Object.fromEntries(Object.entries(T).map(([k, v]) => [v, k])), bad = new Map(), tot = [0, 0, 0], ms = [0, 0, 0], big = []; let n = 0, flipped = 0
const nan = (A, a, b) => { for (let i = a; i < b; i++) if (!Number.isFinite(A[i])) return true; return false }
for (const [i, j] of ix.tiles) {
  const f = fs.readFileSync(`${D}t_${i}_${j}.bin`), B = parse(await inflate(f.buffer.slice(f.byteOffset, f.byteOffset + f.byteLength)))
  for (const b of B) {
    if (only && b.id !== only) continue; n++
    for (const lod of [0, 1, 2]) {
      X.reset(); O.reset(); G.reset(); O.place(b, 0, 0, 0); G.place(b, 0, 0, 0); const t0 = performance.now(); let why = ''
      try { build(b, lod, O, G, X) } catch (e) { why = 'throws ' + String(e.stack).split('\n').slice(0, 3).join(' | ') }
      ms[lod] += performance.now() - t0; const t = (O.k + G.k) / 3; tot[lod] += t; if (lod === 0) big.push([t, b.id])
      if (!why && (nan(O.P, 0, O.n * 3) || nan(G.P, 0, G.n * 3) || nan(O.T, 0, O.n * 2))) { why = 'NaN'; const E = b.elements; for (let k = 0; k < E.length; k++) { const c = { ...b, elements: [E[k]], blocks: b.blocks }; O.reset(); G.reset(); try { build(c, lod, O, G, X) } catch { } if (nan(O.P, 0, O.n * 3) || nan(G.P, 0, G.n * 3)) { why = `NaN in ${name[E[k].t]} [${E[k].a}]`; break } } }
      if (why) { const k = why.replace(/[-\d.]+/g, '#').slice(0, 90) + ' lod' + lod; const q = bad.get(k) ?? { n: 0, ex: b.id + ' ' + why.slice(0, 420) }; q.n++; bad.set(k, q) }
      if (only) console.log(lod, 'triangles', t, 'opaque', O.k / 3, 'glass', G.k / 3)
    }
  }
}
big.sort((a, b) => b[0] - a[0]); console.log(n, 'buildings; triangles per level', tot.map(t => (t / 1e6).toFixed(2) + ' M'), 'mean', tot.map(t => Math.round(t / n)), 'ms each', ms.map(t => (t / n).toFixed(2)), 'largest', big.slice(0, 5).map(q => q[1] + ' ' + q[0])); for (const [k, q] of bad) console.log(q.n, 'x', k, '\n      ', q.ex)
