// Named viewpoints from docs/views.json. Data axes [east, north, elevation]; an elevation like '+1.7' is above ground.
import * as THREE from 'three'
import raw from '../../../docs/views.json'
import type { Season } from './types'

export type Elev = number | string
export interface View { pos: [number, number, Elev]; look: [number, number, Elev]; fov?: number; hour?: number; season?: Season; snow?: number; note?: string }

export const VIEWS: Record<string, View> = Object.fromEntries(Object.entries(raw as any).filter(([k, v]) => !k.startsWith('_') && (v as any)?.pos)) as any

export function resolvePoint(p: [number, number, Elev], heightAt: (x: number, z: number, fromY?: number) => number, out = new THREE.Vector3()): THREE.Vector3 {
  const x = +p[0], z = -p[1], e = p[2]
  return out.set(x, typeof e === 'string' && /^[+-]/.test(e) ? heightAt(x, z) + parseFloat(e) : +e, z)
}
