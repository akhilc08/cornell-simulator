// The rock of the gorges: thin level beds of shale and siltstone. The mesh carries beds down to about 15 cm. This adds what is finer
// (laminae on broken faces, flakes on bedding planes), the colour of each bed, damp and mossy places, and what lies under water:
// brown film, light that gets lost on the way down and up, and the dancing net of light on the bottom.
import * as THREE from 'three'
import type { Ctx } from '../../core/types'

/** Height within the column of beds: they dip a little and roll. Same formula as geo/gorge/cfg.py (n = north). */
export const BED_GLSL = /* glsl */`
float rockDip(vec2 p) { float x = p.x, n = -p.y; return .0015 * n + .07 * sin(x / 173. + .7) * cos(n / 140.) + .03 * sin(x / 61. + n / 83.); }
`

const SURFACE = /* glsl */`
vec3 gP = vFaPos, gDx = dFdx(gP), gDy = dFdy(gP), gN = normalize(cross(gDx, gDy)), gV = normalize(cameraPosition - gP); if (dot(gN, gV) < 0.) gN = -gN;
vec3 gB = normalize(vRockN); float gFoot = max(length(gDx), length(gDy)), gFar = smoothstep(.10, .45, gFoot);      // metres per pixel
vec3 gF = normalize(mix(gN, gB, gFar * .85)); float zs = gP.y - rockDip(gP.xz);
bool ax = abs(gF.x) > abs(gF.z); float along = ax ? gP.z : gP.x; float row = floor(zs / 3.), hr = fract(sin(row * 91.7) * 4375.5);
vec4 nA = texture2D(uNz, gP.xz / 23. + vec2(zs / 71., 0.)), nB = texture2D(uNz, vec2(along / 5.3, zs / 4.1)), nC = texture2D(uNz, gP.xz / 3.7);
vec4 bed = texture2D(uStrata, vec2(along / 131. + (ax ? .37 : 0.), (zs - 104.) / 160.));
float up = smoothstep(.5, .86, gF.y), near = vRockX.x, spray = vRockX.y, seep = vRockX.z, under = min(vRockE - gP.y, vRockX.w * 2.8 + .03), rag = vRock.y;
// close-up skin
vec2 fu = vec2(along + hr * 3., -zs) / 3., tu = gP.xz / 4.; vec4 S = textureGrad(uRockTex, vec3(fu, 0.), (ax ? gDx.zy : gDx.xy) * vec2(1., -1.) / 3., (ax ? gDy.zy : gDy.xy) * vec2(1., -1.) / 3.), Q = textureGrad(uRockTex, vec3(tu, 1.), gDx.xz / 4., gDy.xz / 4.);
float inBed = smoothstep(.15, .7, near) * smoothstep(-1.2, -.1, under), polish = max(inBed * .6, spray * .5);
vec2 ns = (S.xy * 2. - 1.) * mix(.5, 1.25, rag) * (1. - polish * .55), nt = (Q.xy * 2. - 1.) * (1. - polish * .6);
vec3 tu3 = ax ? vec3(0., 0., 1.) : vec3(1., 0., 0.); tu3 = normalize(tu3 - gF * dot(tu3, gF)); vec3 tv3 = normalize(vec3(0., 1., 0.) - gF * gF.y + vec3(1e-4, 0., 0.));
vec3 nSide = normalize(tu3 * ns.x + tv3 * ns.y + gF * sqrt(max(1. - dot(ns, ns), .05))), nTop = normalize(gF + vec3(nt.x, 0., -nt.y));
vec3 rockN3 = normalize(mix(nSide, nTop, up)); float skin = mix(S.a, Q.a, up) * 2.;
rockAo = pow(vRock.x, .75) * mix(1., mix(S.b, Q.b, up), 1. - .6 * polish); rockAo *= mix(1., .62 + .5 * bed.a, gFar * (1. - up));   // far away the ledges are only a darker line
// dry stone: every bed its own grey, treads paler and dusty, walls with stains that run down from the ledges
vec3 alb = mix(bed.rgb, mix(vec3(.245, .232, .2), bed.rgb, .45), up) * skin * (.86 + .28 * nA.r);
float run = smoothstep(.55, .8, texture2D(uNz, vec2(along / 1.9, zs / 23.)).r) * (1. - up); alb *= 1. - .38 * run * nB.g; alb = mix(alb, vec3(.42, .41, .37), .35 * smoothstep(.7, .95, texture2D(uNz, vec2(along / 2.7 + .4, zs / 17.)).r) * (1. - up) * nB.r);
alb = mix(alb, vec3(.27, .26, .2), .3 * smoothstep(.62, .75, nC.r) * up * (1. - inBed));                              // lichen
// wet: a damp band above the water, spray, seeps, rain
float damp = max(smoothstep(-.42 + .3 * nC.g, -.06, under) * smoothstep(.12, .4, near), max(smoothstep(.25, .6, spray + nB.r * .3 - .12), seep * smoothstep(.15, .5, seep * .8 + nB.g * .5)));
// brown film of algae and iron where water runs most of the year
float film = max(inBed * smoothstep(-.3, .05, under), max(spray * .75, seep * .55)); vec3 filmC = mix(vec3(.150, .108, .058), vec3(.085, .096, .040), smoothstep(.45, .72, nC.r)); alb = mix(alb, filmC * (.55 + .9 * skin * .5), film * (.5 + .3 * nA.g));
// moss: cushions in damp cracks and on shaded ledges, never under the current, hardly on dry open slabs
float low = mix(S.b, Q.b, up), shade = 1. - smoothstep(.45, .95, vRock.x), damp2 = max(max(seep, damp * .75), .55 * shade);
vec2 mq = up > .5 ? gP.xz : vec2(along, zs); vec4 mA = texture2D(uNz, mq / .83), mB = texture2D(uNz, mq / .19); float cush = mA.r * .55 + mA.a * .25 + mB.a * .2;      // little cushions, 2 to 20 cm
float mm = nB.r * .34 + nC.r * .26 + nA.g * .22 + .18 * cush + .26 * damp2 + .05 * up * (1. - inBed) - .30 * inBed * step(-.2, under) - .14 * smoothstep(.5, .9, spray) + (1. - low) * .10;
float mossy = smoothstep(.615, .665, mm + (cush - .5) * .16) * (1. - smoothstep(-.12, .0, under) * step(.05, near)) * mix(1., .75, gFar);
vec3 mossC = mix(vec3(.020, .030, .008), vec3(.062, .076, .018), smoothstep(.3, .8, cush)); mossC = mix(mossC, vec3(.095, .092, .030), smoothstep(.55, .85, mA.g) * .6); alb = mix(alb, mossC * (.65 + .7 * mB.a), mossy * .92);
vec3 mossN = vec3(mA.a - .5 + .6 * (mB.a - .5), .1, mB.r - .5 + .6 * (mA.r - .5)); rockN3 = normalize(mix(rockN3, normalize(gF + mossN * 1.5), mossy * .8 * (1. - gFar))); rockAo = mix(rockAo, vRock.x * (.35 + .8 * smoothstep(.2, .75, cush)), mossy * .8);
// fallen leaves on dry ledges, thick in autumn, brown until spring
float leafy = clamp(uSeason.z * 1.1 + uSeason.w * .5 + uSeason.x * .4 + uSeason.y * .1, 0., 1.), litter = up * (1. - inBed) * smoothstep(.46, .66, nC.g * .5 + nA.b * .2 + nB.r * .3 + .16 * shade) * leafy * (1. - smoothstep(-.3, -.05, under) * near);
vec3 leafC = mix(mix(vec3(.17, .085, .030), vec3(.24, .15, .045), mA.a), vec3(.075, .048, .028), clamp(1. - uSeason.z, 0., 1.) * .75 + .25 * mB.a); litter *= smoothstep(.40, .52, mB.a * .55 + mA.a * .3 + (1. - low) * .25); alb = mix(alb, leafC * (.55 + .8 * mB.a), litter * .85);
alb *= mix(1., .60, damp * (1. - mossy * .6)); rockRough = mix(mix(.9, .97, mossy), .24 + .3 * nC.a * .5, damp * (1. - mossy * .8));
// under water
rockSub = smoothstep(0., .015, under) * step(.05, near); float depth = max(under, 0.) * rockSub, path = depth * (1. + 1. / max(gV.y, .35)); alb *= mix(1., .85, rockSub * smoothstep(.0, .1, depth)); alb *= exp(-path * vec3(.55, .78, 1.35)); rockAo = mix(rockAo, 1., .3 * rockSub);
if (rockSub > 0.) { vec2 c = gP.xz * .55 + faKeyDir.xz * depth * .4; float a1 = texture2D(uNz, c + uTime * vec2(.021, .013)).b, a2 = texture2D(uNz, c.yx * 1.13 - uTime * vec2(.017, .023)).b; rockCaus = 1. + rockSub * smoothstep(.0, .12, depth) * exp(-depth * 1.1) * (smoothstep(.62, .95, min(a1, a2) + .22) * 2.2 - .35) * (1. - gFar); }
rockN3 = normalize(mix(rockN3, gF, gFar * .8)); diffuseColor.rgb = alb; rockG = gN;`

export async function rockMaterial(ctx: Ctx, strata: THREE.Texture, skin: THREE.Texture, noise: THREE.Texture): Promise<THREE.MeshStandardMaterial> {
  const m = new THREE.MeshStandardMaterial({ roughness: 0.9, metalness: 0 }); m.name = 'gorge-rock'
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { uStrata: { value: strata }, uRockTex: { value: skin }, uNz: { value: noise }, uTime: ctx.globals.uTime })
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
      attribute vec2 rock; attribute vec2 rockN; attribute float rockE; attribute vec4 rockX; varying vec2 vRock; varying vec3 vRockN; varying float vRockE; varying vec4 vRockX;`)
      .replace('#include <beginnormal_vertex>', 'vec3 objectNormal = normalize(vec3(rockN.x, sqrt(max(1. - dot(rockN, rockN), .0004)), rockN.y));')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        vRock = rock; vRockN = objectNormal; vRockX = rockX; { float sz = modelMatrix[1][1] * 65535.; vRockE = modelMatrix[3][1] - 4. + rockE * (sz + 8.); }`)
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      ${BED_GLSL}
      varying vec2 vRock; varying vec3 vRockN; varying float vRockE; varying vec4 vRockX; uniform sampler2D uStrata, uNz; uniform mediump sampler2DArray uRockTex; uniform float uTime; uniform vec4 uSeason;
      float rockAo = 1., rockRough = .9, rockSub = 0., rockCaus = 1.; vec3 rockG;`)
      .replace('#include <map_fragment>', SURFACE)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = rockRough;')
      .replace('#include <normal_fragment_begin>', `vec3 normal = normalize((viewMatrix * vec4(rockN3, 0.)).xyz), nonPerturbedNormal = normalize((viewMatrix * vec4(rockG, 0.)).xyz);`)
      .replace('#include <aomap_fragment>', 'reflectedLight.indirectDiffuse *= rockAo; reflectedLight.indirectSpecular *= rockAo * rockAo; reflectedLight.directDiffuse *= rockCaus * mix(1., smoothstep(.1, .6, rockAo), .5);')
      .replace('#include <opaque_fragment>', 'outgoingLight -= totalSpecular * rockSub;\n#include <opaque_fragment>')
  }
  return ctx.shade(m, { snow: 0.9, wet: 0.8 })
}
