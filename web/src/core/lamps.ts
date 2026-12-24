// Lamps that light what stands and lies around them at night: the lanterns along the walks (world/props.ts), the lamps at the doors and the portico of
// Goldwin Smith (world/heroes/lights.ts). Two ways, because every pixel pays for every lamp:
// the ground has the light of all of them baked into the blue of gen/light/ground.ktx2 (bake/lamps_ground.py; run it when a lamp moves), at no cost. Walls, grass, leaves and
// people read a table of the four that count most for the eye, through faAmbient() in light-volume.ts. No shadows. By day the table is empty and costs one comparison.
//   lamps.add({ a, power, ... })       once, when the lamp is placed
//   lamps.update(camera, night, uNits) once a frame, by the engine
import * as THREE from 'three'

export const LAMPS = 4
export interface Lamp {
  /** Where the light burns, scene axes. b: the other end, for a row of lamps in a line. */
  a: THREE.Vector3; b?: THREE.Vector3
  /** 1 = a lantern on a walk. */
  power: number
  /** Metres; beyond it the lamp gives nothing. */
  reach: number
  /** Metres squared added to the distance: small for a naked lamp, about 2 for one close to a wall, which it would burn out. */
  soft?: number
  /** Under its own post and roof a lantern throws little light straight down and none up. */
  post?: boolean
  /** Counts as this much nearer when the nearest are chosen. */
  lead?: number
}
const at = Array.from({ length: LAMPS }, () => new THREE.Vector4()), end = Array.from({ length: LAMPS }, () => new THREE.Vector4()), how = Array.from({ length: LAMPS }, () => new THREE.Vector4()), all4 = new THREE.Vector4(), on = new THREE.Vector4()
/** Light of the lamps on the ground at full scale of the baked map: E of a lantern times BAKED. */
export const LAMP_GROUND = new THREE.Vector3(), BAKED = 0.06
export const LAMP_UNIFORMS: Record<string, THREE.IUniform> = { faLampAt: { value: at }, faLampEnd: { value: end }, faLampHow: { value: how }, faLampAll: { value: all4 }, faLampOn: { value: on } }
/** Light of a bulb after the film curve has paled it, found from photographs of the quad at night. */
export const WARM: [number, number, number] = [1, 0.42, 0.07]
const FULL = 175, FAR = 130

const all: Lamp[] = (globalThis as any).__lampList = [], order: { l: Lamp; d: number; k: number }[] = [], eye0 = new THREE.Vector3(1e9, 0, 0), seen = new THREE.Vector3(), m = new THREE.Matrix4(), view = new THREE.Frustum(), ball = new THREE.Sphere(), near = new THREE.Sphere(); let known = 0
const middle = (l: Lamp) => l.b ? seen.copy(l.a).lerp(l.b, 0.5) : l.a
/** How bright lamps stand in the picture: they grow as the evening darkens, up to a ceiling, and at dusk a little more, because the light meter then looks at the bright sky. */
export function lampLevel(night: number, nits: number): number { return night > 0.01 ? Math.sqrt(night) * nits / (nits + 0.0015) * (1 + 0.7 / (1 + nits / 0.03)) : 0 }

export const lamps = {
  add(l: Lamp): void { all.push(l) },
  count: () => all.length,
  /** The two lamps in view that give most light at a place (into `out`, by strength e), and the sum of all light there, that of the sky with it (`open`: green of what falls on level ground). 0 by day. For the shadows of people. */
  strongest(x: number, y: number, z: number, out: { x: number; y: number; z: number; e: number }[], open = 0): number {
    if (!on.w) return 0; let sum = Math.max(0.004, open / Math.max(on.y, 1e-9)); for (const o of out) o.e = 0
    for (let i = 0; i < on.w; i++) {
      const A = at[i], B = end[i], H = how[i]; let dx = A.x - x, dy = A.y - y, dz = A.z - z; const t = Math.min(1, Math.max(0, -(dx * B.x + dy * B.y + dz * B.z) * B.w)); dx += B.x * t; dy += B.y * t; dz += B.z * t
      const r2 = dx * dx + dy * dy + dz * dz, w = Math.max(1 - r2 * H.x, 0), e = A.w * w * w / (r2 + H.y) * Math.max(dy, 0) / Math.sqrt(r2 + 1e-3); sum += e; let o = out[0]
      if (e > o.e) { if (out[1]) Object.assign(out[1], o) } else { o = out[1]; if (!o || e <= o.e) continue } o.x = x + dx; o.y = y + dy; o.z = z + dz; o.e = e
    }
    return sum
  },
  update(camera: THREE.PerspectiveCamera, night: number, nits: number): void {
    const v = lampLevel(night, nits), eye = camera.position; if (!v || !all.length || (globalThis as any).__lampsOff /* for measuring: with and without in one page */) { on.w = 0; LAMP_GROUND.set(0, 0, 0); return }
    if (known !== all.length) { known = all.length; order.length = 0; for (const l of all) order.push({ l, d: 0, k: 0 }); eye0.x = 1e9 }
    if (eye0.distanceToSquared(eye) > 0.05) {
      eye0.copy(eye); for (const q of order) q.d = Math.max(0, eye.distanceTo(middle(q.l)) - (q.l.lead ?? 0)); order.sort((a, b) => a.d - b.d)
      // The first one left out sets where the others have faded away: nothing comes on in view.
      const last = Math.min(order[LAMPS]?.d ?? FAR, FAR); order.forEach((q, i) => { q.k = i < LAMPS ? Math.min(1, (last - q.d) / Math.max(8, last * 0.2)) : 0 })
    }
    // Of these only the ones whose light falls into the picture: every pixel pays for each of them.
    m.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); view.setFromProjectionMatrix(m, camera.coordinateSystem, (camera as any).reversedDepth); let n = 0
    for (let i = 0; i < order.length && i < LAMPS; i++) {
      const { l, k } = order[i]; if (k <= 0.004) break; ball.center.copy(middle(l)); ball.radius = l.reach + (l.b ? l.a.distanceTo(l.b) / 2 : 0); if (!view.intersectsSphere(ball)) continue
      const b = l.b ?? l.a, len = b.distanceToSquared(l.a); at[n].set(l.a.x, l.a.y, l.a.z, k * l.power); end[n].set(b.x - l.a.x, b.y - l.a.y, b.z - l.a.z, len > 0.01 ? 1 / len : 0); how[n].set(1 / (l.reach * l.reach), l.soft ?? 0.02, l.post ? 1 : 0, 0)
      if (n) near.union(ball); else near.copy(ball); n++
    }
    for (let i = n; i < LAMPS; i++) { at[i].set(0, -1e4, 0, 0); how[i].set(1, 1, 0, 0) }
    if (n) all4.set(near.center.x, near.center.y, near.center.z, near.radius * near.radius)
    const e = FULL * v; on.set(e * WARM[0], e * WARM[1], e * WARM[2], n); LAMP_GROUND.set(on.x, on.y, on.z).multiplyScalar(BAKED)
  },
}

/** Written out lamp by lamp, without loop, branch or index: with those it cost several times as much. */
const each = (f: (i: number) => string) => Array.from({ length: LAMPS }, (_, i) => f(i)).join('\n  ')
export const LAMPS_GLSL = /* glsl */`
uniform vec4 faLampAt[${LAMPS}], faLampEnd[${LAMPS}], faLampHow[${LAMPS}];   // place and share of light; way to the other end, 1 / its length squared; 1 / reach squared, softness, 1 = lantern on a post
uniform vec4 faLampOn, faLampAll;                                            // light of one lantern, number of lamps (0 by day); ball around all they reach
float faLamp1(vec3 P, vec3 N, vec4 A, vec4 B, vec4 H) {
  vec3 d = A.xyz - P; d += B.xyz * clamp(-dot(d, B.xyz) * B.w, 0., 1.); float r2 = dot(d, d) + 1e-3, w = max(1. - r2 * H.x, 0.), q = inversesqrt(r2), up = d.y * q;
  return A.w * w * w / (r2 + H.y) * max(dot(N, d) * q, 0.) * (1. - H.z * (1. - clamp(up * 2. + 1.5, 0., 1.) * (1. - .7 * clamp((up - .8) * 5.3, 0., 1.))));
}
float faLamp0(vec3 P, vec4 A, vec4 B, vec4 H) {
  vec3 d = A.xyz - P; d += B.xyz * clamp(-dot(d, B.xyz) * B.w, 0., 1.); float r2 = dot(d, d), w = max(1. - r2 * H.x, 0.);
  return A.w * w * w / (r2 + H.y + .8) * .24 * (1. - H.z * .5 * clamp((d.y * d.y - .64 * r2) * 5., 0., 1.));
}
/** Light of the nearest lamps on a surface. */
vec3 faLamps(vec3 P, vec3 N) {
  vec3 c = P - faLampAll.xyz; if (faLampOn.w < .5 || dot(c, c) > faLampAll.w) return vec3(0.); float e = 0.;
  ${each(i => `e += faLamp1(P, N, faLampAt[${i}], faLampEnd[${i}], faLampHow[${i}]);`)}
  return faLampOn.rgb * e;
}
/** The same for leaves and grass, from all sides. */
vec3 faLampsLeaf(vec3 P) {
  vec3 c = P - faLampAll.xyz; if (faLampOn.w < .5 || dot(c, c) > faLampAll.w) return vec3(0.); float e = 0.;
  ${each(i => `e += faLamp0(P, faLampAt[${i}], faLampEnd[${i}], faLampHow[${i}]);`)}
  return faLampOn.rgb * e;
}
`
