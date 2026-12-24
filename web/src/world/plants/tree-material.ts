// Tree kit: models, leaf, bark, twig and impostor materials for every species. Owner: treemodels. How to use it: docs/notes/treemodels.md
// Season, wind, sun and snow come from ctx.globals. All materials go through ctx.shade().
import { SEE } from './see'
import { stagedArray } from '../../core/uploads'
import * as THREE from 'three'
import type { Ctx } from '../../core/types'

export type Part = 'bark' | 'twigs' | 'leaves'
export interface Variant { file: string; form: string; h: number; r: number; base: number; dbh: number; tris: number[][]; impostor: number }
export interface Species {
  name: string; latin: string; kind: 'broadleaf' | 'conifer' | 'shrub'; evergreen: boolean; leaf: string; bark: string; variants: Variant[]
  /** Linear reflectance. fall = [sunlit colour A, sunlit colour B, inner leaves]; turn = [progress on 24 October, spread, leaf cover then, browning then] */
  palette: { summer: number[]; spring: number[]; fall: number[][]; brown: number[]; turn: number[]; lum: number; twig: number[]; limb: number[]; tile: number; gloss: number; bloom?: { amount: number } }
}
type Tex = { value: THREE.Texture | null }

// ------------------------------------------------------------------------------------------------ shared GLSL
const VERT = /* glsl */`
attribute vec4 tkCol; attribute vec2 tkUv; attribute vec4 aTree; attribute vec4 aFall;
uniform float tkTime, tkLeaf; uniform vec3 tkWind; uniform vec4 tkSeason;
varying vec2 vTkUv; varying vec4 vTkCol, vTk, vTkFall;
vec3 tkCamera() { return -(viewMatrix[3].xyz * mat3(viewMatrix)); }
bool tkOrtho() { return projectionMatrix[3][3] == 1.; }
#ifdef USE_INSTANCING
  mat3 tkM() { return mat3(instanceMatrix); }
  vec3 tkO() { return instanceMatrix[3].xyz; }
#else
  mat3 tkM() { return mat3(modelMatrix); }
  vec3 tkO() { return modelMatrix[3].xyz; }
#endif
vec3 tkLocal(vec3 w) { mat3 m = tkM(); return (w * m) / vec3(dot(m[0], m[0]), dot(m[1], m[1]), dot(m[2], m[2])); }
/** Wind: the trunk leans and sways, limbs swing on their own beat, leaves flutter. Metres, world axes. flut 0 stalk .. 1 tip */
vec3 tkSway(vec3 p, vec4 c, float seed, float flut) {
  float s = length(tkWind.xz); if (s < .001) return vec3(0.);
  vec2 d = tkWind.xz / s; vec2 o = tkO().xz; float t = tkTime, q = dot(o, d) * .055 - t * .9;
  float gust = .55 + .28 * sin(q) + .17 * sin(q * 2.3 + seed * 6.3); float y = max(p.y, 0.), h = y * y * .00042 * s;
  float lean = h * (gust + .35 * sin(t * (1.15 + .3 * seed) + seed * 40.)); float side = h * .35 * sin(t * (.93 + .2 * seed) + seed * 70.);
  float ph = c.z * 37. + seed * 11., a = c.w * s * .16; float sw = a * (gust * .8 + .5 * sin(t * (1.7 + c.z * .9) + ph)), bob = a * .55 * sin(t * (2.1 + c.z) + ph * 1.7);
  vec3 w = vec3(d.x, 0., d.y) * (lean + sw) + vec3(-d.y, 0., d.x) * (side + a * .4 * sin(t * 1.35 + ph)) + vec3(0., bob - lean * .12, 0.);
  if (flut > 0.) { float r = c.y * 61. + seed * 9.; float f = flut * s * (.010 + .016 * gust); w += f * vec3(sin(t * (6.1 + 3. * c.y) + r), sin(t * (7.3 + 2. * c.y) + r * 1.7), cos(t * (5.2 + 3. * c.y) + r * 2.3)); }
  return w;
}
void tkPass() { vTkUv = tkUv; vTkCol = tkCol; vTk = aTree; vTkFall = aFall; }
`
const FRAG = /* glsl */`
varying vec2 vTkUv; varying vec4 vTkCol, vTk, vTkFall;
uniform float tkMS, tkTime, tkLeaf, tkFrame; uniform vec4 tkSeason;
float tkNoise() { return fract(52.9829189 * fract(dot(gl_FragCoord.xy + 5.588238 * tkFrame, vec2(.06711056, .00583715)))); }
/** Hand-over between levels of detail: +f draws a share f of the pixels, -(1-f) exactly the others. */
// Only marks the pixel; it goes at the very end, because the shared shading measures from pixel to pixel too.
float tkDrop = 0.;
void tkFade(float z) { if (z > .999 || z == 0.) return; float n = tkNoise(); if (z > 0. ? n >= z : n < 1. + z) tkDrop = 1.; }
float tkHash(float x) { return fract(sin(x * 127.1 + 11.7) * 43758.5453); }
/** Cutout with even edges: coverage samples when the target has them, a plain cut otherwise. */
void tkCut(inout float a) { if (tkMS > 0.) { a = clamp((a - .5) / max(fwidth(a), 1e-4) + .5, 0., 1.); if (a < .02) discard; } else { if (a < .5) discard; a = 1.; } }
`
// Which leaves hang, and what colour they have. x cover, y growth, z colour phase (0 summer, 1 late October, 2 winter), w spring
const LEAFLIFE = /* glsl */`
vec4 tkStateOf(vec4 tree, vec4 tkTurn, float tkEver) {
  float sp = tkSeason.x, au = tkSeason.z, wi = tkSeason.w, fresh = smoothstep(0., .04, sp), ph = (au + 2. * wi) * (1. - fresh);
  if (tkEver > .5) return vec4(1., 1., au + wi, sp);
  float c = ph <= 0. ? 1. : ph <= 1. ? mix(1., tkTurn.z, ph) : tkTurn.z * smoothstep(0., .86, tkLeaf);
  c = clamp(c - tree.y * .30 * min(ph, 1.) * step(ph, 1.99) * (1.05 - .6 * tkTurn.z), 0., 1.); c = tree.w < 0. ? c * (1. + tree.w) : mix(c, max(c, .82), tree.w * step(.001, ph));
  float g = mix(1., clamp(tkLeaf * 1.12, 0., .84), fresh * (1. - tkSeason.y)); if (fresh > 0. && tkLeaf < .02) c = 0.;
  return vec4(c, g, ph, sp);
}
float tkTri(float x) { return abs(fract(x * .5) * 2. - 1.); }
/** c: the green leaf now. L: light and dark of the blade around 1. v: random per leaf. ex: sky seen. limb, rnd: random per limb and spray. */
vec3 tkAutumn(vec3 c, float L, float v, float ex, float limb, float rnd, vec4 tree, vec4 fall, vec4 st, vec4 T, vec3 F0, vec3 F1, vec3 F2, vec3 brown, float ever, out float turn) {
  turn = 0.; if (st.z <= 0.) return c; float h = tkHash(tree.x);
  float p = (st.z <= 1. ? T.x * st.z : mix(T.x, 1.5, st.z - 1.)) + tree.y * .22 + ((ex - .55) * .45 + (v - .5) * .55 + (limb - .5) * .22 + (h - .5) * .18) * T.y;
  turn = smoothstep(.22, .72, p); if (ever > .5) turn *= max(0., 1. - ex * 1.3) * .75;
  float hh = clamp(smoothstep(.15, .85, h * .75 + (limb - .5) * .5 + .125) + (v - .5) * .35, 0., 1.); vec3 outer = mix(F0, F1, hh), peak = mix(F2, outer, smoothstep(.12, .62, ex + (v - .5) * .5));
  if (fall.x + fall.y + fall.z > .001) { vec3 avg = mix(F2, mix(F0, F1, .5), .68); peak = mix(peak, fall.rgb * clamp(peak / avg, .62, 1.5), fall.a); }
  peak *= .82 + .36 * tkHash(floor(v * 97.) + rnd * 53.); vec3 mid = mix(peak, vec3(.36, .31, .045), .65);
  vec3 a = turn < .5 ? mix(c, mid * mix(1., L, .7), turn * 2.) : mix(mid, peak, turn * 2. - 1.) * mix(1., L, .6);
  float br = clamp(T.w * min(st.z, 1.) + max(st.z - 1., 0.) * .9 + (v - .6) * .5 * step(.001, T.w), 0., 1.) * turn; return mix(a, brown * L * (.8 + .4 * v), br);
}
vec3 tkGreen(vec3 c, vec3 spring, float L, float v, float ex, float seed, float fresh) {
  float h = tkHash(seed); c *= (1. + (h - .5) * vec3(.34, .22, .20) + (v - .5) * vec3(.34, .20, .16)) * mix(1.12, .92, ex); return mix(c, spring * L * (.85 + .3 * v), fresh * .85);
}
`
const LEAFMODEL = /* glsl */`
uniform vec4 tkTurn; uniform vec3 tkF0, tkF1, tkF2, tkBrown, tkSpring, tkSummer; uniform float tkLum, tkEver;
vec4 tkState(vec4 tree) { return tkStateOf(tree, tkTurn, tkEver); }
vec3 tkColour(vec3 tex, float lr, float ex, vec4 col, vec4 tree, vec4 fall, vec4 st, out float turn) {
  float L = dot(tex, vec3(.3, .59, .11)) / tkLum, v = tkTri(lr + col.y * 2.7);
  return tkAutumn(tkGreen(tex * tkSummer, tkSpring, L, v, ex, tree.x, st.w), L, v, ex, col.z, col.y, tree, fall, st, tkTurn, tkF0, tkF1, tkF2, tkBrown, tkEver, turn);
}
`
const LEAF_PARS = /* glsl */`
// Changes from pixel to pixel are measured before the first discard: with a neighbour gone they are undefined, and on OpenGL trees in a hand-over lost their leaves.
vec2 tkDx, tkDy; vec3 tkPx, tkPy;
#define TK_MEASURE tkDx = dFdx(vTkUv); tkDy = dFdy(vTkUv); tkPx = dFdx(-vViewPosition); tkPy = dFdy(-vViewPosition);
uniform sampler2D tkA, tkB; uniform float tkSize, tkLess, tkGloss, tkSoft; vec3 tkTrans; float tkAo; vec3 tkMap;
void tkSample(out vec4 a, out vec4 b, out float lr, vec4 st) {
  vec2 cell = floor(vTkUv * 2.) * .5, q = (vTkUv - cell) * 2., dx = tkDx / st.y, dy = tkDy / st.y; q /= st.y; if (max(q.x, q.y) > 1.) discard;
  vec2 u = cell + q * .5; a = textureGrad(tkA, u, dx, dy); b = textureGrad(tkB, u, dx, dy); float lod = .5 * log2(max(dot(dx, dx), dot(dy, dy)) * tkSize * tkSize + 1e-9);
  float cr = vTkCol.y; if (tkSize < 600.) { float p = textureLod(tkB, u, max(lod, 4.) - tkLess).z; cr = fract(cr + clamp((p - .5) * 5., -1., 1.) * .42 + 1.); }
  lr = mix(tkTri(b.z + vTkCol.y * 2.), cr, smoothstep(1.2, 3.2, lod)); float k = mix(lr, 1. - clamp(vTkCol.x, 0., 1.), .22); if (k > st.x * 1.02) discard;
}
`
const LIGHT = /* glsl */`
void RE_Direct_Leaf(const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight) {
  RE_Direct_Physical(directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight);
  float d = dot(geometryNormal, directLight.direction), w = tkSoft; float f = max(d, 0.), fw = max((d + w) / (1. + w), 0.) , bw = max((-d + w) / (1. + w), 0.);
  reflectedLight.directDiffuse += directLight.color * RECIPROCAL_PI * (material.diffuseColor * (fw - f) + tkTrans * bw);
}
#undef RE_Direct
#define RE_Direct RE_Direct_Leaf
`

// ------------------------------------------------------------------------------------------------ impostors: 8 x 8 views over the upper half sphere, three nearest blended, each shifted by its depth
const IMP_VERT = /* glsl */`
attribute vec4 aPos, aSize, aTree, aFall; uniform highp sampler2D tkPal; uniform float tkGrid;
varying vec4 vI01; varying vec2 vI2; flat varying vec4 vS01, vF01; flat varying vec2 vS2, vF2, vRot; flat varying vec3 vW; flat varying vec4 vTk, vTkFall, vBox, vMid; flat varying float vRow; varying vec3 vToEye;
vec3 tkOct(vec2 g) { vec2 q = g / (tkGrid - 1.) * 2. - 1.; vec2 a = vec2(q.x + q.y, q.y - q.x) * .5; return normalize(vec3(a.x, 1. - abs(a.x) - abs(a.y), a.y)); }
void tkBasis(vec3 d, out vec3 r, out vec3 u) { r = vec3(d.z, 0., -d.x); r = dot(r, r) > 1e-7 ? normalize(r) : vec3(1., 0., 0.); u = cross(d, r); }
void tkFrame(vec2 g, vec3 q, vec3 e, float R, out vec2 uv, out vec2 shift) { vec3 d = tkOct(g), r, u; tkBasis(d, r, u); float k = min(dot(e, d), -.15); vec3 hit = q - e * (dot(q, d) / k); uv = vec2(dot(hit, r), dot(hit, u)) / (2. * R) + .5; shift = vec2(dot(e, r), dot(e, u)) / k; }
vec3 tkImpostor(vec2 corner) {
  ivec2 ro = ivec2(0, int(aSize.z + .5)); vec4 b = texelFetch(tkPal, ro, 0), al = texelFetch(tkPal, ro + ivec2(9, 0), 0); float R = b.y, c = cos(aPos.w), s = sin(aPos.w); vec3 sc = aSize.xyx * al.yzy, mid = aPos.xyz + vec3(0., b.x * sc.y, 0.); bool ort = projectionMatrix[3][3] == 1.;
  vec3 cam = -(viewMatrix[3].xyz * mat3(viewMatrix)), w = ort ? vec3(viewMatrix[0][2], viewMatrix[1][2], viewMatrix[2][2]) * 1e4 : cam - mid; vec3 o = vec3(c * w.x - s * w.z, w.y, s * w.x + c * w.z) / sc; vec3 d = normalize(o), r, u; tkBasis(d, r, u);
  vec3 q = (r * corner.x + u * corner.y) * R; vec3 e = ort ? -d : normalize(q - o); vec3 h = d; h.y = max(h.y, 0.); h = normalize(h); h /= abs(h.x) + abs(h.y) + abs(h.z); vec2 g = (vec2(h.x - h.z, h.x + h.z) * .5 + .5) * (tkGrid - 1.); vec2 f0 = min(floor(g), tkGrid - 2.), f = g - f0;
  vec2 f1 = f0 + (f.x > f.y ? vec2(1., 0.) : vec2(0., 1.)), f2 = f0 + 1.; vW = vec3(1. - max(f.x, f.y), 0., min(f.x, f.y)); vW.y = 1. - vW.x - vW.z; vF01 = vec4(f0, f1); vF2 = f2;
  vec2 t0, t1, t2, s0, s1, s2; tkFrame(f0, q, e, R, t0, s0); tkFrame(f1, q, e, R, t1, s1); tkFrame(f2, q, e, R, t2, s2); vI01 = vec4(t0, t1); vI2 = t2; vS01 = vec4(s0, s1); vS2 = s2; vRot = vec2(c, s); vBox = vec4(al.x, R, sc.xy); vRow = aSize.z; vTk = aTree; vTkFall = aFall; vMid = vec4(mid, b.w * sc.x);
  vec3 p = q * sc; p = vec3(c * p.x + s * p.z, p.y, -s * p.x + c * p.z); vToEye = ort ? normalize(w) : normalize(cam - (mid + p)); if (vTk.z == 0.) return vec3(0.); return mid + p;
}
`
const IMP_FRAG = /* glsl */`
uniform highp sampler2D tkPal; uniform lowp sampler2DArray tkIA, tkIB, tkIC; uniform float tkGrid, tkMS, tkTime, tkLeaf, tkFrameNo; uniform vec4 tkSeason;
varying vec4 vI01; varying vec2 vI2; flat varying vec4 vS01, vF01; flat varying vec2 vS2, vF2, vRot; flat varying vec3 vW; flat varying vec4 vTk, vTkFall, vBox, vMid; flat varying float vRow; varying vec3 vToEye;
vec3 tkWorld, tkTrans; float tkAo, tkSoft;
float tkNoise() { return fract(52.9829189 * fract(dot(gl_FragCoord.xy + 5.588238 * tkFrameNo, vec2(.06711056, .00583715)))); }
float tkDrop = 0.;
void tkFade(float z) { if (z > .999) return; float n = tkNoise(); if (z > 0. ? n >= z : n < 1. + z) tkDrop = 1.; }
float tkHash(float x) { return fract(sin(x * 127.1 + 11.7) * 43758.5453); }
vec4 tkRow(int i) { return texelFetch(tkPal, ivec2(i, int(vRow + .5)), 0); }
vec3 tkOct(vec2 g) { vec2 q = g / (tkGrid - 1.) * 2. - 1.; vec2 a = vec2(q.x + q.y, q.y - q.x) * .5; return normalize(vec3(a.x, 1. - abs(a.x) - abs(a.y), a.y)); }
struct TkImp { vec4 a, c; vec3 n, nc; float h, limb; };
void tkView(inout TkImp o, vec2 g, vec2 uv, vec2 sh, float w) {
  if (w < .004) return; vec2 m = clamp(uv, .004, .996); float z = texture(tkIB, vec3((g + m) / tkGrid, vBox.x)).z - .5; uv += sh * z; if (min(uv.x, uv.y) < .004 || max(uv.x, uv.y) > .996) return; vec3 t = vec3((g + uv) / tkGrid, vBox.x);
  vec4 a = texture(tkIA, t), b = texture(tkIB, t), c = texture(tkIC, vec3((g + m) / tkGrid, vBox.x)); vec3 d = tkOct(g), r = vec3(d.z, 0., -d.x); r = dot(r, r) > 1e-7 ? normalize(r) : vec3(1., 0., 0.); vec3 u = cross(d, r); vec2 n = b.xy * 2. - 1., k = c.xy * 2. - 1.; float wa = w * a.a + 1e-4 * w, wc = w * c.a + 1e-4 * w;
  o.a += vec4(a.rgb * wa, w * a.a); o.n += (r * n.x + u * n.y + d * sqrt(max(1. - dot(n, n), .04))) * wa; o.h += (b.z - .5) * wa; o.limb += b.w * wa; o.c += vec4(0., 0., c.b * wc, w * c.a); o.nc += (r * k.x + u * k.y + d * sqrt(max(1. - dot(k, k), .04))) * wc;
}
TkImp tkSee() {
  TkImp o = TkImp(vec4(0.), vec4(0.), vec3(0.), vec3(0.), 0., 0.); tkView(o, vF01.xy, vI01.xy, vS01.xy, vW.x); tkView(o, vF01.zw, vI01.zw, vS01.zw, vW.y); tkView(o, vF2, vI2, vS2, vW.z);
  float wa = max(o.a.a, 1e-4), wc = max(o.c.a, 1e-4); o.a.rgb /= wa; o.h /= wa; o.limb /= wa; o.c.b /= wc; return o;
}
/** How much of the leaf layer hangs, given the random order in it. */
float tkHang(float v, float ex, float cover) { return cover >= .999 ? 1. : mix(smoothstep(cover + .12, cover - .12, mix(v, 1. - ex, .22)), cover, .35) * smoothstep(0., .03, cover); }
float tkCrisp(float a, float cut) { return clamp((a - cut) / max(fwidth(a) * 1.2, .06) + .5, 0., 1.); }
vec3 tkTurnY(vec3 v) { return vec3(vRot.x * v.x + vRot.y * v.z, v.y, -vRot.y * v.x + vRot.x * v.z); }
`
const px = (h: number) => ({ value: h })

// ------------------------------------------------------------------------------------------------ the kit
export async function loadTreeKit(ctx: Ctx) { const j = await ctx.assets.json<any>('trees/species.json'); return new TreeKit(ctx, j) }

export class TreeKit {
  species: Record<string, Species>
  meta: any
  private mats = new Map<string, THREE.Material>()
  private geos = new Map<string, Promise<Record<string, THREE.BufferGeometry>>>()
  private tex = new Map<string, { a: Tex; b: Tex; size: { value: number }; cut: { value: number }; ready: Promise<void> }>()
  private g: Record<string, THREE.IUniform>
  private one: THREE.DataTexture
  private sprig: Tex = { value: null }
  /** Number of the drawn frame, for noise that antialiasing over time averages away. Stays 0 without it. */
  frame = px(0)

  constructor(private ctx: Ctx, json: any) {
    this.meta = json; this.species = json.species; const g = ctx.globals
    this.one = new THREE.DataTexture(new Uint8Array([255, 255, 255, 0]), 1, 1); this.one.needsUpdate = true
    try { (ctx.on as any)('near', () => void this.open()) } catch { /* older engine */ } ctx.on('ready', () => setTimeout(() => void this.open(), 9000))
    this.sprig.value = this.one; void ctx.assets.ktx2('trees/tex/twig_b.ktx2').then(t => { t.anisotropy = 4; this.sprig.value = t })
    this.g = { tkTime: g.uTime, tkWind: g.uWind, tkSeason: g.uSeason, tkLeaf: g.uLeaf, tkSnow: g.uSnow, tkSun: g.uSunDir, tkFrame: g.uFrame, qtMe: (g as any).uMe ?? { value: new THREE.Vector3() }, qtSnow: g.uSnow }
  }

  /** Species key of a model file: sugar_maple_1 -> sugar_maple */
  keyOf(file: string): string { return file.replace(/_\d+$/, '') }

  /** Until the first picture stands, leaf and bark sheets come at half of what this machine will use (trees/small); then the real ones, one kind after the other. cut: levels that are missing at the top. */
  private pair(name: string): { a: Tex; b: Tex; size: { value: number }; cut: { value: number }; ready: Promise<void> } {
    let t = this.tex.get(name)
    if (!t) {
      const wrap = name.startsWith('bark_'), last = (name.endsWith('_1') ? 512 : 1024) / ((this.ctx.assets as any).lean ? 2 : 1), a: Tex = { value: this.one }, b: Tex = { value: this.one }, size = { value: last }, cut = { value: 0 }
      const get = (dir: string, f: string) => this.ctx.assets.ktx2(`trees/${dir}/${f}.ktx2`).then(x => { if (wrap) { x.wrapS = x.wrapT = THREE.RepeatWrapping } x.anisotropy = 4; x.needsUpdate = true; return x })
      const real = async () => { const [x, y] = await Promise.all([get('tex', name + 'a'), get('tex', name + 'b')]), was = [a.value, b.value]; a.value = x; b.value = y; cut.value = 0; if ((x.image as any)?.width) size.value = (x.image as any).width; for (const w of was) if (w && w !== this.one) w.dispose() }
      const small = async () => { const [x, y] = await Promise.all([get('small/tex', name + 'a'), get('small/tex', name + 'b')]); a.value = x; b.value = y; cut.value = Math.max(0, Math.round(Math.log2(last / ((x.image as any)?.width || last)))); this.later.push(real) }
      t = { a, b, size, cut, ready: this.opened || name.endsWith('_1') ? real() : small().catch(real) }; this.tex.set(name, t)
    }
    return t
  }
  private later: (() => Promise<void>)[] = []; private opened = false
  private async open(): Promise<void> { if (this.opened || this.ctx.flags.get('small') === '1') return; this.opened = true; await new Promise(r => setTimeout(r, 3000)); /* the line belongs to the start until one can walk */ for (let f; (f = this.later.shift());) { try { await f() } catch (e: any) { console.warn('trees:', e?.message ?? e) } await new Promise<void>(r => { requestAnimationFrame(() => r()); setTimeout(r, 200) }) } }

  /** Geometry in metres, Y up. Cached. Its textures are loaded too when the promise resolves. */
  model(file: string, lod: 0 | 1): Promise<Partial<Record<Part, THREE.BufferGeometry>>> {
    const k = `${file}.lod${lod}`; let p = this.geos.get(k)
    if (!p) {
      p = (async () => {
        const key = this.keyOf(file), sp = this.species[key]; const [g] = await Promise.all([this.ctx.assets.gltf(`trees/${k}.glb`), this.pair(`${sp.leaf}_${lod}`).ready, this.pair(`bark_${sp.bark}_`).ready]); const out: any = {}
        g.scene.traverse((m: any) => { if (m.isMesh) out[m.name] = this.unpack(m.geometry, m.name, m.scale.x) }); return out
      })(); p.catch(() => this.geos.delete(k)); this.geos.set(k, p)
    }
    return p
  }
  private unpack(g: THREE.BufferGeometry, part: Part, scale: number): THREE.BufferGeometry {
    const o = new THREE.BufferGeometry(), f = (a: any, n: number, k = 1) => { const c = a.count, r = new Float32Array(c * n); for (let i = 0; i < c; i++) for (let j = 0; j < n; j++) r[i * n + j] = a.getComponent(i, j) * k; return new THREE.BufferAttribute(r, n) }
    const nz = (a: any, n: number) => { const c = a.count, r = n === 3 ? new Int8Array(c * 4) : new Uint8Array(c * 4); for (let i = 0; i < c; i++) for (let j = 0; j < n; j++) r[i * 4 + j] = Math.round(a.getComponent(i, j) * (n === 3 ? 127 : 255)); return r }
    o.setAttribute('position', f(g.getAttribute('position'), 3, scale)); const n = new THREE.InterleavedBuffer(nz(g.getAttribute('normal'), 3), 4); o.setAttribute('normal', new THREE.InterleavedBufferAttribute(n, 3, 0, true)); o.setAttribute('tkCol', new THREE.BufferAttribute(nz(g.getAttribute('color'), 4), 4, true))
    const u = f(g.getAttribute('uv'), 2, 1 / 512); o.setAttribute('tkUv', u); const u1 = g.getAttribute('uv1'); if (u1) o.setAttribute('tkUv1', f(u1, 2)); o.setIndex(g.index); o.computeBoundingSphere(); o.computeBoundingBox(); o.name = part; return o
  }

  private uniforms(key: string, part: Part, lod: number): Record<string, THREE.IUniform> {
    const s = this.species[key], p = s.palette, v3 = (c: number[]) => ({ value: new THREE.Vector3(c[0], c[1], c[2]) })
    const u: Record<string, THREE.IUniform> = { ...this.g, tkMS: px(0), tkPix: px(1000) }
    if (part === 'leaves') { const t = this.pair(`${s.leaf}_${lod}`); Object.assign(u, { tkA: t.a, tkB: t.b, tkSize: t.size, tkLess: t.cut, tkGloss: px(p.gloss), tkSoft: px(lod ? .35 : .2), tkTurn: { value: new THREE.Vector4(...(p.turn as [number, number, number, number])) }, tkF0: v3(p.fall[0]), tkF1: v3(p.fall[1]), tkF2: v3(p.fall[2]), tkBrown: v3(p.brown), tkSpring: v3(p.spring), tkSummer: v3(p.summer), tkLum: px(p.lum), tkEver: px(s.evergreen ? 1 : 0) }) }
    else { const t = this.pair(`bark_${s.bark}_`); Object.assign(u, { tkA: t.a, tkB: t.b, tkS: this.sprig, tkTwig: v3(p.twig), tkLimb: v3(p.limb), tkEver: px(s.evergreen ? 1 : 0) }) }
    return u
  }

  /** Shared per species, part and level of detail. Already through ctx.shade(). */
  material(key: string, part: Part, lod: 0 | 1): THREE.MeshStandardMaterial {
    const k = `${key}|${part}|${lod}`; let m = this.mats.get(k) as THREE.MeshStandardMaterial | undefined; if (m) return m
    const u = this.uniforms(key, part, lod), R = this.ctx.renderer, size = new THREE.Vector2(); m = new THREE.MeshStandardMaterial({ roughness: .8, metalness: 0, side: part === 'leaves' ? THREE.DoubleSide : THREE.FrontSide }); m.name = `tree-${part}`; m.envMapIntensity = part === 'leaves' ? .45 : .7
    if (part !== 'bark') m.alphaToCoverage = true
    m.onBeforeRender = () => { const t = R.getRenderTarget(); u.tkMS.value = t?.samples ?? 0; u.tkPix.value = t ? t.height : R.getDrawingBufferSize(size).y }
    m.onBeforeCompile = s => { Object.assign(s.uniforms, u); (part === 'leaves' ? leafShader : part === 'twigs' ? twigShader : barkShader)(s) }
    m.customProgramCacheKey = () => `tk1|${part}`
    this.ctx.shade(m, part === 'leaves' ? { translucent: .001, snow: this.species[key].evergreen ? .9 : .25, wet: .4 } : part === 'twigs' ? { snow: .5, moves: .15 } : { snow: .8 }); this.mats.set(k, m); return m
  }
  /** For mesh.customDepthMaterial: same wind, cutout and leaf fall. */
  depth(key: string, part: Part, lod: 0 | 1): THREE.MeshDepthMaterial {
    const k = `${key}|${part}|${lod}|d`; let m = this.mats.get(k) as THREE.MeshDepthMaterial | undefined; if (m) return m
    const u = this.uniforms(key, part, lod); u.tkPix.value = 2048; m = new THREE.MeshDepthMaterial({ side: part === 'leaves' ? THREE.DoubleSide : THREE.FrontSide }); m.name = `tree-${part}-depth`
    m.onBeforeCompile = s => { Object.assign(s.uniforms, u); depthShader(s, part) }; m.customProgramCacheKey = () => `tk1d|${part}`; this.mats.set(k, m); return m
  }
  // ---- impostors
  private imp?: Record<string, THREE.IUniform>
  private impMat?: THREE.MeshStandardMaterial; private impDepth?: THREE.MeshDepthMaterial
  /** True once the pictures of the impostors are loaded. */
  impostorsReady = false
  private impUniforms(): Record<string, THREE.IUniform> {
    if (this.imp) return this.imp
    const m = this.meta.impostor, n = Math.max(1, m.rows?.length ?? 1), W = 12, d = new Float32Array(W * n * 4), put = (y: number, x: number, v: number[]) => d.set(v, (y * W + x) * 4)
    for (const s of Object.values(this.species)) for (const v of s.variants) { const y = v.impostor, p = s.palette; if (y < 0) continue; const [layer, sx, sy] = m.rows[y], [c, r] = m.size[layer]; put(y, 0, [c, r, s.evergreen ? 1 : 0, v.r / sx]); put(y, 9, [layer, sx, sy, 0]); put(y, 1, p.turn); p.fall.forEach((f, i) => put(y, 2 + i, [...f, i ? 0 : p.gloss])); put(y, 5, [...p.brown, 0]); put(y, 6, [...p.spring, 0]); put(y, 7, [...(p as any).mean.map((q: number, i: number) => q * p.summer[i]), 0]); put(y, 8, [...p.limb, p.limb[0] * .33 + p.limb[1] * .5 + p.limb[2] * .17]) }
    const pal = new THREE.DataTexture(d, W, n, THREE.RGBAFormat, THREE.FloatType); pal.needsUpdate = true; const no = new THREE.DataArrayTexture(new Uint8Array(4), 1, 1, 1); no.needsUpdate = true
    const u: Record<string, THREE.IUniform> = this.imp = { ...this.g, tkFrameNo: this.ctx.globals.uFrame, tkMS: px(0), tkPal: { value: pal }, tkGrid: px(m.grid ?? 8), tkIA: { value: no }, tkIB: { value: no }, tkIC: { value: no } }
    // On the lower steps the first picture gets them half as wide again (gen/first, art/materials/first.mjs); the usual ones slide in behind it.
    const A = this.ctx.assets as any, small = A.lean
    const get = async (k: string): Promise<void> => {
      const f = `trees/impostor-${k}.ktx2`, s = u['tkI' + k.toUpperCase()], up = (A.small?.(f) ?? 0) - 1, low = small && up > 0 ? await this.ctx.assets.ktx2('first/' + f).catch(() => null) as THREE.CompressedTexture | null : null
      if (!low) { const t = await this.ctx.assets.ktx2(f); t.anisotropy = 2; s.value = t; return }
      low.anisotropy = 2; const x = await stagedArray(this.ctx.renderer, low, up); A.forget?.('first/' + f); s.value = x.tex
      void (async () => { await new Promise<void>(ok => this.ctx.on('near', () => ok())); await A.rest?.(); const t = await this.ctx.assets.ktx2(f) as THREE.CompressedTexture; await x.finish(t); t.dispose(); A.forget?.(f) })().catch(e => console.warn('trees: ' + e.message))
    }
    if (m.size) void Promise.all(['a', 'b', 'c'].map(get)).then(() => { this.impostorsReady = true })
    return u
  }
  /** One quad per tree. Fill aPos, aSize, aTree and aFall (InstancedBufferAttribute of 4), set instanceCount and needsUpdate. */
  impostorGeometry(n: number): THREE.InstancedBufferGeometry {
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array([0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3])
    for (const k of ['aPos', 'aSize', 'aTree', 'aFall']) g.setAttribute(k, new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4)); g.instanceCount = n; return g
  }
  impostorMaterial(): THREE.MeshStandardMaterial {
    if (this.impMat) return this.impMat
    const u = this.impUniforms(), R = this.ctx.renderer, m = this.impMat = new THREE.MeshStandardMaterial({ roughness: .8, metalness: 0, side: THREE.DoubleSide }); m.name = 'tree-impostors'; m.alphaToCoverage = true
    m.onBeforeRender = () => { u.tkMS.value = R.getRenderTarget()?.samples ?? 0 }
    m.onBeforeCompile = s => { Object.assign(s.uniforms, u); impostorShader(s) }; m.customProgramCacheKey = () => 'tk1|imp'; this.ctx.shade(m, { translucent: .001, snow: .6, wet: .4, moves: 0 }); return m
  }
  impostorDepth(): THREE.MeshDepthMaterial {
    if (this.impDepth) return this.impDepth
    const u = this.impUniforms(), m = this.impDepth = new THREE.MeshDepthMaterial({ side: THREE.DoubleSide }); m.name = 'tree-impostors-depth'; m.onBeforeCompile = s => { Object.assign(s.uniforms, u); impostorDepthShader(s) }; m.customProgramCacheKey = () => 'tk1d|imp'; return m
  }
  /** One impostor, for tests. */
  impostor(file: string, x: number, y: number, z: number, o: { rot?: number; seed?: number; timing?: number; hold?: number; fall?: number[]; s?: number } = {}): THREE.Mesh {
    const v = this.species[this.keyOf(file)].variants.find(q => q.file === file)!, g = this.impostorGeometry(1); (g.getAttribute('aPos').array as Float32Array).set([x, y, z, o.rot ?? 0]); (g.getAttribute('aSize').array as Float32Array).set([o.s ?? 1, o.s ?? 1, v.impostor, 0]); (g.getAttribute('aTree').array as Float32Array).set([o.seed ?? .37, o.timing ?? 0, 1, o.hold ?? 0]); (g.getAttribute('aFall').array as Float32Array).set(o.fall ?? [0, 0, 0, 0])
    const m = new THREE.Mesh(g, this.impostorMaterial()); m.customDepthMaterial = this.impostorDepth(); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; return m
  }

  /** Leaf cover of a species right now, 0..1. */
  cover(key: string): number {
    const s = this.species[key], g = this.ctx.globals, w = g.uSeason.value; if (s.evergreen) return 1
    const fresh = Math.min(1, w.x / .04), ph = (w.z + 2 * w.w) * (1 - fresh), z = s.palette.turn[2]; if (fresh > 0) return g.uLeaf.value < .02 ? 0 : 1; return ph <= 1 ? 1 + (z - 1) * ph : z * THREE.MathUtils.smoothstep(g.uLeaf.value, 0, .86)
  }
  /** Share of the twig triangles worth drawing now (they are sorted thick to thin). */
  twigFraction(key: string, lod: 0 | 1 = 0): number { const c = this.cover(key), e = this.species[key].evergreen; return lod ? (e ? .3 : 1 - .6 * c) : e ? .22 : 1 - .72 * c * c }

  /** One whole tree as a group of instanced meshes of one, for tests and hero shots. */
  async tree(file: string, lod: 0 | 1, o: { seed?: number; timing?: number; hold?: number; fall?: number[] } = {}): Promise<THREE.Group> {
    const g = await this.model(file, lod), key = this.keyOf(file), out = new THREE.Group()
    for (const part of ['bark', 'twigs', 'leaves'] as Part[]) {
      if (!g[part]) continue
      const geo = new THREE.BufferGeometry(); geo.index = g[part]!.index; for (const [n, a] of Object.entries(g[part]!.attributes)) geo.setAttribute(n, a); geo.boundingSphere = g[part]!.boundingSphere
      geo.setAttribute('aTree', new THREE.InstancedBufferAttribute(new Float32Array([o.seed ?? .37, o.timing ?? 0, 1, o.hold ?? 0]), 4)); geo.setAttribute('aFall', new THREE.InstancedBufferAttribute(new Float32Array(o.fall ?? [0, 0, 0, 0]), 4))
      const m = new THREE.InstancedMesh(geo, this.material(key, part, lod), 1); m.setMatrixAt(0, new THREE.Matrix4()); m.customDepthMaterial = this.depth(key, part, lod); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; m.name = part
      if (part === 'twigs') m.onBeforeRender = () => { geo.setDrawRange(0, Math.floor(geo.index!.count * this.twigFraction(key, lod) / 6) * 6) }
      out.add(m)
    }
    return out
  }
}

// ------------------------------------------------------------------------------------------------ shaders
const rep = (s: string, a: string, b: string) => { if (!s.includes(a)) console.warn('tree-material: missing', a); return s.replace(a, b) }
function leafShader(s: THREE.WebGLProgramParametersWithUniforms) {
  s.vertexShader = rep(rep(s.vertexShader, '#include <common>', '#include <common>\nattribute vec2 tkUv1;\n' + VERT), '#include <begin_vertex>', `vec3 transformed = position; tkPass(); { vec3 w = tkSway(position, tkCol, aTree.x, tkUv1.x); transformed += tkLocal(w); }`)
  let f = rep(s.fragmentShader, '#include <common>', '#include <common>\n' + SEE + FRAG + LEAFLIFE + LEAFMODEL + LEAF_PARS)
  f = rep(f, '#include <lights_physical_pars_fragment>', '#include <lights_physical_pars_fragment>\n' + LIGHT)
  f = rep(f, '#include <map_fragment>', `TK_MEASURE tkFade(vTk.z); { float w = qtSee(vFaPos, .1); if (w < .999 && tkNoise() >= w) tkDrop = 1.; } vec4 tkS = tkState(vTk), tkTa, tkTb; float tkLr, tkTurned; tkSample(tkTa, tkTb, tkLr, tkS); diffuseColor.a = tkTa.a;
    { float ex = clamp(vTkCol.x * 1.2 - .1, 0., 1.), wood = 1. - smoothstep(0., .12, tkTb.w); vec3 c = tkColour(tkTa.rgb, tkLr, ex, vTkCol, vTk, vTkFall, tkS, tkTurned); diffuseColor.rgb = clamp(mix(c, tkTa.rgb, wood), vec3(.002), vec3(.9)); c = max(c, vec3(.002));
      tkTrans = c * mix(vec3(1.2, 1.25, .42), vec3(1.25, 1.05, .5), tkTurned) * tkTb.w; tkMap = vec3(tkTb.xy * 2. - 1., 0.); tkAo = vTkCol.x; }`)
  f = rep(f, '#include <alphatest_fragment>', '{ vec3 e = -vViewPosition, n = normalize(cross(tkPx, tkPy)); diffuseColor.a *= smoothstep(.05, .22, abs(dot(n, normalize(e)))); } tkCut(diffuseColor.a);')
  f = rep(f, '#include <roughnessmap_fragment>', 'float roughnessFactor = mix(.95 - tkGloss * .5, .9, tkTurned * .6);')
  f = rep(f, '#include <normal_fragment_begin>', `vec3 tkP = -vViewPosition, tkX = tkPx, tkY = tkPy, normal = normalize(cross(tkX, tkY)); vec3 nonPerturbedNormal = normal; float faceDirection = gl_FrontFacing ? 1. : -1.;
    { vec2 sx = tkDx, sy = tkDy; vec3 a = cross(tkY, normal), b = cross(normal, tkX); vec3 T = a * sx.x + b * sy.x, B = a * sx.y + b * sy.y; float k = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-20)); vec2 m = tkMap.xy * faceDirection;
      vec3 l = normalize(T * k * m.x + B * k * m.y + normal * sqrt(max(1. - dot(m, m), .06))), c = normalize(vNormal); c *= dot(c, vViewPosition) < 0. ? -1. : 1.; normal = normalize(mix(l, c, .5)); }`)
  f = rep(f, '#include <aomap_fragment>', `{ float ao = mix(1., tkAo, .92); ao = ao / (1. - .28 * (1. - ao)); reflectedLight.indirectDiffuse *= ao; reflectedLight.indirectDiffuse += reflectedLight.indirectDiffuse * tkTrans / max(diffuseColor.rgb, vec3(.01)) * .5; reflectedLight.indirectSpecular *= ao * ao; reflectedLight.directSpecular *= mix(.35, 1., tkAo); }`)
  f = rep(f, '#include <dithering_fragment>', '#include <dithering_fragment>\nif (tkDrop > .5) discard;')
  s.fragmentShader = f
}
function barkShader(s: THREE.WebGLProgramParametersWithUniforms) {
  s.vertexShader = rep(rep(s.vertexShader, '#include <common>', '#include <common>\n' + VERT), '#include <begin_vertex>', `vec3 transformed = position; tkPass(); transformed += tkLocal(tkSway(position, tkCol, aTree.x, 0.));`)
  let f = rep(s.fragmentShader, '#include <common>', '#include <common>\n' + SEE + FRAG + 'uniform sampler2D tkA, tkB; uniform vec3 tkLimb; uniform float tkEver; float tkAo; vec4 tkTb; float tkBig; vec2 tkDx, tkDy; vec3 tkPx, tkPy;')
  f = rep(f, '#include <map_fragment>', `tkDx = dFdx(vTkUv); tkDy = dFdy(vTkUv); tkPx = dFdx(-vViewPosition); tkPy = dFdy(-vViewPosition); { vec4 a = texture2D(tkA, vTkUv); tkTb = texture2D(tkB, vTkUv); tkFade(vTk.z); { float w = qtSee(vFaPos, .22); if (w < .999 && tkNoise() >= w) tkDrop = 1.; }  tkBig = smoothstep(.10, .55, vTkCol.y); float l = dot(a.rgb, vec3(.33, .5, .17)); vec3 limb = tkLimb * mix(1., clamp(l / .12, .55, 1.7), .55); diffuseColor.rgb = mix(limb, a.rgb, tkBig) * (.88 + .24 * tkHash(vTk.x * 3.1)); tkAo = mix(1., tkTb.w, .4 + .6 * tkBig); }`)
  f = rep(f, '#include <roughnessmap_fragment>', 'float roughnessFactor = mix(.82, tkTb.z, tkBig);')
  f = rep(f, '#include <normal_fragment_begin>', `float faceDirection = 1.; vec3 normal = normalize(vNormal), nonPerturbedNormal = normal; { vec3 tkP = -vViewPosition, X = tkPx, Y = tkPy; vec2 sx = tkDx, sy = tkDy; vec3 a = cross(Y, normal), b = cross(normal, X); vec3 T = a * sx.x + b * sy.x, B = a * sx.y + b * sy.y; float k = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-20)); vec2 m = (tkTb.xy * 2. - 1.) * mix(.45, 1., tkBig); normal = normalize(T * k * m.x + B * k * m.y + normal * sqrt(max(1. - dot(m, m), .05))); }`)
  f = rep(f, '#include <aomap_fragment>', `{ float c = tkEver > .5 ? 1. : tkLeaf; float ao = tkAo * mix(1., vTkCol.x, c * .85); reflectedLight.indirectDiffuse *= ao; reflectedLight.indirectSpecular *= ao; }`)
  f = rep(f, '#include <dithering_fragment>', '#include <dithering_fragment>\nif (tkDrop > .5) discard;')
  s.fragmentShader = f
}
// Twigs are ribbons that turn to the camera. Thinner than a pixel, they stay one pixel wide and fade or drop out by their true width, so that bare crowns do not crawl.
const RIBBON = /* glsl */`uniform float tkPix; attribute vec2 tkUv1; varying vec3 vTkSide, vTkAlong; varying vec3 vTkSprig;
/** Width and coverage of a twig. Sprigs are little branch systems on a wide ribbon; from afar they shrink to a plain twig of the same area. */
float tkRibbon(inout vec3 p, vec3 tangent, vec2 uv, float rnd) {
  vec3 o = tkO(), P = tkM() * p + o; bool ort = tkOrtho(); vec3 V = ort ? vec3(viewMatrix[0][2], viewMatrix[1][2], viewMatrix[2][2]) : normalize(tkCamera() - P); float dist = ort ? 1. : abs((viewMatrix * vec4(P, 1.)).z);
  float px = dist * 2. / (projectionMatrix[1][1] * tkPix), r = uv.y * .001, cov = 1., want; vTkSprig = vec3(0.);
  if (uv.y < 0.) { float len = -uv.y * .02, near = 1. - smoothstep(.0050, .0085, px * .45 / len); r = len * .0125; if (near > 0.) { want = mix(max(r, .62 * px), len * .125, step(.001, near)); vTkSprig = vec3(uv.x, tkUv1); if (rnd > near * 1.02 && near < 1.) { vTkSprig = vec3(0.); want = max(r, .62 * px); cov = r / want; } } else { want = max(r, .62 * px); cov = r / want; } }
  else { r *= 1. + .9 * smoothstep(.35, 1.4, px / max(r * 2., 1e-4)); want = max(r, .62 * px); cov = r / want; }
  if (vTkSprig.z == 0. && cov < 1.) { if (cov < .25) { if (rnd > cov * 4.) want = 0.; cov = .25; } else if (cov < .5) cov = rnd < cov * 4. - 1. ? .5 : .25; else cov = rnd < cov * 2. - 1. ? 1. : .5; }   // whole steps of coverage: no dither pattern
  vTkAlong = normalize(tkM() * tangent); vec3 S = normalize(cross(vTkAlong, V)); vTkSide = S; p += tkLocal(S * uv.x * want); return cov;
}`
const SPRIG = /* glsl */`varying float vTkCov; varying vec3 vTkSide, vTkAlong, vTkSprig; uniform sampler2D tkS;
/** x, y normal across and along, z bud, w coverage */
vec4 tkSprig() { if (vTkSprig.z == 0.) return vec4(clamp(vTkUv.x, -1., 1.), 0., 0., vTkCov); vec4 t = texture2D(tkS, vec2(vTkSprig.z + vTkSprig.x * .0622, vTkSprig.y)); return vec4(t.xy * 2. - 1., t.z, t.w); }`
function twigShader(s: THREE.WebGLProgramParametersWithUniforms) {
  s.vertexShader = rep(rep(s.vertexShader, '#include <common>', '#include <common>\nvarying float vTkCov;\n' + VERT + RIBBON), '#include <begin_vertex>', `vec3 transformed = position; tkPass(); transformed += tkLocal(tkSway(position, tkCol, aTree.x, 0.)); vTkCov = tkRibbon(transformed, normal, tkUv, tkCol.y);`)
  let f = rep(s.fragmentShader, '#include <common>', '#include <common>\n' + SEE + SPRIG.replace('uniform sampler2D tkS;', 'uniform sampler2D tkS; varying vec2 vTkUv;') + FRAG.replace('varying vec2 vTkUv; ', '') + 'uniform vec3 tkTwig, tkLimb; uniform float tkEver; vec4 tkSp;')
  f = rep(f, '#include <map_fragment>', `tkSp = tkSprig(); float tkW = fwidth(tkSp.w); tkFade(vTk.z); { float w = qtSee(vFaPos, .08); if (w < .999 && tkNoise() >= w) tkDrop = 1.; }  diffuseColor.rgb = mix(tkTwig, tkLimb, smoothstep(2.5, 7., vTkUv.y)) * (.75 + .5 * vTkCol.y) * (1. - .35 * tkSp.z); diffuseColor.a = tkSp.w; if (vTkSprig.z > 0.) { float w = tkW; diffuseColor.a = w > .25 ? clamp((tkSp.w - .5) / max(w, .001) + .5, tkSp.w * .8, 1.) : tkSp.w; }`)
  f = rep(f, '#include <alphatest_fragment>', 'if (tkMS < 1.) { if (diffuseColor.a < .02 + .96 * tkNoise()) discard; diffuseColor.a = 1.; } else if (diffuseColor.a < .05) discard;')
  f = rep(f, '#include <normal_fragment_begin>', `float faceDirection = 1.; vec3 tkV = normalize(vViewPosition), normal; { vec3 a = normalize((viewMatrix * vec4(vTkSide, 0.)).xyz), b = normalize((viewMatrix * vec4(vTkAlong, 0.)).xyz), c = normalize(cross(a, b)); c *= sign(dot(c, tkV) + 1e-6); vec2 n = tkSp.xy; normal = normalize(a * n.x + b * n.y + c * sqrt(max(1. - dot(n, n), .03)));
      if (qtSnow > .001) { float s = qtSnow * smoothstep(-.22, .12, vTkSide.y * n.x) * smoothstep(.22, .62, length(vTkAlong.xz)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.86, .875, .9), s); normal = normalize(mix(normal, normalize((viewMatrix * vec4(0., 1., 0., 0.)).xyz + c * .6), s * .75)); faSnowCover = max(faSnowCover, s); } } vec3 nonPerturbedNormal = normal;`)
  f = rep(f, '#include <aomap_fragment>', `{ float c = tkEver > .5 ? 1. : tkLeaf; reflectedLight.indirectDiffuse *= mix(1., vTkCol.x, c * .85); }`)
  f = rep(f, '#include <dithering_fragment>', '#include <dithering_fragment>\nif (tkDrop > .5) discard;')
  s.fragmentShader = f
}
function depthShader(s: THREE.WebGLProgramParametersWithUniforms, part: Part) {
  const leaf = part === 'leaves', twig = part === 'twigs'
  s.vertexShader = rep(rep(s.vertexShader, '#include <common>', '#include <common>\n' + (leaf ? 'attribute vec2 tkUv1;\n' : '') + (twig ? 'varying float vTkCov;\n' : '') + VERT + (twig ? RIBBON : '')), '#include <begin_vertex>', `vec3 transformed = position; tkPass(); transformed += tkLocal(tkSway(position, tkCol, aTree.x, ${leaf ? 'tkUv1.x' : '0.'}));` + (twig ? 'vTkCov = tkRibbon(transformed, normal, tkUv, tkCol.y);' : ''))
  s.fragmentShader = rep(rep(s.fragmentShader, '#include <common>', '#include <common>\n' + FRAG + (leaf ? LEAFLIFE + LEAFMODEL + LEAF_PARS : '') + (twig ? SPRIG : '')), '#include <map_fragment>', leaf ? 'tkDx = dFdx(vTkUv); tkDy = dFdy(vTkUv); tkFade(vTk.z); if (tkDrop > .5) discard; { vec4 st = tkState(vTk), a, b; float lr; tkSample(a, b, lr, st); if (a.a < .5) discard; }' : twig ? 'float w = tkSprig().w; tkFade(vTk.z); if (tkDrop > .5) discard; if (w < .05 + .9 * tkNoise()) discard;' : 'tkFade(vTk.z); if (tkDrop > .5) discard;')
}

function impostorShader(s: THREE.WebGLProgramParametersWithUniforms) {
  s.vertexShader = rep(rep(s.vertexShader, '#include <common>', '#include <common>\n' + IMP_VERT), '#include <begin_vertex>', 'vec3 transformed = tkImpostor(position.xy);')
  let f = rep(s.fragmentShader, '#include <common>', '#include <common>\n' + IMP_FRAG + LEAFLIFE + 'uniform vec3 tkSun; float tkSelf; vec3 tkVary() { return vFaPos; }\n#define vFaPos tkWorld\nvec3 tkNormal;')
  f = rep(f, '#include <lights_physical_pars_fragment>', '#include <lights_physical_pars_fragment>\n' + LIGHT.replace('RE_Direct_Physical(directLight', 'IncidentLight sun = directLight; sun.color *= tkSelf;\n  RE_Direct_Physical(sun').replaceAll('directLight.color * RECIPROCAL_PI', 'sun.color * RECIPROCAL_PI'))
  f = rep(f, '#include <map_fragment>', `float tkGl; { TkImp o = tkSee(); vec4 b = tkRow(0), T = tkRow(1), st = tkStateOf(vTk, T, b.z); float ex = clamp(o.a.b * 1.2 - .1, 0., 1.), leaf = o.a.a * tkHang(o.a.g, ex, st.x) * mix(.5, 1., st.y), wood = o.c.a; leaf = max(tkCrisp(leaf, .42), leaf * .55); wood = clamp(wood * mix(.55, 1.45, tkNoise()), 0., 1.);     // bare twigs stay as thin as they are: sharpening made solid blobs of them
      tkFade(vTk.z); float al = 1. - (1. - leaf) * (1. - wood);
      if (al < (tkMS > 0. ? .06 : .04 + .92 * tkNoise())) discard; diffuseColor.a = tkMS > 0. ? al : 1.; float L = o.a.r * 2., turn, share = leaf / max(al, 1e-3);
      vec3 c = tkAutumn(tkGreen(tkRow(7).rgb * L, tkRow(6).rgb, L, o.a.g, ex, vTk.x, st.w), L, o.a.g, ex, o.limb, o.a.g, vTk, vTkFall, st, T, tkRow(2).rgb, tkRow(3).rgb, tkRow(4).rgb, tkRow(5).rgb, b.z, turn); vec3 wc = tkRow(8).rgb * clamp(o.c.b * .5 / tkRow(8).w, .25, 2.);
      c = max(c, vec3(.002)); diffuseColor.rgb = clamp(mix(wc, c, share), vec3(.002), vec3(.9)); tkTrans = c * mix(vec3(1.2, 1.25, .42), vec3(1.25, 1.05, .5), turn) * .8 * share; tkAo = mix(mix(1., ex, tkLeaf * .8), o.a.b, share); tkGl = tkRow(2).w; tkSoft = .42 * share;
      vec3 n = tkTurnY(normalize(mix(o.nc, o.n, share) + 1e-5)); tkNormal = normalize((viewMatrix * vec4(n, 0.)).xyz); vec3 at = tkVary() + vToEye * o.h * 2. * vBox.y * vBox.z * share; vec3 e = vec3(vMid.w, vBox.y * vBox.w, vMid.w), q = (at - vMid.xyz) / e, l = tkSun / e; float A = dot(l, l), B = dot(q, l), C = min(dot(q, q) - 1., -.02), way = (-B + sqrt(max(B * B - A * C, 0.))) / A;
      tkSelf = mix(1., exp(-max(way - .12 * vMid.w, 0.) * 1.5 / vMid.w), share * .92); tkWorld = at + tkSun * min(way + .35 * vMid.w, 2.6 * vBox.y); }`)
  f = rep(f, '#include <alphatest_fragment>', '')
  f = rep(f, '#include <roughnessmap_fragment>', 'float roughnessFactor = .97 - tkGl * .3;')
  f = rep(f, '#include <normal_fragment_begin>', 'float faceDirection = 1.; vec3 normal = tkNormal, nonPerturbedNormal = tkNormal;')
  f = rep(f, '#include <aomap_fragment>', `{ float ao = mix(1., tkAo, .92); ao = ao / (1. - .28 * (1. - ao)); reflectedLight.indirectDiffuse *= ao; reflectedLight.indirectDiffuse += reflectedLight.indirectDiffuse * tkTrans / max(diffuseColor.rgb, vec3(.01)) * .5; reflectedLight.indirectSpecular *= ao * ao * .5; reflectedLight.directSpecular *= mix(.3, .8, tkAo); }`)
  f = rep(f, '#include <dithering_fragment>', '#include <dithering_fragment>\nif (tkDrop > .5) discard;')
  s.fragmentShader = f
}
function impostorDepthShader(s: THREE.WebGLProgramParametersWithUniforms) {
  s.vertexShader = rep(rep(s.vertexShader, '#include <common>', '#include <common>\n' + IMP_VERT), '#include <begin_vertex>', 'vec3 transformed = tkImpostor(position.xy);')
  s.fragmentShader = rep(rep(s.fragmentShader, '#include <common>', '#include <common>\n' + IMP_FRAG + LEAFLIFE), '#include <map_fragment>', '{ TkImp o = tkSee(); tkFade(vTk.z); if (tkDrop > .5) discard; vec4 b = tkRow(0), st = tkStateOf(vTk, tkRow(1), b.z); float leaf = o.a.a * tkHang(o.a.g, clamp(o.a.b * 1.2 - .1, 0., 1.), st.x) * mix(.5, 1., st.y); if (1. - (1. - leaf) * (1. - o.c.a) < .06 + .88 * tkNoise()) discard; }')
}
