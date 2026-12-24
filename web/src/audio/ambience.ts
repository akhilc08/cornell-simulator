// The air of the place, all synthesised: wind, leaves, water, insects, birds, voices, footsteps.
// Nothing here is a recording. Each voice is placed in the world and heard from where the visitor stands.
import type { Host, Season, Surface } from '../ui/host'
import { treads } from '../core/treads'

const clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v)), ss = (a: number, b: number, v: number) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t) }
interface Layer { gain: GainNode; pan: StereoPannerNode; tone?: BiquadFilterNode; target: number }

export class Ambience {
  private noise: AudioBuffer; private brown: AudioBuffer; private L: Record<string, Layer> = {}
  private creek: Float32Array | null = null; private falls: [number, number, number][] = []
  private t = 0; private slow = 0; private next = { crow: 6, robin: 3, voice: 1, cardinal: 9 }; private foot = 0; private gust = .4
  constructor(private ac: AudioContext, private out: AudioNode, private wet: AudioNode, private host: Host) {
    const mk = (brown: boolean) => { const b = ac.createBuffer(2, ac.sampleRate * 7, ac.sampleRate); for (let c = 0; c < 2; c++) { const d = b.getChannelData(c); let l = 0; for (let i = 0; i < d.length; i++) { const w = Math.random() * 2 - 1; l = brown ? (l + .022 * w) / 1.022 : w; d[i] = brown ? l * 3.4 : w * .5 } const x = ac.sampleRate; for (let i = 0; i < x; i++) { const k = i / x; d[i] = d[i] * k + d[d.length - x + i] * (1 - k) } } return b }
    this.noise = mk(false); this.brown = mk(true); this.feet = ac.createGain(); this.feet.connect(out)
    this.layer('wind', this.brown, 'lowpass', 420, .5); this.layer('whistle', this.noise, 'bandpass', 620, 2.4); this.layer('leaves', this.noise, 'highpass', 2600, .4); this.layer('dry', this.noise, 'bandpass', 5200, .8)
    this.layer('water', this.noise, 'bandpass', 900, .35); this.layer('rush', this.brown, 'lowpass', 900, .3); this.layer('hiss', this.noise, 'highpass', 3400, .3); this.layer('rain', this.noise, 'bandpass', 3000, .25); this.layer('town', this.brown, 'lowpass', 160, .4)
    this.crickets(); this.layer('tyres', this.noise, 'bandpass', 500, .5); this.layer('air', this.brown, 'lowpass', 500, .3)
    // The scooter's hub motor: a soft whine with its overtone, both as high as the wheel is quick.
    const mix = ac.createGain(), tone = ac.createBiquadFilter(); mix.gain.value = 0; tone.type = 'lowpass'; tone.frequency.value = 400; tone.Q.value = .6; tone.connect(mix).connect(this.out)
    const o = ([['triangle', 1], ['sawtooth', .22], ['sine', .5]] as const).map(([type, g]) => { const s = ac.createOscillator(), v = ac.createGain(); s.type = type; s.frequency.value = 60; v.gain.value = g; s.connect(v).connect(tone); s.start(); return s }); this.motor = { o, mix, tone }
  }
  /** All footsteps go through here. */ readonly feet: GainNode
  private motor: { o: OscillatorNode[]; mix: GainNode; tone: BiquadFilterNode }
  private ride(): void {
    const w = this.host.wheels?.() ?? null, v = w?.v ?? 0, t = this.ac.currentTime, M = this.motor, f = 70 + v * 36, load = Math.min(1, Math.max(0, w?.push ?? 0) / 6), on = Math.min(1, v / 1.2)
    M.o.forEach((o, i) => o.frequency.setTargetAtTime(f * [1, 2.01, 5.98][i], t, .05)); M.tone.frequency.setTargetAtTime(260 + f * (1.6 + 1.6 * load), t, .06); M.mix.gain.setTargetAtTime(w ? on * (.018 + .012 * Math.min(1, v / 16.7) + .03 * load) : 0, t, w ? .06 : .12)
    const k = Math.min(1, v / 16.7), T = this.L.tyres, A = this.L.air; T.gain.gain.setTargetAtTime(w && !w.air ? .07 * k : 0, t, .06); T.tone!.frequency.setTargetAtTime(420 + 900 * k, t, .1); A.gain.gain.setTargetAtTime(.34 * k * k, t, .15); A.tone!.frequency.setTargetAtTime(300 + 900 * k, t, .15)
  }
  setWater(creeks: number[][], falls: [number, number, string][]): void {
    const p: number[] = []; for (const c of creeks) for (let i = 0; i + 3 < c.length; i += 2) { const n = Math.max(1, Math.round(Math.hypot(c[i + 2] - c[i], c[i + 3] - c[i + 1]) / 12)); for (let k = 0; k < n; k++) p.push(c[i] + (c[i + 2] - c[i]) * k / n, c[i + 1] + (c[i + 3] - c[i + 1]) * k / n) }
    this.creek = Float32Array.from(p); const big: Record<string, number> = { 'Ithaca Falls': 2.6, 'Triphammer Falls': 1.7, 'Horseshoe Falls': 1.1, 'Rocky Falls': 1 }; this.falls = falls.map(f => [f[0], f[1], big[f[2]] ?? .7])
  }
  private layer(name: string, buf: AudioBuffer, type: BiquadFilterType, f: number, q: number) {
    const s = this.ac.createBufferSource(), tone = this.ac.createBiquadFilter(), gain = this.ac.createGain(), pan = this.ac.createStereoPanner()
    s.buffer = buf; s.loop = true; s.playbackRate.value = .93 + Math.random() * .14; tone.type = type; tone.frequency.value = f; tone.Q.value = q; gain.gain.value = 0; s.connect(tone).connect(gain).connect(pan).connect(this.out); s.start(0, Math.random() * 5); this.L[name] = { gain, pan, tone, target: 0 }
  }
  private async crickets(): Promise<void> {
    // Snowy tree crickets chirp together, about 2.5 a second on a mild night; field crickets fill the gaps.
    const sr = this.ac.sampleRate, b = this.ac.createBuffer(2, sr * 8, sr)
    for (let v = 0; v < 9; v++) { await new Promise(r => setTimeout(r, 60)); /* one voice at a time: 100 ms of sums at the first key press were felt */ const f = v < 5 ? 2850 + v * 38 : 4300 + v * 90, rate = v < 5 ? 2.5 : 1.55 + v * .09, pulses = v < 5 ? 8 : 3, l = Math.random(), off = v < 5 ? Math.random() * .03 : Math.random(), g = v < 5 ? .1 : .045, n = Math.round(8 * rate)
      for (let k = 0; k < n; k++) for (let p = 0; p < pulses; p++) { const t0 = (k / n) * 8 + off + p * (v < 5 ? .021 : .034), dur = v < 5 ? .014 : .02; for (let i = 0; i < dur * sr; i++) { const j = (Math.floor(t0 * sr) + i) % b.length, e = Math.sin(Math.PI * i / (dur * sr)), s = Math.sin(2 * Math.PI * f * i / sr) * e * g; b.getChannelData(0)[j] += s * (1 - l * .8); b.getChannelData(1)[j] += s * (.2 + l * .8) } } }
    const s = this.ac.createBufferSource(), gain = this.ac.createGain(), pan = this.ac.createStereoPanner(); s.buffer = b; s.loop = true; gain.gain.value = 0; s.connect(gain).connect(pan).connect(this.out); s.start(); this.L.crickets = { gain, pan, target: 0 }
  }
  /** Bearing and distance of a point as pan and loudness from where the visitor stands. */
  private place(e: number, n: number, z: number) { const p = this.host.pose(), dx = e - p.e, dy = n - p.n, dz = z - p.z, d = Math.hypot(dx, dy, dz), b = Math.atan2(dx, dy) - p.heading * Math.PI / 180; return { d, pan: Math.sin(b) * clamp(d / 12) * .85, back: Math.cos(b) < 0 } }

  update(dt: number): void {
    const h = this.host, p = h.pose(), season = h.season(), hour = h.hour(), alt = h.sunAt(hour).alt, w = h.weather(), above = Math.max(0, p.z - h.groundAt(p.e, p.n)); this.t += dt
    const snow = season === 'winter' || w === 'snow' ? 1 : 0, leaf = { spring: .7, summer: 1, autumn: .8, winter: .06 }[season], night = 1 - ss(-6, 3, alt), hush = snow ? .45 : 1
    this.gust += ((.34 + .3 * Math.sin(this.t * .11) * Math.sin(this.t * .037 + 1) + (Math.sin(this.t * .43) * .14)) * (w === 'rain' ? 1.3 : 1) - this.gust) * Math.min(1, dt * .8); const g = clamp(this.gust, .08, 1), high = ss(12, 160, above)
    if (!this.host) return; this.ride()
    const set = (k: string, v: number, pan?: number, f?: number) => { const l = this.L[k]; if (!l) return; /* the crickets are still being computed */ l.gain.gain.setTargetAtTime(v, this.ac.currentTime, .35); if (pan !== undefined) l.pan.pan.setTargetAtTime(pan, this.ac.currentTime, .3); if (f && l.tone) l.tone.frequency.setTargetAtTime(f, this.ac.currentTime, .4) }
    set('wind', (.05 + .2 * g) * (.6 + high) * hush, 0, 240 + 420 * g + 300 * high); set('whistle', (snow ? .02 : .006) * g * g * (1 + 2 * high), Math.sin(this.t * .2) * .4, 480 + 300 * g)
    const near = 1 - ss(20, 150, above); set('leaves', .055 * leaf * g * near * (season === 'autumn' ? .5 : 1) * hush, Math.sin(this.t * .07) * .3); set('dry', season === 'autumn' ? .05 * g * g * near : 0, Math.cos(this.t * .09) * .4)
    set('rain', w === 'rain' ? .12 * near : 0); set('town', .1 * (1 - .5 * night) * (snow ? .5 : 1)); set('crickets', (season === 'summer' ? 1 : season === 'autumn' ? .45 : 0) * ss(.3, .9, night) * .5 * near * (w === 'rain' ? .1 : 1))
    this.slow -= dt; if (this.slow <= 0) { this.slow = .2; this.water(p, snow) }
    const day = 1 - night, walking = above < 6
    this.tread(p, snow, walking)
    for (const k of Object.keys(this.next) as (keyof typeof this.next)[]) this.next[k] -= dt
    if (this.next.crow <= 0) { this.next.crow = 9 + Math.random() * 22; if (day > .3 && near > .2) this.crow(season === 'winter' || season === 'autumn' ? 1 : .5) }
    if (this.next.robin <= 0) { this.next.robin = 2.4 + Math.random() * 3; if (season === 'spring' && near > .2 && alt > -7 && w !== 'rain') this.robin(alt < 14 ? 1 : .4) }
    if (this.next.cardinal <= 0) { this.next.cardinal = 12 + Math.random() * 16; if (day > .5 && near > .2 && (season === 'spring' || season === 'summer')) this.cardinal() }
    if (this.next.voice <= 0) { this.next.voice = .12 + Math.random() * .5; const q = this.place(0, -110, 247), busy = ss(7.5, 10, hour) * (1 - ss(17, 21.5, hour)) * (w === 'rain' ? .25 : 1) * (snow ? .5 : 1); if (busy > .05 && q.d < 260) this.voice(q.pan, busy * (1 - ss(15, 260, q.d)), q.d) }
  }
  private water(p: { e: number; n: number; z: number }, snow: number) {
    let cd = 1e9, cx = 0, cy = 0; const c = this.creek; if (!c) return
    for (let i = 0; i < c.length; i += 2) { const d = (c[i] - p.e) ** 2 + (c[i + 1] - p.n) ** 2; if (d < cd) { cd = d; cx = c[i]; cy = c[i + 1] } }
    const zc = this.host.groundAt(cx, cy), q = this.place(cx, cy, zc), ice = snow ? .45 : 1, cg = 1 / (1 + (q.d / 26) ** 1.7)
    let fg = 0, fp = 0, fw = 0, fd = 1e9; for (const f of this.falls) { const r = this.place(f[0], f[1], this.host.groundAt(f[0], f[1])), v = f[2] / (1 + (r.d / 34) ** 1.8); fg += v; fp += r.pan * v; fw += v; fd = Math.min(fd, r.d) }
    const pan = fw ? fp / fw : 0, now = this.ac.currentTime, s = (k: string, v: number, pn: number, f?: number) => { this.L[k].gain.gain.setTargetAtTime(v, now, .5); this.L[k].pan.pan.setTargetAtTime(pn, now, .4); if (f) this.L[k].tone!.frequency.setTargetAtTime(f, now, .5) }
    s('water', .16 * cg * ice + .1 * fg * ice, q.pan * .7, 700 + 900 * cg); s('rush', .5 * fg * ice, pan * .8, 350 + 1400 / (1 + fd / 40)); s('hiss', .07 * fg * ice / (1 + fd / 60), pan * .8)
  }
  private burst(dur: number, type: BiquadFilterType, f: number, q: number, g: number, pan = 0, attack = .004, delay = 0) {
    const s = this.ac.createBufferSource(), b = this.ac.createBiquadFilter(), a = this.ac.createGain(), p = this.ac.createStereoPanner(), t = this.ac.currentTime + .012 + delay; /* a moment ahead: what is asked for in the past begins with a click */ s.buffer = this.noise; a.gain.value = 0; b.type = type; b.frequency.value = f; b.Q.value = q; p.pan.value = pan; a.gain.setValueAtTime(0, t); a.gain.linearRampToValueAtTime(g, t + attack); a.gain.exponentialRampToValueAtTime(1e-4, t + dur); a.gain.linearRampToValueAtTime(0, t + dur + .01); s.connect(b).connect(a).connect(p).connect(this.feet); s.start(t, Math.random() * 6, dur + .05)
  }
  /** Each shoe that came down since the last picture: the visitor's own, and quietly those of whoever is near. */
  private tread(p: { e: number; n: number; z: number }, snow: number, walking: boolean): void {
    const now = performance.now(); let n = 0; for (const s of treads.splice(0)) {
      if (!walking || now - s.at > 150) continue; const surf = this.host.surfaceAt(s.x, -s.z); if (s.own) { this.foot ^= 1; this.step(surf, snow, 1.5 * (s.land ? 1.7 : .75 + .13 * Math.min(4, s.v)) * (.88 + Math.random() * .24), this.foot ? .1 : -.1); continue }
      const d = Math.hypot(s.x - p.e, -s.z - p.n, s.y + 1.5 - p.z); if (d > 11 || ++n > 3) continue; this.step(surf, snow, .9 * (s.land ? 1.6 : .8 + .1 * Math.min(4, s.v)) / (1 + (d / 3) ** 1.6), this.place(s.x, -s.z, s.y).pan, true)
    }
  }
  /** far: only the body of the sound, without its fine crackle. */
  private step(surf: Surface, snow: number, v: number, pan: number, far = false): void {
    const s = snow && surf !== 'wood' && surf !== 'water' ? 'snow' : surf
    if (s === 'snow') { for (let i = 0; i < (far ? 3 : 7); i++) this.burst(.05, 'bandpass', 1300 + Math.random() * 1500, 1.6, .045 * v, pan, .006, i * .019 + Math.random() * .01) }
    else if (s === 'grass') { this.burst(.13, 'bandpass', 900, .5, .05 * v, pan, .02); this.burst(.1, 'highpass', 3800, .4, .016 * v, pan, .02, .03); if (this.host.season() === 'autumn' && this.host.weather() !== 'rain') for (let i = 0; i < (far ? 2 : 5); i++) this.burst(.03, 'bandpass', 3000 + Math.random() * 3200, 1.4, .05 * v, pan, .002, Math.random() * .16) }
    else if (s === 'dirt') { this.burst(.09, 'lowpass', 520, .6, .13 * v, pan); for (let i = 0; i < (far ? 1 : 4); i++) this.burst(.025, 'bandpass', 2600 + Math.random() * 2400, 2, .035 * v, pan, .001, Math.random() * .1) }
    else if (s === 'wood') { this.burst(.12, 'lowpass', 210, 3, .5 * v, pan); this.burst(.02, 'bandpass', 1500, 1, .05 * v, pan, .001) }
    else if (s === 'water') this.burst(.3, 'bandpass', 700, .7, .12 * v, pan, .03)
    else { this.burst(.022, 'bandpass', 1900, .8, .17 * v, pan, .0015); this.burst(.07, 'lowpass', 300, .8, .2 * v, pan); if (!far) this.burst(.05, 'bandpass', 3200, .7, .04 * v, pan, .004, .085) }
  }
  private tone(fs: [number, number][], g: number, pan: number, wet = .5, type: OscillatorType = 'sine', delay = 0) {
    const o = this.ac.createOscillator(), a = this.ac.createGain(), p = this.ac.createStereoPanner(), w = this.ac.createGain(), t = this.ac.currentTime + delay, end = fs[fs.length - 1][0]; o.type = type; p.pan.value = pan; w.gain.value = wet; o.frequency.setValueAtTime(fs[0][1], t); for (const [dt, f] of fs) o.frequency.linearRampToValueAtTime(f, t + dt)
    a.gain.setValueAtTime(0, t); a.gain.linearRampToValueAtTime(g, t + end * .18); a.gain.setValueAtTime(g, t + end * .6); a.gain.linearRampToValueAtTime(0, t + end); o.connect(a).connect(p); p.connect(this.out); p.connect(w).connect(this.wet); o.start(t); o.stop(t + end + .02)
  }
  private robin(v: number) { const pan = Math.random() * 1.4 - .7, n = 3 + Math.floor(Math.random() * 4); let t = 0; for (let i = 0; i < n; i++) { const f = 2000 + Math.random() * 900, up = Math.random() > .5 ? 1 : -1; this.tone([[0, f], [.07, f + up * 520], [.15, f - up * 260], [.24, f + up * 330]], .022 * v, pan, .7, 'sine', t); t += .33 + Math.random() * .14 } }
  private cardinal() { const pan = Math.random() * 1.4 - .7; for (let i = 0; i < 4; i++) this.tone([[0, 3900], [.16, 2300], [.27, 1950]], .016, pan, .8, 'sine', i * .36) }
  private crow(v: number) {
    const pan = Math.random() * 1.6 - .8, n = 2 + Math.floor(Math.random() * 3), far = .4 + Math.random() * .6
    for (let i = 0; i < n; i++) { const t = this.ac.currentTime + i * (.42 + Math.random() * .06), o = this.ac.createOscillator(), m = this.ac.createOscillator(), mg = this.ac.createGain(), f = this.ac.createBiquadFilter(), a = this.ac.createGain(), p = this.ac.createStereoPanner(), w = this.ac.createGain(), b = 520 + Math.random() * 50; o.type = 'sawtooth'; o.frequency.setValueAtTime(b, t); o.frequency.linearRampToValueAtTime(b * 1.12, t + .07); o.frequency.linearRampToValueAtTime(b * .8, t + .27); m.frequency.value = 74 + Math.random() * 14; mg.gain.value = 130; m.connect(mg).connect(o.frequency); f.type = 'bandpass'; f.frequency.value = 1550; f.Q.value = 1.3; p.pan.value = pan; w.gain.value = 1; a.gain.setValueAtTime(0, t); a.gain.linearRampToValueAtTime(.034 * v * far, t + .03); a.gain.setValueAtTime(.03 * v * far, t + .17); a.gain.linearRampToValueAtTime(0, t + .29); o.connect(f).connect(a).connect(p); p.connect(this.out); p.connect(w).connect(this.wet); o.start(t); m.start(t); o.stop(t + .31); m.stop(t + .31) }
  }
  /** A syllable of far-off talk: a buzzy source through two vowel resonances, too distant to make out. */
  private voice(pan: number, v: number, d: number) {
    const t = this.ac.currentTime + Math.random() * .1, o = this.ac.createOscillator(), a = this.ac.createGain(), p = this.ac.createStereoPanner(), lp = this.ac.createBiquadFilter(), w = this.ac.createGain(), f0 = Math.random() > .5 ? 105 + Math.random() * 45 : 185 + Math.random() * 70, V = [[700, 1200], [400, 1900], [500, 900], [320, 2200], [600, 1700]][Math.floor(Math.random() * 5)], dur = .11 + Math.random() * .17
    o.type = 'sawtooth'; o.frequency.setValueAtTime(f0 * (1 + Math.random() * .12), t); o.frequency.linearRampToValueAtTime(f0 * .9, t + dur); lp.type = 'lowpass'; lp.frequency.value = 2600 / (1 + d / 90); p.pan.value = clamp(pan + (Math.random() - .5) * .5, -1, 1); w.gain.value = .5; a.gain.setValueAtTime(0, t); a.gain.linearRampToValueAtTime(.03 * v * (.5 + Math.random()), t + dur * .3); a.gain.linearRampToValueAtTime(0, t + dur)
    for (const f of V) { const b = this.ac.createBiquadFilter(); b.type = 'bandpass'; b.frequency.value = f; b.Q.value = 7; o.connect(b).connect(a) } a.connect(lp).connect(p); p.connect(this.out); p.connect(w).connect(this.wet); o.start(t); o.stop(t + dur + .02)
  }
}
export type { Season }
