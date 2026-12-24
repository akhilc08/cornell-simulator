// What each kind of weather means for clouds, air and light. The clock blends the names; this file blends the numbers.
import type { CloudLook } from './sky-clouds'

export type WeatherName = 'clear' | 'fair' | 'overcast' | 'mist' | 'rain' | 'snow'
export interface Look extends CloudLook {
  /** Haze: extinction per metre at 240 m above the sea, and the height over which it thins out. 3.9 / haze = how far one can see. */ haze: number; hazeH: number
  /** Mist in the valley and the gorges, 0..1. */ mist: number
  /** Share of direct sunlight left under the clouds on average; the moving shadows come on top. */ sun: number
  /** Falling rain and snow, 0..1. */ rain: number; snow: number
}
export const LOOKS: Record<WeatherName, Look> = {
  clear: { base: 1500, thick: 900, cover: 0, density: 0.03, stratus: 0, detail: 0.7, soft: 0.22, cirrus: 0.34, haze: 3.4e-5, hazeH: 1100, mist: 0, sun: 1, rain: 0, snow: 0 },
  fair: { base: 1450, thick: 1350, cover: 0.68, density: 0.07, stratus: 0, detail: 0.75, soft: 0.6, cirrus: 0.4, haze: 4.6e-5, hazeH: 1000, mist: 0, sun: 1, rain: 0, snow: 0 },
  overcast: { base: 1150, thick: 900, cover: 1.2, density: 0.024, stratus: 1, detail: 0.7, soft: 1.05, cirrus: 0, haze: 8e-5, hazeH: 900, mist: 0.05, sun: 0.02, rain: 0, snow: 0 },
  // Fog on the ground: about 350 m of sight, thinning out above the roofs, with the sun as a soft glow.
  mist: { base: 1300, thick: 700, cover: 1.1, density: 0.018, stratus: 0.8, detail: 0.6, soft: 0.9, cirrus: 0, haze: 1.1e-2, hazeH: 70, mist: 0.35, sun: 0.35, rain: 0, snow: 0 },
  rain: { base: 800, thick: 1300, cover: 1.22, density: 0.026, stratus: 1, detail: 0.8, soft: 0.95, cirrus: 0, haze: 4e-4, hazeH: 800, mist: 0.3, sun: 0, rain: 1, snow: 0 },
  snow: { base: 850, thick: 1200, cover: 1.25, density: 0.02, stratus: 1, detail: 0.6, soft: 1, cirrus: 0, haze: 1.2e-3, hazeH: 700, mist: 0.15, sun: 0, rain: 0, snow: 1 },
}
const KEYS = Object.keys(LOOKS.clear) as (keyof Look)[]

/** Weighted mean. Haze is blended by its logarithm, since that is how the eye judges it. */
export function blend(mix: Record<WeatherName, number>, out: Look = { ...LOOKS.fair }): Look {
  let W = 0; for (const n in LOOKS) W += mix[n as WeatherName] ?? 0
  for (const k of KEYS) { let v = 0; for (const n in LOOKS) { const w = (mix[n as WeatherName] ?? 0) / (W || 1), x = LOOKS[n as WeatherName][k]; v += w * (k === 'haze' ? Math.log(x) : x) } out[k] = k === 'haze' ? Math.exp(v) : v }
  return out
}
