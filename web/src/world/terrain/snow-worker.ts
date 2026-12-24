// Builds the banks of snow that shovels and ploughs leave beside walks and roads, one 125 m tile at a time, away from the main thread.
// In: the tile's surf picture (what the ground is, how far the next edge), its ground mesh, and the noise picture the ground shader uses.
// Out: a strip mesh along every edge between cleared and uncleared ground. Heights are separate, so that the snow can grow.

export interface SnowJob { id: string; url: string; x0: number; z0: number; pos: Float32Array; idx: Uint32Array; noise: Uint8Array; step: number }
export interface SnowMesh { id: string; pos: Float32Array; nor: Float32Array; up: Float32Array; idx: Uint32Array }

const W = 512, PX = 0.25, PAD = 6
/** 1 cleared, 2 snow stays, 0 neither (walls, water). By class number, see classes.py. */
const KIND = [2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 0, 0, 1, 1, 2, 1, 2]

const smooth = (a: number, b: number, v: number) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t) }
let N: Uint8Array
/** The shader's noise picture, bilinear, periodic, channel c. */
function tex(u: number, v: number, c: number): number {
  const x = u * 256 - 0.5, y = v * 256 - 0.5, i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j, a = i & 255, b = (i + 1) & 255, p = (j & 255) * 256, q = ((j + 1) & 255) * 256
  return ((N[(p + a) * 4 + c] * (1 - f) + N[(p + b) * 4 + c] * f) * (1 - g) + (N[(q + a) * 4 + c] * (1 - f) + N[(q + b) * 4 + c] * f) * g) / 255
}
/** The same without its grain, as the shader reads it from mip level 3.5: the mean over a dozen texels. */
function soft(u: number, v: number, c: number): number { let s = 0; for (let j = -2; j <= 2; j++) for (let i = -2; i <= 2; i++) s += tex(u + i * 2.4 / 256, v + j * 2.4 / 256, c); return s / 25 }
const hash = (i: number, j: number, k: number) => { let h = Math.imul(i, 374761393) ^ Math.imul(j, 668265263) ^ Math.imul(k, 2246822519); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296 }
/** Lumps as a shovel throws them: rounded blocks of random size, 0..1. */
function chunks(x: number, z: number, cell: number, k: number): number {
  const u = x / cell, v = z / cell, i = Math.floor(u), j = Math.floor(v); let best = 0
  for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) {
    const p = i + a, q = j + b, r = 0.45 + 0.5 * hash(p, q, k + 2), dx = u - p - hash(p, q, k), dz = v - q - hash(p, q, k + 1), d = (dx * dx + dz * dz) / (r * r)
    if (d < 1) best = Math.max(best, Math.sqrt(1 - d) * (0.45 + 0.55 * hash(p, q, k + 3)))
  }
  return best
}

async function build(j: SnowJob): Promise<SnowMesh> {
  N = j.noise
  const r = await fetch(j.url); if (!r.ok) throw new Error('surf ' + r.status)
  const bmp = await createImageBitmap(await r.blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }), cv = new OffscreenCanvas(W, W), g = cv.getContext('2d', { willReadFrequently: true })!
  g.drawImage(bmp, 0, 0); bmp.close(); const S = g.getImageData(0, 0, W, W).data
  // Signed metres to the edge between cleared (below 0) and uncleared ground; NaN where there is neither.
  const D = new Float32Array(W * W)
  for (let k = 0; k < D.length; k++) {
    const a = KIND[S[k * 4]] ?? 0, b = KIND[S[k * 4 + 1]] ?? 0, d = S[k * 4 + 2] / 100
    D[k] = !a ? NaN : (a === 2 ? 1 : -1) * (b && b !== a ? d : Math.max(d, 0.4))
  }
  const at = (x: number, z: number): number => { // bilinear in metres from the tile's corner
    const u = x / PX + PAD - 0.5, v = z / PX + PAD - 0.5, i = Math.min(W - 2, Math.max(0, Math.floor(u))), k = Math.min(W - 2, Math.max(0, Math.floor(v))), f = u - i, h = v - k, o = k * W + i
    const s = (D[o] * (1 - f) + D[o + 1] * f) * (1 - h) + (D[o + W] * (1 - f) + D[o + W + 1] * f) * h; return s !== s ? -1 : s
  }
  // Ground heights on a 0.5 m grid from the mesh as drawn.
  const M = 251, H = new Float32Array(M * M).fill(NaN), P = j.pos, I = j.idx
  for (let t = 0; t < I.length; t += 3) {
    const a = I[t] * 3, b = I[t + 1] * 3, c = I[t + 2] * 3, ax = (P[a] - j.x0) * 2, az = (P[a + 2] - j.z0) * 2, bx = (P[b] - j.x0) * 2, bz = (P[b + 2] - j.z0) * 2, cx = (P[c] - j.x0) * 2, cz = (P[c + 2] - j.z0) * 2, d = (bx - ax) * (cz - az) - (cx - ax) * (bz - az)
    if (Math.abs(d) < 1e-7) continue
    for (let z = Math.max(0, Math.ceil(Math.min(az, bz, cz) - 1e-4)); z <= Math.min(M - 1, Math.floor(Math.max(az, bz, cz) + 1e-4)); z++) for (let x = Math.max(0, Math.ceil(Math.min(ax, bx, cx) - 1e-4)); x <= Math.min(M - 1, Math.floor(Math.max(ax, bx, cx) + 1e-4)); x++) {
      const u = ((x - ax) * (cz - az) - (cx - ax) * (z - az)) / d, v = ((bx - ax) * (z - az) - (x - ax) * (bz - az)) / d
      if (u < -1e-3 || v < -1e-3 || u + v > 1.001) continue
      const y = P[a + 1] + u * (P[b + 1] - P[a + 1]) + v * (P[c + 1] - P[a + 1]); if (!(H[z * M + x] > y)) H[z * M + x] = y
    }
  }
  const height = (x: number, z: number): number => { const u = Math.min(M - 1.001, Math.max(0, x * 2)), v = Math.min(M - 1.001, Math.max(0, z * 2)), i = u | 0, k = v | 0, f = u - i, h = v - k, o = k * M + i; return (H[o] * (1 - f) + H[o + 1] * f) * (1 - h) + (H[o + M] * (1 - f) + H[o + M + 1] * f) * h }

  // Marching squares. A vertex lives on a grid edge; its number is that edge.
  const nb = new Map<number, number[]>(), put = new Map<number, [number, number]>(), link = (a: number, b: number) => { (nb.get(a) ?? nb.set(a, []).get(a)!).push(b); (nb.get(b) ?? nb.set(b, []).get(b)!).push(a) }
  const cross = (o: number, dx: number, dz: number): number => { const e = dx ? o : o + W * W, a = D[o], b = D[o + (dx ? 1 : W)], t = a / (a - b); if (!put.has(e)) put.set(e, [((o % W) + 0.5 - PAD + dx * t) * PX, (Math.floor(o / W) + 0.5 - PAD + dz * t) * PX]); return e }
  for (let z = 0; z < W - 1; z++) for (let x = 0; x < W - 1; x++) {
    const o = z * W + x, a = D[o], b = D[o + 1], c = D[o + W + 1], d = D[o + W]; if (a !== a || b !== b || c !== c || d !== d) continue
    const e: number[] = []; if (a < 0 !== b < 0) e.push(cross(o, 1, 0)); if (b < 0 !== c < 0) e.push(cross(o + 1, 0, 1)); if (d < 0 !== c < 0) e.push(cross(o + W, 1, 0)); if (a < 0 !== d < 0) e.push(cross(o, 0, 1))
    if (e.length === 2) link(e[0], e[1]); else if (e.length === 4) { link(e[0], e[3]); link(e[1], e[2]) }
  }
  const pos: number[] = [], nor: number[] = [], up: number[] = [], idx: number[] = [], seen = new Set<number>()
  const chain = (start: number): number[] => { const c = [start]; seen.add(start); for (let at = start; ;) { const n = (nb.get(at) ?? []).find(v => !seen.has(v)); if (n === undefined) break; seen.add(n); c.push(n); at = n } return c }
  const ends = [...nb.keys()].filter(k => nb.get(k)!.length === 1), all = [...ends, ...nb.keys()]
  for (const s0 of all) {
    if (seen.has(s0)) continue
    const c = chain(s0); if (c.length < 6) continue
    // Even steps, then a soft smoothing of the outline: nobody shovels round every tuft.
    const raw = c.map(k => put.get(k)!), pts: [number, number][] = [raw[0]]; let need = j.step, L = 0
    for (let i = 1; i < raw.length; i++) { let [ax, az] = raw[i - 1]; const [bx, bz] = raw[i]; let l = Math.hypot(bx - ax, bz - az); while (l >= need) { const t = need / l; ax += (bx - ax) * t; az += (bz - az) * t; pts.push([ax, az]); l -= need; need = j.step; L += j.step } need -= l }
    if (L < 1.4) continue
    const n = pts.length, R = Math.round(0.45 / j.step), q: [number, number][] = pts.map((_, i) => { let x = 0, z = 0, w = 0; for (let k = -R; k <= R; k++) { const p = pts[i + k]; if (!p) continue; const g = Math.exp(-3 * (k / R) ** 2); x += p[0] * g; z += p[1] * g; w += g } return [x / w, z / w] })
    // Which side is the snow?
    let side = 0; for (let i = 2; i < n - 2; i += 3) { const tx = q[i + 1][0] - q[i - 1][0], tz = q[i + 1][1] - q[i - 1][1], l = Math.hypot(tx, tz) || 1; side += at(q[i][0] - tz / l * 0.3, q[i][1] + tx / l * 0.3) - at(q[i][0] + tz / l * 0.3, q[i][1] - tx / l * 0.3) }
    side = Math.sign(side) || 1
    // Across the bank: how far out, how high, how lumpy.
    const Q = [-0.03, 0.03, 0.09, 0.18, 0.31, 0.48, 0.70, 1.0], T = [0, 0.46, 0.80, 0.98, 1, 0.70, 0.28, 0], B = Q.length; let prev = -1
    for (let i = 1; i < n - 1; i++) {
      const [x, z] = q[i]; if (x < 0 || z < 0 || x > 125.05 || z > 125.05) { prev = -1; continue }
      const tx = q[i + 1][0] - q[i - 1][0], tz = q[i + 1][1] - q[i - 1][1], l = Math.hypot(tx, tz) || 1, nx = -tz / l * side, nz = tx / l * side, wx = x + j.x0, wz = z + j.z0
      const gap = 0.11 * smooth(0.52, 0.75, soft(wx * 0.061 + 0.17, wz * 0.061 + 0.17, 0)), big = smooth(0.38, 0.64, soft(wx * 0.037 + 0.6, wz * 0.037 + 0.2, 0)), mid = soft(wx * 0.17 + 0.3, wz * 0.17 + 0.9, 2), hi = 0.05 + 0.27 * big + 0.12 * mid * mid, wide = 0.6 + 0.5 * big + 0.5 * soft(wx * 0.05 + 0.4, wz * 0.05 + 0.8, 0)      /* long stretches of hardly any bank, then a real heap where the plough turned */
      const row = pos.length / 3
      for (let b = 0; b < B; b++) {
        const u = gap + Q[b] * wide, jig = b && b < B - 1 ? 0.05 * (hash(Math.round(wx * 40), Math.round(wz * 40), b) - 0.5) : 0, vx = x + nx * (u + jig), vz = z + nz * (u + jig), X = vx + j.x0, Z = vz + j.z0
        const lump = chunks(X, Z, 0.21, 11) * 0.6 + chunks(X, Z, 0.42, 31) * 0.55, room = smooth(-0.02, 0.16, at(vx, vz)), h = T[b] * hi * (0.52 + 0.85 * lump) * room
        const y = height(vx, vz); pos.push(X, (y === y ? y : 0) - (b === 0 || b === B - 1 ? 0.03 : 0.0), Z); up.push(y === y ? h : 0); nor.push(0, 1, 0)
      }
      if (prev >= 0) for (let b = 0; b < B - 1; b++) { const p0 = prev + b, p1 = p0 + 1, r0 = row + b, r1 = r0 + 1; if (side > 0) idx.push(p0, p1, r0, p1, r1, r0); else idx.push(p0, r0, p1, p1, r0, r1) }
      prev = row
    }
  }
  // Normals of the full-grown bank.
  const Po = Float32Array.from(pos), U = Float32Array.from(up), No = new Float32Array(pos.length), Ix = Uint32Array.from(idx)
  for (let t = 0; t < Ix.length; t += 3) {
    const a = Ix[t], b = Ix[t + 1], c = Ix[t + 2], ax = Po[a * 3], ay = Po[a * 3 + 1] + U[a], az = Po[a * 3 + 2], ux = Po[b * 3] - ax, uy = Po[b * 3 + 1] + U[b] - ay, uz = Po[b * 3 + 2] - az, vx = Po[c * 3] - ax, vy = Po[c * 3 + 1] + U[c] - ay, vz = Po[c * 3 + 2] - az
    const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; for (const k of [a, b, c]) { No[k * 3] += nx; No[k * 3 + 1] += ny; No[k * 3 + 2] += nz }
  }
  for (let k = 0; k < No.length; k += 3) { const l = Math.hypot(No[k], No[k + 1], No[k + 2]) || 1; No[k] /= l; No[k + 1] /= l; No[k + 2] /= l; if (No[k + 1] < 0) { No[k] *= -1; No[k + 1] *= -1; No[k + 2] *= -1 } }
  return { id: j.id, pos: Po, nor: No, up: U, idx: Ix }
}

self.onmessage = (e: MessageEvent<SnowJob>) => {
  build(e.data).then(m => (self as any).postMessage(m, [m.pos.buffer, m.nor.buffer, m.up.buffer, m.idx.buffer]), err => (self as any).postMessage({ id: e.data.id, error: String(err?.message ?? err) }))
}
