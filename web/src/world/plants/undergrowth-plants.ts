// Small wild plants from real scans: ferns, white snakeroot, nettles, saplings, celandine, dandelions, plantain, sticks and logs. Each 8 m square of ground
// decides for itself, always the same way, what grows there from the kind of ground, the slope and the trees above.
import { sendLayers } from '../../core/uploads'
import * as THREE from 'three'
import type { Ctx } from '../../core/types'
import { CLASS, type GroundData } from '../terrain/ground-data'
import type { LitterMap } from './grass-litter'

interface Lod { geo: THREE.InstancedBufferGeometry; mesh: THREE.Mesh; n: number; a: Float32Array; b: Float32Array; c: Float32Array }
interface Variant { h: number; r: number; lod: Lod[] }
type Tint = [number, number, number]
interface Species {
  plant: string; variants: number[]; size: [number, number]; reach: number; near: number; layer?: number
  /** plants per square metre at this spot */
  density(e: Env): number
  /** spring, summer, autumn, winter: [share present, size, tint] */
  year: [number, number, Tint][]
  tilt?: number; lie?: boolean; sway?: number; dot?: Tint
}
interface Env { c: number; slope: number; shade: number; n1: number; n2: number; n3: number; n4: number; edge: number }

const W: Tint = [1, 1, 1], G = CLASS, wood = (e: Env) => e.c === G.woodland ? 1 : e.c === G.rock ? 0.25 : (e.c === G.rough || e.c === G.dirt) && e.shade > 0.35 ? 0.6 : 0, sm = (a: number, b: number, x: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t) }
const LIST: Species[] = [
  { plant: 'fern', variants: [0, 1, 2, 3], size: [0.65, 1.05], reach: 48, near: 9, density: e => wood(e) * (0.05 + 0.5 * sm(0.5, 0.72, e.n1) * (0.4 + e.slope * 1.4)), year: [[1, 0.9, [1.05, 1.2, 0.7]], [1, 1, W], [1, 0.95, [1, 0.95, 0.85]], [0.8, 0.85, [0.8, 0.75, 0.7]]], tilt: 0.7, sway: 0.6 },
  { plant: 'snakeroot', variants: [0, 1, 7, 8], size: [1.0, 1.9], reach: 34, near: 7, density: e => wood(e) * (0.06 + 0.9 * sm(0.45, 0.7, e.n2)) + (e.c === G.rough ? 0.05 * sm(0.5, 0.7, e.n2) : 0), year: [[0.6, 0.45, [1.05, 1.15, 0.7]], [1, 1, W], [0.85, 1, [1.35, 1.0, 0.5]], [0.12, 0.8, [1.5, 0.95, 0.55]]], tilt: 0.25, sway: 1 },
  { plant: 'sapling', variants: [0, 1, 2], size: [2.2, 5], reach: 40, near: 8, density: e => wood(e) * (0.05 + 0.35 * sm(0.4, 0.75, e.n3)), year: [[0.9, 0.9, [1.0, 1.25, 0.55]], [1, 1, [0.8, 1, 0.7]], [0.7, 1, [1.9, 1.15, 0.3]], [0, 1, W]], tilt: 0.2, sway: 1 },
  { plant: 'weed', variants: [0, 1, 2, 3], size: [1.1, 2.1], reach: 44, near: 7, density: e => e.c === G.meadow ? 0.6 * sm(0.42, 0.65, e.n2) : e.c === G.rough ? 0.16 * sm(0.5, 0.7, e.n3) : wood(e) * 0.05, year: [[0.5, 0.45, [1.0, 1.2, 0.6]], [1, 1, [0.85, 1.05, 0.7]], [0.9, 1, [1.2, 0.85, 0.55]], [0.35, 0.85, [1.15, 0.72, 0.5]]], tilt: 0.2, sway: 1 },
  { plant: 'nettle', variants: [0, 1], size: [0.8, 1.4], reach: 34, near: 6, density: e => (wood(e) * 0.12 + (e.c === G.meadow ? 0.08 : 0)) * sm(0.52, 0.7, e.n4), year: [[0.8, 0.5, [1.0, 1.15, 0.75]], [1, 1, W], [0.6, 1, [1.15, 0.95, 0.7]], [0, 1, W]], tilt: 0.2, sway: 1 },
  { plant: 'celandine', variants: [0, 1, 2, 3], size: [0.7, 1.05], reach: 20, near: 4.5, density: e => (wood(e) * 5 + (e.c === G.rough && e.shade > 0.2 ? 2 : 0)) * sm(0.56, 0.68, e.n3), year: [[1, 1, W], [0, 1, W], [0, 1, W], [0, 1, W]], tilt: 0.8 },
  { plant: 'dandelion', variants: [0, 1], size: [0.95, 1.3], reach: 46, near: 5, density: e => (e.c === G.lawn ? 0.55 : e.c === G.rough ? 0.8 : 0) * sm(0.44, 0.7, e.n4) + (e.c === G.lawn ? 0.03 : 0), year: [[1, 1, W], [0.1, 0.9, W], [0.05, 0.8, W], [0, 1, W]], tilt: 0.9, dot: [0.72, 0.42, 0.012] },
  { plant: 'dandelion', variants: [2, 3, 4], size: [0.7, 1.1], reach: 11, near: 4, density: e => (e.c === G.lawn || e.c === G.rough ? 0.5 : 0) * (0.15 + sm(0.42, 0.7, e.n4)), year: [[1, 0.9, [1, 1.1, 0.8]], [1, 1, W], [0.9, 1, W], [0.25, 0.7, [1.2, 0.8, 0.6]]], tilt: 0.95 },
  { plant: 'plantain', variants: [0, 1, 4], size: [0.4, 0.75], reach: 12, near: 4, density: e => (e.c === G.lawn ? 0.5 : e.c === G.rough ? 0.3 : 0) * sm(0.55, 0.75, e.n2), year: [[0.8, 0.7, [1, 1.1, 0.8]], [1, 1, W], [1, 1, [1.05, 0.95, 0.8]], [0.2, 0.7, [1.2, 0.8, 0.6]]], tilt: 0.95 },
  { plant: 'sticks', variants: [0, 1, 2], size: [0.5, 1.1], reach: 30, near: 7, density: e => wood(e) * 0.07 + (e.c === G.lawn && e.shade > 0.5 ? 0.004 : 0), year: [[1, 1, W], [1, 1, W], [1, 1, W], [1, 1, W]], lie: true },
  { plant: 'log', variants: [0], size: [0.8, 1.6], reach: 95, near: 14, density: e => wood(e) * 0.004, year: [[1, 1, W], [1, 1, W], [1, 1, W], [1, 1, W]], lie: true },
  { plant: 'log2', variants: [0], size: [0.6, 1.0], reach: 110, near: 16, density: e => wood(e) * 0.0014, year: [[1, 1, W], [1, 1, W], [1, 1, W], [1, 1, W]], lie: true },
]
const CELL = 8, STRIDE = 9 // x y z yaw size seed species variant tilt

export class WildPlants {
  readonly group = new THREE.Group()
  private kit: Variant[][] = []
  private cells = new Map<number, Float32Array>()
  private fr = new THREE.Frustum(); private m = new THREE.Matrix4(); private sph = new THREE.Sphere()
  private uEye = { value: new THREE.Vector3() }
  detail = 1
  private constructor(private ctx: Ctx, private g: GroundData, private litter: LitterMap | null) { this.group.name = 'wild-plants' }

  static async load(ctx: Ctx, g: GroundData, litter: LitterMap | null): Promise<WildPlants> {
    const [j, bin, tex] = await Promise.all([ctx.assets.json<any>('plants/kit.json'), ctx.assets.bin('plants/kit.bin'), ctx.assets.ktx2('plants/kit-colour.ktx2')]), w = new WildPlants(ctx, g, litter)
    tex.wrapS = tex.wrapT = THREE.RepeatWrapping; if ((tex as any).isCompressedArrayTexture) await sendLayers(ctx.renderer, tex, 1); else tex.needsUpdate = true
    const mat = w.material(tex), dep = w.depth(tex)
    for (const s of LIST) {
      const P = j.plants[s.plant], max = Math.min(6000, Math.ceil(s.reach * s.reach * (s.reach > 60 ? 0.05 : 1.6)) + 64)
      w.kit.push(s.variants.map(v => { const q = P.variants[v], lod = q.lod.map((l: number[], k: number) => w.level(bin, l, q.s, P.layer, mat, dep, Math.ceil(max / s.variants.length), k, s)); if (s.dot) lod.push(w.dot(s, mat, Math.ceil(max / s.variants.length))); return { h: q.h, r: q.r, lod } }))
    }
    return w
  }

  private inst(g: THREE.InstancedBufferGeometry, max: number, mat: THREE.Material, name: string): Lod {
    const mk = (n: string) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, a); return a.array as Float32Array }, a = mk('iP'), b = mk('iQ'), c = mk('iT'); g.instanceCount = 0
    const mesh = new THREE.Mesh(g, mat); mesh.frustumCulled = false; mesh.receiveShadow = true; mesh.visible = false; mesh.name = 'wild-' + name; this.group.add(mesh); return { geo: g, mesh, n: 0, a, b, c }
  }
  private level(bin: ArrayBuffer, [n, t, o]: number[], s: number, layer: number, mat: THREE.Material, dep: THREE.Material, max: number, k: number, sp: Species): Lod {
    const g = new THREE.InstancedBufferGeometry(), i16 = new Int16Array(bin.slice(o, o + n * 16)), i8 = new Int8Array(i16.buffer), u16 = new Uint16Array(i16.buffer), pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), uv = new Float32Array(n * 2)
    for (let i = 0; i < n; i++) { for (let q = 0; q < 3; q++) { pos[i * 3 + q] = (i16[i * 8 + q] / 32767) * s; nor[i * 3 + q] = i8[i * 16 + 6 + q] / 127 } uv[i * 2] = u16[i * 8 + 5] / 65535; uv[i * 2 + 1] = 1 - u16[i * 8 + 6] / 65535 }
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(bin.slice(o + n * 16, o + n * 16 + t * 6)), 1))
    const l = this.inst(g, max, mat, `${sp.plant}-${k}`); l.mesh.userData.layer = layer; if (k === 0) { l.mesh.castShadow = true; l.mesh.customDepthMaterial = dep; l.mesh.userData.shadow = { max: 0.013 } } return l
  }
  /** What is left of a flower far away: a yellow dot at the right height. */
  private dot(s: Species, mat: THREE.Material, max: number): Lod {
    const g = new THREE.InstancedBufferGeometry(), pos = [0, 0.125, 0], nor = [0, 1, 0], uv = [0, 0], idx: number[] = []
    for (let i = 0; i < 6; i++) { const a = (i / 6) * 6.283; pos.push(Math.cos(a) * 0.024, 0.115, Math.sin(a) * 0.024); nor.push(Math.cos(a) * 0.5, 0.86, Math.sin(a) * 0.5); uv.push(0, 0); idx.push(0, 1 + ((i + 1) % 6), 1 + i) }
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); const l = this.inst(g, max, mat, s.plant + '-dot'); l.mesh.userData.layer = -1; return l
  }

  private static VERT = /* glsl */`
    float cy = cos(iQ.x), sy = sin(iQ.x); vec3 lp = position * iP.w; lp = vec3(cy * lp.x + sy * lp.z, lp.y, -sy * lp.x + cy * lp.z); vec3 ln = vec3(cy * normal.x + sy * normal.z, normal.y, -sy * normal.x + cy * normal.z);
    vec3 up = normalize(vec3(iQ.y, 1., iQ.z)), rt = normalize(vec3(1., -up.x / up.y, 0.)), fw = cross(rt, up); lp = rt * lp.x + up * lp.y + fw * lp.z; vec3 objectNormal = normalize(rt * ln.x + up * ln.y + fw * ln.z);
    float hh = clamp(position.y * iP.w, 0., 2.), sway = fract(iQ.w * 7.31) * 6.28; lp.xz += uWind.xz * (sin(uTime * (1.6 + fract(iQ.w * 3.7)) + sway + iP.x) * .5 + .4) * hh * hh * .12 * step(0., iT.w);
    vec3 transformed = iP.xyz + lp; vPk = vec4(uv, abs(iT.w) - 1., clamp(position.y * iP.w / .35, 0., 1.)); vTn = vec4(iT.rgb, iQ.w);`
  private hook(m: THREE.Material, tex: THREE.Texture, depth: boolean): void {
    m.onBeforeCompile = s => {
      Object.assign(s.uniforms, this.ctx.globals, { tKit: { value: tex }, uEye: this.uEye })
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 iP, iQ, iT; varying vec4 vPk, vTn; uniform vec3 uWind; uniform float uTime;')
      if (depth) s.vertexShader = s.vertexShader.replace('#include <begin_vertex>', WildPlants.VERT); else s.vertexShader = s.vertexShader.replace('#include <beginnormal_vertex>', WildPlants.VERT).replace('#include <begin_vertex>', '')
      const TEX = 'precision highp sampler2DArray; uniform sampler2DArray tKit; varying vec4 vPk, vTn;', CUT = 'vec4 kc = vec4(1.); if (vPk.z > -.5) { kc = texture(tKit, vec3(vPk.xy, vPk.z)); if (kc.a < .42) discard; }'
      if (depth) { s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + TEX).replace('#include <map_fragment>', CUT); return }
      s.fragmentShader = s.fragmentShader.replace('#include <lights_lambert_pars_fragment>', `#include <lights_lambert_pars_fragment>
        ${TEX} vec3 gThru;
        #undef RE_Direct
        #undef RE_IndirectDiffuse
        void RE_Direct_Wild(const in IncidentLight L, const in vec3 P, const in vec3 N, const in vec3 V, const in vec3 cN, const in LambertMaterial m, inout ReflectedLight r) {
          float mu = dot(N, L.direction), low = mix(.45, 1., vPk.w); r.directDiffuse += L.color * RECIPROCAL_PI * low * (m.diffuseColor * max(mu, 0.) + gThru * max(-mu, 0.));
          vec3 H = normalize(L.direction + V); float nh = max(dot(N, H), 0.), f = .04 + .96 * pow(1. - max(dot(V, H), 0.), 5.), a = .16, d = nh * nh * (a - 1.) + 1.; r.directDiffuse += L.color * low * max(mu, 0.) * f * a / (PI * d * d) * .2; }
        void RE_Indirect_Wild(const in vec3 E, const in vec3 P, const in vec3 N, const in vec3 V, const in vec3 cN, const in LambertMaterial m, inout ReflectedLight r) { r.indirectDiffuse += E * RECIPROCAL_PI * mix(.35, 1., vPk.w) * (m.diffuseColor + gThru * .4 + .03); }
        #define RE_Direct(a, b, c, d, e, f, g) { RE_Direct_Wild(a, b, c, d, e, f, g); a.color = vec3(0.); }
        #define RE_IndirectDiffuse RE_Indirect_Wild`)
        .replace('#include <color_fragment>', `${CUT} { vec3 c = kc.rgb * vTn.rgb * mix(.8, 1.2, fract(vTn.w * 13.7)); diffuseColor.rgb = c; gThru = vPk.z > -.5 && c.g > c.b ? c * vec3(1.05, 1., .4) * .7 : vec3(0.); }`)
    }
  }
  private material(tex: THREE.Texture): THREE.Material { const m = new THREE.MeshLambertMaterial({ side: THREE.DoubleSide }); this.hook(m, tex, false); m.customProgramCacheKey = () => 'wild'; return this.ctx.shade(m, { snow: 0.9, translucent: 0.4 }) }
  private depth(tex: THREE.Texture): THREE.Material { const m = new THREE.MeshDepthMaterial({ side: THREE.DoubleSide }); this.hook(m, tex, true); m.customProgramCacheKey = () => 'wild-depth'; return m }

  private noise(x: number, z: number, s: number): number {
    const h = (i: number, j: number) => { let v = Math.imul(i + s * 7919, 374761393) ^ Math.imul(j - s * 131, 668265263); v = Math.imul(v ^ (v >>> 13), 1274126177); return ((v ^ (v >>> 16)) >>> 0) / 4294967296 }, i = Math.floor(x), j = Math.floor(z), u = x - i, v = z - j, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v)
    return (h(i, j) * (1 - a) + h(i + 1, j) * a) * (1 - b) + (h(i, j + 1) * (1 - a) + h(i + 1, j + 1) * a) * b
  }
  private env(x: number, z: number): Env {
    const g = this.g, L = this.litter; let shade = 0
    if (L) { const i = Math.floor((x - L.x0) / L.step), j = Math.floor((z - L.z0) / L.step), N = L.w * L.h; if (i >= 0 && j >= 0 && i < L.w && j < L.h) for (let t = 0; t < 4; t++) shade += L.p[t * N + j * L.w + i] / 63 }
    const s = Math.hypot(g.height(x + 1.5, z) - g.height(x - 1.5, z), g.height(x, z + 1.5) - g.height(x, z - 1.5)) / 3
    return { c: g.cls(x, z), slope: Math.min(1.5, s), shade: Math.min(1, shade * 1.4), n1: 0.7 * this.noise(x / 7, z / 7, 1) + 0.3 * this.noise(x / 2, z / 2, 2), n2: 0.7 * this.noise(x / 9, z / 9, 3) + 0.3 * this.noise(x / 2.3, z / 2.3, 4), n3: 0.7 * this.noise(x / 11, z / 11, 5) + 0.3 * this.noise(x / 2.7, z / 2.7, 6), n4: 0.65 * this.noise(x / 14, z / 14, 7) + 0.35 * this.noise(x / 3, z / 3, 8), edge: 0 }
  }
  /** Everything that grows in one square. */
  private grow(ci: number, cj: number): Float32Array {
    const out: number[] = [], g = this.g; let s = (Math.imul(ci + 5000, 73856093) ^ Math.imul(cj + 5000, 19349663)) >>> 0; const r = () => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296 }
    const E: Env[] = []; for (let q = 0; q < 16; q++) E.push(this.env((ci + ((q & 3) + 0.5) / 4) * CELL, (cj + ((q >> 2) + 0.5) / 4) * CELL))
    LIST.forEach((sp, k) => {
      for (let q = 0; q < 16; q++) { const d = sp.density(E[q]) * 4; let n = Math.floor(d) + (r() < d % 1 ? 1 : 0); while (n-- > 0) {
        const x = (ci + ((q & 3) + r()) / 4) * CELL, z = (cj + ((q >> 2) + r()) / 4) * CELL, c = g.cls(x, z); if (c !== E[q].c && sp.density({ ...E[q], c }) <= 0) continue
        out.push(x, g.height(x, z), z, r() * 6.283, sp.size[0] + (sp.size[1] - sp.size[0]) * r(), r(), k, Math.floor(r() * sp.variants.length), 0)
      } }
    })
    return Float32Array.from(out)
  }

  update(): void {
    const c = this.ctx.camera, p = c.position, R = 112, S = this.ctx.globals.uSeason.value, snow = this.ctx.globals.uSnow.value, lens = Math.max(0.4, Math.tan(THREE.MathUtils.degToRad(c.fov / 2)) / 0.57735), up = p.y - this.g.height(p.x, p.z)
    this.uEye.value.copy(p); this.group.visible = up < 90; if (!this.group.visible) return
    this.fr.setFromProjectionMatrix(this.m.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse), (c as any).coordinateSystem, (c as any).reversedDepth)
    const Y = LIST.map(s => { const o = [0, 0, 0, 0, 0]; s.year.forEach((y, i) => { const w = [S.x, S.y, S.z, S.w][i]; o[0] += w * y[0]; o[1] += w * y[1]; for (let q = 0; q < 3; q++) o[2 + q] += w * y[2][q] }); return o })
    for (const k of this.kit) for (const v of k) for (const l of v.lod) l.n = 0
    const ci = Math.floor(p.x / CELL), cj = Math.floor(p.z / CELL), q = Math.ceil(R / CELL); let made = 0
    for (let j = -q; j <= q; j++) for (let i = -q; i <= q; i++) {
      const x = (ci + i + 0.5) * CELL, z = (cj + j + 0.5) * CELL, dd = Math.hypot(x - p.x, z - p.z); if (dd > R) continue
      this.sph.center.set(x, this.g.height(x, z) + 0.5, z); this.sph.radius = CELL * 0.8; if (dd > 12 && !this.fr.intersectsSphere(this.sph)) continue
      const id = (ci + i + 2000) * 4096 + cj + j + 2000; let L = this.cells.get(id); if (!L) { if (made > 40 && dd > 30) continue; made++; if (this.cells.size > 4000) this.cells.clear(); this.cells.set(id, L = this.grow(ci + i, cj + j)) }
      for (let o = 0; o < L.length; o += STRIDE) {
        const k = L[o + 6], sp = LIST[k], y = Y[k], seed = L[o + 5]; if (seed * 0.999 >= y[0] * this.detail) continue
        const dx = L[o] - p.x, dy = L[o + 1] - p.y, dz = L[o + 2] - p.z, d = Math.sqrt(dx * dx + dy * dy + dz * dz) * lens; if (d > sp.reach) continue
        const v = this.kit[k][L[o + 7]]; let s = L[o + 4] * y[1] * Math.min(1, (sp.reach - d) / (sp.reach * 0.2)); if (y[0] * this.detail - seed < 0.05) s *= (y[0] * this.detail - seed) / 0.05
        const buried = snow * 0.13; if (!sp.lie && v.h * s < buried) continue
        const li = d < sp.near * (0.8 + 0.4 * seed) ? 0 : sp.dot && d > 9 && v.lod.length > 2 ? 2 : 1, l = v.lod[li]; if (l.n * 4 >= l.a.length) continue; const n = l.n++ * 4
        // Lie along the slope, or stand up with a small lean of its own.
        const t = sp.lie ? 1 : sp.tilt ?? 0.3, gx = (this.g.height(L[o] - 0.4, L[o + 2]) - this.g.height(L[o] + 0.4, L[o + 2])) / 0.8 * t, gz = (this.g.height(L[o], L[o + 2] - 0.4) - this.g.height(L[o], L[o + 2] + 0.4)) / 0.8 * t
        l.a[n] = L[o]; l.a[n + 1] = L[o + 1] - (sp.lie ? 0.015 + 0.12 * v.h * s : 0.01) - (sp.lie ? 0 : buried); l.a[n + 2] = L[o + 2]; l.a[n + 3] = s
        l.b[n] = L[o + 3]; l.b[n + 1] = gx + (sp.lie ? 0 : (seed - 0.5) * 0.25); l.b[n + 2] = gz + (sp.lie ? 0 : (((seed * 17) % 1) - 0.5) * 0.25); l.b[n + 3] = seed
        const la = l.mesh.userData.layer as number; if (li === 2) { l.c[n] = sp.dot![0]; l.c[n + 1] = sp.dot![1]; l.c[n + 2] = sp.dot![2]; l.c[n + 3] = 0.001 } else { l.c[n] = y[2]; l.c[n + 1] = y[3]; l.c[n + 2] = y[4]; l.c[n + 3] = (la + 1) * (sp.sway ? 1 : -1) }
      }
    }
    for (const k of this.kit) for (const v of k) for (const l of v.lod) { l.geo.instanceCount = l.n; l.mesh.visible = l.n > 0; if (l.n) for (const a of ['iP', 'iQ', 'iT']) { const b = l.geo.getAttribute(a) as THREE.InstancedBufferAttribute; b.clearUpdateRanges(); b.addUpdateRange(0, l.n * 4); b.needsUpdate = true } }
  }
  count(): Record<string, number[]> { const o: Record<string, number[]> = {}; this.kit.forEach((k, i) => { const n = [0, 0, 0]; for (const v of k) v.lod.forEach((l, q) => { n[q] += l.n }); if (n[0] + n[1] + n[2]) o[LIST[i].plant + i] = n }); return o }
}
