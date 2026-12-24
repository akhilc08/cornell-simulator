// What the ground looks like: aerial colour from afar, real material close up, ragged edges, wear, seasons, fallen leaves, snow and rain.
//
// Every pixel asks the maps (pages.ts) what lies here, what lies across the nearest edge and how far that edge is. Colour is the survey's colour times the
// shared material divided by its own local mean, so near and far agree by construction and no ring shows where detail begins.
import * as THREE from 'three'
import type { Ctx } from '../../core/types'
import { MATERIAL_GLSL, matId, type MaterialSet } from '../../core/arch-material'
import { usesMaterials } from '../../core/arch/near'
import { GRASS_GROUND_GLSL, grassGroundUniforms } from '../plants/grass-ground'
import { PAGES_GLSL, type GroundPages } from './pages'
import { BANK_REACH } from './snow-banks'
import { PRINTS_GLSL, printUniforms } from './snow-prints'

/**
 * One line per ground class.
 * mat   shared material
 * hard  paving
 * hp    1 = the texture gives only fine detail and everything broader than half a metre comes from the survey; 0 = whole texture (bricks, slabs)
 * nor   strength of the relief
 * grow  metres that living ground creeps over an edge with it
 * grass share of living grass
 * uv    1 = laid along the path (mesh uv)
 * keep  share of the snow that is left after ploughs, shovels and feet
 * wet   how dark rain makes it (factor on the colour)
 * mean  linear albedo, high summer
 * age   for paving: how cracked, share of tarred cracks, moss in the joints, gum and stains
 */
interface Look { n: string; mat: string; hard: 0 | 1; hp: number; nor: number; grow: number; grass: number; uv: 0 | 1; keep: number; wet: number; mean: [number, number, number]; age: [number, number, number, number] }
const L = (n: string, mat: string, hard: 0 | 1, hp: number, nor: number, grow: number, grass: number, uv: 0 | 1, keep: number, wet: number, mean: [number, number, number], age: [number, number, number, number] = [0, 0, 0, 0]): Look => ({ n, mat, hard, hp, nor, grow, grass, uv, keep, wet, mean, age })
export const LOOK: Look[] = [
  L('none', 'grass_lawn', 0, 1, 1, 0.05, 1, 0, 1, 0.7, [0.066, 0.104, 0.04]),
  L('lawn', 'grass_lawn', 0, 1, 1, 0.05, 1, 0, 1, 0.72, [0.066, 0.104, 0.04]),
  L('rough', 'grass_rough', 0, 1, 1, 0.09, 1, 0, 1, 0.72, [0.082, 0.107, 0.04]),
  L('meadow', 'grass_rough', 0, 1, 1, 0.12, 1, 0, 0.9, 0.72, [0.115, 0.118, 0.055]),
  L('woodland', 'forest_floor', 0, 0.8, 1, 0.15, 0, 0, 0.8, 0.55, [0.085, 0.066, 0.043]),
  L('bed', 'mulch', 0, 1, 1, 0.03, 0, 0, 0.95, 0.55, [0.072, 0.052, 0.036]),
  L('dirt', 'dirt', 0, 0.8, 1, 0.08, 0, 0, 0.7, 0.5, [0.165, 0.141, 0.11]),
  L('rock', 'creek_bed', 0, 0.4, 1, 0.12, 0, 0, 0.6, 0.6, [0.15, 0.145, 0.135]),
  L('gravel', 'gravel', 1, 1, 1, 0.14, 0, 0, 0.7, 0.6, [0.26, 0.25, 0.23]),
  L('concrete', 'concrete_walk', 1, 0, 1, 0.035, 0, 1, 0.17, 0.58, [0.36, 0.34, 0.305], [0.3, 0, 0.35, 1]),
  L('asphaltpath', 'asphalt_path', 1, 0.6, 1, 0.025, 0, 0, 0.2, 0.52, [0.2, 0.193, 0.182], [0.62, 0.05, 0, 0.6]),
  L('road', 'asphalt_path', 1, 0.7, 1, 0.02, 0, 0, 0.1, 0.52, [0.1, 0.1, 0.1], [0.5, 0.8, 0, 0.6]),
  L('parking', 'asphalt_path', 1, 0.7, 1, 0.03, 0, 0, 0.17, 0.52, [0.11, 0.11, 0.109], [0.66, 0.6, 0, 0.8]),
  L('brick', 'brick_paver', 1, 0, 1, 0.025, 0, 1, 0.18, 0.6, [0.2, 0.105, 0.075], [0.12, 0, 0.55, 0.8]),
  L('bluestone', 'bluestone_paver', 1, 0, 1, 0.035, 0, 1, 0.18, 0.55, [0.21, 0.215, 0.22], [0.16, 0, 0.7, 0.7]),
  L('slab', 'concrete_walk', 1, 0, 1, 0.03, 0, 1, 0.15, 0.58, [0.33, 0.315, 0.29], [0.5, 0.1, 0.2, 1]),
  L('turf', 'turf_artificial', 0, 1, 0.6, 0, 0, 0, 1, 0.75, [0.045, 0.085, 0.035]),
  L('track', 'running_track', 1, 0.7, 1, 0, 0, 0, 1, 0.7, [0.23, 0.075, 0.055], [0.1, 0, 0, 0.3]),
  L('court', 'asphalt_path', 1, 0.8, 0.5, 0, 0, 0, 1, 0.65, [0.08, 0.13, 0.12], [0.3, 0, 0, 0.3]),
  L('infield', 'sand', 0, 1, 0.7, 0.05, 0, 0, 1, 0.55, [0.26, 0.165, 0.11]),
  L('sand', 'sand', 0, 1, 1, 0.05, 0, 0, 1, 0.6, [0.48, 0.42, 0.33]),
  L('green', 'grass_lawn', 0, 1, 0.6, 0.04, 1, 0, 1, 0.72, [0.055, 0.108, 0.03]),
  L('water', 'creek_bed', 0, 0.4, 1, 0.1, 0, 0, 0.3, 0.6, [0.09, 0.085, 0.07]),
  L('building', 'gravel', 1, 1, 1, 0.02, 0, 0, 0.6, 0.6, [0.2, 0.2, 0.2]),
  L('steps', 'concrete_walk', 1, 0, 1, 0.02, 0, 1, 0.12, 0.58, [0.3, 0.29, 0.27], [0.3, 0, 0.3, 0.8]),
  L('deck', 'wood_weathered', 1, 0, 1, 0.02, 0, 1, 0.3, 0.55, [0.2, 0.16, 0.12]),
  L('crop', 'dirt', 0, 1, 1, 0.1, 0, 0, 1, 0.55, [0.13, 0.105, 0.07]),
  L('paver', 'precast_paver', 1, 0, 1, 0.025, 0, 1, 0.18, 0.58, [0.27, 0.255, 0.235], [0.05, 0, 0.45, 0.8]),
  L('ring', 'mulch', 0, 1, 1, 0.03, 0, 0, 0.95, 0.55, [0.058, 0.040, 0.027]),      // fresh mulch round a young tree: newer than the survey, which still shows lawn there
]
usesMaterials(LOOK.map(l => matId(l.mat)))      // the ground mixes them everywhere
const N = LOOK.length, f = (v: number) => (Number.isInteger(v) ? v + '.' : String(v))
const table = (name: string, type: string, v: (l: Look) => string) => `const ${type} ${name}[${N}] = ${type}[${N}](${LOOK.map(v).join(', ')});\n`

const PARS = /* glsl */`
varying vec3 vGP; varying vec2 vGUv; varying vec3 vGN;
uniform vec4 uGSeason; uniform float uGSnow, uGWet, uGLeaf, uGTime; uniform vec3 uGSun; uniform int uGDebug;
uniform vec3 uGMean[${N}], uGSurvey[${N}]; // true mean albedo of each class in high summer; mean of the survey's colour for it
uniform sampler2DArray uGTex;             // fallen leaves: 0 maple colour + rank, 1 maple normal + height, 2 and 3 the same for oak; 4 cracks, tar and stains
${table('G_MAT', 'int', l => String(matId(l.mat)))}
${table('G_LOOK', 'vec4', l => `vec4(${f(l.hard)}, ${f(l.hp)}, ${f(l.nor)}, ${f(l.grow)})`)}
${table('G_LOOK2', 'vec4', l => `vec4(${f(l.grass)}, ${f(l.uv)}, ${f(l.keep)}, ${f(l.wet)})`)}
${table('G_AGE', 'vec4', l => `vec4(${l.age.map(f).join(', ')})`)}
#define G_HARD(c) (G_LOOK[c].x > .5)
#define G_ROAD(c) ((c) == 11 || (c) == 12)
struct GM { vec3 c; vec3 n; float ao, r, h; };   // detail around a mean of one, slope of the relief, occlusion, roughness, height 0..1

float gLum(vec3 c) { return dot(c, vec3(.2126, .7152, .0722)); }
float gSq(float x) { return x * x; }

/** Metres to array coordinates for paving: rows of tiles are shifted by whole bricks, so a plaza does not repeat. */
vec3 gTile(int id, vec2 m) {
  vec4 a = uMatA[id], b = uMatB[id]; vec2 q = m / a.xy; float s = archRnd(ivec3(int(floor(q.y)), id, 7)).x; if (b.w > 0.) s = floor(s * a.x / b.w) * b.w / a.x;
  return vec3(q.x + s, q.y, a.w);
}
/** A shared material as detail around a mean of one. hp = 1: only what is finer than half a metre, so no tile can be seen repeating. */
GM gDetail(int id, vec2 m, vec2 dx, vec2 dy, float hp) {
  vec4 a = uMatA[id]; vec2 s = 1. / a.xy; vec2 gx = dx * s, gy = dy * s; archWait(id, gx, gy); GM o; vec3 c, n, p, low;
  float lod = log2(float(textureSize(uMatColor, 0).x) * s.x * .45);
  if (uMatB[id].z > .5) {
    vec3 t = gTile(id, m); vec4 q = textureGrad(uMatColor, t, gx, gy); c = q.rgb * (1. + (q.a - .5) * .16); n = textureGrad(uMatNormal, t, gx, gy).xyz; p = textureGrad(uMatOrh, t, gx, gy).xyz;
    low = textureLod(uMatColor, t, 20.).rgb;
  } else {
    vec2 q = m * s; float k = texture2D(uArchNoise, q * .13).r * 8., i = floor(k);
    vec3 t0 = vec3(q + fract(vec2(.754877, .569840) * i), a.w), t1 = vec3(q + fract(vec2(.754877, .569840) * (i + 1.)), a.w);
    vec3 p0 = textureGrad(uMatOrh, t0, gx, gy).xyz, p1 = textureGrad(uMatOrh, t1, gx, gy).xyz; float w = smoothstep(.3, .7, k - i + (p1.z - p0.z) * .5);
    c = mix(textureGrad(uMatColor, t0, gx, gy).rgb, textureGrad(uMatColor, t1, gx, gy).rgb, w); n = mix(textureGrad(uMatNormal, t0, gx, gy).xyz, textureGrad(uMatNormal, t1, gx, gy).xyz, w); p = mix(p0, p1, w);
    low = mix(textureLod(uMatColor, t0, 20.).rgb, mix(textureLod(uMatColor, t0, lod).rgb, textureLod(uMatColor, t1, lod).rgb, w), hp);
  }
  o.c = min(c / max(low, 1e-3), 4.); n = archUnpackNormal(n.xy); o.n = vec3(n.xy / max(n.z, .2), 1.); o.ao = p.x; o.r = p.y; o.h = p.z; return o;
}

/** Grain finer than the shared pictures hold, for what lies right underfoot: the same picture again, four times smaller. Returns a factor, bends the slope. */
float gGrain(int id, vec2 m, vec2 dx, vec2 dy, float k, inout vec3 n, inout float ao) {
  vec4 a = uMatA[id]; vec2 s = 3.83 / a.xy; vec3 t = vec3(m * s + .37, a.w); vec2 gx = dx * s, gy = dy * s; archWait(id, gx, gy); float lod = log2(float(textureSize(uMatColor, 0).x) * s.x * .06);
  float c = gLum(textureGrad(uMatColor, t, gx, gy).rgb) / max(gLum(textureLod(uMatColor, t, lod).rgb), 1e-3); vec2 q = textureGrad(uMatNormal, t, gx, gy).xy * 2. - 1.; n.xy += q * .7 * k; ao *= mix(1., textureGrad(uMatOrh, t, gx, gy).x, .5 * k);
  return mix(1., clamp(c, .35, 2.2), .8 * k);
}

/** The colour of the ground through the year. a: high summer albedo. n: 0..1, how dry this spot is. */
vec3 gSeasonal(int c, vec3 a, float n) {
  vec4 s = uGSeason;
  if (c <= 1 || c == 21) {   // mown lawn: green into November but for a few dry patches, then straw with olive and moss green in it
    vec3 may = a * vec3(1.02, 1.10, .86), fall = mix(a * vec3(1.12, .985, 1.03), a * vec3(2.1, 1.24, 1.9), .62 * smoothstep(.45, 1., n));
    vec3 bare = mix(mix(a * vec3(3.0, 1.98, 2.2), a * vec3(3.55, 2.14, 2.9), smoothstep(.0, .4, n)), a * vec3(4.3, 2.42, 3.7), smoothstep(.25, .9, n)); return may * s.x + a * vec3(1.12, 1.26, .96) * s.y + fall * s.z + bare * s.w;
  }
  if (c <= 3) {              // rough and meadow
    float wild = c == 2 ? .5 : 1., l = gLum(a), dry = clamp(s.z * (mix(.45, .75, wild) + (n - .5) * .35) + s.w * mix(.80, .95, wild) + s.x * mix(.12, .3, wild) + (n - .5) * (s.w * .4 + s.x * .15), 0., 1.);
    a = mix(a, a * vec3(.98, 1.1, .8), s.x); return mix(a, l * mix(vec3(1.66, 1.26, .74), vec3(1.72, 1.24, .74), wild) * mix(1.2, 1.35, wild), dry);
  }
  if (c == 4) return mix(a, a * vec3(1.1, .98, .85), s.z) * (1. + .12 * s.w);
  if (c >= 10 && c <= 12) return a * (vec3(1.02, 1.01, .99) * s.x + vec3(1.10, 1.03, .95) * s.y + vec3(1., .99, .97) * s.z + vec3(1.2, 1.2, 1.15) * s.w);   // asphalt: pale with dust in summer, blue-grey in winter
  return a;
}

/** Colour of class c here: its true mean, with the pattern of the survey. Close to the eye its contrast is held back: what is left there of cars, shadows and people is no wider than a step. */
vec3 gBig(int c, vec2 xz, float D, vec2 dx, vec2 dy, float n) {
  if (uGDebug == 9) return gSeasonal(c, uGMean[c], n);
  vec3 a = gAlbedo(xz, D, dx, dy); float k = mix(G_HARD(c) ? .5 : .8, 1., smoothstep(6., 90., D));
  vec3 q = clamp(log(max(a, 1e-4) / uGSurvey[c]), -1.6, 1.6) * k;
  if (c == 28) q = vec3(0.);
  if (G_LOOK2[c].x > .5) { float l = dot(q, vec3(.3, .5, .2)); q = mix(vec3(l), q, .6); }
  return gSeasonal(c, uGMean[c] * exp(q), n);
}

/** Leaves lying on the ground. amount 0..1 of a full carpet. Returns colour and cover, n = slope of the leaf, sh = shadow they throw on what is below. */
vec4 gLeaves(vec2 xz, vec2 dx, vec2 dy, float amount, float oak, vec3 local, float foot, vec4 v1, vec4 v2, out vec2 n, out float sh) {
  const float T = 1. / 2.048; vec3 col = vec3(0.); float cov = 0.; n = vec2(0.); sh = 0.; float far = smoothstep(.012, .05, foot), hard = mix(110., 7., smoothstep(.004, .035, foot)), clump = 0.; if (far > .001) clump = ((texture2D(uArchNoise, mat2(.80, .60, -.60, .80) * xz * .127 + .37).b - .5) * 1.3 + (texture2D(uArchNoise, mat2(.35, -.94, .94, .35) * xz * .071 + .11).g - .5) * 1.2 + (texture2D(uArchNoise, mat2(.94, .34, -.34, .94) * xz * .093).a - .5) * 1.1) * (1. - smoothstep(.25, .8, foot));
  for (int k = 0; k < 2; k++) {
    float set = (k == 0 ? oak : 1. - oak) > .5 ? 1. : 0.; float share = k == 0 ? max(oak, 1. - oak) : min(oak, 1. - oak) * .9 + .1;
    float a = amount * share * (k == 0 ? .25 + 1.5 * v1.r * v1.r + .5 * v2.b : .3 + 1.4 * v1.b); if (a < .004) continue;
    mat2 R = k == 0 ? mat2(.9063, .4226, -.4226, .9063) : mat2(.4540, -.8910, .8910, .4540) * 1.13; vec2 p = R * xz * T, gx = R * dx * T, gy = R * dy * T;
    vec4 c = textureGrad(uGTex, vec3(p, set * 2.), gx, gy); float near = clamp((a - c.a) * hard + .5, 0., 1.) * step(c.a, .9985), vis = mix(near, 1. - exp(-1.72 * max(a * (1. + 1.8 * clump), 0.)), far);
    vec3 mean = set > .5 ? vec3(.332, .162, .067) : vec3(.385, .236, .046), leaf = c.rgb * c.rgb; leaf = mix(leaf, mean * max(.66 + .75 * clump, .25), far) * mix(vec3(1.), clamp(local / mean, .3, 1.6), .72);
    if (far < .99) {
      vec4 q = textureGrad(uGTex, vec3(p, set * 2. + 1.), gx, gy); vec2 m = (q.rg * 2. - 1.) * R; n = mix(n, m * (1. - far), vis);
      vec2 l = -uGSun.xz / max(uGSun.y, .16) * .012; float r = textureGrad(uGTex, vec3(p - R * l * T, set * 2.), gx * 1.5, gy * 1.5).a; sh = max(sh, clamp((a - r) * 110. + .5, 0., 1.) * step(r, .9985) * (1. - far));
    }
    col = mix(col, leaf, cov > 0. ? vis : 1.); cov = 1. - (1. - cov) * (1. - vis);
  }
  return vec4(col, cov);
}

/** ?ground=bench: every class as a 6 m square on the Ag Quad, for judging materials side by side. */
void gBench(vec2 xz, inout GSurf s) {
  vec2 q = (xz - vec2(599., -140.)) / 6., c = floor(q), m = q - c; if (c.x < 0. || c.y < 0. || c.x > 6. || c.y > 3.) return;
  float l = m.x, r = 1. - m.x, u = m.y, w = 1. - m.y, e = min(min(l, r), min(u, w)); vec2 n = e == l ? vec2(1., 0.) : e == r ? vec2(-1., 0.) : e == u ? vec2(0., 1.) : vec2(0., -1.);
  s.a = int(c.y * 7. + c.x); vec2 o = c - n; s.b = o.x < 0. || o.y < 0. || o.x > 6. || o.y > 3. ? 1 : int(o.y * 7. + o.x); s.d = e * 6.; s.n = n;
}

float gRough, gAO, gSpec, gSunny, gGrass = 0., gFallen = 0.;             // gFallen: share of leaves lying here; gSunny: share of the direct light that gets past blades, leaves and banks of snow
/** Everything. Returns false when the grass camera only wants colour and cover (they are in col and nw.x then). */
bool gSurface(vec3 P, vec3 N, out vec3 c, out vec3 nw) {
  if (uGDebug == 7) { c = vec3(.07, .09, .035); nw = N; gRough = .9; gAO = gSpec = gSunny = 1.; return true; }   // ?ground=flat: what everything else costs
  vec2 xz = P.xz, dx = dFdx(xz) * uSharp, dy = dFdy(xz) * uSharp, uvx = dFdx(vGUv) * uSharp, uvy = dFdy(vGUv) * uSharp; vec3 px = dFdx(P), py = dFdy(P); float D = distance(P, uGEye);
  vec3 V = isOrthographic ? vec3(0., 1., 0.) : normalize(cameraPosition - P);
  float foot = sqrt(max(length(dx) * length(dy), 1e-12)), near = 1. - smoothstep(.12, .3, foot);     // metres per pixel; 1 where fine material is worth drawing
  // Noise at 1.6, 12 and 88 m. Each goes flat before its period could be seen as a pattern from the air.
  vec4 n1 = mix(texture2D(uArchNoise, xz * .61), vec4(.5), smoothstep(.02, .05, foot)), n2 = mix(texture2D(uArchNoise, xz * .083 + .31), vec4(.5), smoothstep(.12, .35, foot)), n3 = mix(texture2D(uArchNoise, xz * .0113 + .57), vec4(.5), smoothstep(.9, 2.5, foot));

  // Which surface, and how close its edge.
  // Clover, moss, thin and lush spots: broad patches lean yellow or blue, small ones lighter or darker.
  vec3 variety = (1. + .22 * (n2.r - .5) + .16 * (n3.b - .5) + .10 * (n1.b - .5)) * mix(vec3(1.), vec3(1.16, 1.02, .82), (n3.g - .5) * .9 + (n2.b - .5) * .8);
  GSurf s = gSurf(xz, D); float dryness = clamp(n2.b * .55 + n3.r * .75 - .18 + (n1.r - .5) * .16, 0., 1.);   // dry patches come in groups, with frayed edges
  if (uGDebug == 9) gBench(xz, s);
  int a = s.a, b = s.b; float d = s.d, calm = s.d; vec2 en = s.n; bool ha = G_HARD(a), hb = G_HARD(b);
  float ragged = n1.r * .7 + n2.g * .3;
  // Close up, crumbs: the rim of an old path is no line, grit lies over it and earth between.
  vec4 crumb = vec4(.5); if ((a == 10 || b == 10) && ha != hb && d < .5 && foot < .03) crumb = mix(mix(texture2D(uArchNoise, xz * 2.9 + .23), texture2D(uArchNoise, xz * 9.7 + .61), .5), vec4(.5), smoothstep(.012, .03, foot));
  if (ha != hb) { float g = (G_LOOK[a].w + G_LOOK[b].w) * .5 * max(ragged * 1.7 - .35, 0.) + (n2.r - .5) * .03 + (crumb.r - .5) * .11; d += ha ? -g : g; }
  else if (!ha) d += (ragged - .5) * 1.1;
  if (d < 0.) { int q = a; a = b; b = q; d = -d; calm = -calm; en = -en; ha = G_HARD(a); hb = G_HARD(b); }
  float el = length(en); en = el > .01 ? en / el : vec2(0.);
  float across = el > .01 ? abs(dot(en, dx)) + abs(dot(en, dy)) : foot, thin = clamp(.03 / max(across, .001), 0., 1.);   // thin: how well a 3 cm line can be seen
  float cov = clamp(.5 + .5 * d / max(across * .5, !ha && !hb ? .12 : a == 10 || b == 10 ? .028 : .004), .5, 1.);

  // The first surface.
  vec3 big = gBig(a, xz + en * max(0., .3 - d), D, dx, dy, dryness); if (G_LOOK2[a].x > .5) big *= variety; c = big;
  vec2 uv = vec2(xz.x, -xz.y), ux = vec2(dx.x, -dx.y), uy = vec2(dy.x, -dy.y); vec3 T = vec3(1., 0., 0.), B = vec3(0., 0., -1.);
  #ifdef GROUND_UV
    if (G_LOOK2[a].y > .5) { uv = vGUv; ux = uvx; uy = uvy; float q = ux.x * uy.y - uy.x * ux.y; if (abs(q) > 1e-14) { T = (px * uy.y - py * ux.y) / q; B = (py * ux.x - px * uy.x) / q; } }
  #endif
  T = normalize(T - N * dot(N, T)); B = normalize(B - N * dot(N, B));
  float r = .92, ao = 1., h = .5, grass0 = G_LOOK2[a].x; nw = N;
  if (near > 0.) {
    GM g = gDetail(G_MAT[a], uv, ux, uy, G_LOOK[a].y); float fine = 1. - smoothstep(.0018, .0045, foot); if (fine > 0. && uMatB[G_MAT[a]].z < .5 && grass0 < .5) c *= gGrain(G_MAT[a], uv, ux, uy, fine, g.n, g.ao); c *= mix(vec3(1.), g.c, near); nw = normalize(N + (T * g.n.x + B * g.n.y) * G_LOOK[a].z * near); r = mix(r, g.r, near); ao = mix(1., g.ao, near); h = g.h;
  }
  float grass = G_LOOK2[a].x;
  if (cov < .995) {
    vec3 c2 = gBig(b, xz - en * (d + .3), D, dx, dy, dryness) * (G_LOOK2[b].x > .5 ? variety : vec3(1.)), nq = N; float r2 = .92, ao2 = 1.;
    if (near > 0.) {
      GM g = gDetail(G_MAT[b], vec2(xz.x, -xz.y), vec2(dx.x, -dx.y), vec2(dy.x, -dy.y), G_LOOK[b].y); vec3 T2 = normalize(vec3(1., 0., 0.) - N * N.x), B2 = normalize(vec3(0., 0., -1.) + N * N.z);
      c2 *= mix(vec3(1.), g.c, near); nq = normalize(N + (T2 * g.n.x + B2 * g.n.y) * G_LOOK[b].z * near); r2 = mix(r2, g.r, near); ao2 = mix(1., g.ao, near);
    }
    c = mix(c2, c, cov); nw = normalize(mix(nq, nw, cov)); r = mix(r2, r, cov); ao = mix(ao2, ao, cov); grass = mix(G_LOOK2[b].x, grass, cov);
  }
  vec4 can = gMask(1, xz);
  float over = -dot(uGSun.xz, en) / max(uGSun.y, .09); gSunny = 1.;   // metres of shadow for each metre of height at the edge, above 0 on the side away from the sun
  // Beside a path: a strip of bare soil and grit where the turf ends, wider where people cut the corner. Under dense crowns the turf is thin too.
  if (!ha && grass > .5 && D < 90.) {
    // The turf does not end, it gets thin: over 10 to 30 cm blades stand fewer and fewer in straw and sand, here wider, there hardly at all.
    float fray = .07 + (G_ROAD(b) ? .10 : a == 21 ? .03 : .26) * smoothstep(.2, .85, n2.b * .7 + n3.b * .3) + .05 * n1.a, strip = hb ? smoothstep(1.1, .1, d / fray + (n1.g - .5) * .5) * clamp(.16 / max(across, .001), .35, 1.) * .92 : 0.;
    float wear = max(strip, hb ? exp(-d / .26) * smoothstep(.40, .74, n2.r * .55 + n3.g * .45) * .95 : 0.) + can.r * (.3 + .7 * can.g) * smoothstep(.5, .85, n2.g * .5 + n1.r * .5) * .42;   // thin turf is a thing of evergreens: under oaks the lawn runs up to the trunk
    if (wear > .04) {
      GM g = gDetail(${matId('dirt')}, vec2(xz.x, -xz.y), vec2(dx.x, -dx.y), vec2(dy.x, -dy.y), .7); float m = smoothstep(.12, .95, wear + (g.h - h) * .10 + (n1.a - .5) * .30);
      vec3 soil = uGMean[6] * (hb ? .80 + .35 * n1.b : .8) * mix(vec3(1.), vec3(.80, .74, .66), uGSeason.w) * mix(vec3(1.), mix(vec3(.70, .58, .47), vec3(1.2, 1.06, .88), clamp(.5 + (n2.r - .5) * .9 + (crumb.b - .5) * 1.6 + .5 * smoothstep(.16, .0, d) - .15, 0., 1.)), uGSeason.y) * mix(vec3(1.), g.c, near * .55);
      if (hb) {   /* straw where it thins, sand at the rim */
        float dryEdge = smoothstep(.95, .35, m), pale = clamp(strip * 1.2, 0., 1.); soil = mix(soil, uGMean[6] * vec3(1.42, 1.30, 1.12) * (.82 + .36 * n1.b) * mix(vec3(1.), g.c, near * .4), pale * .75); c = mix(c, gLum(c) * vec3(1.75, 1.36, .80), dryEdge * m * .75 * (1. - uGSeason.y * .4));
      }
      c = mix(c, soil, m * m * (3. - 2. * m)); nw = normalize(mix(nw, normalize(N + (T * g.n.x + B * g.n.y) * near * .22), m)); r = mix(r, g.r, m); grass *= 1. - smoothstep(.1, 1., m);
    }
  }
  // Paving ages: polished in the middle, soil washed over its rim, cracks with green in them, tar, gum, moss in the joints.
  if (ha) {
    vec4 ag = G_AGE[a]; float rim = exp(-d / .13), soft = hb ? 0. : 1.;
    // Dust worn pale where feet go, in blots; grit and soil washed over the rim; the ragged shadow of the turf when the sun stands behind it.
    if (a == 10) {   // the quad's old asphalt: a film of road salt in winter, bleached and sandy in summer, darker and cleaner along the rim
      float film = smoothstep(.04, .6, d + (n1.r - .5) * .45) * (.62 + .5 * smoothstep(.3, .75, n2.r * .35 + n1.b * .65)); c = mix(c, c * .86, uGSeason.w * (1. - film)); c = mix(c, vec3(.47, .47, .455) * (.8 + .4 * n1.a), uGSeason.w * (1. - uGSnow) * .62 * film); }
    float dust = smoothstep(.30, .78, n2.r * .5 + n1.r * .22 + n3.b * .18 + .16 * smoothstep(.15, .8, d)); c *= mix(1., mix(.85, 1.17, dust), ag.w > .4 && uMatB[G_MAT[a]].z < .5 ? 1. : .35);
    c *= 1. - (.06 + (.06 + .16 * uGSeason.w) * soft) * rim * (.35 + n1.r); c = mix(c, uGMean[6] * mix(1., .6, uGSeason.w) * (.75 + .5 * n1.a), soft * .7 * clamp(.08 / max(across, .001), 0., 1.) * smoothstep(.30, .70, n1.r * .4 + n2.b * .6) * exp(-d / .055));
    if (soft > .5 && a == 10 && d < .5) { float spill = exp(-d / (.05 + .09 * n2.b)) * smoothstep(.30, .62, crumb.g * .8 + .3 * exp(-d / .06)) * clamp(.1 / max(across, .001), 0., 1.); c = mix(c, uGMean[6] * mix(vec3(1.2, 1.06, .88), vec3(.62, .55, .47), uGSeason.w) * (.75 + .5 * crumb.a), .8 * spill * (1. - uGSnow)); }
    if (soft > .5 && over > 0.) { float len = min((.003 + .010 * n1.a) * over, .03) * smoothstep(.2, .8, G_LOOK2[b].x + .3), e = max(across, .012); gSunny = 1. - .28 * clamp((len - d) / e + .5, 0., 1.) * min(1., len / e); }
    if (foot < .15) {
      float q = floor(textureLod(uArchNoise, xz * .0113 + .21, 4.5).r * 9.); bool turn = fract(q * .5) > .25; vec2 sh = fract(vec2(.7549, .5698) * q);
      vec2 w = (turn ? vec2(xz.y, -xz.x) : xz) / 8.192 + sh, wx = (turn ? vec2(dx.y, -dx.x) : dx) / 8.192, wy = (turn ? vec2(dy.y, -dy.x) : dy) / 8.192; vec4 we = textureGrad(uGTex, vec3(w, 4.), wx, wy);
      float place = ag.x * (.55 + .95 * n3.r + .25 * (n2.g - .5)), late = max(place - we.g, 0.), cm = we.r * .06, wd = .0014 + (a == 10 ? .0032 : .0055) * late, aa = foot * .5 + .002, line = clamp((wd + aa - cm) / (2. * aa), 0., 1.) * min(1., wd / aa) * smoothstep(0., .03, late);
      c *= 1. + (we.a - .5) * 1.7 * ag.w; float tar = we.b * ag.y * smoothstep(.42, .55, n3.b * .6 + n2.r * .4); c = mix(c, vec3(.021), tar * .9); r = mix(r, .5, tar);
      float tuft = clamp((wd * 2.5 + .005 - cm) / .006, 0., 1.) * smoothstep(.0, .03, late) * smoothstep(.5, .66, n1.b * .7 + .3 * exp(-d / .5)) * smoothstep(.42, .62, texture2D(uArchNoise, xz * 2.3).b) * (hb ? .35 : 1.) * min(1., .005 / aa);
      c *= 1. - .72 * line * (1. - tar); ao *= 1. - .5 * line; c = mix(c, vec3(.043, .05, .02) * (.6 + .9 * n1.a), tuft * .6);
      if (uMatB[G_MAT[a]].z > .5) { float moss = smoothstep(.45, .2, h) * ag.z * smoothstep(.42, .7, n2.b * .8 + rim * .6 + can.r * .2); c = mix(c, vec3(.042, .056, .019) * (.6 + .9 * n1.a), moss * near); }
    }
  }
  // The turf stands a little proud of the paving, with a dark line where they meet.
  if (ha != hb) { ao *= 1. - (a == 10 || b == 10 ? .04 : .10) * exp(-d * d / .0016) * thin; if (!ha) nw = normalize(nw - vec3(en.x, 0., en.y) * (b == 10 ? .03 : .16) * exp(-d / .035) * thin); }
  gSpec = ha ? .7 : .3;

  if (uGroundOut > .5) { nw = vec3(grass); return false; }
  gGrass = grass; if (grass > 0.) c = grassGround(c, grass, P, V, uGSun);

  vec4 lit = gMask(0, xz);
  // Fallen leaves: thick under their tree, gathered in the gutter, along walls and at the edge of the turf.
  float fall = uGSeason.z + uGSeason.w * (a == 1 || a == 21 ? .06 : .3) + uGSeason.x * .03;
  if (fall > .001 && a != 23) {
    // A lawn under big crowns is a near-closed carpet in autumn; walks are blown clean, however many lie beside them.
    float full = smoothstep(.35, .95, lit.a) * uGSeason.z, am = lit.a * (ha ? (G_ROAD(a) ? .22 : .42) * min(1., .22 / max(lit.a, .22)) : a == 4 || a == 5 || a == 6 ? 1.1 : mix(.5, 1.5, full));
    float pile = G_ROAD(a) && !G_ROAD(b) ? exp(-d * d / .05) * smoothstep(.35, .8, n2.r) * 1.3 : b == 23 ? exp(-d / .3) * (.3 + n2.r) : ha != hb ? exp(-d * d / .02) * .4 * n2.r : 0.;
    am = clamp((am + pile * min(1., lit.a * 4. + .12)) * fall, 0., 1.); if (a == 4) am = max(am, .5 * fall);
    if (am > .003) {
      vec3 old = vec3(.13, .08, .045); float age = uGSeason.w * .85 + uGSeason.x + uGSeason.z * (a == 4 ? .75 : .2);
      vec2 ln; float ls; vec4 q = gLeaves(xz, dx, dy, am, can.a, mix(lit.rgb * lit.rgb, old, age), foot, mix(texture2D(uArchNoise, xz * .19 + .13), vec4(.42), smoothstep(.03, .12, foot)), mix(texture2D(uArchNoise, xz * .047 + .71), vec4(.5), smoothstep(.2, .6, foot)), ln, ls);
      gSunny *= 1. - .8 * ls * (1. - q.a); c = mix(c, q.rgb * mix(1., clamp(gLum(c) / max(gLum(big), .01), .5, 1.6), smoothstep(.006, .022, foot) * near), q.a); nw = normalize(mix(nw, normalize(N + vec3(ln.x, 0., ln.y) * 1.1), q.a)); r = mix(r, ha ? .6 : .82, q.a); ao = mix(ao, ha ? 1. : .86, q.a); gSpec = mix(gSpec, ha ? .7 : .22, q.a); h = mix(h, .8, q.a); gGrass *= 1. - q.a; gFallen = q.a;
    }
  }

  // Rain: porous ground goes dark, paving shines, water stands in the hollows and along the kerb.
  if (uGWet > .002) {
    float w = uGWet, flatness = smoothstep(.985, .998, N.y); c *= mix(1., G_LOOK2[a].w, w); r = mix(r, ha ? .34 : .62, w * .85); gSpec = mix(gSpec, 1., w);
    float low = can.b * .55 + (n2.r - .5) * .55 + (n3.b - .5) * .3 + (.5 - h) * .12 + (G_ROAD(a) && !G_ROAD(b) ? .4 * exp(-d / .35) : 0.) - (ha ? .16 : a == 6 ? .2 : .42);
    // Water stands on paving and trodden earth only: a lawn drinks it and just goes dark. Round every puddle lies a damp border that shines a little.
    float level = low * flatness + (w - 1.) * .35 - (ha ? .10 : 0.) + (n1.g - .5) * .07 + (n1.a - .5) * .05, holds = ha || a == 6 ? 1. : 0.;
    float damp = smoothstep(-.16, .02, level) * holds, pool = smoothstep(.0, .06, level) * flatness * holds; c *= mix(1., .80, damp) * mix(1., .55, pool); r = mix(mix(r, .22, damp * .7), .05, pool); ao = mix(ao, 1., pool); gSpec = mix(gSpec, .85, pool);
    nw = normalize(mix(nw, vec3((n1.a - .5) * .004, 1., (n1.b - .5) * .004), pool));
  }

  // Snow: deep on open ground, thin under evergreens, shovelled off the walks and ploughed off the roads, thrown up in a bank beside them.
  if (uGSnow > .002) {
    float keep = G_LOOK2[a].z, kb = G_LOOK2[b].z; vec4 q0 = texture2D(uArchNoise, xz * .21 + .4);
    // Slope of the drifts (metres apart) and of the crust (centimetres apart), from smooth copies of the noise.
    float fd = 1. - smoothstep(.05, .2, foot), fc = 1. - smoothstep(.008, .03, foot); vec2 g1 = vec2(0.), g2 = vec2(0.);
    if (fd > 0.) { vec2 p = xz * .11 + .4; float l = max(2.6, log2(foot * .11 * 256.)); float o = textureLod(uArchNoise, p, l).r; g1 = (vec2(textureLod(uArchNoise, p + vec2(.033, 0.), l).r, textureLod(uArchNoise, p + vec2(0., .033), l).r) - o) / .3 * fd; }
    if (fc > 0.) { vec2 p = xz * .9; float o = textureLod(uArchNoise, p, 1.2).b; g2 = (vec2(textureLod(uArchNoise, p + vec2(.018, 0.), 1.2).b, textureLod(uArchNoise, p + vec2(0., .018), 1.2).b) - o) / .02 * fc; }
    // Near the eye the banks are real shapes (snow-banks.ts), farther out they are drawn here. Between walk and bank a strip of turf is scraped bare: gap, the same in both.
    float bank = 0., open = 1. - .5 * can.r * can.g, drawn = smoothstep(${BANK_REACH - 25}., ${BANK_REACH - 5}., D), gap = .11 * smoothstep(.52, .75, textureLod(uArchNoise, xz * .061 + .17, 3.5).r);      /* mostly none: the snow lies up to the walk and a little over it */
    if (keep > .5 && kb < .35) bank = exp(-gSq((d - .3) / .26)) * (.45 + .8 * q0.r); else if (keep < .35 && kb > .5) bank = 0.;
    bank *= drawn;
    float depth = uGSnow * open * (keep * (.75 + .5 * n2.r) + bank * .8);
    float cv = keep < .35 ? smoothstep(.02, .055, depth - .05 - .17 * q0.r - h * .05 - n1.r * .06) : smoothstep(.03, .15, depth - h * .09 - n1.r * .04);
    // Where a cleared walk meets the lawn both sides follow one calm line, not the crumbs of the turf: here the snow reaches a little over the rim, there it stops short of it.
    bool lawnSide = keep > .5 && kb < .35 && b != 23, walkSide = keep < .35 && kb > .5 && a != 23;
    if (lawnSide || walkSide) {
      float side = lawnSide ? calm : -calm;
      float wave = textureLod(uArchNoise, xz * .21 + .4, max(4.2, log2(foot * .21 * 256.))).g, lap = ((.02 + .16 * smoothstep(.36, .64, wave)) * (1. - smoothstep(.0, .03, gap)) - gap) * smoothstep(.2, .7, uGSnow), cover = smoothstep(-.05, .05, side + lap + (n1.r - .5) * .05 + (n1.b - .5) * .03);
      cv = lawnSide ? cv * cover : max(cv, cover);
      ao *= 1. - .22 * (1. - cover) * exp(min(side + lap, 0.) / .05);      /* the snow is a hand thick: what lies at its foot is in its shade */
    }
    float dirt = (keep < .35 ? .25 : 0.) + (G_ROAD(b) || G_ROAD(a) ? .3 * exp(-d / .6) : 0.);
    vec3 sn = vec3(.82, .85, .895) * mix(vec3(1.), vec3(.62, .6, .57), dirt * (.4 + .9 * n1.b)); vec2 sl = -(g1 * .085 * (keep > .5 ? 1. : .3) + g2 * .006); if (bank > 0.) sl += en * (keep > .5 ? (d - .3) * 3. : 1.) * bank;
    gSunny = mix(gSunny, 1., cv); if (keep < .35 && kb > .5 && over > 0. && drawn > 0.) gSunny *= 1. - drawn + drawn * smoothstep(.7, 1.1, d / max((.13 + .1 * q0.r) * uGSnow * over, .01));   // the bank's shadow on the shovelled path
    vec2 ps = vec2(0.); float tread = D < 16. ? gPrints(xz, texture2D(uArchNoise, xz * 5.3).r, ps) * smoothstep(.5, .95, cv) : 0.; if (tread > 0. || dot(ps, ps) > 0.) { sl += ps * .42 * cv; sn *= mix(vec3(1.), vec3(.68, .73, .83), tread) * (1. - .12 * tread * n1.b); }
    c = mix(c, sn, cv); nw = normalize(mix(nw, normalize(N + vec3(sl.x, 0., sl.y)), cv)); r = mix(r, .72, cv); ao = mix(ao, 1. - .42 * tread, cv); gSpec = mix(gSpec, .8 - .5 * tread, cv); gGrass *= 1. - cv; gFallen *= 1. - cv;
    if (keep < .35) { float damp = uGSnow * (1. - cv); c *= mix(1., .62, damp); r = mix(r, .5, damp); }                 // salt and meltwater on what was cleared
  }

  if (uGDebug == 1) c = vec3(float((a * 37) % 11) / 11., float((a * 53) % 13) / 13., float((a * 71) % 17) / 17.) * (d < .1 ? 1.8 : 1.) * .5;
  else if (uGDebug == 2) c = big; else if (uGDebug == 3) c = vec3(.18); else if (uGDebug == 4) c = vec3(fract(d * 4.), d / 2.55, 0.);
  gRough = clamp(r, .03, 1.); gAO = ao; return true;
}
`

const SURFACE = /* glsl */`
vec3 gNw;
{ vec3 gC; vec3 gGeo = normalize(vGN); if (!gSurface(vGP, gGeo, gC, gNw)) { gl_FragColor = vec4(gC, gNw.x); return; } diffuseColor.rgb = gC; roughnessFactor = gRough; }
normal = normalize((viewMatrix * vec4(gNw, 0.)).xyz);
`

/** Grains, blades and leaves shade each other when the sun is low. */
const LIGHT_PARS = /* glsl */`
void RE_Direct_Ground(const in IncidentLight directLight, const in vec3 gp, const in vec3 gn, const in vec3 gv, const in vec3 gc, const in PhysicalMaterial material, inout ReflectedLight reflectedLight) {
  IncidentLight l = directLight; l.color *= gSunny * clamp(dot(gn, l.direction) + 2. * gAO * gAO - .6, 0., 1.);
  if (gGrass > .001) {   // a stand of blades, not a flat sheet: see plants/grass-ground.ts
    reflectedLight.directDiffuse += directLight.color * gSunny * gGrass * RECIPROCAL_PI * grassDirect(material.diffuseColor, normalize(vGN), normalize(cameraPosition - vGP), uGSun); l.color *= 1. - gGrass;
  }
  RE_Direct_Physical(l, gp, gn, gv, gc, material, reflectedLight);
}
#undef RE_Direct
#define RE_Direct RE_Direct_Ground
#define faAmbient(P, N) faAmbientGround(P, N)
`

export function createGroundMaterial(ctx: Ctx, set: MaterialSet, pages: GroundPages, tex: THREE.Texture, uv: boolean, survey: Record<string, number[]> | null): THREE.MeshStandardMaterial {
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1, metalness: 0 }), g = ctx.globals
  m.name = 'ground'
  const mode = ['', 'class', 'albedo', 'grey', 'edge', '', '', 'flat', '', 'bench'].indexOf(ctx.flags.get('ground') ?? '')
  const own = { uGSeason: g.uSeason, uGSnow: g.uSnow, uGWet: g.uWet, uGLeaf: g.uLeaf, uGTime: g.uTime, uGSun: g.uSunDir, uGDebug: { value: Math.max(0, mode) }, uGTex: { value: tex }, uGMean: { value: LOOK.map(l => new THREE.Vector3(...l.mean)) }, uGSurvey: { value: LOOK.map((l, i) => new THREE.Vector3(...((survey?.[i] as [number, number, number]) ?? l.mean))) } }
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, set.uniforms, pages.uniforms, grassGroundUniforms, printUniforms, own)
    s.vertexShader = s.vertexShader.replace('void main() {', `varying vec3 vGP; varying vec2 vGUv; varying vec3 vGN;\nvoid main() {`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>\nvGP = (modelMatrix * vec4(position, 1.)).xyz; vGN = normalize(mat3(modelMatrix) * normal); vGUv = ${uv ? 'uv' : 'vec2(vGP.x, -vGP.z)'};`)
    s.fragmentShader = s.fragmentShader.replace('void main() {', `${uv ? '#define GROUND_UV' : ''}\n${MATERIAL_GLSL}\n${PAGES_GLSL}\n${GRASS_GROUND_GLSL}\n${PRINTS_GLSL}\n${PARS}\n${LIGHT_PARS}\nvoid main() {`)
      .replace('#include <normal_fragment_maps>', `${SURFACE}\n#include <normal_fragment_maps>`)
      .replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\nfaPale = gFallen;\nmaterial.specularColor *= gSpec; material.specularColorBlended *= gSpec; material.specularF90 *= gSpec;')
      .replace('#include <aomap_fragment>', '#include <aomap_fragment>\nreflectedLight.indirectDiffuse *= gAO * (1. + gGrass * (grassAmbient(vec3(1.), normalize(vGN), normalize(cameraPosition - vGP)).x - 1.)); reflectedLight.indirectSpecular *= gAO;')
  }
  m.customProgramCacheKey = () => 'ground' + +uv
  m.userData.debug = own.uGDebug
  return ctx.shade(m, { snow: 0, wet: 0, pale: true })
}
