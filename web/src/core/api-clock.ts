// Hour, season and weather. Each moves smoothly from what it is to what is asked for, and writes the shared globals on the way.
import * as THREE from 'three'
import type { Globals, Season } from './types'
import type { Weather } from '../ui/host'
import { SEASON_DATE, localDate, moonDirection, sunDirection } from './time'
import { clamp, lerp, smooth, smoother } from './controls/rig'

export const SEASONS: Season[] = ['spring', 'summer', 'autumn', 'winter']
export const WEATHERS: Weather[] = ['clear', 'fair', 'overcast', 'mist', 'rain', 'snow']
export const LEAF: Record<Season, number> = { spring: 0.75, summer: 1, autumn: 0.9, winter: 0 }
export const SNOW: Record<Season, number> = { spring: 0, summer: 0, autumn: 0, winter: 0.85 }
const WET: Record<Weather, number> = { clear: 0, fair: 0, overcast: 0.04, mist: 0.22, rain: 1, snow: 0.12 }
const WIND: Record<Weather, number> = { clear: 0.55, fair: 0.75, overcast: 0.9, mist: 0.12, rain: 1.2, snow: 0.7 }

interface Tween { t: number; T: number; from: number[]; to: number[] }

export class Clock {
  hour = 16.9
  season: Season = 'autumn'
  weather = { now: 'fair' as Weather, mix: { clear: 0, fair: 1, overcast: 0, mist: 0, rain: 0, snow: 0 } as Record<Weather, number> }
  /** Campus seconds that pass in a real second. 0 = the hour stands still. */
  rate = 0
  onChange: (what: 'time' | 'season' | 'weather', v: any) => void = () => {}
  private h: Tween | null = null
  private n: Tween | null = null
  /** Snow that lies when it is winter, 0..1. 0 = late winter: bare trees over a pressed, straw-coloured lawn. */
  private lying = SNOW.winter
  private s: Tween | null = null
  private w: Tween | null = null
  private leaf = 1; private snow = 0; private wet = 0
  private dirs = new Map<string, THREE.Vector3>()
  private a = new THREE.Vector3(); private b = new THREE.Vector3()
  private dirty = true

  constructor(private g: Globals) {}

  /** The hour it is on its way to, or stands at. */
  get goal(): number { return this.h ? ((this.h.to[0] % 24) + 24) % 24 : this.hour }
  /** True while something is still on its way. */
  get busy(): boolean { return !!(this.h || this.s || this.w || this.n) }

  /** The weather is on its way to another. */
  get changing(): boolean { return !!this.w }

  setHour(h: number, seconds = 0): void {
    h = ((h % 24) + 24) % 24
    if (seconds <= 0) { this.h = null; this.hour = h; this.dirty = true; this.onChange('time', h); return }
    let d = h - this.hour; if (d > 12) d -= 24; if (d < -12) d += 24                 // the short way round the clock
    this.h = { t: 0, T: seconds, from: [this.hour], to: [this.hour + d] }
  }
  setSeason(s: Season, seconds = 0): void {
    if (!SEASONS.includes(s)) throw new Error('unknown season ' + s)
    const was = this.season, snow = s === 'winter' ? this.lying : SNOW[s]; this.season = s; this.n = null; const w = SEASONS.map(q => +(q === s)), v = this.g.uSeason.value
    if (seconds <= 0) { this.s = null; v.fromArray(w); this.leaf = LEAF[s]; this.snow = snow; this.dirty = true }
    else this.s = { t: 0, T: seconds, from: [...v.toArray(), this.leaf, this.snow], to: [...w, LEAF[s], snow] }
    if (was !== s || seconds <= 0) this.onChange('season', s)
  }
  /** Snow on the ground, apart from the season: 0 none, 1 deep. Holds until the season changes; winter remembers it. */
  setSnow(v: number, seconds = 0): void {
    v = clamp(+v || 0, 0, 1); if (this.season === 'winter') this.lying = v
    if (seconds <= 0) { this.n = null; if (this.s) this.s.to[5] = v; else this.snow = v; this.dirty = true }
    else if (this.s) this.s.to[5] = v                                               // a change of season is under way and brings it along
    else this.n = { t: 0, T: seconds, from: [this.snow], to: [v] }
    this.onChange('season', this.season)
  }
  /** What setSnow or the season asked for. */
  get snowAsked(): number { return this.s ? this.s.to[5] : this.n ? this.n.to[0] : this.snow }
  setWeather(w: Weather, seconds = 0): void {
    if (!WEATHERS.includes(w)) throw new Error('unknown weather ' + w)
    const m = this.weather.mix; this.weather.now = w
    if (seconds <= 0) { this.w = null; for (const k of WEATHERS) m[k] = +(k === w); this.wet = WET[w]; this.dirty = true }
    else this.w = { t: 0, T: seconds, from: WEATHERS.map(k => m[k]), to: WEATHERS.map(k => +(k === w)) }
    this.onChange('weather', w)
  }

  /** Azimuth and altitude of the sun in degrees for a clock hour on this season's day. */
  sunAt(hour: number, season = this.season): { az: number; alt: number } {
    const d = sunDirection(localDate(season, hour), this.a); return { az: (THREE.MathUtils.radToDeg(Math.atan2(d.x, -d.z)) + 360) % 360, alt: THREE.MathUtils.radToDeg(Math.asin(clamp(d.y, -1, 1))) }
  }
  date(): [number, number, number] { return SEASON_DATE[this.season] }

  update(dt: number): void {
    const step = (q: Tween | null): number => { if (!q) return -1; q.t = Math.min(q.t + dt, q.T); return q.t / q.T }
    let u = step(this.h); if (u >= 0) { const q = this.h!; this.hour = (((lerp(q.from[0], q.to[0], smoother(u))) % 24) + 24) % 24; if (u >= 1) this.h = null; this.dirty = true; this.onChange('time', this.hour) }
    else if (this.rate) { this.hour = (this.hour + (dt * this.rate) / 3600 + 24) % 24; this.dirty = true; this.onChange('time', this.hour) }
    u = step(this.s); if (u >= 0) {
      const q = this.s!, v = this.g.uSeason.value, e = smoother(u); v.set(lerp(q.from[0], q.to[0], e), lerp(q.from[1], q.to[1], e), lerp(q.from[2], q.to[2], e), lerp(q.from[3], q.to[3], e))
      // Leaves are down before the snow lies, and the snow is gone before leaves come out.
      const early = smooth(u / 0.62), late = smooth((u - 0.38) / 0.62); this.leaf = lerp(q.from[4], q.to[4], q.to[4] < q.from[4] ? early : late); this.snow = lerp(q.from[5], q.to[5], q.to[5] > q.from[5] ? late : early)
      if (u >= 1) this.s = null; this.dirty = true
    }
    u = step(this.n); if (u >= 0) { const q = this.n!; this.snow = lerp(q.from[0], q.to[0], smoother(u)); if (u >= 1) this.n = null; this.dirty = true }
    u = step(this.w); if (u >= 0) { const q = this.w!, e = smoother(u); WEATHERS.forEach((k, i) => { this.weather.mix[k] = lerp(q.from[i], q.to[i], e) }); if (u >= 1) this.w = null; this.dirty = true }
    // Rain wets the ground in seconds; it dries slowly.
    const m = this.weather.mix; let wet = 0, wind = 0; for (const k of WEATHERS) { wet += m[k] * WET[k]; wind += m[k] * WIND[k] }
    if (Math.abs(wet - this.wet) > 1e-3) { this.wet += clamp(wet - this.wet, -dt / 14, dt / 4); this.g.uWet.value = this.wet } else this.g.uWet.value = this.wet
    const W = this.g.uWind.value, l = Math.hypot(W.x, W.z) || 1; W.x = (0.94 * wind); W.z = 0.34 * wind; if (l < 0) W.y = 0
    if (this.dirty) { this.dirty = false; this.apply() }
  }

  /** Sun and moon stand where the blend of the seasons puts them, so a change of season is a glide, not a cut. */
  private apply(): void {
    const g = this.g, w = g.uSeason.value.toArray(), sun = this.a.set(0, 0, 0), moon = this.b.set(0, 0, 0), v = new THREE.Vector3()
    SEASONS.forEach((s, i) => { if (w[i] > 1e-4) { const d = localDate(s, this.hour); sun.addScaledVector(sunDirection(d, v), w[i]); moon.addScaledVector(moonDirection(d, v), w[i]) } })
    g.uSunDir.value.copy(sun.lengthSq() > 1e-6 ? sun.normalize() : sunDirection(localDate(this.season, this.hour), v)); g.uMoonDir.value.copy(moon.lengthSq() > 1e-3 ? moon.normalize() : moonDirection(localDate(this.season, this.hour), v))
    // Lamps and windows: from sunset until the end of civil twilight, a little sooner under heavy cloud.
    const m = this.weather.mix, el = THREE.MathUtils.radToDeg(Math.asin(clamp(g.uSunDir.value.y, -1, 1))) - 2.5 * (m.overcast + m.rain + m.snow); g.uNight.value = 1 - THREE.MathUtils.smoothstep(el, -5, 1.5)
    g.uLeaf.value = this.leaf; g.uSnow.value = Math.max(this.snow, 0.6 * this.weather.mix.snow)
  }
  now(): void { this.dirty = true; this.update(0) }
}
