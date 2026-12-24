// quarter-size copies (half of half) of leaf and bark sheets for the first picture: node small.mjs <web/public/gen> <ktx2cut.mjs>
// Only the top level goes; what stays is the same data, so from a few metres away nothing changes. The boughs (_1) and twigs are small already.
import fs from 'node:fs'; import path from 'node:path'
const [,, G, C] = process.argv, { open, cut } = await import(path.resolve(C)), o = G + '/trees/small/tex'; let a = 0, b = 0, n = 0; fs.mkdirSync(o, { recursive: true })
for (const d of [G + '/half/trees/tex', G + '/trees/quad/half/tex']) for (const f of fs.readdirSync(d)) { if (!/^(bark_\w+_|leaf_\w+_|\w+_0)[ab]\.ktx2$/.test(f)) continue; const k = open(`${d}/${f}`), x = cut(k, 0, 1, 1); fs.writeFileSync(`${o}/${f}`, x); a += k.b.length; b += x.length; n++ }
console.log('K', n, 'sheets', (a / 1e6).toFixed(1), 'to', (b / 1e6).toFixed(1), 'MB')
