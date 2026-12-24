// The start as a visitor gets it: first visit and repeat visit, on a line of a given speed. Runs on the forge.
//   node tools/playstart.mjs <out dir> <rounds> name=url [name=url ...]      LINES=100,25,100x2,0 (Mbit/s, 0 = open; x2 = on a slower machine: main thread at half speed, 8 processors)  FA_STEP=5  STRIP=0 (no pictures)  QUERY='season=winter&hour=22' (another start; rounds may be 0: only the strips)
// The line is a small server of its own in front of the build (HTTP/2, 25 ms, the deployment's cache rules, text compressed): the browser's own throttle leaves the workers' downloads out, in speed and in megabytes.
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import http from 'node:http'; import http2 from 'node:http2'; import zlib from 'node:zlib'; import { execFileSync as sh, spawnSync } from 'node:child_process'; import { createRequire } from 'node:module'
// One at a time on this card: waits for whoever measures already. Others can queue the same way: flock ~/card.lock <command>
if (!process.env.FA_CARD) process.exit(spawnSync('flock', [os.homedir() + '/card.lock', process.execPath, ...process.argv.slice(1)], { stdio: 'inherit', env: { ...process.env, FA_CARD: '1' } }).status ?? 1)
const [dir, rounds, ...sites] = process.argv.slice(2), here = path.dirname(new URL(import.meta.url).pathname), rest = ms => new Promise(r => setTimeout(r, ms)), LINES = (process.env.LINES ?? '100').split(',').map(v => v.split('x').map(Number)), STEP = process.env.FA_STEP ?? 5
fs.mkdirSync(dir, { recursive: true }); const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'fa-start-')), key = tmp + '/k.pem', crt = tmp + '/c.pem'
sh('openssl', ['req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-keyout', key, '-out', crt, '-days', '3', '-subj', '/CN=localhost', '-addext', 'subjectAltName=DNS:localhost'], { stdio: 'ignore' })
const spki = sh('bash', ['-c', `openssl x509 -in ${crt} -pubkey -noout | openssl pkey -pubin -outform der | openssl dgst -sha256 -binary | base64`]).toString().trim()
const { default: pp } = await import('file://' + createRequire(path.join(here, '../web/package.json')).resolve('puppeteer-core'))
const few = tmp + '/chrome-few'; fs.writeFileSync(few, '#!/bin/bash\nexec taskset -c 0-7 /usr/bin/google-chrome "$@"\n', { mode: 0o755 })
const small = new Map(), agent = new http.Agent({ keepAlive: true, maxSockets: 64 })
/** The line: every byte of every request waits its turn in one queue. */
function line(site, mbit) {
  const S = { bytes: 0, files: 0, list: [], t0: 0 }; let free = 0
  const turn = n => { const now = performance.now(); free = Math.max(free, now) + (mbit ? n / (mbit * 125) : 0); return free - now }
  const srv = http2.createSecureServer({ key: fs.readFileSync(key), cert: fs.readFileSync(crt), allowHTTP1: true, settings: { initialWindowSize: 1 << 20 } }, async (q, r) => {
    let gone = false; r.on('close', () => { gone = true }); r.on('error', () => { gone = true }); const at = performance.now() - S.t0; await rest(25)
    const up = http.request(new URL(q.url, site), { agent, method: q.method, headers: { 'accept-encoding': q.headers['accept-encoding'] ?? '', ...(q.headers.range ? { range: q.headers.range } : {}) } }, async u => {
      const parts = []; for await (const c of u) parts.push(c); let body = Buffer.concat(parts); const h = {}; for (const k of ['content-type', 'content-range', 'accept-ranges', 'content-encoding']) if (u.headers[k]) h[k] = u.headers[k]
      h['cache-control'] = /^\/(gen|assets|lib|fonts)\//.test(q.url) ? 'public, max-age=31536000, immutable' : /^\/data\//.test(q.url) ? 'public, max-age=3600' : 'public, max-age=0, must-revalidate'
      if (u.statusCode === 200 && q.method !== 'HEAD' && !h['content-encoding'] && /text|javascript|json|svg|wasm/.test(h['content-type'] ?? '') && /br/.test(q.headers['accept-encoding'] ?? '')) { const k = site + q.url; if (!small.has(k)) small.set(k, zlib.brotliCompressSync(body, { params: { [zlib.constants.BROTLI_PARAM_QUALITY]: 5 } })); body = small.get(k); h['content-encoding'] = 'br' }
      h['content-length'] = body.length; if (gone) return; r.writeHead(u.statusCode, h); if (q.method === 'HEAD') return r.end()
      for (let i = 0; i < body.length && !gone; i += 16384) { const c = body.subarray(i, i + 16384), w = turn(c.length); if (w > 2) await rest(w); if (gone) return; S.bytes += c.length; if (!r.write(c)) await new Promise(k => { r.once('drain', k); r.once('close', k) }) }
      r.end(); S.files++; S.list.push([Math.round(at), Math.round(performance.now() - S.t0), body.length, u.statusCode, q.url])
    }); up.on('error', () => { try { r.writeHead(502); r.end() } catch {} }); up.end()
  })
  srv.on('sessionError', () => {}); return new Promise(k => srv.listen(0, '127.0.0.1', () => k({ S, url: `https://localhost:${srv.address().port}/`, close: () => srv.close() })))
}
// An ordinary kill ends everything, this script and its browser: puppeteer by itself closes only the browser, and the next visit would begin.
let open1 = null; for (const g of ['SIGTERM', 'SIGINT', 'SIGHUP']) process.on(g, () => { try { open1?.process()?.kill('SIGKILL') } catch {} fs.rmSync(tmp, { recursive: true, force: true }); process.exit(143) })
const R = {}, bad = new Map(), med = a => [...a].sort((x, y) => x - y)[a.length >> 1]
async function visit(b, L, name, label, strip, slow) {
  const p = await b.newPage(); await p.setViewport({ width: 1558, height: 1036, deviceScaleFactor: 2 }); if (slow > 1) await p.emulateCPUThrottling(slow); p.setDefaultTimeout(300000); const S = L.S; S.bytes = S.files = 0; S.list = []
  p.on('pageerror', e => bad.set(name + ': ' + String(e?.stack ?? e).slice(0, 260), 1)); p.on('console', m => { if (/INVALID_/.test(m.text()) || m.type() === 'error' && !/Object3D.add|Failed to load resource/.test(m.text())) bad.set(name + ': ' + m.text().slice(0, 220), 1) })
  await p.evaluateOnNewDocument(() => { const T = window.__t = { fr: [] }; let l = 0; const f = t => { const e = window.__fa?.engine; if (!T.shown && window.__ui && (!document.getElementById('cover') || document.querySelector('#cover.gone'))) T.shown = t; if (!T.walk && window.__fa?.isReady && e?.controls.input.enabled && !e.quiet) { T.walk = t; const b = e.controls.walk.body; T.at = [b.x, b.z] } if (T.at && !T.moved && Math.hypot(e.controls.walk.body.x - T.at[0], e.controls.walk.body.z - T.at[1]) > .3) T.moved = t; if (T.walk) T.fr.push([t - T.walk, t - l]); l = t; requestAnimationFrame(f) }; requestAnimationFrame(f) })
  const shots = []; let c; if (strip) { c = await p.createCDPSession(); c.on('Page.screencastFrame', f => { shots.push([f.metadata.timestamp * 1000, f.data]); c.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {}) }); await c.send('Page.startScreencast', { format: 'jpeg', quality: 80, maxWidth: 780, maxHeight: 520 }) }
  S.t0 = performance.now(); const wall = Date.now(); await p.goto(L.url + '?step=' + STEP + (process.env.QUERY ? '&' + process.env.QUERY : ''), { waitUntil: 'domcontentloaded' }); /* a held key repeats, as on a real keyboard: it may go down before the page listens */ let held = true; const hold = (async () => { while (held) { await p.keyboard.down('KeyW').catch(() => {}); await rest(90) } })(); await p.waitForFunction('__t.walk', { polling: 50 }); const mb = S.bytes / 1e6, files = S.files; await rest(10000)
  const r = await p.evaluate(() => { const F = __t.fr.slice(1); return { origin: performance.timeOrigin, paint: performance.getEntriesByName('first-contentful-paint')[0]?.startTime ?? 0, shown: __t.shown, walk: __t.walk, moved: __t.moved ?? 0, over: F.filter(f => f[1] > 50).length, late: F.filter(f => f[1] > 50 && f[0] > 3000).length, worst: Math.max(...F.map(f => f[1])) } }); held = false; await hold; await p.keyboard.up('KeyW')
  Object.assign(r, { mb, files, mb10: S.bytes / 1e6 }); if (!r.moved) bad.set(`${name} ${label}: W held since before the start does not walk`, 1); for (const l of S.list) if (l[3] >= 400) bad.set(`${name}: ${l[3]} ${l[4]}`, 1)
  if (strip) { await c.send('Page.stopScreencast'); const cut = (from, n, step, tag) => { const L = []; for (let i = 0; i < n; i++) { const t = from + i * step, s = shots.filter(s => s[0] <= t).at(-1) ?? shots[0]; const f = `${tmp}/${tag}-${String(i).padStart(2, '0')}.jpg`; fs.writeFileSync(f, Buffer.from(s[1], 'base64')); L.push('-label', ((t - r.origin) / 1000).toFixed(1) + ' s', f) } sh('montage', [...L, '-tile', '5x', '-geometry', '620x+4+4', '-quality', '88', path.join(dir, tag + '.jpg')]) }
    cut(r.origin + 100, Math.min(40, Math.ceil(r.walk / 500) + 1), 500, `${name}-${label}-load`); cut(r.origin + r.walk, 20, 500, `${name}-${label}-first10`) }
  else fs.writeFileSync(path.join(dir, `${name}-${label}-files.json`), JSON.stringify(S.list))
  await p.close(); return r
}
for (let i = 0; i < +rounds + (process.env.STRIP === '0' ? 0 : 1); i++) for (const a of i % 2 ? [...sites].reverse() : sites) for (const [m, slow = 1] of LINES) {
  const name = a.slice(0, a.indexOf('=')), L = await line(a.slice(a.indexOf('=') + 1), m), strip = i === +rounds
  const prof = path.join(tmp, `p-${name}-${m}-${slow}-${i}`), open = () => pp.launch({ executablePath: slow > 1 ? few : '/usr/bin/google-chrome', headless: true, handleSIGTERM: false, handleSIGINT: false, handleSIGHUP: false, userDataDir: prof, protocolTimeout: 600000, args: ['--no-sandbox', '--ignore-gpu-blocklist', '--enable-gpu', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--mute-audio', '--use-gl=angle', '--use-angle=gl-egl', '--ignore-certificate-errors-spki-list=' + spki, '--disk-cache-size=2000000000'] })
  for (const v of ['first', 'repeat']) { const label = `${m || 'open'}${slow > 1 ? 'x' + slow : ''}-${v}`, b = open1 = await open(); try { const r = await visit(b, L, name, label, strip, slow); if (!strip) ((R[name] ??= {})[label] ??= []).push(r); await rest(1500) } catch (e) { bad.set(`${name} ${label}: ${String(e).slice(0, 200)}`, 1) } finally { await b.close() } }
  L.close(); fs.rmSync(prof, { recursive: true, force: true })
}
const s = (L, k) => (med(L.map(r => r[k])) / 1000).toFixed(1)
for (const [n, K] of Object.entries(R)) for (const [k, L] of Object.entries(K)) console.log(`${n} ${k}: first paint ${s(L, 'paint')}, picture ${s(L, 'shown')}, walking ${s(L, 'walk')} s (${L.map(r => (r.walk / 1000).toFixed(1)).join(' ')}), moved ${s(L, 'moved')}; ${med(L.map(r => r.mb)).toFixed(0)} MB in ${med(L.map(r => r.files))} files before, ${med(L.map(r => r.mb10)).toFixed(0)} MB after 10 s more; first 10 s: over 50 ms ${L.map(r => r.over).join(' ')}, after 3 s ${L.map(r => r.late).join(' ')}, worst ${L.map(r => r.worst.toFixed(0)).join(' ')} ms`)
if (bad.size) console.log('FAILED:\n  ' + [...bad.keys()].join('\n  ')); fs.rmSync(tmp, { recursive: true, force: true }); process.exit(bad.size ? 1 : 0)
