// Real dates and clock time in Ithaca, and where the sun and the moon stand.
import * as THREE from 'three'
import { Body, Equator, Horizon, Illumination, Observer } from 'astronomy-engine'
import type { Season } from './types'

export const LAT = 42.44757626, LON = -76.48505048, HEIGHT = 244
const ZONE = 'America/New_York'
const observer = new Observer(LAT, LON, HEIGHT)

/** Each season is one real day. All four have a big moon in the evening sky. [year, month, day] */
export const SEASON_DATE: Record<Season, [number, number, number]> = {
  spring: [2026, 4, 30], summer: [2026, 6, 27], autumn: [2026, 10, 24], winter: [2027, 1, 20],
}

/** ?date=2010-03-06 sets every season on one real day, to stand beside a dated photograph: the sun of 6 March at 16:52 is ten degrees higher than that of 20 January. */
{ const d = typeof location === 'undefined' ? null : /^(\d{4})-(\d\d?)-(\d\d?)$/.exec(new URLSearchParams(location.search).get('date') ?? ''); if (d) for (const s in SEASON_DATE) SEASON_DATE[s as Season] = [+d[1], +d[2], +d[3]] }

const fmt = new Intl.DateTimeFormat('en-US', { timeZone: ZONE, hourCycle: 'h23', year: 'numeric', month: 'numeric', day: 'numeric', hour: 'numeric', minute: 'numeric', second: 'numeric' })
function offsetMs(t: number): number {
  const p: Record<string, number> = {}
  for (const q of fmt.formatToParts(t)) if (q.type !== 'literal') p[q.type] = +q.value
  return Date.UTC(p.year, p.month - 1, p.day, p.hour, p.minute, p.second) - Math.floor(t / 1000) * 1000
}

/** Clock time in Ithaca to an absolute date, with daylight saving taken into account. */
export function localDate(season: Season, hour: number): Date {
  const [y, m, d] = SEASON_DATE[season]
  const wall = Date.UTC(y, m - 1, d) + hour * 3600e3
  let t = wall - offsetMs(wall)
  t = wall - offsetMs(t)
  return new Date(t)
}

function direction(body: Body, date: Date, out: THREE.Vector3): THREE.Vector3 {
  const e = Equator(body, date, observer, true, true)
  const h = Horizon(date, observer, e.ra, e.dec, 'normal')
  const a = THREE.MathUtils.degToRad(h.azimuth), b = THREE.MathUtils.degToRad(h.altitude)
  return out.set(Math.sin(a) * Math.cos(b), Math.sin(b), -Math.cos(a) * Math.cos(b))
}

/** Unit vectors in scene axes: x east, y up, -z north. */
export function sunDirection(date: Date, out = new THREE.Vector3()): THREE.Vector3 { return direction(Body.Sun, date, out) }
export function moonDirection(date: Date, out = new THREE.Vector3()): THREE.Vector3 { return direction(Body.Moon, date, out) }
/** Lit share of the moon's disc, 0..1. */
export function moonFraction(date: Date): number { return Illumination(Body.Moon, date).phase_fraction }
