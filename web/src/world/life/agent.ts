// One person of the crowd, and small helpers shared by the parts that move, pose and place people.
import type { Clip, Sex } from './clips'

export type Mode = 'walk' | 'stand' | 'sit' | 'ground'
/** a, t: ankle and toe are planted. x, z / tx, tz: where. h: height of the ground under the foot, h0: where it left. ox, oz: how far the foot is moved from the clip. */
export interface Foot { a: boolean; t: boolean; x: number; z: number; tx: number; tz: number; h: number; h0: number; ox: number; oz: number; /** The visitor only: where it was drawn last. */ px?: number; pz?: number; /** Held back along itself from a step it would go into, metres. */ shy?: number }
export interface Agent {
  id: number; who: number; sex: Sex; scale: number; mode: Mode; x: number; y: number; z: number; yaw: number; r: number
  // walking
  speed: number; want: number; phase: number; clip: Clip; walk: number; step: number; s: number; lane: number; push: number; stop: boolean; grade: number; lead: Agent | null; side: number; along: number
  /** Sideways out of the group's row to let the visitor through, metres; and seconds the group still waits for that. */ gap?: number; halt?: number
  // layers on top of the clip
  clip2: Clip | null; mix: number; t: number; t2: number; upper: Clip | null; hold: '' | 'phone' | 'call' | 'cup' | 'umbrella'; pack: number; phones: boolean
  // head, eyes, mouth
  look: number; nod: number; wantLook: number; wantNod: number; lookFor: number; blink: number; eye: number; talk: number
  /** The visitor only: height the walking body stands at, and the highest step it takes. Feet look for ground from there, not from the drawn figure, which is late on steps. */ base?: number; reach?: number; wall?: (x: number, z: number) => boolean
  /** Has stepped aside for a real person (others/index.ts): lives on unseen. */ aside?: boolean; /** Inside the picture, drawn or not. */ view?: boolean; /** Seconds since they last moved, and how large they would be in the picture. */ rest?: number; due?: number
  /** Sits on a chair or bench: height of its seat above the ground. */ chair?: number
  feet: [Foot, Foot]; bank: number; fresh: boolean; seen: boolean; fade: number; gone: boolean; next: number; seat: number; age: number; group: Agent[] | null
}
/** Below this height in pixels people of the crowd take the smallest form too, while real ones are here (others/index.ts): it pays for them. */
export const TINY = 26
export const TAU = Math.PI * 2
export const wrap = (a: number) => { a %= TAU; return a > Math.PI ? a - TAU : a < -Math.PI ? a + TAU : a }
export const clamp = (v: number, a: number, b: number) => v < a ? a : v > b ? b : v
export const ease = (t: number) => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t) }
export const frac = (v: number) => v - Math.floor(v)
export const foot = (): Foot => ({ a: false, t: false, x: 0, z: 0, tx: 0, tz: 0, h: 0, h0: 0, ox: 0, oz: 0 })
/** a plus or minus a share of itself */
export const about = (r: () => number, a: number, k: number) => a * (1 + (r() - .5) * 2 * k)
