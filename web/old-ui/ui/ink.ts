// Type that reads the picture behind it: light over night and trees, dark over snow and haze.
// Everything along one edge of the picture chooses together. A group of words, or a single word, leaves the others only where it would be lost,
// for example half on snow and half on a dark path.
import type { App } from './app'

const W = 96, H = 60, LIGHT = .93, DARK = .008
const ratio = (a: number, b: number) => (Math.max(a, b) + .05) / (Math.min(a, b) + .05)
type Tone = 'light' | 'dark'
interface Group { el: HTMLElement; tone: Tone; parts: Map<Element, Tone>; burn: boolean; family: string }

export class Ink {
  static size = [W, H] as const
  /** True once the first picture has been read. */ ready = false
  private groups: Group[] = []; private gl: WebGL2RenderingContext | null = null; private fb!: WebGLFramebuffer; private pbo!: WebGLBuffer; private sync: WebGLSync | null = null; private px = new Uint8Array(W * H * 4); private lum = new Float32Array(W * H); private last = 0
  private lin = Float32Array.from({ length: 256 }, (_, i) => { const v = i / 255; return v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4 })
  private listeners: (() => void)[] = []; private families = new Map<string, Tone>()
  constructor(private app: App) { app.host.onFrame(() => this.frame()); app.host.canvas.addEventListener('webglcontextrestored', () => { this.gl = null; this.sync = null }) }
  /** Marked children ([data-part]) may differ from their group. */
  watch(family: string, ...els: HTMLElement[]): void { for (const el of els) this.groups.push({ el, tone: 'light', parts: new Map(), burn: false, family }) }
  /** Whole sentences: they stay light as long as they can, and the picture is burnt in behind them, as in a darkroom, as much as it takes. */
  watchLines(...els: HTMLElement[]): void { for (const el of els) this.groups.push({ el, tone: 'light', parts: new Map(), burn: true, family: '' }) }
  onRead(fn: () => void): void { this.listeners.push(fn) }

  private setup(): boolean {
    const gl = this.gl = this.app.host.canvas.getContext('webgl2') as WebGL2RenderingContext | null; if (!gl) return false
    const t = gl.createRenderbuffer(); this.fb = gl.createFramebuffer()!; this.pbo = gl.createBuffer()!; const was = gl.getParameter(gl.FRAMEBUFFER_BINDING), rb = gl.getParameter(gl.RENDERBUFFER_BINDING)
    gl.bindRenderbuffer(gl.RENDERBUFFER, t); gl.renderbufferStorage(gl.RENDERBUFFER, gl.RGBA8, W, H); gl.bindRenderbuffer(gl.RENDERBUFFER, rb); gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.RENDERBUFFER, t); gl.bindFramebuffer(gl.FRAMEBUFFER, was)
    gl.bindBuffer(gl.PIXEL_PACK_BUFFER, this.pbo); gl.bufferData(gl.PIXEL_PACK_BUFFER, W * H * 4, gl.STREAM_READ); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); return true
  }
  /** Straight after a frame: shrink it on the graphics card and fetch the few pixels later, without making anybody wait. */
  private frame(): void {
    if (this.app.host.canvas.dataset.mock || this.gl?.isContextLost() || (!this.gl && !this.setup())) return; const gl = this.gl!, now = performance.now()
    if (this.sync) { const s = gl.clientWaitSync(this.sync, 0, 0); if (s === gl.TIMEOUT_EXPIRED) return; gl.deleteSync(this.sync); this.sync = null; gl.bindBuffer(gl.PIXEL_PACK_BUFFER, this.pbo); gl.getBufferSubData(gl.PIXEL_PACK_BUFFER, 0, this.px); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); this.take(this.px, true); return }
    if (now - this.last < 220) return; this.last = now
    const r = gl.getParameter(gl.READ_FRAMEBUFFER_BINDING), d = gl.getParameter(gl.DRAW_FRAMEBUFFER_BINDING), sc = gl.isEnabled(gl.SCISSOR_TEST); if (sc) gl.disable(gl.SCISSOR_TEST)
    gl.bindFramebuffer(gl.READ_FRAMEBUFFER, null); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, this.fb); gl.blitFramebuffer(0, 0, gl.drawingBufferWidth, gl.drawingBufferHeight, 0, 0, W, H, gl.COLOR_BUFFER_BIT, gl.LINEAR)
    gl.bindFramebuffer(gl.READ_FRAMEBUFFER, this.fb); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, this.pbo); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, 0); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null)
    this.sync = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); gl.flush(); gl.bindFramebuffer(gl.READ_FRAMEBUFFER, r); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, d); if (sc) gl.enable(gl.SCISSOR_TEST)
  }
  /** rgba bytes of the whole picture, W x H. */
  take(px: Uint8Array | Uint8ClampedArray, flip: boolean): void {
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = ((flip ? H - 1 - y : y) * W + x) * 4, v = .2126 * this.lin[px[i]] + .7152 * this.lin[px[i + 1]] + .0722 * this.lin[px[i + 2]], k = y * W + x; this.lum[k] += (v - this.lum[k]) * (this.ready ? .55 : 1) }
    this.ready = true; const sum = new Map<string, { L: number; n: number }>(), box = new Map<Group, DOMRect>()
    for (const g of this.groups) { const r = g.el.getBoundingClientRect(); if (!r.width || !r.height) continue; box.set(g, r); if (g.family) { const q = sum.get(g.family) ?? { L: 0, n: 0 }, a = r.width * r.height; q.L += this.mean(r) * a; q.n += a; sum.set(g.family, q) } }
    for (const [f, q] of sum) { const L = q.L / q.n, was = this.families.get(f) ?? 'light'; this.families.set(f, L > (was === 'dark' ? .165 : .22) ? 'dark' : 'light') }
    for (const [g, r] of box) {
      let t: Tone; if (g.burn) { const L = this.mean(r); t = L > (g.tone === 'dark' ? .3 : .4) ? 'dark' : 'light'; g.el.style.setProperty('--burn', (t === 'dark' ? .3 : Math.min(.62, Math.max(.08, (L - .03) * 2.4))).toFixed(2)) } else t = g.family ? this.pick(r, this.families.get(g.family)!, g.tone) : this.mean(r) > (g.tone === 'dark' ? .165 : .22) ? 'dark' : 'light'
      if (t !== g.tone || !g.el.dataset.tone) { g.tone = t; g.el.dataset.tone = t }
      for (const p of g.el.querySelectorAll('[data-part]')) { const own = this.pick(p.getBoundingClientRect(), t, g.parts.get(p)); if (own !== g.parts.get(p)) { g.parts.set(p, own); own === t ? p.removeAttribute('data-tone') : p.setAttribute('data-tone', own) } else if (own === t && p.hasAttribute('data-tone')) p.removeAttribute('data-tone') }
    }
    for (const f of this.listeners) f()
  }
  /** The tone for one word: the group's, unless it would be lost there. */
  pick(r: DOMRect | { left: number; top: number; right: number; bottom: number }, group: Tone, was?: Tone): Tone {
    const L = this.mean(r), a = ratio(group === 'light' ? LIGHT : DARK, L), b = ratio(group === 'light' ? DARK : LIGHT, L), out = was !== undefined && was !== group; return (out ? a < 4.4 : a < 3.4) && b > a * 1.25 ? (group === 'light' ? 'dark' : 'light') : group
  }
  toneOf(el: HTMLElement): Tone { return this.groups.find(g => g.el === el)?.tone ?? 'light' }
  mean(r: { left: number; top: number; right: number; bottom: number }): number {
    const a = Math.max(0, Math.min(W - 1, Math.floor(r.left / innerWidth * W))), b = Math.min(W, Math.max(a + 1, Math.ceil(r.right / innerWidth * W))), c = Math.max(0, Math.min(H - 1, Math.floor(r.top / innerHeight * H))), d = Math.min(H, Math.max(c + 1, Math.ceil(r.bottom / innerHeight * H))); let s = 0, n = 0; for (let y = c; y < d; y++) for (let x = a; x < b; x++) { s += this.lum[y * W + x]; n++ } return n ? s / n : 0
  }
}
