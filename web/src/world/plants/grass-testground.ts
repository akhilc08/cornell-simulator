// A small stand-in lawn for working on grass alone (?grassground=1), and an example of how a terrain talks to the grass.
import * as THREE from 'three'
import type { Ctx } from '../../core/types'
import { CLASS, GRASSY, type GroundData } from '../terrain/ground-data'
import { GRASS_GROUND_GLSL, GROUND_LAYER, grassGroundUniforms } from './grass-ground'

export function testGround(ctx: Ctx, g: GroundData): THREE.Object3D & { follow(p: THREE.Vector3): void } {
  const N = 320, geo = new THREE.PlaneGeometry(N, N, N, N).rotateX(-Math.PI / 2), mat = new THREE.MeshStandardMaterial({ roughness: 0.95 })
  mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, grassGroundUniforms, ctx.globals, { tCls: { value: g.classTexture() } })
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vTg;').replace('#include <project_vertex>', '#include <project_vertex>\nvTg = (modelMatrix * vec4(transformed, 1.)).xyz;')
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      varying vec3 vTg; uniform sampler2D tCls; uniform vec3 uSunDir; uniform vec4 uSeason;
      ${GRASS_GROUND_GLSL}
      float tgH(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
      float tgN(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(tgH(i), tgH(i+vec2(1,0)), f.x), mix(tgH(i+vec2(0,1)), tgH(i+vec2(1,1)), f.x), f.y); }
      float tgG(ivec2 c){ int k = int(texelFetch(tCls, c, 0).r * 255. + .5); return (k == 1 || k == 2 || k == 3 || k == 21) ? 1. : 0.; }`)
      .replace('#include <color_fragment>', `
        vec2 q = (vTg.xz - vec2(${g.x0.toFixed(1)}, ${g.z0.toFixed(1)})) / ${g.surfaceInfo.step.toFixed(2)} - .5; ivec2 i = ivec2(floor(q)); vec2 f = fract(q);
        float cover = mix(mix(tgG(i), tgG(i + ivec2(1, 0)), f.x), mix(tgG(i + ivec2(0, 1)), tgG(i + 1), f.x), f.y);
        cover = smoothstep(.42, .58, cover + (tgN(vTg.xz * 9.) - .5) * .25);
        int k = int(texelFetch(tCls, i + ivec2(greaterThan(f, vec2(.5))), 0).r * 255. + .5);
        vec3 gr = vec3(.066,.098,.026) * uSeason.x + vec3(.06,.092,.029) * uSeason.y + vec3(.074,.092,.032) * uSeason.z + vec3(.112,.1,.056) * uSeason.w;
        gr *= (.75 + .5 * tgN(vTg.xz * .13)) * (.85 + .3 * tgN(vTg.xz * .9)) * mix(vec3(1.), vec3(1.25, 1.02, .85), tgN(vTg.xz * .31 + 40.) * .5);
        vec3 paving = k == 9 ? vec3(.34,.32,.29) : k >= 10 && k <= 12 ? vec3(.11) : k == 23 ? vec3(.2) : k == 4 ? vec3(.09,.07,.045) : vec3(.2,.18,.15);
        vec3 alb = mix(paving, gr, cover);
        if (uGroundOut > .5) { gl_FragColor = vec4(alb, cover); return; }
        diffuseColor.rgb = grassGround(alb, cover, vTg, normalize(cameraPosition - vTg), uSunDir);`)
  }
  mat.customProgramCacheKey = () => 'grass-testground'
  ctx.shade(mat, { snow: 1 })
  const m = new THREE.Mesh(geo, mat); m.receiveShadow = true; m.frustumCulled = false; m.layers.enable(GROUND_LAYER); m.name = 'grass-testground'
  let cx = NaN, cz = NaN
  return Object.assign(m, { follow(p: THREE.Vector3) {
    const x = Math.round(p.x / 16) * 16, z = Math.round(p.z / 16) * 16; if (x === cx && z === cz) return
    cx = x; cz = z; m.position.set(x, 0, z); m.updateMatrixWorld()
    const a = geo.getAttribute('position'), n = geo.getAttribute('normal')
    for (let i = 0; i < a.count; i++) {
      const px = a.getX(i) + x, pz = a.getZ(i) + z; a.setY(i, g.height(px, pz))
      const nx = g.height(px - 1, pz) - g.height(px + 1, pz), nz = g.height(px, pz - 1) - g.height(px, pz + 1), l = Math.hypot(nx, 2, nz); n.setXYZ(i, nx / l, 2 / l, nz / l)
    }
    a.needsUpdate = n.needsUpdate = true
  } })
}
void CLASS; void GRASSY
