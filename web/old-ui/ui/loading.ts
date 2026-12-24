// The loading picture and the threshold. The line is as long as the work done, and the words say what is being done.
import { h, clamp, wait, calm, show } from './dom'
import { Etching, type Skyline } from './etching'
import { fit } from './path'

export const FIRST = { p: [-2900, 2700, 124], l: [0, 0, 240], fov: 12.5 }
const DOING: Record<string, string> = {
  terrain: 'Laying the ground', ground: 'Laying the ground', valley: 'Unrolling the valley', water: 'Filling the lake', gorge: 'Cutting the gorges', trees: 'Planting the trees', grass: 'Growing the grass', buildings: 'Raising the town', heroes: 'Setting stone on stone',
  bridges: 'Hanging the bridges', props: 'Putting out lamps and benches', life: 'Waking the people', memory: 'Opening the album', monuments: 'Unveiling the statues', people: 'Waking the people', vehicles: 'Parking the cars',
}

export class Loading {
  el: HTMLElement; private line: HTMLElement; private gate: HTMLElement; private parts = new Map<string, number>(); private hold: number | null = null; private work: Worker | null = null; private own: Etching | null = null; private over = false; private raf = 0
  /** The visitor touched something while waiting: sound may play, and the film starts by itself. */
  armed = false; quiet = false; private begin: (() => void) | null = null
  constructor(root: HTMLElement, q: URLSearchParams) {
    const canvas = document.createElement('canvas'); canvas.setAttribute('aria-hidden', 'true'); this.line = h('p.doing', { role: 'status' })
    this.gate = h('p.gate.off', null, h('button', { type: 'button', onclick: () => this.go(false) }, 'Begin with the bells'), h('button', { type: 'button', onclick: () => this.go(true) }, 'Begin in silence'))
    this.el = h('section.loading', { 'aria-label': 'Loading' }, canvas, h('h1.title', null, 'Far Above'), this.line, this.gate); root.append(this.el)
    const st = q.get('ui') ?? ''; if (st.startsWith('loading')) this.hold = +(st.split(':')[1] ?? .5)
    if ('transferControlToOffscreen' in canvas && !q.has('noworker')) { try { this.work = new Worker(new URL('./etching.ts', import.meta.url), { type: 'module' }); this.work.onerror = e => console.error('[loading picture]', e.message, e.filename, e.lineno); const o = canvas.transferControlToOffscreen(); this.work.postMessage({ canvas: o, still: calm() }, [o]) } catch { this.work = null } }
    if (!this.work) { this.own = new Etching(canvas); this.own.still = calm(); const loop = (t: number) => { if (this.over) return; this.own!.draw(t); this.raf = requestAnimationFrame(loop) }; this.raf = requestAnimationFrame(loop) }
    this.size(); addEventListener('resize', this.size); addEventListener('keydown', this.arm); this.el.addEventListener('pointerdown', this.arm)
    fetch('/data/skyline.json').then(r => r.json()).then((d: Skyline) => { this.send({ data: d }); this.tell() }).catch(() => {}); this.tell()
  }
  private send(m: any): void { if (this.work) this.work.postMessage(m); else if (this.own) { const o = this.own; if (m.size) o.size(...(m.size as [number, number, number, number])); if (m.data) o.load(m.data); if (m.goal !== undefined) o.goal = m.goal } }
  private size = (): void => { this.send({ size: [innerWidth, innerHeight, Math.min(2, devicePixelRatio), fit(FIRST.fov)] }) }
  private arm = (e: Event): void => { if (this.begin) { if (e instanceof KeyboardEvent && (e.key === 'Enter' || e.key === ' ') && !(e.target instanceof HTMLButtonElement)) this.go(false); return } this.armed = true }
  expect(ids: string[]): void { for (const i of ids) if (!this.parts.has(i)) this.parts.set(i, 0); this.tell() }
  progress(id: string, f: number): void { this.parts.set(id, Math.max(this.parts.get(id) ?? 0, clamp(f, 0, 1))); this.tell() }
  get done(): number { if (this.hold !== null) return this.hold; const a = [...this.parts.values()]; return a.length ? a.reduce((s, v) => s + v, 0) / a.length : 0 }
  fail(m: string): void { this.line.textContent = m; this.el.classList.add('failed') }
  private tell(): void { this.send({ goal: this.done }); if (this.el.classList.contains('failed')) return; const now = [...this.parts].filter(([k, v]) => v < 1 && DOING[k]).sort((a, b) => b[1] - a[1])[0]; if (now) this.line.textContent = DOING[now[0]] }

  /** The world is ready. Waits for a touch, because browsers keep the bells silent until there is one. */
  async invite(): Promise<void> { this.send({ goal: 1 }); await wait(this.armed ? 500 : 900); show(this.line, false); if (this.armed) return; show(this.gate, true); await new Promise<void>(ok => { this.begin = ok }) }
  private go(quiet: boolean): void { this.quiet = quiet; const b = this.begin; this.begin = null; show(this.gate, false); b?.() }
  /** Fades the drawing out over the picture that has taken its place. */
  async gone(ms = 1600): Promise<void> { if (this.over) return; removeEventListener('keydown', this.arm); removeEventListener('resize', this.size); this.el.style.transitionDuration = `${ms}ms`; this.el.classList.add('off'); this.el.inert = true; await wait(ms); this.over = true; cancelAnimationFrame(this.raf); this.work?.postMessage({ stop: true }); this.el.remove() }
}
