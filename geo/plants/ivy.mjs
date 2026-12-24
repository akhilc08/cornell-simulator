// Creeper on walls. Every leaf cluster is found by a ray against the real landmark model, so it sits on the stone, follows sills and quoins and stays off the glass.
//   node geo/plants/ivy.mjs            on the forge. Reads geo/plants/ivy.json, writes gen/plants/ivy.bin + ivy.json
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { createRequire } from 'node:module'
const here = path.dirname(new URL(import.meta.url).pathname), web = path.join(here, '../../web'), req = createRequire(path.join(web, 'package.json')), imp = p => import('file://' + path.join(web, 'node_modules', p))
globalThis.self = globalThis; globalThis.ProgressEvent ??= class {}
const THREE = await imp('three/build/three.module.js'), { GLTFLoader } = await imp('three/examples/jsm/loaders/GLTFLoader.js'), { MeshoptDecoder } = await imp('three/examples/jsm/libs/meshopt_decoder.module.js'), { MeshBVH } = await imp('three-mesh-bvh/build/index.module.js'); void req
await MeshoptDecoder.ready
const GEN = path.join(web, 'public/gen'), man = JSON.parse(fs.readFileSync(GEN + '/heroes/manifest.json')).heroes, L = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), spec = JSON.parse(fs.readFileSync(path.join(here, 'ivy.json')))
let seed = 7; const rnd = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646 }
const hash = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s) }, noise = (x, y) => { const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v); return (hash(i, j) * (1 - a) + hash(i + 1, j) * a) * (1 - b) + (hash(i, j + 1) * (1 - a) + hash(i + 1, j + 1) * a) * b }
const cache = {}
async function hero(slug) {
  if (cache[slug]) return cache[slug]; const f = `${GEN}/heroes/${slug}.lod0.glb`; if (!fs.existsSync(f) || !man[slug]) return null
  const b = fs.readFileSync(f), g = await L.parseAsync(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength), ''), p = man[slug].pos, M = new THREE.Matrix4().makeTranslation(p[0], p[2], -p[1]), parts = []; g.scene.updateMatrixWorld(true)
  g.scene.traverse(o => { if (!o.isMesh) return; const q = o.geometry, a = q.attributes.position, n = a.count, P = new Float32Array(n * 3), v = new THREE.Vector3(), W = M.clone().multiply(o.matrixWorld); for (let i = 0; i < n; i++) { v.fromBufferAttribute(a, i).applyMatrix4(W); v.toArray(P, i * 3) } const h = new THREE.BufferGeometry(); h.setAttribute('position', new THREE.BufferAttribute(P, 3)); h.setIndex(q.index ? new THREE.BufferAttribute(Uint32Array.from(q.index.array), 1) : null); parts.push({ glass: /glass/i.test(o.name), bvh: new MeshBVH(h) }) })
  return cache[slug] = parts
}
const cast = (parts, o, d, far) => { let best = null; for (const p of parts) { const h = p.bvh.raycastFirst(new THREE.Ray(o, d), THREE.DoubleSide, 0, far); if (h && (!best || h.distance < best.distance)) best = { ...h, glass: p.glass } } return best }
/** signed distance to a polygon, positive inside */
const inside = (P, x, y) => { let c = false, d = 1e9; for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const [ax, ay] = P[j], [bx, by] = P[i]; if ((by > y) !== (ay > y) && x < ((ax - bx) * (y - by)) / (ay - by) + bx) c = !c; const ex = bx - ax, ey = by - ay, t = Math.min(1, Math.max(0, ((x - ax) * ex + (y - ay) * ey) / (ex * ex + ey * ey))); d = Math.min(d, Math.hypot(x - ax - ex * t, y - ay - ey * t)) } return c ? d : -d }
const out = [], patches = []; let lines = []
for (const q of spec.patches) {
  const parts = await hero(q.hero); if (!parts) { console.log(q.name, 'has no model yet'); continue }
  const O = q.origin, A = new THREE.Vector3(q.along[0], 0, -q.along[1]).normalize(), N = new THREE.Vector3(q.outward[0], 0, -q.outward[1]).normalize(), at = (s, h, o) => new THREE.Vector3(O[0], O[2], -O[1]).addScaledVector(A, s).addScaledVector(N, o).add(new THREE.Vector3(0, h, 0)), D = N.clone().negate(), rows = [], step = q.step ?? 0.115
  const xs = q.poly.map(p => p[0]), ys = q.poly.map(p => p[1]), x0 = Math.min(...xs) - 0.5, x1 = Math.max(...xs) + 0.5, y0 = Math.min(...ys), y1 = Math.max(...ys) + 0.4; let miss = 0, glass = 0
  const near = (s, h) => { const c = cast(parts, at(s, h, 1.2), D, 2.6); return c }
  // The plane of the wall here, from many rays.
  const depth = []; for (let k = 0; k < 160; k++) { const c = near(x0 + rnd() * (x1 - x0), y0 + rnd() * (y1 - y0)); if (c && !c.glass) depth.push(c.distance) } depth.sort((a, b) => a - b); const wall = depth[Math.floor(depth.length * 0.4)] ?? 1.2
  for (let h = y0; h < y1; h += step) for (let s = x0; s < x1; s += step) {
    const sj = s + (rnd() - 0.5) * step, hj = h + (rnd() - 0.5) * step, e = inside(q.poly, sj, hj) + (noise(sj * 1.6, hj * 1.6) - 0.5) * 0.75 + (noise(sj * 5, hj * 4) - 0.5) * 0.3; if (e < 0) continue
    // Holes where the stone shows, more of them near the edge.
    if (noise(sj * 2.3 + 40, hj * 1.9) * 1.15 < 0.42 * (q.thin ?? 0.6) * (1.4 - Math.min(1, e))) continue
    const c = near(sj, hj); if (!c) { miss++; continue }
    if (c.glass || c.distance > wall + 0.14) { glass++; if (rnd() > 0.05) continue; if (c.glass) continue }
    const n = c.face.normal.clone(); if (n.dot(N) < 0) n.negate(); if (n.dot(N) < 0.25) n.copy(N); rows.push([...c.point.addScaledVector(N, 0.012 + rnd() * (q.thick ?? 0.07) * Math.min(1, 0.4 + e)).toArray(), ...n.lerp(N, 0.5).normalize().toArray(), rnd(), Math.min(1, e / 1.5)])
  }
  for (let i = rows.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [rows[i], rows[j]] = [rows[j], rows[i]] }
  // Stems: they climb from the foot and fan out. Seen in winter and between the leaves.
  const L0 = lines.length, grow = (s, h, a, r, left) => { let p = null, len = 0; while (left > 0) { const e = inside(q.poly, s, h); if (e < -0.25) break; const c = near(s, h); if (c && !c.glass && c.distance < wall + 0.12) { const v = c.point.addScaledVector(N, 0.008); if (p && p.distanceTo(v) < 0.4) lines.push([...p.toArray(), ...v.toArray(), r]); p = v } else p = null; a += (rnd() - 0.5) * 0.5 + (Math.PI / 2 - a) * 0.06; s += Math.cos(a) * 0.12; h += Math.sin(a) * 0.12; left -= 0.12; len += 0.12; r = Math.max(0.0022, r * 0.985); if (rnd() < 0.13 && r > 0.003) grow(s, h, a + (rnd() < 0.5 ? -1 : 1) * (0.5 + rnd() * 0.7), r * 0.7, left * 0.6) } }
  for (let k = 0; k < (q.stems ?? 9); k++) grow(x0 + 0.5 + rnd() * (x1 - x0 - 1), y0 + 0.05, Math.PI / 2 + (rnd() - 0.5) * 0.9, 0.008 + rnd() * 0.006, (y1 - y0) * 1.5)
  patches.push({ name: q.name, kind: q.kind ?? 'creeper', first: out.length, count: rows.length, stem: L0, stems: lines.length - L0, box: [Math.min(...rows.map(r => r[0])), Math.min(...rows.map(r => r[1])), Math.min(...rows.map(r => r[2])), Math.max(...rows.map(r => r[0])), Math.max(...rows.map(r => r[1])), Math.max(...rows.map(r => r[2]))] }); out.push(...rows)
  console.log(q.name, 'clusters', rows.length, 'stems', lines.length - L0, 'off glass', glass, 'missed', miss, 'wall at', (1.2 - wall).toFixed(3))
}
const f = new Float32Array(out.length * 8 + lines.length * 7); out.forEach((r, i) => f.set(r, i * 8)); lines.forEach((r, i) => f.set(r, out.length * 8 + i * 7)); fs.mkdirSync(GEN + '/plants', { recursive: true })
fs.writeFileSync(GEN + '/plants/ivy.bin', Buffer.from(f.buffer)); fs.writeFileSync(GEN + '/plants/ivy.json', JSON.stringify({ version: 1, file: 'ivy.bin', leaves: out.length, lines: lines.length, note: 'float32. leaves: x y z, normal, seed, depth inside the patch 0..1, in random order. lines: x y z x y z radius. Scene axes.', patches }))
console.log('wrote', out.length, 'clusters', lines.length, 'stem pieces', Math.round(f.byteLength / 1e3), 'kB')
