// The two toggles: what each choice means for the world. Hours are picked per season, by eye.
import type { Host, Season, Weather } from './host'

export const TIMES = ['Morning', 'Afternoon', 'Evening', 'Night'] as const
export interface Climate { name: string; season: Season; snow: number; weather: Weather; /** Hour for each of TIMES. */ hours: [number, number, number, number] }
export const CLIMATES: Climate[] = [
  { name: 'Sunny', season: 'autumn', snow: 0, weather: 'fair', hours: [9, 14, 17.6, 21.2] },
  { name: 'Rainy', season: 'autumn', snow: 0, weather: 'rain', hours: [9, 14, 17.3, 21.2] },
  { name: 'Snowy', season: 'winter', snow: .85, weather: 'snow', hours: [9, 14, 16.4, 21.2] },
  { name: 'Foggy', season: 'autumn', snow: 0, weather: 'mist', hours: [9, 14, 17.3, 21.2] },
]
export const START = { time: 1, climate: 0 }
/** Glides there. A press during a glide goes on from wherever the world is. */
export function apply(h: Host, time: number, climate: number, seconds = 2.6): void {
  const c = CLIMATES[climate]; if (h.season() !== c.season) h.setSeason(c.season, seconds); if (h.snow() !== c.snow) h.setSnow(c.snow, seconds); if (h.weather() !== c.weather) h.setWeather(c.weather, seconds); if (Math.abs(h.hour() - c.hours[time]) > .001) h.setHour(c.hours[time], seconds)
}
