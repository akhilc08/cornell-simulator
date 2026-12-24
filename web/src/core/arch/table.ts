// art/materials.json as the shader sees it: a few numbers per material id.
import * as THREE from 'three'
import type { Surface } from '../types'
import raw from '../../../../art/materials.json'

export interface ArchMaterial {
  id: number; name: string; kind: 'wall' | 'metal' | 'roof' | 'wood' | 'ground'
  /** metres covered by one texture tile */ tile: [number, number]
  /** metres between bed joints, and per brick, slab or panel, where regular */ course?: number; module?: number
  joints: boolean; tint: boolean
  /** mean linear base colour */ albedo: [number, number, number]
  rough: number; metal: number; /** millimetres */ relief: number
  surface: Surface; snow: number; use?: string
}

export const MATERIALS = (raw as any).materials as ArchMaterial[]
/** Room for names that are added later, without a new shader. */
export const ARCH_N = 96
const byName = new Map(MATERIALS.map(m => [m.name, m]))

/** Name to id. Throws for unknown names, so that a typo is found at once. */
export function matId(name: string): number {
  const m = byName.get(name); if (!m) throw new Error(`"${name}" is not in art/materials.json`)
  return m.id
}
export const matByName = (name: string): ArchMaterial => MATERIALS[matId(name)]

/** Steps and walks at buildings are shovelled: snow stays in their corners only. */
const SWEPT = new Set(['granite_grey', 'bluestone_smooth', 'bluestone_paver', 'concrete_walk', 'brick_paver', 'precast_paver'])

/** How a surface ages: [soot and dirt streaks, moss, lichen, tone]. Tone: 0 grey dirt, 1 rust, 2 copper run-off, 3 white bloom. */
function ageing(m: ArchMaterial): [number, number, number, number] {
  const n = m.name
  if (m.kind === 'ground') return [0, 0, 0, 0]
  if (n.startsWith('copper')) return [0.5, 0, 0, 2]
  if (n === 'corten' || n === 'iron_black') return [0.45, 0, 0, 1]
  if (n.startsWith('limestone') || n.startsWith('sandstone') || n === 'marble_white') return [0.85, 0.35, 0.35, 0]
  if (n.startsWith('llenroc')) return [0.55, 0.45, 0.55, 0]
  if (n.startsWith('brick')) return [0.55, 0.3, 0.1, 3]
  if (n.startsWith('concrete')) return [0.9, 0.3, 0.15, 0]
  if (n.startsWith('slate') || n === 'asphalt_shingle' || n === 'roof_tile_clay') return [0.4, 0.5, 0.5, 0]
  if (m.kind === 'roof') return [0.4, 0.1, 0.05, 0]
  if (m.kind === 'wood') return [0.45, 0.15, 0, 0]
  return [0.35, 0, 0, 0]
}

/** Vec4 arrays indexed by id. A: tile u, tile v, relief in metres, first layer. B: roughness, metalness, variants (0 = jointless, blend two offsets), module. C: mean albedo, how readily snow settles (+ 2 for roofs and ground, where it also lies on slopes). D: ageing. */
export function tables() {
  const v = () => Array.from({ length: ARCH_N }, () => new THREE.Vector4(1, 1, 0, 0))
  const A = v(), B = v(), C = v(), D = v()
  for (const m of MATERIALS) {
    A[m.id].set(m.tile[0], m.tile[1], m.relief / 1000, m.id)
    B[m.id].set(m.rough, m.metal, m.joints ? 1 : 0, m.module ?? 0)
    C[m.id].set(...m.albedo, m.snow * (SWEPT.has(m.name) ? 0.3 : /rock|rubble/.test(m.name) ? 0.55 : 1) + (m.kind === 'roof' || m.kind === 'ground' ? 2 : 0))
    D[m.id].set(...ageing(m))
  }
  return { A, B, C, D }
}
