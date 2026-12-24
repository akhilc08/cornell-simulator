// The scooters of the others. The visitor's own has 28,000 triangles; these have some hundreds, and a whole fleet is one draw call. Same sizes, same black, so hands and feet fit.
import * as THREE from 'three'
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js'
import type { Ctx } from '../../../core/types'
import { MOTION_CODE } from '../../../core/motion'
import { at, bar, paint, BLACK, FRONT, GRIP, HEAD, RAKE, REAR, WHEEL, type Look, type Riding } from '../scooter'

/** Scooters in four parts for riders who are near, and in one piece for the others. */
const NEAR = 16, FAR = 140, SOFT: Look = [.022, .9], TYRE: Look = [.024, .82], DARK: Look = [.05, .42], METAL: Look = [.2, .34]
const box = (w: number, h: number, d: number, l: Look, x: number, y: number, z: number, rx = 0, glow?: [number, number, number]) => paint(at(new THREE.BoxGeometry(w, h, d), x, y, z, rx), l, glow)
const wheel = (n: number) => mergeGeometries([paint(new THREE.CylinderGeometry(WHEEL, WHEEL, .036, n).rotateZ(Math.PI / 2), TYRE), paint(new THREE.CylinderGeometry(.08, .08, .046, n >> 1).rotateZ(Math.PI / 2), DARK), ...(n > 10 ? [paint(new THREE.CylinderGeometry(.021, .021, .09, 7).rotateZ(Math.PI / 2), METAL)] : [])])!
function frame(): THREE.BufferGeometry { return mergeGeometries([box(.166, .044, .62, BLACK, 0, .129, -.05), box(.146, .006, .53, [.03, .97], 0, .153, -.055), box(.058, .046, .25, BLACK, 0, .188, .318, -.62), bar([0, HEAD.y - .055, HEAD.z + .012], [0, HEAD.y + .062, HEAD.z - .0125], .028, BLACK, .028, 9), box(.014, .04, .21, BLACK, .05, .127, -.43), box(.014, .04, .21, BLACK, -.05, .127, -.43), box(.07, .008, .13, BLACK, 0, .272, -.5), box(.07, .008, .1, BLACK, 0, .24, -.605, -.75), box(.044, .024, .016, [.25, .3], 0, .19, -.636, .5, [1, .03, .02])])! }
const AXLE = new THREE.Vector3(0, WHEEL - HEAD.y, FRONT - HEAD.z).applyAxisAngle(new THREE.Vector3(1, 0, 0), RAKE)
function steering(): THREE.BufferGeometry { const y0 = -.055, top = GRIP.y, s = [1, -1]; return mergeGeometries([bar([0, y0 - .03, 0], [0, top, 0], .0195, BLACK, .0165, 8), box(.108, .03, .046, BLACK, 0, y0 - .034, .004), ...s.map(k => bar([k * .044, y0 - .03, .004], [k * .044, AXLE.y, AXLE.z], .0125, BLACK, .0115, 5)), bar([-.16, top, 0], [.16, top, 0], .0135, BLACK, .0135, 7), ...s.map(k => bar([k * .15, top, 0], [k * .266, top, 0], .0175, SOFT, .0175, 8)), box(.066, .034, .056, DARK, 0, top + .012, .002, .35), bar([.165, top - .006, .046], [.252, top - .008, .05], .0048, METAL, .0048, 5), box(.064, .008, .15, BLACK, 0, AXLE.y + .142, AXLE.z), paint(at(new THREE.CylinderGeometry(.021, .023, .054, 9).rotateX(Math.PI / 2), 0, top - .085, .038), [.4, .1], [.9, .95, 1])])! }
/** All of it in one piece, for the distance. */
function whole(): THREE.BufferGeometry { const m = new THREE.Matrix4().makeRotationX(-RAKE).setPosition(HEAD), top = new THREE.Vector3(0, GRIP.y, 0).applyMatrix4(m), low = new THREE.Vector3(0, 0, 0).applyMatrix4(m); return mergeGeometries([box(.166, .06, .84, BLACK, 0, .135, .02), bar([0, .13, FRONT - .02], [low.x, low.y, low.z], .03, BLACK, .025, 4), bar([low.x, low.y, low.z], [top.x, top.y, top.z], .02, BLACK, .018, 4), box(.52, .034, .034, SOFT, top.x, top.y, top.z), at(wheel(8), 0, WHEEL, REAR), at(wheel(8), 0, WHEEL, FRONT)])! }

/** One scooter of the fleet, with the same face as the visitor's own (scooter.ts), as far as the rider needs it. */
export interface Machine { hand: THREE.Matrix4; place(r: Riding, dark: number): void; free(): void }

export class Fleet {
  mesh: THREE.BatchedMesh; tris: [number, number]
  pools: THREE.InstancedMesh; private glow = { value: 0 }; private near: (Machine | null)[] = Array(NEAR).fill(null); private far = new Map<number, number>(); private open: number[] = []; private was: THREE.DataTexture; private seen = new Uint8Array(NEAR * 4 + FAR); private drawn = new Uint8Array(NEAR * 4 + FAR)
  private A = new THREE.Matrix4(); private B = new THREE.Matrix4(); private M = new THREE.Matrix4(); private E = new THREE.Euler(); private lit = 0; private ids: number[]
  constructor(ctx: Ctx) {
    const G = [frame(), steering(), wheel(18), whole()], n = (g: THREE.BufferGeometry) => g.getAttribute('position').count, all = NEAR * 4 + FAR; this.tris = [(n(G[0]) + n(G[1]) + 2 * n(G[2])) / 3, n(G[3]) / 3]
    const m = new THREE.MeshStandardMaterial({ vertexColors: true, metalness: 0, roughness: 1, emissive: 0xffffff, emissiveIntensity: 1 }), glow = this.glow; m.name = 'scooters'
    const b = this.mesh = new THREE.BatchedMesh(all, G.reduce((s, g) => s + n(g), 0), 0, m), T = (b as any)._matricesTexture as THREE.DataTexture; this.was = new THREE.DataTexture(new Float32Array((T.image.data as Float32Array).length), T.image.width, T.image.height, THREE.RGBAFormat, THREE.FloatType)
    m.onBeforeCompile = s => {
      s.uniforms.uLamp = glow; s.uniforms.uWas = { value: this.was }; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aGlow; varying vec4 vGlow; uniform highp sampler2D uWas; flat varying float vPMe; varying vec3 vPOld, vPNew;')
        // Where every point was in the last picture, as in scooter.ts: that matrix stands at the same place of a second table.
        .replace('#include <begin_vertex>', '#include <begin_vertex>\nvGlow = aGlow; vPMe = 1.; { int w = textureSize(uWas, 0).x, j = int(getIndirectIndex(gl_DrawID)) * 4, x = j % w, y = j / w; mat4 old = mat4(texelFetch(uWas, ivec2(x, y), 0), texelFetch(uWas, ivec2(x + 1, y), 0), texelFetch(uWas, ivec2(x + 2, y), 0), texelFetch(uWas, ivec2(x + 3, y), 0)), pv = projectionMatrix * viewMatrix; vPOld = (pv * old * vec4(position, 1.)).xyw; vPNew = (pv * batchingMatrix * vec4(position, 1.)).xyw; }')
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec4 vGlow; uniform float uLamp; flat varying float vPMe; varying vec3 vPOld, vPNew;\n' + MOTION_CODE + '\nfloat pLimb() { return motionCode((vPOld.xy / vPOld.z - vPNew.xy / vPNew.z) * .5); }').replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vGlow.a;').replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance = vGlow.rgb * uLamp;')
    }
    m.defines = { ...(m.defines ?? {}), FA_LIMB: 1 }; m.customProgramCacheKey = () => 'scooters'; ctx.shade(m, { snow: 0, wet: .2, moves: -1 })
    const id = this.ids = G.map(g => b.addGeometry(g)); for (let i = 0; i < NEAR; i++) for (const k of [0, 1, 2, 2]) b.setVisibleAt(b.addInstance(id[k]), false); for (let i = 0; i < FAR; i++) { b.setVisibleAt(b.addInstance(id[3]), false); this.open.push(FAR - 1 - i) }
    b.name = 'scooters'; b.castShadow = b.receiveShadow = true; b.frustumCulled = false; b.perObjectFrustumCulled = false; b.sortObjects = false; b.visible = false; b.raycast = () => {}; ctx.scene.add(b)
    const q = new THREE.PlaneGeometry(4.2, 7.5).rotateX(-Math.PI / 2).translate(0, .1, 4.6), pm = new THREE.ShaderMaterial({ name: 'scooters-light', transparent: true, depthWrite: false, toneMapped: false, blending: THREE.AdditiveBlending, uniforms: { uLamp: glow, uNits: ctx.globals.uNits }, vertexShader: 'varying vec2 vP; void main(){ vP = position.xz; gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.); }', fragmentShader: 'varying vec2 vP; uniform float uLamp, uNits; void main(){ float z = vP.y, w = .28 * z + .1, a = exp(-pow(vP.x / w, 2.) * 1.6) * smoothstep(.85, 1.8, z) * exp(-(z - 1.8) * .55) * (1. - smoothstep(6.5, 8.3, z)); gl_FragColor = vec4(vec3(1., .96, .88) * a * uNits * min(uLamp, 1.) * 16., 0.); }' })
    this.pools = new THREE.InstancedMesh(q, pm, NEAR); this.pools.name = 'scooters light'; this.pools.visible = false; this.pools.count = 0; this.pools.renderOrder = 900; this.pools.frustumCulled = false; this.pools.raycast = () => {}; ctx.scene.add(this.pools)
  }
  /** Before anybody is placed: what this picture shows becomes what the last one showed. */
  begin(): void { (this.was.image.data as Float32Array).set((this.mesh as any)._matricesTexture.image.data); this.drawn.fill(0); this.lit = 0 }
  end(): void {
    let any = false; const D = this.drawn, S = this.seen, W = this.was.image.data as Float32Array, N = (this.mesh as any)._matricesTexture.image.data as Float32Array
    for (let i = 0; i < D.length; i++) { if (D[i]) any = true; if (D[i] !== S[i]) { this.mesh.setVisibleAt(i, !!D[i]); if (D[i]) for (let k = i * 16; k < i * 16 + 16; k++) W[k] = N[k] } S[i] = D[i] }
    this.mesh.visible = any; if (any) this.was.needsUpdate = true; this.pools.count = this.lit; this.pools.visible = this.lit > 0; if (this.lit) this.pools.instanceMatrix.needsUpdate = true
  }
  /** A machine for a rider who is near, or null when all are out. */
  take(): Machine | null {
    const i = this.near.indexOf(null); if (i < 0) return null; const { mesh, M, A, B, E } = this, put = (k: number, m: THREE.Matrix4) => { mesh.setMatrixAt(i * 4 + k, m); this.drawn[i * 4 + k] = 1 }
    const o: Machine = { hand: new THREE.Matrix4(), free: () => { this.near[i] = null }, place: (r, dark) => {
      if (r.open <= .01) return; const k = .55 + .45 * r.open; this.glow.value = dark > .05 ? 900 * dark : 0; M.makeRotationFromEuler(E.set(r.pitch, r.yaw, r.roll, 'YXZ')).setPosition(r.x, r.y, r.z).multiply(A.makeScale(k, k, k)); put(0, M)
      A.makeRotationX(-RAKE - (1 - r.open) * 1.5).setPosition(HEAD); B.makeRotationY(r.steer); o.hand.copy(M).multiply(A).multiply(B); put(1, o.hand); B.makeRotationX(r.spin).setPosition(AXLE); put(2, A.copy(o.hand).multiply(B)); B.makeRotationX(r.spin).setPosition(0, WHEEL, REAR); put(3, A.copy(M).multiply(B))
      if (dark > .05 && r.open > .9 && this.lit < NEAR) this.pools.setMatrixAt(this.lit++, A.makeRotationFromEuler(E.set(r.pitch, r.yaw + r.steer * .6, 0, 'YXZ')).setPosition(r.x, r.y, r.z)) } }
    return this.near[i] = o
  }
  /** Somebody riding far off, by their number. */
  put(id: number, x: number, y: number, z: number, yaw: number, dark: number): void { let i = this.far.get(id); if (i === undefined) { i = this.open.pop(); if (i === undefined) return; this.far.set(id, i) } const k = NEAR * 4 + i; this.glow.value = dark > .05 ? 900 * dark : 0; this.mesh.setMatrixAt(k, this.M.makeRotationY(yaw).setPosition(x, y, z)); this.drawn[k] = 1 }
  drop(id: number): void { const i = this.far.get(id); if (i !== undefined) { this.far.delete(id); this.open.push(i) } }
}
