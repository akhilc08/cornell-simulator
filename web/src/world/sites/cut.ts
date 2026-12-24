// Lets the drawn terrain down where a place lays its own paving. Triangles are split exactly along the outline of the paving, the part inside is
// lowered, the part outside is not touched: no texture, no discard, no depth tricks, and nothing shows through a flagstone.
import * as THREE from 'three'

/** A convex outline in scene x, z with its bounds. */
export interface CutPiece { p: number[]; x0: number; z0: number; x1: number; z1: number }

/** Convex pieces in campus metres -> scene, all turning the same way. */
export function cutPieces(polys: [number, number][][]): CutPiece[] {
  return polys.map(q => {
    let a = 0; q.forEach((v, i) => { const w = q[(i + 1) % q.length]; a += v[0] * w[1] - w[0] * v[1] })
    const r = a > 0 ? q : [...q].reverse(), p = r.flatMap(v => [v[0], -v[1]]), xs = r.map(v => v[0]), zs = r.map(v => -v[1])
    return { p, x0: Math.min(...xs), x1: Math.max(...xs), z0: Math.min(...zs), z1: Math.max(...zs) }
  })
}

const N = 9 // x, y, z, nx, ny, nz, u, v, class
type V = number[]
const EPS = 1e-4

/** Splits a polygon by the line a -> b. Inside is on the left in campus axes, which is the right in scene x, z. */
function split(q: V[], ax: number, az: number, bx: number, bz: number): [V[] | null, V[] | null] {
  const dx = bx - ax, dz = bz - az, l = Math.hypot(dx, dz) || 1, d = q.map(v => ((v[0] - ax) * dz - (v[2] - az) * dx) / l)
  let pos = false, neg = false; for (const s of d) { if (s > EPS) pos = true; else if (s < -EPS) neg = true }
  if (!neg) return [q, null]; if (!pos) return [null, q]
  const I: V[] = [], O: V[] = []
  for (let i = 0; i < q.length; i++) {
    const j = (i + 1) % q.length, a = q[i], b = q[j], s = d[i], t = d[j]
    if (s >= -EPS) I.push(a); if (s <= EPS) O.push(a)
    if ((s > EPS && t < -EPS) || (s < -EPS && t > EPS)) { const k = s / (s - t), m = a.map((v, n) => v + (b[n] - v) * k); m[8] = a[8]; I.push(m); O.push(m) }
  }
  return [I.length > 2 ? I : null, O.length > 2 ? O : null]
}

/** Which pieces can touch a box, in their own order, or null. A tile has tens of thousands of triangles and a filling up to 1,800 cells: asking each about each took 180 ms in one frame, on the way to Lincoln, Olin and Uris. */
function finder(P: CutPiece[]): (x0: number, z0: number, x1: number, z1: number) => CutPiece[] | null {
  let X0 = Infinity, Z0 = Infinity, X1 = -Infinity, Z1 = -Infinity; for (const p of P) { X0 = Math.min(X0, p.x0); X1 = Math.max(X1, p.x1); Z0 = Math.min(Z0, p.z0); Z1 = Math.max(Z1, p.z1) }
  const n = Math.max(1, Math.min(64, Math.ceil(Math.sqrt(P.length) * 1.5))), sx = n / Math.max(X1 - X0, 1e-6), sz = n / Math.max(Z1 - Z0, 1e-6), L: number[][] = Array.from({ length: n * n }, () => [])
  const i = (x: number) => Math.max(0, Math.min(n - 1, Math.floor((x - X0) * sx))), j = (z: number) => Math.max(0, Math.min(n - 1, Math.floor((z - Z0) * sz)))
  P.forEach((p, k) => { for (let b = j(p.z0); b <= j(p.z1); b++) for (let a = i(p.x0); a <= i(p.x1); a++) L[b * n + a].push(k) })
  return (x0, z0, x1, z1) => {
    if (x1 <= X0 || x0 >= X1 || z1 <= Z0 || z0 >= Z1) return null
    const a0 = i(x0), a1 = i(x1), b0 = j(z0), b1 = j(z1); let l = L[b0 * n + a0]
    if (a1 > a0 || b1 > b0) { const s = new Set<number>(); for (let b = b0; b <= b1; b++) for (let a = a0; a <= a1; a++) for (const k of L[b * n + a]) s.add(k); l = [...s].sort((u, v) => u - v) }
    return l.length ? l.map(k => P[k]) : null
  }
}

/** New geometry with the ground let down by `drop` metres (or what the function says; below zero lifts) under the pieces, or null when none of them touches this tile. Works on its own output too. */
export function cutTile(...a: Parameters<typeof cutting>): THREE.BufferGeometry | null { const g = cutting(...a); for (;;) { const r = g.next(); if (r.done) return r.value } }
/** The same in slices, with a pause where `rest` wants one (core/uploads.ts, breather): even done well a tile takes some 30 to 80 ms. */
export async function cutTileSoon(rest: () => Promise<void> | void, ...a: Parameters<typeof cutting>): Promise<THREE.BufferGeometry | null> { const g = cutting(...a); for (;;) { const r = g.next(); if (r.done) return r.value; const w = rest(); if (w) await w } }
function* cutting(geo: THREE.BufferGeometry, m: THREE.Matrix4, all: CutPiece[], drop: number | ((x: number, y: number, z: number) => number)): Generator<void, THREE.BufferGeometry | null> {
  if (!geo.boundingBox) geo.computeBoundingBox()
  const box = geo.boundingBox!.clone().applyMatrix4(m), pieces = all.filter(c => c.x1 > box.min.x && c.x0 < box.max.x && c.z1 > box.min.z && c.z0 < box.max.z); if (!pieces.length) return null
  const pa = geo.getAttribute('position'), na = geo.getAttribute('normal'), ua = geo.getAttribute('uv'), sa = geo.getAttribute('_surf'), n = pa.count, W = new Float32Array(n * 3), v = new THREE.Vector3(), inv = m.clone().invert()
  for (let i = 0; i < n; i++) { v.fromBufferAttribute(pa, i).applyMatrix4(m); W[i * 3] = v.x; W[i * 3 + 1] = v.y; W[i * 3 + 2] = v.z }
  const ix = geo.index ? geo.index.array : Uint32Array.from({ length: n }, (_, i) => i), keep: number[] = [], extra: V[] = []
  const vert = (i: number): V => [W[i * 3], W[i * 3 + 1], W[i * 3 + 2], na.getX(i), na.getY(i), na.getZ(i), ua ? ua.getX(i) : 0, ua ? ua.getY(i) : 0, sa ? sa.getX(i) : 0]
  const emit = (q: V[], dy: typeof drop) => { for (let i = 1; i < q.length - 1; i++) for (const w of [q[0], q[i], q[i + 1]]) { keep.push(n + extra.length); if (dy) { const c = w.slice(); c[1] -= typeof dy === 'number' ? dy : dy(c[0], c[1], c[2]); extra.push(c) } else extra.push(w) } }
  const near = finder(pieces); let hit = false
  for (let t = 0; t < ix.length; t += 3) {
    if (t % 192 === 0) yield
    const a = ix[t], b = ix[t + 1], c = ix[t + 2], ax = W[a * 3], az = W[a * 3 + 2], bx = W[b * 3], bz = W[b * 3 + 2], cx = W[c * 3], cz = W[c * 3 + 2]
    if (Math.abs((bx - ax) * (cz - az) - (cx - ax) * (bz - az)) < 1e-6) { keep.push(a, b, c); continue } // skirts
    const x0 = Math.min(ax, bx, cx), x1 = Math.max(ax, bx, cx), z0 = Math.min(az, bz, cz), z1 = Math.max(az, bz, cz)
    const some = near(x0, z0, x1, z1); if (!some) { keep.push(a, b, c); continue }
    let rest: V[][] | null = null, down: V[][] = [], touched = false
    for (const p of some) {
      if (p.x1 <= x0 || p.x0 >= x1 || p.z1 <= z0 || p.z0 >= z1) continue
      rest ??= [[vert(a), vert(b), vert(c)]]; const next: V[][] = []
      for (const q of rest) {
        let inn: V[] | null = q; const outs: V[][] = [], k = p.p.length
        for (let i = 0; i < k && inn; i += 2) { const [I, O] = split(inn, p.p[i], p.p[i + 1], p.p[(i + 2) % k], p.p[(i + 3) % k]); if (O) outs.push(O); inn = I }
        if (inn) { touched = true; down.push(inn); next.push(...outs) } else next.push(q)
      }
      rest = next; if (!rest.length) break
    }
    if (!touched) { keep.push(a, b, c); continue }
    hit = true; for (const q of rest!) emit(q, 0); for (const q of down) emit(q, drop)
  }
  if (!hit) return null
  yield
  const M = n + extra.length, P = new Float32Array(M * 3), Q = new Int8Array(M * 4), T = ua ? new Float32Array(M * 2) : null, S = sa ? new Uint8Array(M) : null
  for (let i = 0; i < n; i++) { P[i * 3] = pa.getX(i); P[i * 3 + 1] = pa.getY(i); P[i * 3 + 2] = pa.getZ(i); Q[i * 4] = na.getX(i) * 127; Q[i * 4 + 1] = na.getY(i) * 127; Q[i * 4 + 2] = na.getZ(i) * 127; if (T) { T[i * 2] = ua.getX(i); T[i * 2 + 1] = ua.getY(i) } if (S) S[i] = sa.getX(i) }
  yield
  extra.forEach((e, k) => { const i = n + k; v.set(e[0], e[1], e[2]).applyMatrix4(inv); P[i * 3] = v.x; P[i * 3 + 1] = v.y; P[i * 3 + 2] = v.z; const l = 127 / (Math.hypot(e[3], e[4], e[5]) || 1); Q[i * 4] = e[3] * l; Q[i * 4 + 1] = e[4] * l; Q[i * 4 + 2] = e[5] * l; if (T) { T[i * 2] = e[6]; T[i * 2 + 1] = e[7] } if (S) S[i] = e[8] })
  yield
  const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.BufferAttribute(P, 3)); o.setAttribute('normal', new THREE.BufferAttribute(Q, 4, true))
  if (T) o.setAttribute('uv', new THREE.BufferAttribute(T, 2)); if (S) o.setAttribute('_surf', new THREE.BufferAttribute(S, 1))
  o.setIndex(new THREE.BufferAttribute(M < 65536 ? Uint16Array.from(keep) : Uint32Array.from(keep), 1)); o.computeBoundingBox(); o.computeBoundingSphere(); return o
}
void N
