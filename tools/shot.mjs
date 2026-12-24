// Captures the running app on the forge's GPU. Runs on the forge; people call tools/shot on the Mac.
//   node tools/shot.mjs daemon          one Chrome process, kept alive, several captures at once
//   node tools/shot.mjs shoot '<json>'  send a job to it and print the report
import http from 'node:http'
import fs from 'node:fs'
import path from 'node:path'
import os from 'node:os'
import { spawn } from 'node:child_process'
import { createRequire } from 'node:module'

const PORT = +(process.env.FA_SHOT_PORT ?? 5188), APP = process.env.FA_APP ?? 'http://127.0.0.1:5173/', SELF = new URL(import.meta.url).pathname, PARALLEL = +(process.env.FA_SHOT_PARALLEL ?? 5)
const sleep = ms => new Promise(r => setTimeout(r, ms))
const log = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a)

async function daemon() {
  const { default: puppeteer } = await import(createRequire(path.join(path.dirname(SELF), '../web/package.json')).resolve('puppeteer-core').replace(/^/, 'file://'))
  let browser = null, launching = null, running = 0, jobs = 0, closing = false; const queue = []
  const ARGS = ['--no-sandbox', '--ignore-gpu-blocklist', '--enable-gpu', '--disable-dev-shm-usage', '--hide-scrollbars', '--mute-audio', '--force-device-scale-factor=1', '--disable-background-timer-throttling', '--disable-renderer-backgrounding',
    '--disable-backgrounding-occluded-windows', '--disable-gpu-watchdog', '--disable-gpu-process-crash-limit', '--disable-domain-blocking-for-3d-apis', '--js-flags=--max-old-space-size=8192', '--force-gpu-mem-available-mb=16384', '--disk-cache-size=8000000000', '--autoplay-policy=no-user-gesture-required',
    ...(process.env.FA_ANGLE === 'gl' ? ['--use-gl=angle', '--use-angle=gl-egl'] : ['--use-angle=vulkan', '--enable-features=Vulkan', '--disable-vulkan-surface'])]
  async function getBrowser() {
    if (browser?.connected) return browser
    return launching ??= (async () => {
      const b = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', headless: true, args: ARGS, protocolTimeout: 600000, userDataDir: path.join(os.homedir(), '.cache/far-above-chrome'), defaultViewport: null })
      const p = await b.newPage(), r = await p.evaluate(() => { const gl = document.createElement('canvas').getContext('webgl2'); return gl ? gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL) : 'no WebGL2' }); await p.close()
      log('chrome up:', r)
      if (!/NVIDIA/i.test(r) || /SwiftShader|llvmpipe/i.test(r)) { await b.close(); throw new Error(`refusing to capture on a software renderer: ${r}`) }
      b.on('disconnected', () => { log('chrome went away'); browser = null })
      return browser = b
    })().finally(() => { launching = null })
  }

  async function shoot(job) {
    const t0 = Date.now(), b = await getBrowser(), page = await b.newPage(), con = new Map(), out = { shots: [], console: [], errors: [], failed: [] }
    const note = (k, s) => { const m = `${k}: ${s}`.slice(0, 900); con.set(m, (con.get(m) ?? 0) + 1) }
    try {
      const [w, h] = job.size ?? [1600, 900]
      await page.setViewport({ width: w, height: h, deviceScaleFactor: job.scale ?? 1 })
      page.on('console', m => { const t = m.type(); if (t === 'error' || t === 'warn' || t === 'warning' || job.verbose) { const s = m.text(); if (!/GPU stall due to ReadPixels|Failed to load resource/.test(s)) note(t === 'warning' ? 'warn' : t, s) } })
      page.on('pageerror', e => note('page error', e?.stack ?? String(e)))
      page.on('requestfailed', r => { if (r.failure()?.errorText !== 'net::ERR_ABORTED') out.failed.push(r.url() + ' ' + r.failure()?.errorText) })
      page.on('response', r => { if (r.status() >= 400 && r.request().method() !== 'HEAD') out.failed.push(`${r.status()} ${r.url().replace(/^https?:\/\/[^/]+/, '')}`) })
      const q = new URLSearchParams({ shot: '1' }); if (!job.ui) q.set('ui', '0')
      for (const k of ['only', 'skip', 'quality', 'weather', 'season', 'hour']) if (job[k] !== undefined) q.set(k, job[k])
      for (const [k, v] of new URLSearchParams(job.flags ?? '')) q.set(k, v)
      const v0 = job.views[0]; if (typeof v0 === 'string') q.set('view', v0)
      await page.goto(`${job.app ?? APP}?${q}`, { waitUntil: 'domcontentloaded', timeout: 60000 })
      await page.waitForFunction('window.__fa || window.__faError', { timeout: 60000, polling: 50 })
      const early = await page.evaluate(() => window.__faError); if (early) throw new Error(early)
      const GL = await page.evaluate(() => __fa.stats().renderer); if (/SwiftShader|llvmpipe/i.test(GL)) throw new Error('software renderer: ' + GL)
      out.renderer = GL
      await page.evaluate(t => Promise.race([__fa.ready, new Promise((_, no) => setTimeout(() => no(new Error('world did not load in time')), t))]), job.timeout ?? 120000)
      out.loadMs = Date.now() - t0
      for (const [i, v] of job.views.entries()) {
        const t1 = Date.now(), r = {}
        await page.evaluate(async (v, j) => {
          if (typeof v === 'string') __fa.setView(v); else __fa.setView(v)
          if (j.quality) __fa.setQuality(j.quality)
          if (j.season) __fa.setSeason(j.season)
          if (j.weather) __fa.setWeather?.(j.weather)
          if (j.hour !== undefined) __fa.setHour(+j.hour)
          if (j.fov) { __fa.ctx.camera.fov = +j.fov; __fa.ctx.camera.updateProjectionMatrix() }
          if (j.eval) await (0, eval)(`(async()=>{${j.eval}})()`)
          await __fa.settle({ timeout: j.settle ?? 60000 })
        }, v, job)
        r.ms = await page.evaluate(n => __fa.measure(n), 8)
        // --still N: the picture that settles when nothing moves (core/still.ts), N sub-frames. It stays on the canvas, so it is read without drawing again.
        if (job.still) r.still = await page.evaluate(async n => { const e = __fa.engine; for (let i = 0; i < 200 && !e.still; i++) await new Promise(r => setTimeout(r, 25)); if (!e.still) throw new Error('core/still.ts did not load'); return e.still.take(n) }, job.still)
        const ext = job.png ? 'png' : 'jpg', name = (job.names?.[i] ?? (typeof v === 'string' ? v : 'custom')) + (job.season ? `-${job.season}` : '') + (job.hour !== undefined ? `-h${job.hour}` : '') + (job.weather ? `-${job.weather}` : '') + (job.tag ? `-${job.tag}` : '')
        const file = path.join(job.dir, `${name}.${ext}`); fs.mkdirSync(job.dir, { recursive: true })
        if (job.ui) await page.screenshot({ path: file, type: job.png ? 'png' : 'jpeg', ...(job.png ? {} : { quality: 92 }) })
        else {
          const url = await page.evaluate((t, c, still) => { const u = still ? __fa.engine.renderer.domElement.toDataURL(t, .95) : __fa.capture(t, .93); if (!c) return u; return new Promise(ok => { const im = new Image(); im.onload = () => { const k = document.createElement('canvas'); k.width = c[2]; k.height = c[3]; k.getContext('2d').drawImage(im, -c[0], -c[1]); ok(k.toDataURL(t, .95)) }; im.src = u }) }, job.png ? 'image/png' : 'image/jpeg', job.crop, !!job.still)
          fs.writeFileSync(file, Buffer.from(url.slice(url.indexOf(',') + 1), 'base64'))
        }
        r.file = file; r.stats = await page.evaluate(() => __fa.stats()); r.took = Date.now() - t1; if (job.print) r.print = await page.evaluate(s => (0, eval)(`(async()=>{return (${s})})()`), job.print); out.shots.push(r)
      }
    } catch (e) { out.errors.push(String(e?.message ?? e).slice(0, 1500)) } finally {
      if (out.errors.length) { try { const st = await Promise.race([page.evaluate(() => window.__fa?.stats?.()), sleep(3000)]); if (st) out.stats = st } catch { } }
      out.console = [...con].map(([m, n]) => n > 1 ? `${m}  (x${n})` : m); await page.close().catch(() => { }); out.totalMs = Date.now() - t0
    }
    return out
  }

  const pump = () => { while (running < PARALLEL && queue.length && !closing) { const { job, res } = queue.shift(); running++; const id = ++jobs; log(`#${id} start`, JSON.stringify(job).slice(0, 220)); shoot(job).catch(e => ({ shots: [], errors: [String(e?.message ?? e)], console: [], failed: [] })).then(o => { running--; log(`#${id} done ${o.totalMs} ms, ${o.shots.length} shots, ${o.errors.length} errors`); if (!res.destroyed) { res.setHeader('content-type', 'application/json'); res.end(JSON.stringify(o)) } pump() }) } }
  const srv = http.createServer((req, res) => {
    if (req.url === '/health') return res.end(JSON.stringify({ ok: true, running, waiting: queue.length, jobs, pid: process.pid }))
    if (req.url !== '/shoot') { res.statusCode = 404; return res.end() }
    let s = ''; req.on('data', d => s += d); req.on('end', () => { try { queue.push({ job: JSON.parse(s), res }); pump() } catch (e) { res.statusCode = 400; res.end(String(e)) } })
  })
  srv.requestTimeout = 0; srv.headersTimeout = 0; srv.timeout = 0
  srv.on('error', e => { log('server', e.message); process.exit(1) })
  srv.listen(PORT, '127.0.0.1', () => { log('listening on', PORT); getBrowser().catch(e => log(e.message)) })
  // On stop, finish what is running first: other people are waiting for their pictures.
  for (const s of ['SIGTERM', 'SIGINT']) process.on(s, async () => { closing = true; log('stopping'); for (let i = 0; i < 400 && running; i++) await sleep(150); await browser?.close().catch(() => { }); process.exit(0) })
}

function call(url, body) {
  return new Promise((ok, no) => { const r = http.request(url, { method: body ? 'POST' : 'GET', timeout: 0 }, m => { let s = ''; m.on('data', d => s += d); m.on('end', () => m.statusCode === 200 ? ok(JSON.parse(s)) : no(new Error(s))) }); r.on('error', no); r.end(body) })
}

async function client(job) {
  const base = `http://127.0.0.1:${PORT}`
  let up = await call(base + '/health').catch(() => null)
  if (!up) {
    fs.mkdirSync(path.join(os.homedir(), 'logs'), { recursive: true }); const fd = fs.openSync(path.join(os.homedir(), 'logs/shot-daemon.log'), 'a')
    spawn(process.execPath, [SELF, 'daemon'], { detached: true, stdio: ['ignore', fd, fd] }).unref()
    for (let i = 0; i < 60 && !up; i++) { await sleep(250); up = await call(base + '/health').catch(() => null) }
    if (!up) { console.error('capture daemon did not start, see ~/logs/shot-daemon.log'); process.exit(2) }
  }
  const o = await call(base + '/shoot', JSON.stringify(job)), big = n => n >= 1e6 ? (n / 1e6).toFixed(2) + 'M' : n >= 1e3 ? (n / 1e3).toFixed(0) + 'k' : String(n)
  for (const s of o.shots) {
    const t = s.stats
    console.log(`${path.basename(s.file)}  ${s.ms.toFixed(1)} ms/frame (L40S)  ${big(t.triangles)} tris  ${t.calls} calls  ${t.programs} programs  ${t.textures} textures  ${t.megabytes} MB loaded  [${(s.took / 1000).toFixed(1)} s]`)
    if (s.still) console.log(`  settled: ${s.still.n} sub-frames, ${s.still.ms.toFixed(1)} ms each`)
    if (s.print !== undefined) console.log('  print:', typeof s.print === 'string' ? s.print : JSON.stringify(s.print))
  }
  const st = o.shots.at(-1)?.stats ?? o.stats
  if (st) {
    console.log('modules:', Object.entries(st.modules).map(([k, v]) => `${k} ${v}`).join(' | ') || '(none)')
    const over = (st.samplers ?? []).filter(s => s.n > 16); if (over.length) console.log(`TOO MANY TEXTURES: ${over.map(s => `${s.name} uses ${s.n}`).join(', ')}. Macs allow 16 per material, so this will not draw there.`)
    if (st.missing?.length) console.log('missing assets:', st.missing.slice(0, 12).join(', ')); if (st.glError) console.log('GL error', st.glError)
  }
  if (o.failed.length) console.log('failed requests:\n  ' + [...new Set(o.failed)].slice(0, 12).join('\n  '))
  if (o.console.length) console.log('console:\n  ' + o.console.slice(0, 25).map(s => s.replace(/\n/g, '\n    ')).join('\n  '))
  if (o.errors.length) console.log('CAPTURE FAILED:\n  ' + o.errors.join('\n  '))
  console.log(`${o.renderer ?? 'no renderer'}  load ${((o.loadMs ?? 0) / 1000).toFixed(1)} s, total ${((o.totalMs ?? 0) / 1000).toFixed(1)} s`)
  process.exit(o.errors.length || !o.shots.length ? 1 : 0)
}

const [mode, arg] = process.argv.slice(2)
if (mode === 'daemon') await daemon()
else if (mode === 'shoot') await client(JSON.parse(arg === '-' ? fs.readFileSync(0, 'utf8') : arg))
else { console.error('usage: shot.mjs daemon | shoot <json>'); process.exit(1) }
