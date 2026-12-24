// Compiles everything, live AND settled into a photograph (?still=1), and fails loudly. For everyone who touches core/shade.ts, light-volume.ts, shadows, lamps or a material.
//
//   node tools/shader-check.mjs [http://127.0.0.1:5173/] [folder for pictures]      on a machine with a card, about two minutes. Ends with 0 when all is well, with 1 otherwise.
//
// Why: outside captures the page never asks whether a shader compiled (asking makes it wait), and the still programs are only built once the camera has rested. A mistake there stays unseen.
// The first scene waits longer: the world is still loading.
// How: every program the page creates is written down. After each scene all of them must have linked, and the picture must really have settled; otherwise that is a failure too.
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { createRequire } from 'node:module'
const url = process.argv[2] ?? 'http://127.0.0.1:5173/', out = process.argv[3], home = fs.mkdtempSync(path.join(os.tmpdir(), 'shader-check-')); if (out) fs.mkdirSync(out, { recursive: true })
const root = fs.existsSync(path.join(import.meta.dirname, '../web/package.json')) ? path.join(import.meta.dirname, '../web/package.json') : '/home/ubuntu/far-above/web/package.json'
const { default: pp } = await import('file://' + createRequire(root).resolve('puppeteer-core'))
/** name, season, snow, weather, hour, eye (x, z), heading */
const SCENES = [['day', 'autumn', 0, 'fair', 14, 56, -204, -1.57], ['dusk', 'autumn', 0, 'fair', 18.2, 103, -215, 3.1416], ['night-lamp', 'autumn', 0, 'fair', 21.2, 103, -215, 3.1416], ['snow', 'winter', .85, 'snow', 14, 56, -204, -1.57], ['snow-night', 'winter', .85, 'snow', 21.2, -5, -78, -2.6], ['glass', 'autumn', 0, 'fair', 14, 20, -45, 3.1416]]
let bad = 0; const say = (ok, t) => { if (!ok) bad++; console.log((ok ? 'ok    ' : 'FAIL  ') + t) }
const b = await pp.launch({ executablePath: '/usr/bin/google-chrome', headless: true, userDataDir: home, protocolTimeout: 300000, defaultViewport: null, args: ['--no-sandbox', '--ignore-gpu-blocklist', '--enable-gpu', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--use-gl=angle', '--use-angle=gl-egl'] })
try {
  const p = await b.newPage(); p.on('pageerror', e => say(false, 'page error: ' + String(e).slice(0, 300))); p.on('console', m => { if (/\[still\]/.test(m.text())) say(false, m.text().slice(0, 300)) })
  await p.evaluateOnNewDocument(() => {
    const P = WebGL2RenderingContext.prototype, L = globalThis.__programs = [], link = P.linkProgram; P.linkProgram = function (q) { L.push({ gl: this, q, s: this.getAttachedShaders(q) }); return link.call(this, q) }
    globalThis.__broken = () => { const seen = new Set(), r = []; for (const { gl, q, s } of L) { if (!gl.isProgram(q) || gl.getProgramParameter(q, gl.LINK_STATUS)) continue; const name = (gl.getShaderSource(s[1] ?? s[0]) ?? '').match(/#define SHADER_NAME (\S+)/)?.[1] ?? '?', log = s.map(x => gl.getShaderInfoLog(x)).filter(Boolean).join(' ').trim().split('\n').slice(0, 3).join(' / ') || gl.getProgramInfoLog(q), k = name + log.replace(/\d+:\d+/g, ''); if (!seen.has(k)) { seen.add(k); r.push(name + ': ' + log.slice(0, 260)) } } return r } })
  await p.setViewport({ width: 960, height: 600 }); await p.goto(url + (url.includes('?') ? '&' : '?') + 'ui=0&still=1&step=3&season=autumn&hour=14', { waitUntil: 'domcontentloaded' }); await p.waitForFunction('window.__fa', { timeout: 90000 }); await p.evaluate(() => Promise.race([__fa.ready, new Promise(r => setTimeout(r, 60000))]))
  await p.evaluate(() => { const e = __fa.engine; e.controls.enabled = false; e.controls.update = () => {} })
  const told = new Set()
  for (const [name, season, snow, weather, hour, x, z, yaw] of SCENES) {
    await p.evaluate((season, snow, weather, hour, x, z, yaw) => { const e = __fa.engine, k = __fa.ctx.camera; e.still.wake(); e.setSeason(season); e.setSnow(snow); e.setWeather(weather); e.setHour(hour); const y = __fa.ctx.heightAt(x, z) + 1.7; k.position.set(x, y, z); k.fov = 60; k.updateProjectionMatrix(); k.lookAt(x + Math.sin(yaw) * 9, y + .4, z - Math.cos(yaw) * 9); k.updateMatrixWorld() }, season, snow, weather, hour, x, z, yaw)
    let st = ["live", 0]; for (let i = 0; i < (name === SCENES[0][0] ? 75 : 25); i++) { await new Promise(r => setTimeout(r, 2000)); st = await p.evaluate(() => [__fa.engine.still.phase, __fa.engine.still.n]); if (st[0] === 'run' && st[1] > 60) break }
    const [n, broken] = await p.evaluate(() => [__programs.length, __broken()]), fresh = broken.filter(t => !told.has(t)); for (const t of fresh) { told.add(t); say(false, `${name}: does not compile: ${t}`) }
    say(st[0] === 'run' && st[1] > 60, `${name}: ${st[0] === 'run' ? 'settled' : 'did NOT settle'}, ${st[1]} pictures gathered`); if (!broken.length) say(true, `${name}: all ${n} programs linked`); if (out) await p.screenshot({ path: path.join(out, name + '.jpg'), type: 'jpeg', quality: 90 })
  }
} catch (e) { say(false, String(e).slice(0, 300)) } finally { await b.close(); fs.rmSync(home, { recursive: true, force: true }) }
console.log(bad ? `\n######  ${bad} FAILURE(S): do not push this.  ######` : '\nEverything compiles, live and settled.'); process.exit(bad ? 1 : 0)
