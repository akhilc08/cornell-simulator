import type { Host } from '../ui/host'
import { Ambience } from './ambience'
import { Chime, clockStrikes, KEYS } from './bells'
import { impulse } from './space'
import { CREEKS, FALLS } from './water-data'
import { TUNES, unroll } from './tunes'
export { KEYS, TUNES }

const TOWER = { e: 0, n: 0, z: 289 }

/** All sound. Browsers keep it silent until the visitor touches something: call wake() from that event. */
export class Sound {
  private ac: AudioContext | null = null; private master!: GainNode; private bellGain!: GainNode; private bellTone!: BiquadFilterNode; private bellPan!: StereoPannerNode; private bellDelay!: DelayNode; private bellWet!: GainNode
  chime: Chime | null = null; private air: Ambience | null = null; private host: Host | null = null; private lastQ = -1; on = true; clock = true; close = false
  onStrike: (key: string) => void = () => {}
  get awake() { return this.ac?.state === 'running' }
  /** Everything but the sound itself: the hall, the noises, the filters. A browser allows that before the first touch, and 100 to 200 ms of sums are not felt behind the loading picture. */
  prepare(): void {
    if (!this.ac) {
      const ac = this.ac = new AudioContext({ latencyHint: 'playback' }), lim = ac.createDynamicsCompressor(); lim.threshold.value = -9; lim.ratio.value = 6; lim.attack.value = .004; lim.release.value = .3
      this.master = ac.createGain(); this.master.gain.value = this.on ? 1 : 0; this.master.connect(lim).connect(ac.destination)
      const conv = ac.createConvolver(), ir = impulse(ac.sampleRate, []), b = ac.createBuffer(2, ir[0].length, ac.sampleRate); b.copyToChannel(ir[0], 0); b.copyToChannel(ir[1], 1); conv.normalize = false; conv.buffer = b; conv.connect(this.master)
      this.bellGain = ac.createGain(); this.bellTone = ac.createBiquadFilter(); this.bellTone.type = 'lowpass'; this.bellTone.Q.value = .3; this.bellPan = ac.createStereoPanner(); this.bellDelay = ac.createDelay(8); this.bellWet = ac.createGain()
      this.bellDelay.connect(this.bellTone).connect(this.bellGain).connect(this.bellPan).connect(this.master); this.bellTone.connect(this.bellWet).connect(conv)
      this.chime = new Chime(ac, this.bellDelay); this.chime.onStrike = k => this.onStrike(k); if (this.host) this.start()
    }
  }
  async wake(): Promise<void> { this.prepare(); await this.ac!.resume().catch(() => {}) }
  attach(host: Host): void { this.host = host; if (this.ac) this.start() }
  private start() { if (this.air || !this.host || !this.ac) return; const wet = this.ac.createGain(); wet.gain.value = .5; wet.connect(this.bellWet); this.air = new Ambience(this.ac, this.master, wet, this.host); this.air.setWater(CREEKS, FALLS) }
  setOn(v: boolean): void { this.on = v; if (this.ac) this.master.gain.setTargetAtTime(v ? 1 : 0, this.ac.currentTime, .25) }
  update(dt: number): void {
    const ac = this.ac; if (!ac || ac.state !== 'running' || !this.host) return
    const p = this.host.pose(), dx = TOWER.e - p.e, dy = TOWER.n - p.n, d = this.close ? 24 : Math.hypot(dx, dy, TOWER.z - p.z), b = Math.atan2(dx, dy) - p.heading * Math.PI / 180, t = ac.currentTime
    this.bellGain.gain.setTargetAtTime(1.15 / (1 + (d / 95) ** 1.15), t, .2); this.bellWet.gain.setTargetAtTime(.5 / (1 + (d / 420) ** .9), t, .2); this.bellTone.frequency.setTargetAtTime(1100 + 11000 / (1 + d / 260), t, .2); this.bellPan.pan.setTargetAtTime(this.close ? 0 : Math.sin(b) * Math.min(1, d / 40) * .7, t, .15)
    if (Math.abs(this.bellDelay.delayTime.value - d / 343) > .02) this.bellDelay.delayTime.setTargetAtTime(Math.min(7.5, d / 343), t, .6)
    this.air?.update(dt)
    const h = this.host.hour(), q = Math.floor(h * 4 + 1e-6); if (this.lastQ >= 0 && q === this.lastQ + 1 && this.clock && !this.chime!.playing) this.strikeClock(q % 4, Math.floor(q / 4)); this.lastQ = q
  }
  strikeClock(quarter: number, hour: number): void { const s = clockStrikes(quarter, hour); this.chime?.play('clock', s, s[s.length - 1].t + 2) }
  /** Softly from the tower, for whoever is out on the quad: the quarter's two strokes, or the full hour. Nothing if the sound is off or a bell still rings. */
  tower(hour: number, full: boolean): void {
    const c = this.chime; if (!this.on || !this.awake || !c || c.playing) return
    const s = clockStrikes(full ? 0 : 1, Math.floor(hour + 1e-6)).map(x => ({ ...x, v: x.v * (x.key === 'C' ? .42 : .72) })); c.play('clock', s, s[s.length - 1].t + 2)
  }
  /** The bells the clock needs, made ahead of time and off the main thread. */
  tune(): void { void this.chime?.cast(['C', 'F', 'A', 'c']) }
  toll(): void { this.chime?.strike('C', .95) }
  play(id: string, done?: () => void): void { const t = TUNES.find(x => x.id === id); if (!t || !this.chime) return; const u = unroll(t); this.chime.play(id, u.strikes, u.length + 3, { done }) }
  stop(): void { this.chime?.stop() }
}
