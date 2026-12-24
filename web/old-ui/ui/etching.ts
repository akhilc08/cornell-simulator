// The loading picture, drawn from lidar: the hill seen from the lake before dawn. It lives in a worker, so it keeps moving while the main thread builds the world.
// The camera is the first frame of the film, so the drawing turns into the picture without a jump.
export interface Skyline { unit: number; sky: number[]; shore: number; lines: number[][]; view: { p: number[]; l: number[] } }
type G = CanvasRenderingContext2D | OffscreenCanvasRenderingContext2D
const ramp = (t: number) => { t = t < 0 ? 0 : t > 1 ? 1 : t; return t * t * (3 - 2 * t) }

export class Etching {
  data: Skyline | null = null; goal = 0; shown = 0; still = false; private w = 1; private h = 1; private d = 1; private fov = 12.5; private pitch = 0; private t = 0; private born = -1; private last = 0; private waves: number[] = []; private grain: CanvasPattern | null = null
  constructor(private c: HTMLCanvasElement | OffscreenCanvas) {}
  size(w: number, h: number, d: number, fov: number): void { this.w = w; this.h = h; this.d = d; this.fov = fov; this.c.width = Math.round(w * d); this.c.height = Math.round(h * d) }
  load(s: Skyline): void { this.data = s; const [e, n, z] = s.view.p, [a, b, c] = s.view.l; this.pitch = Math.atan2(c - z, Math.hypot(a - e, b - n)) }
  /** Returns true while something still moves. */
  draw(now: number): boolean {
    if (this.born < 0) this.born = now; const dt = Math.min(.1, (now - this.last) / 1000); this.last = now; this.t += dt; const lag = this.goal - this.shown; this.shown += this.still ? lag : Math.sign(lag) * Math.min(Math.abs(lag), Math.max(Math.abs(lag) * dt * 1.6, dt * .02)); const g = this.c.getContext('2d') as G; if (!g) return false
    const { w, h, d, shown: s } = this, F = h / 2 / Math.tan(this.fov * Math.PI / 360), cy = h / 2 + F * Math.tan(this.pitch), X = (u: number) => w / 2 + u * F * this.data!.unit, Y = (v: number) => cy + v * F * this.data!.unit
    g.setTransform(d, 0, 0, d, 0, 0); g.fillStyle = '#090b0e'; g.fillRect(0, 0, w, h); if (!this.data) return true
    const D = this.data, sky = D.sky, shore = Y(D.shore), k = ramp((now - this.born) / 1600), light = k * (.18 + .82 * ramp(s)), end = w * (-.02 + 1.04 * s)
    // the first light, behind the hill, stronger to the left where the sun will come up
    const mid = Y(sky[1]), b = g.createLinearGradient(0, mid - h * .52, 0, mid + h * .07); b.addColorStop(0, 'rgba(38,52,74,0)'); b.addColorStop(.6, `rgba(46,60,84,${.3 * light})`); b.addColorStop(.88, `rgba(96,96,108,${.36 * light})`); b.addColorStop(1, `rgba(150,126,112,${.4 * light})`); g.fillStyle = b; g.fillRect(0, 0, w, shore)
    const r = Math.max(w * .62, h * .5), o = g.createRadialGradient(w * .06, mid + h * .05, 0, w * .06, mid + h * .05, r); o.addColorStop(0, `rgba(214,150,104,${.3 * light})`); o.addColorStop(.35, `rgba(170,118,96,${.14 * light})`); o.addColorStop(1, 'rgba(120,90,90,0)'); g.fillStyle = o; g.fillRect(0, 0, w, shore)
    // the hill, dark
    g.beginPath(); g.moveTo(X(sky[0]), h); for (let i = 0; i < sky.length; i += 2) g.lineTo(X(sky[i]), Y(sky[i + 1])); g.lineTo(X(sky[sky.length - 2]), h); g.closePath(); g.fillStyle = '#0a0c0f'; g.fill()
    // the lake lies dark under the hill and gives back the sky below that, in small waves
    const top = (x: number) => { let lo = 0, hi = sky.length / 2 - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (X(sky[m * 2]) < x) lo = m; else hi = m } const xa = X(sky[lo * 2]), xb = X(sky[hi * 2]), f = Math.min(1, Math.max(0, (x - xa) / Math.max(.001, xb - xa))); return Y(sky[lo * 2 + 1]) + (Y(sky[hi * 2 + 1]) - Y(sky[lo * 2 + 1])) * f }
    g.lineWidth = Math.max(.8, h / 1100); g.lineCap = 'butt'
    if (!this.waves.length) for (let i = 0, a = 1; i < 2600; i++) { a = (a * 16807) % 2147483647; const x = a / 2147483647; a = (a * 16807) % 2147483647; const y = a / 2147483647; a = (a * 16807) % 2147483647; this.waves.push(x, y ** .82, a / 2147483647) }
    const many = Math.min(2600, Math.round(w * 1.55 + 260)), low = h - shore
    for (let i = 0; i < many; i++) {
      const x = this.waves[i * 3] * w * 1.04 - w * .02, y = shore + 2 + this.waves[i * 3 + 1] * low, q = this.waves[i * 3 + 2], m = 2 * shore - top(x), wob = Math.sin(this.t * (.5 + q * .8) + q * 40) * (3 + low * .012), over = (y + wob - m) / (h * .2); if (over < -.06) continue
      const a = light * (over < 0 ? 1 + over / .06 : 1) * (.62 - .4 * Math.min(1, over)) * (.55 + .45 * Math.sin(this.t * (.7 + q) + q * 90)) * (1.15 - .5 * x / w), len = (3 + 15 * q) * (.5 + .9 * (y - shore) / low) * Math.max(.55, w / 1500); if (a < .02) continue
      g.strokeStyle = `rgba(${Math.round(186 - 60 * Math.min(1, over))},${Math.round(164 - 34 * Math.min(1, over))},${Math.round(150 + 4 * Math.min(1, over))},${(a * .5).toFixed(3)})`; g.beginPath(); g.moveTo(x - len / 2, y); g.lineTo(x + len / 2, y); g.stroke()
    }
    // woods and roofs on the slope
    g.lineJoin = 'round'; g.lineCap = 'round'; g.lineWidth = .8
    for (const l of D.lines) { const x0 = X(l[1]); if (x0 > end || x0 > w + 20) continue; const m = l[0], a = ramp((end - x0) / (w * .12)) * k * (m < 2300 ? .16 : m < 3300 ? .3 : .42); if (a < .01) continue; g.strokeStyle = `rgba(206,204,196,${a.toFixed(3)})`; g.beginPath(); g.moveTo(x0, Y(l[2])); for (let i = 3; i < l.length; i += 2) g.lineTo(X(l[i]), Y(l[i + 1])); g.stroke() }
    // the skyline, as long as the work done
    g.lineWidth = 1.3; g.strokeStyle = `rgba(244,238,224,${.95 * k})`; g.beginPath(); let on = false; for (let i = 0; i < sky.length; i += 2) { const x = X(sky[i]); if (x < -30) continue; if (x > end) { if (on && i) { const xa = X(sky[i - 2]), ya = Y(sky[i - 1]), f = (end - xa) / Math.max(.001, x - xa); g.lineTo(end, ya + (Y(sky[i + 1]) - ya) * f) } break } const y = Y(sky[i + 1]); on ? g.lineTo(x, y) : g.moveTo(x, y); on = true } g.stroke()
    // a little grain, so that the dark is not made of steps
    if (!this.grain) { const n = 256, c = new OffscreenCanvas(n, n), q = c.getContext('2d')!, m = q.createImageData(n, n); for (let i = 0; i < n * n; i++) { m.data[i * 4] = 214; m.data[i * 4 + 1] = 212; m.data[i * 4 + 2] = 208; m.data[i * 4 + 3] = Math.random() * 7.5 } q.putImageData(m, 0, 0); this.grain = g.createPattern(c, 'repeat') }
    if (this.grain) { g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = this.grain; g.fillRect(0, 0, w * d, h * d) }
    return !this.still || Math.abs(lag) > .001
  }
}

// ---- in the worker
declare const self: any
if (typeof (globalThis as any).document === 'undefined') {
  let e: Etching | null = null, on = true; const loop = (t: number) => { if (!e || !on) return; e.draw(t); self.requestAnimationFrame(loop) }
  self.onmessage = (m: MessageEvent) => { const q = m.data; if (q.canvas) { e = new Etching(q.canvas); self.requestAnimationFrame(loop) } if (!e) return; if (q.size) e.size(...(q.size as [number, number, number, number])); if (q.data) e.load(q.data); if (q.goal !== undefined) e.goal = q.goal; if (q.shown !== undefined) e.shown = q.shown; if (q.still) e.still = true; if (q.stop) { on = false; self.close() } }
}
