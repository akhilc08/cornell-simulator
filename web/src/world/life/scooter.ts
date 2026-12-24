// The visitor's electric scooter: matt black, no name on it. Built here from plain shapes; four parts (frame, bar with fork, two wheels) in one batch, so it is one draw call.
// Its own axes: +z forward, +y up, +x left, the ground at y = 0 half way between the wheels. Metres.
import * as THREE from 'three'
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js'
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'
import type { Ctx } from '../../core/types'
import { MOTION_CODE } from '../../core/motion'

export const WHEEL = 0.125, REAR = -0.5, FRONT = 0.52, DECK = 0.158, HEAD = new THREE.Vector3(0, 0.27, 0.445), RAKE = 0.2, GRIP = new THREE.Vector3(0.208, 0.845, 0.0)
export type Look = [number, number]                                             // albedo, roughness
export const BLACK: Look = [0.018, 0.55], SOFT: Look = [0.022, 0.9], TAPE: Look = [0.03, 0.97], TYRE: Look = [0.024, 0.82], METAL: Look = [0.2, 0.34], DARK: Look = [0.05, 0.42]

export function paint(g: THREE.BufferGeometry, l: Look, glow: [number, number, number] = [0, 0, 0]): THREE.BufferGeometry {
  if (g.index) g = g.toNonIndexed(); const n = g.getAttribute('position').count, c = new Float32Array(n * 3).fill(l[0]), e = new Float32Array(n * 4); for (let i = 0; i < n; i++) { e[i * 4] = glow[0]; e[i * 4 + 1] = glow[1]; e[i * 4 + 2] = glow[2]; e[i * 4 + 3] = l[1] }
  g.deleteAttribute('uv'); g.setAttribute('color', new THREE.BufferAttribute(c, 3)); g.setAttribute('aGlow', new THREE.BufferAttribute(e, 4)); return g
}
export const at = (g: THREE.BufferGeometry, x: number, y: number, z: number, rx = 0, ry = 0, rz = 0) => g.applyMatrix4(new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(rx, ry, rz)).setPosition(x, y, z))
const box = (w: number, h: number, d: number, r: number, l: Look, x: number, y: number, z: number, rx = 0, ry = 0, rz = 0, glow?: [number, number, number]) => paint(at(new RoundedBoxGeometry(w, h, d, 3, r), x, y, z, rx, ry, rz), l, glow)
/** Round bar between two points. */
export function bar(a: number[], b: number[], r: number, l: Look, r2 = r, n = 18): THREE.BufferGeometry {
  const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A), g = new THREE.CylinderGeometry(r2, r, d.length(), n, 1); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize())); g.translate((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2); return paint(g, l)
}
function wheel(motor: boolean): THREE.BufferGeometry {
  const p: THREE.BufferGeometry[] = [], X = (g: THREE.BufferGeometry) => g.rotateZ(Math.PI / 2)
  p.push(paint(X(new THREE.LatheGeometry([[.082, -.021], [.096, -.0245], [.112, -.0225], [.1215, -.014], [.125, 0], [.1215, .014], [.112, .0225], [.096, .0245], [.082, .021]].map(v => new THREE.Vector2(v[0], v[1])), 44)), TYRE))
  for (let i = 0; i < 36; i++) { const a = i / 36 * Math.PI * 2; p.push(paint(at(new THREE.BoxGeometry(.026, .0022, .006), (i % 2 ? .004 : -.004), Math.cos(a) * .1246, Math.sin(a) * .1246, a), TYRE)) }      // tread
  p.push(paint(X(new THREE.LatheGeometry([[.074, -.0235], [.084, -.0225], [.0845, .0225], [.074, .0235], [.072, 0], [.074, -.0235]].map(v => new THREE.Vector2(v[0], v[1])), 40)), DARK))
  if (motor) p.push(paint(X(new THREE.CylinderGeometry(.062, .062, .044, 36)), DARK), paint(X(new THREE.CylinderGeometry(.05, .05, .05, 36)), BLACK)); else p.push(paint(X(new THREE.CylinderGeometry(.021, .021, .05, 20)), DARK))
  for (let i = 0; i < 5; i++) { const a = i / 5 * Math.PI * 2; p.push(paint(at(new RoundedBoxGeometry(.026, .062, .017, 2, .005), 0, Math.cos(a) * .05, Math.sin(a) * .05, a), DARK)) }
  if (!motor) p.push(paint(at(X(new THREE.CylinderGeometry(.056, .056, .0025, 32)), .021, 0, 0), METAL))                                                                                        // brake disc
  p.push(paint(X(new THREE.CylinderGeometry(.008, .008, .092, 14)), METAL)); return mergeGeometries(p)!
}
/** A curved guard over a wheel. */
function fender(from: number, to: number, r: number, w: number): THREE.BufferGeometry { const n = 14, V: number[] = [], I: number[] = []; for (let i = 0; i <= n; i++) { const a = from + (to - from) * i / n; for (const [x, q] of [[-w / 2, r - .012], [-w / 2 + .006, r], [w / 2 - .006, r], [w / 2, r - .012], [w / 2 - .008, r - .008], [-w / 2 + .008, r - .008]]) V.push(x, Math.cos(a) * q, Math.sin(a) * q) } for (let i = 0; i < n; i++) for (let k = 0; k < 6; k++) { const a = i * 6 + k, b = i * 6 + (k + 1) % 6; I.push(a, b, a + 6, b, b + 6, a + 6) } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(V, 3)); g.setIndex(I); const f = g.toNonIndexed(); f.computeVertexNormals(); return f }

function frame(): THREE.BufferGeometry {
  const p: THREE.BufferGeometry[] = [box(.166, .046, .62, .014, BLACK, 0, .128, -.05), box(.146, .0045, .53, .002, TAPE, 0, .1535, -.055), box(.172, .012, .6, .005, DARK, 0, .118, -.05)]
  for (let i = 0; i < 7; i++) p.push(box(.146, .0018, .012, .0006, SOFT, 0, .1563, -.27 + i * .072))
  // neck up to the head tube, reinforced
  p.push(box(.06, .046, .23, .012, BLACK, 0, .188, .318, -.62), box(.05, .03, .12, .01, BLACK, 0, .15, .29, -.2)); const a = [0, HEAD.y - .055, HEAD.z + .012], b = [0, HEAD.y + .055, HEAD.z - .011]; p.push(bar(a, b, .027, BLACK, .027, 24), bar([0, HEAD.y + .05, HEAD.z - .01], [0, HEAD.y + .062, HEAD.z - .0125], .031, METAL, .031, 24))
  // rear: two arms, guard, light
  for (const s of [1, -1]) p.push(box(.014, .04, .21, .005, BLACK, s * .05, .127, -.43), paint(at(new THREE.CylinderGeometry(.017, .017, .012, 18).rotateZ(Math.PI / 2), s * .058, WHEEL, REAR), DARK), box(.004, .014, .12, .0015, SOFT, s * .085, .128, -.2))
  p.push(paint(at(fender(-1.75, .55, .146, .07), 0, WHEEL, REAR), BLACK), box(.044, .022, .014, .005, DARK, 0, .19, -.632, .5), box(.036, .015, .008, .003, [.25, .3], 0, .1895, -.639, .5, 0, 0, [1, .03, .02]))
  p.push(bar([.06, .11, -.02], [.085, .1, .17], .0065, METAL, .0055, 10)); return mergeGeometries(p.map(g => g))!                                                          // folded stand
}
/** Everything that turns with the bar. Origin at the head tube, y along the stem. */
function steering(): THREE.BufferGeometry {
  const y0 = -.055, top = GRIP.y, p: THREE.BufferGeometry[] = [bar([0, y0 - .03, 0], [0, .1, 0], .0205, BLACK, .0205, 22), bar([0, .1, 0], [0, top, 0], .0185, BLACK, .0165, 22), box(.05, .062, .054, .012, DARK, 0, .1, 0), box(.018, .034, .03, .006, METAL, .03, .1, -.004)]
  // fork: from the crown down to the front axle, which lies ahead of the stem's line
  const axle = new THREE.Vector3(0, WHEEL - HEAD.y, FRONT - HEAD.z).applyAxisAngle(new THREE.Vector3(1, 0, 0), RAKE); p.push(box(.108, .03, .046, .01, BLACK, 0, y0 - .034, .004)); for (const s of [1, -1]) p.push(bar([s * .044, y0 - .03, .004], [s * .044, axle.y, axle.z], .0125, BLACK, .0115, 14), paint(at(new THREE.CylinderGeometry(.016, .016, .012, 18).rotateZ(Math.PI / 2), s * .05, axle.y, axle.z), DARK))
  p.push(box(.018, .04, .03, .005, DARK, .034, axle.y + .045, axle.z - .028), paint(at(fender(-.85, .75, .144, .064), 0, axle.y, axle.z), BLACK))
  // bar, grips, brake, bell, display, lamp
  p.push(bar([-.215, top, 0], [.215, top, 0], .0135, BLACK, .0135, 18), box(.052, .04, .044, .012, DARK, 0, top, 0), box(.07, .012, .058, .005, DARK, 0, top + .026, .002, .35), box(.052, .003, .036, .001, [.01, .12], 0, top + .0335, 0, .35), box(.022, .0032, .012, .0008, [.01, .2], 0, top + .0345, 0, .35, 0, 0, [.16, .19, .2]))
  for (const s of [1, -1]) { p.push(bar([s * .15, top, 0], [s * .262, top, 0], .0168, SOFT, .0168, 20), paint(at(new THREE.CylinderGeometry(.0205, .0205, .006, 20).rotateZ(Math.PI / 2), s * .265, top, 0), SOFT)); for (let i = 0; i < 8; i++) p.push(paint(at(new THREE.TorusGeometry(.0168, .0011, 5, 18).rotateY(Math.PI / 2), s * (.163 + i * .0125), top, 0), SOFT)) }
  p.push(box(.03, .024, .03, .006, DARK, .122, top, .008), bar([.125, top - .004, .022], [.165, top - .006, .046], .0048, METAL, .0045, 10), bar([.165, top - .006, .046], [.252, top - .008, .05], .0045, METAL, .005, 10), paint(at(new THREE.CylinderGeometry(.013, .015, .016, 18), -.105, top + .017, .004), METAL), box(.022, .018, .028, .005, DARK, -.13, top - .004, -.012))
  p.push(paint(at(new THREE.CylinderGeometry(.021, .023, .05, 26).rotateX(Math.PI / 2), 0, top - .085, .036), DARK), paint(at(new THREE.CylinderGeometry(.0175, .0175, .004, 26).rotateX(Math.PI / 2), 0, top - .085, .062), [.5, .1], [.9, .95, 1]))
  // cable from the brake into the stem
  const c = new THREE.CatmullRomCurve3([[.11, top - .006, .016], [.075, top - .04, .05], [.028, top - .13, .04], [.012, top - .2, .017]].map(v => new THREE.Vector3(...v as [number, number, number]))); p.push(paint(new THREE.TubeGeometry(c, 16, .0028, 6), SOFT)); return mergeGeometries(p)!
}

export interface Riding { x: number; y: number; z: number; yaw: number; pitch: number; roll: number; steer: number; spin: number; open: number; fade: number }

export class Scooter {
  mesh: THREE.BatchedMesh; private glow = { value: 0 }; private pool: THREE.Mesh; tris: number
  private M = new THREE.Matrix4(); private A = new THREE.Matrix4(); private B = new THREE.Matrix4(); private axle: THREE.Vector3
  private old = [0, 1, 2, 3].map(() => new THREE.Matrix4()); private known = false
  /** From the scooter's own axes to the world, for the rider's hands and feet. */
  base = new THREE.Matrix4(); hand = new THREE.Matrix4()
  constructor(ctx: Ctx) {
    const parts = [frame(), steering(), wheel(false), wheel(true)], n = parts.reduce((s, g) => s + g.getAttribute('position').count, 0); this.tris = n / 3
    const m = new THREE.MeshStandardMaterial({ vertexColors: true, metalness: 0, roughness: 1, emissive: 0xffffff, emissiveIntensity: 1 }), g = this.glow; m.name = 'scooter'
    m.onBeforeCompile = s => {
      s.uniforms.uLamp = g; s.uniforms.uOld = { value: this.old }; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aGlow; varying vec4 vGlow; uniform mat4 uOld[4]; flat varying float vPMe; varying vec3 vPOld, vPNew;')
        // Where every point was in the last picture: antialias.ts gathers along that (see core/motion.ts).
        .replace('#include <begin_vertex>', '#include <begin_vertex>\nvGlow = aGlow; vPMe = 1.; { mat4 pv = projectionMatrix * viewMatrix; vPOld = (pv * uOld[int(getIndirectIndex(gl_DrawID))] * vec4(position, 1.)).xyw; vPNew = (pv * batchingMatrix * vec4(position, 1.)).xyw; }')
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec4 vGlow; uniform float uLamp; flat varying float vPMe; varying vec3 vPOld, vPNew;\n' + MOTION_CODE + '\nfloat pLimb() { return motionCode((vPOld.xy / vPOld.z - vPNew.xy / vPNew.z) * .5); }').replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vGlow.a;').replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance = vGlow.rgb * uLamp;')
    }
    m.defines = { ...(m.defines ?? {}), FA_LIMB: 1 }; m.customProgramCacheKey = () => 'scooter'; ctx.shade(m, { snow: 0, wet: .2, moves: -1 })
    const b = this.mesh = new THREE.BatchedMesh(4, n, 0, m); for (const p of parts) b.addInstance(b.addGeometry(p)); b.name = 'scooter'; b.castShadow = b.receiveShadow = true; b.userData.shadow = { own: true }; b.frustumCulled = false; b.perObjectFrustumCulled = false; b.sortObjects = false; b.visible = false; b.raycast = () => {}; ctx.scene.add(b)
    this.axle = new THREE.Vector3(0, WHEEL - HEAD.y, FRONT - HEAD.z).applyAxisAngle(new THREE.Vector3(1, 0, 0), RAKE)
    // What the lamp throws on the ground ahead.
    const q = new THREE.PlaneGeometry(4.2, 7.5).rotateX(-Math.PI / 2).translate(0, .1, 4.6), pm = new THREE.ShaderMaterial({ name: 'scooter-light', transparent: true, depthWrite: false, toneMapped: false, blending: THREE.AdditiveBlending, uniforms: { uLamp: g, uNits: ctx.globals.uNits }, vertexShader: 'varying vec2 vP; void main(){ vP = position.xz; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'varying vec2 vP; uniform float uLamp, uNits; void main(){ float z = vP.y, w = .28 * z + .1, a = exp(-pow(vP.x / w, 2.) * 1.6) * smoothstep(.85, 1.8, z) * exp(-(z - 1.8) * .55) * (1. - smoothstep(6.5, 8.3, z)); gl_FragColor = vec4(vec3(1., .96, .88) * a * uNits * min(uLamp, 1.) * 16., 0.); }' })
    this.pool = new THREE.Mesh(q, pm); this.pool.name = 'scooter light'; this.pool.visible = false; this.pool.renderOrder = 900; this.pool.raycast = () => {}; ctx.scene.add(this.pool)
  }
  /** Drawn once, too small to see, while the loading picture is up: the first press of E must not wait for the shader. */
  warm(on: boolean, at: THREE.Vector3): void { this.mesh.visible = this.pool.visible = on; if (!on) return; for (let i = 0; i < 4; i++) this.mesh.setMatrixAt(i, this.M.makeScale(1e-4, 1e-4, 1e-4).setPosition(at)); this.mesh.updateMatrixWorld(true); this.pool.matrixAutoUpdate = false; this.pool.matrix.copy(this.M); this.pool.updateMatrixWorld(true) }
  /** open: 0 folded and gone, 1 ready. dark: 0..1, how much the lamps are needed. */
  place(r: Riding, dark: number): void {
    const on = r.open > .01, { M, A, B } = this
    if (this.known && on) for (let i = 0; i < 4; i++) this.mesh.getMatrixAt(i, this.old[i])
    this.mesh.visible = on; this.pool.visible = on && dark > .05 && r.open > .9; if (!on) { this.known = false; return }
    const k = .55 + .45 * r.open; this.glow.value = dark > .05 ? 900 * dark : 0
    this.base.makeRotationFromEuler(new THREE.Euler(r.pitch, r.yaw, r.roll, 'YXZ')).setPosition(r.x, r.y, r.z); M.copy(this.base).multiply(A.makeScale(k, k, k)); this.mesh.setMatrixAt(0, M)
    // the bar: leaned back, turned about its own stem; folded it lies along the deck
    const fold = (1 - r.open) * 1.5; A.makeRotationX(-RAKE - fold).setPosition(HEAD); B.makeRotationY(r.steer); this.hand.copy(M).multiply(A).multiply(B); this.mesh.setMatrixAt(1, this.hand)
    B.makeRotationX(r.spin).setPosition(this.axle); this.mesh.setMatrixAt(2, A.copy(this.hand).multiply(B)); B.makeRotationX(r.spin).setPosition(0, WHEEL, REAR); this.mesh.setMatrixAt(3, A.copy(M).multiply(B))
    this.pool.matrixAutoUpdate = false; this.pool.matrix.makeRotationFromEuler(new THREE.Euler(r.pitch, r.yaw + r.steer * .6, 0, 'YXZ')).setPosition(r.x, r.y, r.z); this.pool.updateMatrixWorld(true); this.mesh.updateMatrixWorld(true)
    if (!this.known) for (let i = 0; i < 4; i++) this.mesh.getMatrixAt(i, this.old[i]); this.known = true
  }
}
