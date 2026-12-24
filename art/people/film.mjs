// Films people in the real app, frame by frame with a fixed time step. Runs on the forge (art/people/film calls it).
// job: { flags, only, season, hour, weather, size, frames, dt, warm, setup: js, each: js(i), print: js, crop:[x,y,w,h], cols, every, name }
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { createRequire } from 'node:module'; import { execFileSync } from 'node:child_process'
const j = JSON.parse(fs.readFileSync(0, 'utf8')), dir = process.argv[2], web = path.join(os.homedir(), 'far-above/web'); fs.mkdirSync(dir + '/f', { recursive: true })
const { default: pp } = await import('file://' + createRequire(path.join(web, 'package.json')).resolve('puppeteer-core'))
// A browser of its own, closed at the end: whatever happens here cannot disturb the shared capture daemon.
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'people-film-')), b = await pp.launch({ executablePath: '/usr/bin/google-chrome', headless: true, protocolTimeout: 300000, userDataDir: prof, defaultViewport: null, args: ['--no-sandbox', '--ignore-gpu-blocklist', '--enable-gpu', '--disable-dev-shm-usage', '--hide-scrollbars', '--mute-audio', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', '--use-angle=vulkan', '--enable-features=Vulkan', '--disable-vulkan-surface', '--force-gpu-mem-available-mb=8192'] })
process.on('SIGTERM', () => { b.close().finally(() => process.exit(1)) })
let code = 0; const log = []
try {
  const p = await b.newPage(), [w, h] = j.size ?? [1280, 720]; await p.setViewport({ width: w, height: h, deviceScaleFactor: j.scale ?? 1 }); p.on('console', m => { if (m.type() === 'error') log.push(m.text().slice(0, 400)) }); p.on('pageerror', e => log.push(String(e.stack ?? e).slice(0, 600)))
  const q = new URLSearchParams({ ui: '0', shot: '1' }); for (const k of ['only', 'skip', 'quality', 'weather', 'season', 'hour', 'view']) if (j[k] !== undefined) q.set(k, j[k]); for (const [k, v] of new URLSearchParams(j.flags ?? '')) q.set(k, v)
  await p.goto(`${process.env.FA_APP ?? 'http://127.0.0.1:5173/'}?${q}`, { waitUntil: 'domcontentloaded' }); await p.waitForFunction('window.__fa', { timeout: 60000 }); await p.evaluate(() => __fa.ready); await p.evaluate(() => __fa.settle({ timeout: 60000 }))
  await p.evaluate(j => { const f = s => s ? (0, eval)(`(async (i, V) => {const E=__fa.engine,C=__fa.ctx.camera,L=window.__life,H=(x,z,y)=>__fa.ctx.heightAt(x,z,y);${s}})`) : async () => {}; window.__each = f(j.each); window.__setup = f(j.setup); window.__V = __fa.ctx.camera.position.constructor }, j)
  await p.evaluate(() => window.__setup(0, window.__V)); const dt = j.dt ?? 1 / 30
  await p.evaluate(async (n, dt) => { for (let i = -n; i < 0; i++) { await window.__each(i, window.__V); __fa.ctx.camera.updateMatrixWorld(); __fa.engine.frame(dt) } await __fa.settle({ timeout: 60000, frames: 0 }) }, j.warm ?? 20, dt)
  const every = j.every ?? 1; let n = 0
  for (let i = 0; i < (j.frames ?? 48); i++) {
    const keep = i % every === 0, u = await p.evaluate(async (i, dt, keep, crop) => { await window.__each(i, window.__V); __fa.ctx.camera.updateMatrixWorld(); __fa.engine.frame(dt); if (!keep) return null; const c = __fa.ctx.renderer.domElement; if (!crop) return c.toDataURL('image/jpeg', .93); const k = document.createElement('canvas'); k.width = crop[2]; k.height = crop[3]; k.getContext('2d').drawImage(c, -crop[0], -crop[1]); return k.toDataURL('image/jpeg', .93) }, i, dt, keep, j.crop ?? null)
    if (u) fs.writeFileSync(`${dir}/f/${String(n++).padStart(4, '0')}.jpg`, Buffer.from(u.slice(u.indexOf(',') + 1), 'base64'))
  }
  if (j.print) console.log(JSON.stringify(await p.evaluate(s => (0, eval)(`(async()=>{const L=window.__life;return (${s})})()`), j.print)))
  const nm = j.name ?? 'film', cols = j.cols ?? 8; execFileSync('montage', [...fs.readdirSync(dir + '/f').sort().filter((_, i) => i % (j.pick ?? 1) === 0).map(f => dir + '/f/' + f), '-tile', cols + 'x', '-geometry', `${j.thumb ?? 240}x+2+2`, '-background', '#222', '-quality', '90', `${dir}/${nm}.jpg`])
  if (j.video) execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(Math.round(1 / dt / every)), '-i', dir + '/f/%04d.jpg', '-pix_fmt', 'yuv420p', '-crf', '20', `${dir}/${nm}.mp4`])
} catch (e) { log.push('FAILED ' + (e?.stack ?? e)); code = 1 } finally { await b.close().catch(() => 0); fs.rmSync(prof, { recursive: true, force: true }); if (log.length) console.log([...new Set(log)].slice(0, 10).join('\n')) }
fs.rmSync(dir + '/f', { recursive: true, force: true }); process.exit(code)
