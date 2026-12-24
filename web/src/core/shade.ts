// ctx.shade(): what every material in the world has in common. Sun and moon with their shadows, the shade of clouds, baked light, sky reflections that know
// what is in the way, light through leaves, snow that settles, glitters and has an edge, and rain.
//
// Standard, Physical, Lambert, Phong and Basic materials get all of it by themselves. A raw ShaderMaterial gets the uniforms, and can use
//   #include <fa_light>    faAmbient(P, N), faSkyVis(P, N) ... see light-volume.ts
//   #include <fa_shadow>   faKeyDir, faKeyE (sun or moon), faSunShadow(P, N), faSunShadowLeaf(P), faSunShadowFast(P)
// A material that draws its own snow sets `faSnowCover` (0..1) anywhere before the lights: then its snow glitters and scatters like everybody else's.
import * as THREE from 'three'
import type { Globals, ShadeOptions } from './types'
import { FA_LIGHT_GLSL } from './light-volume'
import { FA_SHADOW_GLSL } from './shadows'
import { CLOUD_SHADOW_GLSL } from './sky-clouds'

type Hook = (shader: THREE.WebGLProgramParametersWithUniforms, renderer: THREE.WebGLRenderer) => void
;(THREE.ShaderChunk as any).fa_light = FA_LIGHT_GLSL; (THREE.ShaderChunk as any).fa_shadow = FA_SHADOW_GLSL

const COMMON = /* glsl */`
#ifdef FA_PALE
uniform float uNight; float faPale = 1.;      // share of this pixel that goes grey by moonlight
#endif
uniform float uSnow, uWet, uNits, uMove, uFaMoves; uniform vec3 uWind, uMe; uniform vec4 uShadeOpt; // snow, wet, visibility, translucent
varying vec3 vFaPos; varying float vFaCloud;
float faSnowCover = 0.;   // how much of this pixel is snow
// Whole numbers in, exact on every machine: a hash of fractions differs in the last digit from one side of a grid line to the other, and shows as cracks.
uint faBits(vec2 p) { uvec2 q = uvec2(ivec2(floor(p + .5))) * uvec2(1597334673u, 3812015801u); uint h = q.x ^ q.y; h ^= h >> 15; h *= 2246822519u; h ^= h >> 13; h *= 3266489917u; return h ^ (h >> 16); }
float faHash(vec2 p) { return float(faBits(p) >> 8) * 5.9604645e-8; }
vec3 faHash3(vec2 p) { uint h = faBits(p); return vec3(h & 1023u, (h >> 10) & 1023u, (h >> 20) & 1023u) * 9.7752e-4; }
float faNoise(vec2 p) { vec2 i = floor(p), f = p - i; f = f*f*(3.-2.*f); return mix(mix(faHash(i), faHash(i+vec2(1,0)), f.x), mix(faHash(i+vec2(0,1)), faHash(i+vec2(1,1)), f.x), f.y); }
// Ice crystals that happen to mirror the light into the eye. A crystal is always about a pixel in size and round, at any angle and distance: two sizes of grid
// melt into each other. Most are faint, a few are bright, some show a colour.
vec3 faGlitter(vec3 P, vec3 N, vec3 V, vec3 L) {
  vec3 H = normalize(V + L), a = abs(N), o = vec3(0.); vec2 q = a.y > .5 ? P.xz : a.x > a.z ? P.zy : P.xy, qx = dFdx(q), qy = dFdy(q); float det = qx.x * qy.y - qx.y * qy.x; 
  float lv = max(log2(max(length(qx), length(qy)) * 2.2 / .002), 0.), l0 = floor(lv);
  for (int k = 0; k < 2; k++) {
    float c = .002 * exp2(l0 + float(k)); vec2 g = q / c, id = floor(g), key = id + (l0 + float(k)) * 37.; vec3 h = faHash3(key), r = faHash3(key + 917.);
    vec2 e = (g - id - .2 - .6 * h.xy) * c, s = vec2(e.x * qy.y - e.y * qy.x, qx.x * e.y - qx.y * e.x) / (abs(det) < 1e-12 ? 1e-12 : det);
    float m = dot(normalize(N + (r - .5) * 1.8), H);
    o += mix(vec3(1.), .5 + .5 * cos(6.283 * (h.z + vec3(0., .33, .67))), .45) * smoothstep(1., .3, length(s)) * smoothstep(.982, .999, m) * (.15 + 2.6 * r.z * r.z * r.z) * (k == 0 ? 1. - lv + l0 : lv - l0);
  }
  return o;
}
`

const SURFACE = /* glsl */`
// A broken normal (the rim of a flat tree, a stray texel) must not glow.
{ float l2 = dot(normal, normal); if (!(l2 > 1e-4 && l2 < 1e4)) normal = normalize((viewMatrix * vec4(0., 1., 0., 0.)).xyz); else normal /= sqrt(l2); }
float faPx = max(length(dFdx(vFaPos)), length(dFdy(vFaPos)));
#ifdef FA_SNOW
if (uSnow > .001) {
  vec3 N = inverseTransformDirection(normal, viewMatrix), G = normalize(inverseTransformDirection(nonPerturbedNormal, viewMatrix)); vec2 p = vFaPos.xz;
  // It lies on everything flatter than about 50 degrees, not under eaves and dense trees, thicker in some places than in others, and its rim crumbles.
  float open = mix(1., smoothstep(.1, .5, faSkyVis(vFaPos + vec3(0., .2, 0.), vec3(0., 1., 0.))), uShadeOpt.z), near = 1. - smoothstep(.004, .03, faPx);
  float n = faNoise(p * .45) * .4 + faNoise(p * 2.3 + 7.) * .3 + faNoise(p * 9.) * .2 + faNoise(p * 41.) * .1 * near, lie = smoothstep(.36, .84, mix(G.y, N.y, .35) + (n - .45) * .5 * smoothstep(1., .9, G.y));
  float deep = uSnow * uShadeOpt.x * lie * open * 1.35 - n * .8 - .06, s = smoothstep(0., .16 + faPx * 2., deep);
  { // The rim is a small step: light catches it on one side. (Slopes are taken outside any branch, they are not defined at its edge.)
    float h = .009 * (1. - exp(-max(deep, 0.) * 4.)) + s * (.0035 * faNoise(p * 6.) + .0010 * near * faNoise(p * 31.));
    vec3 dx = dFdx(vFaPos), dy = dFdy(vFaPos), base = normalize(mix(N, G, .85 * s)), r1 = cross(dy, base), r2 = cross(base, dx); float det = dot(dx, r1);
    vec3 M = normalize(abs(det) * base - sign(det) * (dFdx(h) * r1 + dFdy(h) * r2) * near);
    normal = normalize((viewMatrix * vec4(normalize(mix(N, M, s)), 0.)).xyz);
    diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.86, .875, .9) * (.94 + .06 * n), s); faSnowCover = max(faSnowCover, s);
    #ifdef STANDARD
      roughnessFactor = mix(roughnessFactor, .72, s); metalnessFactor *= 1. - s;
    #endif
  }
}
#endif
#ifdef FA_WET
if (uWet > .001) {
  // Porous things drink and go dark, smooth ones only shine. Dry under a roof.
  vec3 up = inverseTransformDirection(normal, viewMatrix); float open = mix(1., smoothstep(.08, .45, faSkyVis(vFaPos, vec3(0., 1., 0.))), uShadeOpt.z), w = uWet * uShadeOpt.y * (1. - faSnowCover) * mix(.45, 1., smoothstep(-.2, .7, up.y)) * mix(.25, 1., open);
  #ifdef STANDARD
    float drink = smoothstep(.3, .8, roughnessFactor) * (1. - metalnessFactor); vec3 c = diffuseColor.rgb; diffuseColor.rgb = mix(c, pow(c, vec3(1.25)) * .72, w * drink);
    roughnessFactor = mix(roughnessFactor, mix(.34, .14, smoothstep(.6, 1., up.y)), w * .85);
  #else
    diffuseColor.rgb *= 1. - .4 * w;
  #endif
}
#endif
`

// The light that casts shadows, and what comes through a leaf from behind.
const DIRECT = /* glsl */`
vec3 faGN = inverseTransformDirection(nonPerturbedNormal, viewMatrix), faWN = normalize(inverseTransformDirection(normal, viewMatrix)); { float l2 = dot(faGN, faGN); faGN = l2 > 1e-4 && l2 < 1e4 ? faGN / sqrt(l2) : faWN; }
#if defined( RE_Direct )
{
  #if defined( STANDARD ) && !( NUM_SUN_LIGHTS > 0 || NUM_DIR_LIGHTS > 0 || NUM_POINT_LIGHTS > 0 || NUM_SPOT_LIGHTS > 0 )
    material.multiScatteringCompensation = 1. + material.specularColorBlended * (1. / (material.dfg.x + material.dfg.y) - 1.);
  #endif
  float faSh = vFaCloud;
  if (receiveShadow) {
    #ifdef FA_LEAF
      faSh *= faSunShadowLeaf(vFaPos);
    #else
      faSh *= faSunShadow(vFaPos, faGN);
    #endif
  }
  #ifdef FA_SHOW
    faDebug = FA_SHOW == 1 ? vec3(faDbgA == 0 || faDbgA == 3, faDbgA == 1 || faDbgA == 3 || faDbgA == 4, faDbgA == 2 || faDbgA == 4) * (.3 + .7 * faSh) : FA_SHOW == 2 ? vec3(faDbgL == 0, faDbgL == 1, faDbgL == 2) * (.3 + .7 * faSh) : vec3(faDbgW);
  #endif
  vec3 faL = normalize((viewMatrix * vec4(faKeyDir, 0.)).xyz); directLight.direction = faL; directLight.visible = true; directLight.color = faKeyE * faSh;
  RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
  #ifdef FA_LEAF
    // A leaf lets through about as much as it throws back, yellower. Brightest when you look towards the sun.
    { float back = max(-dot(geometryNormal, faL), 0.), into = max(dot(-geometryViewDir, faL), 0.); into *= into;
      reflectedLight.directDiffuse += directLight.color * back * uShadeOpt.w * (.75 + 1.1 * into * into) * RECIPROCAL_PI * pow(diffuseColor.rgb, vec3(.8)) * vec3(1.1, 1.15, .5); }
  #endif
  if (faSnowCover > .01) {
    // Light wanders inside snow: the turn from light to shade is soft, and crystals flash.
    float nl = dot(geometryNormal, faL), wrap = max((nl + .3) / 1.69, 0.) - max(nl, 0.); reflectedLight.directDiffuse += directLight.color * max(wrap, 0.) * faSnowCover * .55 * RECIPROCAL_PI * diffuseColor.rgb * vec3(.86, .94, 1.);
    if (faPx < .06) reflectedLight.directSpecular += directLight.color * faSnowCover * smoothstep(.06, .02, faPx) * 3.2 * max(nl, 0.) * faGlitter(vFaPos, faWN, normalize(cameraPosition - vFaPos), faKeyDir);
  }
}
#endif
#if defined( RE_IndirectDiffuse )
  irradiance = mix(faSkyOpen(faWN), faAmbient(vFaPos, faWN), uShadeOpt.z);
  #ifdef FA_LEAF
    irradiance += faLeafHold(faLampPart) - faLampPart;
  #endif
  { vec3 e = faAmbientLeaf(vFaPos); if (uShadeOpt.w < .99) e += faLeafHold(faLeafLamp) - faLeafLamp;      // not the grass: it lies on lit ground and has to match it
    irradiance = mix(irradiance, e, uShadeOpt.w); }
#endif`

/** ?shadows=levels paints which level a shadow is read from, ?shadows=pick which one the soft filter went to, ?shadows=soft how wide its edge is. */
const Q = new URLSearchParams(typeof location === 'undefined' ? '' : location.search), DEBUG = Q.get('shadows')
/** ?def=A,B:2 adds `#define A`, `#define B 2` to every material, for comparing variants. */
const DEFS = (Q.get('def') ?? '').split(',').filter(Boolean).map(d => `#define ${d.replace(':', ' ')}\n`).join('')

/** `clouds` gives the uniforms of the cloud shadow map; it is asked for late, when the sky exists. */
export function createShade(globals: Globals, light: Record<string, THREE.IUniform> = {}, shadow: Record<string, THREE.IUniform> = {}, clouds?: () => Record<string, THREE.IUniform>) {
  const done = new WeakSet<THREE.Material>()
  const materials = new Set<THREE.Material>()
  function shade<T extends THREE.Material>(m: T, o: ShadeOptions = {}): T {
    if (done.has(m)) return m
    done.add(m); materials.add(m)
    m.addEventListener('dispose', () => materials.delete(m))
    const uShadeOpt = { value: new THREE.Vector4(o.snow ?? 1, o.wet ?? 1, o.visibility ?? 1, o.translucent ?? 0) }, leaf = (o.translucent ?? 0) > 0, pale = o.pale ?? (leaf && (o.translucent ?? 0) < 0.99), moves = o.moves ?? (leaf ? 0.25 : 0), uFaMoves = { value: moves }, snow = (o.snow ?? 1) > 0, wet = (o.wet ?? 1) > 0
    if ((m as any).isShaderMaterial) { const u = (m as any).uniforms; for (const src of [globals as any, light, shadow]) for (const k in src) u[k] ??= src[k]; return m }
    const inject: Hook = s => {
      if (!s.fragmentShader.includes('#include <common>') || !s.vertexShader.includes('#include <common>')) return
      const c = clouds?.(); Object.assign(s.uniforms, globals, light, shadow, c, { uShadeOpt, uFaMoves })
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vFaPos; varying float vFaCloud;' + (c ? CLOUD_SHADOW_GLSL : ''))
        .replace('#include <project_vertex>', `#include <project_vertex>
          vec4 faW = vec4(transformed, 1.);
          #ifdef USE_BATCHING
            faW = batchingMatrix * faW;
          #endif
          #ifdef USE_INSTANCING
            faW = instanceMatrix * faW;
          #endif
          vFaPos = (modelMatrix * faW).xyz; vFaCloud = ${c ? 'faCloudShadow(vFaPos)' : '1.'};`)
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\n#define FA_PIXEL gl_FragCoord.xy\n${moves ? '#define FA_MOVES\n' : ''}${leaf ? '#define FA_LEAF\n' : ''}${pale ? '#define FA_PALE\n' : ''}${snow ? '#define FA_SNOW\n' : ''}${wet ? '#define FA_WET\n' : ''}` + DEFS + (DEBUG ? `#define FA_SHOW ${DEBUG === 'levels' ? 1 : DEBUG === 'pick' ? 2 : 3}\nint faDbgA, faDbgL; float faDbgW; vec3 faDebug;\n` : '') + COMMON + FA_LIGHT_GLSL + FA_SHADOW_GLSL)
      if (s.fragmentShader.includes('#include <normal_fragment_maps>') && s.fragmentShader.includes('diffuseColor')) {
        s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n' + SURFACE)
        s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_begin>', '#include <lights_fragment_begin>\n' + DIRECT)
        // Baked light replaces the diffuse part of the sky map; its mirror part only counts where the sky can be seen.
        s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_maps>', `#include <lights_fragment_maps>
          #if defined( RE_IndirectDiffuse )
            iblIrradiance = vec3(0.);
          #endif
          #if defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )
            { vec3 r = inverseTransformDirection(reflect(-geometryViewDir, geometryNormal), viewMatrix); radiance *= mix(1., faSkyVis(vFaPos, r), uShadeOpt.z); }
          #endif`)
        // Emissive colour is given in candela per square metre.
        s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance *= uNits;')
        // Alpha of solid things tells the contact shading how much of the light is ambient. Whatever went wrong before this line, no pixel may leave as NaN or as a searchlight.
        s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', `${DEBUG ? 'outgoingLight = faDebug;' : ''}
          #include <opaque_fragment>
          #ifdef OPAQUE
            #if defined( RE_IndirectDiffuse )
              gl_FragColor.a = clamp(dot(reflectedLight.indirectDiffuse, vec3(1.)) / max(dot(outgoingLight, vec3(1.)), 1e-6), 0., .996);
            #endif
          #endif
          #if defined( FA_PALE ) && defined( RE_IndirectDiffuse )
            #ifdef FA_LEAF
              #define FA_LAMPLIGHT faLeafLamp
            #else
              #define FA_LAMPLIGHT faLampPart
            #endif
            // Crowns are lit from one side; what is low or lies on the ground takes its colour back sooner.
            #define FA_KEEP uShadeOpt.w > 0. && uShadeOpt.w < .01 ? .05 : .01, uShadeOpt.w > 0. && uShadeOpt.w < .01 ? .35 : .1
            // By moonlight an eye sees no colour, and what little it sees is cool. Only near a lamp do leaves keep theirs: crowns, bushes, creeper and what lies on the ground.
            #ifdef FA_STILL_LIGHT
              #define FA_ALLLIGHT (irradiance + .5 * stSky)      // there the sky comes as single directions and is not in it
            #else
              #define FA_ALLLIGHT irradiance
            #endif
            if (uNight * faPale > 0.) { float a = dot(FA_LAMPLIGHT, vec3(.2126, .7152, .0722)), l = dot(gl_FragColor.rgb, vec3(.2126, .7152, .0722)); gl_FragColor.rgb = mix(gl_FragColor.rgb, l * vec3(.42, .48, .45), uNight * (.84 - .2 * smoothstep(0., .02, dot(faKeyE, vec3(.2126, .7152, .0722)))) * faPale * (1. - smoothstep(FA_KEEP, a / max(dot(FA_ALLLIGHT, vec3(.2126, .7152, .0722)), 1e-5)))); }
          #endif
          if (!(dot(gl_FragColor, vec4(1.)) < 6e4)) gl_FragColor = vec4(min(max(gl_FragColor.rgb, vec3(0.)), vec3(2e3)), .996); if (!(gl_FragColor.r >= 0. && gl_FragColor.g >= 0. && gl_FragColor.b >= 0.)) gl_FragColor.rgb = vec3(0.);
          #ifdef FA_LEAF
            // Leaves between the camera and the visitor's own figure thin out, so that he is never lost behind a bush. At the very end: the measuring of texture sizes above needs all its neighbours.
            if (uMe.z > .5) { vec3 a = vFaPos - cameraPosition; vec2 h = uMe.xy - cameraPosition.xz; float t = dot(a.xz, h) / max(dot(h, h), .01), k = (1. - smoothstep(.4, .85, length(a.xz - h * t))) * (1. - smoothstep(.55, 1., abs(a.y + .7 * t))) * step(-.1, t) * (1. - smoothstep(.8, .95, t)); k = max(k, 1. - smoothstep(.35, .8, length(a))); if (fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) < k * .93) discard; }
          #endif
          #if defined( FA_MOVES ) && defined( RE_IndirectDiffuse )
            // Whole steps of two on top of the share of ambient light: how many pixels it crosses per frame, for the antialiasing.
            if (uMove > 0.) { float v = uMove * (uFaMoves < 0. ? -uFaMoves : uFaMoves * length(uWind.xz)) / max(vViewPosition.z, .1); gl_FragColor.a = clamp(dot(reflectedLight.indirectDiffuse, vec3(1.)) / max(dot(outgoingLight, vec3(1.)), 1e-6), 0., .996) + 2. * floor(7. * smoothstep(.05, .4, v) + .5); 
              #ifdef FA_LIMB
                if (vPMe > .5) gl_FragColor.a = pLimb();
              #endif
            }
          #endif`)
      }
      if (o.worldNormalUp) s.vertexShader = s.vertexShader.replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nobjectNormal = normalize((vec4(0., 1., 0., 0.) * modelMatrix).xyz);')
    }
    // A material may set its own onBeforeCompile before or after this call. Both run: theirs first, then ours.
    let user: Hook = Object.prototype.hasOwnProperty.call(m, 'onBeforeCompile') ? (m as any).onBeforeCompile.bind(m) : () => {}
    let userKey: () => string = Object.prototype.hasOwnProperty.call(m, 'customProgramCacheKey') ? (m as any).customProgramCacheKey.bind(m) : () => user.toString()
    const both: Hook = (s, r) => { user(s, r); inject(s, r) }
    Object.defineProperty(m, 'onBeforeCompile', { configurable: true, enumerable: false, get: () => both, set: (f: Hook) => { user = f.bind(m) } })
    Object.defineProperty(m, 'customProgramCacheKey', { configurable: true, enumerable: false, get: () => () => `${userKey()}|fa2|${+!!o.worldNormalUp}${+leaf}${+pale}${+snow}${+wet}${+!!moves}`, set: (f: () => string) => { userKey = f.bind(m) } })
    m.needsUpdate = true
    return m
  }
  return { shade, materials }
}
