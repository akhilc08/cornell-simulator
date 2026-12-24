// Outdoor bronze: patina, streaks and recesses are baked from the shape itself (rain exposure, run-off, shelter), see art/monuments/bronze.py.
import * as THREE from 'three'
import type { Ctx } from '../../core/types'

export interface BronzeSpec { on: string; pos: [number, number, number]; lods: string[]; color: string; normal: string; orm: string; v: number; small?: Record<'color' | 'normal' | 'orm', string[]> }

/** color: albedo. normal: tangent space. orm: r = sky visibility, g = roughness, b = bare metal showing through the patina.
 *  level 0 has the full pictures, 1 and 2 the small ones (512, 256), so a statue across the quad costs a megabyte of the card and not seventeen. */
export function bronzeMaterial(ctx: Ctx, s: BronzeSpec, level = 0): { material: THREE.Material; fetch: () => Promise<unknown>; free: () => void } {
  const files = (['color', 'normal', 'orm'] as const).map(k => `${(level && s.small?.[k][level - 1]) || s[k]}?${s.v}`)
  const m = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 1, metalness: 1, envMapIntensity: 1 }); m.name = `bronze-${s.on}-${level}`; let got: THREE.Texture[] = [], asked: Promise<unknown> | null = null
  const fetch = () => asked ??= Promise.all(files.map(f => ctx.assets.ktx2(f))).then(([c, n, o]) => {
    got = [c, n, o]; c.colorSpace = THREE.SRGBColorSpace; for (const t of got) { t.anisotropy = 8; t.needsUpdate = true }
    m.map = c; m.normalMap = n; m.aoMap = m.roughnessMap = m.metalnessMap = o; m.needsUpdate = true
  })
  /** Off the card again; fetch() brings them back. Only while nothing shows this level. */
  const free = () => { for (const f of files) (ctx.assets as any).forget?.(f); for (const t of got) t.dispose(); got = []; asked = null }
  // Fine tool marks and corrosion below the texture's own resolution, fading out before they could shimmer.
  m.onBeforeCompile = q => {
    q.vertexShader = q.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vBr;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvBr = (modelMatrix * vec4(position, 1.)).xyz;')
    q.fragmentShader = q.fragmentShader.replace('#include <common>', `#include <common>
      varying vec3 vBr;
      float brH(vec3 p) { p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
      float brN(vec3 x) { vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(mix(mix(brH(i), brH(i + vec3(1, 0, 0)), f.x), mix(brH(i + vec3(0, 1, 0)), brH(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(brH(i + vec3(0, 0, 1)), brH(i + vec3(1, 0, 1)), f.x), mix(brH(i + vec3(0, 1, 1)), brH(i + vec3(1, 1, 1)), f.x), f.y), f.z); }`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
      { float fp = length(fwidth(vBr)), k = 1. - smoothstep(.0012, .005, fp); float g = brN(vBr * 260.) * .6 + brN(vBr * 610.) * .4; diffuseColor.rgb *= 1. + (g - .5) * .5 * k; roughnessFactor = clamp(roughnessFactor + (g - .5) * .22 * k, .12, 1.); }`)
  }
  m.customProgramCacheKey = () => 'bronze-1'
  return { material: ctx.shade(m, { snow: .55, wet: 1 }), fetch, free }
}
