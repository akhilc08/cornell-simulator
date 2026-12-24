// The look of the far land. The hull mesh lies over every tree top; each pixel then walks along its own ray through the measured canopy
// (lidar heights) until it meets a crown or the ground, and is lit there. The light model is the one that geo/valley/build_colour.py divided out.
import * as THREE from 'three'
import type { Globals } from '../../core/types'
import { DROP_GLSL } from './shape'

export const VERT = /* glsl */`
varying vec3 vP;
void main() { vP = position; gl_Position = projectionMatrix * (viewMatrix * vec4(position, 1.)); }`

export const FRAG = /* glsl */`
#include <common>
varying vec3 vP;
uniform highp sampler2D vG0, vC0, vC1, vC2, vM; uniform sampler2D vN; uniform highp sampler2DArray vG12;
uniform sampler2D vA0, vK0, vK1, vFar; uniform sampler2DArray vA12, vS;
uniform vec4 vL[3], vTrees, vFarK; uniform int vHave[12], vNew[12]; uniform float vCome, vShow, uFrame;     // tiles on their way in, and how far they are: 1 when none is
uniform vec3 uSunDir, uSunE, uSkyE, uMoonDir, uMoonE; uniform vec4 uSeason; uniform float uLeaf, uSnow, uWet, uTime;
uniform float uPix; uniform int uDbg; uniform mat4 projectionMatrix; uniform vec3 vKeyDir, vKeyE;
${DROP_GLSL}

// ------------------------------------------------------------------------------------------------ maps. p = east, north
int LV; float LODG, LODC, LODN;                 // level and mips used by this pixel
bool FINE;                                      // close enough for clumps of leaves
vec2 uvL(vec2 p) { vec4 l = vL[LV]; return vec2(p.x - l.x, l.y - p.y) * l.z; }
float ground(vec2 p) { vec2 u = uvL(p); return 240. + (LV == 0 ? textureLod(vG0, u, LODG).r : textureLod(vG12, vec3(u, float(LV - 1)), LODG).r); }
float groundL(vec2 p, float lod) { vec2 u = uvL(p); return 240. + (LV == 0 ? textureLod(vG0, u, lod).r : textureLod(vG12, vec3(u, float(LV - 1)), lod).r); }
const float CLUMP = 40.;
bool coming(vec2 u) { ivec2 t = ivec2(floor(u * 12.)); return t.x >= 0 && t.y >= 0 && t.x < 12 && t.y < 12 && (vNew[t.y] >> t.x & 1) == 1; }
/** The 2 m canopy; while a group of tiles comes in, it grows out of the 8 m one. */
float nearCanopy(vec2 p, vec2 u, float lod) { float f = textureLod(vC0, u, lod).r; if (vCome < 1. && coming(u)) f = mix(textureLod(vC1, vec2(p.x - vL[1].x, vL[1].y - p.y) * vL[1].z, max(lod - 2., 0.)).r, f, vCome); return f; }
float rawCanopy(vec2 p, float lod) { vec2 u = uvL(p); return 51. * (LV == 0 ? nearCanopy(p, u, lod) : LV == 1 ? textureLod(vC1, u, lod).r : textureLod(vC2, u, lod).r); }
/** Measured height of trees and houses, with clumps of leaves on the crowns when the eye is near enough. */
float canopyL(vec2 p, float lod) { float c = rawCanopy(p, lod); if (FINE && lod < 1.01) c += (textureLod(vN, p / CLUMP, LODN).r - .52) * 2.2 * smoothstep(2., 6., c); return c; }
/** Nothing within one cell of p stands higher than this above the ground at p. */
float reach(vec2 p) { vec2 u = uvL(p); if (min(u.x, u.y) < 0. || max(u.x, u.y) >= 1.) return 51.; return 51. * texelFetch(vM, ivec2(u * 1024.) + ivec2(LV * 1024, 0), 0).r; }
bool planted(vec2 p) { return p.x > vTrees.x && p.y > vTrees.y && p.x < vTrees.z && p.y < vTrees.w; }     // here the trees are real ones, drawn elsewhere
float canopy(vec2 p) { float c = canopyL(p, LODC); return planted(p) ? 0. : c; }
bool have(vec2 p) { ivec2 t = ivec2(floor(uvL(p) * 12.)); return LV == 0 && t.x >= 0 && t.y >= 0 && t.x < 12 && t.y < 12 && (vHave[t.y] >> t.x & 1) == 1; }

vec3 autumnAt(vec2 p, vec2 gx, vec2 gy, float lod) {
  vec2 u = uvL(p); float k = vL[LV].z; gx = vec2(gx.x, -gx.y) * k; gy = vec2(gy.x, -gy.y) * k;
  bool part = LV == 0 && vCome < 1. && coming(u); vec3 fine; if (have(p)) { fine = textureGrad(vA0, u, gx, gy).rgb; if (!part) return fine; } else part = false;
  vec2 q = LV == 0 ? vec2(p.x - vL[1].x, vL[1].y - p.y) * vL[1].z : u; float s = LV == 0 ? vL[1].z / k : 1.;
  vec3 far = textureGrad(vA12, vec3(q, LV == 2 ? 1. : 0.), gx * s, gy * s).rgb; return part ? mix(far, fine, vCome) : far;
}
vec3 kindAt(vec2 p) { return LV == 0 ? textureLod(vK0, uvL(p), max(LODC - 1., 0.)).rgb : textureLod(vK1, vec2(p.x - vL[1].x, vL[1].y - p.y) * vL[1].z, max(LODC - 1., 0.)).rgb; }
vec3 seasonAt(vec2 p, float layer) { bool far = LV == 2; vec4 l = far ? vL[2] : vL[1]; return textureLod(vS, vec3(vec2(p.x - l.x, l.y - p.y) * l.z, layer + (far ? 6. : 0.)), 0.).rgb; }

// ------------------------------------------------------------------------------------------------ light
float topAt(vec2 p) { return ground(p) + canopyL(p, LODC); }
vec3 normalAt(vec2 p, float e) { return normalize(vec3(topAt(p - vec2(e, 0.)) - topAt(p + vec2(e, 0.)), topAt(p - vec2(0., e)) - topAt(p + vec2(0., e)), 2. * e)); }
vec3 groundNormal(vec2 p, float e) { float l = max(LODG, log2(e / (vL[LV].w * 2.))); return normalize(vec3(groundL(p - vec2(e, 0.), l) - groundL(p + vec2(e, 0.), l), groundL(p - vec2(0., e), l) - groundL(p + vec2(0., e), l), 2. * e)); }
float openness(vec2 p, float h) { return clamp(1. - .045 * max(canopyL(p, LODC + 2.) - h, 0.) - .022 * max(canopyL(p, LODC + 4.) - h, 0.), .22, 1.); }
/** Crowns, hedges and buildings between here and the sun. */
float shadow(vec3 q, float tx) {
  vec3 s = vec3(vKeyDir.x, -vKeyDir.z, vKeyDir.y); float hz = max(length(s.xy), .08); s /= hz;
  float d = max(tx, 2.), t = d * .75, v = 1., keep = LODC;
  for (int i = 0; i < 12; i++) {
    vec3 r = q + s * t; float c = r.z - ground(r.xy); if (c > 42.) break;
    v = min(v, (c - canopyL(r.xy, LODC)) / (.9 + t * .035) + 1.); if (v <= 0.) { v = 0.; break; }
    t += d; d *= 1.22; LODC += .16;
  }
  LODC = keep; return clamp(v, 0., 1.);
}

struct Spot { vec3 q; float h; float tree; };
float grey(vec3 c) { return dot(c, vec3(.3, .55, .15)); }
vec3 around(vec2 p) { vec4 l = LV == 2 ? vL[2] : vL[1]; return textureLod(vA12, vec3(vec2(p.x - l.x, l.y - p.y) * l.z, LV == 2 ? 1. : 0.), 3.).rgb; }      // mean colour of the neighbourhood
vec3 lit(Spot s, vec3 rd, float fp, float tx) {
  vec2 p = s.q.xy; vec4 S = uSeason; vec3 sun = vec3(vKeyDir.x, -vKeyDir.z, vKeyDir.y), col, n; float w = 0., ao = openness(p, s.h), up = 1., deep = 1.;
  if (s.tree > .5) {
    // The flank of a crown has the colour of the crown, not of the thin ring where the map drops to the ground.
    n = normalAt(p, FINE ? 1.4 : tx); vec2 g = -n.xy / max(n.z, .04); float steep = smoothstep(.9, 3.5, length(g)); vec2 pc = p + normalize(g + 1e-5) * steep * 2.4;
    float r = fp * exp2(steep * (FINE ? 1.8 : .6)); vec3 A = autumnAt(pc, vec2(r, 0.), vec2(0., r), 0.), K = kindAt(pc); float ev = K.r;
    vec3 other = seasonAt(p, 0.) * S.x + seasonAt(p, 2.) * S.y + seasonAt(p, 4.) * S.w; other *= mix(1., clamp(grey(A) / max(grey(around(p)), .004), .5, 1.8), .5);
    col = A * S.z + other; col = mix(col, min(A, vec3(.07, .075, .04)) * vec3(.9, 1.05, 1.), ev * (1. - S.z));
    if (FINE) {     // clumps of leaves: lumps that catch the light on top and are dark underneath
      float k = 1. - smoothstep(2.4, 4., fp); vec3 an = pow(abs(n), vec3(2.)); an /= an.x + an.y + an.z; vec3 u = s.q / CLUMP * 1.35;
      vec4 t = textureLod(vN, u.xy, LODN), a = textureLod(vN, u.yz + .37, LODN), b = textureLod(vN, u.xz + .71, LODN), N = t * an.z + a * an.x + b * an.y;
      vec3 bump = vec3((t.b - .5) * an.z + (b.b - .5) * an.y, (t.a - .5) * an.z + (a.b - .5) * an.x, (a.a - .5) * an.x + (b.a - .5) * an.y); n = normalize(n - bump * 1.9 * k);
      col *= mix(1., .62 + .76 * N.g, k); ao *= mix(1., .45 + .95 * N.r, k);
    }
    float rel = clamp(s.h / max(max(canopyL(pc, LODC + 1.), canopyL(p, LODC)), 2.), 0., 1.); ao *= mix(.32, 1., smoothstep(.05, .85, rel)); deep = mix(.45, 1., smoothstep(.1, .8, rel));      // low branches stand in the shade of the crown
    w = .35; up = mix(.16, .3, ev);
  } else {
    n = groundNormal(p, max(8., fp)); float nv = max(-dot(rd, n), .06); vec2 along = normalize(rd.xy + 1e-5), across = vec2(-along.y, along.x);
    vec3 A = autumnAt(p, across * fp, along * min(fp / nv, fp * 16.), 0.), K = kindAt(p), other = seasonAt(p, 1.) * S.x + seasonAt(p, 3.) * S.y + seasonAt(p, 5.) * S.w;
    other *= mix(1., clamp(grey(A) / max(grey(around(p)), .004), .5, 1.8), .6); col = A * S.z + mix(other, A * (1. - S.z), K.g);
  }
  float nl = clamp((dot(n, sun) + w) / (1. + w), 0., 1.), v = nl > 0. ? shadow(s.q + vec3(0., 0., .15 + .5 * s.tree), tx) : 0.;
  col = mix(col, vec3(.8, .83, .88), uSnow * up);
  vec3 E = vKeyE * nl * v * deep + uSkyE * ao * (.55 + .45 * n.z) + (vKeyE * max(vKeyDir.y, 0.) + uSkyE) * .05 * ao;
  return col * E * RECIPROCAL_PI;
}

layout(location = 0) out highp vec4 outColor;
#ifdef VALLEY_EARLY   // the spot found always lies behind the hull
  #ifdef USE_REVERSED_DEPTH_BUFFER
    layout(depth_less) out highp float gl_FragDepth;
  #else
    layout(depth_greater) out highp float gl_FragDepth;
  #endif
#endif
void main() {
  // The land comes in after the first picture, out of the haze: dot by dot, evened out over the frames.
  if (vShow < 1. && fract(52.9829189 * fract(dot(gl_FragCoord.xy + 5.588238 * float(uFrame), vec2(.06711056, .00583715)))) >= vShow) {
    outColor = vec4(0., 0., 0., 1.);
    #ifdef USE_REVERSED_DEPTH_BUFFER
      gl_FragDepth = 0.;
    #else
      gl_FragDepth = 1.;
    #endif
    return; }
  vec3 r = vP - cameraPosition; float dist = length(r); vec3 rd = vec3(r.x, -r.z, r.y) / dist; vec2 p0 = vec2(vP.x, -vP.z); float z0 = vP.y + valleyDrop(p0);
  // level of the maps: the 12 km square, the 33 km square, the rest. Near each edge the finer one has faded to the resolution of the next.
  vec2 a = p0 - vec2(vL[0].x, vL[0].y - 1. / vL[0].z), b = vec2(vL[0].x + 1. / vL[0].z, vL[0].y) - p0; float e0 = min(min(a.x, a.y), min(b.x, b.y));
  a = p0 - vec2(vL[1].x, vL[1].y - 1. / vL[1].z); b = vec2(vL[1].x + 1. / vL[1].z, vL[1].y) - p0; float e1 = min(min(a.x, a.y), min(b.x, b.y));
  LV = e0 > 60. ? 0 : e1 > 200. ? 1 : 2; float edge = LV == 0 ? 2. * (1. - smoothstep(80., 1100., e0)) : LV == 1 ? 2. * (1. - smoothstep(250., 3500., e1)) : 0.;
  float tx0 = LV == 0 ? 2. : LV == 1 ? 8. : 32., fp = dist * uPix; LODC = max(log2(fp / tx0), edge); LODC = max(LODC, 0.); LODG = max(LODC - 1., 0.); float tx = tx0 * exp2(LODC);
  FINE = LV == 0 && fp < 4.; LODN = max(log2(fp * 256. / CLUMP), 0.);
  // along the ray: long steps where nothing can be in the way, short ones close to crowns, then halving until the spot is found
  float base = max(tx, 2.6) * .9, cell = (LV == 0 ? 12. : LV == 1 ? 32. : 128.) * .95 / max(length(rd.xy), .05), t = 0., was = 0.; vec3 q; Spot s; bool hit = false; int used = 0;
  for (int i = 0; i < STEPS; i++) {
    used = i;
    q = vec3(p0, z0) + rd * t; float g = ground(q.xy), c = canopy(q.xy), h = q.z - g;
    if (h < c) { hit = true; break; }
    if (h > 60.) break;
    float free = (h - reach(q.xy)) / max(-rd.z, .004); was = t; t += free > base ? min(free, cell) : max(base, (h - c) * .4);
  }
  if (!hit) { if (rd.z > -.002 || q.z - ground(q.xy) > 60.) {   // nothing here: leave the pixel to the sky. No discard, it would switch the early depth test off.
    outColor = vec4(0., 0., 0., 1.);
    #ifdef USE_REVERSED_DEPTH_BUFFER
      gl_FragDepth = 0.;
    #else
      gl_FragDepth = 1.;
    #endif
    return; } }
  else if (t > 0.) for (int i = 0; i < 6; i++) { float m = .5 * (was + t); q = vec3(p0, z0) + rd * m; if (q.z - ground(q.xy) < canopy(q.xy)) t = m; else was = m; }
  q = vec3(p0, z0) + rd * t; s.q = q; s.h = max(q.z - ground(q.xy), 0.); float c = canopy(q.xy); s.tree = c > 1.2 && s.h > .15 ? 1. : 0.;
  vec3 col = lit(s, rd, fp, tx);
  vec3 sc = vec3(q.x, q.z - valleyDrop(q.xy), -q.y); vec4 cp = projectionMatrix * (viewMatrix * vec4(sc, 1.));
  #ifdef USE_REVERSED_DEPTH_BUFFER
    gl_FragDepth = cp.z / cp.w;
  #else
    gl_FragDepth = cp.z / cp.w * .5 + .5;
  #endif
  if (uDbg == 1) col = uSkyE * vec3(float(used) / float(STEPS), hit ? .2 : 0., hit ? 0. : 1.); if (uDbg == 2) col = uSkyE * (LV == 0 ? vec3(.5, 0., 0.) : LV == 1 ? vec3(0., .5, 0.) : vec3(0., 0., .5)) * (s.tree + .3); if (uDbg == 3) col = autumnAt(q.xy, vec2(fp, 0.), vec2(0., fp), 0.) * (uSkyE + uSunE) * .3; if (uDbg == 4) col = uSkyE * (normalAt(q.xy, tx) * .5 + .5) * .5;
  outColor = vec4(col, 1.);
}`

export function valleyMaterial(globals: Globals, maps: Record<string, THREE.IUniform>, lumps: THREE.Texture, early = false): THREE.ShaderMaterial {
  const none = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); none.needsUpdate = true
  const m = new THREE.ShaderMaterial({
    name: 'valley', glslVersion: THREE.GLSL3, vertexShader: VERT, fragmentShader: FRAG, defines: { STEPS: 96, ...(early ? { VALLEY_EARLY: '' } : {}) } as Record<string, any>,
    uniforms: { ...(globals as any), ...maps, uPix: { value: 0.001 }, uDbg: { value: 0 }, vKeyDir: { value: new THREE.Vector3(0, 1, 0) }, vKeyE: { value: new THREE.Color() }, vN: { value: lumps }, vFar: { value: none }, vFarK: { value: new THREE.Vector4() } },
  })
  m.toneMapped = false
  return m
}
