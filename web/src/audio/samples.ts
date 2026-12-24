// Loads the recorded beds, birds and footfalls when they are first wanted. Beds are decoded at a lower rate to save memory.
import META from './files/index.json'

const URLS = import.meta.glob('./files/*.mp3', { query: '?url', import: 'default', eager: true }) as Record<string, string>
interface Meta { loop?: [number, number]; rate?: number; mark?: number; items?: Record<string, [number, number][]> }
export interface Clip { buffer: AudioBuffer; offset: number; duration: number }

export class Samples {
  private got = new Map<string, AudioBuffer>(); private asked = new Map<string, Promise<AudioBuffer | null>>(); private shift = new Map<string, number>(); private last = new Map<string, number>()
  constructor(private ac: BaseAudioContext) {}
  meta(name: string): Meta { return (META as Record<string, Meta>)[name] ?? {} }
  get(name: string): AudioBuffer | null { const b = this.got.get(name); if (!b) void this.load(name); return b ?? null }
  load(name: string): Promise<AudioBuffer | null> {
    let p = this.asked.get(name); if (p) return p
    p = (async () => {
      const url = URLS[`./files/${name}.mp3`]; if (!url) return null
      for (let k = 0; k < 3; k++) try {
        const data = await fetch(url).then(r => { if (!r.ok) throw new Error(String(r.status)); return r.arrayBuffer() }); let b: AudioBuffer | null = null; const rate = this.meta(name).rate
        if (rate) try { b = await new OfflineAudioContext(2, 128, rate).decodeAudioData(data.slice(0)) } catch { b = null }
        b ??= await this.ac.decodeAudioData(data)
        const mark = this.meta(name).mark; if (mark !== undefined) { const d = b.getChannelData(0), n = Math.floor(b.sampleRate * (mark + .15)); let at = 0; for (let i = 1; i < n; i++) if (Math.abs(d[i]) > Math.abs(d[at])) at = i; this.shift.set(name, at / b.sampleRate - mark) }   // what the codec added in front
        this.got.set(name, b); return b
      } catch (e) { await new Promise(r => setTimeout(r, 1500 * (k + 1))); if (k === 2) console.warn('[sound]', name, e) }
      this.asked.delete(name); return null
    })()
    this.asked.set(name, p); return p
  }
  /** One of several takes, never the same twice running. */
  clip(pack: string, kind: string): Clip | null {
    const buffer = this.get(pack), list = this.meta(pack).items?.[kind]; if (!buffer || !list?.length) return null
    const key = pack + kind, was = this.last.get(key) ?? -1; let i = Math.floor(Math.random() * list.length); if (i === was) i = (i + 1) % list.length; this.last.set(key, i)
    return { buffer, offset: list[i][0] + (this.shift.get(pack) ?? 0), duration: list[i][1] }
  }
  /** Forget a bed that has not been heard for a while. */
  drop(name: string): void { this.got.delete(name); this.asked.delete(name) }
}
