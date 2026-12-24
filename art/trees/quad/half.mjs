// half-size copies of all sheets that the quad trees use: node half.mjs <web/public/gen/trees> <ktx2cut.mjs>
import fs from 'node:fs'; import path from 'node:path'
const [,, G, C] = process.argv, { open, cut } = await import(path.resolve(C)), J = JSON.parse(fs.readFileSync(G + '/quad/index.json')), s = new Set(); let a = 0, b = 0, n = 0
for (const k of Object.values(J.kinds)) { const l = k.look; for (const y of 'ab') { s.add(l.sheets[0] + y); for (const x of ['_0', '_1']) s.add(l.sheets[1].replace('_0', x) + y); s.add(l.bark + y) } s.add(l.twigs) }
for (const f of s) { const k = open(`${G}/${f}.ktx2`), o = `${G}/quad/half/${f.replace(/^quad\//, '')}.ktx2`, d = cut(k, 0, 1, 1); fs.mkdirSync(path.dirname(o), { recursive: true }); fs.writeFileSync(o, d); a += k.b.length; b += d.length; n++ }
console.log('K', n, 'sheets', (a / 1e6).toFixed(1), 'to', (b / 1e6).toFixed(1), 'MB')
