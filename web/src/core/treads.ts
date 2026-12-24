// Where and when a shoe comes down: written by those who move the legs (world/life/body.ts, hero.ts), read by the sound (audio/ambience.ts). Nobody may be listening: then it holds a few and forgets them.
export interface Tread { x: number; y: number; z: number; /** Metres a second. */ v: number; /** The visitor's own. */ own: boolean; /** Both feet at once, from a jump. */ land: boolean; /** performance.now() */ at: number }
export const treads: Tread[] = []
export function tread(x: number, y: number, z: number, v: number, own: boolean, land = false): void { if (treads.length > 23) treads.shift(); treads.push({ x, y, z, v, own, land, at: performance.now() }) }
