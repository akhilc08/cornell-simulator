// Runs guided flights shot by shot: the film at the start and the tours. Any touch of the world ends it, and the visitor goes on from there.
import type { App } from './app'
import type { Pose } from './host'
import type { Loading } from './loading'
import { h, s, show, wait, calm } from './dom'
import { track, type Shot } from './path'
import { quotes } from './words'

export class Player {
  el: HTMLElement; running = false; private veil = h('div.veil'); private ghost = document.createElement('canvas'); private title = h('div.titles.fade.off', { 'aria-hidden': 'true' }, h('p.title', null, 'Far Above'), h('p.line', null, 'Cayuga’s waters')); private bar = s('svg', { class: 'progress fade off', 'aria-hidden': 'true' }); private fill = s('line', { x1: 0, y1: 1, y2: 1, x2: 0 }); private leave: HTMLElement; private again: { shots: Shot[]; at: number; o: any } | null = null; private resume: HTMLElement; private timer = 0
  constructor(private app: App) {
    this.ghost.className = 'ghost off'; this.bar.append(this.fill); this.leave = h('p.leave.ink.fade.off'); this.resume = h('p.resume.ink.fade.off', null, h('button.word', { type: 'button', onclick: () => { const a = this.again; show(this.resume, false); if (a) void this.run(a.shots, { ...a.o, from: a.at, loading: undefined }) } }, 'Go on with the tour'))
    this.el = h('div.player', null, this.ghost, this.veil, this.title, this.bar, this.leave, this.resume); app.ink.watch('', this.leave, this.resume)
  }
  /** Resolves false when the visitor took over. */
  async run(shots: Shot[], o: { film?: boolean; name?: string; from?: number; loading?: Loading } = {}): Promise<boolean> {
    const { host } = this.app; this.running = true; show(this.resume, false); this.app.quiet(true); let ok = true, skip = o.from ?? 0, past = 0, now = 0; const total = shots.reduce((a, b) => a + b.seconds, 0), still = calm(), stop = { on: false }
    const key = (e: KeyboardEvent) => { if (/^(Shift|Control|Alt|Meta)$/.test(e.key)) return; stop.on = true; host.stop() }; addEventListener('keydown', key, true); if (!o.film) { this.leave.textContent = `${o.name}. Press any key to leave.`; show(this.leave, true); setTimeout(() => show(this.leave, false), 4500); show(this.bar as any, true) }
    for (const [i, shot] of shots.entries()) {
      if (skip >= shot.seconds) { skip -= shot.seconds; past += shot.seconds; continue } const from = skip, first = !past || !!from; skip = 0; const into = first ? 'fade' : shot.into ?? 'dissolve', at = track(shot), hr = Array.isArray(shot.hour) ? shot.hour : [shot.hour, shot.hour]
      if (into === 'fade' && !o.loading) { this.veil.style.transitionDuration = first && o.film ? '0s' : '.8s'; this.veil.style.opacity = '1'; await wait(first && o.film ? 40 : 850) } else if (into === 'dissolve') await this.grab()
      if (shot.season && shot.season !== host.season()) host.setSeason(shot.season, 0); if (shot.weather) host.setWeather(shot.weather, 0); host.setHour(hr[0] + (hr[1] - hr[0]) * from / shot.seconds, 0); if (stop.on) { ok = false; break }
      if (o.film && !i && !from) this.app.cue('toll')
      const tell = (t: number) => { now = past + t; this.fill.setAttribute('x2', `${(now / total * 100).toFixed(2)}%`); const c = shot.captions?.find(x => t >= x.t && t < x.t + x.d); this.app.caption(c ? quotes(c.text) : null); for (const q of shot.cues ?? []) if (q.t > t - .05 && q.t <= t && !cued.has(q)) { cued.add(q); this.app.cue(q.sound) } if (o.film && !i) { show(this.title, t > .2 && t < shot.seconds - 2.6); this.title.classList.toggle('full', t > 3.4) } }, cued = new Set<any>()
      let run: Promise<boolean>; if (still) { const q = at(shot.seconds * .55); run = this.hold(shot.seconds * .62, q, t => tell(t / .62 + from), stop) } else run = host.play({ duration: shot.seconds - from, sample: t => at(t + from) }, t => tell(t + from))
      await this.settled(); if (o.loading) { void o.loading.gone(3400); o.loading = undefined } this.veil.style.transitionDuration = o.film && !i ? '2.6s' : '1.1s'; this.veil.style.opacity = '0'; if (into === 'dissolve') { this.ghost.style.transition = 'opacity 1.9s linear, visibility 1.9s'; this.ghost.classList.add('off') }
      ok = await run; if (!ok || stop.on) { ok = false; break } past += shot.seconds
    }
    removeEventListener('keydown', key, true); this.veil.style.transitionDuration = '.5s'; this.veil.style.opacity = '0'; if (!this.ghost.classList.contains('off')) { this.ghost.style.transition = 'opacity .5s linear, visibility .5s'; this.ghost.classList.add('off') } show(this.title, false); show(this.bar as any, false); show(this.leave, false); this.app.caption(null); this.running = false; this.app.quiet(false)
    if (!ok && !o.film && now < total - 4) { this.again = { shots, at: now, o }; show(this.resume, true); clearTimeout(this.timer); this.timer = window.setTimeout(() => show(this.resume, false), 12000) } return ok
  }
  /** Reduced motion: one held frame per shot. */
  private hold(sec: number, q: { e: number; n: number; z: number; le: number; ln: number; lz: number; fov: number; hour?: number }, on: (t: number) => void, stop: { on: boolean }): Promise<boolean> {
    const dx = q.le - q.e, dy = q.ln - q.n; this.app.host.setPose({ e: q.e, n: q.n, z: q.z, heading: Math.atan2(dx, dy) * 180 / Math.PI, pitch: Math.atan2(q.lz - q.z, Math.hypot(dx, dy)) * 180 / Math.PI, fov: q.fov }); if (q.hour !== undefined) this.app.host.setHour(q.hour, 0)
    return new Promise(ok => { let t = 0, over = false; const end = (v: boolean) => { if (over) return; over = true; off(); this.app.host.canvas.removeEventListener('pointerdown', tap); ok(v) }, tap = () => end(false), off = this.app.host.onFrame(dt => { t += dt; on(t); if (stop.on) end(false); else if (t >= sec) end(true) }); this.app.host.canvas.addEventListener('pointerdown', tap) })
  }
  /** A few calm frames after a cut, so that nothing is seen loading. */
  private settled(): Promise<void> { return new Promise(ok => { let n = 0, all = 0; const off = this.app.host.onFrame(dt => { all++; n = dt < .06 ? n + 1 : 0; if (n >= 3 || all > 40) { off(); ok() } }); setTimeout(() => { off(); ok() }, 1500) }) }
  /** Goes somewhere: a flight, or a dissolve for visitors who asked for less motion. */
  async move(p: Partial<Pose>): Promise<boolean> { if (!calm()) return this.app.host.travel(p); await this.grab(); this.app.host.setPose(p); await this.settled(); this.ghost.style.transition = 'opacity .7s linear, visibility .7s'; this.ghost.classList.add('off'); return true }
  /** Holds the picture on screen still while something is done behind it. Call the result to let go. */
  async freeze(): Promise<() => void> { await this.grab(); return () => { this.ghost.style.transition = 'opacity .25s linear, visibility .25s'; this.ghost.classList.add('off') } }
  /** Keeps the last frame on top, to dissolve from. */
  private grab(): Promise<void> { return new Promise(ok => { const done = () => { off(); clearTimeout(t); ok() }, t = setTimeout(done, 400), off = this.app.host.onFrame(() => { const c = this.app.host.canvas, g = this.ghost; g.width = c.width; g.height = c.height; g.getContext('2d')!.drawImage(c, 0, 0); g.style.transition = 'none'; g.classList.remove('off'); void g.offsetWidth; done() }) }) }
}
