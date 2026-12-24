// A small tiling picture of leaf clumps: rounded lumps with dark gaps, coarse (r) and fine (g), and the slope of the coarse ones (b, a). Made once at start.
import { breather } from '../../core/uploads'
import * as THREE from 'three'
export async function clumpTexture(n = 256): Promise<THREE.DataTexture> {
  const rest = breather(4)
  let s = 7; const rnd = () => { s = (s * 16807) % 2147483647; return s / 2147483647 }
  const cells = (k: number) => { // k x k jittered points, tiling
    const p = new Float32Array(k * k * 3); for (let i = 0; i < k * k; i++) { p[i * 3] = rnd(); p[i * 3 + 1] = rnd(); p[i * 3 + 2] = 0.65 + 0.35 * rnd() }
    return (x: number, y: number) => { const fx = x * k, fy = y * k, ix = Math.floor(fx), iy = Math.floor(fy); let best = 0
      for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) { const a = ((iy + j + k) % k) * k + ((ix + i + k) % k), dx = ix + i + p[a * 3] - fx, dy = iy + j + p[a * 3 + 1] - fy, d = 1 - (dx * dx + dy * dy) * 1.25; if (d > 0) best = Math.max(best, Math.sqrt(d) * p[a * 3 + 2]) }
      return best }
  }
  const a = cells(13), b = cells(31), c = cells(61), h = new Float32Array(n * n), f = new Float32Array(n * n), d = new Uint8Array(n * n * 4)
  const q = (x: number) => Math.max(0, Math.min(255, Math.round(x * 255)))
  for (let j = 0, k = 0; j < n; j++, await rest()) for (let i = 0; i < n; i++, k++) { const x = (i + 0.5) / n, y = (j + 0.5) / n; h[k] = a(x, y) * 0.68 + b(x, y) * 0.32; f[k] = b(x, y) * 0.45 + c(x, y) * 0.55 }
  // r lumps, g fine lumps, b and a the slope of r (0.5 = flat, one unit of height per 1/32 of the tile = 1)
  for (let j = 0, k = 0; j < n; j++, await rest()) for (let i = 0; i < n; i++, k++) {
    const g = (x: number, y: number) => h[((y + n) % n) * n + ((x + n) % n)], s = n / 2 / 32
    d[k * 4] = q(h[k]); d[k * 4 + 1] = q(f[k]); d[k * 4 + 2] = q(0.5 + 0.5 * (g(i + 1, j) - g(i - 1, j)) * s * 0.7); d[k * 4 + 3] = q(0.5 + 0.5 * (g(i, j + 1) - g(i, j - 1)) * s * 0.7)
  }
  const t = new THREE.DataTexture(d, n, n, THREE.RGBAFormat, THREE.UnsignedByteType); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; t.name = 'valley-clumps'; return t
}
