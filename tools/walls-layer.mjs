// Is a large building ever gone for somebody who stands, walks or rides close to it?     node tools/walls-layer.mjs <url> [slug,slug...] [--quick]
// core/hidden.ts asks the card whether a box around each large piece can be seen. If the eye is outside that box but nearer to it than the near plane, the front of the box is cut away, the card answers
// "nothing", and the whole piece goes. While one stands, that layer is only about 10 cm thick (box + .40 m, near plane .10 m), so steps of half a metre walk past it: the places here are chosen from the layer.
//   Boxes      those hidden.ts itself keeps in `hidden.box`, with the same bounds as there.
//   Pieces     of each landmark the largest one, near by always the finest level. 
//   Eye        before the four sides of each box, at 50 % and 27 % of its length, .36 to 1.1 m outside it, 1.6 m above the ground, looking at the piece. In motion the box grows by six steps of the walker
//              (pad = .4 + 6 * step), so the walk and the ride go along the side at just that distance, and across it from outside to inside.
//   Waiting    34 pictures at each place (one question in nine pictures, two answers in a row), 90 after a change of side; standing 300. In motion every single picture counts.
//   Gone       the piece has left the eye's layer (layers.mask & 1 is 0) though it stands before the eye. For the first ones of every piece the picture is compared with one drawn with hidden.on = false: only if
//              more than 2 % of the points differ does it count, because a piece may rightly be covered by another one.
// Import { layer } to run it inside another test: await layer(page, { slugs, quick }) -> [{ slug, piece, places, gone: ['side 0 .42 m', ...] }]. It uses __fa.setView only and leaves the visitor where he ended.
import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path'; import { createRequire } from 'node:module'; import { fileURLToPath } from 'node:url'
export const SLUGS = ['goldwin-smith-hall', 'lincoln-hall', 'sibley-hall', 'tjaden-hall', 'white-hall', 'mcgraw-hall', 'morrill-hall', 'uris-library', 'olin-library', 'stimson-hall', 'mcgraw-tower', 'bailey-hall']

export async function layer(page, { slugs = SLUGS, quick = false } = {}) {
  const out = []
  for (const slug of slugs) out.push(...await page.evaluate(async (slug, quick) => {
    const E = __fa.engine, res = [], each = (n, f = () => {}) => new Promise(ok => { let k = 0; const off = E.onFrame(() => { f(k); if (++k >= n) { off(); ok() } }) })
    const bounds = m => { if (m.userData.bounds) return m.userData.bounds.clone(); if (!m.geometry.boundingBox) m.geometry.computeBoundingBox(); return m.geometry.boundingBox.clone().applyMatrix4(m.matrixWorld) }
    const pieces = () => [...E.hidden.box.keys()].filter(m => m.name.startsWith(`hero ${slug} opaque`) && m.visible).sort((a, b) => { const s = m => { const b = bounds(m); return (b.max.x - b.min.x) * (b.max.z - b.min.z) }; return s(b) - s(a) })
    const grab = () => new Promise(ok => { const off = E.onFrame(() => { off(); const c = document.createElement('canvas'); c.width = 96; c.height = 64; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(E.renderer.domElement, 0, 0, 96, 64); ok(g.getImageData(0, 0, 96, 64).data) }) })
    const differ = (a, b) => { let n = 0; for (let i = 0; i < a.length; i += 4) if (Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]) > 60) n++; return n / (a.length / 4) }
    const really = async () => { const a = await grab(); E.hidden.on = false; await each(4); const b = await grab(); E.hidden.on = true; return differ(a, b) > .02 }
    let list = pieces()
    if (!list.length) { const h = (await (await fetch('gen/heroes/manifest.json')).json()).heroes[slug]; if (!h) return [{ slug, piece: '', places: 0, gone: ['not in the manifest'] }]; const x = h.box[1][0] + h.pos[0] + 5, y = (h.box[0][1] + h.box[1][1]) / 2 + h.pos[1]; __fa.setView({ pos: [x, y, __fa.ctx.heightAt(x, -y, 400) + 1.6], look: [h.pos[0], y, h.pos[2] + 4], fov: 50 }); for (let k = 0; k < 12 && !(list = pieces()).length; k++) await each(60) }
    if (!list.length) return [{ slug, piece: '', places: 0, gone: ['never loaded'] }]
    {
      const gone = []; let places = 0, m = null; const b = bounds(list[0]), w = [b.min.x, b.max.x, -b.max.z, -b.min.z], c = [(w[0] + w[1]) / 2, (w[2] + w[3]) / 2]
      for (let side = 0; side < 4; side++) {
        const L = side < 2 ? w[3] - w[2] : w[1] - w[0], put = (d, a) => { const X = side === 0 ? w[1] + d : side === 1 ? w[0] - d : w[0] + a, Y = side === 2 ? w[3] + d : side === 3 ? w[2] - d : w[2] + a, h = __fa.ctx.heightAt(X, -Y, 400); __fa.setView({ pos: [X, Y, h + 1.6], look: [side < 2 ? c[0] : X, side < 2 ? Y : c[1], h + 4], fov: 50 }) }
        put(1.1, L * .5); await each(90); const find = () => pieces().find(q => q.name.endsWith(' 0'));      /* near by it is always the finest level */ m = find(); for (let k = 0; k < 8 && !m; k++) { await each(50); m = find() } if (!m) { gone.push(`side ${side}: never loaded`); continue }
        let told = 0; const note = async t => { if (told++ < 2 && !await really()) return; gone.push(`side ${side} ${t}`) }
        for (const f of quick ? [.5] : [.5, .27]) for (const d of quick ? [.42, .46, .5] : [.36, .42, .46, .5, .54, .58, .64, .72, .85, 1.1]) { put(d, L * f); await each(34); places++; if (!(m.layers.mask & 1)) await note(`${d} m at ${f}`) }
        if (quick) continue
        const run = async (what, n, f) => { let g = 0; await each(n, k => { if (k > 3 && !(m.layers.mask & 1)) g++; put(...f(k)) }); places += n; if (g) gone.push(`side ${side} ${what}: ${g} of ${n} pictures`) }, s = L * .3
        await run('standing', 300, () => [.45, s]); await run('walking along', 180, k => [.45 + .0233 * 6, s + k * .0233]); await run('walking across', 130, k => [2.6 - k * .0233, s]); await run('riding along', 120, k => [.45 + .1 * 6, s + k * .1]); await run('riding across', 60, k => [6 - k * .1, s])
      }
      res.push({ slug, piece: m?.name ?? '', places, gone })
    }
    return res
  }, slug, quick))
  return out
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const a = process.argv.slice(2), quick = a.includes('--quick'), [url, list] = a.filter(q => !q.startsWith('--')), dir = fs.mkdtempSync(path.join(os.tmpdir(), 'fa-layer-')), at = [process.env.FA_WEB, path.join(path.dirname(fileURLToPath(import.meta.url)), '../web')].find(q => q && fs.existsSync(path.join(q, 'package.json')))
  const { default: pp } = await import('file://' + createRequire(path.join(at, 'package.json')).resolve('puppeteer-core')), b = await pp.launch({ executablePath: process.env.CHROME ?? '/usr/bin/google-chrome', headless: true, userDataDir: dir, protocolTimeout: 1800000, defaultViewport: { width: 720, height: 480, deviceScaleFactor: 1 }, args: ['--no-sandbox', '--ignore-gpu-blocklist', '--enable-gpu', '--mute-audio', '--use-gl=angle', '--use-angle=gl-egl'] })
  try {
    const p = await b.newPage(); p.setDefaultTimeout(180000); await p.goto(url, { waitUntil: 'domcontentloaded' }); await p.waitForFunction('window.__fa?.isReady'); await new Promise(r => setTimeout(r, 6000)); await p.evaluate(() => { __fa.engine.quality.adaptive = false; __fa.engine.controls?.setThird?.(false) })
    let n = 0, g = 0; for (const s of list ? list.split(',') : SLUGS) for (const r of await layer(p, { slugs: [s], quick })) { n += r.places; g += r.gone.length; console.log(r.slug.padEnd(20), String(r.places).padStart(5), 'places', r.gone.length ? 'GONE ' + r.gone.slice(0, 8).join('; ') + (r.gone.length > 8 ? ' and ' + (r.gone.length - 8) + ' more' : '') : 'always there') }
    console.log(g ? `FAILED: gone in ${g} of the tests` : `Always there, at ${n} places.`); process.exitCode = g ? 1 : 0
  } finally { await b.close(); fs.rmSync(dir, { recursive: true, force: true }) }
}
