// The shared architecture materials. Usage and vertex format: docs/notes/materials.md.
//   const { opaque, glass } = await createArchMaterials(ctx)     two materials for every building, bridge and landmark
//   const set = await materialSet(ctx)                           the texture arrays alone, for ground, rock and props: spread set.uniforms, include MATERIAL_GLSL, call matSample(id, uvMetres)
import * as THREE from 'three'
import type { Ctx, Quality } from './types'
import { getMaterialSet, type MaterialSet } from './arch/set'
import { createOpaque } from './arch/opaque'
import { createGlass } from './arch/glass'
import { createIndoor, createPane, createTint } from './arch/pane'
import { createSurround } from './arch/reflect'
import { createRooms } from './arch/room'
import { dress, undress, type WeatherInfo } from './arch/weather'

export { MATERIALS, matId, matByName, type ArchMaterial } from './arch/table'
export { MATERIAL_GLSL, type MaterialSet } from './arch/set'

export interface ArchMaterials {
  opaque: THREE.Material; glass: THREE.Material; set: MaterialSet
  /** See-through glass, and what stands in the lit room behind it: docs/notes/pane.md. */
  pane: THREE.Material; tint: THREE.Material; indoor: THREE.Material
  /** The opaque material for one mesh of a landmark, with the weather map its file names (glTF extras `weather`). Waits for the map. Without one: the shared material. */
  dress(info?: WeatherInfo | null): Promise<THREE.Material>
  /** Call when that mesh goes. */
  undress(m: THREE.Material): void
}

/** Relief: steps, reach in metres, shadow steps. */
const RELIEF: Record<Quality, [number, number, number]> = { low: [0, 0, 0], medium: [14, 12, 5], high: [32, 22, 9], ultra: [56, 40, 16] }
const made = new WeakMap<object, Promise<ArchMaterials>>()

/** One pair per page, however often it is called. */
export function createArchMaterials(ctx: Ctx): Promise<ArchMaterials> {
  let p = made.get(ctx.renderer)
  if (!p) made.set(ctx.renderer, p = (async () => {
    const set = getMaterialSet(ctx), q = { value: new THREE.Vector4() }
    const quality = (v: Quality) => { q.value.set(...RELIEF[v], +set.tall) }; quality(ctx.quality); ctx.on('quality', quality); void set.ready.then(() => quality(ctx.quality))
    const around = createSurround(ctx), rooms = createRooms(ctx)
    const opaque = createOpaque(ctx, set, q)
    return { opaque, glass: createGlass(ctx, set, { ...around.uniforms, ...rooms.uniforms }), pane: createPane(ctx, set, around.uniforms), tint: createTint(), indoor: createIndoor(ctx), set, dress: i => dress(ctx, opaque, i), undress: m => void undress(ctx, m) }
  })())
  return p
}

export async function materialSet(ctx: Ctx): Promise<MaterialSet> { return getMaterialSet(ctx) }
