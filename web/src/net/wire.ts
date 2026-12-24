// What page and server say to each other: numbers only, in this one file for both. There is no field for text and there must never be one.
export const VERSION = 1
/** One person at one moment, 13 bytes: clock 2, x 3, z 3, height 2, heading 1, speed 1, pose and wave 1. */
export const BODY = 13, STATE = BODY + 1, ENTRY = BODY + 2
export const SAY = 1                                                      // page to server
export const HELLO = 1, PEOPLE = 2, GONE = 3, COUNT = 4                   // server to page
export const FOOT = 0, AIR = 1, RIDE = 2, HOP = 3                         // on foot, in the air, on the scooter, in the air with it. 4 is kept for sitting
export const WAVE = 8
/** Fastest anybody can be, m/s: the scooter at 60 km/h and a little for clocks that differ. */
export const FASTEST = 17.6
/** Scene metres (x east, z south) and heights that the game knows at all. */
export const BOUNDS = { x0: -1500, x1: 2000, z0: -1500, z1: 1500, y0: 90, y1: 420 }
/** Why the server hangs up. */
export const BYE = { bad: 4000, idle: 4001, full: 4002, moved: 4003 }

export interface Say { /** Clock of the sender, ms, 0..65535 */ t: number; x: number; y: number; z: number; /** atan2(x, z) of where the body faces */ yaw: number; /** m/s, below zero backwards */ v: number; pose: number; wave: boolean }

const TAU = Math.PI * 2, i24 = (b: DataView, o: number) => (b.getInt16(o, true) << 8) | b.getUint8(o + 2), put24 = (b: DataView, o: number, v: number) => { b.setInt16(o, v >> 8, true); b.setUint8(o + 2, v & 255) }
export function write(b: DataView, o: number, s: Say): void {
  b.setUint16(o, s.t & 65535, true); put24(b, o + 2, Math.round(s.x * 100)); put24(b, o + 5, Math.round(s.z * 100)); b.setUint16(o + 8, Math.max(0, Math.min(65535, Math.round(s.y * 100))), true)
  b.setUint8(o + 10, Math.round(s.yaw / TAU * 256) & 255); b.setInt8(o + 11, Math.max(-127, Math.min(127, Math.round(s.v * 7)))); b.setUint8(o + 12, s.pose | (s.wave ? WAVE : 0))
}
export function read(b: DataView, o: number, s = {} as Say): Say {
  s.t = b.getUint16(o, true); s.x = i24(b, o + 2) / 100; s.z = i24(b, o + 5) / 100; s.y = b.getUint16(o + 8, true) / 100; s.yaw = b.getUint8(o + 10) / 256 * TAU; s.v = b.getInt8(o + 11) / 7; const f = b.getUint8(o + 12); s.pose = f & 7; s.wave = !!(f & WAVE); return s
}
/** Is this a thing a page could honestly say? Everything about one message alone; speed and place over time are the server's business. */
export function sound(s: Say, flags: number): boolean { const B = BOUNDS; return s.pose <= HOP && !(flags & ~15) && s.x >= B.x0 && s.x <= B.x1 && s.z >= B.z0 && s.z <= B.z1 && s.y >= B.y0 && s.y <= B.y1 && Math.abs(s.v) <= FASTEST + .5 }
