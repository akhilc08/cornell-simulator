// How the interface says when and where. Plain words, exact numbers.
import type { Season, Weather } from './host'

export const SEASONS: { id: Season; word: string; date: string }[] = [
  { id: 'spring', word: 'Spring', date: '30 April' }, { id: 'summer', word: 'Summer', date: '27 June' },
  { id: 'autumn', word: 'Autumn', date: '24 October' }, { id: 'winter', word: 'Winter', date: '20 January' },
]
export const WEATHERS: { id: Weather; word: string }[] = [
  { id: 'clear', word: 'clear' }, { id: 'fair', word: 'a few clouds' }, { id: 'overcast', word: 'overcast' }, { id: 'mist', word: 'mist' }, { id: 'rain', word: 'rain' }, { id: 'snow', word: 'snow' },
]

/** 16.9 -> 4:54 */
export function clock(h: number): string { const m = Math.round((((h % 24) + 24) % 24) * 60) % 1440, a = Math.floor(m / 60); return `${a % 12 || 12}:${String(m % 60).padStart(2, '0')}` }
export const ampm = (h: number) => (((h % 24) + 24) % 24) < 12 ? 'am' : 'pm'
/** "4:54 in the afternoon", for screen readers and the dial. */
export function clockLong(h: number): string { const k = ((h % 24) + 24) % 24; return `${clock(h)} ${k < 4 ? 'at night' : k < 12 ? 'in the morning' : k < 18 ? 'in the afternoon' : k < 21 ? 'in the evening' : 'at night'}` }

/** The light, in a word or two, from where the sun really stands. */
export function light(hour: number, alt: number, noon: number): string {
  const am = hour < noon && hour > noon - 12
  if (alt < -12) return am && hour > 3 ? 'before dawn' : hour >= 17 && hour < 22 ? 'evening' : 'night'
  if (alt < -5) return am ? 'first light' : 'dusk'
  if (alt < 1.2) return am ? 'sunrise' : alt < -1 ? 'dusk' : 'sunset'
  if (Math.abs(hour - noon) < .5) return 'midday'
  if (alt < 11) return am ? 'early morning' : 'low sun'
  return am ? 'morning' : alt < 24 ? 'late afternoon' : 'afternoon'
}
const NUM = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve']
export const num = (n: number) => n >= 0 && n < NUM.length ? NUM[n] : n.toLocaleString('en-US')
export const cap = (t: string) => t.charAt(0).toUpperCase() + t.slice(1)
/** 14 m, 160 m, 1.2 km */
export const metres = (m: number) => m < 10 ? `${m.toFixed(m < 3 ? 1 : 0)} m` : m < 1000 ? `${Math.round(m / (m < 100 ? 1 : 10)) * (m < 100 ? 1 : 10)} m` : `${(m / 1000).toFixed(1)} km`
export const minutes = (sec: number) => { const m = Math.floor(sec / 60), x = Math.round(sec % 60); return `${m}:${String(x).padStart(2, '0')}` }
/** Straight quotes as typed become the ones a printer would set. */
export const quotes = (t: string) => t.replace(/(^|[\s(\[\u2014])"/g, '$1\u201c').replace(/"/g, '\u201d').replace(/(^|[\s(\[\u201c])'(?=\d0s|\d\ds|tis|twas)/gi, '$1\u2019').replace(/(^|[\s(\[\u201c])'/g, '$1\u2018').replace(/'/g, '\u2019')
