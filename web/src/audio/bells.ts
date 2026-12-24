// Plays the bells: strokes, tunes, the clock. The sound of a bell itself is made in bell-render.ts.
import { KEYS, LOW, MID, renderBell, type BellSound } from './bell-render'
import type { Strike } from './tunes'
export { KEYS }

interface Bufs { low: AudioBuffer; mid: AudioBuffer; top: AudioBuffer }
interface Playing { id: string; t0: number; strikes: Strike[]; k: number; length: number; lines: number[]; line: number; done?: () => void; onLine?: (i: number) => void }

export class Chime {
  private bufs = new Map<number, Bufs>(); private live = new Set<{ s: AudioBufferSourceNode[]; g: GainNode; at: number }>(); private worker: Worker | null = null; private waiting = new Map<number, (() => void)[]>()
  private now: Playing | null = null; private bell: { at: number; key: string }[] = []; private timer = 0
  /** Seconds the sound needs to reach the listener, taken when a bell is struck. Zero at the console. */
  travel = 0
  onStrike: (key: string) => void = () => {}
  constructor(private ac: BaseAudioContext, private out: AudioNode, private o: { worker?: boolean; tail?: number } = {}) {
    if (o.worker !== false && typeof Worker !== 'undefined') try { this.worker = new Worker(new URL('./bell-worker.ts', import.meta.url), { type: 'module' }); this.worker.onmessage = e => { this.store(e.data.i, e.data.sound); for (const f of this.waiting.get(e.data.i) ?? []) f(); this.waiting.delete(e.data.i) }; this.worker.onerror = () => { this.worker = null; for (const [i, w] of this.waiting) { this.store(i, renderBell(i, this.ac.sampleRate, this.o.tail)); for (const f of w) f() } this.waiting.clear() } } catch { this.worker = null }
  }
  get playing(): string | null { return this.now?.id ?? null }
  private store(i: number, s: BellSound) { const b = (d: Float32Array<ArrayBuffer>, sr: number) => { const x = this.ac.createBuffer(1, d.length, sr); x.copyToChannel(d, 0); return x }; this.bufs.set(i, { low: b(s.low, LOW), mid: b(s.mid, MID), top: b(s.top, this.ac.sampleRate) }) }
  /** Cast these bells (all, if none are named). Done off the main thread; resolves when they can sound. */
  async cast(keys: string[] = KEYS): Promise<void> {
    await Promise.all([...new Set(keys)].map(k => KEYS.indexOf(k)).filter(i => i >= 0 && !this.bufs.has(i)).map(i => new Promise<void>(ok => {
      const w = this.waiting.get(i); if (w) { w.push(ok); return }
      if (!this.worker) { this.store(i, renderBell(i, this.ac.sampleRate, this.o.tail)); ok(); return }
      this.waiting.set(i, [ok]); this.worker.postMessage({ i, rate: this.ac.sampleRate, tail: this.o.tail ?? 1 })
    })))
  }
  strike(key: string, v = .8, at = this.ac.currentTime): void {
    const i = KEYS.indexOf(key), b = this.bufs.get(i); if (i < 0) return
    if (!b) { void this.cast([key]).then(() => this.strike(key, v, Math.max(at, this.ac.currentTime))); return }
    v = Math.max(.02, Math.min(1, v)); at = Math.max(at, this.ac.currentTime); const g = this.ac.createGain(), when = at + this.travel; g.connect(this.out)
    const s = ([[b.low, v ** .9], [b.mid, v ** 1.1], [b.top, v ** 1.75 * 1.05]] as const).map(([buf, gain]) => { const n = this.ac.createBufferSource(), a = this.ac.createGain(); n.buffer = buf; a.gain.value = gain; n.connect(a).connect(g); n.start(when); return n })
    const L = { s, g, at: when }; this.live.add(L); s[0].onended = () => { this.live.delete(L); g.disconnect() }
    this.bell.push({ at: when, key })
  }
  play(id: string, strikes: Strike[], length: number, o: { lines?: number[]; done?: () => void; onLine?: (i: number) => void; lead?: number } = {}): void {
    this.stop(); const p: Playing = { id, t0: 0, strikes, k: 0, length, lines: o.lines ?? [], line: -1, done: o.done, onLine: o.onLine }; this.now = p
    void this.cast(strikes.map(s => s.key)).then(() => { if (this.now !== p) return; p.t0 = this.ac.currentTime + (o.lead ?? .12); this.tick(); clearInterval(this.timer); this.timer = self.setInterval(() => this.tick(), 400) as unknown as number })
  }
  /** Feeds the next seconds of a tune to the audio clock and tells the picture what sounds now. Called every frame, and by a slow timer when the tab is in the background. */
  tick(): void {
    const t = this.ac.currentTime, p = this.now
    if (p?.t0) {
      while (p.k < p.strikes.length && p.t0 + p.strikes[p.k].t < t + 2.5) { const s = p.strikes[p.k++]; this.strike(s.key, s.v, p.t0 + s.t) }
      const heard = t - p.t0 - this.travel; while (p.line + 1 < p.lines.length && heard >= p.lines[p.line + 1]) { p.line++; p.onLine?.(p.line) }
      if (p.k >= p.strikes.length && heard > p.length) { this.now = null; clearInterval(this.timer); p.done?.() }
    }
    if (this.bell.length) { const due = this.bell.filter(b => b.at <= t); if (due.length) { this.bell = this.bell.filter(b => b.at > t); for (const b of due) this.onStrike(b.key) } }
  }
  /** Stops the tune. Strokes that have not sounded yet are taken back; bells that ring go on ringing. */
  stop(): void {
    clearInterval(this.timer); this.now = null; const t = this.ac.currentTime
    for (const L of this.live) if (L.at > t + .005) { for (const s of L.s) try { s.stop(t) } catch { /* not started */ } this.live.delete(L); L.g.disconnect() }
    this.bell = this.bell.filter(b => b.at <= t)
  }
  dispose(): void { this.stop(); this.worker?.terminate() }
}

/** What the clock strikes. Great bell (low C, the gift of Mary White, 1869) for the hours. Before it, eight strokes on the three bells a fourth, a sixth and an
 *  octave above it: F, A and c. That much is recorded (Carleton College, whose clock copies "the Cornell chime", with three bells at exactly these distances).
 *  Two strokes for each quarter gone by, falling, so that the full hour comes to rest on F. The order of the strokes is ours. */
export function clockStrikes(quarter: number, hour: number): Strike[] {
  const pairs = [['c', 'A'], ['A', 'F'], ['c', 'F'], ['A', 'F']], n = quarter === 0 ? 4 : quarter, out: Strike[] = []; let t = 0
  for (let i = 0; i < n; i++) { out.push({ t, key: pairs[i][0], v: .62 }, { t: t + 1.02, key: pairs[i][1], v: .57 }); t += 2.45 }
  if (quarter === 0) { t += 1.5; for (let h = 0; h < ((hour + 11) % 12) + 1; h++) { out.push({ t, key: 'C', v: .9 }); t += 2.7 } }
  return out
}
