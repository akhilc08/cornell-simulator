// Lakes and ponds: Cayuga from 1 to 40 km, Beebe with its trees in it, and every small pond in the valley.
import * as THREE from 'three'
import type { Ctx } from '../../core/types'
import { WATER_MIRROR, WATER_OPTICS, WATER_SKY } from './glsl'
import { Waves } from './waves'

export interface Shared { [k: string]: THREE.IUniform }

const VERT = /* glsl */`
attribute float shore; varying vec3 vP; varying float vShore;
void main(){ vP = position; vShore = shore; gl_Position = projectionMatrix * (viewMatrix * vec4(position, 1.)); }`

const FRAG = /* glsl */`
#include <common>
${WATER_OPTICS}
${WATER_SKY}
varying vec3 vP; varying float vShore;
uniform vec3 uSunDir, uSunE, uSkyE, uMoonDir, uMoonE; uniform vec4 uSeason; uniform float uTime, uSnow, uNight, uLeaf, uWet;
uniform sampler2D uWaveA, uWaveB, uNoise; uniform vec2 uWindAx; uniform float uWindS;
uniform vec3 uDeep, uShelf;          // share of daylight that comes back out of the water: open lake, shallow end
uniform vec4 uCalm;                  // x: slope of the ripples in a gust, y: slope of the longer waves, z: share that stays when it is calm, w: metres of lee at the shore
uniform float uIce;
#ifdef LAKE
uniform highp sampler2DArray uHor; uniform vec4 uHorK; uniform vec3 uHill;
float hills(vec3 P, vec3 d) {        // tangent of the height of the hills in the direction d
  vec2 q = (vec2(P.x, -P.z) - uHorK.xy) * uHorK.zw; float a = atan(d.x, -d.z) / 6.2831853; a = (a - floor(a)) * 16.;
  float i = mod(floor(a), 16.), j = mod(i + 1., 16.); vec4 A = texture(uHor, vec3(q, floor(i / 4.))), B = texture(uHor, vec3(q, floor(j / 4.)));
  float u = mix(A[int(mod(i, 4.))], B[int(mod(j, 4.))], fract(a)); return u * u * .6;
}
#endif
#ifdef MIRROR
${WATER_MIRROR}
#endif

vec4 wave(sampler2D t, vec2 q, float size, float turn, vec2 off) {   // slope and squared slope, turned back into the wind frame
  float c = cos(turn), s = sin(turn); vec4 w = texture2D(t, vec2(c * q.x + s * q.y, -s * q.x + c * q.y) / size + off);
  return vec4(c * w.x - s * w.y, s * w.x + c * w.y, c * c * w.z + s * s * w.w, s * s * w.z + c * c * w.w);
}
void main(){
  vec3 P = vP, V = cameraPosition - P; float dist = length(V); V /= dist;
  #ifdef LAKE
    vec3 up = normalize(vec3(P.x * 2. / 14.9e6, 1., P.z * 2. / 14.9e6));
  #else
    vec3 up = vec3(0., 1., 0.);
  #endif
  vec2 q = vec2(dot(P.xz, uWindAx), dot(P.xz, vec2(-uWindAx.y, uWindAx.x)));   // along and across the wind, metres

  // --- wind: broad fields, cat's paws, and slicks where the water lies oily and calm
  float t = uTime * (1. + 3. * uWindS);
  #ifdef LAKE
    float broad = texture2D(uNoise, (q - vec2(t * .5, 0.)) / vec2(9100., 3900.)).r, mid = texture2D(uNoise, (q - vec2(t * .8, 0.)) / vec2(2300., 620.) + .37).g, paw = texture2D(uNoise, (q - vec2(t, 0.)) / vec2(610., 170.) + .71).g;
    float slick = texture2D(uNoise, (q - vec2(t * .15, 0.)) / vec2(7300., 1500.) + .13).b, streak = texture2D(uNoise, (q - vec2(t * .3, 0.)) / vec2(3700., 240.) + .57).r;
    float gust = smoothstep(.2, .8, broad * .52 + mid * .3 + paw * .18 + (streak - .5) * .16);
    float g = mix(uCalm.z, 1., gust) * (1. - .75 * smoothstep(.66, .86, slick) * (1. - gust * .6));
  #else
    float mid = texture2D(uNoise, (q - vec2(t * .5, 0.)) / vec2(410., 160.)).r, paw = texture2D(uNoise, (q - vec2(t, 0.)) / vec2(120., 46.) + .37).g;
    float gust = smoothstep(.42, .72, mid * .62 + paw * .38), g = mix(uCalm.z, 1., gust);
  #endif
  g *= mix(.35, 1., smoothstep(0., uCalm.w, vShore)); g *= mix(.35, 1.25, clamp(uWindS, 0., 1.));
  float ampA = uCalm.x * g, ampB = uCalm.y * mix(.55, 1., g) * smoothstep(0., uCalm.w * 1.5, vShore);

  // --- the shape of the water: what the pixel resolves goes into the slope, what it does not goes into the variance
  vec4 a1 = wave(uWaveA, q, ${Waves.SIZE_A.toFixed(2)}, .21, vec2(0.)), a2 = wave(uWaveA, q, ${(Waves.SIZE_A * 3.37).toFixed(2)}, -.33, vec2(.37, .11)), b1 = wave(uWaveB, q, ${Waves.SIZE_B.toFixed(2)}, .1, vec2(0.));
  float k1 = ampA * .72, k2 = ampA * .55, k3 = ampB;
  vec2 m = a1.xy * k1 + a2.xy * k2 + b1.xy * k3;
  vec2 var = max(a1.zw - a1.xy * a1.xy, 0.) * k1 * k1 + max(a2.zw - a2.xy * a2.xy, 0.) * k2 * k2 + max(b1.zw - b1.xy * b1.xy, 0.) * k3 * k3;
  var += (vec2(.00016) + .22 * ampA * ampA * vec2(1., .8));                        // ripples shorter than the textures hold
  vec2 sd = sqrt(var);
  vec2 mw = m.x * uWindAx + m.y * vec2(-uWindAx.y, uWindAx.x);
  vec3 n = normalize(up - vec3(mw.x, 0., mw.y));

  // --- what that surface shows
  vec3 vh = V - up * dot(V, up); float hl = length(vh); vh /= max(hl, 1e-4);
  vec2 vw = vec2(dot(vh.xz, uWindAx), dot(vh.xz, vec2(-uWindAx.y, uWindAx.x)));
  float s = sqrt(dot(var, vw * vw)), cv = max(dot(V, n), 0.), c = max(dot(V, up) / max(hl, 1e-3) - dot(mw, vh.xz), -2. * s);
  Facets f = wFacets(c, s);
  vec3 nm = normalize(n + vh * f.tilt), R = reflect(-V, nm); R.y = abs(R.y);
  float F = mix(wFresnel(dot(V, nm)), wMeanFresnel(cv, s), smoothstep(.02, .06, s)), rough = clamp(1.25 * sqrt(sqrt(max(var.x * var.y, 1e-9))), .02, .6); rough = sqrt(rough);
  vec3 refl = wSky(R, rough * .8);
  #ifdef LAKE
    float hill = hills(P, R), gz = dot(V, up);
    float share = wBelow(f, c, s, tan(clamp((atan(hill) - asin(clamp(gz, -1., 1.))) * .5, -.7, .7)) - dot(mw, vh.xz) * .0);
    vec3 hn = normalize(vec3(-R.x * .35, 1., -R.z * .35)); float shSun = smoothstep(-.006, .012, uSunDir.y - hills(P, uSunDir));
    vec3 hc = uHill * RECIPROCAL_PI * (uSkyE * .62 + uSunE * max(dot(hn, uSunDir), 0.)); hc = mix(hc, wSky(vec3(R.x, .03, R.z), .4) * .8, .16);
    refl = mix(refl, hc, share);
  #else
    float shSun = smoothstep(.0, .05, uSunDir.y);
  #endif
  #ifdef MIRROR
    if (uMirOn.x > 0. && abs(uMirOn.y - P.y) < .3) refl = mix(refl, mirSmear(P, V, n, vh, f.tilt, s, dot(V, up)), uMirOn.x);
  #endif

  // --- light from inside the water
  vec3 Ed = uSkyE + uSunE * max(uSunDir.y, 0.) * shSun + uMoonE * max(uMoonDir.y, 0.);
  #ifdef LAKE
    float shelf = clamp(exp(-vShore / 260.) + .85 * smoothstep(-3300., -1500., P.z + 260. * texture2D(uNoise, P.xz / 2100.).g), 0., 1.);
  #else
    float shelf = exp(-vShore / 5.);
  #endif
  vec3 body = mix(uDeep, uShelf, shelf); body *= .85 + .3 * texture2D(uNoise, P.xz / 640.).r;
  vec3 col = refl * F + (1. - F) * body * RECIPROCAL_PI * Ed;

  // --- sun and moon
  vec3 H = normalize(V + uSunDir); float hy = max(dot(H, up), .05); vec2 z = -H.xz / hy; vec2 dz = vec2(dot(z, uWindAx), dot(z, vec2(-uWindAx.y, uWindAx.x))) - m;
  vec2 sg = sqrt(var + 2.2e-5);
  col += uSunE * shSun * min(wGlint(V, uSunDir, up, dz, sg, hy, f, max(hl, .05)), 4000.);
  if (uMoonE.g > 0.) { H = normalize(V + uMoonDir); hy = max(dot(H, up), .05); z = -H.xz / hy; dz = vec2(dot(z, uWindAx), dot(z, vec2(-uWindAx.y, uWindAx.x))) - m; col += uMoonE * smoothstep(0., .02, uMoonDir.y) * min(wGlint(V, uMoonDir, up, dz, sg, hy, f, max(hl, .05)), 4000.); }

  // --- ice
  if (uIce > 0.) {
    float n1 = texture2D(uNoise, P.xz / 210.).r, n2 = texture2D(uNoise, P.xz / 37.).g, n3 = texture2D(uNoise, P.xz / 6.3).a;
    #ifdef LAKE
      float cover = smoothstep(.0, .3, uIce * 1.25 - (vShore + (n1 - .5) * 260. + (n2 - .5) * 60.) / 120. - .15);
    #else
      float cover = smoothstep(.02, .12, uIce * 1.35 - .35 * n1 - .12 * n2 - .1);
    #endif
    float snow = smoothstep(.34, .56, n1 * .45 + n2 * .35 + n3 * .2 + uSnow * .22), crack = smoothstep(.93, .985, texture2D(uNoise, P.xz / 61. + .2).b) * .35;
    vec3 ice = mix(mix(vec3(.10, .125, .135), vec3(.32, .37, .4), n2 * .6 + crack), vec3(.78, .81, .86), snow);
    float Fi = wFresnel(dot(V, up)) * (1. - snow) * .8;
    col = mix(col, ice * RECIPROCAL_PI * Ed * (1. - Fi) + wSky(reflect(-V, up), .28) * Fi, cover);
  }
  gl_FragColor = vec4(min(col, vec3(3e4)), 1.);
}`

export type OpenKind = 'lake' | 'beebe' | 'pond'

export function openMaterial(ctx: Ctx, kind: OpenKind, shared: Shared, own: Shared): THREE.ShaderMaterial {
  const g = ctx.globals as any, defines: Record<string, string> = kind === 'lake' ? { LAKE: '' } : kind === 'beebe' ? { MIRROR: '' } : {}
  return new THREE.ShaderMaterial({
    name: 'water-' + kind, vertexShader: VERT, fragmentShader: FRAG, defines, toneMapped: false,
    uniforms: { uSunDir: g.uSunDir, uSunE: g.uSunE, uSkyE: g.uSkyE, uMoonDir: g.uMoonDir, uMoonE: g.uMoonE ?? { value: new THREE.Color(0, 0, 0) }, uSeason: g.uSeason, uTime: g.uTime, uSnow: g.uSnow, uNight: g.uNight, uLeaf: g.uLeaf, uWet: g.uWet, ...shared, ...own },
  })
}
