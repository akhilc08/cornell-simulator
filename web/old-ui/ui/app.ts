// The visitor's whole interface: what is on screen, what is open, and which key does what.
import type { Host } from './host'
import type { Loading } from './loading'
import { h, s, show, say, touch } from './dom'
import { PlaceBook, lookAt, type Place } from './places'
import { SEASONS, WEATHERS } from './words'
import { Ink } from './ink'
import { Hud } from './hud'
import { Sheet } from './sheet'
import { Card } from './card'
import { Slip } from './slips'
import { Stills } from './stills'
import { Player } from './player'
import { Whereabouts } from './where'
import { FILM } from './film'
import type { Tour } from './path'

export type Panel = 'card' | 'search' | 'tours' | 'map' | 'stills' | 'chimes' | 'keys' | 'about' | 'more'

export async function open(root: HTMLElement, host: Host, loading: Loading, q: URLSearchParams): Promise<App> {
  const app = new App(root, host), want = q.get('ui') ?? '', shot = q.has('shot'); (window as any).__ui = app; await app.places.load()
  if (want.startsWith('loading')) return app
  if (want.startsWith('film')) { void loading.gone(0); void app.arrive(+(want.split(':')[1] ?? 0)); return app }
  if (shot || want) { void loading.gone(0); app.begin(false); app.pinned = shot; if (want && want !== '1') app.state(want); return app }
  await loading.invite(); app.soundOn = !loading.quiet; if (app.soundOn) void app.wakeSound(); await app.arrive(0, loading); return app
}

export class App {
  places = new PlaceBook(); where = new Whereabouts(this.places); ink: Ink; hud: Hud; sheet: Sheet; card: Card; slip: Slip; stills: Stills; player: Player; chimes: any = null; tours: Tour[] = []; panel: Panel | null = null
  sound: any = null; soundOn = true
  /** The day passes by itself: about an hour in seven seconds. */ running = false
  /** The interface has stepped back. */ hushed = false
  /** Never step back (pictures). */ pinned = false
  /** On the way to a chosen place. */ travelling = false
  private live = false; private hintEl = h('p.hint.ink.fade.off', { role: 'status' }, h('span')); private captionEl = h('p.caption.ink.fade.off', { 'aria-live': 'polite' }, h('span')); private tagEl = h('p.tag.ink.fade.off', { 'aria-hidden': 'true' }); private hintTimer = 0; private rest = 0
  constructor(readonly root: HTMLElement, readonly host: Host) {
    this.ink = new Ink(this); this.hud = new Hud(this); this.sheet = new Sheet(this); this.card = new Card(this); this.slip = new Slip(this); this.stills = new Stills(this); this.player = new Player(this)
    root.append(this.stick, this.card.tie, this.captionEl, this.hintEl, this.tagEl, this.card.el, this.slip.el, this.sheet.el, this.stills.el, this.player.el); this.ink.watchLines(this.captionEl, this.hintEl); this.ink.watch('', this.tagEl)
    const chimes = Object.values(import.meta.glob('./chimes.ts'))[0]; if (chimes) chimes().then((m: any) => { this.chimes = new m.Chimes(this); root.append(this.chimes.el); this.hud.nav.chimes.hidden = false }).catch(e => console.warn('[ui] chimes', e))
    fetch('/data/tours.json').then(r => r.ok ? r.json() : null).then(d => { this.tours = d?.tours ?? [] }).catch(() => {})
    const c = host.canvas; addEventListener('keydown', this.key); c.addEventListener('pointerdown', () => { clearTimeout(this.rest); this.tag(null) }); c.addEventListener('pointerleave', () => { clearTimeout(this.rest); this.tag(null) })
    c.addEventListener('pointermove', e => { if (e.pointerType !== 'mouse') return; clearTimeout(this.rest); this.tag(null); if (!e.buttons && !document.pointerLockElement) this.rest = window.setTimeout(() => this.point(e.clientX, e.clientY), 130) })
    if (host.ctx) (host.ctx.on as any)('tap', (t: { x: number; y: number; button: number; double: boolean }) => { if (!t.button && !t.double) this.tap(t.x, t.y) }); else c.addEventListener('click', e => this.tap(e.clientX, e.clientY))
    host.onFrame(dt => this.frame(dt))
  }
  private frame(dt: number): void { this.sound?.update?.(dt); if (this.running) this.host.setHour((this.host.hour() + dt / 7) % 24, 0); this.hud.frame(dt); this.sheet.frame(); this.card.frame(); this.thumb() }
  /** The thumb stick, where a thumb has come down to walk. */
  private stick = s('svg', { class: 'stick off', 'aria-hidden': 'true' }, s('circle', { r: 46 }), s('circle', { r: 15, class: 'thumb' }))
  private thumb(): void { const t = this.host.stick?.() ?? null; this.stick.classList.toggle('off', !t); if (!t) return; const [o, i] = this.stick.children, dx = t.tx - t.x, dy = t.ty - t.y, k = Math.min(1, 46 / Math.max(1, Math.hypot(dx, dy))); o.setAttribute('cx', String(t.x)); o.setAttribute('cy', String(t.y)); i.setAttribute('cx', String(t.x + dx * k)); i.setAttribute('cy', String(t.y + dy * k)) }
  /** A control is being dragged: the world must not move with it. */
  busy(on: boolean): void { this.host.setInput(!on) }

  // ---- arriving
  begin(first = true): void {
    this.live = true; this.root.classList.add('live'); this.hud.on = true; const learn = () => void this.sheet.start().then(c => this.where.learn(c)).catch(e => console.warn('[ui] map', e)); first ? setTimeout(learn, 900) : learn()
    if (first) this.hint(touch() ? 'One finger turns, two fingers move. Touch a building for its story.' : this.host.mode() === 'walk' ? 'Drag to look about, W A S D to walk. Click a building for its story.' : 'Drag to turn, scroll to come closer. Click a building for its story.', 8)
  }
  async arrive(at = 0, loading?: Loading): Promise<void> { this.quiet(true); await this.player.run(FILM, { film: true, from: at, loading }); this.begin(!!loading || at > 0); this.quiet(false) }
  /** Everything off the picture, for films and stills. */
  quiet(on: boolean): void { this.hud.on = !on && this.live; if (on) this.hint(null); this.tag(null) }

  // ---- words on the picture
  hint(t: string | null, sec = 5): void { clearTimeout(this.hintTimer); if (t) { say(this.hintEl.firstElementChild!, t); show(this.hintEl, true); this.hintTimer = window.setTimeout(() => show(this.hintEl, false), sec * 1000) } else show(this.hintEl, false) }
  caption(t: string | null): void { if (t) say(this.captionEl.firstElementChild!, t); show(this.captionEl, !!t) }
  private tag(p: Place | null, x = 0, y = 0): void { if (p) { say(this.tagEl, p.name); this.tagEl.style.transform = `translate(${Math.min(x + 16, innerWidth - 230)}px, ${y + 18}px)` } show(this.tagEl, !!p); this.host.canvas.style.cursor = p ? 'pointer' : '' }

  // ---- what is under the pointer
  private find(x: number, y: number): { p: Place; hit: { e: number; n: number; z: number } } | null { const hit = this.host.pick(x, y); if (!hit) return null; const p = this.places.of(hit) ?? this.where.at(hit.e, hit.n); return p ? { p, hit } : null }
  private point(x: number, y: number): void { if (!this.live || this.player.running || this.panel === 'stills' || this.panel === 'map') return; const f = this.find(x, y); if (f && f.p !== this.card.place) this.tag(f.p, x, y) }
  private tap(x: number, y: number): void { if (!this.live || this.player.running || this.panel === 'stills' || this.panel === 'chimes') return; const f = this.find(x, y); if (f) this.openPanel('card', f.p, f.hit); else if (this.panel) this.close(false) }

  // ---- panels, one at a time
  toggle(p: Panel): void { this.panel === p ? this.close() : this.openPanel(p) }
  openPanel(p: Panel, a?: any, b?: any): void {
    if (p === 'chimes' && !this.chimes) return; this.close(false); this.panel = p; this.hud.nav[p]?.setAttribute('aria-expanded', 'true'); this.tag(null); this.hint(null)
    if (p === 'card') this.card.open(a, b); else if (p === 'map') this.sheet.open(a === 'big' || undefined); else if (p === 'stills') this.stills.open(); else if (p === 'chimes') this.chimes.open(); else this.slip[p](a)
  }
  close(focus = true): void {
    const was = this.panel; if (!was) return; this.panel = null; for (const b of Object.values(this.hud.nav)) if (b.hasAttribute('aria-expanded')) b.setAttribute('aria-expanded', 'false'); const inside = !!document.activeElement?.closest('.paper, .stills')
    if (was === 'map') { this.sheet.close(); this.hud.on = this.live && !this.player.running } else if (was === 'stills') this.stills.close(); else if (was === 'chimes') this.chimes?.close(); else if (was === 'card') this.card.close(); else this.slip.close(); this.host.setInput(true); if (focus && inside) (this.hud.nav[was] ?? this.host.canvas as any).focus?.({ preventScroll: true })
  }
  async go(p: Place): Promise<void> { this.close(false); this.travelling = true; const v = lookAt(p, this.host), dx = v.l[0] - v.p[0], dy = v.l[1] - v.p[1], ok = await this.player.move({ e: v.p[0], n: v.p[1], z: v.p[2], heading: (Math.atan2(dx, dy) * 180 / Math.PI + 360) % 360, pitch: Math.atan2(v.l[2] - v.p[2], Math.hypot(dx, dy)) * 180 / Math.PI, fov: v.fov }).finally(() => { this.travelling = false }); if (ok && !this.panel) this.openPanel('card', p) }
  /** Is the visitor already standing where this place is seen best? */
  here(p: Place): boolean { const v = lookAt(p, this.host), q = this.host.pose(); return Math.hypot(v.p[0] - q.e, v.p[1] - q.n, v.p[2] - q.z) < 12 }
  async tour(t: Tour): Promise<void> { this.close(false); await this.player.run(t.shots, { name: t.name }) }

  // ---- sound
  setSound(on: boolean): void { this.soundOn = on; const b = this.hud.nav.sound; b.textContent = on ? 'Sound on' : 'Sound off'; b.setAttribute('aria-pressed', String(on)); if (on) void this.wakeSound(); this.sound?.setOn?.(on) }
  async wakeSound(): Promise<void> { try { if (!this.sound) { const load = Object.values(import.meta.glob('../audio/index.ts'))[0]; if (!load) return; const m: any = await load(); this.sound = new m.Sound(); this.sound.attach?.(this.host) } await this.sound.wake?.(); this.sound.setOn?.(this.soundOn) } catch (e) { console.warn('[ui] sound', e) } }
  cue(name: string): void { try { this.sound?.cue?.(name) } catch (e) { console.warn('[ui] cue', e) } }

  // ---- keys. Moving about belongs to the engine; the rest is here.
  private key = (e: KeyboardEvent): void => {
    if (e.metaKey || e.ctrlKey || e.altKey || !this.live || (e.target as HTMLElement).matches?.('input')) return; const H = this.host, k = e.key.length === 1 ? e.key.toLowerCase() : e.key, stop = () => { e.preventDefault(); e.stopPropagation() }
    if (this.player.running) return; if (this.panel === 'chimes' && this.chimes?.key?.(e)) return stop(); if (this.panel === 'stills' && this.stills.key(e)) return stop()
    if (k === 'Escape') { if (this.panel) { this.close(); stop() } else if (this.root.classList.contains('bare')) this.bare(false); return }
    const act: Record<string, () => void> = { '/': () => this.openPanel('search'), m: () => this.toggle('map'), t: () => this.toggle('tours'), p: () => this.toggle('stills'), c: () => this.toggle('chimes'), '?': () => this.toggle('keys'), n: () => { this.setSound(!this.soundOn); this.hint(this.soundOn ? 'Sound on' : 'Sound off', 1.6) }, h: () => this.bare(!this.root.classList.contains('bare')), g: () => window.open(this.hud.real.href, '_blank', 'noopener'), l: () => { this.running = !this.running }, f: () => H.setMode(H.mode() === 'walk' ? 'fly' : 'walk'), '[': () => this.hour(-.25), ']': () => this.hour(.25), '{': () => this.hour(-1), '}': () => this.hour(1) }
    const i = '1234'.indexOf(k), j = '567890'.indexOf(k); if (i === 3 && H.season() === 'winter') H.setSnow(H.snow() > .3 ? 0 : .85, 3); else if (i >= 0) H.setSeason(SEASONS[i].id, 3); else if (j >= 0) H.setWeather(WEATHERS[j].id, 4); else if (act[k]) act[k](); else return; stop()
  }
  private hour(d: number): void { this.running = false; this.host.setHour((this.host.hour() + d + 24) % 24, .5) }
  private bare(on: boolean): void { this.root.classList.toggle('bare', on); if (on) { this.close(false); this.hint('H brings everything back', 2.5) } }

  /** Opens one state by name, for pictures: map, tours, search:sage, card:sage-chapel, stills, keys, season, weather, light, tour:first-light. */
  state(want: string): void {
    const [a, b] = want.split(':'), later = (f: () => void) => setTimeout(f, 700)
    if (a === 'card') later(() => { const p = this.places.get(b) ?? this.places.search(b ?? 'mcgraw tower')[0]; if (p) this.openPanel('card', p) }); else if (a === 'season' || a === 'weather' || a === 'light') later(() => this.hud.choose(a)); else if (a === 'tour') later(() => { const t = this.tours.find(x => x.slug === b) ?? this.tours[0]; if (t) void this.tour(t) }); else if (['search', 'tours', 'map', 'stills', 'keys', 'about', 'chimes', 'more'].includes(a)) later(() => this.openPanel(a as Panel, b))
  }
}
