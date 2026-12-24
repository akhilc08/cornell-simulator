// Leaves coming down around the visitor in autumn, and petals in spring. Each one lets go of a real tree nearby, has that tree's own colour, drifts with the
// wind and comes to rest on the ground that is there. The path is a formula in the vertex shader; the processor only decides where the next one starts.
import * as THREE from 'three'
import type { Ctx } from '../../core/types'
import { FLAG, type TreeSet } from './placement'

const REACH = 44, STRIDE = 16
// atlas row (0 maple, 1 red maple, 2 oak, 3 oval), length with stalk in metres, how freely it drops in late October
const KIND: Record<string, [number, number, number]> = {
  sugar_maple: [0, 0.17, 1.2], norway_maple: [0, 0.18, 0.7], london_plane: [0, 0.23, 0.5], red_maple: [1, 0.135, 1.2], red_oak: [2, 0.19, 0.5], pin_oak: [2, 0.15, 0.3], elm: [3, 0.11, 1], linden: [3, 0.1, 1], birch: [3, 0.075, 1.2], beech: [3, 0.1, 0.35],
  ginkgo: [3, 0.085, 1], ash_walnut: [3, 0.1, 1.2], honeylocust: [3, 0.035, 1.6], crabapple: [3, 0.07, 0.8], cherry: [3, 0.1, 0.9], magnolia: [3, 0.15, 0.6],
}
const LUM = [0.318, 0.268, 0.454, 0.356, 0.503, 0.115, 0.349, 0.346, 0.241, 0.289, 0.255, 0.225, 0.592, 0.689, 0.459, 0.3]   // mean luminance of the scans, from leaf_atlas.py

const VERT = /* glsl */`
attribute vec4 iA, iB, iC, iD; uniform float uTime; varying vec4 vLeafC; flat varying float vLeafK; varying vec2 vLeafUv;
mat3 lfAxis(vec3 a, float t) { float c = cos(t), s = sin(t); return mat3(c) + (1. - c) * outerProduct(a, a) + s * mat3(0., a.z, -a.y, -a.z, 0., a.x, a.y, -a.x, 0.); }
void leaf(out vec3 P, out vec3 N) {
  float age = uTime - iA.w, D = iB.y, end = D + iB.z, seed = iB.w, r1 = fract(seed * 7.13), r2 = fract(seed * 23.7), r3 = fract(seed * 91.3); vec2 q = position.xy;
  vLeafC = iD; vLeafK = iC.w; vLeafUv = q + .5;
  if (age < 0. || age > end || iC.z <= 0.) { P = vec3(1e6); N = vec3(0., 1., 0.); return; }
  float u = min(age, D), tau = .4, go = (u - tau * (1. - exp(-u / tau))) / (D - tau * (1. - exp(-D / tau)));         // from rest to a steady sink
  float air = smoothstep(0., .7, u) * smoothstep(D, D - .5, u), down = smoothstep(D - .35, D, u);
  float w = mix(1.9, 3.4, r1), ph = r2 * 6.283, swing = sin(w * u + ph), amp = mix(.18, .55, r3) * (iC.z / .15 * .5 + .5);
  vec2 dir = vec2(cos(ph * 3.), sin(ph * 3.));
  P = iA.xyz + vec3(iC.x, 0., iC.y) * go; P.xz += dir * amp * swing * air; P.y = mix(iA.y, iB.x, go) + .07 * amp / .3 * cos(2. * (w * u + ph)) * air;
  // two in three rock from side to side and tip into the swing, the others tumble; both end flat, either face up
  bool tumble = r3 > .62; float turns = floor(D * mix(.9, 2.2, r1)) * 3.14159, roll = tumble ? turns * u / D : cos(w * u + ph) * .95 * air + (r2 > .5 ? 3.14159 : 0.);
  float yaw = seed * 40. + u * mix(-1.4, 1.4, r2) * (tumble ? 2. : 1.);
  vec3 ax = vec3(-dir.y, 0., dir.x); mat3 R = lfAxis(ax, roll) * lfAxis(vec3(0., 1., 0.), yaw); float lie = (r1 - .5) * .5 * down; R = lfAxis(vec3(dir.x, 0., dir.y), lie) * R;
  float curl = mix(.10, .5, r2) * (r1 > .3 ? 1. : -1.), size = iC.z * smoothstep(0., .25, age) * smoothstep(end, end - .7, age);
  vec3 p = vec3(q.x, curl * (q.x * q.x * 1.6 + (q.y - .1) * (q.y - .1) * .8 - .12), -q.y), n = normalize(vec3(-curl * 3.2 * q.x, 1., curl * 1.6 * (q.y - .1)));
  P += R * p * size; N = R * n;
}`

export class LeafFall {
  mesh?: THREE.Mesh
  private n = 900; private data!: THREE.InstancedInterleavedBuffer; private a!: Float32Array
  private near: number[] = []; private cum: number[] = []; private total = 0; private scan = 0; private last = new THREE.Vector3(1e9, 0, 0); private alive = 0; private petals = false; private cursor = 0

  constructor(private ctx: Ctx, private T: TreeSet) {}

  async load(): Promise<void> {
    const tex = await this.ctx.assets.image('trees/trees.leaves.webp', { srgb: true })
    const p = new THREE.PlaneGeometry(1, 1, 2, 2), g = new THREE.InstancedBufferGeometry(); g.setIndex(p.index); g.setAttribute('position', p.getAttribute('position')); g.setAttribute('normal', p.getAttribute('normal'))
    this.a = new Float32Array(this.n * STRIDE); this.data = new THREE.InstancedInterleavedBuffer(this.a, STRIDE, 1); this.data.setUsage(THREE.DynamicDrawUsage)
    ;['iA', 'iB', 'iC', 'iD'].forEach((k, i) => g.setAttribute(k, new THREE.InterleavedBufferAttribute(this.data, 4, i * 4))); g.instanceCount = this.n
    const m = new THREE.MeshStandardMaterial({ roughness: 0.62, side: THREE.DoubleSide, alphaToCoverage: true }), u = { lfMap: { value: tex }, lfLum: { value: LUM }, uTime: this.ctx.globals.uTime }
    m.onBeforeCompile = s => {
      Object.assign(s.uniforms, u)
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + VERT).replace('#include <beginnormal_vertex>', 'vec3 lfP, objectNormal; leaf(lfP, objectNormal);').replace('#include <begin_vertex>', 'vec3 transformed = lfP;')
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D lfMap; uniform float lfLum[16]; varying vec4 vLeafC; flat varying float vLeafK; varying vec2 vLeafUv;')
        .replace('#include <map_fragment>', `{ int k = int(vLeafK + .5), row = k / 4; vec2 cell = vec2(float(k - row * 4), float(row)), uv = (cell + vec2(vLeafUv.x, 1. - vLeafUv.y)) * .25; vec4 t = texture2D(lfMap, uv);
          float a = (t.a - .5) / max(fwidth(t.a), 1e-3) + .5; if (a < .5) discard; float L = dot(t.rgb, vec3(.3, .59, .11)) / lfLum[k];
          vec3 own = t.rgb * .28 / lfLum[k], tree = vLeafC.rgb * mix(1., L, .85); diffuseColor.rgb = min(mix(own, tree, vLeafC.a), vec3(.75)); }`)
    }
    m.customProgramCacheKey = () => 'leaf-fall-1'
    this.ctx.shade(m, { translucent: 0.55, snow: 0, wet: 0.6, moves: -1.2 })
    this.mesh = new THREE.Mesh(g, m); this.mesh.name = 'falling leaves'; this.mesh.frustumCulled = false; this.mesh.receiveShadow = true; this.mesh.matrixAutoUpdate = false; this.mesh.visible = false; this.ctx.scene.add(this.mesh)
  }

  /** Which trees may drop something here, and how readily. */
  private look(): void {
    const T = this.T, c = this.ctx.camera.position, w = this.ctx.globals.uSeason.value, i0 = Math.floor((c.x - REACH - T.x0) / T.cell), i1 = Math.floor((c.x + REACH - T.x0) / T.cell), j0 = Math.floor((T.zS - c.z - REACH) / T.cell), j1 = Math.floor((T.zS - c.z + REACH) / T.cell)
    this.near.length = this.cum.length = 0; this.total = 0; this.petals = w.x > 0.4
    for (let j = Math.max(j0, 0); j <= Math.min(j1, T.ny - 1); j++) for (let i = Math.max(i0, 0); i <= Math.min(i1, T.nx - 1); i++) for (let k = T.start[j * T.nx + i]; k < T.start[j * T.nx + i + 1]; k++) {
      if (T.flags[k] & FLAG.evergreen) continue
      const dx = T.x[k] - c.x, dz = T.z[k] - c.z, d = Math.hypot(dx, dz), key = T.species[T.sp[k]], q = KIND[key]; if (!q || d > REACH || T.y[k] > c.y + 30 || T.y[k] + T.h[k] < c.y - 34) continue
      const bloom = key === 'cherry' || key === 'crabapple' || key === 'magnolia'
      const f = this.petals ? (bloom ? 6 * w.x : 0) : q[2] * w.z * Math.max(0.1, 1 + T.cover[k] * 0.7); if (f <= 0) continue
      this.total += T.r[k] * T.r[k] * f * (1 - 0.5 * d / REACH); this.near.push(k); this.cum.push(this.total)
    }
  }

  private spawn(i: number, now: number, age: number): boolean {
    if (!this.near.length) return false
    const T = this.T, R = Math.random, u = R() * this.total; let lo = 0, hi = this.cum.length - 1; while (lo < hi) { const m = (lo + hi) >> 1; if (this.cum[m] < u) lo = m + 1; else hi = m }
    const k = this.near[lo], q = KIND[T.species[T.sp[k]]], b = T.base[k], h = T.h[k], r = T.r[k], t = 0.08 + 0.8 * Math.pow(R(), 1.4), wide = Math.sqrt(Math.max(0, 1 - (2 * t - 0.9) ** 2)), an = R() * 6.283, rr = r * wide * Math.sqrt(0.25 + 0.75 * R())
    const x = T.x[k] + T.cx[k] * 0.5 + Math.cos(an) * rr, z = T.z[k] + T.cz[k] * 0.5 + Math.sin(an) * rr, y = T.y[k] + b + (h - b) * t, sink = this.petals ? 0.55 + 0.4 * R() : 0.75 + 0.75 * R(), g = this.ctx.globals.uWind.value
    const D0 = Math.max(0.8, (y - T.y[k]) / sink), carry = 0.35 + 0.4 * R(), dx = g.x * carry * D0, dz = g.z * carry * D0, y1 = this.ctx.heightAt(x + dx, z + dz, y); if (!(y1 < y - 0.4)) return false
    const s = this.ctx.surfaceAt(x + dx, z + dz); if (s === 'water') return false
    const D = (y - y1) / sink, a = this.a, o = i * STRIDE, fall = T.fall, f = k * 4, has = fall[f + 3] > 0.25
    a[o] = x; a[o + 1] = y; a[o + 2] = z; a[o + 3] = now - age * (D + 9); a[o + 4] = y1 + (s === 'grass' ? 0.03 : 0.012); a[o + 5] = D; a[o + 6] = 5 + 9 * R(); a[o + 7] = R()
    a[o + 8] = dx; a[o + 9] = dz; a[o + 10] = (this.petals ? 0.017 : q[1] * 1.08) * (0.7 + 0.5 * R()); a[o + 11] = this.petals ? 13 : q[0] * 4 + Math.floor(R() * 3.999)
    if (this.petals) { const p = T.flags[k] & FLAG.white ? 0 : 0.6 + 0.4 * R(); a[o + 12] = 0.78; a[o + 13] = 0.76 - 0.36 * p; a[o + 14] = 0.74 - 0.26 * p; a[o + 15] = 1 }
    else { const v = 0.8 + 0.45 * R(); a[o + 12] = fall[f] * v; a[o + 13] = fall[f + 1] * v; a[o + 14] = fall[f + 2] * v; a[o + 15] = has ? 0.62 : 0 }
    return true
  }

  update(): void {
    const m = this.mesh; if (!m) return
    const g = this.ctx.globals, w = g.uSeason.value, on = w.z > 0.3 || w.x > 0.4, c = this.ctx.camera.position, now = g.uTime.value
    if (!on) { m.visible = false; this.last.setX(1e9); return }
    const jump = this.last.distanceTo(c) > 30 || this.petals !== w.x > 0.4
    if (jump || now > this.scan) { this.look(); this.scan = now + 0.6; if (jump) this.last.copy(c); else this.last.lerp(c, 1) }
    // how many are about: a mature maple lets go of a leaf or two a second, more in a gust
    const wind = Math.min(1.4, g.uWind.value.length()), gust = 0.55 + 0.28 * Math.sin(now * 0.9) + 0.17 * Math.sin(now * 2.07 + 1), want = Math.min(this.n, Math.round(this.total * 0.55 * (0.35 + 0.9 * wind * (0.4 + gust)))), a = this.a
    this.alive = 0; let any = false
    const start = this.cursor
    for (let q = 0; q < this.n; q++) {
      const i = (start + q) % this.n, o = i * STRIDE, live = a[o + 10] > 0 && now - a[o + 3] < a[o + 5] + a[o + 6]
      if (live && !jump) { this.alive++; continue }
      if (this.alive + (this.n - q) <= 0) break
      if (jump) { a[o + 10] = 0; if (q < want) { if (this.spawn(i, now, Math.random())) this.alive++ } any = true; if (q >= want) continue }
      else if (this.alive < want && this.near.length) { if (this.spawn(i, now, 0)) { this.alive++; this.data.addUpdateRange(o, STRIDE); any = true } else a[o + 10] = 0; this.cursor = i }
    }
    if (any) { if (jump) this.data.clearUpdateRanges(); this.data.needsUpdate = true }
    m.visible = this.alive > 0
  }

  dispose(): void { this.mesh?.removeFromParent(); this.mesh?.geometry.dispose(); (this.mesh?.material as THREE.Material | undefined)?.dispose() }
}
