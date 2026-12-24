// What a real person looks like. Everything follows from their number, so everybody sees the same person without a word about it going over the line.
// They wear clear colours, never the visitor's own dark red with a blue pack, and white headphones: that is how one tells them from the computer people, who leave theirs at home while real ones are here.
import { Reg, Slot, type Figures } from '../figures'
import { dress, equip, pick, rng } from '../wardrobe'
import type { Sex } from '../clips'

/** Pullovers, by number: the server gives newcomers the colour that is rarest at the moment (server/live.ts knows how many there are). */
const TOPS = ['mustard', 'sky', 'forest', 'white', 'teal', 'pink', 'blue', 'camel', 'mint', 'plum', 'lilac', 'cream']
const PACKS = ['black', 'char', 'grey', 'olive', 'camel', 'mustard', 'teal', 'sage', 'forest']
/** Heads that headphones fit on, and bodies whose pullover or coat takes a colour. */
const HEADS: Record<Sex, string[]> = { f: ['Female_Adult_05', 'Female_Adult_07', 'Female_Adult_09', 'Female_Adult_14', 'Female_Adult_15', 'Female_Adult_02'], m: ['Male_Adult_06', 'Male_Adult_07', 'Male_Adult_10', 'Male_Adult_20'] }
const COLD: Record<Sex, string[]> = { f: ['Female_Adult_07', 'Female_Adult_09', 'Female_Adult_14', 'Female_Adult_02'], m: ['Male_Adult_07', 'Delivery_Male_01'] }
/** Hair: what the photographed one is multiplied by. The light ones only on light skin. */
const HAIR = [[.35, .36, .4], [.7, .68, .66], [1, 1, 1], [1.9, 1.15, .8], [3, 2.5, 1.9], [1.6, 1.35, 1.1]]
const LONG_HAIR = 'Female_Adult_15'
export interface Look { seed: number; sex: Sex; head: number; /** Whose clothes: in autumn and in winter. The face stays. */ autumn: number; winter: number; scale: number; pack: number; top: string; hair: number[]; bag: string; shoe: string }

export function lookOf(F: Figures, id: number): Look {
  const r = rng(id + 7), P = F.people, sex: Sex = r() < .5 ? 'm' : 'f', at = (n: string) => Math.max(0, P.findIndex(p => p.name === n)), head = at(pick(r, HEADS[sex])), cold = at(pick(r, COLD[sex])), p = P[head], pale = p.skin[0] > .42
  return { seed: id + 7, sex, head, autumn: head, winter: p.seasons.includes('w') ? head : cold, scale: (sex === 'm' ? .985 : .975) * (1 + (r() + r() + r() - 1.5) * .055), pack: p.name !== LONG_HAIR && r() < .55 ? (r() < .72 ? 0 : 1) : -1, top: TOPS[id % TOPS.length], hair: HAIR[Math.floor(r() * (pale ? HAIR.length : 3))], bag: pick(r, PACKS), shoe: pick(r, sex === 'm' ? ['white', 'light', 'black', 'leather'] : ['black', 'leather', 'leather', 'brown']) }
}

/** Colours for one person: `row` for the head, `own` for the clothes. They differ when somebody wears another avatar's winter coat; then neck and hands are brought to the tone of the face, as in hero.ts. */
export function clothe(F: Figures, l: Look, body: number, row: number, own: number): void {
  const p = F.people[body], me = F.people[l.head]; dress(F, l.head, row, rng(l.seed)); dress(F, body, own, rng(l.seed)); equip(F, row, rng(l.seed + 1))
  F.tint(own, Reg.top, F.palette[l.top], 1 / F.mean); if (p.colours.shoe.length) F.tint(own, Reg.shoe, F.palette[l.shoe], 1 / F.mean); F.tint(row, Slot.pack, F.palette[l.bag]); F.tint(row, Slot.phones, [.86, .86, .83]); for (const o of [row, own]) F.tint(o, Reg.hair, l.hair)
  if (body === l.head) return
  const mine = F.tone(row, Reg.skin), to = (r: Reg, his: number[], theirs: number[]) => F.tint(own, r, his.map((v, i) => Math.min(6, v / Math.max(theirs[i], .01)) * mine[i])); to(Reg.skin, me.skin, p.skin); to(Reg.hand, me.means.hand ?? me.skin, p.means.hand ?? p.skin)
}
