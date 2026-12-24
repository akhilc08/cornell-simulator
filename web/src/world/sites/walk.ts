// Where people can stand in a place: the triangles of its card, sorted into 2 m squares.
import * as THREE from 'three'
import type { Surface } from '../../core/types'
import { MATERIALS } from '../../core/arch-material'

export class Walk {
  private p: Float32Array
  private ix: ArrayLike<number>
  private word: Surface[]
  private grid = new Map<number, number[]>()
  readonly x0: number; readonly x1: number; readonly z0: number; readonly z1: number

  /** pos: scene metres. id: material number of every corner. */
  constructor(pos: Float32Array, ix: ArrayLike<number>, id: ArrayLike<number>) {
    this.p = pos; this.ix = ix; let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity
    for (let i = 0; i < pos.length; i += 3) { x0 = Math.min(x0, pos[i]); x1 = Math.max(x1, pos[i]); z0 = Math.min(z0, pos[i + 2]); z1 = Math.max(z1, pos[i + 2]) }
    this.x0 = x0; this.x1 = x1; this.z0 = z0; this.z1 = z1; this.word = []
    for (let t = 0; t < ix.length; t += 3) {
      const a = ix[t] * 3, b = ix[t + 1] * 3, c = ix[t + 2] * 3; this.word.push(MATERIALS[id[ix[t]]]?.surface ?? 'stone')
      const i0 = Math.floor(Math.min(pos[a], pos[b], pos[c]) / 2), i1 = Math.floor(Math.max(pos[a], pos[b], pos[c]) / 2), j0 = Math.floor(Math.min(pos[a + 2], pos[b + 2], pos[c + 2]) / 2), j1 = Math.floor(Math.max(pos[a + 2], pos[b + 2], pos[c + 2]) / 2)
      for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const k = (i + 4096) * 8192 + j + 4096; let l = this.grid.get(k); if (!l) this.grid.set(k, l = []); l.push(t) }
    }
  }

  /** Highest surface here that is not above fromY. */
  at(x: number, z: number, fromY: number): { y: number; surface: Surface } | null {
    if (x < this.x0 || x > this.x1 || z < this.z0 || z > this.z1) return null
    const l = this.grid.get((Math.floor(x / 2) + 4096) * 8192 + Math.floor(z / 2) + 4096); if (!l) return null
    const p = this.p, ix = this.ix; let best = -Infinity, who = -1
    for (const t of l) {
      const A = ix[t] * 3, B = ix[t + 1] * 3, C = ix[t + 2] * 3, x0 = p[A], z0 = p[A + 2], ux = p[B] - x0, uz = p[B + 2] - z0, vx = p[C] - x0, vz = p[C + 2] - z0, d = ux * vz - vx * uz; if (Math.abs(d) < 1e-9) continue
      const a = ((x - x0) * vz - vx * (z - z0)) / d, b = (ux * (z - z0) - (x - x0) * uz) / d; if (a < -1e-4 || b < -1e-4 || a + b > 1.0002) continue
      const y = p[A + 1] + a * (p[B + 1] - p[A + 1]) + b * (p[C + 1] - p[A + 1]); if (y <= fromY && y > best) { best = y; who = t }
    }
    return who < 0 ? null : { y: best, surface: this.word[who / 3] }
  }
}
void THREE
