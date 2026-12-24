// Where the visitor's own figure stands. The controls write it, world/life/hero.ts draws it.
export interface Hero {
  /** Third person is on, or the camera is still on its way out of the head. */ on: boolean
  x: number; y: number; z: number
  /** What the walking body stands on, and how high a step it can take. y is the height of the eyes less 1.68: calmer, and later. */ ground: number; climb: number; /** Nobody can stand there: a wall or a block from the knee up, low enough to step on or not. */ wall: (x: number, z: number) => boolean
  /** Along the ground, metres per second. */ vx: number; vz: number
  /** In the air, and how fast upwards. */ air: boolean; vy: number
  /** The scooter, while he rides. */ ride: import('./ride').Ride | null
  /** Seconds since the last frame, as the body moved. */ dt: number
  /** Heading it should turn to, as atan2(x, z). */ face: number
  /** Heading and tilt of the camera. */ look: number; up: number
  /** Rise of the ground along the way. */ slope: number
  /** 0..1, less when the camera is too close to look at it. */ fade: number
  /** Metres from the camera. */ away: number
  /** People close by, x and z in turn: nobody walks through them. */ others: number[]
  /** Seconds the hand stays up. */ wave: number
}
export const hero: Hero = { on: false, x: 0, y: 0, z: 0, ground: 0, climb: .42, wall: () => false, vx: 0, vz: 0, ride: null, air: false, vy: 0, dt: 0, face: 0, look: 0, up: 0, slope: 0, fade: 1, away: 3, others: [], wave: 0 }
