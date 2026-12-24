// How much the machine can carry. Quality levels, a clock for the graphics card, and a resolution that gives way before the frame rate does.
//
// The picture is always put together at full size (antialias.ts); what changes is how many pixels of the scene are drawn for it each frame. A change of
// resolution is therefore not seen, only a little less detail while moving.
import { beginWith, noteDown } from './step-memory'
import * as THREE from 'three'
import type { Quality } from './types'
import type { Antialias } from './antialias'
import type { ShadowSettings, SunShadows } from './shadows'

export interface Level { shadows: ShadowSettings; /** Smallest, first and largest share of the picture's pixels along one side. */ scale: [number, number, number]; /** Pixel ratio of the canvas, at most. */ dpr: number }
export const LEVELS: Record<Quality, Level> = {
  low: { shadows: { levels: 5, size: 2048, taps: 16 }, scale: [0.5, 0.7, 0.7], dpr: 1.25 },
  medium: { shadows: { levels: 6, size: 3072, taps: 16 }, scale: [0.5, 0.7, 0.8], dpr: 1.5 },
  high: { shadows: { levels: 6, size: 3072, taps: 16 }, scale: [0.55, 0.75, 1], dpr: 1.5 },
  ultra: { shadows: { levels: 6, size: 4096, taps: 24 }, scale: [0.8, 1, 1], dpr: 2 },
}

interface Slot { q: WebGLQuery; name: string }
export interface Part { ms: number; low: number; tris: number; calls: number }

/** Time on the graphics card by part of the frame. Results come a few frames late. Quiet where the browser does not offer it (Safari, Firefox). */
export class GpuClock {
  parts: Record<string, Part> = {}
  /** Whole frame in ms, smoothed. 0 when unknown. */
  total = 0
  readonly works: boolean
  private ext: any; private free: WebGLQuery[] = []; private busy: { slots: Slot[] }[] = []; private now: Slot[] = []; private open = false; private cur = ''; private t0 = 0; private c0 = 0
  constructor(private r: THREE.WebGLRenderer, private gl = r.getContext() as WebGL2RenderingContext) { const info = gl.getExtension('WEBGL_debug_renderer_info'), name = info ? String(gl.getParameter(info.UNMASKED_RENDERER_WEBGL)) : ''
    this.ext = /vulkan/i.test(name) ? null : gl.getExtension('EXT_disjoint_timer_query_webgl2'); this.works = !!this.ext }   // Chrome 159 on Vulkan (the build machines) loses the context at the first query

  private count(): void { const i = this.r.info.render, p = this.parts[this.cur]; if (p) { p.tris += i.triangles - this.t0; p.calls += i.calls - this.c0 } this.t0 = i.triangles; this.c0 = i.calls }
  /** Everything from here on counts as `name`, until the next call. */
  mark(name: string): void {
    this.count(); this.cur = name; this.parts[name] ??= { ms: 0, low: 1e9, tris: 0, calls: 0 }
    if (!this.works) return
    if (this.open) this.gl.endQuery(this.ext.TIME_ELAPSED_EXT)
    const q = this.free.pop() ?? this.gl.createQuery()!; this.gl.beginQuery(this.ext.TIME_ELAPSED_EXT, q); this.now.push({ q, name }); this.open = true
  }
  begin(): void { for (const k in this.parts) this.parts[k].tris = this.parts[k].calls = 0; this.t0 = this.r.info.render.triangles; this.c0 = this.r.info.render.calls; this.cur = '' }
  end(): void {
    this.count(); this.cur = ''; if (!this.works) return
    if (this.open) { this.gl.endQuery(this.ext.TIME_ELAPSED_EXT); this.open = false }
    if (this.now.length) this.busy.push({ slots: this.now }); this.now = []
    while (this.busy.length) {
      const f = this.busy[0], last = f.slots[f.slots.length - 1]; if (!this.gl.getQueryParameter(last.q, this.gl.QUERY_RESULT_AVAILABLE)) { if (this.busy.length > 12) { for (const s of f.slots) this.gl.deleteQuery(s.q); this.busy.shift(); continue } break }
      this.busy.shift(); const bad = this.gl.getParameter(this.ext.GPU_DISJOINT_EXT), sum: Record<string, number> = {}; let all = 0
      for (const s of f.slots) { const ms = this.gl.getQueryParameter(s.q, this.gl.QUERY_RESULT) / 1e6; this.free.push(s.q); sum[s.name] = (sum[s.name] ?? 0) + ms; all += ms }
      if (bad) continue
      for (const k in sum) { const p = this.parts[k]; if (!p) continue; p.ms = p.ms ? p.ms + (sum[k] - p.ms) * 0.1 : sum[k]; p.low = Math.min(p.low, sum[k]) }
      this.total = this.total ? this.total + (all - this.total) * 0.12 : all
    }
  }
  reset(): void { for (const k in this.parts) { this.parts[k].ms = 0; this.parts[k].low = 1e9 } this.total = 0 }
}

export interface Rung { q: Quality; scale: number; /** share of the grass's reach */ grass: number; /** how many times longer a shadow map is kept */ shadows: number; /** pixels of the picture per CSS pixel, at most */ out: number; /** share of the nearest blades of grass */ blades: number }

export class QualityControl {
  level: Level = LEVELS.high
  clock: GpuClock
  /** Milliseconds a frame may take: 60 pictures a second with some air for the browser. */
  budget = 14
  /** Off for captures: then the first scale of the level holds. */
  adaptive = true
  fps = 60
  private times: number[] = []; private wait = 4; private aa: Antialias | null = null
  constructor(private r: THREE.WebGLRenderer, private shadows: SunShadows) { this.clock = new GpuClock(r) }

  attach(aa: Antialias): void { this.aa = aa; this.apply() }
  /** Where to begin. A laptop chip starts low and works its way up while it stays at 60: a picture that gets better unnoticed, never seconds of slow frames first. */
  start(): void {
    if (!this.adaptive || !this.apply2) return
    const gl = this.r.getContext(), x = gl.getExtension('WEBGL_debug_renderer_info'), name = String(gl.getParameter(x ? x.UNMASKED_RENDERER_WEBGL : gl.RENDERER))
    const small = /Apple M\d+(?! (Pro|Max|Ultra))|Apple GPU|Intel|Iris|UHD|Radeon\(TM\) Graphics|Mali|Adreno/i.test(name); const asked = new URLSearchParams(location.search).get('step')
    // What ?measure=1 found out about this very machine (core/measure.ts): the biggest scene it holds at 60, on step 4. It may still step down, but it does not climb past what was measured.
    try { const m = JSON.parse(localStorage.getItem('far-above sharp') ?? 'null'); if (m && m.card === name && m.scale >= .4 && m.scale <= 1) this.know(m.scale) } catch { /* no memory in this browser: the steps find out by themselves */ }
    if (asked !== null) this.go(THREE.MathUtils.clamp(+asked | 0, 0, QualityControl.LADDER.length - 1), 2); else if (this.top) this.go(4, 2)
    else if (/Apple M5(?! (Pro|Max|Ultra))/.test(name)) { let n = 4; while (n < QualityControl.LADDER.length - 1 && this.m5(n) > 16.3) n++; this.top = n; this.go(n, 2) }      // straight to the sharpest step it holds, and no trying of one it does not
    else if (small) this.go(5, 2)
    if (asked === null && !this.measured) try { const n = beginWith(localStorage.getItem('far-above step'), name, innerWidth * innerHeight, Date.now(), this.top, QualityControl.LADDER.length - 1); if (n !== null) { this.once = true; if (n !== this.rung) this.go(n, 2) } } catch { /* no memory in this browser */ }
    if (this.top) this.once = true; this.began = this.rung; this.keep = asked === null
    this.card = name     /* ?step=4 begins as a laptop does, on any machine */
    // ?sharp=1 and ?sharp=2: steady settings to try, without any stepping. 1: like step 4. 2: a scene twice as big for the same picture.
    const crisp = new URLSearchParams(location.search).get('sharp'); if (crisp === '1' || crisp === '2') { this.go(4, 1e9); this.adaptive = false; if (crisp === '2') this.aa!.setScale(0.67) }
    if (this.rung) { this.level = LEVELS[QualityControl.LADDER[this.rung].q]; this.shadows.configure(this.level.shadows) }     // nothing is drawn yet: now the size of the shadow maps costs no hitch
  }
  set(q: Quality): void { this.level = LEVELS[q]; this.shadows.configure(this.level.shadows); this.wait = 1; this.apply() }
  private apply(): void { this.aa?.setScale(this.level.scale[1]) }
  get scale(): number { return this.aa?.scale ?? 1 }

  /** Rungs from the full picture down to the fastest. Judged by the time between frames alone: whether the page or the card is late, the visitor feels the same.
   *  The first rungs take what is least seen; the quality level (distances of trees, buildings, relief) comes after that. */
  // The picture is a good deal bigger than the scene: walking gathers it from many frames, and that is what looks sharp on a screen with two pixels per CSS pixel. With a scene of the same size, `out: 1.5` shows stone courses that `out: 1` melts together.
  // Milliseconds of a frame on an M5, fitted to what ?measure=1 said there on 23 December (seven settings, most within half a millisecond): 1.35 per million pixels of the picture, 7.2 per million of the scene, and a fixed part.
  // The fixed part is what trees, grass, buildings and shadows cost at step 4 and below. Measure again when that changes.
  private static FIXED = 8.2
  private m5(n: number): number { const r = QualityControl.LADDER[n], px = innerWidth * innerHeight / 1e6 * Math.min(r.out, devicePixelRatio || 1) ** 2; return QualityControl.FIXED + (r.q === 'low' ? 0 : r.q === 'medium' ? 1.5 : 3) + 1.35 * px + 7.2 * px * r.scale ** 2 }
  static LADDER: Rung[] = [
    { q: 'high', scale: 0.67, grass: 1, blades: 1, shadows: 1, out: 1.5 }, { q: 'high', scale: 0.6, grass: 0.85, blades: 1, shadows: 1.5, out: 1.5 }, { q: 'high', scale: 0.56, grass: 0.7, blades: .85, shadows: 2, out: 1.5 },
    { q: 'medium', scale: 0.53, grass: 0.6, blades: .75, shadows: 2.5, out: 1.5 }, { q: 'low', scale: 0.5, grass: 0.5, blades: .65, shadows: 3, out: 1.5 }, { q: 'low', scale: 0.5, grass: 0.5, blades: .6, shadows: 4, out: 1.25 },
    { q: 'low', scale: 0.45, grass: 0.45, blades: .55, shadows: 5, out: 1.25 }, { q: 'low', scale: 0.5, grass: 0.4, blades: .5, shadows: 5, out: 1.1 },
  ]
  /** Pixels of the picture per CSS pixel, at most. */
  output = 1.5
  rung = 0
  /** Puts a rung into effect; set by the engine. */
  apply2: ((r: Rung) => void) | null = null
  /** Are files still on their way? Set by the engine. */
  arriving: () => boolean = () => false
  private card = ''; private held = 0; private began = 0; private keep = false; private measured = false
  /** A machine we know something about gets one try a step higher per visit, after a good minute, and goes straight back if it fails. */
  private once = false; private tried = false; private from = -1; private doubt = 0
  private strain = 0; private came = -9; private dirty = false
  private good = 0; private bad = new Array(12).fill(-1e9); private clockTime = 0; private late = 0

  /** Once per real frame with the time since the last one, in seconds. */
  tick(dt: number): void {
    const ms = dt * 1000; if (ms <= 0 || ms > 250) return
    this.fps += (1000 / ms - this.fps) * 0.05; this.clockTime += dt; this.late = this.late * 0.9 + (ms >= 48 ? 1 : 0)
    // One hitch (a new shader, a file) says nothing about the size of the picture; many of them do.
    if (ms < 48 || this.late > 2.5) this.times.push(ms)
    if (this.times.length > 40) this.times.shift()
    if (!this.apply2 || !this.adaptive) return
    // What a change of step costs by itself (new targets, the modules one after the other: about ten late frames) says nothing about the step: judge only what comes after the wait.
    if ((this.wait -= dt) > 0) { this.times.length = 0; this.late = 0; return }
    if (this.times.length < 24) return
    const s = [...this.times].sort((a, b) => a - b), mid = s[s.length >> 1], slow = s[Math.floor(s.length * 0.8)], L = QualityControl.LADDER
    // While files arrive (the first half minute, or riding fast into something new) frames are late whatever the size of the picture. Then it has to last: four seconds, or two if it is really bad. Otherwise at once.
    if (this.arriving()) this.came = this.clockTime
    const coming = this.clockTime - this.came < 2, late = mid > 18.2 || (slow > 21 && !coming)
    if (coming) this.dirty = true; else if (this.dirty) { this.dirty = false; this.times.length = 0; return }      // from now on fresh frames only
    if (late && coming && (this.strain += dt) < (mid > 30 ? 2.5 : 5)) return
    if (!late) this.strain = Math.max(0, this.strain - dt * 2)
    // Half a minute without trouble: the next visit begins with this step.
    this.held = (late && this.rung < L.length - 1) || coming ? 0 : this.held + dt;      /* on the lowest step there is nothing to wait for */ if (this.held > 30) { this.held = -1e9; this.from = -1; if (this.keep) try { localStorage.setItem('far-above step', JSON.stringify({ card: this.card, px: innerWidth * innerHeight, rung: noteDown(this.began, this.rung), t: Date.now() })) } catch { /* then not */ } }
    if (late && this.from >= 0 && (this.doubt += dt) < 2) return      // the one try of a visit is judged over two seconds of trouble, not by a single bad moment
    if (late) {
      this.good = this.rung >= L.length - 1 ? Math.max(0, this.good - dt * 11) : 0; this.strain = 0      // on the lowest step a short trouble takes ten times its length from the good minute, not all of it
      if (this.from >= 0) { const back = this.from; this.from = -1; this.go(back, 1); return }
      if (this.rung >= L.length - 1) return
      if (this.clockTime > 40) this.bad[this.rung] = this.clockTime     // what failed while the world was still coming in may be tried again soon
      this.go(Math.min(L.length - 1, this.rung + (mid > 30 ? 3 : mid > 22 ? 2 : 1)), 0.7)
    } else if ((this.good += dt) > (this.once ? 60 : 12) && this.rung > this.top && !(this.once && this.tried) && this.clockTime - this.bad[this.rung - 1] > 600) { this.good = 0; if (this.once) { this.tried = true; this.from = this.rung; this.doubt = 0 } this.go(this.rung - 1, this.once ? 1 : 1.5) }     // steady matters more than sharp: a rung that failed is left alone for ten minutes
  }
  private go(n: number, wait: number): void { this.rung = n; this.held = 0; const r = QualityControl.LADDER[n]; this.aa!.setScale(r.scale); this.apply2!(r); this.wait = wait; this.times.length = 0; this.clock.total = 0 }

  /** Lowest number the steps may climb to: 4 once the machine has been measured. */
  private top = 0
  know(scale: number): void { this.top = 4; this.measured = true; QualityControl.LADDER[4] = { ...QualityControl.LADDER[4], scale } }
  /** Goes to step 4 as it is now. */
  settle4(): void { this.go(4, 3) }
  /** Begins to listen afresh: after a standstill that says nothing about the machine. */
  fresh(): void { this.times.length = 0; this.late = 0; this.wait = 3 }

  report(): any { return { fps: Math.round(this.fps), scale: +this.scale.toFixed(3), gpu: +this.clock.total.toFixed(2), parts: Object.fromEntries(Object.entries(this.clock.parts).map(([k, p]) => [k, { ms: +p.ms.toFixed(2), low: p.low > 1e8 ? 0 : +p.low.toFixed(2), tris: p.tris, calls: p.calls }])) } }
}
