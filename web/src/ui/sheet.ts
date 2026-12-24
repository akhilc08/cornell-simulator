// The map on screen: pan, zoom, names set by hand, and the visitor on it.
import type { App } from './app'
import type { Extras } from './extras'
import type { Place } from './places'
import { h, s, show, clamp } from './dom'
import { DAY, NIGHT, each, readChart, type Chart, type View } from './cartographer'
import { NAMES } from './names'
import { quotes } from './words'

export class Sheet {
  el: HTMLElement; private canvas = document.createElement('canvas'); private v: View = { e: 150, n: 80, k: .8, w: 100, h: 100 }; private on = false; private worker: Worker | null = null; private ready = false; private asked = false; private shot: { view: View; bitmap: ImageBitmap; night: boolean } | null = null; private dirty = true; private hits: { p: Place; x0: number; y0: number; x1: number; y1: number }[] = []; private hover: Place | null = null; private chart: Chart | null = null
  /** Unfolded over the whole window, or a pocket map in the corner that follows the visitor. */ big = false
  private fold: HTMLButtonElement; private bar: SVGElement; private barText: SVGElement; private hands = -1e9
  constructor(private app: App, private x: Extras) {
    this.fold = h<HTMLButtonElement>('button.word.fold', { type: 'button', onclick: () => this.size2(!this.big) }, 'Unfold'); this.bar = s('path'); this.barText = s('text', { y: 11 })
    this.el = h('section.sheet.pocket.paper.fade.off', { role: 'dialog', 'aria-label': 'Map of the campus' }, this.canvas, h('div.legend', null, s('svg', { 'aria-hidden': 'true' }, this.bar, this.barText), h('p', null, 'Contours every five metres. Each circle is a tree, measured from the air in 2020. Click a name to go there.')), h('div.tab', null, this.fold, h('button.x', { type: 'button', 'aria-label': 'Close the map', onclick: () => app.close() }, s('svg', { viewBox: '0 0 14 14' }, s('path', { d: 'M2 2l10 10M12 2L2 12' }))))); this.canvas.tabIndex = 0; const c = this.canvas, at = (e: { clientX: number; clientY: number }) => { const r = c.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top] as const }
    const fingers = new Map<number, { x: number; y: number }>(); let moved = 0, spread = 0
    c.addEventListener('pointerdown', e => { const [x, y] = at(e); fingers.set(e.pointerId, { x, y }); c.setPointerCapture(e.pointerId); moved = 0; this.hands = performance.now(); const f = [...fingers.values()]; if (f.length === 2) spread = Math.hypot(f[0].x - f[1].x, f[0].y - f[1].y) })
    c.addEventListener('pointermove', e => { const [x, y] = at(e), f = fingers.get(e.pointerId); if (!f) { const p = this.hits.find(q => x >= q.x0 && x <= q.x1 && y >= q.y0 && y <= q.y1)?.p ?? null; if (p !== this.hover) { this.hover = p; c.style.cursor = p ? 'pointer' : 'grab'; this.dirty = true } return }
      const dx = x - f.x, dy = y - f.y; moved += Math.hypot(dx, dy); f.x = x; f.y = y; const n = fingers.size; this.v.e -= dx / this.v.k / n; this.v.n += dy / this.v.k / n; if (n === 2) { const [a, b] = [...fingers.values()], s = Math.hypot(a.x - b.x, a.y - b.y); this.zoom(s / (spread || s), (a.x + b.x) / 2, (a.y + b.y) / 2); spread = s } this.keep() })
    const up = (e: PointerEvent) => { if (!fingers.delete(e.pointerId) || moved > 6 || e.type === 'pointercancel') return; const [x, y] = at(e); this.tap(x, y) }; c.addEventListener('pointerup', up); c.addEventListener('pointercancel', up)
    c.addEventListener('wheel', e => { e.preventDefault(); const [x, y] = at(e); if (!e.ctrlKey && Math.abs(e.deltaX) > Math.abs(e.deltaY) * .6 && e.deltaMode === 0) { this.v.e += e.deltaX / this.v.k; this.v.n -= e.deltaY / this.v.k; this.keep() } else this.zoom(Math.exp(-clamp(e.deltaY * (e.deltaMode ? 24 : 1), -240, 240) * (e.ctrlKey ? .01 : .0022)), x, y) }, { passive: false })
    c.addEventListener('dblclick', e => { const [x, y] = at(e); this.zoom(1.8, x, y) })
    c.addEventListener('keydown', e => { const s = 80 / this.v.k, k: Record<string, () => void> = { ArrowLeft: () => { this.v.e -= s }, ArrowRight: () => { this.v.e += s }, ArrowUp: () => { this.v.n += s }, ArrowDown: () => { this.v.n -= s }, '+': () => this.zoom(1.35), '=': () => this.zoom(1.35), '-': () => this.zoom(1 / 1.35) }; if (!k[e.key]) return; k[e.key](); this.keep(); e.preventDefault(); e.stopPropagation() })
    new ResizeObserver(() => { if (this.on) this.size() }).observe(this.el)
  }
  private zoom(f: number, x = this.v.w / 2, y = this.v.h / 2): void { this.hands = performance.now(); const v = this.v, k = clamp(v.k * f, Math.min(v.w / 5300, v.h / 4500), 7), e = v.e + (x - v.w / 2) / v.k, n = v.n - (y - v.h / 2) / v.k; v.k = k; v.e = e - (x - v.w / 2) / k; v.n = n + (y - v.h / 2) / k; this.keep() }
  private keep(): void { const v = this.v, a = v.w / 2 / v.k, b = v.h / 2 / v.k; v.e = a > 2650 ? -650 : clamp(v.e, -3300 + a, 2000 - a); v.n = b > 2250 ? 650 : clamp(v.n, -1600 + b, 2900 - b); this.dirty = true }
  private size(): void { this.v.w = this.el.clientWidth; this.v.h = this.el.clientHeight; const d = Math.min(2, devicePixelRatio); this.canvas.width = this.v.w * d; this.canvas.height = this.v.h * d; this.keep() }

  /** The worker and the chart. Called once, when the visitor is in and things are quiet. */
  start(): Promise<Chart> {
    return this.begun ??= new Promise((ok, no) => {
      const w = this.worker = new Worker(new URL('./cartographer.ts', import.meta.url), { type: 'module' }); w.onmessage = m => { const q = m.data; if (q.error) console.error('[map]', q.error); if (q.ready) { this.ready = true; this.dirty = true; for (const f of this.waiting.splice(0)) f() } if (q.id) { this.jobs.get(q.id)?.(q.bitmap); this.jobs.delete(q.id) } else if (q.bitmap) { this.asked = false; this.shot?.bitmap.close(); this.shot = q; this.dirty = true } }
      w.postMessage({ url: new URL('/data/map.bin.z', location.href).href }); readChart('/data/map.bin.z').then(c => { this.chart = c; this.laid.k = 0; this.dirty = true; ok(c) }, no)
    })
  }
  private begun: Promise<Chart> | null = null; private waiting: (() => void)[] = []; private jobs = new Map<number, (b: ImageBitmap | null) => void>(); private job = 0
  /** A small picture of the map for the labels. */
  async picture(view: View, night: boolean): Promise<ImageBitmap | null> { void this.start(); if (!this.ready) await new Promise<void>(ok => this.waiting.push(ok)); return new Promise(ok => { const id = ++this.job; this.jobs.set(id, ok); this.worker!.postMessage({ id, view, dpr: Math.min(2, devicePixelRatio), style: night ? NIGHT : DAY, night }) }) }

  open(big = innerWidth < 720 || this.big): void {
    show(this.el, true); this.on = true; this.big = big; this.lay(); this.home(); void this.start(); this.canvas.focus({ preventScroll: true })
  }
  private lay(): void { this.el.classList.toggle('pocket', !this.big); this.fold.textContent = this.big ? 'Fold' : 'Unfold'; this.size() }
  /** Folding and unfolding keeps what is in the middle. */
  private size2(big: boolean): void { this.big = big; const { e, n } = this.v; this.lay(); if (big) this.home(); else { this.v.e = e; this.v.n = n; this.v.k = .95 } this.hands = -1e9; this.keep(); this.canvas.focus({ preventScroll: true }) }
  private home(): void { const p = this.app.host.pose(), v = this.v, inside = p.e > -900 && p.e < 1700 && p.n > -900 && p.n < 1300; if (this.big) { v.k = clamp(Math.min(v.w / 1450, v.h / 1000), .5, 1.35); v.e = inside ? p.e * .55 + 80 : 150; v.n = inside ? p.n * .55 + 30 : 80 } else { v.k = .95; v.e = p.e; v.n = p.n } this.keep() }
  close(): void { this.on = false; show(this.el, false) }
  follow(): void { this.dirty = true }
  frame(): void {
    if (!this.on) return; if (!this.big && performance.now() - this.hands > 9000) { const p = this.app.host.pose(), a = Math.sin(p.heading * Math.PI / 180), b = Math.cos(p.heading * Math.PI / 180), de = p.e + a * 40 - this.v.e, dn = p.n + b * 40 - this.v.n; if (Math.hypot(de, dn) * this.v.k > .4) { this.v.e += de * .06; this.v.n += dn * .06; this.keep() } } const v = this.v, night = this.app.root.dataset.paper === 'night'; if (this.ready && !this.asked) { const s = this.shot?.view, off = s ? Math.max(Math.abs(s.e - v.e) * v.k / (v.w * .14), Math.abs(s.n - v.n) * v.k / (v.h * .14), Math.abs(Math.log(s.k / v.k)) * 60) : 9; if (off > 1 || this.shot!.night !== night || s!.w < v.w * 1.2) { this.asked = true; const view: View = { ...v, w: Math.round(v.w * 1.36), h: Math.round(v.h * 1.36) }; this.worker!.postMessage({ view, dpr: Math.min(2, devicePixelRatio), style: night ? NIGHT : DAY, night }) } }
    if (this.dirty) { this.dirty = false; this.paint(night) }
  }
  private xy(e: number, n: number): [number, number] { return [this.v.w / 2 + (e - this.v.e) * this.v.k, this.v.h / 2 - (n - this.v.n) * this.v.k] }

  private paint(night: boolean): void {
    const g = this.canvas.getContext('2d')!, d = this.canvas.width / this.v.w, S = night ? NIGHT : DAY, v = this.v; g.setTransform(d, 0, 0, d, 0, 0); g.fillStyle = S.paper; g.fillRect(0, 0, v.w, v.h); if (this.shot) { const s = this.shot.view, f = v.k / s.k, w = s.w * f, hh = s.h * f; g.imageSmoothingQuality = 'high'; g.drawImage(this.shot.bitmap, v.w / 2 + (s.e - v.e) * v.k - w / 2, v.h / 2 - (s.n - v.n) * v.k - hh / 2, w, hh) }
    if (this.shot) this.names(g, S, night); this.scale()
    // the visitor
    const q = this.app.host.pose(), [x, y] = this.xy(q.e, q.n), a = (q.heading - 90) * Math.PI / 180, half = Math.atan(Math.tan(q.fov * Math.PI / 360) * innerWidth / innerHeight), R = clamp(95 * v.k, 30, 74), red = night ? '232,102,78' : '177,40,28', cone = g.createRadialGradient(x, y, 4, x, y, R); cone.addColorStop(0, `rgba(${red},.5)`); cone.addColorStop(1, `rgba(${red},0)`); g.fillStyle = cone; g.beginPath(); g.moveTo(x, y); g.arc(x, y, R, a - half, a + half); g.fill(); g.fillStyle = `rgb(${red})`; g.strokeStyle = S.paper; g.lineWidth = 2.5; g.beginPath(); g.arc(x, y, 5.5, 0, 7); g.stroke(); g.fill()
  }
  /** A ruler that always shows a round number of metres. */
  private scale(): void { const k = this.v.k, m = [20, 50, 100, 200, 500, 1000].find(q => q * k > 70) ?? 1000, w = (m * k).toFixed(1); this.bar.setAttribute('d', `M.5 17v6H${w}v-6M${(m * k / 2).toFixed(1)} 23v-3.5`); this.barText.textContent = m === 1000 ? '1 km' : `${m} m` }

  // ---- names. Places are laid out once per zoom, in metres, and keep their spot while the map is moved.
  private laid: { k: number; n: number; big: boolean; list: { p: Place; e: number; n: number; w: number; f: number }[] } = { k: 0, n: 0, big: false, list: [] }
  private grid: Uint8Array | null = null
  private walls(): Uint8Array { // where the dark halls are, 4 m cells, so that names keep off them
    if (this.grid || !this.chart) return this.grid ?? new Uint8Array(0); const W = 1325, H = 1125, c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d', { willReadFrequently: true })!; g.fillStyle = '#fff'
    for (const name of ['hall', 'campus']) each(this.chart, name, q => { g.beginPath(); for (let i = 0; i < q.length; i += 2) g.lineTo((q[i] + 3300) / 4, (2900 - q[i + 1]) / 4); g.fill() }); const d = g.getImageData(0, 0, W, H).data, o = this.grid = new Uint8Array(W * H); for (let i = 0; i < o.length; i++) o[i] = d[i * 4 + 3] > 128 ? 1 : 0; return o
  }
  private boxes = new Map<string, number[]>()
  private box(p: Place): number[] | null { // the building's own extent, for putting its name beside it
    if (!this.boxes.size && this.chart) { const sl = this.chart.layers.hall.slugs!; each(this.chart, 'hall', (q, i) => { let b = this.boxes.get(sl[i]); if (!b) this.boxes.set(sl[i], b = [1e9, 1e9, -1e9, -1e9]); for (let j = 0; j < q.length; j += 2) { b[0] = Math.min(b[0], q[j]); b[2] = Math.max(b[2], q[j]); b[1] = Math.min(b[1], q[j + 1]); b[3] = Math.max(b[3], q[j + 1]) } }) } return this.boxes.get(p.slug) ?? null
  }
  private layout(g: CanvasRenderingContext2D): void {
    const k = this.v.k, all = this.x.places.list; if (Math.abs(Math.log(this.laid.k / k)) < .05 && this.laid.n === all.length && this.laid.big === this.big) return; const wall = this.walls(), px = 1 / k, taken: number[][] = [], out: typeof this.laid.list = []
    for (const m of NAMES) if (m.at && k >= m.min && k <= (m.max ?? 99)) { const w = m.t.length * (m.size ?? 14) * .86 * px, hh = (m.size ?? 14) * .8 * px; taken.push([m.at[0] - w / 2, m.at[1] - hh, m.at[0] + w / 2, m.at[1] + hh]) }
    const said = new Set(NAMES.filter(m => k >= m.min && k <= (m.max ?? 99)).map(m => m.t)); for (const p of all.filter(p => !said.has(p.name) && p.kind !== 'tradition' && p.kind !== 'vanished' && (p.rank || 3) <= (k > 1.5 ? 3 : k > (this.big ? .72 : 1.2) ? 2 : k > .4 ? 1 : 0)).sort((a, b) => (a.rank || 3) - (b.rank || 3) || (b.built ? 1 : 0) - (a.built ? 1 : 0))) {
      const f = p.rank === 1 ? this.big ? 17 : 15 : 14.5; g.font = `400 ${f}px "Sorts Mill Goudy"`; const w = g.measureText(p.name).width * px, hh = f * .56 * px, b = this.box(p) ?? [p.e - 4 * px, p.n - 4 * px, p.e + 4 * px, p.n + 4 * px], cx = (b[0] + b[2]) / 2, cy = (b[1] + b[3]) / 2, gap = 3.5 * px
      const spots: [number, number, number][] = [[cx, b[1] - gap - hh, 0], [cx, b[3] + gap + hh, .4], [b[2] + gap + w / 2, cy, .7], [b[0] - gap - w / 2, cy, .8], [cx + w * .22, b[1] - gap - hh, .9], [cx - w * .22, b[1] - gap - hh, .9], [cx + w * .22, b[3] + gap + hh, 1.1], [cx - w * .22, b[3] + gap + hh, 1.1], [cx, cy, 1.6]]; let best = 1.9, at: number[] | null = null
      for (const [x, y, c0] of spots) { const r = [x - w / 2 - 2 * px, y - hh, x + w / 2 + 2 * px, y + hh]; if (taken.some(t => r[0] < t[2] && r[2] > t[0] && r[1] < t[3] && r[3] > t[1])) continue; let on = 0, n = 0; for (let i = 0; i <= 12; i++) for (const q of [-.6, .6]) { const cc = Math.floor((x - w / 2 + w * i / 12 + 3300) / 4), rr = Math.floor((2900 - (y + hh * q)) / 4); if (cc >= 0 && rr >= 0 && cc < 1325 && rr < 1125) on += wall[rr * 1325 + cc] ?? 0; n++ } const c = c0 + on / n * 2.4; if (c < best) { best = c; at = [x, y, ...r] } }
      if (at) { taken.push(at.slice(2)); out.push({ p, e: at[0], n: at[1], w: w / px, f }) }
    }
    this.laid = { k, n: all.length, big: this.big, list: out }
  }
  private names(g: CanvasRenderingContext2D, S: typeof DAY, night: boolean): void {
    const v = this.v, k = v.k, halo = (t: string, x: number, y: number, w = 4) => { g.lineWidth = w; g.strokeStyle = S.paper; g.strokeText(t, x, y); g.fillText(t, x, y) }; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; this.hits = []
    if (k > 1.15 && this.chart) { g.font = '500 11.5px "Alegreya Sans"'; g.letterSpacing = '.4px'; g.fillStyle = S.way; for (const [e, n, a, room, t] of this.chart.roads) { const [x, y] = this.xy(e, n); if (x < -60 || y < -60 || x > v.w + 60 || y > v.h + 60 || g.measureText(t).width > room * k * .96) continue; g.save(); g.translate(x, y); g.rotate(-a * Math.PI / 180); halo(t, 0, .5, 3); g.restore() } g.letterSpacing = '0px' }
    for (const m of NAMES) {
      if (k < m.min || k > (m.max ?? 99)) continue; const f = (m.size ?? 14) * Math.min(1.35, Math.max(.8, (k / .8) ** .35)); if (m.path) { g.font = `italic 400 ${f.toFixed(1)}px "Sorts Mill Goudy"`; g.fillStyle = S.shore; this.along(g, m.t, m.path, f * (m.kind === 'lake' ? .34 : .2), S.paper); continue }
      const [x, y] = this.xy(m.at![0], m.at![1]); if (x < -200 || y < -40 || x > v.w + 200 || y > v.h + 40) continue; if (m.kind === 'field') { g.font = `italic 400 ${f.toFixed(1)}px "Sorts Mill Goudy"`; g.fillStyle = S.ink; halo(m.t, x, y); continue } g.font = `400 ${f.toFixed(1)}px "Sorts Mill Goudy"`; g.letterSpacing = `${(f * .2).toFixed(1)}px`; g.fillStyle = m.kind === 'quarter' ? S.campus : S.ink; g.globalAlpha = m.kind === 'quarter' ? .95 : .82; halo(m.t.toUpperCase(), x + f * .1, y, 5); g.globalAlpha = 1; g.letterSpacing = '0px'
    }
    this.layout(g); for (const q of this.laid.list) { const [x, y] = this.xy(q.e, q.n); if (x < -80 || y < -20 || x > v.w + 80 || y > v.h + 20) continue; g.font = `400 ${q.f}px "Sorts Mill Goudy"`; g.fillStyle = q.p === this.hover ? (night ? '#e8664e' : '#b1281c') : S.ink; halo(quotes(q.p.name), x, y + 1); this.hits.push({ p: q.p, x0: x - q.w / 2, y0: y - q.f * .7, x1: x + q.w / 2, y1: y + q.f * .7 }) }
  }
  /** Letters one by one along a smooth line. */
  private along(g: CanvasRenderingContext2D, t: string, path: number[], gap: number, paper: string): void {
    const P: [number, number][] = []; for (let i = 0; i < path.length; i += 2) P.push(this.xy(path[i], path[i + 1])); const pts: [number, number][] = []; for (let i = 0; i < P.length - 1; i++) { const a = P[Math.max(0, i - 1)], b = P[i], c = P[i + 1], d = P[Math.min(P.length - 1, i + 2)]; for (let u = 0; u < 1; u += .05) { const f = (q: number, w: number, e: number, r: number) => q + .5 * u * (e - w + u * (2 * w - 5 * q + 4 * e - r + u * (3 * (q - e) + r - w))); pts.push([f(b[0], a[0], c[0], d[0]), f(b[1], a[1], c[1], d[1])]) } } pts.push(P[P.length - 1])
    const len = [0]; for (let i = 1; i < pts.length; i++) len.push(len[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])); const L = len[len.length - 1], ws = [...t].map(c => g.measureText(c).width + gap), W = ws.reduce((a, b) => a + b, -gap); let s = (L - W) / 2, i = 0; g.textAlign = 'left'
    ;[...t].forEach((c, j) => { const w = ws[j] - gap, mid = Math.min(L - .01, Math.max(0, s + w / 2)); i = 0; while (i < len.length - 2 && len[i + 1] < mid) i++; const f = (mid - len[i]) / Math.max(1e-6, len[i + 1] - len[i]), x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f, a = Math.atan2(pts[i + 1][1] - pts[i][1], pts[i + 1][0] - pts[i][0]), over = s + w / 2 - mid; g.save(); g.translate(x + Math.cos(a) * over, y + Math.sin(a) * over); g.rotate(a); g.lineWidth = 3.5; g.strokeStyle = paper; g.strokeText(c, -w / 2, 0); g.fillText(c, -w / 2, 0); g.restore(); s += ws[j] }); g.textAlign = 'center'
  }
  private tap(x: number, y: number): void { const p = this.hits.find(q => x >= q.x0 - 4 && x <= q.x1 + 4 && y >= q.y0 - 4 && y <= q.y1 + 4)?.p; if (p) { void this.app.go(p); return } const e = this.v.e + (x - this.v.w / 2) / this.v.k, n = this.v.n - (y - this.v.h / 2) / this.v.k, b = this.x.places.nearest(e, n, 26); if (b) void this.app.go(b) }
}
