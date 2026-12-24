// Lens and stills: focal length on a 36 mm frame, and pictures at any size that do not disturb what is on screen.
import * as THREE from 'three'

export interface Lens { focalLength: number; focus: number | null; aperture: number }

/** Vertical field of view in degrees for a focal length, with the long side of the picture as the 36 mm side. */
export function fovFor(focal: number, aspect: number): number { const h = aspect >= 1 ? 36 / aspect : 36; return THREE.MathUtils.radToDeg(2 * Math.atan(h / 2 / focal)) }
export function focalFor(fov: number, aspect: number): number { const h = aspect >= 1 ? 36 / aspect : 36; return h / 2 / Math.tan(THREE.MathUtils.degToRad(fov) / 2) }
