// One material for the whole valley town. Windows, boards, shingles and doors are drawn in the shader, each filtered over the size of a pixel,
// so nothing sparkles from the hill and there is still something to see from across the street.
import * as THREE from 'three'
import type { Ctx } from '../../core/types'

const VERT_HEAD = /* glsl */`
attribute vec4 aWal, aTag, aCol; varying vec4 vWal; flat varying vec4 vTag; varying vec4 vCol4;
`
const FRAG_HEAD = /* glsl */`
varying vec4 vWal; flat varying vec4 vTag; varying vec4 vCol4;
vec3 twGlow; float twRough, twLum; vec3 twTilt;   // glow in cd/m2, twLum = usual brightness of a lit room here
float twH(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float twN(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(twH(i), twH(i + vec2(1, 0)), f.x), mix(twH(i + vec2(0, 1)), twH(i + vec2(1, 1)), f.x), f.y); }
// Share of a pixel of width w centred on x that lies within r of zero.
float twIn(float x, float r, float w) { return clamp((min(x + w * .5, r) - max(x - w * .5, -r)) / w, 0., 1.); }
// Thin lines every p metres: share of the pixel they cover, going to the plain mean when they get too fine to see.
float twLine(float x, float p, float t, float w) { float d = abs(fract(x / p + .5) - .5) * p; return mix(clamp((t * .5 - d) / w + .5, 0., 1.), t / p, smoothstep(.25, .6, w / p)); }

void twWindow(inout vec3 col, vec3 trim, vec2 d, vec2 r, vec2 px, float id, float lit, float bars, float keep) {
  float fr = twIn(d.x, r.x + .1, px.x) * twIn(d.y, r.y + .1, px.y) * keep, gl = twIn(d.x, r.x, px.x) * twIn(d.y, r.y, px.y) * keep;
  float mid = bars > 0. ? twIn(d.y, .035, px.y) * twIn(d.x, r.x, px.x) + (bars > 1. ? twIn(d.x, .03, px.x) * twIn(d.y, r.y, px.y) : 0.) : 0.; gl *= 1. - clamp(mid, 0., 1.) * .9;
  float k = twH(vec2(id, 3.7)), blind = step(.45, k) * smoothstep(-.02, .02, d.y / r.y * .5 + .5 - (1. - (k - .45) * 1.5));
  vec3 inside = mix(vec3(.022, .024, .028), vec3(.36, .345, .315), blind * .8); inside = mix(inside, vec3(.17, .15, .13), step(.93, k));
  col = mix(col, trim, clamp(fr - gl, 0., 1.)); col = mix(col, inside, gl);
  twRough = mix(twRough, .09, gl); twTilt += gl * (vec3(twH(vec2(id, 1.3)), twH(vec2(id, 5.1)), twH(vec2(id, 9.9))) - .5) * .028;
  float on = step(twH(vec2(id, 7.1)), lit), warm = twH(vec2(id, 2.2)); vec3 c = mix(vec3(1., .66, .34), vec3(1., .84, .62), warm); if (warm > .93) c = vec3(.72, .85, 1.);
  twGlow += gl * on * c * twLum * mix(.35, 1.9, pow(twH(vec2(id, 8.8)), 2.)) * (blind > .5 ? .5 : 1.) * (.75 + .25 * smoothstep(-r.y, r.y, d.y));
}
void twWall(inout vec3 col, float skin, float mode, float sto, bool step_, float seed, float litShare) {
  float s = vWal.x, h = vWal.y, L = vWal.z, H = max(vWal.w, .5); vec2 px = max(vec2(fwidth(s), fwidth(h)), vec2(1e-4)); vec3 base = col; float fine = 1. - smoothstep(.02, .09, px.y);
  vec3 trim = mix(vec3(.72, .7, .66), vec3(.09, .08, .07), step(.86, twH(vec2(seed, 41.))));
  if (skin < .5) { col *= 1. - .3 * twLine(h, .115, .016, px.y) - .0; col *= .94 + .1 * twN(vec2(s * .7, h * 5.) + seed); }
  else if (skin < 1.5) { float m = twLine(h, .0677, .01, px.y); col = mix(col, vec3(.42, .39, .35), m * .5); col *= .82 + .36 * mix(.5, twH(floor(vec2(s / .2032 + mod(floor(h / .0677), 2.) * .5, h / .0677))), fine) ; col *= .9 + .2 * twN(vec2(s, h) * .6 + seed); }
  else if (skin < 2.5) { col *= .92 + .14 * twN(vec2(s * .5, h * .35) + seed); col *= 1. - .25 * twLine(s, 3.6, .02, px.x) * step(9., H); }
  else if (skin < 3.5) { col *= 1. - .22 * twLine(s, .3, .04, px.x); col *= .92 + .12 * twN(vec2(s * .4, h * .2) + seed); }
  else if (skin < 4.5) { col *= 1. - .35 * twLine(s, .2, .018, px.x); col *= .75 + .4 * twN(vec2(s * 4., h * .3) + seed); }
  else if (skin > 5.5) { col = mix(vec3(.3, .34, .33), vec3(.7), max(twLine(s, .9, .06, px.x), twLine(h, 1.2, .05, px.y))); twRough = .2; }
  float foot = 0.;
  if (!step_ && skin < 5.5) {
    foot = clamp((.38 - h) / px.y + .5, 0., 1.); if (mode > 7.5 && mode < 8.5) foot *= .5;
    col = mix(col, vec3(.24, .235, .22), foot * .85);
    if (skin < .5) { float e = min(s, L - s); col = mix(col, trim, clamp((.12 - e) / px.x + .5, 0., 1.) * (1. - smoothstep(.1, .5, px.x)) * (1. - foot)); }
    col *= mix(.72, 1., smoothstep(0., 1.6, h));
  }
  col = mix(col, trim, (1. - smoothstep(.12, .5, px.y)) * clamp((.17 - abs(h - H + .1)) / px.y + .5, 0., 1.) * step(skin, .5) * .85);
  col *= mix(1., .62, smoothstep(H - .75, H - .1, h) * step(h, H + .05));              // under the eaves
  if (mode < .5 || step_) return;
  twLum = mode > 2.5 && mode < 4.5 ? 70. : mode > 1.5 && mode < 2.5 ? 30. : mode > 4.5 && mode < 5.5 ? 60. : 24.;
  float nf, fh, nb, bw, rx, ry, cy, keep = 1., bars = 1.; vec2 far; float lit = litShare;
  if (mode > 8.5) { rx = max(.25, min(.44, L * .5 - .3)); ry = max(.3, min(.62, H * .5 - .12)); twWindow(col, trim, vec2(s - L * .5, h - H * .5), vec2(rx, ry), px, seed + 77., lit, 1., 1.); return; }
  if (mode > 5.5 && mode < 6.5) {                                                      // garage: doors on one side
    if (mod(floor(seed / 37.), 4.) > 1.5 || L < 2.9) return; nb = max(1., floor(L / 3.1)); bw = L / nb; float x = s - (floor(clamp(s / bw, 0., nb - .01)) + .5) * bw;
    float d = twIn(x, min(1.25, bw * .42), px.x) * twIn(h - 1.05, 1.05, px.y); vec3 c = vec3(.62, .6, .56) * (1. - .3 * twLine(h, .52, .03, px.y)); col = mix(col, c, d); return;
  }
  if (L < 1.7 || H < 1.9) return;
  if (mode < 1.5) { nf = max(1., floor(H / 2.75 + .35)); fh = H / nf; nb = max(1., floor(L / 2.75 + .25)); bw = L / nb; rx = .46; ry = min(.72, fh * .5 - .55); cy = fh * .5 + .22; bars = 1.; }
  else if (mode < 2.5) { nf = max(1., floor(H / 2.95 + .4)); fh = H / nf; nb = max(1., floor(L / 3.5 + .4)); bw = L / nb; rx = min(.82, bw * .36); ry = .74; cy = fh * .5 + .12; bars = 2.; }
  else if (mode < 3.5) { nf = max(1., floor(H / 3.7 + .4)); fh = H / nf; nb = max(1., floor(L / 1.55)); bw = L / nb; rx = bw * .5 - .06; ry = .82; cy = fh * .5 + .2; bars = 0.; if (twH(vec2(floor(s / 6.2), seed)) < .12) keep = 0.; }
  else if (mode < 4.5) { nf = max(1., floor((H - 3.6) / 3.3 + 1.45)); fh = nf > 1. ? (H - 3.6) / (nf - 1.) : H; nb = max(1., floor(L / 2.6)); bw = L / nb; rx = .52; ry = .85; cy = fh * .5 + .05; bars = 1.;
    if (h < min(3.6, H)) { nb = max(1., floor(L / 3.8)); bw = L / nb; float x = s - (floor(clamp(s / bw, 0., nb - .01)) + .5) * bw; twWindow(col, vec3(.06), vec2(x, h - 1.62), vec2(bw * .5 - .28, 1.18), px, seed + floor(s / bw) * 3.1, min(1., litShare * 1.7), 0., 1.); col = mix(col, vec3(.12 + .3 * twH(vec2(seed, 5.)), .1 + .2 * twH(vec2(seed, 6.)), .1 + .2 * twH(vec2(seed, 7.))), twIn(h - 3.15, .26, px.y) * .8); return; }
    h -= 3.6; }
  else if (mode < 5.5) { nf = 1.; fh = H; nb = max(1., floor(L / 5.2)); bw = L / nb; rx = .95; ry = .42; cy = min(H - 1.1, 4.2); bars = 0.;
    float n2 = max(1., floor(L / 8.)), w2 = L / n2, i2 = floor(clamp(s / w2, 0., n2 - .01)), x = s - (i2 + .5) * w2; if (twH(vec2(i2, seed + 3.)) < .4) { float d = twIn(x, 1.7, px.x) * twIn(h - 1.8, 1.8, px.y); col = mix(col, vec3(.45, .45, .44) * (1. - .2 * twLine(h, .5, .03, px.y)), d); } }
  else if (mode < 7.5) { nf = 1.; fh = H; nb = max(1., floor(L / 3.5)); bw = L / nb; rx = .5; ry = min(1.7, H * .5 - .8); cy = H * .5 + .25; bars = 2.; }
  else { nf = 1.; fh = H; nb = max(1., floor(L / 3.1)); bw = L / nb; rx = .5; ry = .5; cy = 1.65; bars = 0.; }
  float i = floor(clamp(s / bw, 0., nb - .01)), f = floor(clamp(h / fh, 0., nf - .01)), id = seed + i * 7.31 + f * 31.7; vec2 d = vec2(s - (i + .5) * bw, h - f * fh - cy); if (h < 0.) return;
  if (mode < 1.5) { float q = twH(vec2(id, 11.)); keep = step(q, .84); d.x += (twH(vec2(id, 12.)) - .5) * .5 * (1. - step(nb, 1.5)); if (q < .1) rx = .85; if (f < .5 && i < .5 && twH(vec2(seed, 19.)) < .3) { d.y = h - 1.06; ry = 1.04; rx = .45; bars = 0.; lit *= .4; } }   // sometimes a door
  vec3 c0 = col; float r0 = twRough; vec3 g0 = twGlow, t0 = twTilt; if (h < H - .1) twWindow(col, trim, d, vec2(rx, ry), px, id, lit, bars * step(px.y, .5), keep);
  if (mode < 2.5 && L > 7.5 && h > H + .1) twWindow(col, trim, vec2(s - L * .5, h - H - .95), vec2(.4, .5), px, id + 5., lit * .5, 1., step(.3, twH(vec2(seed, 23.))));
  // too small to see one by one: their mean by day, a few brighter specks by night
  float m = smoothstep(.45, 1.1, max(px.x / bw, px.y / fh));
  if (m > 0.) {
    float a = clamp(4. * rx * ry / (bw * fh), 0., .8) * (mode < 1.5 ? .84 : 1.) * step(h, H); vec3 mean = mix(c0, mix(trim, vec3(.09, .088, .083), .8), a); col = mix(col, mean, m); twRough = mix(twRough, mix(r0, .45, a), m); twTilt = mix(twTilt, t0, m);
    float k = exp2(ceil(log2(max(px.x / bw, 1.)))), kv = exp2(ceil(log2(max(px.y / fh, 1.)))), n = k * kv, q = clamp(lit * n * .8, .12, 1.); vec2 cell = floor(vec2(s / (bw * k), h / (fh * kv))); float r = twH(cell + seed * 1.37);
    twGlow = mix(twGlow, g0 + a * lit * mix(vec3(1., .66, .36), vec3(1., .82, .6), twH(cell.yx + seed)) * twLum * step(r, q) / q, m);
  }
}
void twSurface(inout vec3 col) {
  twGlow = vec3(0.); twRough = .9; twTilt = vec3(0.); float kind = vTag.x, seed = vTag.y; col = pow(vCol4.rgb, vec3(2.2)); vec2 q = vWal.xy; float px = max(max(fwidth(q.x), fwidth(q.y)), 1e-4);
  if (kind < .5) {                                                                      // slopes: courses, single shingles, moss and wear in long streaks
    float near = 1. - smoothstep(.05, .22, px); vec2 c = vec2(q.x / .3 + mod(floor(q.y / .143), 2.) * .5, q.y / .143); col *= 1. + near * (twH(floor(c) + seed) - .5) * .34; col *= 1. - .28 * twLine(q.y, .143, .014, px);
    col *= .86 + .3 * twN(vec2(q.x * 1.3, q.y * .35) + seed * 3.1); col *= .9 + .2 * twN(q * .16 + seed); twRough = .93;
  } else if (kind < 1.5) {                                                              // flat roofs: seams, ponding, patches
    col *= .8 + .32 * twN(q * .22 + seed) + .1 * twN(q * 1.1); col *= 1. - .18 * twLine(q.x, 3., .05, px); col = mix(col, col * .7, smoothstep(.62, .8, twN(q * .09 + seed * 1.7))); twRough = .82;
  } else if (kind < 2.5) { col *= .9; }
  else if (kind < 3.5) { col *= .8 + .4 * twN(q * 9.); }
  else if (kind < 4.5) { col *= .85 + .2 * twLine(vWal.y, .12, .05, max(fwidth(vWal.y), 1e-4)); twRough = .5; }
  else { float sto = mod(vTag.w, 64.); twWall(col, kind - 16., vTag.z, sto, vTag.w > 63.5, seed, vCol4.a * 2.55 * smoothstep(.12, .75, uNight)); }
}
`
export function townMaterial(ctx: Ctx): THREE.MeshStandardMaterial {
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1, metalness: 0 }); m.name = 'town'
  m.onBeforeCompile = s => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + VERT_HEAD).replace('#include <begin_vertex>', '#include <begin_vertex>\nvWal = aWal * vec4(.01); vTag = aTag; vCol4 = aCol;')
    s.fragmentShader = s.fragmentShader.replace('void main() {', 'uniform float uNight;\n' + FRAG_HEAD + '\nvoid main() {')
      .replace('#include <color_fragment>', '#include <color_fragment>\ntwSurface(diffuseColor.rgb);')
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = twRough;')
      .replace('#include <normal_fragment_maps>', 'normal = normalize(normal + twTilt);\n#include <normal_fragment_maps>')
      .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += twGlow;\n#include <emissivemap_fragment>')
  }
  m.customProgramCacheKey = () => 'town1'
  return ctx.shade(m, { snow: 1, visibility: 0 })
}
