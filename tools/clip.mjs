// Records consecutive frames. Runs on the forge, called by tools/clip.
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { createRequire } from 'node:module'
const j = JSON.parse(process.argv[2]), dir = process.argv[3], here = path.dirname(new URL(import.meta.url).pathname)
const { default: pp } = await import('file://' + createRequire(path.join(here, '../web/package.json')).resolve('puppeteer-core'))
// Shares the capture daemon's browser (tools/shot starts it): its own tab, closed afterwards.
const act = fs.readFileSync(path.join(os.homedir(), '.cache/far-above-chrome/DevToolsActivePort'), 'utf8').trim().split('\n')
const b = await pp.connect({ browserWSEndpoint: `ws://127.0.0.1:${act[0]}${act[1]}`, protocolTimeout: 600000, defaultViewport: null }); let page = null, own = null
const log = []; let code = 0
try {
  // A window of its own: a tab that somebody else's new tab covers gets no frames and no input.
  own = await b.createBrowserContext(); const p = page = await own.newPage(); await p.setViewport({ width: j.size[0], height: j.size[1], deviceScaleFactor: 1 }); p.on('console', m => { if (m.type() === 'error') log.push(m.text().slice(0, 300)) }); p.on('pageerror', e => log.push(String(e).slice(0, 300)))
  const q = new URLSearchParams({ ui: '0' }); if (!j.play || j.smooth) q.set('shot', '1'); if (j.smooth) q.set('drive', '1')
  for (const k of ['only', 'skip', 'quality', 'weather', 'season', 'hour', 'view']) if (j[k] !== undefined) q.set(k, j[k])
  for (const [k, v] of new URLSearchParams(j.flags ?? '')) q.set(k, v)
  await p.goto(`${process.env.FA_APP ?? 'http://127.0.0.1:5173/'}?${q}`, { waitUntil: 'domcontentloaded' })
  await p.waitForFunction('window.__fa', { timeout: 60000 }); await p.evaluate(() => __fa.ready)
  const r = await p.evaluate(() => { const g = __fa.ctx.renderer.getContext(); return g.isContextLost() ? 'context lost' : __fa.stats().renderer }); if (!/NVIDIA/.test(r)) throw new Error('not on the GPU: ' + r)
  await p.evaluate(async v => { if (v) __fa.setView(v); await __fa.settle({ timeout: 60000 }) }, j.view)
  for (const [k, f] of [['season', 'setSeason'], ['hour', 'setHour']]) if (j[k] !== undefined) await p.evaluate((f, v) => __fa[f](v), f, j[k])
  await p.evaluate(() => __fa.settle({ timeout: 60000 }))
  const save = (i, u) => fs.writeFileSync(path.join(dir, 'f', String(i).padStart(4, '0') + '.jpg'), Buffer.from(u.slice(u.indexOf(',') + 1), 'base64'))
  if (j.play && j.smooth) {
    // Simulated clock: 60 steps a second, every second one is drawn and kept, whatever the machine is doing.
    await p.evaluate(fs.readFileSync(path.join(here, 'play.js'), 'utf8')); await p.evaluate((s, m) => { if (m !== 'keep') __fa.engine.controls.setMode(m, 0); return __play.load(s) }, j.play, j.mode ?? 'walk')
    const every = Math.max(1, +(j.every ?? 2))
    for (let i = 0, more = true; more && i < 3600; i++) { const [m, u] = await p.evaluate(n => { for (let k = 1; k < n; k++) __play.step(false); const m = __play.step(true); return [m, __fa.ctx.renderer.domElement.toDataURL('image/jpeg', .9)] }, every); more = m; save(i, u) }
    fs.writeFileSync(path.join(dir, 'track.json'), JSON.stringify(await p.evaluate(() => __play.track)))
  } else if (!j.play) {
    await p.evaluate(j => { const c = __fa.ctx.camera, V = c.position.constructor, P = c.position.clone(), f = c.getWorldDirection(new V()), r = new V().crossVectors(f, c.up).normalize(), D = { still: 0, dolly: 3, truck: 3, rise: 3, orbit: 12, turn: 20 }[j.move], A = j.amount ?? D
      window.__step = k => { const s = A * k; if (j.move === 'dolly') c.position.copy(P).addScaledVector(f, s); if (j.move === 'truck') c.position.copy(P).addScaledVector(r, s); if (j.move === 'rise') { c.position.copy(P); c.position.y += s }
        if (j.move === 'turn') { c.lookAt(P.clone().add(f.clone().applyAxisAngle(c.up, -s * Math.PI / 180))) }
        if (j.move === 'orbit') { const t = P.clone().addScaledVector(f, 60), o = P.clone().sub(t).applyAxisAngle(c.up, s * Math.PI / 180); c.position.copy(t).add(o); c.lookAt(t) }
        c.updateMatrixWorld(); __fa.engine.frame(1 / 30); return __fa.ctx.renderer.domElement.toDataURL('image/jpeg', .95) } }, j)
    for (let i = 0; i < 8; i++) await p.evaluate(() => window.__step(0))
    for (let i = 0; i < j.frames; i++) save(i, await p.evaluate(k => window.__step(k), i / Math.max(1, j.frames - 1)))
  } else {
    await p.evaluate(async m => { const e = __fa.engine; if (m !== 'keep') e.setMode(m); for (let i = 0; i < 300 && e.controls.flying; i++) await new Promise(r => setTimeout(r, 30)); window.__trk = []; const c = __fa.ctx.camera; let l = performance.now()
      const tick = t => { const g = __fa.ctx.heightAt(c.position.x, c.position.z, c.position.y), r = e.controls.rig; window.__trk.push([+(t).toFixed(1), +c.position.x.toFixed(3), +c.position.y.toFixed(3), +c.position.z.toFixed(3), +(c.position.y - g).toFixed(3), +(t - l).toFixed(1), +(r.yaw * 57.2958).toFixed(2), +(r.pitch * 57.2958).toFixed(2), +r.fov.toFixed(2), ['walk', 'fly', 'path'].indexOf(e.controls.mode)]); l = t; requestAnimationFrame(tick) }; requestAnimationFrame(tick) }, j.mode ?? 'walk')
    await p.mouse.move(j.size[0] / 2, j.size[1] / 2); let n = 0, on = true, window = null
    const rec = (async () => { while (on) { const u = await p.screenshot({ type: 'jpeg', quality: 80, encoding: 'base64' }).catch(() => null); if (u) save(n++, ',' + u); await new Promise(r => setTimeout(r, 60)) } })()
    for (const s of j.play.split(',')) {
      const a = s.split(':'), v = a.slice(1).map(Number), rest = ms => new Promise(r => setTimeout(r, ms)), [W, H] = j.size; window ??= { x: W / 2, y: H / 2 }
      if (a[0] === 'at') { window = { x: v[0] * W, y: v[1] * H }; await p.mouse.move(window.x, window.y, { steps: 4 }); await rest(80); continue }
      if (a[0] === 'mouse' || a[0] === 'right') {                                     // drag by dx, dy pixels; :flick lets go while moving
        const b = a[0] === 'right' ? { button: 'right' } : {}, n = 24; await p.mouse.down(b)
        for (let k = 1; k <= n; k++) { const e = a[3] === 'flick' ? k / n : (1 - Math.cos((k / n) * Math.PI)) / 2; await p.mouse.move(window.x + v[0] * e, window.y + v[1] * e); await rest(14) }
        if (a[3] !== 'flick') await rest(120); await p.mouse.up(b); await rest(a[3] === 'flick' ? 900 : 200); await p.mouse.move(window.x, window.y); continue }
      if (a[0] === 'wheel') { await p.mouse.wheel({ deltaY: v[0] }); await rest(900); continue }
      if (['scroll', 'swipe', 'pinch'].includes(a[0])) {                              // a trackpad: many small events that die away. scroll:total  swipe:total  pinch:total
        const n = 40, c = await p.createCDPSession(); let sum = 0; for (let k = 0; k < n; k++) sum += Math.sin(((k + 1) / (n + 1)) * Math.PI) ** 1.5
        for (let k = 0; k < n; k++) { const d = (v[0] * Math.sin(((k + 1) / (n + 1)) * Math.PI) ** 1.5) / sum; await c.send('Input.dispatchMouseEvent', { type: 'mouseWheel', x: window.x, y: window.y, deltaX: a[0] === 'swipe' ? d : 0, deltaY: a[0] === 'swipe' ? 0 : d, modifiers: a[0] === 'pinch' ? 2 : 0 }); await rest(14) }
        await c.detach(); await rest(500); continue }
      if (a[0] === 'wait') { await rest(v[0] * 1000); continue }
      if (a[0] === 'go') { await p.evaluate(m => __fa.setMode(m), a[1]); await rest(100); await p.waitForFunction('!__fa.engine.controls.flying', { timeout: 20000 }); continue }
      if (a[0] === 'click') { await p.mouse.click(window.x, window.y); await rest(250); continue }
      const m = s.match(/^(?:(\w+)\+)?([A-Za-z]+?)([\d.]*)$/), key = m[2].length === 1 ? 'Key' + m[2].toUpperCase() : m[2]
      if (m[1]) await p.keyboard.down(m[1]); await p.keyboard.down(key); await new Promise(r => setTimeout(r, 1000 * +(m[3] || .2))); await p.keyboard.up(key); if (m[1]) await p.keyboard.up(m[1])
    }
    await new Promise(r => setTimeout(r, 500)); on = false; await rec; fs.writeFileSync(path.join(dir, 'track.json'), JSON.stringify(await p.evaluate(() => window.__trk)))
  }
} catch (e) { log.push('FAILED ' + (e?.message ?? e)); code = 1 } finally { await own?.close().catch(() => 0); b.disconnect(); if (log.length) console.log([...new Set(log)].slice(0, 12).join('\n')) }
process.exit(code)
