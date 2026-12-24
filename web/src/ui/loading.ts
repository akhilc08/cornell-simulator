// What is on screen before the world is: a soft picture of the first view (in index.html, so it is there before any script) and a small bar in the lower middle, as long as the work done.
import { clamp, wait } from './dom'

export class Loading {
  private el = document.getElementById('cover')!; private line = this.el.querySelector('i') as HTMLElement; private word = this.el.querySelector('p') as HTMLElement; private parts = new Map<string, number>(); private shown = 0; private over = false
  expect(ids: string[]): void { for (const i of ids) if (!this.parts.has(i)) this.parts.set(i, 0) }
  /** The engine's own count (megabytes and parts, 0 to 1) takes over from the count of parts. */
  follow(f: () => number): void { this.count = f; const go = () => { if (this.over) return; this.draw(.03 + .97 * clamp(f(), 0, 1)); requestAnimationFrame(go) }; go() }
  private count: (() => number) | null = null
  progress(id: string, f: number): void { if (this.count) return; this.parts.set(id, Math.max(this.parts.get(id) ?? 0, clamp(f, 0, 1))); const a = [...this.parts.values()]; this.draw(.96 * a.reduce((s, v) => s + v, 0) / a.length) }
  /** Never goes back. */
  private draw(f: number): void { if (f <= this.shown) return; this.shown = f; this.line.style.transform = `scaleX(${f.toFixed(4)})` }
  fail(m: string): void { this.word.textContent = m; this.el.classList.add('failed') }
  async gone(ms = 900): Promise<void> { if (this.over) return; this.over = true; this.draw(1); this.el.style.transitionDuration = `${ms}ms`; this.el.classList.add('gone'); await wait(ms + 60); this.el.remove() }
}
