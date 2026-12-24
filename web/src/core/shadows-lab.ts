// A test yard for shadows, surfaces and antialiasing on the Arts Quad lawn. Only with ?lab=1, never part of the world.
import * as THREE from 'three'
import type { Ctx } from './types'

const rnd = (s: number) => () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296 }

function leafTexture(): THREE.Texture {
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d')!
  g.fillStyle = 'rgb(120,150,70)'; g.beginPath()
  for (let i = 0; i <= 200; i++) { const a = i / 200 * Math.PI * 2, r = 30 + 22 * Math.abs(Math.cos(a * 2.5)) + 6 * Math.abs(Math.cos(a * 10)); g.lineTo(64 + r * Math.sin(a), 64 - r * Math.cos(a)) }
  g.fill(); g.fillRect(62, 64, 4, 62)
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t
}

export default function lab(ctx: Ctx): void {
  const root = new THREE.Group(); root.name = 'lab'; ctx.scene.add(root)
  const E = 60, N = 210, Y0 = Math.max(...[-20, 0, 22].flatMap(e => [-14, 0, 28].map(n => ctx.heightAt(E + e, -(N + n))))) + 0.05, at = (_e: number, _n: number) => Y0
  const std = (c: number, o: THREE.MeshStandardMaterialParameters = {}, s = {}) => ctx.shade(new THREE.MeshStandardMaterial({ color: c, roughness: 0.8, ...o }), s)
  const put = (m: THREE.Mesh, e: number, n: number, up: number) => { m.position.set(E + e, at(e, n) + up, -(N + n)); m.castShadow = m.receiveShadow = true; root.add(m); return m }
  const stone = std(0x9a9488), white = std(0xc8c8c8), iron = std(0x15171a, { roughness: 0.45, metalness: 0.6 })

  // 1. Balls on poles, 0.5 to 32 m up: the edge of the shadow has to soften with height.
  ;[0.5, 1, 2, 4, 8, 16, 32].forEach((h, i) => { put(new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, h, 12), iron), i * 2 - 6, 8, h / 2); put(new THREE.Mesh(new THREE.SphereGeometry(0.35, 32, 20), white), i * 2 - 6, 8, h) })
  // 2. A railing: 12 mm bars.
  for (let i = 0; i <= 80; i++) put(new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 1, 6), iron), -5 + i * 0.12, 0, 0.55)
  for (const h of [0.1, 1.05]) { const m = put(new THREE.Mesh(new THREE.BoxGeometry(9.7, 0.04, 0.05), iron), -0.2, 0, h); m.name = 'rail' }
  // 3. Steps between two low walls.
  for (let i = 0; i < 7; i++) put(new THREE.Mesh(new THREE.BoxGeometry(3, 0.16, 2.4 - i * 0.32), stone), -9, 3 + i * 0.16, 0.08 + i * 0.16)
  for (const s of [-1, 1]) put(new THREE.Mesh(new THREE.BoxGeometry(0.35, 1.5, 2.6), stone), -9 + s * 1.7, 3.1, 0.6)
  // 4. A wall with deep windows, sills and a cornice.
  const wall = new THREE.Shape([[0, 0], [9, 0], [9, 6], [0, 6]].map(p => new THREE.Vector2(p[0], p[1])))
  for (let i = 0; i < 4; i++) for (let j = 0; j < 2; j++) wall.holes.push(new THREE.Path([[0.8 + i * 2.1, 0.9 + j * 2.6], [1.9 + i * 2.1, 0.9 + j * 2.6], [1.9 + i * 2.1, 2.8 + j * 2.6], [0.8 + i * 2.1, 2.8 + j * 2.6]].map(p => new THREE.Vector2(p[0], p[1]))))
  put(new THREE.Mesh(new THREE.ExtrudeGeometry(wall, { depth: 0.35, bevelEnabled: false }), stone), 8, 12, 0); put(new THREE.Mesh(new THREE.BoxGeometry(9, 6, 0.1), white), 12.5, 12.06, 3)
  put(new THREE.Mesh(new THREE.BoxGeometry(9.8, 0.3, 1), stone), 12.5, 11.8, 6.1)
  for (let i = 0; i < 4; i++) for (let j = 0; j < 2; j++) put(new THREE.Mesh(new THREE.BoxGeometry(1.3, 0.09, 0.2), white), 9.35 + i * 2.1, 11.6, 0.86 + j * 2.6)
  // 5. Trees of single leaves.
  const tex = leafTexture(), leaf = ctx.shade(new THREE.MeshStandardMaterial({ map: tex, alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.6 }), { translucent: 0.8, snow: 0.4 })
  const tree = (e: number, n: number, h: number, seed: number) => {
    const R = rnd(seed), k = 26000, m = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.11, 0.11), leaf, k), o = new THREE.Object3D(), y = at(e, n)
    const blobs = Array.from({ length: 26 }, () => { const a = R() * 6.28, r = Math.sqrt(R()) * h * 0.3, u = R(); return [Math.cos(a) * r, h * (0.38 + 0.58 * u * (1 - 0.3 * r / h)), Math.sin(a) * r, h * (0.07 + 0.06 * R())] })
    for (let i = 0; i < k; i++) { const b = blobs[(R() * 26) | 0], a = R() * 6.28, z = R() * 2 - 1, s = Math.sqrt(1 - z * z), q = b[3] * Math.pow(R(), 0.35); o.position.set(E + e + b[0] + Math.cos(a) * s * q, y + b[1] + z * q * 0.7, -(N + n) + b[2] + Math.sin(a) * s * q); o.rotation.set(-Math.PI / 2 + (R() - 0.5) * 2, R() * 6.28, (R() - 0.5) * 2, 'YXZ'); o.scale.setScalar(0.7 + R() * 0.7); o.updateMatrix(); m.setMatrixAt(i, o.matrix) }
    m.castShadow = m.receiveShadow = true; root.add(m)
    put(new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.22, h * 0.6, 12), std(0x3a3128)), e, n, h * 0.3)
    for (const b of blobs) { const len = Math.hypot(b[0], b[1] - h * 0.35, b[2]), c = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.06, len, 6), std(0x3a3128)); const A = new THREE.Vector3(E + e, y + h * 0.35, -(N + n)), B = new THREE.Vector3(E + e + b[0], y + b[1], -(N + n) + b[2]); c.position.copy(A).lerp(B, 0.5); c.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), B.sub(A).normalize()); c.castShadow = c.receiveShadow = true; root.add(c) }
  }
  tree(-9, 14, 13, 3); tree(3, 16, 10, 8)
  // 6. Balls of every kind of surface, and a bench.
  ;[0.05, 0.2, 0.4, 0.6, 0.8, 1].forEach((r, i) => { put(new THREE.Mesh(new THREE.SphereGeometry(0.4, 48, 32), std(0x7a5a48, { roughness: r })), -4 + i * 1.1, -4, 0.4); put(new THREE.Mesh(new THREE.SphereGeometry(0.4, 48, 32), std(0xb0b0b0, { roughness: r, metalness: 1 })), -4 + i * 1.1, -5.4, 0.4) })
  for (const s of [-0.7, 0.7]) put(new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.42, 0.45), iron), 5 + s, -4, 0.21)
  for (let i = 0; i < 4; i++) put(new THREE.Mesh(new THREE.BoxGeometry(1.7, 0.035, 0.09), std(0x6b4a2d)), 5, -4.17 + i * 0.115, 0.44)
  // 7. A net of thin wire and two cables: hard on any antialiasing.
  const wire = new THREE.CylinderGeometry(0.0025, 0.0025, 2.9, 4)
  for (let i = 0; i < 44; i++) for (const s of [-1, 1]) { const m = put(new THREE.Mesh(wire, iron), 9 + i * 0.09, 2, 1); m.rotation.z = s * 0.785 }
  for (const h of [7, 7.6]) { const m = put(new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 60, 6), iron), 0, 25, h); m.rotation.z = Math.PI / 2 - 0.02 }
  // 8. A flat yard of light paving: shadows are easy to read on it.
  put(new THREE.Mesh(new THREE.BoxGeometry(48, 3, 46), std(0x8a857a)), 0, 6, -1.5)
  ;(globalThis as any).__lab = { E, N, Y0 }
}
