// Draws people. Everyone is in one BatchedMesh (a second one for hair), each part one entry in a multi-draw. Skinning happens on the GPU from one palette texture:
//   palette row = one pose: 57 bones, three RGBA texels each. The first rows belong to people near the camera and change every frame, the rest are stored poses for the far crowd.
//   people texture row = one person: a colour per region (skin, hand, top, bottom, shoe, under, hair, eye).
// The last row of the batch matrix is unused by three.js, so it carries palette row, texture layer and person number.
import * as THREE from 'three'
import type { Ctx } from '../../core/types'
import { MOTION_CODE } from '../../core/motion'
import { behindFirst, stagedArray } from '../../core/uploads'
import { hero } from '../../core/controls/hero'
import { inflate } from '../terrain/ground-data'
import { write, type ClipSet, type Pose } from './clips'
import { locks, LOCK_T, LOCK_V } from './locks'

export const enum Reg { skin, hand, top, bottom, shoe, under, hair, eye }
export interface PersonInfo { name: string; sex: 'm' | 'f'; role: string; seasons: string; skin: number[]; hair: number[]; strand?: number[]; layer: number; hairLayer: number; means: Record<string, number[]>; modes: { top: string; bottom: string }; colours: { top: string[]; bottom: string[]; shoe: string[]; scarf: string[] }; parts: Record<string, Geo[]> }
interface Geo { v: number; t: number; p: number; n: number; uv?: number; j: number; w: number; r: number; i: number; c?: number }
export const HEAD = 100, EXTRA = 200, PLAIN = 900
/** Whose head gets loose locks of hair (locks.ts): the visitor's own figure. */
export const LOOSE = 'Male_Adult_02'
/** Texels at the end of a pose's row that say where it was before. */
const NOTE = 190
const ROWS = 320, BANK = 480, PEOPLE = 2048, COLS = 192, SLOTS = 12
/** colour slots after the eight regions */
export const enum Slot { pack = 8, phones, held, spare }

export const GLSL_VERTEX_PARS = /* glsl */`
uniform highp sampler2D uPalette, uPeople;
attribute vec4 aJoint; attribute vec4 aWeight; attribute vec3 aReg; attribute vec3 aCol;
varying vec2 vPUv; varying vec4 vPTint; varying vec3 vPCol; varying float vPHair; flat varying vec3 vPKind;
vec3 pPos, pNor;
#ifdef FA_LIMB
flat varying float vPMe; varying vec3 vPOld, vPNew;     // this point in the last picture and in this one, both through the lens of now
#endif
void pSkin(vec3 p, vec3 n, float rowf) {
  int row = int(rowf + .5); vec4 r0 = vec4(0.), r1 = vec4(0.), r2 = vec4(0.);
  for (int i = 0; i < 4; i++) { float w = aWeight[i]; if (w <= 0.) continue; int x = int(aJoint[i] + .5) * 3; r0 += w * texelFetch(uPalette, ivec2(x, row), 0); r1 += w * texelFetch(uPalette, ivec2(x + 1, row), 0); r2 += w * texelFetch(uPalette, ivec2(x + 2, row), 0); }
  vec4 q = vec4(p, 1.); pPos = vec3(dot(r0, q), dot(r1, q), dot(r2, q)); pNor = normalize(vec3(dot(r0.xyz, n), dot(r1.xyz, n), dot(r2.xyz, n)));
}`
/** Replaces three's batching chunk: takes our three numbers out of the matrix and leaves a clean one. */
export const GLSL_BATCH = /* glsl */`
mat4 batchingMatrix = getBatchingMatrix( getIndirectIndex( gl_DrawID ) );
vec3 pInfo = vec3( batchingMatrix[0].w, batchingMatrix[1].w, batchingMatrix[2].w ); batchingMatrix[0].w = batchingMatrix[1].w = batchingMatrix[2].w = 0.;
float pFade = fract( pInfo.z ) / .9; pInfo.z = floor( pInfo.z );
`
const GLSL_LOOK = /* glsl */`
{ int reg = int(aReg.x * 7.96875 + .5), who = int(pInfo.z + .5); vec3 t = texelFetch(uPeople, ivec2(reg, who), 0).rgb;
  if (reg == 0) t = mix(t, texelFetch(uPeople, ivec2(6, who), 0).rgb, aReg.y);
  if (pInfo.y > ${PLAIN}.5) t = texelFetch(uPeople, ivec2(int(pInfo.y - ${PLAIN}. + .5) + 7, who), 0).rgb;
  vPTint = vec4(t, .35 + .65 * aReg.z); vPCol = aCol; vPUv = aUv; vPHair = aReg.y; vPKind = vec3(pInfo.y, float(reg), pFade); }
`

/** Stands in for a photograph until it is there, so that the shader is built only once. */
const flat = (...c: number[]) => { const t = new THREE.DataArrayTexture(new Uint8Array(c), 1, 1, 1); t.needsUpdate = true; return t }
/** People appear and leave as a fine dissolve, never with a pop. */
const FADE = /* glsl */`void pDissolve() { if (vPKind.z < .99 && fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) > vPKind.z) discard; }`

export class Figures {
  people: PersonInfo[] = []; palette!: Record<string, number[]>; mean = 0.35; ready = false
  body!: THREE.BatchedMesh; hair!: THREE.BatchedMesh; pal: THREE.DataTexture; who: THREE.DataTexture; palData: Float32Array; whoData: Float32Array
  /** what people carry: ids per level. pack[kind][person], phones[person], held[what][sex] */
  gear: { pack: (number[] | null)[][]; phones: (number[] | null)[]; held: Record<string, Record<string, number[]>>; ground: (number[] | null)[]; things: Record<string, number[] | null>; locks: number[] | null } = { locks: null, pack: [[], []], phones: [], held: {}, ground: [], things: {} }
  /** geometry ids: geo[person].body[lod] and so on; far = the merged small figure */
  geo: { body: number[]; head: number[]; hair: number[]; far: number; /** The smallest form, only where real people may come (others/mini.ts). */ mini?: number }[] = []
  /** Set before load(): hundreds may be here. */ many = false; private lit = 1e9; private grow: { g: THREE.BufferGeometry; i: number }[] = []
  /** Points and triangles kept free for one smallest form. */ static MINI = { v: 300, t: 200 }
  /** Makes the smallest form of everybody, a few at a time. Only when the visitor can walk already: nothing of this may hold up the start. */
  async small(make: (g: THREE.BufferGeometry) => THREE.BufferGeometry): Promise<void> { for (const { g, i } of this.grow) { const S = make(g); this.geo[i].mini = this.body.addGeometry(S); this.triOf[this.geo[i].mini!] = S.index!.count / 3; await new Promise(r => setTimeout(r, 12)) } this.grow = [] }
  /** Everybody drawn from here on throws no shadow: real people far off, of whom there can be hundreds. */
  dim(): void { this.lit = this.n }
  /** Id of the person the visitor walks around as. */ visitor = -1
  bankUsed = 0; drawn = 0; tris = 0
  private n = 0; private h = 0; private lastN = 0; private lastH = 0; private rows = 0
  private uniforms: Record<string, THREE.IUniform>
  private triOf: number[] = []; private hairTri: number[] = []

  constructor(private ctx: Ctx, public clips: ClipSet) {
    this.palData = new Float32Array(COLS * (ROWS + BANK) * 4); this.pal = new THREE.DataTexture(this.palData, COLS, ROWS + BANK, THREE.RGBAFormat, THREE.FloatType); this.pal.needsUpdate = true; this.pal.name = 'life-palette'
    this.whoData = new Float32Array(SLOTS * PEOPLE * 4).fill(1); this.who = new THREE.DataTexture(this.whoData, SLOTS, PEOPLE, THREE.RGBAFormat, THREE.FloatType); this.who.needsUpdate = true; this.who.name = 'life-people'
    this.uniforms = { uPalette: { value: this.pal }, uPeople: { value: this.who }, uBody: { value: flat(90, 90, 90, 255) }, uHead: { value: flat(120, 95, 80, 255) }, uNorm: { value: flat(128, 128, 217, 255) }, uHair: { value: flat(0, 0, 0, 0) }, uCount: { value: 1 } }
  }

  /** Meshes first (everyone is there in plain colours), then the photographs. */
  async load(progress: (f: number) => void): Promise<void> {
    const A = this.ctx.assets, [meta, z, gm, gz] = await Promise.all([A.json<any>('life/people.json'), A.bin('life/people.bin.z').then(inflate), A.json<any>('life/gear.json'), A.bin('life/gear.bin.z').then(inflate)]); progress(0.4)
    const extra: Geo[] = []; for (const k of gm.pack) for (const n in k) extra.push(...k[n]); for (const n in gm.phones) extra.push(...gm.phones[n]); for (const w in gm.held) for (const x in gm.held[w]) extra.push(...gm.held[w][x]); for (const k of gm.ground) extra.push(...k); for (const w in gm.things) extra.push(...gm.things[w])
    this.people = meta.people; this.palette = meta.palette; this.mean = meta.mean; this.uniforms.uCount.value = this.people.length
    let nv = 0, nt = 0, hv = 0, ht = 0, ng = 0, hg = 0
    for (const p of this.people) for (const [k, l] of Object.entries(p.parts)) for (const g of l) if (k === 'hair') { hv += g.v; ht += g.t; hg++ } else { nv += g.v; nt += g.t; ng++ }
    for (const g of extra) { nv += g.v; nt += g.t } nv += LOCK_V; nt += LOCK_T; if (this.many) { nv += this.people.length * Figures.MINI.v; nt += this.people.length * Figures.MINI.t }
    const solid = this.material(false), strands = this.material(true)
    this.body = new THREE.BatchedMesh(1600, nv, nt * 3, solid); this.hair = new THREE.BatchedMesh(260, hv, ht * 3, strands)
    for (const [m, d] of [[this.body, this.depth(false)], [this.hair, this.depth(true)]] as const) { m.frustumCulled = false; m.perObjectFrustumCulled = false; m.sortObjects = false; m.castShadow = m.receiveShadow = true; m.customDepthMaterial = d }
    this.hair.castShadow = false   // the head already has the volume of the hair; strands would only draw hard bands on it
    this.body.name = 'people'; this.hair.name = 'people-hair'
    if (this.many) { const b = this.body as any, all = b.onBeforeShadow; b.onBeforeShadow = (...a: any[]) => { all.apply(b, a); if (this.lit < this.n) b._multiDrawCount = Math.min(b._multiDrawCount, this.lit) } }
    let t0 = performance.now()
    for (const p of this.people) {
      const ids = { body: [] as number[], head: [] as number[], hair: [] as number[], far: 0 } as Figures['geo'][0]
      for (const [k, l] of Object.entries(p.parts)) for (const g of l) {
        const G = this.geometry(z, g, meta.scale)
        if (k === 'hair') { ids.hair.push(this.hair.addGeometry(G)); this.hairTri.push(g.t) } else { const id = this.body.addGeometry(G); this.triOf.push(g.t); if (k === 'far') { ids.far = id; if (this.many) this.grow.push({ g: G, i: this.geo.length }) } else (ids as any)[k].push(id) }
      }
      this.geo.push(ids); if (performance.now() - t0 > 12) { await new Promise(r => setTimeout(r)); t0 = performance.now() }
    }
    const put = (l?: Geo[]) => l ? l.map(g => { const id = this.body.addGeometry(this.geometry(gz, g, meta.scale)); this.triOf.push(g.t); return id }) : null
    for (const k of [0, 1]) { this.gear.pack[k] = this.people.map(p => put(gm.pack[k][p.name])); await new Promise(r => setTimeout(r)) }
    this.gear.phones = this.people.map(p => put(gm.phones[p.name])); for (const w in gm.held) this.gear.held[w] = { m: put(gm.held[w].m)!, f: put(gm.held[w].f)! }; this.gear.ground = gm.ground.map((l: Geo[]) => put(l)); for (const w in gm.things) this.gear.things[w] = put(gm.things[w])
    { const p = this.people.find(p => p.name === LOOSE); if (p) { await new Promise(r => setTimeout(r)); const id = this.body.addGeometry(locks(this.geometry(z, p.parts.head[0], meta.scale))); this.triOf[id] = LOCK_T; this.gear.locks = [id, id, id] } }
    for (let i = 0; i < 1600; i++) { const id = this.body.addInstance(this.geo[0].far); this.body.setVisibleAt(id, false) }
    for (let i = 0; i < 260; i++) { const id = this.hair.addInstance(0); this.hair.setVisibleAt(id, false) }
    progress(0.7); this.ctx.scene.add(this.body, this.hair); this.ready = true
    void this.textures()
  }
  private async textures(): Promise<void> {
    const A = this.ctx.assets, U = this.uniforms, set = (t: THREE.Texture) => { t.anisotropy = Math.min(4, t.anisotropy); return t }
    // Skin, clothes and hair belong to the first picture, without their finest level (art/materials/stages.mjs). That one and the relief of cloth and faces come behind it, and slide in.
    const get = async (f: string) => { const v = '?v=' + this.stamp, p = `life/low/${f}.ktx2${v}`, down = (A as any).small?.(p) ?? 0, q = (down ? 'first/' : '') + p, s = await stagedArray(this.ctx.renderer, set(await A.ktx2(q)) as THREE.CompressedTexture, 1 + down); (A as any).forget?.(q); return { tex: s.tex, usual: async () => { if (!down) return; const t = await A.ktx2(p); await s.finish(t, 1); t.dispose(); (A as any).forget?.(p) }, more: async () => { const t = await A.ktx2(`life/top/${f}.ktx2${v}`); await s.finish(t); t.dispose(); (A as any).forget?.(`life/top/${f}.ktx2${v}`) } } }
    try {
      const [b, h, s] = await Promise.all([get('body'), get('head'), get('hair')]); U.uBody.value = b.tex; U.uHead.value = h.tex; U.uHair.value = s.tex; this.photos = true
      if ((A as any).small) await behindFirst(this.ctx, 1000); await b.usual(); await h.usual(); await s.usual()
      const n = await get('normal'); U.uNorm.value = n.tex
      // On the lower steps the finest level (23 MB) shows only on somebody within arm's reach: fetched when that happens. ?people=all: at once.
      while (this.ctx.quality === 'low' && this.ctx.flags.get('people') !== 'all' && this.close > 3.4 && (!hero.on || hero.away > 2.2)) await new Promise(r => setTimeout(r, 400))
      await h.more(); await b.more(); await s.more(); await n.more()
    } catch (e) { this.photos = true; console.warn('life: textures', e) }
  }
  /** Metres from the camera to the nearest of the others (crowd.ts). */
  close = 99
  private photos = false; private stamp = 1
  get textured(): boolean { return this.photos }

  private geometry(z: Uint8Array, g: Geo, scale: number): THREE.BufferGeometry {
    const G = new THREE.BufferGeometry(), V = g.v
    const col16 = (at: number, n: number, k: number, out: { [i: number]: number }, f: number) => { const m = n * k, h = at + m; for (let c = 0, q = at; c < k; c++) for (let i = 0, v = 0; i < n; i++, q++) { const u = z[q] | (z[h + (q - at)] << 8); v = (v + ((u >>> 1) ^ -(u & 1))) << 16 >> 16; out[i * k + c] = v * f } }
    const col8 = (at: number, n: number, k: number, out: Int8Array | Uint8Array) => { for (let c = 0, q = at; c < k; c++) for (let i = 0, v = 0; i < n; i++, q++) { const u = z[q]; v = (v + ((u >>> 1) ^ -(u & 1))) & 255; out[i * k + c] = v } }
    const p = new Float32Array(V * 3); col16(g.p, V, 3, p, scale); G.setAttribute('position', new THREE.BufferAttribute(p, 3))
    const n = new Int8Array(V * 3); col8(g.n, V, 3, n); G.setAttribute('normal', new THREE.BufferAttribute(n, 3, true))
    const uv = new Uint16Array(V * 2); if (g.uv !== undefined) { col16(g.uv, V, 2, uv, 1) } G.setAttribute('aUv', new THREE.BufferAttribute(uv, 2, true))
    const j = new Uint8Array(V * 4); col8(g.j, V, 4, j); G.setAttribute('aJoint', new THREE.BufferAttribute(j, 4)); const w = new Uint8Array(V * 4); col8(g.w, V, 4, w); G.setAttribute('aWeight', new THREE.BufferAttribute(w, 4, true))
    const r = new Uint8Array(V * 3); col8(g.r, V, 3, r); G.setAttribute('aReg', new THREE.BufferAttribute(r, 3, true)); const c = new Uint8Array(V * 3).fill(255); if (g.c !== undefined) col8(g.c, V, 3, c); G.setAttribute('aCol', new THREE.BufferAttribute(c, 3, true))
    const I = new Uint16Array(g.t * 3); col16(g.i, g.t * 3, 1, I, 1); G.setIndex(new THREE.BufferAttribute(I, 1)); G.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0.9, 0), 1.2); G.boundingBox = new THREE.Box3(new THREE.Vector3(-1, 0, -1), new THREE.Vector3(1, 2, 1)); return G
  }

  private vertex(s: { vertexShader: string; uniforms: any }, look: boolean): void {
    Object.assign(s.uniforms, this.uniforms)
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 aUv;\n' + GLSL_VERTEX_PARS).replace('#include <batching_vertex>', GLSL_BATCH + `vec3 pAt = position + normal * (abs(pInfo.y - ${PLAIN + 1}.) < .5 ? .006 : 0.);     // a pack sits on the cloth: without this the pullover comes through its straps
#ifdef FA_LIMB
int pRow = int(pInfo.x + .5); vec4 pWas = texelFetch(uPalette, ivec2(${NOTE}, pRow), 0); vPMe = pWas.w; vPOld = vPNew = vec3(0., 0., 1.);
if (vPMe > .5) { pSkin(pAt, normal, pWas.x); vec3 o = vec3(pWas.z * pPos.x + pWas.y * pPos.z, pPos.y, pWas.z * pPos.z - pWas.y * pPos.x), q = (modelMatrix * batchingMatrix * vec4(o, 1.)).xyz + texelFetch(uPalette, ivec2(${NOTE + 1}, pRow), 0).xyz; vPOld = (projectionMatrix * viewMatrix * vec4(q, 1.)).xyw; }
#endif
pSkin(pAt, ${look ? 'normal' : 'vec3(0., 1., 0.)'}, pInfo.x);
${look ? '' : `if (projectionMatrix[0][0] < .05 && texelFetch(uPalette, ivec2(${NOTE + 1}, int(pInfo.x + .5)), 0).w > .5) pPos = vec3(0.);     /* the visitor: only in the innermost shadow map (core/shadows.ts, OWN) */`}
#ifdef FA_LIMB
if (vPMe > .5) vPNew = (projectionMatrix * viewMatrix * modelMatrix * batchingMatrix * vec4(pPos, 1.)).xyw;
#endif
` + GLSL_LOOK)
      .replace('#include <beginnormal_vertex>', 'vec3 objectNormal = pNor;').replace('#include <begin_vertex>', 'vec3 transformed = pPos;')
  }
  private material(hair: boolean): THREE.Material {
    const m = new THREE.MeshStandardMaterial({ roughness: 0.9, metalness: 0, side: hair ? THREE.DoubleSide : THREE.FrontSide }); m.name = hair ? 'people-hair' : 'people'; m.defines = { ...(m.defines ?? {}), FA_LIMB: 1, PHOTO: 1 }; if (hair) { m.alphaTest = 0.38; m.alphaToCoverage = true }
    m.onBeforeCompile = s => {
      this.vertex(s, true)
      // the normal must exist before begin_vertex runs, and batching_vertex comes after beginnormal in the standard shader only for morphs, so make sure of the order
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
        #ifdef PHOTO
          uniform highp sampler2DArray ${hair ? 'uHair' : 'uBody, uHead, uNorm'}; uniform float uCount;
        #endif
        varying vec2 vPUv; varying vec4 vPTint; varying vec3 vPCol; varying float vPHair; flat varying vec3 vPKind; float pRough; flat varying float vPMe; varying vec3 vPOld, vPNew;
        ${MOTION_CODE}
        float pLimb() { return motionCode((vPOld.xy / vPOld.z - vPNew.xy / vPNew.z) * .5); }
        ${FADE}
        vec3 pLin(vec3 c) { return mix(c / 12.92, pow((c + .055) / 1.055, vec3(2.4)), step(.04045, c)); }
        mat3 pFrame(vec3 eye, vec3 N, vec2 uv) { vec3 q0 = dFdx(eye), q1 = dFdy(eye); vec2 a = dFdx(uv), b = dFdy(uv); vec3 q1p = cross(q1, N), q0p = cross(N, q0); vec3 T = q1p * a.x + q0p * b.x, B = q1p * a.y + q0p * b.y; float d = max(dot(T, T), dot(B, B)), k = d == 0. ? 0. : inversesqrt(d); return mat3(T * k, B * k, N); }`)
      s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', (hair ? `
        pRough = .8;
        #ifdef PHOTO
          { vec4 t = texture(uHair, vec3(vPUv, vPKind.x)); diffuseColor = vec4(t.rgb * vPTint.rgb, t.a); }
        #else
          diffuseColor.rgb = vPTint.rgb * .08;
        #endif` : `
        pRough = .85; vec3 pN = vec3(0., 0., 1.);
        if (vPKind.x > ${PLAIN - 1}.) { diffuseColor.rgb = pLin(vPCol) * vPTint.rgb; if (vPKind.x > ${PLAIN}.5) { vec2 q = vPUv * 1.2 * 520., f = fwidth(q); float k = 1. - smoothstep(.25, .8, max(f.x, f.y)); diffuseColor.rgb *= 1. + k * .22 * (sin(q.x * 3.14159) * sin(q.y * 3.14159)); pRough = vPCol.r < .36 ? .35 : .82; } }
        #ifdef PHOTO
        else { bool head = vPKind.x > ${HEAD - 1}.5; float l = head ? vPKind.x - ${HEAD}. : vPKind.x; vec3 n = texture(uNorm, vec3(vPUv, head ? l + uCount : l)).xyz;
          diffuseColor.rgb = (head ? texture(uHead, vec3(vPUv, l)).rgb : texture(uBody, vec3(vPUv, l)).rgb) * vPTint.rgb; pN = vec3(n.xy * 2. - 1., 0.); pN.z = sqrt(max(.05, 1. - dot(pN.xy, pN.xy))); pN.y = -pN.y; pRough = n.z; if (head) pRough = mix(pRough, .95, vPHair); if (vPKind.y > 6.5) pRough = .12; }
        #else
        else diffuseColor.rgb = vPTint.rgb * .35;
        #endif`))
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = pRough;')
        .replace('#include <normal_fragment_begin>', hair ? 'float faceDirection = 1.; vec3 normal = normalize(vNormal); vec3 nonPerturbedNormal = normal;' : '#include <normal_fragment_begin>\n#ifdef PHOTO\nif (vPKind.x < ' + (PLAIN - 1) + '.) normal = normalize(pFrame(-vViewPosition, normal, vPUv) * pN);\n#endif')
        .replace('#include <aomap_fragment>', '#include <aomap_fragment>\n// A lit walk throws the light of its lamp back at whoever stands on it: most on what looks down, a good part on every side.\nif (faLampOn.w > .5) { vec3 e = faLampPart + faLampsLeaf(vFaPos) * (1. - .6 * inverseTransformDirection(normal, viewMatrix).y); float l = dot(e, vec3(.2126, .7152, .0722)) / 3.; reflectedLight.indirectDiffuse += (e * inversesqrt(1. + l * l) - faLampPart) * BRDF_Lambert(material.diffuseColor); }      // right under a lamp it is held, as on leaves: a red sweater is not a neon sign\nreflectedLight.indirectDiffuse *= vPTint.a; reflectedLight.indirectSpecular *= vPTint.a;\npDissolve();     // last: after a discard, derivatives and mip levels of the pixels next to it are undefined')
    }
    m.customProgramCacheKey = () => 'people' + +hair + (m.defines as any).PHOTO
    return this.ctx.shade(m, { snow: 0, wet: 0.25, moves: -1 })
  }
  private depth(hair: boolean): THREE.Material {
    const m = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, side: hair ? THREE.DoubleSide : THREE.FrontSide }); m.name = 'people-depth' + +hair; m.defines = { PHOTO: 1 }
    m.onBeforeCompile = s => { this.vertex(s, false); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vPUv; flat varying vec3 vPKind;\n' + FADE + '\n#ifdef PHOTO\nuniform highp sampler2DArray uHair;\n#endif').replace('#include <map_fragment>', (hair ? '\n#ifdef PHOTO\nif (texture(uHair, vec3(vPUv, vPKind.x)).a < .4) discard;\n#endif\n' : '') + 'pDissolve();') }
    m.customProgramCacheKey = () => 'people-depth' + +hair + (m.defines as any).PHOTO
    return m
  }

  /** Pose and place of everybody near, as in the last picture. The antialiasing needs to know where each point of a body came from. */
  private past = new Map<number, { pose: Float32Array; x: number; y: number; z: number; yaw: number; at: number }>(); private tick = 0
  /** Puts last picture's pose into a row of its own and notes, at the end of this pose's row, where it is and how far the person went. */
  private remember(id: number, row: number, x: number, y: number, z: number, yaw: number): void {
    const n = COLS * 4, D = this.palData, o = row * n + NOTE * 4; let p = this.past.get(id); if (!p) this.past.set(id, p = { pose: new Float32Array(n), x, y, z, yaw, at: -9 })
    const now = D.slice(row * n, row * n + n), dx = p.x - x, dy = p.y - y, dz = p.z - z
    if (p.at === this.tick - 1 && this.rows < ROWS && dx * dx + dy * dy + dz * dz < 4) { const r = this.rows++, t = p.yaw - yaw; D.set(p.pose, r * n); D[r * n + NOTE * 4 + 3] = 0; D[o] = r; D[o + 1] = Math.sin(t); D[o + 2] = Math.cos(t); D[o + 3] = 1; D[o + 4] = dx; D[o + 5] = dy; D[o + 6] = dz }
    p.pose = now; p.x = x; p.y = y; p.z = z; p.yaw = yaw; p.at = this.tick
  }
  /** Stores a pose for the far crowd and returns its row. */
  store(p: Pose): number { const r = ROWS + this.bankUsed++; if (this.bankUsed > BANK) throw new Error('life: pose bank is full'); write(p, this.palData, r * COLS * 4, this.clips.count); this.pal.needsUpdate = true; return r }

  // --- one frame
  begin(): void { this.tick++; if (this.tick % 600 === 0) for (const [k, p] of this.past) if (p.at < this.tick - 2) this.past.delete(k); this.n = this.h = this.rows = 0; this.lit = 1e9; this.tris = 0 }
  /** Puts a pose into a fresh row for this frame. -1 when there is no room. */
  row(p: Pose, bones: number): number { if (this.rows >= ROWS) return -1; const r = this.rows++; write(p, this.palData, r * COLS * 4, bones); this.palData[(r * COLS + NOTE) * 4 + 3] = 0; return r }
  /** One part: geometry id in the solid batch. (c, s) = scale times cosine and sine of the heading. */
  part(id: number, x: number, y: number, z: number, c: number, s: number, k: number, row: number, layer: number, person: number, fade = 1): void {
    if (this.n >= 1600) return
    const i = this.n++, b = this.body as any, m = b._matricesTexture.image.data as Float32Array, o = i * 16
    m[o] = c; m[o + 1] = 0; m[o + 2] = -s; m[o + 3] = row; m[o + 4] = 0; m[o + 5] = k; m[o + 6] = 0; m[o + 7] = layer; m[o + 8] = s; m[o + 9] = 0; m[o + 10] = c; m[o + 11] = person + fade * .9; m[o + 12] = x; m[o + 13] = y; m[o + 14] = z; m[o + 15] = 1
    if (b._instanceInfo[i].geometryIndex !== id) this.body.setGeometryIdAt(i, id); this.tris += this.triOf[id] ?? 0
  }
  strands(id: number, x: number, y: number, z: number, c: number, s: number, k: number, row: number, layer: number, person: number, fade = 1): void {
    if (this.h >= 260) return
    const i = this.h++, b = this.hair as any, m = b._matricesTexture.image.data as Float32Array, o = i * 16
    m[o] = c; m[o + 1] = 0; m[o + 2] = -s; m[o + 3] = row; m[o + 4] = 0; m[o + 5] = k; m[o + 6] = 0; m[o + 7] = layer; m[o + 8] = s; m[o + 9] = 0; m[o + 10] = c; m[o + 11] = person + fade * .9; m[o + 12] = x; m[o + 13] = y; m[o + 14] = z; m[o + 15] = 1
    if (b._instanceInfo[i].geometryIndex !== id) this.hair.setGeometryIdAt(i, id); this.tris += this.hairTri[id] ?? 0
  }
  copy(person: number, from: number, to: number): void { const o = person * SLOTS * 4; this.whoData.copyWithin(o + to * 4, o + from * 4, o + from * 4 + 3) }
  /** A thing somebody carries, coloured by one of the slots. */
  item(ids: number[] | null | undefined, slot: Slot, lod: number, x: number, y: number, z: number, yaw: number, scale: number, row: number, person: number, fade = 1): void { if (ids) this.part(ids[Math.min(lod, 2)], x, y, z, Math.cos(yaw) * scale, Math.sin(yaw) * scale, scale, row, PLAIN + 1 + slot - Slot.pack, person, fade) }
  /** A whole person. lod 0..2 near, 3 far, 4 smallest. */
  person(who: number, lod: number, x: number, y: number, z: number, yaw: number, scale: number, row: number, person: number, fade = 1, clothes = who, dressed = person): void {      // clothes: whose body and clothes this head wears, coloured by the row of `dressed`
    const g = this.geo[who], p = this.people[who], c = Math.cos(yaw) * scale, s = Math.sin(yaw) * scale
    if (lod > 2) { this.part(lod > 3 ? g.mini ?? g.far : g.far, x, y, z, c, s, scale, row, PLAIN, person, fade); return }
    if (row < ROWS) { this.remember(person, row, x, y, z, yaw); this.palData[(row * COLS + NOTE + 1) * 4 + 3] = person === this.visitor ? 1 : 0 }
    this.part(this.geo[clothes].body[lod], x, y, z, c, s, scale, row, this.people[clothes].layer, dressed, fade); this.part(g.head[lod], x, y, z, c, s, scale, row, HEAD + p.layer, person, fade)
    if (g.hair.length) this.strands(g.hair[lod], x, y, z, c, s, scale, row, p.hairLayer, person, fade)
  }
  end(): void {
    for (let i = this.lastN; i < this.n; i++) this.body.setVisibleAt(i, true); for (let i = this.n; i < this.lastN; i++) this.body.setVisibleAt(i, false); this.lastN = this.n
    for (let i = this.lastH; i < this.h; i++) this.hair.setVisibleAt(i, true); for (let i = this.h; i < this.lastH; i++) this.hair.setVisibleAt(i, false); this.lastH = this.h
    ;(this.body as any)._matricesTexture.needsUpdate = true; (this.hair as any)._matricesTexture.needsUpdate = true
    this.upload()
    this.drawn = this.n
  }
  /** Sends the rows of this frame in one call. three.js would send them one by one. */
  private upload(): void {
    const R = this.ctx.renderer, t = (R.properties.get(this.pal) as any).__webglTexture as WebGLTexture | undefined; if (!t || this.pal.version !== (this.pal as any)._sent) { (this.pal as any)._sent = this.pal.version; return }
    if (!this.rows) return
    const gl = R.getContext() as WebGL2RenderingContext, st = R.state as any
    st.activeTexture(gl.TEXTURE0); st.bindTexture(gl.TEXTURE_2D, t); st.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); st.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); st.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); st.pixelStorei(gl.UNPACK_ALIGNMENT, 4)
    st.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, COLS, this.rows, gl.RGBA, gl.FLOAT, this.palData.subarray(0, this.rows * COLS * 4))
  }
  /** What a region of a person is multiplied by now. */
  tone(person: number, reg: number): number[] { const o = (person * SLOTS + reg) * 4; return [this.whoData[o], this.whoData[o + 1], this.whoData[o + 2]] }
  /** Colours of one person, linear reflectance multipliers per region. */
  tint(person: number, reg: number, c: ArrayLike<number>, k = 1): void { const o = (person * SLOTS + reg) * 4; for (let i = 0; i < 3; i++) this.whoData[o + i] = c[i] * k; this.who.needsUpdate = true }
}
