// The camera as a person thinks of it: a place, a compass heading, a tilt and a lens. No roll except a trace of it while walking.
// Radians inside, scene axes (x east, y up, z south). heading 0 = north, clockwise.
import type * as THREE from 'three'

export interface Rig { x: number; y: number; z: number; yaw: number; pitch: number; fov: number }

export const DEG = Math.PI / 180
export const TAU = Math.PI * 2
export const clamp = (v: number, a: number, b: number) => (v < a ? a : v > b ? b : v)
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t
export const smooth = (t: number) => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t) }
/** Zero speed and zero acceleration at both ends. */
export const smoother = (t: number) => { t = clamp(t, 0, 1); return t * t * t * (t * (t * 6 - 15) + 10) }
export const ramp = (v: number, a: number, b: number) => smooth((v - a) / (b - a))
/** Share of the way covered in dt by something that closes a gap with time constant tau. Same result at any frame rate. */
export const ease = (dt: number, tau: number) => 1 - Math.exp(-dt / tau)
export const wrap = (a: number) => { a = (a + Math.PI) % TAU; if (a < 0) a += TAU; return a - Math.PI }

export function forward(r: { yaw: number; pitch: number }, out: { x: number; y: number; z: number }): typeof out {
  const c = Math.cos(r.pitch); out.x = Math.sin(r.yaw) * c; out.y = Math.sin(r.pitch); out.z = -Math.cos(r.yaw) * c; return out
}

/** Heading and tilt of a direction. Straight up or down keeps the heading it is given. */
export function aim(dx: number, dy: number, dz: number, yaw0 = 0): { yaw: number; pitch: number } {
  const h = Math.hypot(dx, dz); return { yaw: h > 1e-4 * Math.abs(dy) && h > 1e-9 ? Math.atan2(dx, -dz) : yaw0, pitch: Math.atan2(dy, h) }
}

export function readCamera(c: THREE.PerspectiveCamera, yaw0 = 0): Rig {
  const e = c.matrixWorld.elements; const a = aim(-e[8], -e[9], -e[10], yaw0)
  // Looking straight down: the heading is where the top of the picture points.
  if (Math.abs(e[9]) > 0.9995) { const s = e[9] > 0 ? 1 : -1; a.yaw = Math.atan2(e[4] * s, -e[6] * s) }
  return { x: c.position.x, y: c.position.y, z: c.position.z, yaw: a.yaw, pitch: a.pitch, fov: c.fov }
}

export function writeCamera(c: THREE.PerspectiveCamera, r: Rig, roll = 0, dx = 0, dy = 0): void {
  const cs = Math.cos(r.yaw), sn = Math.sin(r.yaw)
  c.position.set(r.x + cs * dx, r.y + dy, r.z + sn * dx)
  c.rotation.set(r.pitch, -r.yaw, roll, 'YXZ')
  if (Math.abs(c.fov - r.fov) > 1e-4) { c.fov = r.fov; c.updateProjectionMatrix() }
  c.updateMatrixWorld()
}
