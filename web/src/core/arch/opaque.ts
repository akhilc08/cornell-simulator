// The one opaque material of all architecture: stone, brick, slate, metal, paint. Vertex format in docs/DESIGN.md.
import * as THREE from 'three'
import type { Ctx } from '../types'
import { ARCH_N } from './table'
import { MATERIAL_GLSL, type MaterialSet } from './set'
import { WEATHER_GLSL, plainWeather } from './weather'
import { SKY_GLSL } from './reflect'
import { BELFRY_GLSL, BELFRY_UNIFORMS } from './lamps'

const VERT_PARS = /* glsl */`
attribute vec4 color; attribute float _matid;
#ifndef USE_UV1
attribute vec2 uv1;                       // place in the building's own weather map
#endif
varying vec2 vArchUv, vArchUv1; varying vec4 vArchTint; varying vec3 vArchP; flat varying int vArchId;
`
const VERT = /* glsl */`
vArchUv = uv; vArchUv1 = uv1; vArchId = int(_matid + .5); vArchTint = color; if (color.r + color.g + color.b == 0.) vArchTint = vec4(1., 1., 1., .3);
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
varying vec2 vArchUv, vArchUv1; varying vec4 vArchTint; varying vec3 vArchP; flat varying int vArchId;
uniform vec4 uMatC[${ARCH_N}], uMatD[${ARCH_N}];
uniform vec4 uArchQ;                      // relief: steps, reach in metres; shadow steps; 1 = height is in normal.b
vec3 aT, aB, aN; vec2 aM; float aLod, aH, aRelief, aAO, aTexel; int aId;

// Height lives in the clean normal map (blue) when the arrays say so. In the small-file orh map it comes in 4 x 4 blocks, so it is read a little blurred there.
float archHeight(vec2 m, float lod) { return uArchQ.w > .5 ? textureLod(uMatNormal, archTile(aId, m, lod), lod).z : textureLod(uMatOrh, archTile(aId, m, lod + .8), lod + .8).z; }

/** Walks the view ray into the stone. Moves aM, sets aH. */
void archParallax(vec3 V, float depth, float texel) {
  vec3 v = vec3(dot(V, aT), dot(V, aB), max(dot(V, aN), .14)); vec2 d = -v.xy / v.z * depth;
  float n = clamp(ceil(length(d) / (1.6 * texel * exp2(aLod))), 6., uArchQ.x), s = 1. / n, t = 0., h = archHeight(aM, aLod), ph = h, pt = 0.;
  for (int i = 0; i < 64; i++) { if (1. - t <= h || t >= 1.) break; pt = t; ph = h; t += s; h = archHeight(aM + d * t, aLod); }
  for (int i = 0; i < 2; i++) { float a = (1. - pt) - ph, b = h - (1. - t), k = a + b > 1e-5 ? clamp(a / (a + b), .05, .95) : .5, c = mix(pt, t, k), e = archHeight(aM + d * c, aLod); if (e >= 1. - c) { t = c; h = e; } else { pt = c; ph = e; } }
  aM += d * t; aH = 1. - t;
}
/** How much of the light gets past the neighbouring stones. L in world space. */
float archReliefShadow(vec3 L) {
  vec3 l = vec3(dot(L, aT), dot(L, aB), dot(L, aN)); if (l.z <= 0.) return 1.;
  float micro = clamp(l.z + 2. * aAO * aAO - 1. + .35, 0., 1.); if (aRelief <= 0.) return micro;
  vec2 d = l.xy / max(l.z, .08) * aRelief; float room = min(1. - aH, 1.), n = uArchQ.z, s = 0., lod = max(aLod, log2(max(length(d) * room / n / aTexel, 1.)) + .5);   // heights blurred to the step, so the edge has no teeth
  for (float i = 1.; i <= n; i++) { float t = (i - .4) / n * room; s = max(s, (archHeight(aM + d * t, lod) - (aH + t) - .03) / (.08 + .3 * t)); }
  return (1. - smoothstep(0., 1., s)) * mix(1., micro, .5);
}
`

/** RE_Direct wrapped, so that sun and moon are dimmed by the relief before they reach the surface. */
const LIGHT_PARS = /* glsl */`
void RE_Direct_Arch(const in IncidentLight directLight, const in vec3 gp, const in vec3 gn, const in vec3 gv, const in vec3 gc, const in PhysicalMaterial material, inout ReflectedLight reflectedLight) {
  IncidentLight l = directLight; l.color *= archReliefShadow(transformDirectionByInverseViewMatrix(l.direction, viewMatrix));
  RE_Direct_Physical(l, gp, gn, gv, gc, material, reflectedLight);
}
#undef RE_Direct
#define RE_Direct RE_Direct_Arch
`

const SURFACE = /* glsl */`
float aRough, aMetal; vec3 aNw;
{
  aId = clamp(vArchId, 0, ${ARCH_N - 1}); aM = vArchUv; vec4 A = uMatA[aId], C = uMatC[aId], D = uMatD[aId];
  aN = transformDirectionByInverseViewMatrix(normalize(vNormal), viewMatrix); vec3 V = cameraPosition - vArchP; float dist = length(V); V /= dist;
  if (dot(aN, V) < 0. && !gl_FrontFacing) aN = -aN;
  vec2 dx = dFdx(vArchUv), dy = dFdy(vArchUv); vec3 px = dFdx(vArchP), py = dFdy(vArchP);
  { vec3 c1 = cross(py, aN), c2 = cross(aN, px); aT = c1 * dx.x + c2 * dy.x; aB = c1 * dx.y + c2 * dy.y;
    float lt = length(aT), lb = length(aB);
    if (lt < 1e-12 || lb < 1e-12) { aT = abs(aN.y) > .98 ? vec3(1., 0., 0.) : normalize(cross(vec3(0., 1., 0.), aN)); aB = cross(aN, aT); } else { aT /= lt; aB /= lb; } }
  vec2 fw = max(abs(dx), abs(dy)) / A.xy; aLod = max(0., log2(max(fw.x, fw.y) * float(textureSize(uMatOrh, 0).x))); aLod = max(aLod, archSoft(aId) - 1.);
  aH = 1.; float near = (1. - smoothstep(uArchQ.y * .5, uArchQ.y, dist)) * step(.5, uArchQ.x) * step(.004, A.z); aRelief = A.z * near;
  aTexel = A.x / float(textureSize(uMatOrh, 0).x); if (aRelief > 0.) archParallax(V, aRelief, aTexel);
  Mat s = matSampleGrad(aId, aM, dx, dy); aAO = s.ao; vec3 col = s.color * vArchTint.rgb; aRough = s.rough; aMetal = s.metal;

  // Where we are on the building: along the wall, and height. Continuous round flat walls, which the uv need not be.
  bool wall = abs(aN.y) < .7; vec2 w = wall ? vec2(abs(aN.x) > abs(aN.z) ? vArchP.z : vArchP.x, vArchP.y) : vArchP.xz;   /* not position times normal: 1 degree of tilt moved it by metres, a new stain on every facet */
  vec4 n1 = texture2D(uArchNoise, w * .021), n2 = texture2D(uArchNoise, w * .13 + .37), n3 = texture2D(uArchNoise, vArchUv * .61);

  // Large patches first: no wall is one colour.
  float big = (n1.r - .5) * .22 + (n2.r - .5) * .14; float amount = D.x + D.y > 0. ? 1. : .45;
  col *= 1. + big * amount; col *= mix(vec3(1.), vec3(1.045, 1., .94), (n1.b - .5) * 1.4 * amount);
  if (s.share > 0.) { float r = fract(s.share * 7.31 + n1.g * .0); col *= 1. + (r - .5) * .1; }

  // Ageing. Landmarks bring a baked map: core/arch/weather.ts. The rest is led by the painted value.
  if (uWeatherP.x > .5) { if (D.x > 0.) archWeather(texture2D(uWeather, vArchUv1), col, aRough, s.normal, s.height, s.ao, s.share, w, vArchUv, aN.y, .5 - .5 * aN.z, aLod, A, D, n1, n2, n3); }
  else {
  // W rises towards sills and gutters (water runs down from there) or towards the ground (splash).
  float W = clamp(vArchTint.a, 0., 1.), dW = dFdx(W) * px.y + dFdy(W) * py.y; dW /= max(px.y * px.y + py.y * py.y, 1e-10);
  if (D.x > 0.) {
    float run = smoothstep(.02, .16, dW), spl = smoothstep(.02, .16, -dW), hard = smoothstep(.34, .85, W), old = smoothstep(.1, .7, W);
    float r1 = texture2D(uArchNoise, vec2(w.x * .43, w.y * .05)).g, r2 = texture2D(uArchNoise, vec2(w.x * .13 + .3, w.y * .022)).g, r = r1 * .6 + r2 * .4;
    float streak = run * smoothstep(1. - hard, 1.28 - hard * .95, r) * D.x, patina = old * D.x * smoothstep(.45, 1., n2.b * .6 + n1.r * .5) * .3;
    float north = .5 - .5 * aN.z, damp = spl * smoothstep(1. - hard, 1.3 - hard * .9, n2.b * .5 + n3.r * .5);
    vec3 dirt = D.w == 1. ? vec3(.12, .048, .02) : D.w == 2. ? vec3(.07, .075, .055) : vec3(.05, .046, .04);
    if (D.w == 3.) { float bloom = run * smoothstep(1.02 - hard * .5, 1.3 - hard * .5, r2 * .7 + n3.b * .3); col = mix(col, vec3(.42, .39, .35), bloom * .35); }
    col = mix(col, dirt + col * .25, clamp(streak * .62 + patina, 0., .85));
    col = mix(col, mix(vec3(.055, .05, .038), vec3(.045, .062, .018), D.y * (.35 + .65 * north) * n3.b), damp * (.35 + .4 * D.y));
    float lich = D.z * old * smoothstep(.86, .93, n3.b * .75 + n2.r * .25) * smoothstep(.35, .7, n1.b); col = mix(col, vec3(.30, .31, .23), lich * .55);
    aRough = mix(aRough, .92, clamp(streak + damp + lich, 0., 1.) * .7);
    if (wall) { float cr = archCrust(col, s.normal, s.share, A.z, aLod, 1., old, n3, n2); col = mix(col, archFilm(col), cr * .8); }
  }
  }
  aNw = normalize(aT * s.normal.x + aB * s.normal.y + aN * s.normal.z);
  // Snow lies on what the builder made level, never on the roughness of a wall. It thins out on slopes, melts off ledges in patches, and fills the low places first.
  if (uSnow > .001 && aN.y > .3) {
    bool roof = C.w > 1.5; float slope = roof ? smoothstep(.34, .8, aN.y) : smoothstep(.72, .95, aN.y), patch_ = n2.r * .55 + n1.b * .3 + n3.b * .15, sunny = max(dot(aN, normalize(vec3(-.25, .6, .75))), 0.);
    float deep = uSnow * (roof ? C.w - 2. : C.w) * slope * 1.5 - patch_ * (.75 + .35 * sunny) - (s.height - .5) * .25 * step(.008, A.z), snow = smoothstep(0., .22, deep);
    col = mix(col, vec3(.80, .83, .88), snow); aRough = mix(aRough, .8, snow); aNw = normalize(mix(aNw, aN, snow * .85)); aAO = mix(aAO, 1., snow * .8); aMetal *= 1. - snow;
  }
  diffuseColor.rgb = clamp(col, vec3(0.), vec3(.95));
}
`

/** Back-painted glass, enamel and polished metal mirror the sky where it can be seen. */
const GLOSS = /* glsl */`
if (material.roughness < .3) {
  vec3 v = normalize(cameraPosition - vArchP), n = normalize(mix(aN, aNw, .35)); vec2 c = floor(vArchUv / vec2(1.5, 1.2)); vec3 k = archRnd(ivec3(c, aId)); n = normalize(n + (aT * (k.x - .5) + aB * (k.y - .5)) * .012);
  vec3 r = reflect(-v, n); if (dot(r, aN) > .01) reflectedLight.indirectSpecular = mix(archWorldLite(vArchP, r, material.roughness) * EnvironmentBRDF(geometryNormal, geometryViewDir, material.specularColorBlended, 1., material.roughness) * aAO, reflectedLight.indirectSpecular, smoothstep(.22, .3, material.roughness));
}
`

export function createOpaque(ctx: Ctx, set: MaterialSet, q: THREE.IUniform): THREE.Material {
  const m = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.85, metalness: 0 })
  m.name = 'arch-opaque'; const plain = plainWeather()
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, set.uniforms, { uArchQ: q, uSeason: ctx.globals.uSeason, uLeaf: ctx.globals.uLeaf }, BELFRY_UNIFORMS, plain)
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + VERT_PARS).replace('#include <project_vertex>', '#include <project_vertex>\n' + VERT)
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', '#include <common>\n' + MATERIAL_GLSL + WEATHER_GLSL + BELFRY_GLSL + FRAG_PARS)
      .replace('#include <lights_physical_pars_fragment>', '#include <lights_physical_pars_fragment>\n' + LIGHT_PARS + SKY_GLSL)
      .replace('#include <map_fragment>', SURFACE)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = aRough;')
      .replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nmetalnessFactor = aMetal;')
      .replace('#include <normal_fragment_maps>', 'normal = normalize((viewMatrix * vec4(aNw, 0.)).xyz);\n#include <normal_fragment_maps>')
      .replace('#include <aomap_fragment>', '#include <aomap_fragment>\nreflectedLight.indirectDiffuse *= aAO * archCave(diffuseColor.rgb); reflectedLight.indirectSpecular *= aAO * aCave;' + GLOSS + '\nif (uBelfry.w > 0.) reflectedLight.directDiffuse += archBelfry(vArchP, aNw) * diffuseColor.rgb * RECIPROCAL_PI;')
  }
  m.customProgramCacheKey = () => 'arch-opaque-7'
  return ctx.shade(m, { snow: 0 })                                      // its snow is above, by the shape of the building
}
