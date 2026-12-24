// The arrival. Dark water, a bell, first light; up over the trees of the slope to the tower, with the quad opening behind it; and at the end the lake again, from above.
// The first frame is the camera of the loading drawing (FIRST, and VIEW in make_sky.py).
import { FIRST } from './loading'
import type { Shot } from './path'
export const FILM: Shot[] = [
  { seconds: 11.5, into: 'fade', season: 'autumn', weather: 'mist', hour: [6.62, 7.12], ease: 'in', keys: [{ t: 0, ...FIRST }, { t: 11.5, p: [-2790, 2598, 127], l: [0, 0, 243], fov: 12.1 }] },
  { seconds: 10, into: 'dissolve', season: 'autumn', weather: 'fair', hour: [7.58, 7.82], ease: 'none', keys: [{ t: 0, p: [-372, -22, 240], l: [0, 0, 266], fov: 38 }, { t: 5, p: [-222, 8, 263], l: [20, 30, 264], fov: 42 }, { t: 10, p: [-92, 58, 292], l: [70, 190, 246], fov: 48 }] },
  { seconds: 10.5, into: 'dissolve', season: 'autumn', weather: 'fair', hour: [7.93, 8.25], ease: 'out', keys: [{ t: 0, p: [252, 34, 274], l: [-20, 60, 266], fov: 44 }, { t: 4.5, p: [282, -10, 303], l: [-90, 130, 246], fov: 47 }, { t: 10.5, p: [322, -92, 342], l: [-420, 420, 205], fov: 50 }] },
]
