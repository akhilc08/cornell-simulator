// The few materials that are not architecture: printed things, marks on the ground, and the card that tells the grass where nothing grows.
import * as THREE from 'three'
import type { Ctx } from '../../core/types'
import { MATERIALS } from '../../core/arch-material'

const made = new WeakMap<object, Map<string, Promise<THREE.Material>>>()
function once(ctx: Ctx, key: string, f: () => Promise<THREE.Material>): Promise<THREE.Material> {
  let m = made.get(ctx.renderer); if (!m) made.set(ctx.renderer, m = new Map()); let p = m.get(key); if (!p) m.set(key, p = f()); return p
}
const picture = (ctx: Ctx, path: string) => path.endsWith('.ktx2') ? ctx.assets.ktx2(path) as Promise<THREE.Texture> : ctx.assets.image(path, { srgb: true })

/** Posters, maps and lettering behind glass or on metal. COLOR_0 multiplies the picture. */
export const printMaterial = (ctx: Ctx, path: string): Promise<THREE.Material> => once(ctx, 'print ' + path, async () => {
  const t = await picture(ctx, path); t.colorSpace = THREE.SRGBColorSpace
  const m = new THREE.MeshStandardMaterial({ map: t, vertexColors: true, roughness: 0.62, metalness: 0 }); m.name = 'site-print'; return ctx.shade(m, { snow: 0.2, wet: 0.5 })
})

/** Cracks, stains, gum, paint, moss: rgb and cover, lying a hair above what they mark. */
export const decalMaterial = (ctx: Ctx, path: string): Promise<THREE.Material> => once(ctx, 'decal ' + path, async () => {
  const t = await picture(ctx, path); t.colorSpace = THREE.SRGBColorSpace
  const m = new THREE.MeshStandardMaterial({ map: t, vertexColors: true, transparent: true, depthWrite: false, roughness: 0.85, metalness: 0, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 }); m.name = 'site-decal'; return ctx.shade(m)
})

/** Never seen by the eye. When the grass photographs the ground from above it reads this: colour of the paving, no living grass. */
export const cardMaterial = (ctx: Ctx): Promise<THREE.Material> => once(ctx, 'card', async () => new THREE.ShaderMaterial({
  name: 'site-card', vertexShader: 'attribute vec3 albedo; varying vec3 vA; void main() { vA = albedo; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'varying vec3 vA; void main() { gl_FragColor = vec4(vA, 0.); }',
}))
/** Base colour of every corner from its material and tint. */
export function albedoOf(geo: THREE.BufferGeometry): Float32Array {
  const id = geo.getAttribute('_matid'), c = geo.getAttribute('color'), o = new Float32Array(id.count * 3)
  for (let i = 0; i < id.count; i++) { const a = MATERIALS[Math.round(id.getX(i))]?.albedo ?? [0.3, 0.3, 0.3]; for (let k = 0; k < 3; k++) o[i * 3 + k] = a[k] * (c ? c.getComponent(i, k) : 1) }
  return o
}
