// Where a visit begins: on the Arts Quad, on the crossing in the middle, looking west to McGraw Hall. A sunny autumn afternoon (ui/choices.ts, START).
import type { View } from './views'
import { address } from '../net/address'

/** Vertical degrees. A picture that is taller than wide needs more. */
export const groundFov = (): number => (innerWidth >= innerHeight ? 68 : 75)
/** When others may be here too, everybody begins at one of 37 places within four metres of it, a step and a half apart: nobody inside somebody else, and the same view of McGraw Hall. */
function place(): [number, number] {
  if (!address()) return [0, 0]; const all: [number, number][] = []; for (let i = -3; i <= 3; i++) for (let j = Math.max(-3, -3 - i); j <= Math.min(3, 3 - i); j++) all.push([(i + j / 2) * 1.3, j * 1.126]); return all[Math.floor(Math.random() * all.length)]
}
export function home(): View { const q = new URLSearchParams(location.search), [e, n] = place(); return { pos: [52.75 + e, 204.75 + n, '+1.68'], look: [2.78, 203, 245.2], fov: groundFov(), ...(q.has('season') ? {} : { season: 'autumn' as const }), ...(q.has('hour') ? {} : { hour: 14 }) } }
