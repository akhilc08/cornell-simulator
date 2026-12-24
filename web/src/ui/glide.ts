// Going somewhere, and holding the picture still while something is done behind it.
import type { App } from './app'
import type { Pose } from './host'
import { h, calm } from './dom'

export class Glide {
  private ghost = h<HTMLCanvasElement>('canvas.ghost.off'); el = h('div.glide', null, this.ghost)
  constructor(private app: App) {}
  /** A flight, or a dissolve for visitors who asked for less motion. */
  async move(p: Partial<Pose>): Promise<boolean> { if (!calm()) return this.app.host.travel(p); await this.grab(); this.app.host.setPose(p); await this.settled(); this.let(.7); return true }
  /** Call the result to let go. */
  async freeze(): Promise<() => void> { await this.grab(); return () => this.let(.25) }
  private let(s: number): void { this.ghost.style.transition = `opacity ${s}s linear, visibility ${s}s`; this.ghost.classList.add('off') }
  /** A few calm frames after a cut, so that nothing is seen loading. */
  private settled(): Promise<void> { return new Promise(ok => { let n = 0; const off = this.app.host.onFrame(dt => { n = dt < .06 ? n + 1 : 0; if (n >= 3) { off(); ok() } }); setTimeout(() => { off(); ok() }, 1500) }) }
  private grab(): Promise<void> { return new Promise(ok => { const done = () => { off(); clearTimeout(t); ok() }, t = setTimeout(done, 400), off = this.app.host.onFrame(() => { const c = this.app.host.canvas, g = this.ghost; g.width = c.width; g.height = c.height; g.getContext('2d')!.drawImage(c, 0, 0); g.style.transition = 'none'; g.classList.remove('off'); void g.offsetWidth; done() }) }) }
}
