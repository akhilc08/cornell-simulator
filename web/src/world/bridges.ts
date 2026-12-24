// Bridges: geometry and deck profiles measured from the lidar (art/bridges/build.py). Decks are walkable, railings are solid.
import * as THREE from 'three'
import type { Ctx, Surface, WorldModule } from '../core/types'
import { meshUses } from '../core/arch/near'

interface Bridge { slug: string; name: string; a: [number, number]; u: [number, number]; s: [number, number]; L: number; tc: number; hw: number; prof: number[]; surface: Surface }
interface Meta { bridges: Bridge[]; palette: Record<string, { albedo: number[]; rough: number; metal: number }> }

const archModules = import.meta.glob('../core/arch-material.ts')

/** Used until the shared architecture material exists: flat albedo per material id. */
function fallback(ctx: Ctx, g: THREE.BufferGeometry, pal: Meta['palette']): void {
  const id = g.getAttribute('_matid'), c = g.getAttribute('color'), out = new Float32Array(id.count * 3)
  for (let i = 0; i < id.count; i++) {
    const m = pal[String(Math.round(id.getX(i)))]
    for (let k = 0; k < 3; k++) out[i * 3 + k] = (m?.albedo[k] ?? 0.4) * c.getComponent(i, k)
  }
  g.setAttribute('color', new THREE.BufferAttribute(out, 3))
}

/** Woven wire drawn analytically: coverage from the pixel footprint, so it thins to a veil with distance and never shimmers. */
function wireMaterial(ctx: Ctx): THREE.Material {
  const m = new THREE.MeshStandardMaterial({ color: 0x8b9191, roughness: 0.5, metalness: 0.7, transparent: true, depthWrite: false, side: THREE.DoubleSide })
  m.defines = { USE_UV: '' }
  m.onBeforeCompile = s => {
    s.fragmentShader = s.fragmentShader.replace('#include <alphamap_fragment>', `
      { vec2 q = vec2(vUv.x + vUv.y, vUv.x - vUv.y) / .075, w = fwidth(q) * .5 + 1e-4, d = abs(fract(q) - .5);
        vec2 c = clamp((.035 + w - (.5 - d)) / (2. * w), 0., 1.) * min(vec2(1.), .07 / (2. * w) + step(w, vec2(.035)));
        diffuseColor.a *= clamp(max(c.x, c.y), 0., 1.); }`)
  }
  return ctx.shade(m, { snow: 0 })
}

const mod: WorldModule = {
  name: 'bridges',
  async load(ctx, progress) {
    const [meta, gltf] = await Promise.all([ctx.assets.json<Meta>('bridges/bridges.json'), ctx.assets.gltf('bridges/bridges.glb')])
    progress(0.6)
    let opaque: THREE.Material | null = null
    const load = Object.values(archModules)[0]
    if (load) { try { opaque = (await ((await load()) as any).createArchMaterials(ctx)).opaque } catch (e) { console.warn('bridges: shared material not usable, flat colours instead', e) } }
    const shared = !!opaque
    opaque ??= ctx.shade(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.65 }))
    const wire = wireMaterial(ctx), root = new THREE.Group(); root.name = 'bridges'
    gltf.scene.traverse(o => {
      const src = o as THREE.Mesh; if (!src.isMesh) return
      const isWire = src.name.endsWith('wire'), geo = src.geometry.clone()
      if (!isWire && !shared) fallback(ctx, geo, meta.palette)
      const mesh = new THREE.Mesh(geo, isWire ? wire : opaque!)
      mesh.name = src.name; mesh.position.copy(src.position); mesh.castShadow = !isWire; mesh.receiveShadow = true
      root.add(mesh)
    })
    ctx.scene.add(root)
    meshUses(root)
    for (const b of meta.bridges) {
      const n: [number, number] = [-b.u[1], b.u[0]]
      const deck = (s: number) => { const t = Math.min(Math.max(s, 0), b.L); return ((b.prof[0] * t + b.prof[1]) * t + b.prof[2]) * t + b.prof[3] }
      ctx.addGround((x, z) => {
        const dx = x - b.a[0], dy = -z - b.a[1], s = dx * b.u[0] + dy * b.u[1], t = dx * n[0] + dy * n[1]
        return s < b.s[0] || s > b.s[1] || Math.abs(t - b.tc) > b.hw ? null : { y: deck(s), surface: b.surface }
      })
      const at = (s: number, t: number): [number, number] => [b.a[0] + b.u[0] * s + n[0] * t, -(b.a[1] + b.u[1] * s + n[1] * t)]
      for (const e of [-1, 1]) for (let s = b.s[0]; s < b.s[1] - 0.1; s += 10) {
        const q = Math.min(s + 10, b.s[1]), t0 = b.tc + e * (b.hw - 0.1), t1 = b.tc + e * (b.hw + 0.1), y = [deck(s), deck(q)]
        ctx.addCollider({ poly: [at(s, t0), at(q, t0), at(q, t1), at(s, t1)], y0: Math.min(...y) - 0.5, y1: Math.max(...y) + 1.3 })
      }
      const c = at(b.L / 2, b.tc), y = deck(b.L / 2), r = b.L / 2
      ctx.addPickable({ id: `bridge-${b.slug}`, name: b.name, box: new THREE.Box3(new THREE.Vector3(c[0] - r * Math.abs(b.u[0]) - b.hw, y - 3, c[1] - r * Math.abs(b.u[1]) - b.hw), new THREE.Vector3(c[0] + r * Math.abs(b.u[0]) + b.hw, y + 4, c[1] + r * Math.abs(b.u[1]) + b.hw)) })
    }
    progress(1)
  },
}
export default mod
