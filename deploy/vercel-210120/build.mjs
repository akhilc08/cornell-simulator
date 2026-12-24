// Page, code and fonts only: the world's data comes from CloudFront (address built into the code). Copies web/ and checks every file against the tested list.
import { cp, readFile, rm, stat } from 'node:fs/promises'
await rm('site', { recursive: true, force: true }); await cp('web', 'site', { recursive: true })
const list = (await readFile('files.txt', 'utf8')).trim().split('\n').map(l => l.split(' ')), bad = []
for (const [bytes, path] of list) if ((await stat('site/' + path).catch(() => ({ size: -1 }))).size !== +bytes) bad.push(path)
if (bad.length) throw new Error(`${bad.length} files missing or wrong, first ${bad[0]}`)
console.log(`${list.length} files in place`)
