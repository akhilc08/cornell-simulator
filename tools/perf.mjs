// Measures the running app on a build machine. People call tools/perf on the Mac.   node tools/perf.mjs '<json job>'
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { createRequire } from 'node:module'; import { execSync } from 'node:child_process'
const j = JSON.parse(process.argv[2]), here = path.dirname(new URL(import.meta.url).pathname), T0 = Date.now()
const { default: pp } = await import('file://' + createRequire(path.join(here, '../web/package.json')).resolve('puppeteer-core'))
const app = j.app ?? process.env.FA_APP ?? 'http://127.0.0.1:5173/', out = { app, when: new Date().toISOString(), views: {}, notes: [] }, home = fs.mkdtempSync(path.join(os.tmpdir(), 'fa-perf-'))
// OpenGL below WebGL, not Vulkan as in tools/shot: Chrome 159 on Vulkan loses the context at the first timer query.
// A browser of its own with an empty cache: honest downloads, and nobody else's tabs in the way.
const b = await pp.launch({ executablePath: '/usr/bin/google-chrome', headless: true, userDataDir: home, protocolTimeout: 600000, defaultViewport: null, args: ['--no-sandbox', '--ignore-gpu-blocklist', '--enable-gpu', '--disable-dev-shm-usage', '--hide-scrollbars', '--mute-audio', '--force-device-scale-factor=1', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', '--disable-gpu-watchdog', '--js-flags=--max-old-space-size=8192', '--force-gpu-mem-available-mb=16384', ...(process.env.FA_ANGLE === 'vulkan' ? ['--use-angle=vulkan', '--enable-features=Vulkan', '--disable-vulkan-surface'] : ['--use-gl=angle', '--use-angle=gl-egl'])] })
const sleep = ms => new Promise(r => setTimeout(r, ms)), KIND = [[/^\/gen\/terrain-lite|^\/gen\/nav\//, 'engine'], [/^\/gen\/tex\//, 'textures (arch)'], [/^\/gen\/light\//, 'light'], [/^\/gen\/trees\/quad/, 'quad-trees'], [/^\/gen\/([\w-]+)/, null], [/^\/lib\//, 'decoders'], [/./, 'code']]
const kindOf = u => { const p = new URL(u).pathname; for (const [r, k] of KIND) { const m = r.exec(p); if (m) return k ?? { ground: 'terrain', 'terrain-look': 'terrain', 'terrain-standin': 'terrain', plants: 'grass and shrubs' }[m[1]] ?? m[1] } }
let code = 0, page
try {
  page = await b.newPage(); await page.setViewport({ width: j.size[0], height: j.size[1], deviceScaleFactor: 1 }); page.on('console', m => { if (m.type() === 'error') out.notes.push(m.text().slice(0, 300)) }); page.on('pageerror', e => out.notes.push('page error ' + String(e?.stack ?? e).slice(0, 400)))
  await page.evaluateOnNewDocument(fs.readFileSync(path.join(here, 'perf-page.js'), 'utf8'))
  const cdp = await page.createCDPSession(), req = new Map(), got = []; await cdp.send('Network.enable', { maxTotalBufferSize: 1, maxResourceBufferSize: 1 }); let t0 = 0
  cdp.on('Network.responseReceived', e => req.set(e.requestId, e.response.url)); cdp.on('Network.loadingFinished', e => { const u = req.get(e.requestId); if (u?.startsWith('http')) got.push({ t: Date.now() - t0, u, n: e.encodedDataLength }) })
  const bytes = (from, to) => { const by = {}, big = []; for (const g of got) { if (g.t < from || g.t > to) continue; const k = kindOf(g.u); by[k] = (by[k] ?? 0) + g.n; big.push(g) } return { total: Object.entries(by).filter(([k]) => k !== 'code').reduce((s, [, v]) => s + v, 0), by, files: big.length, big: big.filter(g => kindOf(g.u) !== 'code').sort((a, c) => c.n - a.n).slice(0, 25).map(g => [g.n, new URL(g.u).pathname.replace('/gen/', '')]) } }
  const q = new URLSearchParams({ shot: '1', ui: '0', dpr: String(j.dpr) }); for (const k of ['only', 'skip', 'quality', 'weather', 'season', 'hour']) if (j[k] !== undefined) q.set(k, j[k]); for (const [k, v] of new URLSearchParams(j.flags ?? '')) q.set(k, v); q.set('view', j.views[0])
  t0 = Date.now(); await page.goto(`${app}?${q}`, { waitUntil: 'domcontentloaded', timeout: 120000 }); await page.waitForFunction('window.__fa || window.__faError', { timeout: 120000, polling: 50 }); const early = await page.evaluate(() => window.__faError); if (early) throw new Error(early)
  out.renderer = await page.evaluate(() => __fa.stats().renderer); if (!/NVIDIA|Apple|AMD/.test(out.renderer) || /SwiftShader|llvmpipe/.test(out.renderer)) throw new Error('software renderer: ' + out.renderer)
  await page.evaluate(() => Promise.race([__fa.ready, new Promise((_, n) => setTimeout(() => n(new Error('world did not load in 240 s')), 240000))])); const first = Date.now() - t0
  await page.evaluate(() => __fa.settle({ timeout: 120000 })); const full = Date.now() - t0
  out.load = { firstMs: first, settledMs: full, first: bytes(0, first), settled: bytes(0, full), shaders: await page.evaluate(() => ({ ...__perf.shaders })) }; out.modules = await page.evaluate(() => __fa.stats().modules)
  for (const [i, v] of j.views.entries()) {
    const t = Date.now(), at = t - t0; await page.evaluate(async (v, j) => { __fa.setView(v); if (j.season) __fa.setSeason(j.season); if (j.hour !== undefined) __fa.setHour(+j.hour); if (j.weather) __fa.setWeather(j.weather); if (j.eval) await (0, eval)(`(async()=>{${j.eval}})()`); await __fa.settle({ timeout: 90000 }) }, v, j)
    const r = out.views[v] = { settle: Date.now() - t, more: i ? bytes(at, Date.now() - t0).total : 0 }
    r.rest = await page.evaluate(o => __perf.measure(o), { n: j.n, modules: j.modules !== false }); if (j.move !== false) r.move = await page.evaluate(o => __perf.measure(o), { n: Math.max(8, Math.round(j.n * .6)), walk: 1.6, turnBy: .12, modules: false })
    r.mem = await page.evaluate(() => __perf.mem()); r.stats = await page.evaluate(() => { const s = __fa.stats(); return { triangles: s.triangles, calls: s.calls, programs: s.programs, textures: s.textures, samplers: s.samplers } })
  }
  if (j.stroll) out.stroll = await page.evaluate(o => __perf.stroll(o), { path: j.stroll, speed: j.speed ?? 3, seconds: j.seconds ?? 12 })
  if (j.visit) { for (const v of j.visit) await page.evaluate(async v => { __fa.setView(v); await __fa.settle({ timeout: 60000 }) }, v); out.visit = bytes(0, Date.now() - t0); out.visitMem = await page.evaluate(() => __perf.mem()) }
} catch (e) { out.error = String(e?.message ?? e).slice(0, 1500); code = 1 } finally { await b.close().catch(() => 0); fs.rmSync(home, { recursive: true, force: true }) }
out.tookMs = Date.now() - T0; try { out.machine = execSync('nvidia-smi --query-gpu=name --format=csv,noheader', { encoding: 'utf8' }).trim() + ', load ' + os.loadavg()[0].toFixed(0) } catch { }
fs.mkdirSync(path.dirname(j.out), { recursive: true }); fs.writeFileSync(j.out, JSON.stringify(out)); if (out.error) console.error('FAILED', out.error, out.notes.slice(0, 5).join('\n')); process.exit(code)
