// Shadow maps for the still picture: any direction of light, cut to fit exactly what is in view.
//
// A light gets two to five maps. The points that are in view (seen.ts) are split by distance so that a texel of each map is about as large as a pixel of the
// picture there; the best split is found anew for every direction. Each sub-frame draws new maps from a new direction with the texel grid shifted and turned
// a little, so that the average over all sub-frames has neither steps nor grain, and shadows are as fine as the geometry itself.
import * as THREE from 'three'
import { SHADOW_ONLY_LAYER } from '../shadows'
import { BINS, type Seen } from './seen'

export const LIGHTS = 5, MAPS = 20

/** Same names as core/shadows.ts, so that every material that asks for the sun's shadow gets the light of this sub-frame instead. */
export const STILL_SHADOW_GLSL = /* glsl */`
#ifndef FA_SHADOW_GLSL
#define FA_SHADOW_GLSL
#define FA_STILL
precision highp sampler2DArray; precision highp sampler2DArrayShadow;
uniform sampler2DArrayShadow stMap;
uniform vec4 stX[${MAPS}], stY[${MAPS}], stZ[${MAPS}];  // world to map x, map y (0..1) and stored depth
uniform vec4 stT[${MAPS}];                              // place in the texture: x, y, scale, layer
uniform vec4 stP[${MAPS}];                              // how far to lift off the surface: along x, along y, always, for leaves
uniform vec3 stDir[${LIGHTS}], stE[${LIGHTS}];          // direction and light of each lamp of this sub-frame
uniform vec4 stA[${LIGHTS}];                            // first map, number of maps, 1 = the sky (0 = sun or moon), -
uniform vec4 stN;                                       // lights in this sub-frame, how many of them are sun or moon, edge of a map, number of the sub-frame
int stI = 0;                                            // the light at work
#define faKeyDir stDir[stI]
#define faKeyE stE[stI]
float stTap(int i, vec3 Q, out bool hit) {
  vec4 q = vec4(Q, 1.); vec2 u = vec2(dot(stX[i], q), dot(stY[i], q)); hit = max(abs(u.x - .5), abs(u.y - .5)) < .5 - stN.z / stT[i].z; if (!hit) return 1.;
  return texture(stMap, vec4(stT[i].xy + u * stT[i].z, stT[i].w, clamp(dot(stZ[i], q), 0., 1.)));
}
/** 0 in shadow .. 1 in full light, for the light stI. N is the normal of the surface itself. */
float faSunShadow(vec3 P, vec3 N) {
  if (dot(N, faKeyDir) <= 0.) return 0.; int a = int(stA[stI].x), n = a + int(stA[stI].y); bool hit;
  for (int i = a; i < n; i++) { float s = stTap(i, P + N * (abs(dot(N, stX[i].xyz)) * stP[i].x + abs(dot(N, stY[i].xyz)) * stP[i].y + stP[i].z), hit); if (hit) return s; }
  return 1.;
}
float faSunShadowLeaf(vec3 P) {
  int a = int(stA[stI].x), n = a + int(stA[stI].y); bool hit;
  for (int i = a; i < n; i++) { float s = stTap(i, P + faKeyDir * stP[i].w, hit); if (hit) return s; }
  return 1.;
}
float faSunShadowFast(vec3 P) { return faSunShadowLeaf(P); }
#endif
`

export interface Layout { size: number; key: { levels: number; tile: number }; sky: { lights: number; levels: number; tile: number } }
interface Slot { layer: number; x: number; y: number; n: number }
interface Map1 {
  i: number; slot: Slot; R: THREE.Vector3; U: THREE.Vector3; L: THREE.Vector3; a: number; b: number; ha: number; hb: number; top: number; range: number; texel: number
  camera: THREE.OrthographicCamera; light: any; packs: WeakMap<object, Pack>; prox: WeakMap<object, Proxy>
}
interface Pack { n: number; draw: number; cap: number; attrs: Map<string, THREE.InstancedBufferAttribute>; matrix: THREE.InstancedBufferAttribute }
interface Proxy { mesh: THREE.InstancedMesh; geometry: THREE.BufferGeometry; pack: Pack; range: string }
interface Caster { o: any; x: number; y: number; z: number; r: number; min: number; max: number; many: boolean; count: number }

const NONE: THREE.Object3D[] = [], FULL = new THREE.Vector4(), UP = new THREE.Vector3(0, 1, 0)
const YES = { intersectsObject: () => true, intersectsSphere: () => true, intersectsSprite: () => false, intersectsBox: () => true, containsPoint: () => true }
const release = (g: THREE.BufferGeometry) => { g.index = null; g.attributes = {} as any; g.dispose() }

export class StillMaps {
  uniforms: Record<string, THREE.IUniform>
  layout: Layout = { size: 0, key: { levels: 4, tile: 0 }, sky: { lights: 1, levels: 4, tile: 0 } }
  stats = { maps: 0, objects: 0, instances: 0, casters: 0, bytes: 0, texels: [] as number[] }
  private key: Map1[] = []; private sky: Map1[][] = []
  private tex: WebGLTexture | null = null
  private ext = new THREE.ExternalTexture(null)
  private targets: THREE.WebGLRenderTarget[] = []; private fbs: WebGLFramebuffer[] = []
  private casters: Caster[] = []; private parents: [THREE.Object3D, THREE.Object3D[]][] = []
  private gl: WebGL2RenderingContext; private clamp: any; private reversed: boolean
  private dummy = new THREE.Scene(); private tiny = new THREE.WebGLRenderTarget(1, 1, { depthBuffer: false }); private quadCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1)
  private queue: { m: Map1; list: THREE.Object3D[] }[] = []; private turn = 0
  private box = new Float32Array(BINS * 7)
  private s = new THREE.Sphere(); private v = new THREE.Vector3(); private identity = new THREE.Matrix4()

  /** `stock` is three's own shadow pass (r.shadowMap.render as it was before core/shadows.ts took it over). */
  constructor(private r: THREE.WebGLRenderer, stock: Function) {
    this.gl = r.getContext() as WebGL2RenderingContext; this.clamp = this.gl.getExtension('EXT_depth_clamp'); this.reversed = r.capabilities.reversedDepthBuffer === true
    const v4 = (n: number) => ({ value: Array.from({ length: n }, () => new THREE.Vector4()) }), v3 = (n: number) => ({ value: Array.from({ length: n }, () => new THREE.Vector3()) })
    this.uniforms = { stMap: { value: this.ext }, stX: v4(MAPS), stY: v4(MAPS), stZ: v4(MAPS), stT: v4(MAPS), stP: v4(MAPS), stDir: v3(LIGHTS), stE: v3(LIGHTS), stA: v4(LIGHTS), stN: { value: new THREE.Vector4(0, 0, 1e-3, 0) } }
    const map = r.shadowMap as any, before = map.render as Function
    map.render = (l: any, scene: any, camera: any) => {
      if (scene !== this.dummy) return before.call(map, l, scene, camera)
      for (const q of this.queue) { const t = q.m.light.shadow.map as THREE.WebGLRenderTarget, s = q.m.slot; t.scissorTest = true; t.scissor.set(s.x, s.y, s.n, s.n); stock.call(map, [q.m.light], { visible: true, layers: { test: () => false }, children: q.list }, camera) }
    }
  }

  configure(l: Layout): void {
    const o = this.layout; if (JSON.stringify(o) === JSON.stringify(l) && this.tex) return
    this.free(); this.layout = l; const S = l.size, slots: Slot[] = []; let layer = -1, x = S, y = 0, row = 0
    const take = (n: number): Slot => { if (x + n > S) { x = 0; y += row; row = n } if (layer < 0 || y + n > S || row !== n) { layer++; x = 0; y = 0; row = n } const s = { layer, x, y, n }; x += n; return s }
    let i = 0; const mk = (n: number): Map1 => { const slot = take(n); slots.push(slot); return { i: i++, slot, R: new THREE.Vector3(), U: new THREE.Vector3(), L: new THREE.Vector3(), a: 0, b: 0, ha: 1, hb: 1, top: 0, range: 1, texel: 1, camera: new THREE.OrthographicCamera(), light: null, packs: new WeakMap(), prox: new WeakMap() } }
    this.key = Array.from({ length: l.key.levels }, () => mk(l.key.tile)); this.sky = Array.from({ length: l.sky.lights }, () => Array.from({ length: l.sky.levels }, () => mk(l.sky.tile)))
    const gl = this.gl, st = this.r.state as any, layers = layer + 1, t = this.tex = gl.createTexture()!
    st.activeTexture(gl.TEXTURE0); st.bindTexture(gl.TEXTURE_2D_ARRAY, t); gl.texStorage3D(gl.TEXTURE_2D_ARRAY, 1, gl.DEPTH_COMPONENT32F, S, S, layers); this.stats.bytes = S * S * layers * 4
    for (const [k, v] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE], [gl.TEXTURE_COMPARE_FUNC, this.reversed ? gl.GEQUAL : gl.LEQUAL]]) gl.texParameteri(gl.TEXTURE_2D_ARRAY, k, v)
    this.ext.sourceTexture = t; this.ext.name = 'still-shadows'
    for (let k = 0; k < layers; k++) {
      const target = new THREE.WebGLRenderTarget(S, S), fb = gl.createFramebuffer()!; st.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTextureLayer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, t, 0, k); gl.drawBuffers([gl.NONE]); gl.readBuffer(gl.NONE)
      const ok = gl.checkFramebufferStatus(gl.FRAMEBUFFER); if (ok !== gl.FRAMEBUFFER_COMPLETE) console.error('[still] shadow framebuffer', ok.toString(16)); st.bindFramebuffer(gl.FRAMEBUFFER, null); (this.r as any).setRenderTargetFramebuffer(target, fb); this.targets.push(target); this.fbs.push(fb)
    }
    this.r.setRenderTarget(null)
    for (const m of [...this.key, ...this.sky.flat()]) {
      const c = m.camera, s = m.slot; c.layers.enable(SHADOW_ONLY_LAYER); c.matrixAutoUpdate = false; c.matrixWorldAutoUpdate = false; (c as any)._reversedDepth = this.reversed
      const ext = new THREE.Vector2(S / s.n, S / s.n), view = new THREE.Vector4(s.x / s.n, s.y / s.n, 1, 1)
      m.light = { name: 'still' + m.i, isPointLight: false, shadow: { autoUpdate: true, needsUpdate: true, mapSize: new THREE.Vector2(s.n, s.n), map: this.targets[s.layer], camera: c, getFrameExtents: () => ext, getViewportCount: () => 1, getViewport: () => view, getCamera: () => c, getFrustum: () => YES, updateMatrices() {} } }
      this.uniforms.stT.value[m.i].set(s.x / S, s.y / S, s.n / S, s.layer)
    }
  }

  free(): void {
    const gl = this.gl; for (const f of this.fbs) gl.deleteFramebuffer(f); for (const t of this.targets) t.dispose(); if (this.tex) gl.deleteTexture(this.tex)
    this.fbs = []; this.targets = []; this.tex = null; this.ext.sourceTexture = null; this.stats.bytes = 0
  }

  /** Lists everything that throws a shadow. Call when the picture comes to rest and when new things have arrived. Returns a number that changes with the content. */
  collect(scene: THREE.Scene): number {
    const out: Caster[] = this.casters = [], s = this.s; this.parents = []; let sig = 0; scene.updateMatrixWorld()
    const visit = (o: any): void => {
      if (!o.visible) return
      if (o.castShadow && (o.isMesh || o.isLine || o.isPoints)) {
        const u = o.userData?.shadow, g = o.geometry as THREE.BufferGeometry; let r = -1; sig = (Math.imul(sig, 31) + o.id + (o.count ?? 0) * 7 + g.id * 13) | 0
        const many = o.isInstancedMesh && o.instanceMatrix && (o.count < 3000 || o.frustumCulled === false)
        if (!many && o.frustumCulled !== false) { if (o.boundingSphere === null) o.computeBoundingSphere?.(); if (o.boundingSphere) s.copy(o.boundingSphere); else { if (!g.boundingSphere) g.computeBoundingSphere(); s.copy(g.boundingSphere!) } s.applyMatrix4(o.matrixWorld); r = s.radius >= 0 ? s.radius : -1 }
        out.push({ o, x: s.center.x, y: s.center.y, z: s.center.z, r, min: u?.min ?? -1, max: u?.max ?? 1e9, many, count: 0 })
        if (o.children.length) this.parents.push([o, o.children])
      }
      const c = o.children; for (let i = 0; i < c.length; i++) visit(c[i])
    }
    visit(scene); this.stats.casters = out.length; return sig
  }

  /** Cuts the maps of one light to what is in view. `j` holds three numbers 0..1 that shift and turn the grid. */
  private fit(maps: Map1[], L: THREE.Vector3, seen: Seen, fwd: THREE.Vector3, pixel: number, j: number[], only: number): void {
    const U = new THREE.Vector3().copy(fwd).addScaledVector(L, -fwd.dot(L)); if (U.lengthSq() < 0.02) U.crossVectors(L, Math.abs(L.y) > 0.9 ? new THREE.Vector3(1, 0, 0) : UP); U.normalize(); U.applyAxisAngle(L, (j[2] - 0.5) * 0.16)
    const R = new THREE.Vector3().crossVectors(U, L).normalize(), B = this.box, P = seen.at
    for (let i = 0; i < BINS; i++) { const o = i * 7; B[o] = B[o + 2] = B[o + 4] = 1e9; B[o + 1] = B[o + 3] = B[o + 5] = -1e9; B[o + 6] = 0 }
    for (let i = 0, k = 0; i < seen.n; i++, k += 4) {
      const x = P[k], y = P[k + 1], z = P[k + 2], a = x * R.x + y * R.y + z * R.z, b = x * U.x + y * U.y + z * U.z, c = x * L.x + y * L.y + z * L.z, o = P[k + 3] * 7
      if (a < B[o]) B[o] = a; if (a > B[o + 1]) B[o + 1] = a; if (b < B[o + 2]) B[o + 2] = b; if (b > B[o + 3]) B[o + 3] = b; if (c < B[o + 4]) B[o + 4] = c; if (c > B[o + 5]) B[o + 5] = c; B[o + 6]++
    }
    const J = maps.length, n = maps[0].slot.n, best = Array.from({ length: J + 1 }, () => new Float64Array(BINS + 1).fill(Infinity)), cut = Array.from({ length: J + 1 }, () => new Int16Array(BINS + 1)), q = new Float32Array(6); best[0][0] = 0
    // cost(i, k): mean size of a texel in pixels when one map holds the bins i .. k-1
    for (let i = 0; i < BINS; i++) {
      q[0] = q[2] = q[4] = 1e9; q[1] = q[3] = q[5] = -1e9
      for (let k = i + 1; k <= BINS; k++) {
        const o = (k - 1) * 7; for (let e = 0; e < 6; e += 2) { if (B[o + e] < q[e]) q[e] = B[o + e]; if (B[o + e + 1] > q[e + 1]) q[e + 1] = B[o + e + 1] }
        let c = 0; if (q[1] >= q[0]) { const tx = (q[1] - q[0]) / n, ty = (q[3] - q[2]) / n; for (let m = i; m < k; m++) { const w = B[m * 7 + 6]; if (w) { const p = seen.dist[m] * pixel; c += w * Math.max(tx / p, 0.7) * Math.max(ty / p, 0.7) } } }
        for (let l = 0; l < J; l++) if (best[l][i] + c < best[l + 1][k]) { best[l + 1][k] = best[l][i] + c; cut[l + 1][k] = i }
      }
    }
    let hi = BINS; const range: [number, number][] = []; for (let l = J; l > 0; l--) { const lo = cut[l][hi]; range[l - 1] = [lo, hi]; hi = lo }
    maps.forEach((m, l) => {
      if (only >= 0 && l !== only) return
      // the last map holds everything, so that nothing in view is without a shadow
      const [lo, up] = l === J - 1 ? [0, BINS] : range[l]; q[0] = q[2] = q[4] = 1e9; q[1] = q[3] = q[5] = -1e9
      for (let i = lo; i < up; i++) for (let e = 0; e < 6; e += 2) { if (B[i * 7 + e] < q[e]) q[e] = B[i * 7 + e]; if (B[i * 7 + e + 1] > q[e + 1]) q[e + 1] = B[i * 7 + e + 1] }
      if (q[1] < q[0]) { q[0] = fwd.dot(R) - 1; q[1] = q[0] + 2; q[2] = 0; q[3] = 2; q[4] = 0; q[5] = 2 }
      let ha = Math.max((q[1] - q[0]) / 2, 0.4), hb = Math.max((q[3] - q[2]) / 2, 0.4); ha *= 1.03 + 6 / n; hb *= 1.03 + 6 / n; const tx = (2 * ha) / n, ty = (2 * hb) / n
      m.R.copy(R); m.U.copy(U); m.L.copy(L); m.ha = ha; m.hb = hb; m.a = (q[0] + q[1]) / 2 + (j[0] - 0.5) * tx; m.b = (q[2] + q[3]) / 2 + (j[1] - 0.5) * ty; m.texel = Math.sqrt(tx * ty)
      // Room for whatever stands towards the light, however far: 110 m high at most. Pressing it onto the near end instead (depth clamp) lost whole pieces of the shadow of a building when the sun was low: a wedge of
      // sun on the lawn, and the maple before McGraw pale in the evening light. Over such a length 16 bits are too coarse, hence 32.
      const pad = 0.5 + (q[5] - q[4]) * 0.02; m.top = q[5] + pad + Math.min(3200, 110 / Math.max(L.y, 0.03)); m.range = m.top - q[4] + pad
      const c = m.camera; c.left = -ha; c.right = ha; c.bottom = -hb; c.top = hb; c.near = 0; c.far = m.range; c.updateProjectionMatrix()
      c.matrixWorld.makeBasis(R, U, L).setPosition(this.v.set(0, 0, 0).addScaledVector(R, m.a).addScaledVector(U, m.b).addScaledVector(L, m.top)); c.matrixWorldInverse.copy(c.matrixWorld).invert()
      const u = this.uniforms, ka = 1 / (2 * ha), kb = 1 / (2 * hb), kz = (this.reversed ? 1 : -1) / m.range
      u.stX.value[m.i].set(R.x * ka, R.y * ka, R.z * ka, 0.5 - m.a * ka); u.stY.value[m.i].set(U.x * kb, U.y * kb, U.z * kb, 0.5 - m.b * kb)
      // depth from the light's side: (top - p.L) / range, or 1 minus that when depth is reversed
      u.stZ.value[m.i].set(L.x * kz, L.y * kz, L.z * kz, this.reversed ? 1 - m.top / m.range : m.top / m.range)
      const grain = m.range / 4e6; u.stP.value[m.i].set(2 * ha * tx, 2 * hb * ty, 0.12 * Math.max(tx, ty) + 1.5 * grain, 1.2 * Math.max(tx, ty) + 0.004 + 1.5 * grain)
    })
  }

  /** The sun or the moon, seen from a point on its disc. `only`: which of its maps to draw anew (the others keep the point they had), -1 for all. */
  setKey(light: number, dir: THREE.Vector3, E: THREE.Color, seen: Seen, fwd: THREE.Vector3, pixel: number, j: number[], only = -1): void { this.aim(light, this.key, dir, E, 0, seen, fwd, pixel, j, only) }
  /** Direction k of the sky becomes light number `light` of this sub-frame. */
  setSky(light: number, k: number, dir: THREE.Vector3, E: THREE.Color, seen: Seen, fwd: THREE.Vector3, pixel: number, j: number[]): void { this.aim(light, this.sky[k], dir, E, 1, seen, fwd, pixel, j, -1) }
  private aim(light: number, maps: Map1[], dir: THREE.Vector3, E: THREE.Color, sky: number, seen: Seen, fwd: THREE.Vector3, pixel: number, j: number[], only: number): void {
    const L = dir.clone(); if (L.y < 0.035) { L.y = 0.035; L.normalize() }          // maps cannot look along the ground
    this.fit(maps, L, seen, fwd, pixel, j, only); const u = this.uniforms; u.stDir.value[light].copy(dir); u.stE.value[light].set(E.r, E.g, E.b); u.stA.value[light].set(maps[0].i, maps.length, sky, 0)
  }

  /** Draws the maps of the given lights. from: -1 = sun or moon, 0.. = directions of the sky. only: a single map of it. */
  draw(lights: { from: number; only?: number }[]): void {
    const st = this.stats; st.maps = st.objects = st.instances = 0; st.texels = []; this.turn++; this.queue = []
    for (const q of lights) for (const [l, m] of (q.from < 0 ? this.key : this.sky[q.from]).entries()) {
      if (q.only !== undefined && q.only >= 0 && q.only !== l) continue
      const list: THREE.Object3D[] = [], { R, U, L, a, b, ha, hb } = m, low = m.top - m.range; st.maps++; st.texels.push(+(m.texel * 1000).toFixed(1))
      for (const c of this.casters) {
        if (m.texel < c.min || m.texel >= c.max) continue
        if (c.many) { const p = this.instances(c, m); if (p) list.push(p); continue }
        if (c.r >= 0) { if (c.r * 2 < m.texel) continue; if (Math.abs(c.x * R.x + c.y * R.y + c.z * R.z - a) > ha + c.r || Math.abs(c.x * U.x + c.y * U.y + c.z * U.z - b) > hb + c.r || c.x * L.x + c.y * L.y + c.z * L.z < low - c.r) continue }
        list.push(c.o)
      }
      st.objects += list.length; this.queue.push({ m, list })
    }
    const r = this.r, old = r.getRenderTarget(); for (const [o] of this.parents) o.children = NONE
    if (this.clamp) this.gl.enable(this.clamp.DEPTH_CLAMP_EXT)
    r.setRenderTarget(this.tiny); r.render(this.dummy, this.quadCam); if (this.clamp) this.gl.disable(this.clamp.DEPTH_CLAMP_EXT)
    for (const [o, c] of this.parents) o.children = c
    this.queue = []; r.setRenderTarget(old)
  }

  /** The copies of an InstancedMesh that matter to one map, packed together. Same method as core/shadows.ts. */
  private instances(q: Caster, m: Map1): THREE.Object3D | null {
    const o = q.o as THREE.InstancedMesh, any = o as any, g = o.geometry, dm = o.customDepthMaterial ?? o.material
    any.onBeforeShadow(this.r, o, this.quadCam, m.camera, g, dm, null); const count = o.count; any.onAfterShadow(this.r, o, this.quadCam, m.camera, g, dm, null); if (!count) return null
    if (!g.boundingSphere) g.computeBoundingSphere(); const c = g.boundingSphere!.center, R0 = g.boundingSphere!.radius; if (R0 * 2.6 < m.texel) return null
    const M = o.instanceMatrix.array as Float32Array, W = o.matrixWorld, plain = W.equals(this.identity), inst: [string, THREE.InstancedBufferAttribute][] = []; for (const k in g.attributes) if ((g.attributes[k] as any).isInstancedBufferAttribute) inst.push([k, g.attributes[k] as any])
    let p = m.packs.get(o.instanceMatrix)
    if (!p || p.cap < count) { const cap = Math.max(8, Math.ceil(count * 1.3)), mk = (k: number) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(cap * k), k); a.setUsage(THREE.DynamicDrawUsage); return a }; p = { n: 0, draw: -1, cap, matrix: mk(16), attrs: new Map(inst.map(([k, a]) => [k, mk(a.itemSize)])) }; m.packs.set(o.instanceMatrix, p) }
    if (p.draw !== this.turn) {
      p.draw = this.turn; let n = 0; const D = p.matrix.array as Float32Array, s = this.s.center, { R, U, L } = m, low = m.top - m.range
      for (let i = 0; i < count; i++) {
        const q = i * 16, a = M[q], b = M[q + 1], d = M[q + 2], e = M[q + 4], f = M[q + 5], h = M[q + 6]
        s.set(a * c.x + e * c.y + M[q + 8] * c.z + M[q + 12], b * c.x + f * c.y + M[q + 9] * c.z + M[q + 13], d * c.x + h * c.y + M[q + 10] * c.z + M[q + 14]); if (!plain) s.applyMatrix4(W)
        const k = R0 * Math.sqrt(Math.max(a * a + b * b + d * d, e * e + f * f + h * h)) * 1.5 + 0.6
        if (Math.abs(s.dot(R) - m.a) > m.ha + k || Math.abs(s.dot(U) - m.b) > m.hb + k || s.dot(L) < low - k) continue
        for (let j = 0; j < 16; j++) D[n * 16 + j] = M[q + j]
        for (const [k2, src] of inst) { const dst = p.attrs.get(k2); if (!dst) continue; const z = src.itemSize, A = dst.array as Float32Array, B = src.array; for (let j = 0; j < z; j++) A[n * z + j] = B[i * z + j] }
        n++
      }
      p.n = n; if (n) for (const a of [p.matrix, ...p.attrs.values()]) { a.clearUpdateRanges(); a.addUpdateRange(0, n * a.itemSize); a.needsUpdate = true }
    }
    if (!p.n) return null; this.stats.instances += p.n
    const range = `${g.id}|${g.index?.id ?? 0}`; let x = m.prox.get(o)
    if (!x || x.pack !== p || x.range !== range) {
      if (x) release(x.geometry); const k = new THREE.BufferGeometry(); k.setIndex(g.index); for (const n in g.attributes) k.setAttribute(n, p.attrs.get(n) ?? g.attributes[n]); k.groups = g.groups; k.boundingSphere = g.boundingSphere
      const i = new THREE.InstancedMesh(k, o.material, 1); i.instanceMatrix = p.matrix; i.matrixWorld = o.matrixWorld; i.matrixAutoUpdate = false; i.castShadow = true; i.frustumCulled = false; i.name = `${o.name} still${m.i}`; x = { mesh: i, geometry: k, pack: p, range }; m.prox.set(o, x)
    }
    x.geometry.drawRange = g.drawRange; x.mesh.material = o.material; x.mesh.customDepthMaterial = o.customDepthMaterial; x.mesh.count = p.n; x.mesh.layers = o.layers; return x.mesh
  }
}
