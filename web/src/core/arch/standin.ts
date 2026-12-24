// Small made-up textures, drawn at start: the shared noise, and stand-ins for the material arrays until the real ones are there.
import * as THREE from 'three'
import { ARCH_N, MATERIALS, type ArchMaterial } from './table'

/** Small seeded generator (mulberry32). */
export function rng(seed: number): () => number {
  let a = seed >>> 0
  return () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296 }
}

/** Periodic value noise summed over octaves, n x n, fx by fy cells in the first octave. Returned with an even spread of values in 0..1. */
export function fbm(n: number, fx: number, fy: number, octaves: number, gain: number, seed: number): Float32Array {
  const out = new Float32Array(n * n), r = rng(seed); let amp = 1
  for (let o = 0; o < octaves; o++, fx *= 2, fy *= 2, amp *= gain) {
    if (fx > n / 2 && fy > n / 2) break
    const g = new Float32Array(fx * fy); for (let i = 0; i < g.length; i++) g[i] = r()
    const ix = new Int32Array(n), tx = new Float32Array(n)
    for (let x = 0; x < n; x++) { const q = (x / n) * fx, i = Math.floor(q), t = q - i; ix[x] = i; tx[x] = t * t * (3 - 2 * t) }
    for (let y = 0; y < n; y++) {
      const q = (y / n) * fy, j = Math.floor(q), s = q - j, t = s * s * (3 - 2 * s), a = (j % fy) * fx, b = ((j + 1) % fy) * fx
      for (let x = 0; x < n; x++) { const i = ix[x] % fx, k = (i + 1) % fx, u = tx[x]; out[y * n + x] += amp * ((g[a + i] * (1 - u) + g[a + k] * u) * (1 - t) + (g[b + i] * (1 - u) + g[b + k] * u) * t) }
    }
  }
  const s = Float32Array.from(out).sort(), m = s.length - 1
  for (let i = 0; i < out.length; i++) { let lo = 0, hi = m; const v = out[i]; while (lo < hi) { const c = (lo + hi) >> 1; if (s[c] < v) lo = c + 1; else hi = c } out[i] = lo / m }
  return out
}

let noise: THREE.DataTexture | null = null
/** 256 x 256, repeats. R soft clouds, G tall streaks, B blotches, A fine grain. Every channel is evenly spread over 0..1. */
export function noiseTexture(): THREE.DataTexture {
  if (noise) return noise
  const n = 256, d = new Uint8Array(n * n * 4)
  ;[fbm(n, 4, 4, 6, 0.5, 11), fbm(n, 24, 2, 4, 0.62, 12), fbm(n, 9, 9, 3, 0.35, 13), fbm(n, 48, 48, 2, 0.7, 14)].forEach((c, k) => { for (let i = 0; i < c.length; i++) d[i * 4 + k] = Math.round(c[i] * 255) })
  noise = new THREE.DataTexture(d, n, n, THREE.RGBAFormat); noise.name = 'arch-noise'
  noise.wrapS = noise.wrapT = THREE.RepeatWrapping; noise.minFilter = THREE.LinearMipmapLinearFilter; noise.magFilter = THREE.LinearFilter; noise.generateMipmaps = true; noise.anisotropy = 4; noise.needsUpdate = true
  return noise
}

const toSrgb = (v: number) => Math.round(255 * (v <= 0.0031308 ? v * 12.92 : 1.055 * Math.pow(Math.min(v, 1), 1 / 2.4) - 0.055))

/** Courses of a tile: [y0, y1, joints along x]. */
function layout(m: ArchMaterial, r: () => number): [number, number, number[]][] {
  const [W, H] = m.tile, rows: [number, number, number[]][] = []; let y = 0, k = 0
  while (y < H - 1e-4) {
    let h = m.course ?? [0.1, 0.15, 0.2, 0.2, 0.3][Math.floor(r() * 5)] * (/rockface/.test(m.name) ? 1.5 : 1); if (H - y - h < 0.08) h = H - y
    const xs: number[] = []
    if (m.module) { const o = m.kind === 'metal' || /panel|concrete|block/.test(m.name) ? 0 : (k % 2) * 0.5; for (let x = o * m.module; x < W - 1e-4; x += m.module) xs.push(x) }
    else if (/clapboard|wood_cladding|board/.test(m.name)) xs.push(r() * W)
    else { let x = r() * 0.3; const x0 = x; while (x < W + x0 - 0.1) { xs.push(x % W); x += h * (1.1 + r() * 2.2) } xs.sort((a, b) => a - b) }
    rows.push([y, Math.min(H, y + h), xs]); y += h; k++
  }
  return rows
}

/** One dot of the right colour for each material: enough until the real pictures are in, a second or two later and still behind the cover. The full stand-ins below take two seconds of the page's time, so they are made only when there are no files. */
export function plainArrays(): { color: THREE.DataArrayTexture; normal: THREE.DataArrayTexture; orh: THREE.DataArrayTexture } {
  const L = ARCH_N, col = new Uint8Array(4 * L), nor = new Uint8Array(4 * L), orh = new Uint8Array(4 * L)
  for (const m of MATERIALS) { const o = m.id * 4; for (let c = 0; c < 3; c++) col[o + c] = toSrgb(m.albedo[c]); col[o + 3] = 128; nor.set([128, 128, 128, 255], o); orh.set([255, Math.round(255 * Math.min(1, Math.max(.04, m.rough))), 128, 255], o) }
  const tex = (d: Uint8Array, name: string, srgb = false) => { const t = new THREE.DataArrayTexture(d, 1, 1, L); t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.name = name; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.needsUpdate = true; return t }
  return { color: tex(col, 'plain colour', true), normal: tex(nor, 'plain normal'), orh: tex(orh, 'plain orh') }
}
/** Flat-coloured layers with plain joints, 256 x 256 each. They only have to have the right scale and the right mean colour. */
export function standInArrays(): { color: THREE.DataArrayTexture; normal: THREE.DataArrayTexture; orh: THREE.DataArrayTexture } {
  const n = 256, L = ARCH_N, col = new Uint8Array(n * n * 4 * L), nor = new Uint8Array(n * n * 4 * L), orh = new Uint8Array(n * n * 4 * L)
  const soft = fbm(n, 6, 6, 5, 0.6, 21), fine = fbm(n, 40, 40, 2, 0.8, 22), H = new Float32Array(n * n), S = new Float32Array(n * n), J = new Float32Array(n * n)
  for (const m of MATERIALS) {
    const r = rng(m.id * 977 + 5), px = m.tile[0] / n, rough = m.relief >= 14, joint = m.joints ? (/^brick/.test(m.name) ? 0.01 : /llenroc|rockface|cobble|shale/.test(m.name) ? 0.014 : 0.006) : 0
    if (m.joints) {
      for (const [y0, y1, xs] of layout(m, r)) {
        const share = xs.map(() => r()), lift = xs.map(() => r())
        for (let j = Math.round(y0 / m.tile[1] * n); j < Math.round(y1 / m.tile[1] * n); j++) {
          const y = (j + 0.5) / n * m.tile[1], dy = Math.min(y - y0, y1 - y)
          for (let i = 0; i < n; i++) {
            const x = (i + 0.5) * px; let k = xs.length - 1, dx = 9
            for (let q = 0; q < xs.length; q++) { if (xs[q] <= x) k = q; const e = Math.abs(x - xs[q]); dx = Math.min(dx, e, m.tile[0] - e) }
            const e = Math.min(dx, dy), q = j * n + i, c = Math.min(1, Math.max(0, (e - joint / 2) / px + 0.5)), t = Math.min(1, e / (rough ? 0.05 : 0.012))
            J[q] = 1 - c; S[q] = share[k]; H[q] = c * (0.45 + 0.35 * lift[k] * +rough + (rough ? 0.2 * t * soft[q] : 0.4 * t))
          }
        }
      }
    } else { for (let q = 0; q < H.length; q++) { J[q] = 0; S[q] = 0.5; H[q] = 0.5 + 0.35 * (soft[q] - 0.5) + 0.15 * (fine[q] - 0.5) } }
    const base = m.id * n * n * 4, lum = m.albedo[1], mortar = lum < 0.3 ? 1.5 : 0.72, k = m.joints ? 0.36 : 0.12
    let mean = 0; const g = new Float32Array(n * n)
    for (let q = 0; q < g.length; q++) { g[q] = (1 + k * (S[q] - 0.5) + 0.1 * (soft[q] - 0.5) + 0.08 * (fine[q] - 0.5)) * (1 - J[q]) + mortar * J[q]; mean += g[q] } mean /= g.length
    const R = m.relief / 1000 / (2 * px)
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
      const q = j * n + i, o = base + q * 4, v = g[q] / mean, dx = (H[j * n + (i + 1) % n] - H[j * n + (i + n - 1) % n]) * R, dy = (H[((j + 1) % n) * n + i] - H[((j + n - 1) % n) * n + i]) * R, s = 1 / Math.hypot(dx, dy, 1)
      for (let c = 0; c < 3; c++) col[o + c] = toSrgb(m.albedo[c] * v * (1 + (S[q] - 0.5) * 0.08 * (1 - c)))
      col[o + 3] = Math.round(S[q] * 255); nor[o] = Math.round((-dx * s * 0.5 + 0.5) * 255); nor[o + 1] = Math.round((-dy * s * 0.5 + 0.5) * 255); nor[o + 2] = nor[o + 3] = 255
      orh[o] = Math.round(255 * (1 - 0.45 * J[q])); orh[o + 1] = Math.round(255 * Math.min(1, Math.max(0.04, m.rough + 0.08 * (fine[q] - 0.5)))); orh[o + 2] = Math.round(255 * H[q]); orh[o + 3] = 255
    }
  }
  const tex = (d: Uint8Array, name: string, srgb = false) => {
    const t = new THREE.DataArrayTexture(d, n, n, L); t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.name = name
    t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t
  }
  return { color: tex(col, 'arch-standin-color', true), normal: tex(nor, 'arch-standin-normal'), orh: tex(orh, 'arch-standin-orh') }
}
