// What is on the picture: three toggles (time, climate, scooter), a mute button, and a hint until the first steps. Map, search, labels, flying and the stills camera (extras.ts) are kept but linked from nowhere: only ?ui=map and the like open them.
import type { Host } from './host'
import type { Extras } from './extras'
import type { Place } from './places'
import { h, s, show, say, touch } from './dom'
import { CLIMATES, START, TIMES, apply } from './choices'

export type Panel = 'card' | 'search' | 'map' | 'stills' | 'menu' | 'about'

export async function open(root: HTMLElement, host: Host, q: URLSearchParams): Promise<App> {
  const app = new App(root, host), want = q.get('ui') ?? ''; (window as any).__ui = app; if (want && want !== '1') await app.state(want)
  await Promise.race([app.hear(), new Promise(r => setTimeout(r, 1500))]); return app      /* a slow line must not hold the start */
}

class Toggle {
  private word = h('b'); el: HTMLButtonElement
  constructor(private label: string, key: string, private names: readonly string[], public at: number, on: (i: number) => void) {
    this.el = h<HTMLButtonElement>('button.toggle', { type: 'button', onclick: (e: MouseEvent) => { this.next(); if (e.detail) this.el.blur() } }, h('span', null, label), this.word, touch() ? null : h('kbd', { 'aria-hidden': 'true' }, key)); this.on = on; this.tell()
  }
  private on: (i: number) => void
  next(): void { this.at = (this.at + 1) % this.names.length; this.tell(); this.on(this.at) }
  /** The world decided: shows what is, without asking for anything. */
  set(i: number): void { if (i !== this.at) { this.at = i; this.tell() } }
  private tell(): void { const n = this.names[this.at]; say(this.word, n); this.el.setAttribute('aria-label', `${this.label}: ${n}. Press to change`) }
}

export class App {
  panel: Panel | null = null; soundOn = true; sound: any = null; x: Extras | null = null
  time: Toggle; climate: Toggle; scooter: Toggle
  /** Metres gone since the start, whether the scooter was ever used, and whether the reminder of it was given. */
  private gone = 0; private rode = false; private told = false; private was: { e: number; n: number } | null = null
  private mute: HTMLButtonElement; private corner: HTMLElement; private hintEl = h('p.hint', { role: 'status' }); private hintTimer = 0; private first = true; private getting: Promise<Extras> | null = null; private stuck = false; private acts: HTMLElement | null = null
  /** How many real people are on the quad, once there is more than one. */
  private here = h('span.here.off'); private met = false; private waves: HTMLElement | null = null; private peers = 1
  private stick = s('svg', { class: 'stick off', 'aria-hidden': 'true' }, s('circle', { r: 46 }), s('circle', { r: 15, class: 'thumb' }))

  constructor(readonly root: HTMLElement, readonly host: Host) {
    const go = () => apply(host, this.time.at, this.climate.at); this.time = new Toggle('Time', 'T', TIMES, START.time, () => { go(); this.bellIn = 3.4 }); this.climate = new Toggle('Climate', 'C', CLIMATES.map(c => c.name), START.climate, go); this.scooter = new Toggle('Scooter', 'E', ['Off', 'On'], 0, () => host.scooter?.())
    this.mute = h<HTMLButtonElement>('button.mute', { type: 'button', onclick: (e: MouseEvent) => { this.setSound(!this.soundOn); if (e.detail) this.mute.blur() } }, s('svg', { viewBox: '0 0 24 24', 'aria-hidden': 'true' }, s('path', { class: 'horn', d: 'M4 9.5v5h3.4L12 18.4V5.6L7.4 9.5Z' }), s('path', { class: 'waves', d: 'M15 9.2a4 4 0 0 1 0 5.6M17.6 6.8a7.4 7.4 0 0 1 0 10.4' }), s('path', { class: 'cross', d: 'm15.4 9.4 5.2 5.2m0-5.2-5.2 5.2' })))
    this.corner = h('div.corner', null, this.here, h('a.credits', { href: '/credits.html', target: '_blank', rel: 'noopener', onclick: (e: MouseEvent) => (e.currentTarget as HTMLElement).blur() }, 'Credits'), this.mute, this.time.el, this.climate.el, this.scooter.el); root.append(this.stick, this.hintEl, this.corner); this.setSound(true, false)
    this.hintEl.textContent = touch() ? 'Left thumb walks, right thumb looks' : 'WASD to walk, Space to jump, E for the scooter, drag or click to look'
    if (touch()) { this.acts = h('div.acts', null, h('button', { type: 'button', 'aria-label': 'Jump', onpointerdown: (e: Event) => { e.preventDefault(); host.jump?.() } }, 'Jump'), this.waves = h('button.off', { type: 'button', 'aria-label': 'Wave', onpointerdown: (e: Event) => { e.preventDefault(); this.wave() } }, 'Wave')); root.append(this.acts) }
    addEventListener('keydown', this.key); host.onFrame(dt => this.frame(dt))
    // Browsers keep a page silent until it is touched, and so do we.
    const wake = () => { removeEventListener('keydown', wake); removeEventListener('pointerup', wake); if (this.soundOn) void this.wakeSound() }; addEventListener('keydown', wake); addEventListener('pointerup', wake)
  }

  /** Seconds to the next strokes from the tower: soon after the time of day was changed, and the full hour now and then. */
  private bellIn = 0; private hourIn = 210; private tuned = false
  private bells(dt: number): void {
    if (!this.sound?.awake) return; if (!this.tuned) { this.tuned = true; setTimeout(() => this.sound?.tune?.(), 6000) }
    if (this.bellIn > 0 && (this.bellIn -= dt) <= 0) { this.sound.tower?.(this.host.hour(), false); this.hourIn = Math.max(this.hourIn, 60) }
    if ((this.hourIn -= dt) <= 0) { this.hourIn = 480; this.sound.tower?.(this.host.hour(), true) }
  }
  private frame(dt: number): void {
    this.bells(dt)
    this.sound?.update?.(dt); this.x?.frame()
    const p = this.host.feet?.() ?? this.host.pose(), w = this.was, on = !!this.host.riding?.(), d = w ? Math.hypot(p.e - w.e, p.n - w.n) : 0; this.was = { e: p.e, n: p.n }; if (d < 2) this.gone += d       // more in one frame is a jump to another place
    this.scooter.set(on ? 1 : 0); if (on) this.rode = true
    if (this.first && this.gone > 5) { this.first = false; show(this.hintEl, false) }
    if (!this.told && this.gone > 30 && !this.panel) { this.told = true; if (!this.rode && this.host.mode() === 'walk') this.hint(touch() ? 'Tap Scooter to ride' : 'Press E for the scooter', 4.5) }
    const c = this.host.company?.(), n = c?.count ?? 0; if (n !== this.peers) { this.peers = n; if (n > 1) say(this.here, `${n} people here`); show(this.here, n > 1); if (this.waves) show(this.waves, n > 1) }
    if (c && !this.met && !this.first && c.near < 14 && !this.panel && this.hintEl.classList.contains('off')) { this.met = true; this.hint(touch() ? 'White headphones: a real person. Tap Wave to greet' : 'White headphones: a real person. Press F to wave', 6) }
    const t = this.host.stick?.() ?? null; if (!t) { if (this.stuck) { this.stuck = false; this.stick.classList.add('off') } return } if (!this.stuck) { this.stuck = true; this.stick.classList.remove('off') }
    const [o, i] = this.stick.children, dx = t.tx - t.x, dy = t.ty - t.y, k = Math.min(1, 46 / Math.max(1, Math.hypot(dx, dy))); o.setAttribute('cx', String(t.x)); o.setAttribute('cy', String(t.y)); i.setAttribute('cx', String(t.x + dx * k)); i.setAttribute('cy', String(t.y + dy * k))
  }

  private wave(): void { this.met = true; this.host.wave?.() }
  /** A short word at the bottom of the picture. */
  hint(t: string, sec = 1.8): void { this.first = false; clearTimeout(this.hintTimer); say(this.hintEl, t); show(this.hintEl, true); this.hintTimer = window.setTimeout(() => show(this.hintEl, false), sec * 1000) }
  /** For the camera with its frame and rings: everything makes room. */
  quiet(on: boolean): void { show(this.corner, !on); if (this.acts) show(this.acts, !on); if (on) { this.first = false; show(this.hintEl, false) } }

  // ---- what is fetched on demand
  private extras(): Promise<Extras> { return this.getting ??= import('./extras').then(m => m.make(this)).then(x => this.x = x) }
  flip(p: Panel): Promise<void> | void { return this.panel === p ? this.close() : this.openPanel(p) }
  async openPanel(p: Panel, a?: any, b?: any): Promise<void> {
    this.close(false); if (document.pointerLockElement) document.exitPointerLock(); this.host.setLock?.(false); this.panel = p
    const x = await this.extras().catch(e => { console.error('[ui]', e); return null }); if (!x || this.panel !== p) return; this.root.dataset.paper = this.time.at === 3 ? 'night' : 'day'; x.open(p, a, b)
  }
  close(focus = true): void {
    const was = this.panel; if (!was) return; this.panel = null; const inside = this.root.contains(document.activeElement); this.x?.close(was); this.host.setInput(true); this.host.setLock?.(true); if (focus && inside) (document.activeElement as HTMLElement).blur()
  }
  /** Goes to a place and stands there. */
  async go(p: Place): Promise<void> { this.close(false); await (await this.extras()).go(p) }
  /** What the visitor is looking at, by name. */
  async look(): Promise<void> { const x = await this.extras(), f = x.ahead(); f ? void this.openPanel('card', f.p, f.hit) : this.hint('Nothing with a name here') }
  fly(): void { this.close(false); this.host.setMode(this.host.mode() === 'walk' ? 'fly' : 'walk') }

  // ---- sound
  setSound(on: boolean, play = true): void { this.soundOn = on; this.mute.classList.toggle('off-air', !on); this.mute.setAttribute('aria-label', on ? 'Mute' : 'Sound on'); this.mute.title = on ? 'Mute (N)' : 'Sound on (N)'; if (on && play) void this.wakeSound(); this.sound?.setOn?.(on) }
  /** Fetches the sound and builds it, silent. Behind the loading picture, so that the first step does not wait for it. */
  async hear(): Promise<void> { try { await this.voice(); this.sound.prepare?.() } catch (e) { console.warn('[ui] sound', e) } }
  private async voice(): Promise<void> { if (this.sound) return; const m: any = await import('../audio/index'); if (this.sound) return; this.sound = Object.assign(new m.Sound(), { clock: false }); this.sound.attach?.(this.host) }
  private async wakeSound(): Promise<void> { try { await this.voice(); await this.sound.wake?.(); this.sound.setOn?.(this.soundOn) } catch (e) { console.warn('[ui] sound', e) } }

  // ---- keys. Moving about belongs to core/controls; the rest is here.
  private key = (e: KeyboardEvent): void => {
    if (e.metaKey || e.ctrlKey || e.altKey || (e.target as HTMLElement).matches?.('input')) return; const k = e.key.length > 1 ? e.key : /^[a-z]$/i.test(e.key) || !e.code.startsWith('Key') ? e.key.toLowerCase() : e.code.slice(3).toLowerCase(), stop = () => { e.preventDefault(); e.stopPropagation() }
    if (this.panel === 'stills' && this.x?.stills.key(e)) return stop(); if (k === 'Escape') { if (this.panel) { this.close(); stop() } return } if (e.repeat) return
    const act: Record<string, () => void> = { t: () => this.time.next(), c: () => this.climate.next(), n: () => this.setSound(!this.soundOn), f: () => this.wave(), v: () => this.host.setThird?.(!this.host.third?.()) }
    if (act[k]) { act[k](); stop() }
  }

  /** Opens one state by name, for pictures: menu, map, search:sage, card:sage-chapel, stills, about. */
  async state(want: string): Promise<void> { const [a, b] = want.split(':'); if (a === 'card') { const x = await this.extras(), p = x.places.get(b) ?? x.places.search(b ?? 'mcgraw tower')[0]; if (p) await this.openPanel('card', p) } else if (['menu', 'map', 'search', 'stills', 'about'].includes(a)) await this.openPanel(a as Panel, b) }
}
