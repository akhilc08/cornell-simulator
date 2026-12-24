// Tiles of small things around the eye: blades, fallen leaves, clover, flowers. Nothing is stored per thing. The vertex shader works each one out
// from its number and its tile, so it always stands in the same spot in the world. Layers thin out with distance.
import * as THREE from 'three'
import type { Ctx, ShadeOptions } from '../../core/types'
import { CLASS, type GroundData } from '../terrain/ground-data'
import { WINDOW_GLSL, type GroundWindow } from './grass-window'

export interface Layer { tile: number; side: number; per: number; r0: number; r1: number; /** only on this ground, bits from MASK; default: everything the field grows on */ mask?: number }
/** What one draw call holds: some layers, drawn with one shape. */
export interface Part { layers: number[]; /** which of the shapes in the index */ shape: number; /** for tiles nearer than FINE only (true), beyond it only (false), or for all */ near?: boolean; /** its first so many layers cast shadows, with `shadowShape` */ shadow?: number }
export interface Shapes { pos: Float32Array; index: Uint16Array; /** first index and number of indices of every shape; things follow one another in each */ at: [number, number][] }
export interface FieldSpec {
  name: string
  /** tile size in metres, things along its side, things per cell, fades out between r0 and r1 metres. At most 9. */
  layers: Layer[]
  parts: Part[]
  /** things in one instance: a tile is drawn as so many instances as it has living things for. Position attribute = (number within the instance, two free values). */
  chunk: number
  shapes: (chunk: number) => Shapes
  /** the shape that is drawn into the shadow maps */
  shadowShape: number
  /** which ground it needs, bits from MASK */
  mask: number
  /** living things of a tile are those with rank < alive / this */
  dying: number
  vertPars?: string; vert: string; fragPars?: string; fragColor: string; fragNormal?: string
  uniforms?: Record<string, THREE.IUniform>
  material?: THREE.MeshLambertMaterialParameters
  shade?: ShadeOptions
  /** share of the things that is enough for the shadow pass */
  shadowShare?: number
  /** on slower steps the first two layers are thinned out by `share` */
  thin?: boolean
  /** fragment code for the shadow pass, for things with a cut-out */
  depthFrag?: string
  order?: number
}
/** With a long lens every range grows, up to this factor. */
const LONG = 2.5
export const MASK = { lawn: 1, rough: 2, meadow: 4, woods: 8, hard: 16, bed: 32 } as const
const BIT: number[] = []
for (const [k, v] of Object.entries({ lawn: 1, green: 1, rough: 2, meadow: 4, woodland: 8, dirt: 8, bed: 32, concrete: 16, asphaltpath: 16, brick: 16, bluestone: 16, paver: 16, gravel: 16, road: 16, parking: 16, steps: 16 })) BIT[(CLASS as any)[k]] = v

/** This close to the eye nothing is thinned out, whatever the level: these are the blades one sees one by one. Metres. */
const NEAR = 5.5
/** Up to this size of a pixel (metres, at the thing) shapes are drawn in full; from MELT on they change, and at FINE they have become the simple shape, so that the exchange is exact. */
const FINE = .002, MELT = .0013
const PARS = /* glsl */`
#define NEAR_M ${NEAR.toFixed(1)}
#define LAY (int(iTile.w) & 15)
#define uLayer uLayers[LAY]
#define uFade uFades[LAY]
/* 0: the full shape, 1: the simple one */
#define SIMPLER(px) (iTile.w > 15.5 ? 1. : smoothstep(${MELT}, ${FINE}, px))
${WINDOW_GLSL}
attribute vec4 iTile; /* column and row of the tile, first thing, layer (+ 16: simple shape) */
uniform vec2 uOrigin; uniform vec4 uLayers[9], uFades[9]; uniform float uTime, uPx, uLens, uSnow; uniform vec2 uReach; /* how fast ranges shrink beyond the first metres, share of the near things that is drawn */ uniform vec3 uWind, uEye; uniform vec4 uSeason;
float reachOf(float d) { return min(d, NEAR_M) + max(d - NEAR_M, 0.) * uReach.x; }
uvec3 pcg3(uvec3 v) { v = v * 1664525u + 1013904223u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; v ^= v >> 16u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; return v; }
vec3 h3(ivec2 c, int i, int s) { return vec3(pcg3(uvec3(uint(c.x + 40000), uint(c.y + 40000), uint(i * 16 + s)))) * (1. / 4294967296.); }
/* Which cell of the tile the i-th thing stands in: every cell once, in an order that looks random, so that a tile with half of its things has gaps and clumps like a lawn. */
ivec2 cellOf(ivec2 tc, int i, int lay) {
  int n = int(uLayer.y), c = int((uint(i) * uint(uFade.z) + uint(h3(tc, 3, lay).x * 4096.)) % uint(n * n)), y = c / n, x = (c % n + int(h3(tc, 100 + y, lay).x * float(n))) % n;
  y = (y + int(h3(tc, 200 + x, lay).x * float(n))) % n; return ivec2((x + int(h3(tc, 300 + y, lay).x * float(n))) % n, y);
}
/* Smooth noise out of a picture that repeats after 256 cells, one lookup each. Worked out from hashes it took 28 of them for every corner of every blade: most of what the lawn cost on an M5. */
uniform sampler2D tNoise4;
#ifdef OLD_WAY /* only for ?measure=1, to compare */
float wN1(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); ivec2 q = ivec2(i); return mix(mix(h3(q, 7, 1).x, h3(q + ivec2(1, 0), 7, 1).x, f.x), mix(h3(q + ivec2(0, 1), 7, 1).x, h3(q + ivec2(1, 1), 7, 1).x, f.x), f.y); }
vec4 wNoise4(vec2 p) { float a = wN1(p); return vec4(a, wN1(p), wN1(p + 42.), a); }
float wNoise(vec2 p) { return wN1(p); }
#else
vec4 wNoise4(vec2 p) { vec2 i = floor(p), f = p - i; return textureLod(tNoise4, (i + f * f * (3. - 2. * f) + .5) * (1. / 256.), 0.); }
float wNoise(vec2 p) { return wNoise4(p).x; }
#endif
`

/** Which kinds of ground lie in each 4 m square. */
export class GroundSummary {
  readonly w: number
  readonly h: number
  readonly bits: Uint8Array
  constructor(readonly g: GroundData) {
    const si = g.surfaceInfo, w = this.w = Math.ceil(si.w / 8), h = this.h = Math.ceil(si.h / 8), S = this.bits = new Uint8Array(w * h), C = g.classes
    for (let j = 0; j < si.h; j += 2) for (let i = 0, k = j * si.w, r = (j >> 3) * w; i < si.w; i += 2) S[r + (i >> 3)] |= BIT[C[k + i]] ?? 0
  }
  at(x: number, z: number, s: number): number {
    const i0 = Math.max(0, Math.floor((x - this.g.x0) / 4)), j0 = Math.max(0, Math.floor((z - this.g.z0) / 4)), i1 = Math.min(this.w - 1, Math.floor((x + s - 0.01 - this.g.x0) / 4)), j1 = Math.min(this.h - 1, Math.floor((z + s - 0.01 - this.g.z0) / 4)); let b = 0
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) b |= this.bits[j * this.w + i]
    return b
  }
}

/** Tile offsets from near to far, so that near things hide far ones early. */
function rings(R: number): Int16Array {
  const o: [number, number, number][] = []; for (let j = -R; j <= R; j++) for (let i = -R; i <= R; i++) if (i * i + j * j <= (R + 1) ** 2) o.push([i, j, i * i + j * j])
  o.sort((a, b) => a[2] - b[2]); const off = new Int16Array(o.length * 2); o.forEach((v, i) => { off[i * 2] = v[0]; off[i * 2 + 1] = v[1] }); return off
}
/** A step that visits all n cells. */
function stride(n: number): number { const gcd = (a: number, b: number): number => b ? gcd(b, a % b) : a; let a = Math.ceil(n * .382); while (gcd(a, n) !== 1) a++; return a }

/** Four independent fields of 256 x 256 random values. */
let noise: THREE.DataTexture | null = null
function noise4(): THREE.DataTexture {
  if (noise) return noise; const d = new Uint8Array(256 * 256 * 4); let a = 0x9e3779b9; for (let i = 0; i < d.length; i++) { a = Math.imul(a ^ (a >>> 15), 0x2c1b3c6d); a = Math.imul(a ^ (a >>> 12), 0x297a2d39) + i | 0; d[i] = (a ^ (a >>> 15)) >>> 24 }
  noise = new THREE.DataTexture(d, 256, 256, THREE.RGBAFormat, THREE.UnsignedByteType); noise.wrapS = noise.wrapT = THREE.RepeatWrapping; noise.minFilter = noise.magFilter = THREE.LinearFilter; noise.needsUpdate = true; return noise
}

interface Drawn { p: Part; mesh: THREE.Mesh; geo: THREE.InstancedBufferGeometry; tiles: THREE.InstancedBufferAttribute; n: number; casting: number }
export class TileField {
  readonly group = new THREE.Group()
  private parts: Drawn[] = []
  private off: Int16Array[]
  private uLayers = { value: [] as THREE.Vector4[] }
  private uFades = { value: [] as THREE.Vector4[] }
  private uOrigin = { value: new THREE.Vector2() }
  private uPx = { value: 0.0008 }
  private uLens = { value: 1 }
  private uEye = { value: new THREE.Vector3() }
  private fr = new THREE.Frustum()
  private m = new THREE.Matrix4()
  private sph = new THREE.Sphere()
  /** For slower machines, 0..1: brings the far edge closer. The first metres stay as they are. */
  reach = 1
  /** For slower machines, 0..1: share of the nearest two layers that is drawn; those that stay get wider. */
  share = 1
  private uReach = { value: new THREE.Vector2(1, 1) }
  on = true

  constructor(private ctx: Ctx, private g: GroundData, private sum: GroundSummary, win: GroundWindow, private spec: FieldSpec) {
    this.group.name = 'grass-' + spec.name
    this.off = spec.layers.map(l => rings(Math.ceil(l.r1 * LONG / l.tile) + 1))
    for (let i = 0; i < 9; i++) { const l = spec.layers[Math.min(i, spec.layers.length - 1)]; this.uLayers.value.push(new THREE.Vector4(l.tile, l.side, l.per, i)); this.uFades.value.push(new THREE.Vector4(l.r0, l.r1, stride(l.side ** 2), 0)) }
    const s = spec.shapes(spec.chunk), pos = new THREE.BufferAttribute(s.pos, 3), index = new THREE.BufferAttribute(s.index, 1)
    spec.parts.forEach((p, i) => this.make(p, i, win, s, pos, index))
  }

  private make(p: Part, index: number, win: GroundWindow, shapes: Shapes, pos: THREE.BufferAttribute, idx: THREE.BufferAttribute): void {
    const S = this.spec, geo = new THREE.InstancedBufferGeometry(), far = Math.max(...p.layers.map(i => S.layers[i].r1)), [start, count] = shapes.at[p.shape]
    geo.setAttribute('position', pos); geo.setIndex(idx); geo.setDrawRange(start, count)
    const tiles = this.list(geo, 2048)
    const mat = new THREE.MeshLambertMaterial({ side: THREE.DoubleSide, ...S.material }), own = { uLayers: this.uLayers, uFades: this.uFades, uOrigin: this.uOrigin, uPx: this.uPx, uLens: this.uLens, uReach: this.uReach, uEye: this.uEye, tNoise4: { value: noise4() } }
    mat.onBeforeCompile = s => {
      Object.assign(s.uniforms, win.for(far), this.ctx.globals, S.uniforms, own)
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + PARS + (S.vertPars ?? '')).replace('#include <beginnormal_vertex>', S.vert).replace('#include <begin_vertex>', 'vec3 transformed = bp - vec3(uOrigin.x, 0., uOrigin.y);')
      s.fragmentShader = s.fragmentShader.replace('#include <lights_lambert_pars_fragment>', '#include <lights_lambert_pars_fragment>\n' + (S.fragPars ?? ''))
        .replace('#include <color_fragment>', S.fragColor).replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\n' + (S.fragNormal ?? ''))
    }
    mat.customProgramCacheKey = () => 'grass-' + S.name
    this.ctx.shade(mat, S.shade ?? { snow: 0, translucent: 1, moves: 0.06 })
    const mesh = new THREE.Mesh(geo, mat); mesh.frustumCulled = false; mesh.receiveShadow = true; mesh.castShadow = !!p.shadow; mesh.name = this.group.name + '-' + index; mesh.renderOrder = (S.order ?? -10) + index * 0.01
    const it: Drawn = { p, mesh, geo, tiles, n: 0, casting: 0 }
    if (mesh.castShadow) {
      const d = new THREE.MeshDepthMaterial({ side: THREE.DoubleSide })
      d.onBeforeCompile = s => {
        Object.assign(s.uniforms, win.for(far), this.ctx.globals, S.uniforms, own)
        s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n#define FA_SHADOW_PASS\n' + PARS + (S.vertPars ?? '')).replace('#include <begin_vertex>', S.vert + '\nvec3 transformed = bp - vec3(uOrigin.x, 0., uOrigin.y);')
        s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + (S.depthFrag ? S.vertPars! : '')).replace('#include <map_fragment>', S.depthFrag ?? '')
      }
      d.customProgramCacheKey = () => 'grass-depth-' + S.name
      mesh.customDepthMaterial = d; mesh.userData.shadow = { max: 0.008 }
      // The light sees a simpler shape, fewer things and only the layers that cast.
      const [s0, n0] = shapes.at[S.shadowShape], one = n0 / S.chunk, part = () => Math.max(1, Math.round(S.chunk * Math.min(1, (S.shadowShare ?? 1) / (S.thin ? this.share : 1)))) * one
      mesh.onBeforeShadow = () => { geo.setDrawRange(s0, part()); geo.instanceCount = it.casting }; mesh.onAfterShadow = () => { geo.setDrawRange(start, count); geo.instanceCount = it.n }
    }
    this.parts.push(it); this.group.add(mesh)
  }

  private list(geo: THREE.InstancedBufferGeometry, max: number): THREE.InstancedBufferAttribute {
    const a = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4); a.setUsage(THREE.DynamicDrawUsage); geo.setAttribute('iTile', a); geo.instanceCount = 0; return a
  }

  update(): void {
    this.group.visible = this.on; if (!this.on) return
    const S = this.spec, c = this.ctx.camera, p = c.position, h = this.ctx.renderer.domElement.height
    // Zooming in brings far grass close: count distance in pixels, not metres. 1 at a 60 degree lens.
    const lens = Math.tan(THREE.MathUtils.degToRad(c.fov / 2)) / 0.57735, k = Math.max(0.25, lens), g = 1 + (1 / this.reach - 1) * 2.5, share = S.thin ? this.share : 1; this.uLens.value = k; this.uReach.value.set(g, share)
    const px = this.uPx.value = 2 * 0.57735 * lens / Math.max(1, h); this.uEye.value.copy(p)
    const ox = Math.round(p.x / 8) * 8, oz = Math.round(p.z / 8) * 8; this.uOrigin.value.set(ox, oz); this.group.position.set(ox, 0, oz); this.group.updateMatrixWorld()
    this.fr.setFromProjectionMatrix(this.m.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse), (c as any).coordinateSystem, (c as any).reversedDepth)
    const up = p.y - this.g.height(p.x, p.z)
    for (const it of this.parts) { it.n = 0; it.casting = 0 }
    for (let li = 0; li < S.layers.length; li++) {
      const l = S.layers[li], need = l.mask ?? S.mask, off = this.off[li], ti = Math.floor(p.x / l.tile), tj = Math.floor(p.z / l.tile), half = l.tile / 2, r1 = Math.min(l.r1 * LONG, (l.r1 <= NEAR ? l.r1 : NEAR + (l.r1 - NEAR) / g) / k), all = l.side * l.side * l.per, most = all * (li < 2 ? share : 1)
      const simple = this.parts.find(q => q.p.layers.includes(li) && !q.p.near)!, full = this.parts.find(q => q.p.layers.includes(li) && q.p.near) ?? simple, tall = !!(need & (MASK.rough | MASK.meadow))
      if (up < r1) for (let q = 0; q < off.length; q += 2) {
        const i = ti + off[q], j = tj + off[q + 1], x = i * l.tile, z = j * l.tile, dx = Math.max(x - p.x, p.x - x - l.tile, 0), dz = Math.max(z - p.z, p.z - z - l.tile, 0), flat = dx * dx + dz * dz
        if (flat > r1 * r1) { if (Math.hypot(off[q], off[q + 1]) * l.tile > r1 + l.tile * 1.5) break; continue }
        const kinds = this.sum.at(x, z, l.tile); if (!(kinds & need)) continue
        const y = this.g.height(x + half, z + half), wild = tall && !!(kinds & (MASK.rough | MASK.meadow))
        this.sph.center.set(x + half, y + (wild ? .2 : .05), z + half); this.sph.radius = l.tile * 0.71 + (wild ? .6 : .3)
        if (!this.fr.intersectsSphere(this.sph)) continue
        // Only as many as can be alive at the nearest corner of the tile. The ground may rise a little within it.
        const dy = Math.max(0, p.y - y - .1 - l.tile * .3), d = Math.sqrt(flat + dy * dy), dl = Math.min(d * k, NEAR) + Math.max(d * k - NEAR, 0) * g, s = THREE.MathUtils.clamp((dl - l.r0) / (l.r1 - l.r0), 0, 1), alive = 1 - s * s * (3 - 2 * s)
        const count = Math.ceil(most * Math.min(1, alive / S.dying) / S.chunk), part = d * px < FINE ? full : simple, w = li + (part.p.near ? 0 : 16)
        if ((part.n + count) * 4 > part.tiles.array.length) { const old = part.tiles.array as Float32Array; part.tiles = this.list(part.geo, (part.n + count) * 2); (part.tiles.array as Float32Array).set(old.subarray(0, part.n * 4)) }
        const a = part.tiles.array as Float32Array; for (let n = 0, o = part.n * 4; n < count; n++) { a[o++] = i; a[o++] = j; a[o++] = n * S.chunk; a[o++] = w }
        part.n += count
      }
      for (const it of this.parts) if (it.p.shadow && it.p.layers.indexOf(li) === it.p.shadow - 1) it.casting = it.n
    }
    for (const it of this.parts) { it.geo.instanceCount = it.n; it.mesh.visible = it.n > 0; if (it.n) { it.tiles.clearUpdateRanges(); it.tiles.addUpdateRange(0, it.n * 4); it.tiles.needsUpdate = true } }
  }

  dispose(): void { for (const { mesh } of this.parts) { mesh.geometry.dispose(); (mesh.material as THREE.Material).dispose() } this.group.removeFromParent() }
}

/** Blades as rows of two points: the full strip (4 triangles), the same with a point at the tip (3), a kite through its middle (2) and a single triangle. position = (number, 0..1 along, -1..1 across). */
export function strips(n: number): Shapes {
  const pos = new Float32Array(n * 18), index: number[] = []
  for (let b = 0, k = 0; b < n; b++) for (let r = 0; r < 3; r++) for (const s of [-1, 1]) { pos[k++] = b; pos[k++] = r / 2; pos[k++] = s }
  for (let b = 0; b < n; b++) { const o = b * 6; index.push(o, o + 1, o + 2, o + 1, o + 3, o + 2, o + 2, o + 3, o + 4, o + 3, o + 5, o + 4) }
  for (let b = 0; b < n; b++) { const o = b * 6; index.push(o, o + 1, o + 2, o + 1, o + 3, o + 2, o + 2, o + 3, o + 4) }
  for (let b = 0; b < n; b++) { const o = b * 6; index.push(o, o + 3, o + 2, o + 2, o + 3, o + 4) }
  for (let b = 0; b < n; b++) { const o = b * 6; index.push(o, o + 1, o + 4) }
  return { pos, index: new Uint16Array(index), at: [[0, n * 12], [n * 12, n * 9], [n * 21, n * 6], [n * 27, n * 3]] }
}
/** Small sheets of 5 x 5 points, drawn with all of them (32 triangles), every second (8) or the corners (2). position = (number, -1..1, -1..1). */
export function sheets(n: number): Shapes {
  const pos = new Float32Array(n * 75), index: number[] = [], at: [number, number][] = []
  for (let b = 0, k = 0; b < n; b++) for (let j = 0; j < 5; j++) for (let i = 0; i < 5; i++) { pos[k++] = b; pos[k++] = i / 2 - 1; pos[k++] = j / 2 - 1 }
  for (const s of [1, 2, 4]) { const from = index.length; for (let b = 0; b < n; b++) for (let j = 0; j < 4; j += s) for (let i = 0; i < 4; i += s) { const a = b * 25 + j * 5 + i; index.push(a, a + s, a + s * 5, a + s, a + s * 6, a + s * 5) } at.push([from, index.length - from]) }
  return { pos, index: new Uint16Array(index), at }
}
