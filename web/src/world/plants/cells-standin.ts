// Stand-in tree models with the same interface as the treemodels kit (docs/notes/treemodels.md). Used only until
// web/src/world/plants/tree-material.ts exists, or with ?treekit=standin. Simple on purpose.
import * as THREE from 'three'
import type { Ctx } from '../../core/types'
import type { Model, SpeciesInfo, Variant } from './placement'

export type Part = 'bark' | 'twigs' | 'leaves'
export type Parts = Partial<Record<Part, THREE.BufferGeometry>>
export interface TreeKit {
  species: Record<string, SpeciesInfo>
  model(file: string, lod: number): Promise<Parts>
  material(species: string, part: Part, lod: number): THREE.Material
  depth(species: string, part: Part, lod: number): THREE.Material
  twigFraction(species: string, lod: number): number
  /** Leaf cover of a species right now, 0..1. */
  cover?(species: string): number
  /** Drawn frame number, for dither that antialiasing over time averages away. */
  frame?: { value: number }
}
export interface Impostors {
  geometry(n: number): THREE.InstancedBufferGeometry
  material(): THREE.Material
  depth(): THREE.Material
  /** Value for aSize.z, and what to multiply the scales by when the picture is that of another model (r, h of this one over r, h of that one). */
  layer(m: Model): [layer: number, kr: number, kh: number]
  /** Only a stand-in: use the models further out. */
  rough?: boolean
}

// key: evergreen, cone share (0 ball .. 1 cone), summer green, autumn colour, variants [h, r, base, dbh, form]
const G1 = [0.05, 0.085, 0.018], G2 = [0.06, 0.1, 0.025], C1 = [0.018, 0.035, 0.014], C2 = [0.03, 0.05, 0.022]
type V = [number, number, number, number, string]
const TABLE: Record<string, [number, number, number[], number[], V[]]> = {
  red_oak: [0, 0, G1, [0.2, 0.06, 0.02], [[21, 8.6, 3.2, 0.85, 'open'], [25, 5, 11, 0.6, 'forest'], [8, 2.7, 1.8, 0.16, 'young']]],
  crabapple: [0, 0, G1, [0.22, 0.08, 0.02], [[5.6, 3.3, 1.2, 0.24, 'open'], [4.6, 2.6, 1, 0.18, 'open']]],
  norway_spruce: [1, 1, C1, C1, [[24, 4.6, 0.8, 0.65, 'open'], [17, 3.9, 0.5, 0.45, 'open'], [6, 1.8, 0.2, 0.14, 'young']]],
  white_pine: [1, 0.5, C2, C2, [[26, 5.6, 5, 0.75, 'open'], [28, 4.2, 14, 0.6, 'forest'], [8, 2.2, 0.8, 0.18, 'young']]],
  austrian_pine: [1, 0.3, C1, C1, [[16, 4.6, 3, 0.5, 'open'], [12, 3.6, 1.2, 0.36, 'open']]],
  red_maple: [0, 0, G1, [0.4, 0.05, 0.02], [[16, 5.4, 2.6, 0.5, 'open'], [22, 4, 9, 0.42, 'forest'], [7, 2, 1.6, 0.13, 'young']]],
  sugar_maple: [0, 0, G1, [0.5, 0.17, 0.02], [[18, 6.6, 2.8, 0.66, 'open'], [14, 5, 2.3, 0.45, 'open'], [24, 4.6, 10, 0.5, 'forest'], [7, 2.1, 1.6, 0.13, 'young']]],
  norway_maple: [0, 0, G1, [0.5, 0.34, 0.03], [[13.5, 6.2, 2.3, 0.5, 'open'], [11, 4.6, 2, 0.36, 'open']]],
  honeylocust: [0, 0, G2, [0.5, 0.38, 0.04], [[15, 6.8, 3, 0.45, 'open'], [12, 5.2, 2.6, 0.32, 'open']]],
  london_plane: [0, 0, G2, [0.32, 0.22, 0.05], [[22, 9, 3.6, 0.95, 'open'], [17, 6.8, 3, 0.6, 'open']]],
  hemlock: [1, 0.8, C1, C1, [[22, 4.8, 3, 0.5, 'forest'], [14, 4, 0.5, 0.36, 'open']]],
  arborvitae: [1, 0.6, C2, C2, [[7, 1.3, 0.05, 0.2, 'open'], [4.5, 0.9, 0.05, 0.13, 'open']]],
  elm: [0, 0, G1, [0.42, 0.3, 0.04], [[22, 9, 5, 0.85, 'open'], [17, 7, 4, 0.55, 'open']]],
  linden: [0, 0.2, G1, [0.45, 0.34, 0.04], [[16, 5, 2.3, 0.5, 'open'], [12.5, 4, 2, 0.34, 'open']]],
  pin_oak: [0, 0.4, G1, [0.3, 0.07, 0.02], [[19, 5.8, 2.2, 0.6, 'open'], [14, 4.5, 1.8, 0.4, 'open']]],
  cherry: [0, 0, G1, [0.35, 0.12, 0.03], [[7, 4.4, 1.6, 0.38, 'open'], [6, 3.4, 1.5, 0.26, 'open']]],
  birch: [0, 0, G2, [0.5, 0.38, 0.04], [[13, 3.6, 2.2, 0.24, 'open'], [11, 2.9, 2, 0.18, 'open']]],
  ginkgo: [0, 0.2, G2, [0.6, 0.46, 0.03], [[16, 4.4, 2.6, 0.46, 'open'], [12, 3, 2.2, 0.28, 'open']]],
  ash_walnut: [0, 0, G2, [0.42, 0.3, 0.04], [[17, 6.4, 3.6, 0.55, 'open'], [23, 4.6, 11, 0.45, 'forest']]],
  beech: [0, 0, G1, [0.35, 0.16, 0.04], [[17, 7, 1.6, 0.7, 'open'], [22, 5, 8, 0.5, 'forest']]],
  magnolia: [0, 0, G1, [0.35, 0.24, 0.05], [[6, 3.4, 0.6, 0.22, 'open']]],
}

const GLSL_COLOUR = /* glsl */`
  uniform vec3 uSummer, uAutumn; uniform float uEver;
  vec3 siColour(vec4 tree, vec4 fall, float rnd) {
    vec3 a = mix(uAutumn, fall.rgb, dot(fall.rgb, vec3(1.)) > 0. ? fall.a : 0.) * (.75 + .5 * rnd);
    float t = uSeason.z * (1. - uEver); return mix(uSummer * (.8 + .4 * rnd) * (1. + uSeason.x * .5 * (1. - uEver)), a, t);
  }
  float siKeep(vec4 tree) { return mix(clamp(uLeaf + tree.w * .25 * uSeason.z, 0., 1.), 1., uEver); }
  bool siDrop(float f) { float d = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))); return f > .999 || f == 0. ? false : f > 0. ? d >= f : d < 1. + f; }`

export function standInKit(ctx: Ctx): TreeKit {
  const species: Record<string, SpeciesInfo> = {}
  for (const [k, [ever, , , , vs]] of Object.entries(TABLE)) species[k] = { name: k.replace('_', ' '), kind: ever ? 'conifer' : 'broadleaf', evergreen: !!ever, variants: vs.map(([h, r, base, dbh, form], i): Variant => ({ file: `${k}_${i + 1}`, form, h, r, base, dbh, impostor: 0 })) }
  const tex = leafTexture(), g = ctx.globals, mats = new Map<string, THREE.Material>()
  const VERT = /* glsl */`attribute vec4 aTree, aFall, aData; varying vec4 vTree, vFall, vData; uniform float uTime; uniform vec3 uWind;`
  const MOVE = /* glsl */`vTree = aTree; vFall = aFall; vData = aData;
    { vec3 o = instanceMatrix[3].xyz; float p = aTree.x * 6.28 + o.x * .04 + o.z * .03, w = length(uWind); vec3 d = uWind * inverse(mat3(instanceMatrix));
      transformed += d * (.012 * transformed.y * .1 * (1. + sin(uTime * 1.3 + p)) + aData.w * .12 * sin(uTime * 2.1 + p + aData.z * 40.)) + w * aData.w * .03 * vec3(sin(uTime * 6. + aData.y * 90.), cos(uTime * 5. + aData.y * 70.), 0.); }`
  const leafMat = (k: string, depth: boolean): THREE.Material => {
    const [ever, , green, gold] = TABLE[k], u = { uSummer: { value: new THREE.Color(...(green as [number, number, number])) }, uAutumn: { value: new THREE.Color(...(gold as [number, number, number])) }, uEver: { value: ever } }
    const m = depth ? new THREE.MeshDepthMaterial({ map: tex, alphaTest: 0.4 }) : new THREE.MeshStandardMaterial({ map: tex, alphaTest: 0.4, roughness: 0.65, side: THREE.DoubleSide })
    m.onBeforeCompile = s => {
      Object.assign(s.uniforms, g, u)
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + VERT).replace('#include <begin_vertex>', '#include <begin_vertex>\n' + MOVE)
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec4 vTree, vFall, vData; uniform vec4 uSeason; uniform float uLeaf;' + (depth ? '' : '\nuniform vec3 uSunE, uSunDir;') + GLSL_COLOUR)
        .replace('#include <map_fragment>', `#include <map_fragment>
          if (siDrop(vTree.z) || vData.y > siKeep(vTree)) discard;
          ${depth ? '' : 'diffuseColor.rgb = siColour(vTree, vFall, vData.y) * (.5 + diffuseColor.r) * (.35 + .65 * vData.x);'}`)
      if (!depth) s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\n normal = normalize(vNormal);')
        .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>')
    }
    m.customProgramCacheKey = () => 'standin-leaf' + +depth
    return depth ? m : ctx.shade(m, { translucent: 0.5, snow: 0.6 })
  }
  const barkMat = (depth: boolean): THREE.Material => {
    const m = depth ? new THREE.MeshDepthMaterial() : new THREE.MeshStandardMaterial({ color: new THREE.Color(0.11, 0.095, 0.08), roughness: 0.95 })
    m.onBeforeCompile = s => {
      Object.assign(s.uniforms, g)
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + VERT).replace('#include <begin_vertex>', '#include <begin_vertex>\n' + MOVE)
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec4 vTree, vFall, vData; uniform vec4 uSeason; uniform float uLeaf;' + GLSL_COLOUR).replace('#include <map_fragment>', '#include <map_fragment>\nif (siDrop(vTree.z)) discard;')
    }
    m.customProgramCacheKey = () => 'standin-bark' + +depth
    return depth ? m : ctx.shade(m, { snow: 0.5 })
  }
  const once = (k: string, f: () => THREE.Material) => { let m = mats.get(k); if (!m) mats.set(k, m = f()); return m }
  return {
    species,
    async model(file, lod) { const i = file.lastIndexOf('_'), k = file.slice(0, i), v = species[k].variants[+file.slice(i + 1) - 1]; return build(v, TABLE[k][1], lod, k) },
    material: (k, p) => once(p === 'leaves' ? 'l' + k : 'b', () => p === 'leaves' ? leafMat(k, false) : barkMat(false)),
    depth: (k, p) => once(p === 'leaves' ? 'ld' + k : 'bd', () => p === 'leaves' ? leafMat(k, true) : barkMat(true)),
    twigFraction: () => 1,
  }
}

/** Round or pointed blobs with a ragged edge, one quad each. For any species table. */
export function standInImpostors(ctx: Ctx, models: Model[]): Impostors {
  const g = ctx.globals, of = (m: Model) => TABLE[m.species] ?? TABLE.red_maple
  const shapes = models.map(m => new THREE.Vector4(m.variant.h, m.variant.r, m.variant.base, of(m)[1])), tint = models.map(m => new THREE.Vector4(...(of(m)[2] as [number, number, number]), of(m)[0])), tintB = models.map(m => new THREE.Vector3(...(of(m)[3] as [number, number, number])))
  const impMat = (depth: boolean): THREE.Material => {
    const m = depth ? new THREE.MeshDepthMaterial() : new THREE.MeshStandardMaterial({ roughness: 0.8 })
    const u = { uShape: { value: shapes }, uTint: { value: tint }, uTintB: { value: tintB } }
    m.onBeforeCompile = s => {
      Object.assign(s.uniforms, g, u); const N = shapes.length
      s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
        attribute vec4 aPos, aSize, aTree, aFall; uniform vec4 uShape[${N}]; uniform vec3 uSunDir; varying vec4 vTree, vFall; varying vec3 vC, vR, vP, vRd; flat varying int vL; varying float vTrunk;`)
        .replace('#include <begin_vertex>', `
        int L = int(aSize.z + .5); vec4 S = uShape[L]; float h = S.x * aSize.y, b = S.z * aSize.y, r = S.y * aSize.x;
        vC = aPos.xyz + vec3(0., (h + b) * .5, 0.); vR = vec3(r, (h - b) * .5, r); vTree = aTree; vFall = aFall; vL = L; vTrunk = h * .012;
        vec3 ax = vec3(0., 1., 0.), E = ${depth ? 'vC + uSunDir * 500.' : 'cameraPosition'}, f = normalize(E - vC), x = normalize(cross(ax, f)), y = cross(f, x); float hy = max(r, h * .52);
        vec3 mid = aPos.xyz + vec3(0., h * .5, 0.);
        vec3 transformed = abs(aTree.z) < .001 ? vec3(1e6) : mid + x * position.x * max(r, .3) * 1.08 + y * position.y * (h * .5 * length(f.xz) + r * abs(f.y)) * 1.08; vP = transformed; vRd = ${depth ? '-uSunDir' : 'transformed - cameraPosition'};`)
        .replace('#include <beginnormal_vertex>', 'vec3 objectNormal = vec3(0., 1., 0.);')
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
        uniform vec4 uSeason; uniform float uLeaf; uniform vec4 uTint[${N}]; uniform vec3 uTintB[${N}]; varying vec4 vTree, vFall; varying vec3 vC, vR, vP, vRd; flat varying int vL; varying float vTrunk;
        ${GLSL_COLOUR.replace('uniform vec3 uSummer, uAutumn; uniform float uEver;', 'vec3 uSummer, uAutumn; float uEver;')}
        float h31(vec3 p) { p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
        float n3(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(mix(h31(i), h31(i + vec3(1,0,0)), f.x), mix(h31(i + vec3(0,1,0)), h31(i + vec3(1,1,0)), f.x), f.y), mix(mix(h31(i + vec3(0,0,1)), h31(i + vec3(1,0,1)), f.x), mix(h31(i + vec3(0,1,1)), h31(i + vec3(1,1,1)), f.x), f.y), f.z); }
        vec3 siN;`).replace('#include <map_fragment>', `
          if (siDrop(vTree.z)) discard;
          uSummer = uTint[vL].rgb; uAutumn = uTintB[vL]; uEver = uTint[vL].a;
          { vec3 ro = (vP - normalize(vRd) * 60. - vC) / vR, rd = normalize(vRd) / vR; float a = dot(rd, rd), b = dot(ro, rd), k = b * b - a * (dot(ro, ro) - 1.); vec3 p = ro - rd * (b + sqrt(max(k, 0.))) / a, w = p * vR;
            float n = n3(w * .9 + vTree.x * 50.) * .5 + n3(w * 2.3 + vTree.x * 50.) * .5;
            bool leaf = k > 0. && 1. - k / (k + .35) < 1.2 * n + .35 * siKeep(vTree) && n3(w * 3.7) < siKeep(vTree) + .1;
            if (leaf) { siN = normalize(normalize(p / vR) + (n - .5) * 1.2); diffuseColor.rgb = siColour(vTree, vFall, n) * (.35 + .5 * n + .35 * clamp(p.y * .5 + .5, 0., 1.)); }
            else { vec3 q = vP - vC; if (length(q.xz) > vTrunk * 3. || q.y > 0.) discard; siN = normalize(-vRd); diffuseColor.rgb = vec3(.1, .085, .07); } }`)
      if (!depth) s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\n normal = normalize((viewMatrix * vec4(siN, 0.)).xyz);')
    }
    m.customProgramCacheKey = () => 'standin-imp' + +depth
    if (depth) m.side = THREE.DoubleSide
    return depth ? m : ctx.shade(m, { translucent: 0.5, snow: 0.6 })
  }
  let a: THREE.Material | null = null, b: THREE.Material | null = null
  return {
    geometry(n) {
      const q = new THREE.InstancedBufferGeometry(); q.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, -1, 1, 0, 1, 1, 0], 3)); q.setIndex([0, 1, 2, 2, 1, 3])
      for (const k of ['aPos', 'aSize', 'aTree', 'aFall']) q.setAttribute(k, new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4)); q.instanceCount = n; return q
    },
    material: () => a ??= impMat(false), depth: () => b ??= impMat(true), layer: m => [m.index, 1, 1], rough: true,
  }
}
function leafTexture(): THREE.Texture {
  const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d')!; let s = 7; const R = () => (s = (s * 16807) % 2147483647) / 2147483647
  for (let i = 0; i < 90; i++) { const a = R() * 6.28, d = Math.sqrt(R()) * 205, px = 256 + Math.cos(a) * d, py = 256 + Math.sin(a) * d, l = 90 + R() * 140, z = 20 + R() * 16; x.fillStyle = `rgb(${l},${l},${l})`; x.save(); x.translate(px, py); x.rotate(R() * 6.28); x.beginPath(); for (let k = 0; k < 10; k++) { const q = (k / 10) * 6.283, w = k % 2 ? 0.5 : 1; x.lineTo(Math.cos(q) * z * w, Math.sin(q) * z * w * 0.8) } x.fill(); x.restore() }
  const t = new THREE.CanvasTexture(c); t.anisotropy = 4; return t
}

function build(v: Variant, cone: number, lod: number, key: string): Parts {
  let s = 1 + [...(key + v.file)].reduce((a, c) => (a * 31 + c.charCodeAt(0)) % 99991, 7); const R = () => (s = (s * 16807) % 2147483647) / 2147483647
  const P: number[] = [], N: number[] = [], U: number[] = [], D: number[] = [], I: number[] = [], bP: number[] = [], bN: number[] = [], bD: number[] = [], bI: number[] = []
  const tube = (a: THREE.Vector3, b: THREE.Vector3, r0: number, r1: number, k: number, lim: number, sw: number) => { const d = b.clone().sub(a).normalize(), u = new THREE.Vector3(0.3, 0.1, 0.9).cross(d).normalize(), w = d.clone().cross(u), o = bP.length / 3; for (let e = 0; e < 2; e++) for (let i = 0; i <= k; i++) { const t = (i / k) * 6.283, n = u.clone().multiplyScalar(Math.cos(t)).addScaledVector(w, Math.sin(t)), p = (e ? b : a).clone().addScaledVector(n, e ? r1 : r0); bP.push(p.x, p.y, p.z); bN.push(n.x, n.y, n.z); bD.push(1, 0, lim, e * sw) } for (let i = 0; i < k; i++) bI.push(o + i, o + i + 1, o + i + k + 1, o + i + 1, o + i + k + 2, o + i + k + 1) }
  const mid = (v.h + v.base) / 2, hh = (v.h - v.base) / 2, top = cone > 0.5 ? v.h * 0.98 : v.base + hh * 1.1, k = lod ? 5 : 10
  tube(new THREE.Vector3(0, -0.6, 0), new THREE.Vector3(0, top, 0), v.dbh * 0.62, v.dbh * 0.15, k, 0, 0)
  const width = (y: number) => { const t = (y - v.base) / (v.h - v.base), b = Math.sqrt(Math.max(0, 1 - (2 * t - 1) ** 2)); return v.r * (b * (1 - cone) + cone * Math.min(1, t * 12) * (1.03 - t)) }
  const L = cone > 0.5 ? 26 : 12, tips: THREE.Vector3[] = []
  for (let i = 0; i < L; i++) { const y = v.base + (v.h - v.base) * ((i + 0.5) / L) * 0.92, a = i * 2.4, w = width(y) * 0.85, e = new THREE.Vector3(Math.cos(a) * w, y + (cone > 0.5 ? -w * 0.2 : w * 0.45), Math.sin(a) * w); if (e.y > v.h * 0.97) e.y = v.h * 0.97; tips.push(e); tube(new THREE.Vector3(0, Math.min(y, top), 0), e, v.dbh * (0.24 - 0.12 * i / L), 0.02, lod ? 3 : 6, 0.1 + 0.9 * R(), 0.6) }
  const n = lod ? 260 : 2400, size = (lod ? 1.45 : 0.62) * Math.cbrt(v.r * v.r * hh) * 0.42
  for (let i = 0; i < n; i++) {
    const y = v.base + (v.h - v.base) * Math.pow(R(), cone > 0.5 ? 1.5 : 0.9), a = R() * 6.283, q = Math.pow(R(), 0.35), w = width(y) * q, lump = 0.82 + 0.18 * Math.sin(a * 3 + y * 1.3 + v.h) * Math.cos(y * 1.7 + a), c = new THREE.Vector3(Math.cos(a) * w * lump, y, Math.sin(a) * w * lump)
    const o = new THREE.Vector3(c.x / v.r, (c.y - mid) / hh, c.z / v.r).normalize(), nn = o.clone().add(new THREE.Vector3(R() - 0.5, R() - 0.2, R() - 0.5).multiplyScalar(1.6)).normalize(), u = nn.clone().cross(new THREE.Vector3(R() - 0.5, R() - 0.5, R() - 0.5)).normalize(), w2 = nn.clone().cross(u), z = size * (0.7 + 0.6 * R()) * (cone > 0.5 ? 0.8 : 1), b = P.length / 3, ao = Math.min(1, 0.35 + 0.65 * q * q) * (0.65 + 0.35 * (y - v.base) / (v.h - v.base)), rnd = R(), lim = 0.1 + 0.9 * R()
    for (const [du, dv] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) { P.push(c.x + (u.x * du + w2.x * dv) * z, c.y + (u.y * du + w2.y * dv) * z, c.z + (u.z * du + w2.z * dv) * z); N.push(o.x, o.y, o.z); U.push(du * 0.5 + 0.5, dv * 0.5 + 0.5); D.push(ao, rnd, lim, 0.3 + 0.7 * q) }
    I.push(b, b + 1, b + 2, b + 2, b + 1, b + 3)
  }
  const geo = (p: number[], q: number[], d: number[], i: number[], uv?: number[]) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(q, 3)); g.setAttribute('aData', new THREE.Float32BufferAttribute(d, 4)); if (uv) g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(i); return g }
  return { bark: geo(bP, bN, bD, bI), leaves: geo(P, N, D, I, U) }
}
