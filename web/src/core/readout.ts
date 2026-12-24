// ?fps=1: the numbers of this very machine in a corner of the picture. Click it to copy them as text.
import type { Engine } from './engine'

export function readout(e: Engine): void {
  const el = document.createElement('div'), gl = e.renderer.getContext() as WebGL2RenderingContext, info = gl.getExtension('WEBGL_debug_renderer_info'), card = info ? String(gl.getParameter(info.UNMASKED_RENDERER_WEBGL)) : '?'
  el.style.cssText = 'position:fixed;left:10px;top:10px;z-index:99999;font:12px/1.45 ui-monospace,Menlo,monospace;color:#fff;background:#000b;padding:8px 11px;border-radius:6px;white-space:pre;cursor:copy;user-select:text'
  document.body.appendChild(el); el.onclick = () => { void navigator.clipboard?.writeText(el.textContent + '\n' + navigator.userAgent).catch(() => {}); (document.activeElement as HTMLElement | null)?.blur?.() }
  // Card time: how long until the card says that it is done with a frame. Timer queries where there are any, fences otherwise (those include waiting in line).
  const ext = /vulkan/i.test(card) ? null : gl.getExtension('EXT_disjoint_timer_query_webgl2') as any, q = ext ? gl.createQuery() : null; let asked = false, gpu = 0
  // Card time of each part, one part per frame in turn. On Apple chips parts overlap, so they need not add up to the whole; what counts is which is big.
  const part: Record<string, { ms: number; n: number }> = {}, names: string[] = ['whole']; let turn = 0, open = '', want = 'whole', cur = '', got = false
  const group = (sc: any, c: any): string => { if (sc === e.scene) return c === e.camera ? 'scene' : 'mirror and ground'; if (sc === (e.shadows as any).dummy) return 'shadow maps'; const n = sc.children[0]?.material?.name ?? ''; return /^shadow/.test(n) ? 'shadow maps' : /^(cloud|sky)/.test(n) ? 'sky' : /^ao/.test(n) ? 'contact' : /^aa-g/.test(n) ? 'gather' : /^aa-s/.test(n) ? 'sharpen' : /^(bloom|around)/.test(n) ? 'glow' : /^wave/.test(n) ? 'waves' : n || 'other' }
  const end = () => { if (open) { gl.endQuery(ext.TIME_ELAPSED_EXT); open = ''; got = true } }
  if (q) { const r = e.renderer, f = r.render; r.render = function (sc: any, c: any) { const g = group(sc, c); if (g !== cur) { if (open && open !== 'whole') end(); cur = g; if (!names.includes(g)) names.push(g); if (!asked && !got && want === g) { gl.beginQuery(ext.TIME_ELAPSED_EXT, q); open = g } } return f.call(r, sc, c) } as any }
  // How this visit began. Bytes that really crossed the line come from the browser's own books (0 for a file from its cache); what workers fetch (the quad's trees, 20 to 40 MB) is not in them.
  const first10: number[] = []; let start = 0, before = 0
  const line = () => (performance.getEntriesByType('resource') as PerformanceResourceTiming[]).reduce((n, r) => n + (r.transferSize || 0), 0) / 1e6
  const load = () => {
    if (!start) return 'start  not yet'
    const w = performance.getEntriesByName('walls in view')[0]?.startTime, all = performance.getEntriesByType('resource') as PerformanceResourceTiming[], kept = all.filter(r => r.decodedBodySize > 2e4 && r.transferSize < r.encodedBodySize * .5).length, big = all.filter(r => r.decodedBodySize > 2e4).length
    return `start  walking after ${(start / 1000).toFixed(1)} s   walls sharp ${w ? (w / 1000).toFixed(1) + ' s' : 'not yet'}   over the line, without the quad's trees, ${before.toFixed(0)} MB before, ${line().toFixed(0)} MB so far   ${kept > big / 2 ? 'repeat' : 'first'} visit\n       first 10 s: ${first10.filter(g => g > 50).length} frames over 50 ms, worst ${Math.round(Math.max(0, ...first10))} ms`
  }
  { let was = 0; const see = () => { const t = performance.now(); if (!start && e.controls.input.enabled && !e.quiet) { start = t; before = line() } else if (start && was) first10.push(t - was); was = t; if (!start || t - start < 10000) requestAnimationFrame(see) }; requestAnimationFrame(see) }
  // ?measure=1: once, ten seconds after the start.
  let measured = ''
  if (new URLSearchParams(location.search).has('measure')) { measured = 'measurement in 10 s, then about a minute of standstill: please do not touch anything'; const show = (t: string) => { measured = t; draw() }, go = (): unknown => e.controls.input.enabled && !e.quiet ? setTimeout(() => void import('./measure').then(m => m.measure(e, show)).then(show).catch(x => show('measurement failed: ' + x)), 10000) : setTimeout(go, 300); go() }
  const gaps: number[] = [], page: number[] = []; let last = performance.now(), shown = 0, worst: { ms: number; why: string } = { ms: 0, why: '' }
  const parts: Record<string, number> = {}, wrap = (o: any, f: string, k: string) => { const old = o?.[f]; if (typeof old !== 'function' || old.__fps) return; const n = function (this: any, ...a: any[]) { const t = performance.now(); try { return old.apply(this, a) } finally { parts[k] = (parts[k] ?? 0) + performance.now() - t } }; (n as any).__fps = true; o[f] = n }
  wrap(e.shadows, 'update', 'shadows'); wrap(e.pipeline, 'render', 'drawing'); wrap(e.sky, 'update', 'sky'); wrap(e.light, 'update', 'light'); wrap(e.controls, 'update', 'controls'); wrap((e as any).probe, 'after', 'probe')
  const frame = e.frame; e.frame = function (dt: number) {
    for (const k in parts) parts[k] = 0; if (e.still) for (const f of ['hold', 'draw', 'prewarm']) wrap(e.still, f, 'settling')
    for (const [k, m] of e.modules) if (m.mod) wrap(m.mod, 'update', k)
    if (q && !asked) { want = names[turn % names.length]; got = false; cur = ''; if (want === 'whole') { gl.beginQuery(ext.TIME_ELAPSED_EXT, q); open = 'whole' } }
    const t = performance.now(); try { frame.call(e, dt) } finally { if (q && !asked) { end(); if (got) asked = true; else turn++ } }
    // Only what a visitor can feel: behind the loading picture shaders are built, and single frames take 200 ms.
    const now = performance.now(), ms = now - t, gap = t - last; last = t; page.push(ms); if (gap < 2000) gaps.push(gap); if (page.length > 180) page.shift(); if (gaps.length > 180) gaps.shift()
    if (start && t > start + 100 && ms > worst.ms) worst = { ms, why: Object.entries(parts).sort((a, b) => b[1] - a[1]).slice(0, 2).map(([k, v]) => `${k} ${v.toFixed(0)}`).join(', ') }
    if (q && asked && gl.getQueryParameter(q, gl.QUERY_RESULT_AVAILABLE)) { if (!gl.getParameter(ext.GPU_DISJOINT_EXT)) { const ms = gl.getQueryParameter(q, gl.QUERY_RESULT) / 1e6, p = part[want] ??= { ms, n: 0 }; p.ms += (ms - p.ms) * 0.2; p.n++; gpu = part.whole?.ms ?? 0 } asked = false; turn++ }
    if (now - shown > 500) { shown = now; draw() }
  }
  const at = (a: number[], f: number) => { const s = [...a].sort((x, y) => x - y); return s[Math.floor(f * (s.length - 1))] ?? 0 }
  function draw(): void {
    const g = at(gaps, 0.5), i = e.renderer.info, h = (performance as any).memory, a = e.pipeline.aa, s = e.renderer.domElement, c = gpu, top = Object.entries(parts).sort((x, y) => y[1] - x[1]).slice(0, 4).map(([k, v]) => `${k} ${v.toFixed(1)}`).join('  ')
    el.textContent = `${(1000 / Math.max(g, 0.1)).toFixed(0)} fps   frame ${g.toFixed(1)} ms, slowest 5% ${at(gaps, 0.95).toFixed(0)}, worst ${at(gaps, 1).toFixed(0)}
page  ${at(page, 0.5).toFixed(1)} ms   ${top}
worst page ${worst.ms.toFixed(0)} ms (${worst.why})
card  ${c ? c.toFixed(1) + ' ms' : 'no clock'}   ${e.state.quality}, step ${(e as any).quality?.rung ?? 0} of ${((e as any).quality?.constructor?.LADDER?.length ?? 8) - 1}, scene ${a.w} x ${a.h} for ${s.width} x ${s.height}
      ${Object.entries(part).filter(([k]) => k !== 'whole').sort((x, y) => y[1].ms - x[1].ms).slice(0, 9).map(([k, v]) => `${k} ${v.ms.toFixed(1)}`).join('  ')}
${i.render.calls} calls (${(e as any).hidden?.count ?? 0} hidden)  ${(i.render.triangles / 1e6).toFixed(1)}M triangles  ${i.memory.textures} textures  ${i.programs?.length} shaders
${e.assets.bytes / 1e6 | 0} MB loaded${e.assets.pending ? `, ${e.assets.pending} coming` : ''}   page memory ${h ? (h.usedJSHeapSize / 1e6 | 0) + ' MB' : '?'}
${card.replace(/^ANGLE \((.*)\)$/, '$1').slice(0, 60)}   ${innerWidth} x ${innerHeight} at ${devicePixelRatio}
${load()}${measured ? '\n\n' + measured : ''}`
    worst.ms *= 0.97
  }
}
