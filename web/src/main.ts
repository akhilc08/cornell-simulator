// Order matters: the interface paints its loading picture first, then three.js and the engine are fetched, then the world.
// Every step may fail on its own without taking the rest along.
const q = new URLSearchParams(location.search), el = (id: string) => document.getElementById(id)!
if (q.has('fps') || q.has('measure')) performance.setResourceTimingBufferSize(6000)     // the readout tells how much came over the line; the browser keeps only 250 files otherwise
const fatal = (m: string) => { const e = el('fatal'); e.textContent = m; e.style.display = 'grid' }
const paint = () => new Promise<void>(r => { const t = setTimeout(r, 120); requestAnimationFrame(() => requestAnimationFrame(() => { clearTimeout(t); r() })) })

async function main(): Promise<void> {
  const bare = q.get('ui') === '0', ui = bare ? null : await import('./ui').then(m => m.boot(el('ui'))).catch(e => { console.error('[ui]', e); return null })
  if (ui) await paint()
  const fail = (e: any, m: string) => { console.error(e); (window as any).__faError = String(e?.stack ?? e); ui ? ui.fail(m) : fatal(m) }
  let engine: import('./core/engine').Engine
  try { engine = new (await import('./core/engine')).Engine(el('app')) } catch (e: any) { return fail(e, 'This place needs WebGL 2, and the browser would not give it. ' + (e?.message ?? '')) }
  if (ui) { const { home, groundFov } = await import('./core/home'); engine.home = home(); engine.controls.groundFov = groundFov(); engine.controls.setThird(q.get('person') !== 'first'); engine.controls.input.setEnabled(false); addEventListener('resize', () => { const c = engine.controls, f = groundFov(); if (f !== c.groundFov) { c.groundFov = f; if (c.mode === 'walk') c.setFov(f) } }) }
  const files = import.meta.glob('./world/*.ts'), only = q.get('only')?.split(',').filter(Boolean), skip = q.get('skip')?.split(',') ?? []
  ui?.expect(Object.keys(files).map(p => p.replace(/^.*\//, '').replace(/\.ts$/, '')).filter(n => (!only || only.includes(n)) && !skip.includes(n)))
  { // The browser can take the graphics card away (sleep, a driver that starts anew, too many pages). Nothing on the card survives that, so begin again: at once if somebody is looking, otherwise when they come back.
    // Twice within a minute means that a third time will not help either.
    let gone = false; const again = () => { if (!gone || document.hidden) return; const k = 'far-above lost', t = Date.now(); let last = 0; try { last = +(sessionStorage.getItem(k) ?? 0); sessionStorage.setItem(k, String(t)) } catch { return } if (t - last > 60000) location.reload() }
    engine.renderer.domElement.addEventListener('webglcontextlost', () => { gone = true; setTimeout(again, 500) }); document.addEventListener('visibilitychange', again)
  }
  engine.quiet = !!ui; engine.onPart = (id, f) => ui?.progress(id, f); if (typeof (engine as any).loading === 'function') ui?.follow(() => (engine as any).loading())
  const ready = engine.start(files), bind = <K extends keyof typeof engine>(k: K) => (engine[k] as any).bind(engine)
  const fa: any = {
    engine, ctx: engine.ctx, isReady: false, ready, host: null,
    setView: bind('setView'), setHour: bind('setHour'), setSeason: bind('setSeason'), setSnow: bind('setSnow'), setWeather: bind('setWeather'), setQuality: bind('setQuality'), setMode: bind('setMode'),
    settle: bind('settle'), stats: bind('stats'), capture: bind('capture'), measure: bind('measure'),
  }
  ;(window as any).__fa = fa
  try {
    const host = fa.host = (await import('./core/api')).createHost(engine); await ready; fa.isReady = true
    if (q.has('fps') || q.has('measure')) void import('./core/readout').then(m => m.readout(engine))
    if (ui) {
      if (!q.has('view')) engine.setView(engine.home)                                    // again: now the feet stand on the real ground
      engine.quiet = false; await engine.calm(); ui.ready(host)
    }
  } catch (e: any) { fail(e, String(e?.message ?? e)) }
}
void main()
