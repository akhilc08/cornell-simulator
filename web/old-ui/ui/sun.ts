// The dial. North at both ends, south in the middle: the true horizon round the tower, the sun's true path over it on this day, both at one scale,
// and under it the piece of the world one is looking at. Drag the sun along its path, here or in the real sky.
import type { App } from './app'
import { h, s, clamp, lerp } from './dom'
import { clock, clockLong } from './words'

const R = Math.PI / 180, FAR = 40000, STEPS = 288
const smooth = (a: number, b: number, v: number) => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t) }
interface Dot { t: number; az: number; alt: number }

export class Sun {
  el: HTMLElement; rise = 6; set = 18; noon = 12
  private svg: SVGSVGElement; private day = s('path', { class: 'day' }); private night = s('path', { class: 'night' }); private land = s('path', { class: 'land' }); private ticks = s('path', { class: 'ticks' }); private view = s('path', { class: 'view' }); private body = s('g', { class: 'body' }); private disc = s('circle', { r: 6.2 }); private halo = s('circle', { r: 11, class: 'halo' }); private moon = s('g', { class: 'moon' }); private moonLit = s('path'); private names = s('g', { class: 'names' }); private hit = s('path', { class: 'hit' }); private hours = s('g', { class: 'hours' }); private label = s('text', { class: 'now', 'text-anchor': 'middle' })
  private w = 460; private k = 460 / 360; private base = 92; private hh = 124; private dots: Dot[] = []; private made = ''; private drag = 0; private wide = 0; private horizon: number[] = []; private az = 0; private alt = 0; private dirty = true
  private tone = s('linearGradient', { id: 'fa-tone', gradientUnits: 'userSpaceOnUse', x1: 0, y1: 0, y2: 0 }); private want = new Float32Array(17); private have = new Float32Array(17); private sky: SVGSVGElement; private skyPath = s('path', { class: 'path' }); private skyTicks = s('g'); private grip: HTMLButtonElement; private skyTimer = 0
  constructor(private app: App) {
    this.svg = s('svg', { class: 'dial', role: 'slider', tabindex: 0, 'aria-label': 'Time of day', 'aria-valuemin': 0, 'aria-valuemax': 24 }, s('defs', null, this.tone), this.hit, this.land, this.night, this.day, this.ticks, this.names, this.view, this.hours, this.moon, this.body)
    this.moon.append(s('circle', { r: 4.4 }), this.moonLit); this.body.append(this.halo, this.disc, this.label); this.el = h('div.dialbox', null, this.svg)
    this.sky = s('svg', { class: 'skyarc off', 'aria-hidden': 'true' }, this.skyPath, this.skyTicks); this.grip = h<HTMLButtonElement>('button.grip', { tabindex: -1, 'aria-hidden': 'true' }); app.root.prepend(this.sky, this.grip)
    for (let i = 0; i < 17; i++) this.tone.append(s('stop', { offset: i / 16 })); app.ink.onRead(() => this.read())
    fetch('/data/skyline.json').then(r => r.json()).then(d => { this.horizon = d.horizon ?? []; this.made = '' }).catch(() => {})
    new ResizeObserver(e => { this.wide = Math.round(e[0].contentRect.width) || this.wide }).observe(this.el)
    const v = this.svg, hold = (e: PointerEvent, el: Element) => { el.setPointerCapture(e.pointerId); this.drag = 1; this.svg.classList.add('held'); app.busy(true); clearTimeout(this.skyTimer); this.sky.classList.remove('off') }
    const free = () => { if (!this.drag) return; this.drag = 0; this.svg.classList.remove('held'); app.busy(false); this.skyTimer = window.setTimeout(() => this.sky.classList.add('off'), 1100) }
    v.addEventListener('pointerdown', e => { if (e.button) return; hold(e, v); this.to(this.at(e), .45) }); v.addEventListener('pointermove', e => { if (this.drag) this.to(this.at(e), .12) }); v.addEventListener('pointerup', free); v.addEventListener('pointercancel', free)
    this.grip.addEventListener('pointerdown', e => { hold(e, this.grip); e.preventDefault() }); this.grip.addEventListener('pointermove', e => { if (this.drag) this.toSky(e.clientX, e.clientY) }); this.grip.addEventListener('pointerup', free); this.grip.addEventListener('pointercancel', free)
    v.addEventListener('keydown', e => { const k: Record<string, number> = { ArrowLeft: -1 / 12, ArrowRight: 1 / 12, ArrowDown: -.5, ArrowUp: .5, PageDown: -1, PageUp: 1 }, d = k[e.key]; if (d) this.to(this.app.host.hour() + d, .35); else if (e.key === 'Home') this.to(this.rise + .15, 2); else if (e.key === 'End') this.to(this.set - .15, 2); else return; e.preventDefault(); e.stopPropagation() })
  }
  /** The lines take their tone from what lies behind them, column by column. */
  private read(): void { const r = this.svg.getBoundingClientRect(), when = this.el.parentElement!, t = this.app.ink.toneOf(when); if (!r.width) return; for (let i = 0; i < 17; i++) { const x = r.left + r.width * i / 16, q = this.app.ink.pick({ left: x - 16, right: x + 16, top: r.top + this.base - 26, bottom: r.top + this.base + 14 }, t, this.want[i] ? 'dark' : 'light'); this.want[i] = q === 'dark' ? 1 : 0 } }
  private paint(dt: number): void { let on = false; const f = 1 - Math.exp(-dt * 7); for (let i = 0; i < 17; i++) { const d = this.want[i] - this.have[i]; if (Math.abs(d) < .004) continue; this.have[i] += d * f; on = true } if (!on && this.tone.firstElementChild!.hasAttribute('stop-color')) return; const c = [[252, 248, 238], [20, 19, 15]]; [...this.tone.children].forEach((e, i) => { const k = this.have[i]; e.setAttribute('stop-color', `rgb(${c[0].map((v, j) => Math.round(v + (c[1][j] - v) * k)).join(' ')})`) }) }
  private to(hour: number, sec: number): void { this.app.host.setHour(((hour % 24) + 24) % 24, sec); this.app.running = false }
  private y(alt: number): number { return alt >= 0 ? this.base - alt * this.k : this.base + 15 * (1 - Math.exp(alt * this.k / 15)) }
  /** Clock hour for a direction. The sun only ever moves to the right on this dial. */
  private hourAt(az: number): number { const d = this.dots; let i = 0, j = d.length - 1; while (j - i > 1) { const m = (i + j) >> 1; if (d[m].az <= az) i = m; else j = m } return lerp(d[i].t, d[j].t, clamp((az - d[i].az) / Math.max(1e-6, d[j].az - d[i].az), 0, 1)) }
  private at(e: PointerEvent): number { const r = this.svg.getBoundingClientRect(); return this.hourAt(clamp((e.clientX - r.left) / r.width * 360, .3, 359.7)) }

  /** The path of the sun for this season, and the horizon. Only when the season or the width changes. */
  private make(): void {
    const H = this.app.host, w = this.wide || 460, key = `${H.season()} ${w} ${this.horizon.length}`; if (key === this.made) return; this.made = key; this.w = w; this.k = w / 360
    const all: Dot[] = []; for (let i = 0; i < STEPS; i++) all.push({ t: i / STEPS * 24, ...H.sunAt(i / STEPS * 24) })
    let cut = 0; for (let i = 1; i < all.length; i++) if (all[i].az < all[i - 1].az - 180) cut = i                 // where it passes north: midnight by the sun
    this.dots = [...all.slice(cut), ...all.slice(0, cut).map(d => ({ ...d, t: d.t + 24 }))]; const d = this.dots, peak = d.reduce((a, b) => b.alt > a.alt ? b : a); this.noon = peak.t % 24
    for (let i = 1; i < d.length; i++) { if (d[i - 1].alt < -.83 && d[i].alt >= -.83) this.rise = d[i].t % 24; if (d[i - 1].alt >= -.83 && d[i].alt < -.83) this.set = d[i].t % 24 }
    this.base = Math.ceil(peak.alt * this.k + 40); this.hh = this.base + 33; this.svg.setAttribute('viewBox', `0 0 ${w} ${this.hh}`); this.tone.setAttribute('x2', String(w)); this.svg.style.height = `${this.hh}px`
    const p = (q: Dot) => `${(q.az * this.k).toFixed(1)} ${this.y(q.alt).toFixed(1)}`, up = d.filter(q => q.alt > -.3), a = d.indexOf(up[0]), b = d.indexOf(up[up.length - 1]); this.day.setAttribute('d', 'M' + up.map(p).join('L')); this.night.setAttribute('d', 'M' + d.slice(0, a + 1).map(p).join('L') + 'M' + d.slice(b).map(p).join('L'))
    const z = this.horizon.length ? this.horizon : new Array(180).fill(0), n = z.length; this.hit.setAttribute('d', `${this.day.getAttribute('d')}M0 ${this.base + 4}H${w}`); let l = ''; for (let i = 0; i <= n; i++) l += `${i ? 'L' : 'M'}${(i / n * w).toFixed(1)} ${(this.base - z[i % n] * this.k * 1.5).toFixed(1)}`; this.land.setAttribute('d', l)
    let t = ''; const hs: SVGElement[] = []; for (let q = Math.ceil(this.rise); q < this.set; q++) { const o = H.sunAt(q), o2 = H.sunAt(q + .05), x = o.az * this.k, y = this.y(o.alt), dx = o2.az * this.k - x, dy = this.y(o2.alt) - y, m = Math.hypot(dx, dy) || 1, len = q % 3 ? 3.5 : 6; t += `M${x.toFixed(1)} ${y.toFixed(1)}l${(-dy / m * len).toFixed(1)} ${(dx / m * len).toFixed(1)}`; if (q % 3 === 0) { const e = s('text', { x: (x - dy / m * 17).toFixed(1), y: (y + dx / m * 17 + 4).toFixed(1), 'text-anchor': 'middle' }); e.textContent = String(q % 12 || 12); hs.push(e) } } this.ticks.setAttribute('d', t); this.hours.replaceChildren(...hs)
    this.names.replaceChildren(...([['N', 0, 'start'], ['E', 90, 'middle'], ['S', 180, 'middle'], ['W', 270, 'middle'], ['N', 360, 'end']] as [string, number, string][]).map(([c, q, an]) => { const e = s('text', { x: q * this.k, y: this.base + 30, 'text-anchor': an, 'data-part': '' }); e.textContent = c; return e })); this.dirty = true
  }

  frame(dt = .016): void {
    this.make(); this.paint(dt); const H = this.app.host, hour = H.hour(), q = H.sunAt(hour); this.az = q.az; this.alt = q.alt; const x = q.az * this.k, y = this.y(q.alt), up = q.alt > -.6
    this.body.setAttribute('transform', `translate(${x.toFixed(2)} ${y.toFixed(2)})`); this.body.classList.toggle('down', !up); this.disc.style.fill = up ? `rgb(255 ${Math.round(lerp(150, 238, smooth(-1, 22, q.alt)))} ${Math.round(lerp(84, 196, smooth(-1, 30, q.alt)))})` : 'none'
    const t = clock(hour); if (this.label.textContent !== t) { this.label.textContent = t; this.svg.setAttribute('aria-valuenow', hour.toFixed(2)); this.svg.setAttribute('aria-valuetext', clockLong(hour)) } this.label.setAttribute('y', '-20'); this.label.setAttribute('x', String(clamp(x, 22, this.w - 22) - x))
    const pose = H.pose(), half = Math.min(170, Math.atan(Math.tan(pose.fov * R / 2) * innerWidth / innerHeight) / R), a = (pose.heading - half + 360) % 360, b = a + 2 * half, yy = this.base + 10, seg = (u: number, v: number, l: boolean, r: boolean) => `M${(u * this.k).toFixed(1)} ${l ? yy - 3 : yy}V${yy}H${(v * this.k).toFixed(1)}${r ? `V${yy - 3}` : ''}`
    this.view.setAttribute('d', b <= 360 ? seg(a, b, true, true) : seg(a, 360, true, false) + seg(0, b - 360, false, true))
    const m = H.ctx?.globals.uMoonDir.value; if (m) { const alt = Math.asin(clamp(m.y, -1, 1)) / R, az = (Math.atan2(m.x, -m.z) / R + 360) % 360; this.moon.style.display = alt > .5 ? '' : 'none'; if (alt > .5) this.moon.setAttribute('transform', `translate(${(az * this.k).toFixed(1)} ${this.y(alt).toFixed(1)})`) } else this.moon.style.display = 'none'
    this.overSky(hour)
  }

  // ---- the same path in the real sky
  private far(az: number, alt: number) { const p = this.app.host.pose(), c = Math.cos(alt * R) * FAR; return this.app.host.project(p.e + Math.sin(az * R) * c, p.n + Math.cos(az * R) * c, p.z + Math.sin(alt * R) * FAR) }
  private overSky(hour: number): void {
    const now = this.far(this.az, this.alt), on = now.visible && this.alt > -.5 && !this.app.hushed; this.grip.style.display = on || this.drag ? 'block' : 'none'; if (on && !(this.drag && this.svg.classList.contains('held') && false)) this.grip.style.transform = `translate(${(now.x - 24).toFixed(1)}px, ${(now.y - 24).toFixed(1)}px)`
    if (this.sky.classList.contains('off')) return; let d = '', pen = false; const H = this.app.host
    for (let t = this.rise - .05; t <= this.set + .05; t += 1 / 12) { const q = H.sunAt(t), p = this.far(q.az, q.alt); if (!p.visible) { pen = false; continue } d += `${pen ? 'L' : 'M'}${p.x.toFixed(1)} ${p.y.toFixed(1)}`; pen = true } this.skyPath.setAttribute('d', d)
    const g: SVGElement[] = []; for (let t = Math.ceil(this.rise); t < this.set; t++) { const q = H.sunAt(t), p = this.far(q.az, q.alt); if (!p.visible) continue; const near = Math.abs(t - hour) < .35, e = s('text', { x: p.x.toFixed(1), y: (p.y - 16).toFixed(1), 'text-anchor': 'middle', opacity: near ? .25 : 1 }); e.textContent = String(t % 12 || 12); g.push(s('circle', { cx: p.x.toFixed(1), cy: p.y.toFixed(1), r: 2.2 }), e) }
    if (now.visible) { const e = s('text', { class: 'big', x: now.x.toFixed(1), y: (now.y - 34).toFixed(1), 'text-anchor': 'middle' }); e.textContent = clock(hour); g.push(s('circle', { class: 'ring', cx: now.x.toFixed(1), cy: now.y.toFixed(1), r: 20 }), e) } this.skyTicks.replaceChildren(...g)
  }
  private toSky(x: number, y: number): void { const H = this.app.host; let best = 1e9, bt = H.hour(); for (let t = this.rise - .2; t < this.set + .2; t += 1 / 40) { const q = H.sunAt(t), p = this.far(q.az, q.alt); if (!p.visible) continue; const d = Math.hypot(p.x - x, p.y - y); if (d < best) { best = d; bt = t } } if (best < 1e9) this.to(bt, .1) }
}
