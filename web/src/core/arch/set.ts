// The material arrays, shared by buildings, bridges, rock and ground: loading, uniforms, and the GLSL that reads them.
import * as THREE from 'three'
import type { Ctx } from '../types'
import { ARCH_N, MATERIALS, tables } from './table'
import { noiseTexture, plainArrays, standInArrays } from './standin'
import { putLayers, sendLayers, shareTables } from '../uploads'
import { watchMaterials } from './near'

/** Everything a shader needs to look a material up. Needs `common` before it. Three texture arrays and one small noise texture. */
export const MATERIAL_GLSL = /* glsl */`
#ifndef ARCH_MATERIAL_GLSL
#define ARCH_MATERIAL_GLSL
uniform highp sampler2DArray uMatColor, uMatNormal, uMatOrh;
uniform sampler2D uArchNoise;             // R clouds, G tall streaks, B blotches, A grain; evenly spread 0..1, 256 px, repeats
uniform vec4 uMatA[${ARCH_N}];            // tile u, tile v, relief in metres, first layer
uniform float uSharp;                     // the scene is drawn smaller than the picture: read textures as finely as the picture shows them
uniform vec4 uMatB[${ARCH_N}];            // roughness, metalness, variants (0 jointless, 1 one tile, 4 edge-matched), module
uniform vec4 uMatSoft[${ARCH_N / 4}];     // four materials each: finest mip level that is on the card yet, 0 when all of it is
uniform float uMatWait;                   // 0 once every material is complete
/** The finest level material id may show. It slides to 0 when its file has come in. */
float archSoft(int id) { return uMatWait > 0. ? uMatSoft[id / 4][id % 4] : 0.; }
/** Widens screen derivatives (in tiles) so that nothing finer than that level is read. */
void archWait(int id, inout vec2 dx, inout vec2 dy) { float l = archSoft(id); if (l > 0.) { float k = exp2(l) / 1024. / max(min(length(dx), length(dy)), 1e-7); if (k > 1.) { dx *= min(k, 1e4); dy *= min(k, 1e4); } } }
struct Mat { vec3 color; vec3 normal; float ao, rough, height, metal, share; };

vec3 archRnd(ivec3 k) {                   // three even random numbers for a cell
  uvec3 v = uvec3(k + 32768) * 1664525u + 1013904223u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; v ^= v >> 16u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
  return vec3(v) / 4294967295.;
}
/** Metres on the surface to array coordinates. Rows of tiles are shifted sideways, and tiles with variants are laid like dominoes, so a long wall never repeats. */
vec3 archTile(int id, vec2 m, float lod) {
  vec4 a = uMatA[id], b = uMatB[id]; vec2 q = m / a.xy; float row = floor(q.y), s = archRnd(ivec3(int(row), id, 7)).x;
  if (b.w > 0.) s = floor(s * a.x / b.w) * b.w / a.x;
  q.x += s; float layer = a.w;
  if (b.z > 3.5) {
    int c = int(floor(q.x)), r = int(row), l = int(archRnd(ivec3(c, r, id)).y > .5), e = int(archRnd(ivec3(c + 1, r, id)).y > .5);
    layer += l == 0 ? float(e) : float(3 - e);   // left and right edges 0-0, 0-1, 1-1, 1-0
    float edge = min(.5, .5 * exp2(lod) / float(textureSize(uMatOrh, 0).x)); q.x = float(c) + clamp(q.x - float(c), edge, 1. - edge);   // the neighbour is another layer: never filter round to the far side of this one
  }
  return vec3(q, layer);
}
vec3 archUnpackNormal(vec2 n) { n = n * 2. - 1.; return vec3(n, sqrt(max(1. - dot(n, n), .0025))); }

/** m: metres on the surface, dx and dy: its screen derivatives. */
Mat matSampleGrad(int id, vec2 m, vec2 dx, vec2 dy) {
  vec4 a = uMatA[id], b = uMatB[id]; dx *= uSharp / a.xy; dy *= uSharp / a.xy; archWait(id, dx, dy); Mat o; vec4 c; vec3 n, p;
  if (b.z > .5) {
    vec2 px = max(abs(dx), abs(dy)); vec3 t = archTile(id, m, max(0., log2(max(px.x, px.y) * float(textureSize(uMatOrh, 0).x))));
    c = textureGrad(uMatColor, t, dx, dy); n = textureGrad(uMatNormal, t, dx, dy).xyz; p = textureGrad(uMatOrh, t, dx, dy).xyz;
  } else {                                // no joints: slide between shifted copies, led by a slow noise
    vec2 q = m / a.xy; float k = texture2D(uArchNoise, q * .11).r * 7., i = floor(k), f = smoothstep(.25, .75, k - i);
    vec3 t0 = vec3(q + fract(vec2(.754877, .569840) * i), a.w), t1 = vec3(q + fract(vec2(.754877, .569840) * (i + 1.)), a.w);
    c = mix(textureGrad(uMatColor, t0, dx, dy), textureGrad(uMatColor, t1, dx, dy), f); n = mix(textureGrad(uMatNormal, t0, dx, dy).xyz, textureGrad(uMatNormal, t1, dx, dy).xyz, f); p = mix(textureGrad(uMatOrh, t0, dx, dy).xyz, textureGrad(uMatOrh, t1, dx, dy).xyz, f);
  }
  o.color = c.rgb; o.share = c.a; o.normal = archUnpackNormal(n.xy); o.ao = p.x; o.rough = p.y; o.height = p.z; o.metal = b.y;
  return o;
}
/** The simple way in: fragment stage only. Colour is linear, normal in the frame of (u, v, outwards). */
Mat matSample(int id, vec2 m) { return matSampleGrad(id, m, dFdx(m), dFdy(m)); }
#endif
`

export interface MaterialSet {
  /** Share these objects with every material that uses MATERIAL_GLSL. Textures are swapped in place when better ones arrive. */
  uniforms: Record<string, THREE.IUniform>
  /** 'stand-in' until the real arrays are in. */
  source: string
  /** True when the height map is the blue channel of the normal array. */
  tall: boolean
  /** Settles when the best arrays that exist are in. */
  ready: Promise<void>
}

const sets = new WeakMap<object, MaterialSet>()
interface Manifest { version: number; size: number; layers: number; height?: 'normal' | 'orh'; files: Record<'color' | 'normal' | 'orh', string[]>; materials: Record<string, { layer: number; variants: number }> }

/** One set per page. Never rejects: without files it stays with flat stand-ins of the right scale and mean colour. */
export function getMaterialSet(ctx: Ctx): MaterialSet {
  const known = sets.get(ctx.renderer); if (known) return known
  const t = tables(), s = plainArrays()
  const set: MaterialSet = {
    source: 'stand-in', tall: false, ready: Promise.resolve(),
    uniforms: { uMatColor: { value: s.color }, uMatNormal: { value: s.normal }, uMatOrh: { value: s.orh }, uArchNoise: { value: noiseTexture() }, uSharp: ctx.globals.uSharp, uMatA: { value: t.A }, uMatB: { value: t.B }, uMatC: { value: t.C }, uMatD: { value: t.D }, uMatSoft: { value: Array.from({ length: ARCH_N / 4 }, () => new THREE.Vector4(0, 0, 0, 0)) }, uMatWait: { value: 0 } },
  }
  sets.set(ctx.renderer, set); shareTables(set.uniforms)
  set.ready = load(ctx, set).catch(e => {
    console.warn('arch: stand-in textures only,', e.message); if (set.uniforms.uMatColor.value !== s.color) return
    const f = standInArrays(); for (const x of [s.color, s.normal, s.orh]) x.dispose(); set.uniforms.uMatColor.value = f.color; set.uniforms.uMatNormal.value = f.normal; set.uniforms.uMatOrh.value = f.orh
  })
  return set
}

/** Coarse arrays first, then the full ones, all three swapped in the same frame together with the layer numbers. */
async function load(ctx: Ctx, set: MaterialSet): Promise<void> {
  const [m, packs] = await Promise.all([ctx.assets.json<Manifest>('tex/arrays.json'), ctx.assets.json<Packs>('tex/packs.json').catch(() => null)])
  if (packs && packs.version === m.version) return byMaterial(ctx, set, m, packs)
  // No packs, or older than the arrays (art/materials/split.mjs has not run): the big files in one piece
  const u = set.uniforms, steps = Math.max(...Object.values(m.files).map(f => f.length)), lean = ctx.quality === 'low' || ctx.quality === 'medium'
  for (let i = 0; i < steps; i++) {
    const names = (['color', 'normal', 'orh'] as const).map(k => m.files[k][Math.min(i, m.files[k].length - 1)])
    const [c, n, o] = await Promise.all(names.map(f => ctx.assets.ktx2(`${f}${f.includes('?') ? '' : `?v=${m.version}`}`)))
    // Small machines: relief, occlusion and roughness at half size, colour stays full. Decided once, from the level the page begins with. Never stop at the coarse files: a page that begins low would keep them for good.
    if (lean) for (const x of [n, o]) if (x.mipmaps!.length > 9) { x.mipmaps = x.mipmaps!.slice(1) as any; const q = x.image as any; q.width >>= 1; q.height >>= 1 }
    for (const x of [c, n, o]) { x.wrapS = x.wrapT = THREE.RepeatWrapping; x.minFilter = THREE.LinearMipmapLinearFilter; x.magFilter = THREE.LinearFilter; x.needsUpdate = true }
    c.colorSpace = THREE.SRGBColorSpace; n.colorSpace = o.colorSpace = THREE.NoColorSpace; c.anisotropy = 8; n.anisotropy = 4; o.anisotropy = 2
    // 170 to 450 MB in one go stop the picture for a third of a second.
    { const w = ctx.assets as any; if (w.pending !== undefined) w.pending++; try { for (const x of [c, n, o]) await sendLayers(ctx.renderer, x, 2) } finally { if (w.pending !== undefined) w.pending-- } }
    const old = [u.uMatColor.value, u.uMatNormal.value, u.uMatOrh.value] as THREE.Texture[]
    u.uMatColor.value = c; u.uMatNormal.value = n; u.uMatOrh.value = o; for (const x of old) x.dispose()
    for (const q of MATERIALS) { const e = m.materials[q.name]; if (!e) { console.warn(`arch: no texture for ${q.name}`); continue } u.uMatA.value[q.id].w = e.layer; u.uMatB.value[q.id].z = !q.joints ? 0 : e.variants < 4 ? 1 : 4 }   // the choice of variants must stay as it is: art/materials/layout.py repeats it, and models put real stones on these joints
    set.source = names[0]; set.tall = m.height === 'normal'
  }
}

/** So many materials cover the ground and the walls one sees from the start (packs.json, order). */
const IN_VIEW = 14
interface Packs { version: number; order: string[] }
type Arr = THREE.CompressedArrayTexture
/** The coarse arrays first. Then one small file per material, nearest to the visitor first, each going sharp by itself while one walks. */
async function byMaterial(ctx: Ctx, set: MaterialSet, m: Manifest, packs: Packs): Promise<void> {
  const u = set.uniforms, r = ctx.renderer, A = ctx.assets, kinds = ['color', 'normal', 'orh'] as const, v = `?v=${m.version}`
  // The coarse files are 256 wide: two levels below full colour, one below the relief, which is kept at 512. For the first picture there are smaller ones still (gen/first, art/materials/first.mjs): the real ones follow behind it.
  const tiny = ctx.flags.get('first') === '0' ? null : await Promise.all(kinds.map(k => A.ktx2('first/' + m.files[k][0] + v))).catch(() => null) as Arr[] | null, low = tiny ?? await Promise.all(kinds.map(k => A.ktx2(m.files[k][0] + v))) as Arr[], drop = low.map((t, i) => Math.round(Math.log2((i ? 512 : 1024) / (t.image as any).width))), coarsest = drop[0]
  const full = low.map((t, i) => {
    const W = (t.image as any).width << drop[i], mips: any[] = []; for (let w = W; w >= 1; w >>= 1) mips.push({ data: new Uint8Array(0), width: w, height: w })
    const x = new THREE.CompressedArrayTexture(mips, W, W, (t.image as any).depth, t.format as THREE.CompressedPixelFormat, t.type); x.name = 'walls ' + kinds[i]; x.wrapS = x.wrapT = THREE.RepeatWrapping; x.minFilter = THREE.LinearMipmapLinearFilter; x.magFilter = THREE.LinearFilter; x.colorSpace = i ? THREE.NoColorSpace : THREE.SRGBColorSpace; x.anisotropy = [8, 4, 2][i]
    x.source.dataReady = false; x.needsUpdate = true; r.initTexture(x); return x      // room on the card for everything, nothing in it yet
  })
  const put = (to: Arr, t: THREE.Texture, layer: number, off: number) => putLayers(r, to, t, layer, off)
  for (let i = 0; i < 3; i++) await put(full[i], low[i], 0, drop[i])
  for (const k of kinds) (A as any).forget?.((tiny ? 'first/' : '') + m.files[k][0] + v)      // the page's copy may go
  const soft = u.uMatSoft.value as THREE.Vector4[], id = (n: string) => MATERIALS.find(q => q.name === n)?.id ?? -1; for (const q of MATERIALS) if (m.materials[q.name]) soft[q.id >> 2].setComponent(q.id & 3, coarsest); u.uMatWait.value = 1
  const old = [u.uMatColor.value, u.uMatNormal.value, u.uMatOrh.value] as THREE.Texture[]; u.uMatColor.value = full[0]; u.uMatNormal.value = full[1]; u.uMatOrh.value = full[2]; for (const x of old) x.dispose()
  for (const q of MATERIALS) { const e = m.materials[q.name]; if (!e) { console.warn(`arch: no texture for ${q.name}`); continue } u.uMatA.value[q.id].w = e.layer; u.uMatB.value[q.id].z = !q.joints ? 0 : e.variants < 4 ? 1 : 4 }
  set.source = m.files.color[0]; set.tall = false
  // Behind the first picture, four at a time.
  // The first ones for everybody; the others when something that is made of them comes near (near.ts). ?walls=all: everything at once, as before.
  const every = new URLSearchParams(location.search).get('walls') === 'all', known = packs.order.filter(n => m.materials[n]), list = every ? known.slice() : known.slice(0, IN_VIEW), first = new Set(list), soften = async (k: number, to = 0) => { const t0 = performance.now(), from = soft[k >> 2].getComponent(k & 3); for (;;) { const a = Math.min(1, (performance.now() - t0) / 1200), e = 1 - a * a * (3 - 2 * a); if (to && going.has(k)) return; soft[k >> 2].setComponent(k & 3, to + (from - to) * e); if (a >= 1) return; await new Promise(z => requestAnimationFrame(z)) } }
  let done = 0; const going = new Set<number>()      // on their way to full sharpness
  /** The 256 wide copy for everything, once the walls in view are sharp. */
  const second = async () => {
    for (let i = 0; i < 3; i++) { const f = m.files[kinds[i]][0] + v, t = await A.ktx2(f) as Arr; await put(full[i], t, 0, i ? 1 : 2); (A as any).forget?.(f); t.dispose() }
    await Promise.all(MATERIALS.filter(q => m.materials[q.name] && !going.has(q.id) && soft[q.id >> 2].getComponent(q.id & 3) > 2).map(q => soften(q.id, 2)))
  }
  const one = async (n: string) => {
    const buf = await A.bin(`tex/w/${n}.bin${v}`), h = new Uint32Array(buf.slice(0, 12)); let o = 16; const parts = await Promise.all(kinds.map((_, i) => { const b = buf.slice(o, o + h[i]); o += h[i]; return (A as any).parseKtx2(b) as Promise<THREE.CompressedTexture> })), k = id(n)
    if (parts.some((t, i) => t.format !== full[i].format)) throw new Error(n + ': another format than the coarse array')
    for (let i = 0; i < 3; i++) await put(full[i], parts[i], m.materials[n].layer, 0); if (k >= 0) { going.add(k); await soften(k) } performance.mark('walls sharp: ' + n); if (++done === IN_VIEW) { performance.mark('walls in view'); (A as any).wallsDone?.() }
  }
  const asked: { n: string; d: number }[] = []; let busy = 0, open = false
  const get = async (n: string) => { await one(n).catch(e => console.warn('arch: ' + e.message)); watch?.done(id(n)); if (soft.every(q => q.x + q.y + q.z + q.w === 0)) u.uMatWait.value = 0 }
  const more = () => { while (open && busy < 4 && asked.length) { asked.sort((a, b) => a.d - b.d); busy++; void get(asked.shift()!.n).finally(() => { busy--; if (!busy && !asked.length) watch?.calm(); more() }) } }
  const watch = every ? null : watchMaterials(ctx, (i, d) => { const n = MATERIALS[i].name; if (first.has(n)) return; if (known.includes(n)) { asked.push({ n, d }); more() } else queueMicrotask(() => watch?.done(i)) })
  const work = async () => { for (;;) { const n = list.shift(); if (!n) return; await get(n) } }
  await Promise.all([work(), work(), work(), work()]); (A as any).wallsDone?.(); if (tiny) await second().catch(e => console.warn('arch: ' + e.message)); open = true; more(); set.source = m.files.color.at(-1)!
}
