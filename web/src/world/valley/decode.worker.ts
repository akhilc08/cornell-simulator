// Unpacks the 16 bit height grids and the hull mesh away from the main thread.
async function inflate(b: ArrayBuffer): Promise<Uint8Array> { return new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer()) }

/** Half float of (code * zs + z0 - 240) for every code. */
let half: Uint16Array | null = null
function table(z0: number, zs: number): Uint16Array {
  if (half) return half
  const f = new Float32Array(1), u = new Uint32Array(f.buffer); half = new Uint16Array(65536)
  for (let i = 0; i < 65536; i++) {
    f[0] = z0 + zs * i - 240; const x = u[0], s = (x >> 16) & 0x8000, e = ((x >> 23) & 255) - 112, m = x & 0x7fffff
    if (e <= 0) half[i] = e < -10 ? s : s | (((m | 0x800000) >> (14 - e)) + ((((m | 0x800000) >> (13 - e)) & 1)))
    else { let h = (e << 10) | (m >> 13); if (m & 0x1000) h++; half[i] = s | h }
  }
  return half
}

self.onmessage = async (ev: MessageEvent) => {
  const { id, kind, buf, n, z0, zs, head } = ev.data
  try {
    if (kind === 'grow') {      // a grey picture as bytes, enlarged where a small machine gets half the size. 0.9 s for the page when it did this itself
      const p = await createImageBitmap(new Blob([buf]), { resizeWidth: n, resizeHeight: n, resizeQuality: 'high', colorSpaceConversion: 'none', premultiplyAlpha: 'none' }), c = new OffscreenCanvas(n, n).getContext('2d', { willReadFrequently: true })!, out = new Uint8Array(n * n)
      for (let y = 0; y < n; y += 512) { c.canvas.height = 512; c.drawImage(p, 0, -y); const d = c.getImageData(0, 0, n, 512).data; for (let i = 0, o = y * n; i < d.length; i += 4, o++) out[o] = d[i] }
      p.close(); (self as any).postMessage({ id, out }, [out.buffer]); return
    }
    const b = await inflate(buf)
    if (kind === 'height') {
      const N = n * n, q = new Uint16Array(N), h = new Uint16Array(N), t = table(z0, zs)
      for (let j = 0, k = 0; j < n; j++) {
        for (let i = 0; i < n; i++, k++) {
          const z = b[k] | (b[N + k] << 8), d = (z >>> 1) ^ -(z & 1)
          const v = i ? (j ? q[k - 1] + q[k - n] - q[k - n - 1] : q[k - 1]) : j ? q[k - n] : 0
          q[k] = (v + d) & 65535; h[k] = t[q[k]]
        }
      }
      ;(self as any).postMessage({ id, q, h }, [q.buffer, h.buffer])
    } else {
      const out: { pos: Float32Array; idx: Uint16Array }[] = [], tr: ArrayBuffer[] = []; let o = 0
      for (const c of head as number[][]) {
        const [ox, oy, nv, nt] = c, u = new Uint16Array(b.buffer.slice(b.byteOffset + o, b.byteOffset + o + nv * 6)); o += nv * 6
        const idx = new Uint16Array(b.buffer.slice(b.byteOffset + o, b.byteOffset + o + nt * 6)); o += nt * 6
        const pos = new Float32Array(nv * 3); for (let i = 0; i < nv; i++) { pos[i * 3] = ox + u[i] * 4; pos[i * 3 + 1] = u[2 * nv + i] * 0.05 - 900; pos[i * 3 + 2] = -(oy + u[nv + i] * 4) }
        out.push({ pos, idx }); tr.push(pos.buffer as ArrayBuffer, idx.buffer as ArrayBuffer)
      }
      ;(self as any).postMessage({ id, out }, tr)
    }
  } catch (e: any) { (self as any).postMessage({ id, error: String(e?.message ?? e) }) }
}
