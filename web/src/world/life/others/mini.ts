// The smallest form of a person, for a crowd of hundreds: made from the far figure while loading, by letting points that are close together become one. About 170 triangles instead of 500.
import * as THREE from 'three'
import { Figures } from '../figures'

const { t: MINI_T, v: MINI_V } = Figures.MINI
export function mini(g: THREE.BufferGeometry): THREE.BufferGeometry {
  const P = g.attributes.position.array as Float32Array, R = g.attributes.aReg.array as Uint8Array, J = g.attributes.aJoint.array as Uint8Array, I = g.index!.array, n = P.length / 3; let tri: number[] = [], keep: number[] = []
  for (let cell = .05; cell < .3; cell += .006) {
    // Points of one cell, one region (sleeve, hand, hair) and one limb become the one of them that is nearest to their middle.
    const at = new Map<string, number[]>(), to = new Int32Array(n); for (let i = 0; i < n; i++) { const k = `${Math.round(P[i * 3] / cell)},${Math.round(P[i * 3 + 1] / (cell * 3.2))},${Math.round(P[i * 3 + 2] / cell)},${R[i * 3] >> 5},${J[i * 4]}`; let l = at.get(k); if (!l) at.set(k, l = []); l.push(i) }
    for (const l of at.values()) { let x = 0, y = 0, z = 0; for (const i of l) { x += P[i * 3]; y += P[i * 3 + 1]; z += P[i * 3 + 2] } x /= l.length; y /= l.length; z /= l.length; let b = l[0], e = 9; for (const i of l) { const d = (P[i * 3] - x) ** 2 + (P[i * 3 + 1] - y) ** 2 + (P[i * 3 + 2] - z) ** 2; if (d < e) { e = d; b = i } } for (const i of l) to[i] = b }
    tri = []; const seen = new Set<string>(); for (let t = 0; t < I.length; t += 3) { const a = to[I[t]], b = to[I[t + 1]], c = to[I[t + 2]]; if (a === b || b === c || a === c) continue; const k = [a, b, c].sort((x, y) => x - y).join(); if (seen.has(k)) continue; seen.add(k); tri.push(a, b, c) }
    keep = [...new Set(tri)]; if (tri.length / 3 <= MINI_T - 20 && keep.length <= MINI_V) break
  }
  tri.length = Math.min(tri.length, MINI_T * 3); const no = new Map(keep.map((v, i) => [v, i])), G = new THREE.BufferGeometry()
  for (const name in g.attributes) { const a = g.attributes[name] as THREE.BufferAttribute, k = a.itemSize, A = new (a.array.constructor as any)(keep.length * k); keep.forEach((v, i) => { for (let c = 0; c < k; c++) A[i * k + c] = a.array[v * k + c] }); G.setAttribute(name, new THREE.BufferAttribute(A, k, a.normalized)) }
  G.setIndex(new THREE.BufferAttribute(Uint16Array.from(tri, v => no.get(v)!), 1)); G.boundingSphere = g.boundingSphere; G.boundingBox = g.boundingBox; return G
}
