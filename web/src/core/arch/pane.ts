// See-through glass for the few places where a real room stands behind it, and the cheap lamp-lit surface such rooms are made of.
// How to use both from a building file: docs/notes/pane.md.
//
// pane    one sheet that is only a mirror: sky, lawn and trees from archWorld(), laid over what is already in the picture. No second drawing of the scene.
//         It blends colour only. The alpha of the scene target belongs to the contact shading and the antialiasing (shade.ts, motion.ts) and stays untouched.
//         It writes no depth: haze, contact shade and reprojection then follow the room behind it, which has the hard edges. The mirrored world lies behind the pane too.
// tint    coloured glass, a layer of its own under the mirror: one blend can not both filter in colour and add.
// indoor  colour in COLOR_0.rgb (linear), its own light in COLOR_0.a. No textures, no shadows, no sky map: daylight that came through a window, and lamps.
import * as THREE from 'three'
import type { Ctx } from '../types'
import { MATERIAL_GLSL, type MaterialSet } from './set'
import { WORLD_GLSL } from './reflect'

const PLACE = /* glsl */`
{ vec4 p = vec4(transformed, 1.);
  #ifdef USE_BATCHING
    p = batchingMatrix * p;
  #endif
  #ifdef USE_INSTANCING
    p = instanceMatrix * p;
  #endif
  vArchP = (modelMatrix * p).xyz; }
`

/** Share of the light that gets through the glass itself (6 mm grey plate), besides what the surface mirrors. */
const THROUGH = 0.8

export function createPane(ctx: Ctx, set: MaterialSet, extra: Record<string, THREE.IUniform>): THREE.Material {
  const m = new THREE.MeshStandardMaterial({ color: 0x000000, roughness: 0.05, metalness: 0, transparent: true, depthWrite: false })
  m.blending = THREE.CustomBlending; m.blendEquation = THREE.AddEquation; m.blendSrc = THREE.OneFactor; m.blendDst = THREE.OneMinusSrcAlphaFactor; m.blendSrcAlpha = THREE.ZeroFactor; m.blendDstAlpha = THREE.OneFactor
  m.name = 'arch-pane'
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, set.uniforms, extra)
    s.vertexShader = s.vertexShader
      .replace('#include <common>', '#include <common>\nattribute vec4 color;\n#ifndef USE_UV1\nattribute vec2 uv1;\n#endif\nvarying vec2 vGm; varying vec3 vArchP; flat varying vec2 vGs; flat varying float vGa;')
      .replace('#include <project_vertex>', '#include <project_vertex>\nvGm = uv; vGs = max(uv1, vec2(.05)); vGa = color.r;\n' + PLACE)
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', '#include <common>\n' + MATERIAL_GLSL + 'varying vec2 vGm; varying vec3 vArchP; flat varying vec2 vGs; flat varying float vGa;')
      .replace('#include <lights_physical_pars_fragment>', '#include <lights_physical_pars_fragment>\n' + WORLD_GLSL)
      .replace('#include <map_fragment>', /* glsl */`
vec3 pN = transformDirectionByInverseViewMatrix(normalize(vNormal), viewMatrix), pV = normalize(cameraPosition - vArchP), pNw, pRefl; float pF;
{
  vec2 dx = dFdx(vGm), dy = dFdy(vGm); vec3 px = dFdx(vArchP), py = dFdy(vArchP), c1 = cross(py, pN), c2 = cross(pN, px), T = c1 * dx.x + c2 * dy.x, B = c1 * dx.y + c2 * dy.y;
  T /= max(length(T), 1e-9); B /= max(length(B), 1e-9);
  // Float glass is flat: each sheet leans a hair its own way, so the picture jumps from pane to pane, and bulges a little like a cushion. A tree 50 m away moves by 100 m times the bend:
  // waves of a hundredth, as they were here, folded the trees over themselves into swirls.
  vec2 q = vGm / vGs - .5; vec3 r = archRnd(ivec3(int(vGa * 255. + .5), int(vGs.x * 100.), 5));
  vec2 bend = (r.xy - .5) * .008 + q * (r.z - .3) * .009 + (vec2(texture2D(uArchNoise, vGm * vec2(.21, .09) + r.xy * 7.).r, texture2D(uArchNoise, vGm * vec2(.13, .11) + r.yz * 5.).b) - .5) * .0014;
  pNw = normalize(pN + T * bend.x + B * bend.y);
  float c = clamp(dot(pNw, pV), .02, 1.), f = .043 + .957 * pow(1. - c, 5.); pF = 2. * f / (1. + f); pF = 2. * pF / (1. + pF);      // two sheets with air between
  vec3 R = reflect(-pV, pNw); if (dot(R, pN) < .01) R = normalize(R + pN * (.01 - dot(R, pN)));
  pRefl = archWorld(vArchP, pN, R, .015);
}`)
      // Nothing here is lit: the mirrored world and the glint of the sun or moon are all there is. With three's lighting left in, the pane vanished under OpenGL. aomap_fragment stays: heroes.ts hangs the dissolve on it.
      .replace('#include <normal_fragment_maps>', '').replace('#include <lights_physical_fragment>', '').replace('#include <lights_fragment_begin>', '').replace('#include <lights_fragment_maps>', '').replace('#include <lights_fragment_end>', '')
      .replace('#include <opaque_fragment>', `
{
  vec3 h = normalize(pV + faKeyDir); float nh = max(dot(pNw, h), 0.), nl = dot(pN, faKeyDir), a2 = 6.25e-6, d = nh * nh * (a2 - 1.) + 1.;
  float glint = nl > 0. ? a2 / (PI * d * d) * .25 * pF * vFaCloud : 0.; if (glint > 1e-4) glint *= faSunShadowFast(vArchP);
  outgoingLight = pRefl * pF + min(faKeyE * glint, vec3(40.)); if (!(dot(outgoingLight, vec3(1.)) < 6e3)) outgoingLight = vec3(0.);
  diffuseColor.a = 1. - (1. - pF) * ${THROUGH.toFixed(2)};
}
#include <opaque_fragment>`)
  }
  m.customProgramCacheKey = () => 'arch-pane-6'
  return ctx.shade(m, { snow: 0, wet: 0 })
}

/** Coloured glass: takes its share of red, green and blue from what is already in the picture. Drawn just before the mirror of the same sheet, and only where a building asks for it. */
export function createTint(): THREE.Material {
  const m = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, depthWrite: false }); m.name = 'arch-tint'
  m.blending = THREE.CustomBlending; m.blendEquation = THREE.AddEquation; m.blendSrc = THREE.ZeroFactor; m.blendDst = THREE.SrcColorFactor; m.blendSrcAlpha = THREE.ZeroFactor; m.blendDstAlpha = THREE.OneFactor
  m.onBeforeCompile = s => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 color; varying vec3 vTint;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvTint = color.rgb;')
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vTint;').replace('#include <opaque_fragment>', 'outgoingLight = vTint;\n#include <opaque_fragment>')
  }
  m.customProgramCacheKey = () => 'arch-tint-1'
  return m
}

export function createIndoor(ctx: Ctx): THREE.Material {
  const m = new THREE.MeshBasicMaterial({ color: 0xffffff }); m.name = 'arch-indoor'
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { uNight: ctx.globals.uNight, uDusk: ctx.globals.uDusk, uSkyE: ctx.globals.uSkyE, uSunE: ctx.globals.uSunE })
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 color; varying vec4 vIn; varying vec3 vInN;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
vIn = color; vInN = normal;`)      // landmarks are not turned: their normals are the world's
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec4 vIn; varying vec3 vInN; uniform float uNight, uDusk; uniform vec3 uSkyE, uSunE;')
      .replace('#include <opaque_fragment>', /* glsl */`
{
  // Lamps hang overhead: table tops get most, walls and faces a good half, the ceiling what comes back from the floor. On all day, as in any library.
  float level = uNits * 68. * (1. + 20. * uDusk * (1. - uNight)), lamp = level * 2.2 / (2.2 + level) * mix(.75, 1., smoothstep(.02, .3, uNight)), up = normalize(vInN).y;
  vec3 warm = vec3(1., .46, .12), day = (uSkyE * .085 + uSunE * .006) * RECIPROCAL_PI;
  outgoingLight = vIn.rgb * (day * (.75 + .25 * up) + warm * lamp * (up > 0. ? .42 + .38 * up : .42 + .16 * up)) + vIn.a * lamp * mix(warm, vec3(1., .80, .50), vIn.a) * mix(1.5, 5., smoothstep(.6, 1., vIn.a));
}
#include <opaque_fragment>`)
  }
  m.customProgramCacheKey = () => 'arch-indoor-2'
  return ctx.shade(m, { snow: 0, wet: 0 })
}
