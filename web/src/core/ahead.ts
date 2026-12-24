// Where the visitor will be in a moment: for everything that has to be fetched or prepared in time. On the scooter one covers 17 m a second.
// Use it to decide what to load, never what to show: what is shown depends on where one is.
import * as THREE from 'three'
import { hero } from './controls/hero'

const at = new THREE.Vector3(), v = new THREE.Vector2()
/** Metres per second along the ground, smoothed. */
export const pace17 = { speed: 0 }
/** Once a frame, by the engine. */
/** ?ahead=0 to compare. */
const SECONDS = +(new URLSearchParams(location.search).get('ahead') ?? 2.5)
export function lookAhead(eye: THREE.Vector3, dt: number, seconds = SECONDS): void {
  const k = 1 - Math.exp(-dt / .35); v.x += (hero.vx - v.x) * k; v.y += (hero.vz - v.y) * k; pace17.speed = v.length()
  const s = pace17.speed > 3 ? seconds : 0; at.set(eye.x + v.x * s, eye.y, eye.z + v.y * s)      // on foot the ordinary margins do
}
/** The place itself, 2.5 s away when riding. Do not keep it: it changes every frame. */
export const ahead = at
/** Distance of a box from the visitor or from where they will be, whichever is less. */
export const soon = (b: THREE.Box3, eye: THREE.Vector3): number => Math.min(b.distanceToPoint(eye), pace17.speed > 3 ? b.distanceToPoint(at) : Infinity)
