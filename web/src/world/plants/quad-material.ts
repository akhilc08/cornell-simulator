// Materials for the real trees of the Arts Quad (quad-trees.ts, geometry from quad-mesh.ts): bark, twigs, leaves, each with a depth twin for shadows.
// Seasons, leaf colours and wind follow the same rules as the general tree kit (tree-material.ts), so that a quad tree and a kit tree side by side agree.
// Every tree has one column in the data texture `qtTree`:
//   (id of a vertex = 4 * tree + level; all kinds share the same materials, their colours are rows 4 to 13, their pictures layers of texture arrays)
//   row 0  foot x y z (scene), seed    row 1  autumn timing, leaves held, bark tone, lichen    row 2  its own October colour rgb, trust    row 3  fade of level 0..3 (1 drawn, 0..1 coming, negative going)
import * as THREE from 'three'
import type { Ctx } from '../../core/types'

import type { Group } from './quad-worker'
import { SEE } from './see'
export const ROWS = 14
export interface Palette { summer: number[]; spring: number[]; fall: number[][]; brown: number[]; turn: number[]; lum: number; twig: number[]; limb: number[]; gloss: number }
export interface Look { palette: Palette; sheets: [string, string, string]; lums: [number, number, number]; cells: [number, number, number]; bark: string; barkTile: number; relief: number; moss: number; evergreen?: boolean; twigs: string }
type Tex = { value: THREE.Texture | null }
const px = (h: number) => ({ value: h })

const VERT = /* glsl */`
attribute vec4 qPos, qNrm, qCol; attribute vec2 qUv; attribute float qId;
uniform highp sampler2D qtTree; uniform float qtTime; uniform vec3 qtWind; flat varying float vQi; float qtLod;
varying vec2 vQUv; varying vec4 vQCol; flat varying float vQFade; varying vec3 vQAt; varying vec2 vQW;
#ifdef OLD_WAY /* only for ?measure=1, to compare */
flat varying vec4 vQT, vQFall; flat varying vec2 vQMore;
#endif

vec4 qtRow(int r) { return texelFetch(qtTree, ivec2(int(qId + .5) >> 2, r), 0); }
vec3 qtCamera() { return -(viewMatrix[3].xyz * mat3(viewMatrix)); }
/** Wind: the stem stands almost still, limbs swing on their own beat, leaves flutter. Metres, scene axes. flut 0 stalk .. 1 tip */
vec3 qtSway(vec3 p, vec4 c, vec4 foot, float flut) {
  float s = length(qtWind.xz), seed = foot.w; if (s < .001) return vec3(0.);
  vec2 d = qtWind.xz / s; float t = qtTime, q = dot(foot.xz, d) * .055 - t * .9;
  float gust = .55 + .28 * sin(q) + .17 * sin(q * 2.3 + seed * 6.3), y = max(p.y, 0.), h = y * y * .00022 * s;
  float lean = h * (gust + .35 * sin(t * (1.15 + .3 * seed) + seed * 40.)), side = h * .35 * sin(t * (.93 + .2 * seed) + seed * 70.);
  float ph = c.z * 37. + seed * 11., a = c.w * s * .13, sw = a * (gust * .8 + .5 * sin(t * (1.5 + c.z * .8) + ph)), bob = a * .55 * sin(t * (1.9 + c.z) + ph * 1.7);
  vec3 w = vec3(d.x, 0., d.y) * (lean + sw) + vec3(-d.y, 0., d.x) * (side + a * .4 * sin(t * 1.35 + ph)) + vec3(0., bob - lean * .12, 0.);
  if (flut > 0.) { float r = c.y * 61. + seed * 9., f = flut * s * (.006 + .012 * gust); w += f * vec3(sin(t * (6.1 + 3. * c.y) + r), sin(t * (7.3 + 2. * c.y) + r * 1.7), cos(t * (5.2 + 3. * c.y) + r * 2.3)); }
  return w;
}
vec4 qtFoot; vec3 qtLocal;
void qtStart() { int k = int(qId + .5); vQi = float(k >> 2); qtLod = float(k & 3); qtFoot = qtRow(0);
  #ifdef OLD_WAY
    { vec4 a = qtRow(1); vQT = vec4(qtFoot.w, a.x, 1., a.y); vQMore = a.zw; vQFall = qtRow(2); }
  #endif
  vec4 f = qtRow(3); 
  #ifdef QT_SHADOW
    vQFade = 1.;
  #else
    vQFade = qtLod < .5 ? f.x : qtLod < 1.5 ? f.y : qtLod < 2.5 ? f.z : f.w;
  #endif
   vQUv = qUv; vQCol = qCol; qtLocal = qPos.xyz * .001; vQAt = qtLocal; vQW = vec2(qPos.w, qNrm.w); }
`
const FRAG = /* glsl */`
varying vec2 vQUv; varying vec4 vQCol; flat varying float vQFade; varying vec3 vQAt; varying vec2 vQW;
#ifdef OLD_WAY /* only for ?measure=1, to compare */
flat varying vec4 vQT, vQFall; flat varying vec2 vQMore;
#endif

uniform highp sampler2D qtTree; flat varying float vQi; vec4 qtP(int r) { return texelFetch(qtTree, ivec2(int(vQi + .5), r), 0); }
// What is the same for a whole tree the pixel looks up itself: handed on from every corner it was ten numbers more a point.
#ifndef OLD_WAY
#define vQT vec4(qtP(0).w, qtP(1).x, 1., qtP(1).y)
#define vQMore qtP(1).zw
#define vQFall qtP(2)
#endif
uniform float qtMS, qtTime, qtLeaf, qtFrame; uniform vec4 qtSeason;
float qtNoise() { return fract(52.9829189 * fract(dot(gl_FragCoord.xy + 5.588238 * qtFrame, vec2(.06711056, .00583715)))); }
/** Hand-over between levels: +f draws a share f of the pixels, -(1-f) exactly the others. */
/** How fast picture and place change from pixel to pixel. Measured before anything is discarded: with a neighbour gone the result is undefined, and on OpenGL every tree in a hand-over (dithered) then lost all its leaves. */
vec2 qtDx, qtDy; vec3 qtPx, qtPy;
#define QT_MEASURE qtDx = dFdx(vQUv); qtDy = dFdy(vQUv); qtPx = dFdx(-vViewPosition); qtPy = dFdy(-vViewPosition);
// Only marks the pixel. It is thrown away at the very end, because the shared shading measures from pixel to pixel too (snow turned dithered trunks black on OpenGL).
float qtDrop = 0.;
void qtFade(float z) { if (z > .999) return; float n = qtNoise(); if (z > 0. ? n >= z : n < 1. + z) qtDrop = 1.; }
float qtHash(float x) { return fract(sin(x * 127.1 + 11.7) * 43758.5453); }
void qtCut(inout float a) { if (qtMS > 0.) { a = clamp((a - .5) / max(fwidth(a), 1e-4) + .5, 0., 1.); if (a < .02) discard; } else { if (a < .5) discard; a = 1.; } }
`
const LEAFLIFE = /* glsl */`
vec4 qtTurn; vec3 qtF0, qtF1, qtF2, qtBrown, qtSpring, qtSummer; float qtLum, qtEver, qtGloss, qtLayer;
/** What decides whether a leaf hangs; the colours only once it is known to show. */
void qtKind() { qtTurn = qtP(4); qtEver = qtP(6).w; qtLayer = QT_SHEET == 0 ? qtP(12).w : qtP(13).w; }
void qtColours() { vec4 a = qtP(5); qtF0 = a.rgb; qtGloss = a.w; qtF1 = qtP(6).rgb; qtF2 = qtP(7).rgb; qtBrown = qtP(8).rgb; qtSpring = qtP(9).rgb; qtSummer = qtP(10).rgb; vec3 l = qtP(11).rgb; qtLum = QT_SHEET == 0 ? l.x : QT_SHEET == 1 ? l.y : l.z; }
/** x leaves that hang (0..1), y their growth, z colour phase (0 summer, 1 late October, 2 winter), w fresh green of spring */
vec4 qtState(vec4 tree) {
  float sp = qtSeason.x, au = qtSeason.z, wi = qtSeason.w, fresh = smoothstep(0., .04, sp), ph = (au + 2. * wi) * (1. - fresh);
  if (qtEver > .5) return vec4(1., 1., au + wi, sp);
  float c = ph <= 0. ? 1. : ph <= 1. ? mix(1., qtTurn.z, ph) : qtTurn.z * smoothstep(0., .86, qtLeaf), hold = tree.w;
  c = clamp(c - tree.y * .22 * min(ph, 1.) * step(ph, 1.99) * (1.05 - .6 * qtTurn.z), 0., 1.); c = hold < 0. ? c * (1. + hold * .55 * step(.001, ph)) : mix(c, max(c, .85), hold * step(.001, ph));
  float g = mix(1., clamp(qtLeaf * 1.12, 0., .84), fresh * (1. - qtSeason.y)); if (fresh > 0. && qtLeaf < .02) c = 0.;
  return vec4(c, g, ph, sp);
}
float qtTri(float x) { return abs(fract(x * .5) * 2. - 1.); }
/** tex: the green leaf in the picture, v: random per leaf, ex: sky seen */
vec3 qtColour(vec3 tex, float v, float ex, vec4 col, vec4 tree, vec4 fall, vec4 st, float edge, out float turn) {
  float L = dot(tex, vec3(.3, .59, .11)) / qtLum, h = qtHash(tree.x); vec3 c = tex * qtSummer * (1. + (h - .5) * vec3(.24, .16, .16) + (v - .5) * vec3(.36, .22, .18)) * mix(1.12, .92, ex);
  c = mix(c, qtSpring * L * (.85 + .3 * v), st.w * .85); turn = 0.; if (st.z <= 0.) return c;
  float p = (st.z <= 1. ? qtTurn.x * st.z : mix(qtTurn.x, 1.5, st.z - 1.)) + tree.y * .22 + ((ex - .55) * .45 + (v - .5) * .62 + (col.z - .5) * .22 + (h - .5) * .18) * qtTurn.y + edge * .18;
  turn = smoothstep(.22, .72, p); if (qtEver > .5) turn *= max(0., 1. - ex * 1.3) * .75;
  float hh = clamp(smoothstep(.15, .85, h * .75 + (col.z - .5) * .5 + .125) + (v - .5) * .35, 0., 1.); vec3 outer = mix(qtF0, qtF1, hh), peak = mix(qtF2, outer, smoothstep(.12, .62, ex + (v - .5) * .5));
  if (fall.x + fall.y + fall.z > .001) { vec3 avg = mix(qtF2, mix(qtF0, qtF1, .5), .68); peak = mix(peak, fall.rgb * clamp(peak / avg, .62, 1.5), fall.a); }
  peak *= .80 + .40 * qtHash(floor(v * 97.) + col.y * 53.); vec3 mid = mix(peak, vec3(.36, .31, .045), .65);
  vec3 a = turn < .5 ? mix(c, mid * mix(1., L, .7), turn * 2.) : mix(mid, peak, turn * 2. - 1.) * mix(1., L, .6);
  float br = clamp(qtTurn.w * min(st.z, 1.) + max(st.z - 1., 0.) * .9 + (v - .6) * .5 * step(.001, qtTurn.w) + edge * .5 * turn, 0., 1.) * turn; return mix(a, qtBrown * L * (.8 + .4 * v), br);
}
`
const LEAF_PARS = /* glsl */`
uniform highp sampler2DArray qtA, qtB; uniform float qtSize, qtSoft, qtCells; vec3 qtTrans; float qtAo; vec3 qtMap;
void qtSample(out vec4 a, out vec4 b, out float lr, vec4 st) {
  vec2 cell = floor(vQUv * qtCells) / qtCells, q = (vQUv - cell) * qtCells, dx = qtDx / st.y, dy = qtDy / st.y; q /= st.y; if (max(q.x, q.y) > 1.) discard;
  vec2 u = cell + q / qtCells; a = textureGrad(qtA, vec3(u, qtLayer), dx, dy); if (a.a < .02) discard; b = textureGrad(qtB, vec3(u, qtLayer), dx, dy);
  #if QT_SHEET == 0
    lr = vQCol.y;
  #else
    float lod = .5 * log2(max(dot(dx, dx), dot(dy, dy)) * qtSize * qtSize + 1e-9); lr = mix(qtTri(b.z + vQCol.y * 2.), vQCol.y, smoothstep(1.2, 3.2, lod));
  #endif
  float k = mix(lr, 1. - clamp(vQCol.x, 0., 1.), .22); if (k > st.x * 1.02) discard;
}
`
const LIGHT = /* glsl */`
void RE_Direct_Leaf(const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight) {
  RE_Direct_Physical(directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight);
  float d = dot(geometryNormal, directLight.direction), w = qtSoft, f = max(d, 0.), fw = max((d + w) / (1. + w), 0.), bw = max((-d + w) / (1. + w), 0.);
  reflectedLight.directDiffuse += directLight.color * RECIPROCAL_PI * (material.diffuseColor * (fw - f) + qtTrans * bw);
}
#undef RE_Direct
#define RE_Direct RE_Direct_Leaf
`
/** Ribbons turn to the camera. Thinner than a pixel they stay about a pixel wide and lose opacity instead. They are blended, so they neither crawl nor break into dots, at any resolution. */
const RIBBON = /* glsl */`uniform float qtPix; varying vec3 vQSide, vQAlong; varying float vQCov; varying float vQX;
vec3 qtRibbon(vec3 p, vec3 tangent, float side, float rnd) {
  bool ort = projectionMatrix[3][3] == 1.; vec3 V = ort ? vec3(viewMatrix[0][2], viewMatrix[1][2], viewMatrix[2][2]) : normalize(qtCamera() - p); float dist = ort ? 1. : max(abs((viewMatrix * vec4(p, 1.)).z), .05), px = dist * 2. / (projectionMatrix[1][1] * qtPix), flat_ = length(normalize(tangent).xz), r = abs(side) * 1e-5 * (1. + .9 * qtSnow * flat_ * (1. - smoothstep(.01, .04, abs(side) * 1e-5))), want = max(r, .62 * px), cov = min(1., r / want * mix(1., 1.95, smoothstep(.012, .06, px)));     // far off, a lens that sharpens keeps thin wood dark
 
  if (cov < .03) want = 0.;
  vQAlong = normalize(tangent); vec3 S = normalize(cross(vQAlong, V)); vQSide = S; vQX = side < 0. ? -1. : 1.; vQCov = cov; p.y += .45 * want * qtSnow * flat_; return p + S * vQX * want;
}`
const BARK = /* glsl */`
uniform highp sampler2DArray qtA, qtB; vec3 qtLimb; float qtEver, qtMoss, qtRelief, qtLayer; float qtAo; vec4 qtTb; float qtBig;
float qtN3(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); vec4 h = vec4(0., 57., 113., 170.); float n = dot(i, vec3(1., 57., 113.));
  return mix(mix(mix(qtHash(n), qtHash(n + 1.), f.x), mix(qtHash(n + 57.), qtHash(n + 58.), f.x), f.y), mix(mix(qtHash(n + 113.), qtHash(n + 114.), f.x), mix(qtHash(n + 170.), qtHash(n + 171.), f.x), f.y), f.z); }
`
const rep = (s: string, a: string, b: string) => { if (!s.includes(a)) console.warn('quad-material: missing', a); return s.replace(a, b) }

export class QuadLook {
  /** Number of the drawn frame, for noise that antialiasing over time averages away. */
  frame = px(0)
  data: THREE.DataTexture
  private g: Record<string, THREE.IUniform>; private bares: [string, number][] = []; private arrays: { key: string; names: string[]; a: Tex; b: Tex; ready?: Promise<void> }[] = []
  constructor(private ctx: Ctx, private looks: Record<string, Look>, kinds: string[]) {
    const g = ctx.globals, N = kinds.length, d = new Float32Array(N * ROWS * 4); this.data = new THREE.DataTexture(d, N, ROWS, THREE.RGBAFormat, THREE.FloatType)
    this.g = { qtTime: g.uTime, qtWind: g.uWind, qtSeason: g.uSeason, qtLeaf: g.uLeaf, qtFrame: this.frame, qtTree: { value: this.data }, qtMe: (g as any).uMe ?? { value: new THREE.Vector3() }, qtSnow: g.uSnow }
    const used = [...new Set(kinds)], uniq = (f: (l: Look) => string) => [...new Set(used.map(k => f(looks[k])))], S0 = uniq(l => l.sheets[0]), S1 = uniq(l => l.sheets[1].replace(/_0$/, '')), BK = uniq(l => l.bark), TW = uniq(l => l.twigs.replace(/_b$/, ''))
    this.arrays = [['s0', S0, 'a', 'b'], ['s1', S1.map(n => n + '_0'), 'a', 'b'], ['s2', S1.map(n => n + '_1'), 'a', 'b'], ['bark', BK, 'a', 'b'], ['twigs', TW.map(n => n + '_'), '', 'b']].map(([key, names, x, y]) => ({ key: key as string, names: names as string[], a: { value: this.blank() }, b: { value: this.blank() }, x, y }))
    kinds.forEach((k, n) => {
      const l = looks[k], p = l.palette, set = (row: number, v: number[]) => d.set(v, (row * N + n) * 4); this.bares.push([k, n])
      set(4, p.turn); set(5, [...p.fall[0], p.gloss]); set(6, [...p.fall[1], l.evergreen ? 1 : 0]); set(7, [...p.fall[2], 0]); set(8, [...p.brown, l.moss]); set(9, [...p.spring, l.relief]); set(10, [...p.summer, TW.indexOf(l.twigs.replace(/_b$/, ''))]); set(11, [...l.lums, BK.indexOf(l.bark)]); set(12, [...p.twig, S0.indexOf(l.sheets[0])]); set(13, [...p.limb, S1.indexOf(l.sheets[1].replace(/_0$/, ''))])
    })
    this.data.needsUpdate = true
  }
  private blank(): THREE.DataArrayTexture { const t = new THREE.DataArrayTexture(new Uint8Array([128, 128, 128, 0]), 1, 1, 1); t.needsUpdate = true; return t }
  /** Loads one family of pictures as an array texture. The single pictures are let go again. small: a quarter of the full size, for the first picture, where no tree is near enough to need more.
   *  slow: behind a running picture: a few files at a time, and the card gets one layer a frame. */
  load(key: string, size: 'small' | 'half' | 'full' = 'half', slow = false): Promise<void> {
    const f = this.arrays.find(q => q.key === key) as any, slot = size === 'full' ? 'sharp' : size === 'small' ? 'first' : 'ready', full = size === 'full'
    return f[slot] ??= (async () => {
      const one = async (s: Tex, x: string) => {
        if (!x) return; // A path of its own ('./') gives a copy of its own. The shared one is emptied as soon as trees.ts has it on the card, and a sheet that came empty left every tree using it without leaves.
        const paths = f.names.map((n: string) => full ? `trees/./${n}${x}.ktx2` : size === 'small' ? `trees/small/./${n.replace(/^quad\//, '')}${x}.ktx2` : `trees/quad/half/${n.replace(/^quad\//, '')}${x}.ktx2`) as string[], T: THREE.CompressedTexture[] = []; for (let i = 0, k = slow ? 3 : paths.length; i < paths.length; i += k) T.push(...await Promise.all(paths.slice(i, i + k).map(q => this.ctx.assets.ktx2(q)))); const t = T[0]; T.forEach((q, k) => { if (!(q.mipmaps as any[])[0].data.byteLength || (q.mipmaps as any[])[0].data.byteLength !== (t.mipmaps as any[])[0].data.byteLength) throw new Error(`${paths[k]}: picture is empty or of another size`) }); const mips = (t.mipmaps as any[]).map((m, i) => { const size = m.data.byteLength, d = new Uint8Array(size * T.length); T.forEach((q, k) => { const u = (q.mipmaps as any[])[i].data; d.set(new Uint8Array(u.buffer, u.byteOffset, u.byteLength), k * size) }); return { data: d, width: m.width, height: m.height } })
        const A = new THREE.CompressedArrayTexture(mips as any, (t.image as any).width, (t.image as any).height, T.length, t.format as any, t.type); A.colorSpace = t.colorSpace; A.minFilter = THREE.LinearMipmapLinearFilter; A.magFilter = THREE.LinearFilter; A.generateMipmaps = false; A.anisotropy = key === 'bark' ? 8 : 4; if (key === 'bark') A.wrapS = A.wrapT = THREE.RepeatWrapping; if (slow) for (let i = 0; i < T.length; i++) { A.addLayerUpdate(i); A.needsUpdate = true; this.ctx.renderer.initTexture(A); await new Promise<void>(r => { requestAnimationFrame(() => r()); setTimeout(r, 200) }) }
        const empty = () => { for (const m of mips) (m as any).data = new Uint8Array(0) }; if (slow) empty(); else { A.onUpdate = empty; A.needsUpdate = true } const was = s.value; s.value = A; was?.dispose(); for (const q of paths) (this.ctx.assets as any).forget?.(q)
      }
      await Promise.all([one(f.a, f.x), one(f.b, f.y)])
    })().catch((e: any) => { if (size === 'small') return this.load(key); console.warn('quad trees:', e?.message ?? e) })
  }
  private uniforms(group: Group): Record<string, THREE.IUniform> {
    const u: Record<string, THREE.IUniform> = { ...this.g, qtMS: px(0), qtPix: px(1000) }, sheet = +group.slice(6), f = this.arrays.find(q => q.key === (group.startsWith('leaves') ? 's' + sheet : group === 'bark' ? 'bark' : 'twigs'))!
    if (group !== 'twigs') Object.assign(u, { qtA: f.a, qtB: f.b }); if (group.startsWith('leaves')) Object.assign(u, { qtCells: px(sheet ? 2 : 4), qtSize: px(sheet === 2 ? 512 : 1024), qtSoft: px([.12, .2, .35][sheet]) })
    return u
  }
  /** Leaves first leave only their depth, cut out by the very same code, and are then shaded once where they are in front instead of in every layer of the crown. Only with ?leafpre=1, until it is measured on an Apple chip (QuadTrees.leavesFirst switches it while running). */
  get leavesFirst(): boolean { const f = this.ctx.flags; if (f.has('leafpre')) return f.get('leafpre') === '1'; if (f.has('measure')) return true; try { return localStorage.getItem('far-above leaves') === 'first' } catch { return false } }      /* ?measure=1 compares both and notes for this machine which is quicker (core/measure.ts) */
  material(group: Group, first = false): THREE.Material {
    if (group === 'haze') return this.haze()
    const leaf = group.startsWith('leaves'), sheet = leaf ? +group.slice(6) : 0, u = this.uniforms(group), R = this.ctx.renderer, size = new THREE.Vector2(), m = new THREE.MeshStandardMaterial({ roughness: .8, metalness: 0, side: leaf ? THREE.DoubleSide : THREE.FrontSide }); m.name = `quad-${group}`
    if (leaf) m.alphaToCoverage = true
    if (group === 'twigs') { m.transparent = true; m.side = THREE.DoubleSide; m.forceSinglePass = true; m.depthWrite = false; /* the pipeline adds the air between here and what it sees by depth: a faint twig with a depth of its own would take the haze off the hills behind it and leave dark clumps */ Object.assign(m, BLEND) }
    m.onBeforeRender = () => { const t = R.getRenderTarget(); u.qtMS.value = t?.samples ?? 0; u.qtPix.value = t ? t.height : R.getDrawingBufferSize(size).y }
    m.onBeforeCompile = s => { Object.assign(s.uniforms, u); (leaf ? leafShader : group === 'twigs' ? twigShader : barkShader)(s, sheet); s.vertexShader = UNBATCH + (leaf ? 'invariant gl_Position;\n' : '') + s.vertexShader
      if (first) s.fragmentShader = rep(s.fragmentShader, 'qtCut(diffuseColor.a);', 'qtCut(diffuseColor.a); if (qtDrop > .5) discard; gl_FragColor = vec4(0., 0., 0., diffuseColor.a); return;') }
    if (leaf && this.leavesFirst) { if (first) m.colorWrite = false; else m.depthWrite = false }
    m.customProgramCacheKey = () => `qt2|${group}|${first}`
    this.ctx.shade(m, leaf ? { translucent: .001, snow: .2, wet: .4 } : { snow: group === 'twigs' ? .55 : .9 }); return m
  }
  depth(group: Group): THREE.MeshDepthMaterial {
    const leaf = group.startsWith('leaves'), sheet = leaf ? +group.slice(6) : 0, u = this.uniforms(group), m = new THREE.MeshDepthMaterial({ side: leaf ? THREE.DoubleSide : THREE.FrontSide }); m.name = `quad-${group}-depth`
    m.onBeforeCompile = s => { Object.assign(s.uniforms, u); depthShader(s, leaf, sheet); s.vertexShader = UNBATCH + '#define QT_SHADOW\n' + s.vertexShader }; m.customProgramCacheKey = () => `qt2d|${group}`; return m
  }
  /** Blended sprays of the finest twigs, lit per corner: too fine for shadows, too many for full shading. */
  private haze(): THREE.ShaderMaterial {
    const g = this.ctx.globals
    return new THREE.ShaderMaterial({ name: 'quad-haze', transparent: true, depthWrite: false, side: THREE.DoubleSide, toneMapped: false, ...BLEND,
      uniforms: { ...this.uniforms('haze'), uSunE: g.uSunE, uSkyE: g.uSkyE, uSunDir: g.uSunDir, uMoonE: (g as any).uMoonE ?? { value: new THREE.Color(0, 0, 0) } },
      vertexShader: `${UNBATCH}#include <common>\n${VERT}\n${SEE}\nuniform vec3 uSunE, uSkyE, uSunDir, uMoonE; varying vec4 vC; flat varying vec2 vL;
        void main() { qtStart(); vec3 p = qtLocal + qtFoot.xyz + qtSway(qtLocal, qCol, qtFoot, 0.), e = qtCamera() - p; float dist = length(e); vec3 V = e / max(dist, 1e-3), A = normalize(qNrm.xyz), S = normalize(cross(A, V)); p += S * qPos.w * .001; vec4 tw = qtRow(12);
          float o = clamp(qCol.x * 1.25, 0., 1.), f = mix(.06, .42, dot(V, uSunDir) * .5 + .5); vec3 c = tw.rgb * (.75 + .5 * qCol.y);
          float op = abs(vQFade); if (op < .001) op = 0.; op *= qtSee(p, .05) * (1. + .5 * qtSnow);        // levels cross-fade by opacity here: +w for the one, w - 1 for the other, so the size is the share of each
          vec3 white = vec3(.86, .875, .9) * RECIPROCAL_PI * (uSunE * .30 + uSkyE * .75 + uMoonE * .5); float wh = qtSnow * .72 * (.35 + .65 * length(A.xz));
          vL = vec2(qtRow(10).w, step(1.5, qtLod)); vC = vec4(mix(c * RECIPROCAL_PI * (uSunE * f * mix(.45, 1., o) + uMoonE * .35 + uSkyE * mix(.3, .6, o)), white, wh), op * qtRow(7).w * smoothstep(1.2, 3.2, dist)); gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }`,
      fragmentShader: `uniform highp sampler2DArray qtB; varying vec2 vQUv; varying vec4 vC; flat varying vec2 vL; void main() { vec4 t = texture(qtB, vec3(vQUv, vL.x), mix(-.9, -.2, vL.y)); float a = min(t.a * mix(1.25, .68, vL.y), 1.) * vC.a; if (a < .003) discard; gl_FragColor = vec4(vC.rgb * (.7 + .6 * t.r), min(a, 1.)); }` })
  }
  /** Notes how near the blended twigs are, where they cover most of a pixel, and draws nothing. Without it the antialiasing takes them for as far away as the sky behind and smears bare crowns sideways as one walks. */
  solid(group: 'twigs' | 'haze'): THREE.ShaderMaterial {
    if (group === 'haze') { const m = this.haze(); m.name = 'quad-haze-depth'; m.transparent = true; m.colorWrite = false; m.depthWrite = true; m.fragmentShader = m.fragmentShader.replace('gl_FragColor =', 'if (a < .42) discard; gl_FragColor ='); return m }
    const u = this.uniforms('twigs'), R = this.ctx.renderer, size = new THREE.Vector2(), m = new THREE.ShaderMaterial({ name: 'quad-twigs-depth', transparent: true, colorWrite: false, depthWrite: true, side: THREE.DoubleSide, uniforms: u,
      vertexShader: `${UNBATCH}#include <common>\n${VERT}\n${SEE}\n${RIBBON}\nvarying float vA; void main() { ${VBEGIN('0.')} vec3 q = transformed; transformed = qtRibbon(transformed, qNrm.xyz, qPos.w, qCol.y); vA = vQCov * abs(vQFade) * qtSee(q, .06); gl_Position = projectionMatrix * viewMatrix * vec4(transformed, 1.); }`,
      fragmentShader: 'varying float vA; void main() { if (vA < .42) discard; gl_FragColor = vec4(0.); }' })
    m.onBeforeRender = () => { const t = R.getRenderTarget(); u.qtPix.value = t ? t.height : R.getDrawingBufferSize(size).y }; return m
  }
  /** Call when the season moves: how much of the bare twigs shows. */
  season(): void { const d = this.data.image.data as unknown as Float32Array, N = this.bares.length; let ch = false; for (const [k, n] of this.bares) { const v = Math.fround(1 - THREE.MathUtils.smoothstep(this.cover(k), .25, .8)), i = (7 * N + n) * 4 + 3; if (d[i] !== v) { d[i] = v; ch = true } } if (ch) this.data.needsUpdate = true }
  /** Leaf cover of a species right now, 0..1. */
  cover(key: string): number {
    const l = this.looks[key], g = this.ctx.globals, w = g.uSeason.value; if (l.evergreen) return 1
    const fresh = Math.min(1, w.x / .04), ph = (w.z + 2 * w.w) * (1 - fresh), z = l.palette.turn[2]; if (fresh > 0) return g.uLeaf.value < .02 ? 0 : 1; return ph <= 1 ? 1 + (z - 1) * ph : z * THREE.MathUtils.smoothstep(g.uLeaf.value, 0, .86)
  }
}
const BLEND = { blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor } as const
/** The meshes pass as batched ones to get three's multi-draw call, but place themselves. */
const UNBATCH = '#undef USE_BATCHING\n'

const VBEGIN = (flut: string) => `qtStart(); vec3 transformed = qtLocal + qtFoot.xyz + qtSway(qtLocal, qCol, qtFoot, ${flut}); if (abs(vQFade) < .001) transformed = qtFoot.xyz;`
function leafShader(s: THREE.WebGLProgramParametersWithUniforms, sheet: number) {
  s.vertexShader = rep(rep(rep(s.vertexShader, '#include <common>', '#include <common>\n' + VERT), '#include <beginnormal_vertex>', 'vec3 objectNormal = normalize(qNrm.xyz);'), '#include <begin_vertex>', VBEGIN('qPos.w * .001'))
  let f = rep(s.fragmentShader, '#include <common>', `#include <common>\n#define QT_SHEET ${sheet}\n` + SEE + FRAG + LEAFLIFE + LEAF_PARS)
  f = rep(f, '#include <lights_physical_pars_fragment>', '#include <lights_physical_pars_fragment>\n' + LIGHT)
  f = rep(f, '#include <map_fragment>', `QT_MEASURE qtFade(vQFade); { float w = qtSee(vQAt + qtP(0).xyz, .1); if (w < .999 && qtNoise() >= w) qtDrop = 1.; } qtKind(); vec4 qS = qtState(vQT), qTa, qTb; float qLr, qTurned; qtSample(qTa, qTb, qLr, qS); qtColours(); diffuseColor.a = qTa.a;
    { float ex = clamp(vQCol.x * 1.2 - .1, 0., 1.), wood = 1. - smoothstep(0., .12, qTb.w);
      #if QT_SHEET == 0
        wood = 0.; float edge = qTb.z;
      #else
        float edge = 0.;
      #endif
      vec3 c = qtColour(qTa.rgb, qLr, ex, vQCol, vQT, vQFall, qS, edge, qTurned); diffuseColor.rgb = mix(c, qTa.rgb, wood); qtTrans = mix(c * vec3(1.2, 1.25, .42), c * mix(vec3(1.7, 1., .2), vec3(1.1, 1.3, .06), smoothstep(.24, .42, c.g / max(c.r, 1e-3))), qTurned) * qTb.w;      /* light that has passed a leaf: gold needs green and restraint, too much of it washes out to peach in the tone curve; red leaves stay red */ qtMap = vec3(qTb.xy * 2. - 1., 0.); qtAo = vQCol.x; }`)
  f = rep(f, '#include <alphatest_fragment>', (sheet ? '{ vec3 e = -vViewPosition, n = normalize(cross(qtPx, qtPy)); diffuseColor.a *= smoothstep(.05, .22, abs(dot(n, normalize(e)))); } ' : '') + 'qtCut(diffuseColor.a);')
  f = rep(f, '#include <roughnessmap_fragment>', 'float roughnessFactor = mix(.98 - qtGloss * .32, .94, qTurned * .6);')
  f = rep(f, '#include <normal_fragment_begin>', `vec3 qP = -vViewPosition, qX = qtPx, qY = qtPy, normal = normalize(cross(qX, qY)); vec3 nonPerturbedNormal = normal; float faceDirection = gl_FrontFacing ? 1. : -1.;
    { vec2 sx = qtDx, sy = qtDy; vec3 a = cross(qY, normal), b = cross(normal, qX); vec3 T = a * sx.x + b * sy.x, B = a * sx.y + b * sy.y; float k = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-20)); vec2 m = qtMap.xy * faceDirection;
      vec3 l = normalize(T * k * m.x + B * k * m.y + normal * sqrt(max(1. - dot(m, m), .06))), c = normalize(vNormal); c *= dot(c, vViewPosition) < 0. ? -1. : 1.; normal = normalize(mix(l, c, ${sheet ? '.5' : '.32'})); }`)
  f = rep(f, '#include <aomap_fragment>', `{ float ao = mix(1., qtAo, .92); ao = ao / (1. - .28 * (1. - ao)); reflectedLight.indirectDiffuse *= ao; reflectedLight.indirectDiffuse += reflectedLight.indirectDiffuse * qtTrans / max(diffuseColor.rgb, vec3(.01)) * .5; reflectedLight.indirectSpecular *= ao * ao * .45; reflectedLight.directSpecular *= mix(.2, .6, qtAo); }`)
  f = rep(f, '#include <dithering_fragment>', '#include <dithering_fragment>\nif (qtDrop > .5) discard;')
  s.fragmentShader = f
}
function barkShader(s: THREE.WebGLProgramParametersWithUniforms) {
  s.vertexShader = rep(rep(rep(s.vertexShader, '#include <common>', '#include <common>\n' + VERT), '#include <beginnormal_vertex>', 'vec3 objectNormal = normalize(qNrm.xyz);'), '#include <begin_vertex>', VBEGIN('0.') + ' vQUv = qUv / 1024.; vQW = vec2(qPos.w * 1e-4, max(qNrm.w / 127., 0.));')
  let f = rep(s.fragmentShader, '#include <common>', '#include <common>\n' + SEE + FRAG + BARK)
  f = rep(f, '#include <map_fragment>', `QT_MEASURE qtFade(vQFade); { float w = qtSee(vQAt + qtP(0).xyz, .22); if (w < .999 && qtNoise() >= w) qtDrop = 1.; } { qtLimb = qtP(13).rgb; qtEver = qtP(6).w; qtMoss = qtP(8).w; qtRelief = qtP(9).w; qtLayer = qtP(11).w; vec4 a = textureGrad(qtA, vec3(vQUv, qtLayer), qtDx, qtDy); qtTb = textureGrad(qtB, vec3(vQUv, qtLayer), qtDx, qtDy); qtBig = smoothstep(.02, .12, vQW.x); float l = dot(a.rgb, vec3(.33, .5, .17)); vec3 limb = qtLimb * mix(1., clamp(l / .12, .55, 1.7), .55); vec3 c = mix(limb, a.rgb, qtBig) * (.86 + .28 * vQMore.x);
      float big = qtN3(vQAt * vec3(1.7, .8, 1.7) + vQT.x * 40.), fine = qtN3(vQAt * vec3(9., 5., 9.) + vQT.x * 90.); c *= .84 + .32 * big;                                    // weather streaks, lighter and darker sides
      float north = clamp(-faNorth(vNormal) * .5 + .55, 0., 1.), low = exp(-max(vQAt.y, 0.) / 1.1), lichen = smoothstep(.56, .80, fine * .62 + big * .42 + vQMore.y * .18 - .1) * qtBig * smoothstep(.02, .3, a.a);
      c = mix(c, vec3(.20, .225, .175) * (.7 + .6 * fine), lichen * .42); float moss = smoothstep(.35, .95, (north * .8 + low * .75) * qtMoss + (big - .5) * .7 + (fine - .5) * .45 - .28) * qtBig; c = mix(c, vec3(.040, .062, .018) * (.7 + .8 * fine), moss * .75);
      float soil = exp(-max(vQAt.y, 0.) / .16) * step(-.6, vQAt.y); c *= mix(vec3(1.), vec3(.62, .58, .52), soil * .8); diffuseColor.rgb = c; qtAo = mix(1., qtTb.w, .4 + .6 * qtBig) * mix(1., .55, soil); }`)
  f = f.replace('faNorth(vNormal)', '(inverseTransformDirection(normalize(vNormal), viewMatrix).z)')
  f = rep(f, '#include <roughnessmap_fragment>', 'float roughnessFactor = mix(.82, qtTb.z, qtBig);')
  f = rep(f, '#include <normal_fragment_begin>', `float faceDirection = 1.; vec3 normal = normalize(vNormal), nonPerturbedNormal = normal; { vec3 qP = -vViewPosition, X = qtPx, Y = qtPy; vec2 sx = qtDx, sy = qtDy; vec3 a = cross(Y, normal), b = cross(normal, X); vec3 T = a * sx.x + b * sy.x, B = a * sx.y + b * sy.y; float k = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-20)); vec2 m = (qtTb.xy * 2. - 1.) * mix(.45, 1., qtBig) * qtRelief; normal = normalize(T * k * m.x + B * k * m.y + normal * sqrt(max(1. - dot(m, m), .05))); 
      // Snow lies along the top of every limb; the trunk stays dark.
      if (qtSnow > .001 && vQW.x < .34) { vec3 up = inverseTransformDirection(nonPerturbedNormal, viewMatrix); float lump = qtN3((vQAt + qtP(0).xyz) * 7.) * .6 + qtN3((vQAt + qtP(0).xyz) * 23.) * .4, s = qtSnow * smoothstep(.10, .34, up.y - (lump - .5) * .35) * (1. - smoothstep(.16, .34, vQW.x)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.86, .875, .9) * (.9 + .1 * lump), s); normal = normalize(mix(normal, nonPerturbedNormal, s * .8)); faSnowCover = max(faSnowCover, s); } }`)
  f = rep(f, '#include <aomap_fragment>', `{ float c = qtEver > .5 ? 1. : qtLeaf; float ao = qtAo * mix(1., vQCol.x, c * .85); reflectedLight.indirectDiffuse *= ao; reflectedLight.indirectSpecular *= ao; reflectedLight.directDiffuse *= mix(1., qtAo, .35); }`)
  f = rep(f, '#include <dithering_fragment>', '#include <dithering_fragment>\nif (qtDrop > .5) discard;')
  s.fragmentShader = f
}
function twigShader(s: THREE.WebGLProgramParametersWithUniforms) {
  s.vertexShader = rep(rep(rep(s.vertexShader, '#include <common>', '#include <common>\n' + VERT + SEE.replace(/float qtSee[\s\S]*/, '') + RIBBON), '#include <beginnormal_vertex>', 'vec3 objectNormal = vec3(0., 1., 0.);'), '#include <begin_vertex>', VBEGIN('0.') + ' transformed = qtRibbon(transformed, qNrm.xyz, qPos.w, qCol.y); vQW.x = abs(qPos.w) * 1e-5;')
  let f = rep(s.fragmentShader, '#include <common>', '#include <common>\nvarying float vQCov, vQX; varying vec3 vQSide, vQAlong; vec3 qtTwig, qtLimb; float qtEver;\n' + SEE + FRAG)
  f = rep(f, '#include <map_fragment>', 'qtTwig = qtP(12).rgb; qtLimb = qtP(13).rgb; qtEver = qtP(6).w; diffuseColor.rgb = mix(qtTwig, qtLimb, smoothstep(.0025, .007, vQW.x)) * (.72 + .5 * vQCol.y); diffuseColor.a = vQCov;')
  f = rep(f, '#include <alphatest_fragment>', 'diffuseColor.a = vQCov * abs(vQFade) * qtSee(vQAt + qtP(0).xyz, .06); if (diffuseColor.a < .02) discard;')
  f = rep(f, '#include <dithering_fragment>', '#include <dithering_fragment>\ngl_FragColor.a = diffuseColor.a;')
  f = rep(f, '#include <normal_fragment_begin>', `float faceDirection = 1.; vec3 qV = normalize(vViewPosition), normal; { vec3 a = normalize((viewMatrix * vec4(vQSide, 0.)).xyz), b = normalize((viewMatrix * vec4(vQAlong, 0.)).xyz), c = normalize(cross(a, b)); c *= sign(dot(c, qV) + 1e-6); float n = clamp(vQX, -1., 1.); normal = normalize(a * n + c * sqrt(max(1. - n * n, .03)));
      if (qtSnow > .001) { float s = qtSnow * smoothstep(-.22, .12, vQSide.y * n) * smoothstep(.22, .62, length(vQAlong.xz)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.86, .875, .9), s); normal = normalize(mix(normal, normalize((viewMatrix * vec4(0., 1., 0., 0.)).xyz + c * .6), s * .75)); faSnowCover = max(faSnowCover, s); } } vec3 nonPerturbedNormal = normal;`)
  f = rep(f, '#include <aomap_fragment>', '{ float c = qtEver > .5 ? 1. : qtLeaf; reflectedLight.indirectDiffuse *= mix(1., vQCol.x, c * .85); }')
  s.fragmentShader = f
}
function depthShader(s: THREE.WebGLProgramParametersWithUniforms, leaf: boolean, sheet: number) {
  s.vertexShader = rep(rep(s.vertexShader, '#include <common>', '#include <common>\n' + VERT), '#include <begin_vertex>', VBEGIN(leaf ? 'qPos.w * .001' : '0.') + (leaf ? '' : ' transformed -= normalize(qNrm.xyz) * qPos.w * 9e-6;'))      // wood 9% thinner to the light: the few-sided shadow trunk must not poke out of the round one that is seen
  s.fragmentShader = rep(rep(s.fragmentShader, '#include <common>', `#include <common>\n#define QT_SHEET ${sheet}\n` + FRAG + (leaf ? LEAFLIFE + LEAF_PARS : '')), '#include <map_fragment>', leaf ? '{ qtDx = dFdx(vQUv); qtDy = dFdy(vQUv); qtKind(); vec4 st = qtState(vQT), a, b; float lr; qtSample(a, b, lr, st); if (a.a < .5) discard; }' : '')
}
