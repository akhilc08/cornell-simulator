// What stays on the picture: the title, the tools, where one is, when it is, and how one moves. It steps back while one walks, and when nobody touches anything.
import type { App } from './app'
import type { Season, Weather } from './host'
import { h, s, show, say, touch } from './dom'
import { SEASONS, WEATHERS, ampm, clock, light, metres, cap } from './words'
import { compass, streetViewUrl } from './geo'
import { Sun } from './sun'

const REST = 5200
export class Hud {
  top: HTMLElement; foot: HTMLElement; sun: Sun; nav: Record<string, HTMLButtonElement> = {}; real: HTMLAnchorElement; private place = h('h2', { 'data-part': '' }); private facing = h('span.facing', { 'data-part': '' }); private words: Record<'season' | 'light' | 'weather', HTMLButtonElement>; private clock = h('span.hour'); private half = h('span.half'); private run: HTMLButtonElement; private walk: HTMLButtonElement; private fly: HTMLButtonElement; private choices: HTMLElement; private open: string | null = null
  private last = performance.now(); private awake = false; private over = false; private shownPlace = ''; private stay = 0; private where: HTMLElement; private t = 0; private since = 0; private going: () => boolean = () => false
  constructor(private app: App) {
    const { host } = app, word = (t: string, on: () => void, a: any = {}) => h<HTMLButtonElement>('button.word', { type: 'button', 'data-part': '', onclick: on, ...a }, t), panel = (id: any, t: string) => this.nav[id] = word(t, () => app.toggle(id), { 'aria-expanded': 'false' })
    panel('search', 'Search'); panel('map', 'Map'); panel('tours', 'Tours'); panel('stills', 'Stills'); panel('chimes', 'Chimes'); this.nav.sound = word('Sound on', () => app.setSound(!app.soundOn), { 'aria-pressed': 'true' }); panel('keys', 'Keys'); this.nav.chimes.hidden = true
    const more = this.nav.more = word('More', () => app.toggle('more' as any), { 'aria-expanded': 'false', class: 'word more' })
    this.top = h('header.top.fade.off', null, h('button.name.ink', { type: 'button', 'aria-label': 'About Far Above', onclick: () => app.toggle('about') }, 'Far Above'), h('nav.tools.ink', { 'aria-label': 'Tools' }, ...Object.values(this.nav).filter(b => b !== more), more))
    this.real = h<HTMLAnchorElement>('a.word', { 'data-part': '', target: '_blank', rel: 'noopener', title: 'Opens Google Street View where you stand, looking the same way' }, 'See the real view')
    this.where = h('section.where.ink', { 'aria-label': 'Where you are' }, this.place, h('p', null, this.facing, this.real))
    const pick = (k: 'season' | 'light' | 'weather') => h<HTMLButtonElement>('button', { type: 'button', 'data-part': '', 'aria-haspopup': 'true', 'aria-expanded': 'false', onclick: () => this.choose(k) }); this.words = { season: pick('season'), light: pick('light'), weather: pick('weather') }; this.sun = new Sun(app)
    this.run = h<HTMLButtonElement>('button.run', { type: 'button', 'aria-label': 'Let the day run', 'aria-pressed': 'false', title: 'Let the day run', onclick: () => { app.running = !app.running } }, s('svg', { viewBox: '0 0 14 14', 'aria-hidden': 'true' }, s('path', { class: 'go', d: 'M3.5 1.8 12 7l-8.5 5.2Z' }), s('path', { class: 'halt', d: 'M4 2v10M10 2v10' })))
    this.walk = word('Walk', () => host.setMode('walk'), { role: 'radio' }); this.fly = word('Fly', () => host.setMode('fly'), { role: 'radio' }); const how = h('section.how.ink', { role: 'radiogroup', 'aria-label': 'How you move' }, this.walk, this.fly)
    const when = h('section.when.ink', { 'aria-label': 'When' }, this.sun.el, h('p.moment', null, this.words.season, ', ', this.words.light, ', ', this.words.weather, h('span.time', { 'data-part': '' }, this.clock, this.half, this.run)))
    this.foot = h('footer.foot.fade.off', null, this.where, when, how); this.choices = h('div.choices.paper.fade.off', { role: 'radiogroup' }); app.root.append(this.top, this.foot, this.choices)
    app.ink.watch('top', this.top.firstElementChild as HTMLElement, this.top.lastElementChild as HTMLElement); app.ink.watch('foot', this.where, when, how)
    const go = /^(Key[WASDQE]|Arrow|Page)/, held = new Set<string>(); addEventListener('keydown', e => { if (go.test(e.code) && !e.metaKey && !e.ctrlKey && !(e.target as HTMLElement).closest?.('#ui')) { if (!held.size) this.since = performance.now(); held.add(e.code) } }); addEventListener('keyup', e => { held.delete(e.code) }); addEventListener('blur', () => held.clear()); this.going = () => held.size > 0 && performance.now() - this.since > 700
    const stir = (e: Event) => { this.last = performance.now(); if (e.type === 'pointermove' && document.pointerLockElement) return; if (e.type !== 'keydown' || !/^(Key[WASDQE]|Arrow|Shift|Space)/.test((e as KeyboardEvent).code)) this.stay = this.last } ; for (const e of ['pointermove', 'pointerdown', 'keydown', 'wheel', 'touchstart']) addEventListener(e, stir, { passive: true, capture: true })
    for (const el of [this.top, this.foot, this.choices]) { el.addEventListener('pointerenter', () => { this.over = true }); el.addEventListener('pointerleave', () => { this.over = false }) }
    addEventListener('pointerdown', e => { if (this.open && !this.choices.contains(e.target as Node) && !(e.target as HTMLElement).closest?.('.moment')) this.choose(null) }, { capture: true })
  }
  /** Allowed on screen at all: not during films, stills or the big map. */
  set on(v: boolean) { this.awake = v; this.stay = performance.now(); if (!v) this.choose(null) }

  frame(dt: number): void {
    this.sun.frame(dt); if ((this.t += dt) < .1) return; this.t = 0; const { host: H, root } = this.app, now = performance.now(), p = H.pose(), hour = H.hour(), alt = H.sunAt(hour).alt
    const focus = this.top.contains(document.activeElement) || this.foot.contains(document.activeElement), flying = this.app.travelling, rest = (now - this.stay > REST || flying || this.going() || (H.mode() === 'walk' && !!document.pointerLockElement)) && !this.over && !this.open && !this.app.panel && (flying || !(focus && document.activeElement!.matches(':focus-visible'))) && !this.app.pinned
    show(this.top, this.awake && !rest); show(this.foot, this.awake); this.foot.classList.toggle('rest', rest); this.app.hushed = rest || !this.awake; root.classList.toggle('resting', rest); this.where.classList.toggle('stay', flying)
    const se = SEASONS.find(x => x.id === H.season())!, we = WEATHERS.find(x => x.id === H.weather())!; say(this.words.season, se.id === 'winter' && H.snow() < .3 ? 'Late winter' : se.word); say(this.words.light, light(hour, alt, this.sun.noon)); say(this.words.weather, we.word); say(this.clock, clock(hour)); say(this.half, ampm(hour)); this.run.setAttribute('aria-pressed', String(this.app.running))
    const up = p.z - H.groundAt(p.e, p.n), high = up > 9, z = this.app.where.zone(p.e, p.n), near = this.app.where.beside(p.e, p.n, high ? 10 : 24), title = near && (!z || z.weak) && (!high || up < 60) ? near.name : z?.name ?? (Math.hypot(p.e, p.n) < 2600 ? 'East Hill' : 'Ithaca'); say(this.place, title); if (title !== this.shownPlace) { this.shownPlace = title; if (rest && !high) { this.where.classList.add('arrive'); setTimeout(() => this.where.classList.remove('arrive'), 4200) } }
    const by = near && near.name !== title ? `${high ? 'over' : 'by'} ${near.name}, ` : ''; say(this.facing, cap(`${high ? metres(up) + ' up, ' : ''}${high ? '' : by}facing ${compass(p.heading)}`))
    const href = streetViewUrl(p.e, p.n, p.heading, p.pitch, 2 * Math.atan(Math.tan(p.fov * Math.PI / 360) * innerWidth / innerHeight) * 180 / Math.PI); if (this.real.getAttribute('href') !== href) this.real.setAttribute('href', href)
    const m = H.mode(); this.walk.setAttribute('aria-checked', String(m === 'walk')); this.fly.setAttribute('aria-checked', String(m === 'fly')); root.dataset.paper = alt < -2.5 ? 'night' : 'day'
  }

  choose(kind: 'season' | 'light' | 'weather' | null): void {
    const was = this.open; this.open = null; for (const b of Object.values(this.words)) b.setAttribute('aria-expanded', 'false'); if (!kind || kind === was) { show(this.choices, false); return } this.open = kind; const H = this.app.host, u = this.sun
    const opts: { word: string; note?: string; on: boolean; go: () => void }[] = kind === 'season' ? SEASONS.map(x => ({ word: x.word, note: x.date, on: x.id === H.season() && (x.id !== 'winter' || H.snow() >= .3), go: () => { H.setSeason(x.id as Season, 3); if (x.id === 'winter') H.setSnow(.85, 3) } })).concat({ word: 'Late winter', note: 'snow gone', on: H.season() === 'winter' && H.snow() < .3, go: () => { if (H.season() !== 'winter') H.setSeason('winter', 3); H.setSnow(0, 3) } }) : kind === 'weather' ? WEATHERS.map(x => ({ word: cap(x.word), on: x.id === H.weather(), go: () => H.setWeather(x.id as Weather, 4) }))
      : ([['First light', u.rise - .62], ['Sunrise', u.rise + .12], ['Morning', u.rise + 2.4], ['Midday', u.noon], ['Late afternoon', u.set - 1.5], ['Sunset', u.set - .2], ['Dusk', u.set + .5], ['Night', u.set + 3.2]] as [string, number][]).map(([w, t]) => { const x = (t + 24) % 24; return { word: w, note: `${clock(x)} ${ampm(x)}`, on: Math.abs(H.hour() - x) < .2, go: () => { this.app.running = false; H.setHour(x, 3) } } })
    const b = this.words[kind], r = b.getBoundingClientRect(); b.setAttribute('aria-expanded', 'true'); this.choices.setAttribute('aria-label', kind === 'light' ? 'Time of day' : cap(kind)); const btn = opts.map(o => h<HTMLButtonElement>('button', { type: 'button', role: 'radio', 'aria-checked': String(o.on), onclick: () => { o.go(); this.choose(null); b.focus() } }, h('span', null, o.word), o.note ? h('i', null, o.note) : null)); this.choices.replaceChildren(...btn)
    this.choices.onkeydown = e => { const i = btn.indexOf(document.activeElement as HTMLButtonElement), n = btn.length, to = e.key === 'ArrowDown' ? (i + 1) % n : e.key === 'ArrowUp' ? (i + n - 1) % n : e.key === 'Home' ? 0 : e.key === 'End' ? n - 1 : -1; if (to >= 0) { btn[to].focus(); e.preventDefault(); e.stopPropagation() } else if (e.key === 'Escape') { this.choose(null); b.focus(); e.stopPropagation() } }
    const w = this.choices.offsetWidth, x = Math.min(innerWidth - w - 14, Math.max(14, r.left - 22)); this.choices.style.left = `${x}px`; this.choices.style.bottom = `${innerHeight - r.top + 12}px`; show(this.choices, true); (btn.find(q => q.getAttribute('aria-checked') === 'true') ?? btn[0]).focus({ preventScroll: true })
  }
}
void touch
