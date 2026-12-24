// Stills. Everything goes away but a frame, a lens and a shutter. The three rings turn like the rings of a lens; touching the picture focuses there.
import type { App } from './app'
import { h, s, show, say, clamp, wait } from './dom'
import { clock, ampm, SEASONS, metres } from './words'
import { stamp } from './exif'

/** One engraved ring: a scale that slides under a fixed mark. */
class Ring {
  el: HTMLElement; value: number; private g = s('g'); private svg: SVGSVGElement; private at = 0
  constructor(name: string, private marks: [number, string][], private px: (v: number) => number, private inv: (p: number) => number, value: number, private range: [number, number], private read: (v: number) => string, private on: (v: number) => void, minor: number[] = []) {
    this.value = value; this.svg = s('svg', { 'aria-hidden': 'true' }, this.g); this.el = h('div.ring', { role: 'slider', tabindex: 0, 'aria-label': name, 'aria-valuemin': range[0], 'aria-valuemax': range[1] }, this.svg, h('span.index'))
    for (const v of minor) this.g.append(s('line', { x1: px(v), x2: px(v), y1: 7, y2: 11 })); for (const [v, t] of marks) { const e = s('text', { x: px(v), y: 32, 'text-anchor': 'middle' }); e.textContent = t; this.g.append(s('line', { x1: px(v), x2: px(v), y1: 4, y2: 11 }), e) }
    let x = 0, held = false; const el = this.el; el.addEventListener('pointerdown', e => { held = true; x = e.clientX; el.setPointerCapture(e.pointerId); el.classList.add('held'); e.stopPropagation() }); el.addEventListener('pointermove', e => { if (!held) return; const d = e.clientX - x; x = e.clientX; this.set(this.inv(this.px(this.value) - d), true) })
    const end = () => { if (!held) return; held = false; el.classList.remove('held') }; el.addEventListener('pointerup', end); el.addEventListener('pointercancel', end); el.addEventListener('wheel', e => { e.preventDefault(); e.stopPropagation(); this.set(this.inv(this.px(this.value) + clamp(Math.abs(e.deltaX) > Math.abs(e.deltaY) ? e.deltaX : e.deltaY, -60, 60) * .5), true) }, { passive: false })
    el.addEventListener('keydown', e => { const d = e.key === 'ArrowRight' || e.key === 'ArrowUp' ? 1 : e.key === 'ArrowLeft' || e.key === 'ArrowDown' ? -1 : 0; if (!d) return; this.step(d); e.preventDefault(); e.stopPropagation() }); this.set(value)
  }
  /** To the next engraved number. */
  step(d: number): void { const m = this.marks.map(q => q[0]), i = d > 0 ? m.findIndex(v => v > this.value * 1.002) : m.length - 1 - [...m].reverse().findIndex(v => v < this.value * .998); if (i >= 0 && i < m.length) this.set(m[i], true) }
  set(v: number, tell = false): void { this.value = clamp(v, this.range[0], this.range[1]); this.el.setAttribute('aria-valuenow', this.value.toFixed(1)); this.el.setAttribute('aria-valuetext', this.read(this.value)); if (tell) this.on(this.value) }
  frame(w: number): void { const to = this.px(this.value); this.at += (to - this.at) * .35; if (Math.abs(to - this.at) < .05) this.at = to; this.g.setAttribute('transform', `translate(${(w / 2 - this.at).toFixed(2)} 0)`) }
}
const SHAPES: [string, number][] = [['3:2', 1.5], ['16:9', 16 / 9], ['1:1', 1], ['4:5', .8], ['2:3', 2 / 3]]
const FAR = 900

export class Stills {
  el: HTMLElement; private on = false; private frame = h('div.frame', null, h('i'), h('i'), h('i'), h('i')); private spot = h('div.spot'); private rings: { lens: Ring; focus: Ring; stop: Ring }; private auto = true; private shape = 1.5; private shapes: HTMLElement; private read = h('p.edge'); private save: HTMLButtonElement; private box = { x: 0, y: 0, w: 1, h: 1 }; private down: { x: number; y: number } | null = null; private busy = false; private bar: HTMLElement
  constructor(private app: App) {
    const L = 150, lens = new Ring('Focal length', [18, 21, 24, 28, 35, 50, 70, 85, 105, 135, 200].map(v => [v, String(v)]), v => Math.log(v / 18) * L, p => 18 * Math.exp(p / L), 35, [18, 200], v => `${Math.round(v)} millimetres`, () => this.apply(), [19, 20, 22, 26, 30, 32, 40, 45, 60, 120, 150, 170])
    const F = 74, focus = new Ring('Focus', [[1, '1'], [1.5, '1.5'], [2, '2'], [3, '3'], [5, '5'], [7, '7'], [10, '10'], [15, '15'], [20, '20'], [30, '30'], [50, '50'], [100, '100'], [200, '200'], [FAR, '∞']], v => Math.log(v) * F, p => Math.exp(p / F), 30, [1, FAR], v => v > 600 ? 'infinity' : metres(v), () => { this.auto = false; this.apply() })
    const A = 46, stop = new Ring('Aperture', [[1.4, '1.4'], [2, '2'], [2.8, '2.8'], [4, '4'], [5.6, '5.6'], [8, '8'], [11, '11'], [16, '16'], [22, '22']], v => Math.log2(v / 1.4) * 2 * A, p => 1.4 * 2 ** (p / A / 2), 8, [1.4, 22], v => `f ${v.toFixed(1)}`, () => this.apply()); this.rings = { lens, focus, stop }
    this.shapes = h('div.shapes', { role: 'radiogroup', 'aria-label': 'Shape of the picture' }, ...SHAPES.map(([t, a]) => h('button.word', { type: 'button', role: 'radio', 'aria-checked': String(a === this.shape), onclick: () => { this.shape = a; [...this.shapes.children].forEach((b, i) => b.setAttribute('aria-checked', String(SHAPES[i][1] === a))); this.apply() } }, t)))
    this.save = h<HTMLButtonElement>('button.word.save', { type: 'button', onclick: () => void this.shoot() }, 'Take the picture'); this.bar = h('div.bar', null, h('div.rings', null, h('label', null, h('span', null, 'mm'), lens.el), h('label', null, h('span', null, 'm'), focus.el), h('label', null, h('span', null, 'f/'), stop.el)), h('div.right', null, this.shapes, h('div.go', null, this.save, h('button.word', { type: 'button', onclick: () => app.close() }, 'Done'))))
    this.el = h('section.stills.fade.off', { 'aria-label': 'Stills' }, this.frame, this.spot, this.read, this.bar); const c = app.host.canvas; c.addEventListener('pointerdown', e => { this.down = { x: e.clientX, y: e.clientY } }); c.addEventListener('pointerup', e => { if (this.on && this.down && Math.hypot(e.clientX - this.down.x, e.clientY - this.down.y) < 6) this.focusAt(e.clientX, e.clientY) }); addEventListener('resize', () => { if (this.on) this.apply() })
    app.host.onFrame(() => this.tick())
  }
  open(): void { if (this.on) return; this.on = true; this.auto = true; this.app.quiet(true); this.app.root.classList.add('shooting'); if (innerWidth < innerHeight) this.shape = Math.min(this.shape, .8); [...this.shapes.children].forEach((b, i) => b.setAttribute('aria-checked', String(SHAPES[i][1] === this.shape))); show(this.el, true); this.apply() }
  close(): void { if (!this.on) return; this.on = false; this.app.root.classList.remove('shooting'); show(this.el, false); this.app.host.setLens(null); this.app.quiet(false) }

  /** The frame on screen and the lens behind it. The engine measures a lens on the whole window, so ours is converted to what the frame should see. */
  private lensFor(f: number, stop: number, whole: boolean) {
    const A = this.shape, W = innerWidth, H = innerHeight, tan = (A >= 1 ? 36 / A : 36) / 2 / f, focus = this.auto ? null : this.rings.focus.value > 600 ? 5000 : this.rings.focus.value; if (whole) return { focalLength: f, focus, aperture: stop }
    const k = tan * H / this.box.h, eff = (W >= H ? 36 * H / W : 36) / 2 / k; return { focalLength: eff, focus, aperture: stop * eff / f }
  }
  private apply(): void {
    if (!this.on) return; const W = innerWidth, H = innerHeight, small = W < 720, foot = this.bar.offsetHeight + (small ? 10 : 6), top = small ? 18 : 26, side = small ? 14 : 40, aw = W - side * 2, ah = H - top - foot - (small ? 26 : 30), w = Math.min(aw, ah * this.shape), hh = w / this.shape; this.box = { x: (W - w) / 2, y: top + (ah - hh) / 2, w, h: hh }
    const f = this.frame.style; f.left = `${this.box.x}px`; f.top = `${this.box.y}px`; f.width = `${w}px`; f.height = `${hh}px`; this.read.style.left = `${this.box.x}px`; this.read.style.width = `${w}px`; this.read.style.top = `${this.box.y + hh + 6}px`; this.app.host.setLens(this.lensFor(this.rings.lens.value, this.rings.stop.value, false))
  }
  private focusAt(x: number, y: number): void { const hit = this.app.host.pick(x, y); this.auto = false; this.rings.focus.set(hit ? Math.max(1, hit.distance) : FAR); this.apply(); this.spot.style.transform = `translate(${x - 22}px, ${y - 22}px)`; this.spot.classList.remove('on'); void this.spot.offsetWidth; this.spot.classList.add('on') }
  private tick(): void {
    if (!this.on) return; for (const r of Object.values(this.rings)) r.frame(r.el.clientWidth); if (this.busy) return; const H = this.app.host, r = this.rings, se = SEASONS.find(x => x.id === H.season())!, d = this.auto ? 'focus in the middle' : r.focus.value > 600 ? 'focus at infinity' : `focus at ${metres(r.focus.value)}`
    say(this.read, `${Math.round(r.lens.value)} mm, f/${r.stop.value < 10 ? r.stop.value.toFixed(1).replace('.0', '') : Math.round(r.stop.value)}, ${d}. ${se.date}, ${clock(H.hour())} ${ampm(H.hour())}`)
  }
  key(e: KeyboardEvent): boolean { const r = this.rings; if (e.key === ',' || e.key === '-') r.lens.step(-1); else if (e.key === '.' || e.key === '=' || e.key === '+') r.lens.step(1); else if (e.key === 'Enter') { if ((e.target as HTMLElement).tagName === 'BUTTON') return false; void this.shoot() } else return false; return true }

  async shoot(): Promise<void> {
    if (this.busy) return; this.busy = true; const { host } = this.app, r = this.rings, long = 3840, w = this.shape >= 1 ? long : Math.round(long * this.shape), hh = this.shape >= 1 ? Math.round(long / this.shape) : long, off = await this.app.player.freeze(); this.el.classList.add('shut'); await wait(90); this.el.classList.remove('shut'); say(this.read, `Developing, ${w} by ${hh}`)
    try {
      host.setLens(this.lensFor(r.lens.value, r.stop.value, true)); const png = await host.capture(w, hh), p = host.pose(), se = SEASONS.find(x => x.id === host.season())!, place = this.app.where.beside(p.e, p.n, 60)?.name ?? this.app.where.zone(p.e, p.n)?.name ?? 'Ithaca'; host.setLens(this.lensFor(r.lens.value, r.stop.value, false)); off()
      const jpg = await stamp(png, { e: p.e, n: p.n, z: p.z, heading: p.heading, focal: r.lens.value, stop: r.stop.value, season: host.season(), hour: host.hour(), place }), name = `Far Above, ${place}, ${se.word.toLowerCase()}, ${clock(host.hour()).replace(':', '.')} ${ampm(host.hour())}.jpg`, a = h<HTMLAnchorElement>('a', { href: URL.createObjectURL(jpg), download: name }); a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 20000); say(this.read, `Saved: ${name}`)
    } catch (e) { console.error('[stills]', e); host.setLens(this.lensFor(r.lens.value, r.stop.value, false)); off(); say(this.read, 'The picture could not be written.') } await wait(2600); this.busy = false
  }
}
