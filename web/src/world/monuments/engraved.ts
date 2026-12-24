// Incised lettering and ornament. One distance-field atlas holds every inscription; the shader turns it into a V-cut with dirt in it,
// sharp at any distance. The quads lie a millimetre in front of the stone and only cover what is cut.
import * as THREE from 'three'
import type { Ctx } from '../../core/types'

/** at: lower left corner; u, v: the two edges (campus metres). px: x, y, w, h in the atlas. depth: cut in mm. tint: linear colour in the cut, a = how strongly. */
export interface Engraving { id: string; at: number[]; u: number[]; v: number[]; px: [number, number, number, number]; depth: number; tint: [number, number, number, number]; raised?: boolean; metal?: number }

const S = (p: number[]) => new THREE.Vector3(p[0], p[2], -p[1])
export function engravedQuad(e: Engraving, size: [number, number]): THREE.BufferGeometry {
  const a = S(e.at), u = S(e.u), v = S(e.v), n = u.clone().cross(v).normalize(), g = new THREE.BufferGeometry(); a.addScaledVector(n, .0012)
  const P = [a, a.clone().add(u), a.clone().add(u).add(v), a.clone().add(v)], [x, y, w, h] = e.px, f = (q: number[]) => new THREE.Float32BufferAttribute(q.concat(q, q, q), q.length)
  g.setAttribute('position', new THREE.Float32BufferAttribute(P.flatMap(q => q.toArray()), 3)); g.setAttribute('normal', f(n.toArray()))
  g.setAttribute('uv', new THREE.Float32BufferAttribute([x, y + h, x + w, y + h, x + w, y, x, y].map((q, i) => q / size[i % 2]), 2))
  g.setAttribute('aCut', f([e.depth * (e.raised ? -1 : 1), u.length() / w, e.metal ?? 0])); g.setAttribute('aInk', f(e.tint)); g.setIndex([0, 1, 2, 0, 2, 3]); return g
}

export async function engravedMaterial(ctx: Ctx, E: { v: number; atlas: string; size: [number, number]; range: number }): Promise<THREE.Material> {
  const t = await ctx.assets.ktx2(`${E.atlas}?${E.v}`); t.colorSpace = THREE.NoColorSpace; t.anisotropy = 16; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.needsUpdate = true
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .8, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 }); m.name = 'engraved'
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { uSdf: { value: t }, uSdfR: { value: new THREE.Vector3(E.range, 1 / E.size[0], 1 / E.size[1]) } })
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 aCut; attribute vec4 aInk; varying vec3 vCut; varying vec4 vInk; varying vec2 vSu; varying vec3 vSx, vSy;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvCut = aCut; vInk = aInk; vSu = uv;')
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      uniform sampler2D uSdf; uniform vec3 uSdfR; varying vec3 vCut; varying vec4 vInk; varying vec2 vSu; vec3 enN; float enM;
      float enD(vec2 p) { return (texture2D(uSdf, p).r - .5) * uSdfR.x * vCut.y; }        // metres inside the stroke`)
      .replace('#include <map_fragment>', `{
        float d = enD(vSu), px = max(length(dFdx(vSu)), length(dFdy(vSu)) * 1.) / uSdfR.y * vCut.y, e = px * .6 + 2e-5; vec2 h = uSdfR.yz * 1.2;
        vec2 g = vec2(enD(vSu + vec2(h.x, 0.)) - enD(vSu - vec2(h.x, 0.)), enD(vSu - vec2(0., h.y)) - enD(vSu + vec2(0., h.y))) / (2.4 * vCut.y);
        float cover = smoothstep(-e, e, d), depth = abs(vCut.x) * .001, slope = smoothstep(depth * 1.1, depth * .4, d) * sign(vCut.x) * .95, deep = smoothstep(0., depth, d);
        diffuseColor = vec4(vInk.rgb, cover * clamp(vInk.a * (.55 + .45 * deep), 0., 1.));
        vec3 X = normalize(dFdx(vViewPosition) * dFdy(vSu.y) - dFdy(vViewPosition) * dFdx(vSu.y)); X *= sign(dFdx(vSu.x) * dFdy(vSu.y) - dFdy(vSu.x) * dFdx(vSu.y)) * -1.; enN = vec3(g * slope, 1.); enM = vCut.z; }`)
      .replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nmetalnessFactor = enM; if (enM > .5) roughnessFactor = .38;')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      { vec3 px = dFdx(-vViewPosition), py = dFdy(-vViewPosition); vec2 a = dFdx(vSu), b = dFdy(vSu); vec3 c1 = cross(py, normal), c2 = cross(normal, px); vec3 T = normalize(c1 * a.x + c2 * b.x), B = normalize(c1 * a.y + c2 * b.y); normal = normalize(T * enN.x - B * enN.y + normal * enN.z); }`)
  }
  m.customProgramCacheKey = () => 'engraved-1'
  return ctx.shade(m, { snow: 0 })
}
