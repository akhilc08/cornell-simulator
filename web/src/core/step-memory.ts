// What a visit leaves to the next one about the steps of core/quality.ts. Plain sums, no browser: tested with made-up histories.
export interface Memory { card: string; px: number; rung: number; t: number }
const DAY = 864e5

/** The step to begin with, or null when the note is of no use. `top` is the sharpest one the machine is thought to hold, `last` the lowest there is. */
export function beginWith(text: string | null, card: string, px: number, now: number, top: number, last: number): number | null {
  let m: Partial<Memory> | null = null; try { m = JSON.parse(text ?? 'null') } catch { return null }
  if (!m || typeof m !== 'object' || m.card !== card || typeof m.px !== 'number' || typeof m.t !== 'number' || !Number.isInteger(m.rung)) return null
  const r = m.rung as number; if (r < 0 || r > last || !(Math.abs(m.px / px - 1) < .1) || !(now - m.t >= 0 && now - m.t < 14 * DAY)) return null
  return Math.min(last, Math.max(top, now - m.t > DAY ? r - 1 : r))      // after a day it may be a cooler machine
}
/** What to note after half a minute without trouble. However far a visit fell, the next one begins at most one step lower than this one did. */
export const noteDown = (began: number, now: number): number => Math.min(now, began + 1)
