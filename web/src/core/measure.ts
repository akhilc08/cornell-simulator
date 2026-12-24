// ?measure=1: what each setting and each pass really costs on this machine. Timers of the card are no use on Apple chips: passes overlap there, and every small one shows the same 8 ms.
// So whole frames are drawn many times in a row, then the page waits once for the card, and the time is divided. What is slower, page or card, decides the number; the page's own share stands beside it.
import type { Engine } from './engine'

/** Longest frame, in ms, that a setting may take to be chosen. */
const ROOM = 13.5

export async function measure(e: Engine, say: (t: string) => void): Promise<string> {
  const E = e as any, frame = (dt: number) => Object.getPrototypeOf(e).frame.call(e, dt) /* past every wrapper: timers around passes would cut them apart */, r = e.renderer, gl = r.getContext() as WebGL2RenderingContext, q = E.quality, aa = E.pipeline.aa, px = new Uint8Array(4), old = { adaptive: q.adaptive, out: q.output, scale: aa.scale, contact: E.pipeline.contact.strength }
  const wait = () => { r.setRenderTarget(null); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px) }, pause = (ms = 60) => new Promise(z => setTimeout(z, ms)), out: string[] = []; let t00 = performance.now(), picked = 0, front = false
  const size = (o: number, s: number) => { q.output = o; aa.setScale(s); E.resize() }
  const cost = async (n = 24): Promise<[number, number]> => { const a: number[] = []; let page = 0; for (let i = 0; i < 8; i++) frame(1 / 60); wait(); for (let k = 0; k < 3; k++) { await pause(20); const t = performance.now(); let own = 0; for (let i = 0; i < n; i++) { const u = performance.now(); frame(1 / 60); own += performance.now() - u } wait(); a.push((performance.now() - t) / n); page = own / n } return [a.sort((x, y) => x - y)[1], page] }
  const label = document.createElement('div'); label.style.cssText = 'position:fixed;left:50%;top:38%;transform:translate(-50%,-50%);padding:14px 22px;border-radius:10px;background:#000a;color:#fff;font:500 18px/1.4 system-ui,sans-serif;z-index:99999;text-align:center;pointer-events:none'; document.body.appendChild(label)
  let done = 0; const steps = 25, tell = (t = '') => { const gone = (performance.now() - t00) / 1000, left = done ? Math.max(1, Math.round(gone / done * (steps - done))) : 60; label.textContent = `measuring, please stand still: about ${left} s`; say(`measuring: ${t}`) }
  // Only once everything is here: on 23 December the table of sizes was taken while half the world was still being unpacked, and the same setting read 23.1 ms there and 16.9 ms a minute later.
  { const t0 = performance.now(); let calm = t0; while (performance.now() - calm < 6000 && performance.now() - t0 < 150000) { if (e.assets.pending > 0 || E.warming > 0) calm = performance.now(); label.textContent = 'waiting until everything has loaded'; await pause(250) } }
  t00 = performance.now()
  tell('start'); q.adaptive = false; E.paused = true; await pause(400)
  const quad = (window as any).__quad as { leavesFirst?(on: boolean): boolean } | undefined, both = !!quad?.leavesFirst?.(false)      // the table is about the page as everybody has it
  try {
    // The chip clocks up under load: go on until three readings in a row agree.
    size(1.5, .5); { const w: number[] = []; tell('warming up'); for (let i = 0; i < 14; i++) { w.push((await cost(16))[0]); const l = w.slice(-3); if (l.length === 3 && Math.max(...l) / Math.min(...l) < 1.03) break } out.push(`warm after ${w.length} readings: ${w.map(x => x.toFixed(1)).join(' ')} ms`) }
    const line = (n: string, c: [number, number], base?: number) => out.push(`${n.padEnd(34)} ${c[0].toFixed(1)} ms${base === undefined ? `   page ${c[1].toFixed(1)}   scene ${aa.w} x ${aa.h}` : `   ${base - c[0] >= 0 ? 'saves' : 'costs'} ${Math.abs(base - c[0]).toFixed(1)}`}`)
    const sizes: [string, number, number][] = [['picture 1, scene 0.7 (before)', 1, .7], ['picture 1.25, scene 0.7', 1.25, .7], ['picture 1.5, scene 0.5 (sharp=1)', 1.5, .5], ['picture 1.5, scene 0.6', 1.5, .6], ['picture 1.5, scene 0.67 (sharp=2)', 1.5, .67], ['picture 2, scene 0.4', 2, .4], ['picture 2, scene 0.5', 2, .5]]
    // There and back again, and the same setting between all of them: what drifts shows, and does not favour the last ones.
    const all: [number, number, number][] = [], got = sizes.map(() => [] as [number, number][]), ref: number[] = [], one = async () => { size(1.5, .5); ref.push((await cost(12))[0]) }
    await one(); for (const back of [false, true]) for (let k = 0; k < sizes.length; k++) { const i = back ? sizes.length - 1 - k : k, [n, o, s] = sizes[i]; tell(n); await pause(); size(o, s); got[i].push(await cost()); await one(); done += .5 }
    sizes.forEach(([n, o, s], i) => { const [a, b] = got[i], m = (a[0] + b[0]) / 2; size(o, s); out.push(`${n.padEnd(34)} ${m.toFixed(1)} ms   (${a[0].toFixed(1)} and ${b[0].toFixed(1)})   page ${((a[1] + b[1]) / 2).toFixed(1)}   scene ${aa.w} x ${aa.h}`); all.push([o, s, m]) })
    out.push(`the same setting between them: ${ref.map(x => x.toFixed(1)).join(' ')} ms${Math.max(...ref) / Math.min(...ref) > 1.12 ? '   it drifts by more than a tenth: do not choose a step from this' : ''}`)
    size(1.5, .5); await cost(6); tell('the parts'); await pause(); const [b] = await cost(); out.push(`from here on: picture 1.5, scene 0.5 = ${b.toFixed(1)} ms, and without`)
    const P = E.pipeline, none = () => {}, swap = async (n: string, o: any, k: string, v: any, base = b) => { const was = o[k], own = Object.prototype.hasOwnProperty.call(o, k); o[k] = v; try { tell(n); await pause(); line('  ' + n, await cost(), base); done++ } finally { if (own) o[k] = was; else delete o[k] } }
    await swap('contact shade', P.contact, 'strength', 0); await swap('glow', P.bloom, 'render', none); await swap('shadow maps redrawn', e.shadows, 'update', none)
    const hide = async (n: string, test: (s: string) => boolean) => { const L = e.scene.children.filter(o => o.visible && test(o.name)), V = L.map(o => o.layers.mask), all: [any, number][] = []; for (const o of L) o.traverse(m => { all.push([m, m.layers.mask]); m.layers.mask = 0 }); void V; try { tell(n); await pause(); line('  ' + n, await cost(), b); done++ } finally { for (const [m, k] of all) m.layers.mask = k } }
    await hide('grass', s => /^grass/.test(s)); await hide('trees', s => /tree|forest|quad/i.test(s)); await hide('landmarks', s => /^heroes/.test(s)); await hide('ground', s => /terrain|ground/i.test(s))
    // Leaves: all layers of a crown shaded, or only the one in front after a pass for depth. Back and forth, so that a chip that gets warm does not favour one of them.
    if (both) {
      const off: number[] = [], on: number[] = [], mid = (a: number[]) => [...a].sort((x, y) => x - y)[a.length >> 1]
      for (let i = 0; i < 6; i++) { const w = i % 4 === 1 || i % 4 === 2; tell('leaves'); quad!.leavesFirst!(w); await pause(); (w ? on : off).push((await cost())[0]) } done += 5
      const gain = mid(off) - mid(on), take = gain > .5 && Math.min(...off) > mid(on); quad!.leavesFirst!(take); front = take
      out.push(`leaves: every layer shaded ${off.map(x => x.toFixed(1)).join(' ')}, front layer only ${on.map(x => x.toFixed(1)).join(' ')} ms: ${take ? 'front layer only, remembered' : 'stays as it was'}`)
      try { if (take) localStorage.setItem('far-above leaves', 'first'); else localStorage.removeItem('far-above leaves') } catch { /* then only for this visit */ }
      quad!.leavesFirst!(false)
    }
    // The same again with a scene so small that hardly a pixel is shaded: what is left is triangles, shadow maps and passes. The difference to the table above is the shading, overdraw included.
    size(1.5, .06); await cost(6); tell('triangles'); await pause(); const [tiny] = await cost(); out.push(`scene almost without pixels = ${tiny.toFixed(1)} ms, and without`)
    const small = async (n: string, test: (s: string) => boolean) => { const all: [any, number][] = []; for (const o of e.scene.children) if (o.visible && test(o.name)) o.traverse(m => { all.push([m, m.layers.mask]); m.layers.mask = 0 }); try { tell(n); await pause(); line('  ' + n, await cost(), tiny); done++ } finally { for (const [m, k] of all) m.layers.mask = k } }
    // Two savings of 23 December against the way it was before, in turns: only an Apple chip can say what they bring.
    const turns = async (n: string, test: (s: string) => boolean) => {
      const M = new Set<any>(), was = new Map<any, any>(); for (const o of e.scene.children) if (test(o.name)) o.traverse((m: any) => { for (const k of [m.material, m.customDepthMaterial].flat()) if (k) M.add(k) }); for (const m of M) was.set(m, m.defines)
      const way = async (old: boolean) => { for (const m of M) { m.defines = old ? { ...(was.get(m) ?? {}), OLD_WAY: 1 } : was.get(m); m.needsUpdate = true } frame(1 / 60); wait(); await pause(1500) }, a: number[] = [], b_: number[] = []
      try { for (let i = 0; i < 6; i++) { const old = i % 4 === 0 || i % 4 === 3; tell(n); await way(old); (old ? a : b_).push((await cost())[0]) } } finally { await way(false) }
      const mid = (l: number[]) => [...l].sort((x, y) => x - y)[l.length >> 1]; out.push(`  ${n.padEnd(32)} old ${a.map(x => x.toFixed(1)).join(' ')}, new ${b_.map(x => x.toFixed(1)).join(' ')} ms   saves ${(mid(a) - mid(b_)).toFixed(1)}`) }
    await turns('lawn: noise from a picture', s => /^grass/.test(s)); await turns('trees: less handed on', s => /quad/i.test(s))
    await small('grass', s => /^grass/.test(s)); await small('trees', s => /tree|forest|quad/i.test(s)); await small('other buildings', s => s === 'buildings'); await small('landmarks', s => /^heroes/.test(s)); await swap('shadow maps redrawn', e.shadows, 'update', none, tiny); await small('everything', () => true)
    size(1.5, .5)
    // The biggest scene for the picture of 1.5 that leaves room: 60 a second are 16.7 ms, and a warm laptop is slower than a cool one.
    const steady = Math.max(...ref) / Math.min(...ref) <= 1.12, best = all.filter(x => steady && x[0] === 1.5 && x[2] < ROOM).sort((x, y) => y[1] - x[1])[0], info = gl.getExtension('WEBGL_debug_renderer_info'), card = String(gl.getParameter(info ? info.UNMASKED_RENDERER_WEBGL : gl.RENDERER))
    if (best) { q.know(best[1]); try { localStorage.setItem('far-above sharp', JSON.stringify({ card, scale: best[1], ms: +best[2].toFixed(1) })) } catch { /* then only for this visit */ } picked = best[1]; out.push(`chosen and remembered: scene ${best[1]} (${best[2].toFixed(1)} ms, limit ${ROOM})`) } else out.push(`none of them stays under ${ROOM} ms: the page keeps finding its own step`)
  } finally { if (both) quad!.leavesFirst!(front); P0(E, old); if (picked) q.settle4(); label.textContent = 'done. Click the numbers on the left to copy them'; setTimeout(() => label.remove(), 6000); await pause(50) }
  return `measured in ${((performance.now() - t00) / 1000).toFixed(0)} s, walking stopped, whole frames, card and page together\n` + out.join('\n')
}
function P0(E: any, o: { adaptive: boolean; out: number; scale: number; contact: number }): void { E.quality.output = o.out; E.pipeline.aa.setScale(o.scale); E.resize(); E.quality.adaptive = o.adaptive; E.quality.fresh(); E.paused = false }
