// Puts the site together: web/ from this folder, and the packed data from PACK_URL. The pack must be exactly the one named in pack.json.
import { createHash } from 'node:crypto'
import { createReadStream, createWriteStream } from 'node:fs'
import { cp, readFile, rm, stat, mkdir } from 'node:fs/promises'
import { execFileSync } from 'node:child_process'
import { Readable } from 'node:stream'
import { pipeline } from 'node:stream/promises'

const pack = JSON.parse(await readFile('pack.json', 'utf8')), url = process.env.PACK_URL, file = 'pack.tar', out = 'site'
if (!url) throw new Error('PACK_URL is not set')
const size = async f => (await stat(f).catch(() => ({ size: 0 }))).size
await rm(out, { recursive: true, force: true }); await rm(file, { force: true })

// The address never goes into the log. A broken line goes on where it stopped.
for (let n = 1; await size(file) < pack.bytes; n++) {
  const from = await size(file)
  try {
    const r = await fetch(url, { headers: from ? { range: `bytes=${from}-` } : {}, signal: AbortSignal.timeout(15 * 60e3) })
    if (r.status !== 200 && r.status !== 206) throw Object.assign(new Error('answer ' + r.status), { final: r.status === 403 || r.status === 404 })
    await pipeline(Readable.fromWeb(r.body), createWriteStream(file, { flags: r.status === 206 ? 'a' : 'w' }))
  } catch (e) {
    console.log(`try ${n}: ${e.final ? e.message : e.name}`)
    if (e.final) throw new Error('The pack is not there or its address has run out')
    if (n >= 6) throw new Error('The pack could not be fetched')
    await new Promise(z => setTimeout(z, 3000 * n))
  }
}
const h = createHash('sha256'); await pipeline(createReadStream(file), h)
if (await size(file) !== pack.bytes || h.digest('hex') !== pack.sha256) throw new Error('The pack is not the one that was tested')
console.log('pack fetched and checked')

await mkdir(out); await cp('web', out, { recursive: true }); execFileSync('tar', ['-xf', file, '-C', out]); await rm(file)

// Every file, one by one, against the tested list
const list = (await readFile('files.txt', 'utf8')).trim().split('\n').map(l => l.split(' ')), bad = []
for (const [bytes, path] of list) if (await size(`${out}/${path}`) !== +bytes) bad.push(path)
if (bad.length) throw new Error(`${bad.length} files missing or wrong, first ${bad[0]}`)
console.log(`${list.length} files in place`)
