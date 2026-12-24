// Everything the interface, the tours and the sound need from the engine, in campus terms.
// The UI is written against this and nothing else. core/api.ts implements it, dev/mock.ts fakes it over a photograph.
//
// Campus frame: e = metres east, n = metres north of McGraw Tower, z = elevation (NAVD88).
// Headings are compass degrees, clockwise from north. Pitch is degrees above the horizon.
import type { Ctx, Season, Surface } from '../core/types'

export type { Season, Surface }
export type Mode = 'walk' | 'fly' | 'path'
export type Weather = 'clear' | 'fair' | 'overcast' | 'mist' | 'rain' | 'snow'

export interface Pose { e: number; n: number; z: number; heading: number; pitch: number; fov: number }

export interface Hit { id: string; name: string; e: number; n: number; z: number; distance: number }

export interface PathSample { e: number; n: number; z: number; le: number; ln: number; lz: number; fov: number; hour?: number }

/** One continuous move. The engine asks for a sample at each frame until t reaches duration. */
export interface PathTrack {
  duration: number
  sample(t: number): PathSample
}

export interface Lens { focalLength: number; focus: number | null; aperture: number }

export interface Host {
  ctx: Ctx | null
  canvas: HTMLCanvasElement

  hour(): number
  setHour(h: number, seconds?: number): void
  season(): Season
  setSeason(s: Season, seconds?: number): void
  /** Snow on the ground 0..1, apart from the season. */
  snow(): number
  setSnow(v: number, seconds?: number): void
  weather(): Weather
  setWeather(w: Weather, seconds?: number): void
  /** Sun for a clock hour on the current season's date, degrees. */
  sunAt(hour: number): { az: number; alt: number }

  mode(): Mode
  setMode(m: 'walk' | 'fly'): void
  pose(): Pose
  setPose(p: Partial<Pose>): void
  /** An eased move that clears roofs and trees. Resolves false when the visitor interrupts it. */
  travel(p: Partial<Pose>, seconds?: number): Promise<boolean>
  /** Drives the camera along a track. Resolves false when interrupted. */
  play(track: PathTrack, onTime?: (t: number) => void): Promise<boolean>
  stop(): void
  /** Let the visitor's own movement keys and drags through, or hold them back while the UI has focus. */
  setInput(on: boolean): void
  jump?(): void
  /** Lifts a hand, for whoever is near. */
  wave?(): void
  /** How many real people are here (0: no line to them), and metres to the nearest one in view. */
  company?(): { count: number; near: number }
  /** On or off the scooter. */
  scooter?(): void
  riding?(): boolean
  /** The scooter for the ear: speed m/s, push m/s2, off the ground. */
  wheels?(): { v: number; push: number; air: boolean } | null
  /** Where the visitor stands, which in third person is not where the camera is. */
  feet?(): { e: number; n: number }
  /** Seen from behind, or through the visitor's own eyes. */
  third?(): boolean
  setThird?(on: boolean): void
  /** Whether a click on the picture captures the pointer for looking about. */
  setLock?(on: boolean): void

  /** Thumb stick on touch screens while walking: where the thumb came down and where it is, CSS pixels. */
  stick?(): { x: number; y: number; tx: number; ty: number } | null
  pick(clientX: number, clientY: number): Hit | null
  project(e: number, n: number, z: number): { x: number; y: number; visible: boolean }
  setLens(l: Lens | null): void
  capture(width: number, height: number): Promise<Blob>

  groundAt(e: number, n: number): number
  surfaceAt(e: number, n: number): Surface
  /** Called after every rendered frame, in the same task, so the picture can still be read. */
  onFrame(fn: (dt: number) => void): () => void
}
