// The one glass material of all architecture. Every opening is a hole into a room: sky and surroundings on the pane, blinds behind it, then walls, floor, ceiling and lamps in true perspective.
import * as THREE from 'three'
import type { Ctx } from '../types'
import { MATERIAL_GLSL, type MaterialSet } from './set'
import { WORLD_GLSL } from './reflect'
import { ROOM_GLSL } from './room'

const VERT_PARS = /* glsl */`
attribute vec4 color; attribute vec4 _lights; attribute vec3 _frame; attribute float _room;
#ifndef USE_UV1
attribute vec2 uv1;
#endif
varying vec2 vGm; varying vec3 vArchP; flat varying vec2 vGs; flat varying vec4 vGa, vGl, vGf;
`
const VERT = /* glsl */`
vGm = uv; vGs = max(uv1, vec2(.05)); vGa = color; vGl = _lights; vGf = vec4(_frame.r + _frame.g + _frame.b > 0. ? _frame : vec3(.78, .76, .7), _room);
if (vGl.x < .5) { vGl = vec4(max(1., round(vGs.x / (vGs.x * vGs.y < 2.5 ? .5 : 1.5))), max(1., round(vGs.y / (vGs.x * vGs.y < 2.5 ? .6 : 1.8))), 0., 0.); }
{ vec4 p = vec4(transformed, 1.);
  #ifdef USE_BATCHING
    p = batchingMatrix * p;
  #endif
  #ifdef USE_INSTANCING
    p = instanceMatrix * p;
  #endif
  vArchP = (modelMatrix * p).xyz; }
`

const FRAG_PARS = /* glsl */`
varying vec2 vGm; varying vec3 vArchP; flat varying vec2 vGs; flat varying vec4 vGa, vGl, vGf;
uniform float uNight, uDusk;
vec3 gSun, gSunL;                         // sun and moon on the pane after shadows, and where it comes from (room frame)
vec3 gT, gB, gN;
`
const LIGHT_PARS = /* glsl */`
void RE_Direct_Glass(const in IncidentLight directLight, const in vec3 gp, const in vec3 gn, const in vec3 gv, const in vec3 gc, const in PhysicalMaterial material, inout ReflectedLight reflectedLight) {
  RE_Direct_Physical(directLight, gp, gn, gv, gc, material, reflectedLight);
  vec3 L = transformDirectionByInverseViewMatrix(directLight.direction, viewMatrix); float z = dot(L, gN);
  if (z > 0. && dot(directLight.color, vec3(1.)) > dot(gSun, vec3(1.))) { gSun = directLight.color; gSunL = vec3(dot(L, gT), dot(L, gB), z); }
}
#undef RE_Direct
#define RE_Direct RE_Direct_Glass
`

const SURFACE = /* glsl */`
float gFrame, gRough, gF; vec2 gSlope, gCell; vec3 gNw, gV, gRefl; Room gRoom;
{
  gN = transformDirectionByInverseViewMatrix(normalize(vNormal), viewMatrix); gV = cameraPosition - vArchP; float dist = length(gV); gV /= dist; if (!gl_FrontFacing) gN = -gN;
  vec2 dx = dFdx(vGm), dy = dFdy(vGm); vec3 px = dFdx(vArchP), py = dFdy(vArchP);
  { vec3 c1 = cross(py, gN), c2 = cross(gN, px); gT = c1 * dx.x + c2 * dy.x; gB = c1 * dx.y + c2 * dy.y; float lt = length(gT), lb = length(gB);
    if (lt < 1e-12 || lb < 1e-12) { gT = abs(gN.y) > .98 ? vec3(1., 0., 0.) : normalize(cross(vec3(0., 1., 0.), gN)); gB = cross(gN, gT); } else { gT /= lt; gB /= lb; } }
  float pix = max(length(dx), length(dy));                              // metres per pixel on the pane
  int seed = int(vGa.x * 65535.) + int(floor(vGs.x * 100.)) * 7;

  // Panes. Small ones are old: each sits a little askew in its putty and the glass itself is wavy. Large ones are flat but bulge like cushions.
  vec2 cell = vGs / vGl.xy, pq = vGm / cell, pid = floor(pq), pf = pq - pid; vec3 r = archRnd(ivec3(pid, seed));
  float old = 1. - smoothstep(.75, 1.25, max(cell.x, cell.y)), seen = 1. - smoothstep(.15, .6, pix / min(cell.x, cell.y));
  vec2 bend = (r.xy - .5) * mix(.012, .034, old);
  vec2 wq = vGm * vec2(1.1, .42) + r.xy * 9.; bend += (vec2(texture2D(uArchNoise, wq).r, texture2D(uArchNoise, wq * .8 + .43).b) - .5) * vec2(.034, .018) * old * (1. - smoothstep(.02, .12, pix));
  bend += (pf - .5) * (r.z - .25) * .009 * (1. - old);      // modern plate: a slight cushion, or the trees in it fold into swirls
  vec3 n = normalize(gN + (gT * bend.x + gB * bend.y) * seen);

  // Reflection
  float c = clamp(dot(n, gV), .02, 1.), f1 = .043 + .957 * pow(1. - c, 5.); gF = 2. * f1 / (1. + f1); gF = mix(2. * gF / (1. + gF), gF, old);
  vec3 R = reflect(-gV, n); if (dot(R, gN) < .01) R = normalize(R + gN * (.01 - dot(R, gN)));
  gRough = mix(.05, .5, vGa.w); gRefl = archWorld(vArchP, gN, R, gRough);

  // Bars and frame drawn by the shader where the mesh has none
  vec2 edge = min(vGm, vGs - vGm), bar = (.5 - abs(pf - .5)) * cell; float e = min(edge.x, edge.y), aa = max(pix * .7, 1e-4);
  gFrame = vGl.w > 0. ? clamp((vGl.w - e) / aa * .5 + .5, 0., 1.) : 0.;
  if (vGl.z > 0.) { vec2 b = clamp((vGl.z * .5 - bar) / aa * .5 + .5, 0., 1.) * min(vec2(1.), vGl.z / aa); b *= step(vec2(.5), min(pq, vGl.xy - pq) / max(vec2(.5), .0001)) ; gFrame = max(gFrame, max(b.x, b.y)); }

  // The room
  vec3 d = vec3(dot(-gV, gT), dot(-gV, gB), dot(gV, gN));
  gRoom = archRoom(vGm, d, vGs, vGa, vGf.w, cell, vGl.z, pix, dist); gSlope = d.xy / max(d.z, .04); gCell = cell;
  float dust = .012 + .05 * smoothstep(.06, .0, min(min(pf.x, 1. - pf.x) * cell.x, pf.y * cell.y)) * texture2D(uArchNoise, vGm * 1.7).r;
  diffuseColor.rgb = mix(vec3(dust * .35), vGf.rgb, gFrame); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.5), vGa.w * .6 * (1. - gFrame));
  gNw = normalize(mix(n, gN, gFrame)); gRough = mix(gRough, .45, gFrame);
}
`
const FINISH = /* glsl */`
{
  vec3 E = faAmbient(vArchP, gN) * uShadeOpt.z + faSkyOpen(gN) * (1. - uShadeOpt.z);
  vec3 inside = archRoomLight(gRoom, vGm, gSlope, E, gSun, gSunL, vGs, gCell, max(uNight, .05 * uDusk), uNits * (1. + 32. * uDusk * (1. - uNight))) * (1. - gF) * .92;
  reflectedLight.indirectSpecular = reflectedLight.indirectSpecular * gFrame + (inside * (1. - .75 * vGa.w) + gRefl * gF) * (1. - gFrame);
}
`

export function createGlass(ctx: Ctx, set: MaterialSet, extra: Record<string, THREE.IUniform>): THREE.Material {
  const m = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.05, metalness: 0 })
  m.name = 'arch-glass'
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, set.uniforms, extra, { uNight: ctx.globals.uNight, uDusk: ctx.globals.uDusk })
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + VERT_PARS).replace('#include <project_vertex>', '#include <project_vertex>\n' + VERT)
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', '#include <common>\n' + MATERIAL_GLSL + FRAG_PARS)
      .replace('#include <lights_physical_pars_fragment>', '#include <lights_physical_pars_fragment>\n' + LIGHT_PARS + WORLD_GLSL + ROOM_GLSL)
      .replace('#include <map_fragment>', 'gSun = vec3(0.); gSunL = vec3(0., 0., 1.);\n' + SURFACE)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = gRough;')
      .replace('#include <normal_fragment_maps>', 'normal = normalize((viewMatrix * vec4(gNw, 0.)).xyz);\n#include <normal_fragment_maps>')
      .replace('#include <aomap_fragment>', '#include <aomap_fragment>\n' + FINISH)
  }
  m.customProgramCacheKey = () => 'arch-glass-2'
  return ctx.shade(m, { snow: 0 })
}
