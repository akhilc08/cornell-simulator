// Road paint: a thin skin over the asphalt that has worn through on the high stones and along the wheel tracks.
import * as THREE from 'three'
import type { Ctx } from '../../core/types'

/** Vertex colour = paint colour (linear), alpha = how worn (0 fresh .. 1 almost gone). uv in metres. */
export async function paintMaterial(ctx: Ctx): Promise<THREE.Material> {
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, vertexColors: true, roughness: 0.62, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 })
  m.defines = { ...(m.defines ?? {}), USE_UV: '' }
  m.onBeforeCompile = s => {
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      float pHash(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
      float pNoise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(pHash(i), pHash(i+vec2(1,0)), f.x), mix(pHash(i+vec2(0,1)), pHash(i+vec2(1,1)), f.x), f.y); }`)
      .replace('#include <color_fragment>', `
      { float wear = vColor.a; vec2 q = vUv; float px = max(fwidth(q.x), fwidth(q.y));
        float grain = pNoise(q * 190.) * .5 + pNoise(q * 71.) * .3 + pNoise(q * 23.) * .2, patchy = pNoise(q * 3.1 + 7.) * .6 + pNoise(q * .7 + 3.) * .4;
        float k = wear * (.55 + .9 * patchy), a = 1. - smoothstep(k - .16, k + .16, 1. - grain) * 0. - smoothstep(-.12, .12, k - grain * .92 - .06);
        a = mix(a, 1. - clamp(k * 1.02 - .06, 0., 1.) , smoothstep(.004, .03, px));
        diffuseColor.rgb *= vColor.rgb * (.86 + .2 * patchy); diffuseColor.a *= clamp(a, 0., 1.); }`)
  }
  return ctx.shade(m, { snow: 1 })
}
