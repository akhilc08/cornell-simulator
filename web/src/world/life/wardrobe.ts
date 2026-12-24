// Dresses people: picks colours for each region from the palettes that art/people/cast.py allows for that avatar.
import { Reg, Slot, type Figures, type PersonInfo } from './figures'

export type Rand = () => number
export function rng(seed: number): Rand { let s = (seed * 2654435761) >>> 0 || 1; return () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296 } }
export const pick = <T>(r: Rand, a: ArrayLike<T>): T => a[Math.floor(r() * a.length)]
/** washes of denim: how the photographed blue is multiplied */
const DENIM = [[1, 1, 1], [1, 1, 1], [0.55, 0.56, 0.62], [0.5, 0.5, 0.52], [0.3, 0.3, 0.33], [0.24, 0.23, 0.23], [1.35, 1.3, 1.22]]

export function dress(F: Figures, who: number, id: number, r: Rand): void {
  const p = F.people[who], C = p.colours, col = (n: string) => F.palette[n] ?? [0.2, 0.2, 0.2], near = (c: number[], v = 0.12) => { const k = 1 + (r() - 0.5) * 2 * v; return c.map(x => x * k) }, k = 1 / F.mean
  for (let i = 0; i < 8; i++) F.tint(id, i, [1, 1, 1])
  if (p.modes.top === 'tint') F.tint(id, Reg.top, near(col(pick(r, C.top))), k); else if (p.modes.top === 'denim') F.tint(id, Reg.top, pick(r, DENIM))
  if (p.modes.bottom === 'tint') F.tint(id, Reg.bottom, near(col(pick(r, C.bottom))), k)
  else if (p.modes.bottom === 'denim') { const m = p.means.bottom ?? [0.1, 0.13, 0.17], dark = (m[0] + m[1] + m[2]) / 3, d = pick(r, DENIM), f = dark < 0.05 ? Math.max(1, 0.05 / dark) : 1; F.tint(id, Reg.bottom, d, f) }
  else if (p.modes.bottom === 'same') F.copy(id, Reg.top, Reg.bottom)
  if (C.shoe.length) F.tint(id, Reg.shoe, near(col(pick(r, C.shoe))), k)
  // photographs were taken under studio light: bring skin a little down, and vary it
  const s = 0.86 + r() * 0.2; F.tint(id, Reg.skin, [s, s * (0.98 + r() * 0.04), s * (0.96 + r() * 0.06)]); F.copy(id, Reg.skin, Reg.hand)
}
const PACKS = ['black', 'black', 'black', 'char', 'navy', 'navy', 'grey', 'burg', 'forest', 'olive', 'red', 'mustard', 'teal', 'camel', 'sage']
export function equip(F: Figures, id: number, r: Rand): void { const c = (n: string) => F.palette[n]; F.tint(id, Slot.pack, c(pick(r, PACKS))); F.tint(id, Slot.phones, r() < .6 ? [.03, .03, .032] : r() < .6 ? [.6, .6, .58] : [.28, .2, .17]); F.tint(id, Slot.held, [1, 1, 1]) }
export function wearable(p: PersonInfo, season: 'w' | 'a' | 's' | 'u'): boolean { return p.seasons.includes(season) }
