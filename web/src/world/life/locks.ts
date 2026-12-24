// Loose locks of hair for the visitor's own figure. The head of the avatar has its hair painted on a smooth cap, which from behind, where the camera is, looks like a helmet: these small pointed locks lie on it, follow it from the crown down and stand over its rim.
import * as THREE from 'three'
import { rng } from './wardrobe'

export const LOCKS = 760, LOCK_V = LOCKS * 5, LOCK_T = LOCKS * 6
const srgb = (v: number) => v <= .0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - .055
/** What the brightest lock is brighter than the mean; the colour of the slot is multiplied by it. */
export const LIGHTEST = 1.7

/** head: the finest head in its rest pose. The same number of vertices whatever the head, so that room can be reserved for it. */
export function locks(head: THREE.BufferGeometry): THREE.BufferGeometry {
  const P = head.attributes.position.array as Float32Array, N = head.attributes.normal.array as Int8Array, R = head.attributes.aReg.array as Uint8Array, J = head.attributes.aJoint.array as Uint8Array, W = head.attributes.aWeight.array as Uint8Array, I = head.index!.array, n = P.length / 3, r = rng(5)
  // The hairy part of the scalp, by area; and the crown, where all of it starts.
  let top = -1; for (let i = 0; i < n; i++) if (R[i * 3 + 1] > 200 && (top < 0 || P[i * 3 + 1] > P[top * 3 + 1])) top = i
  const crown = new THREE.Vector3(.012, P[top * 3 + 1], P[top * 3 + 2] - .045), sum: number[] = [], tri: number[] = []; let A = 0; const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), nn = new THREE.Vector3(), d = new THREE.Vector3(), q = new THREE.Vector3(), w = new THREE.Vector3()
  for (let t = 0; t < I.length; t += 3) { if (![0, 1, 2].every(k => R[I[t + k] * 3 + 1] > 150)) continue; a.fromArray(P, I[t] * 3); b.fromArray(P, I[t + 1] * 3); c.fromArray(P, I[t + 2] * 3); if ((a.z + b.z + c.z) / 3 > .03 && (a.y + b.y + c.y) / 3 < P[top * 3 + 1] - .078) continue /* brows and stubble count as hair too */; A += b.sub(a).cross(c.sub(a)).length(); sum.push(A); tri.push(t) }
  const p = new Float32Array(LOCK_V * 3), no = new Int8Array(LOCK_V * 3), reg = new Uint8Array(LOCK_V * 3), col = new Uint8Array(LOCK_V * 3), jo = new Uint8Array(LOCK_V * 4), we = new Uint8Array(LOCK_V * 4), ix = new Uint16Array(LOCK_T * 3)
  /** Onto the head: h above the nearest point of it. */
  const lay = (v: THREE.Vector3, h: number, out: THREE.Vector3) => { let e = 9, k = 0; for (let i = 0; i < n; i++) { const x = P[i * 3] - v.x, y = P[i * 3 + 1] - v.y, z = P[i * 3 + 2] - v.z, g = x * x + y * y + z * z; if (g < e) { e = g; k = i } } out.fromArray(N, k * 3).normalize(); const over = (v.x - P[k * 3]) * out.x + (v.y - P[k * 3 + 1]) * out.y + (v.z - P[k * 3 + 2]) * out.z; v.addScaledVector(out, h - over) }
  for (let l = 0; l < LOCKS && tri.length; l++) {
    const s = r() * A; let lo = 0, hi = sum.length - 1; while (lo < hi) { const m = (lo + hi) >> 1; if (sum[m] < s) lo = m + 1; else hi = m }
    const t = tri[lo]; let u = r(), v = r(); if (u + v > 1) { u = 1 - u; v = 1 - v } const [i0, i1, i2] = [I[t], I[t + 1], I[t + 2]]
    a.fromArray(P, i0 * 3).multiplyScalar(1 - u - v).addScaledVector(b.fromArray(P, i1 * 3), u).addScaledVector(b.fromArray(P, i2 * 3), v); nn.fromArray(N, i0 * 3).normalize()
    // Away from the crown and, on the sides, down; every lock a little its own way.
    const back = THREE.MathUtils.smoothstep(-a.z, -.09, .02), side = 1 - THREE.MathUtils.smoothstep(nn.y, .1, .8); d.copy(a).sub(crown); d.y -= .16 * side; d.x += (r() - .5) * .07; d.z += (r() - .5) * .07; d.addScaledVector(nn, -d.dot(nn)).normalize()
    const L = (.022 + r() * .03) * (.45 + .55 * back) * (1 - .62 * THREE.MathUtils.smoothstep(P[top * 3 + 1] - a.y, .13, .2)) /* short in the neck */, wide = .0042 + r() * .0045, h = .0015 + r() * .0035, tip = h + .001 + r() * r() * .008; w.crossVectors(nn, d).normalize()
    const o = l * 5, shade = .55 + r() * r() * (LIGHTEST - .55), jx = (r() - .5) * 60, jz = (r() - .5) * 60
    for (let k = 0; k < 5; k++) {
      const f = k < 2 ? 0 : k < 4 ? .55 : 1, g = k === 4 ? 0 : k % 2 ? 1 : -1, m = o + k; q.copy(a).addScaledVector(d, L * f).addScaledVector(w, g * wide * (f ? .8 : .7)); lay(q, f ? (f < 1 ? (h + tip) / 2 + .0015 : tip) : h * .4, c); q.toArray(p, m * 3)
      no[m * 3] = THREE.MathUtils.clamp(c.x * 120 + jx + g * w.x * 45, -127, 127); no[m * 3 + 1] = THREE.MathUtils.clamp(c.y * 120 + g * w.y * 45, -127, 127); no[m * 3 + 2] = THREE.MathUtils.clamp(c.z * 120 + jz + g * w.z * 45, -127, 127)
      reg[m * 3 + 2] = f ? (f < 1 ? 190 : 255) : 90; col.fill(Math.round(255 * srgb(Math.min(1, shade * (.8 + .25 * f) / LIGHTEST))), m * 3, m * 3 + 3); for (let x = 0; x < 4; x++) { jo[m * 4 + x] = J[i0 * 4 + x]; we[m * 4 + x] = W[i0 * 4 + x] }
    }
    ix.set([o, o + 1, o + 3, o, o + 3, o + 2, o + 2, o + 3, o + 4, o, o + 3, o + 1, o, o + 2, o + 3, o + 2, o + 4, o + 3], l * 18)
  }
  const G = new THREE.BufferGeometry(), B = (x: Float32Array | Int8Array | Uint8Array, k: number, norm: boolean) => new THREE.BufferAttribute(x, k, norm)
  G.setAttribute('position', B(p, 3, false)); G.setAttribute('normal', B(no, 3, true)); G.setAttribute('aUv', new THREE.BufferAttribute(new Uint16Array(LOCK_V * 2), 2, true)); G.setAttribute('aJoint', B(jo, 4, false)); G.setAttribute('aWeight', B(we, 4, true)); G.setAttribute('aReg', B(reg, 3, true)); G.setAttribute('aCol', B(col, 3, true)); G.setIndex(new THREE.BufferAttribute(ix, 1)); G.boundingSphere = head.boundingSphere; G.boundingBox = head.boundingBox; return G
}
