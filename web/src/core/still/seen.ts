// What is in view: some nine thousand points of the picture with their place in the world and which way they face, read back once when the picture comes to rest.
// The shadow maps are cut to fit exactly these points, and the sky is sampled where it matters to these surfaces.
import * as THREE from 'three'
import { CamUniforms, DEPTH_GLSL, Pass } from '../post/fullscreen'

const W = 128, H = 72, N = W * H
export const BINS = 28

export class Seen {
  /** World positions x, y, z and the logarithmic distance bin, for 2 N points at most. */
  at = new Float32Array(N * 2 * 4)
  n = 0
  /** Middle of each distance bin in metres. */
  dist = new Float32Array(BINS)
  near = 1; far = 100
  /** Share of the picture that is not sky. */
  solid = 0
  private data = new Float32Array(W * H * 3 * 4)
  private rt = new THREE.WebGLRenderTarget(W, H * 3, { type: THREE.FloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: false })
  private pass: Pass
  private faces = new Float32Array(64 * 4)

  constructor(private r: THREE.WebGLRenderer, private cam: CamUniforms) {
    this.pass = new Pass('still-seen', /* glsl */`#include <common>\n${DEPTH_GLSL} uniform highp sampler2D tDepth;
      vec3 at(ivec2 p) { ivec2 S = textureSize(tDepth, 0); p = clamp(p, ivec2(0), S - 1); return worldRay((vec2(p) + .5) / vec2(S)) * viewDist(texelFetch(tDepth, p, 0).r); }
      float h(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
      void main(){ ivec2 g = ivec2(gl_FragCoord.xy), S = textureSize(tDepth, 0); int part = g.y / ${H}; g.y -= part * ${H}; vec2 cell = vec2(S) / vec2(${W}., ${H}.);
        ivec2 p = ivec2((vec2(g) + vec2(h(vec2(g)), h(vec2(g.yx) + 31.7))) * cell); float d = texelFetch(tDepth, min(p, S - 1), 0).r;
        if (part == 0) { gl_FragColor = isSky(d) ? vec4(0.) : vec4(at(p) + uCamPos, viewDist(d)); return; }
        if (part == 1) { if (isSky(d)) { gl_FragColor = vec4(0.); return; } vec3 c = at(p), l = c - at(p - ivec2(1, 0)), r = at(p + ivec2(1, 0)) - c, b = c - at(p - ivec2(0, 1)), t = at(p + ivec2(0, 1)) - c;
          vec3 x = dot(l, l) < dot(r, r) ? l : r, y = dot(b, b) < dot(t, t) ? b : t, n = cross(x, y); float k = length(n); n = k > 0. ? n / k : vec3(0., 1., 0.); gl_FragColor = vec4(dot(n, c) > 0. ? -n : n, 1.); return; }
        // the nearest thing in the cell, so that a twig close by is not left out
        float best = 1e9; ivec2 q = ivec2(-1); for (int j = 0; j < 5; j++) for (int i = 0; i < 5; i++) { ivec2 s = min(ivec2((vec2(g) + (vec2(float(i), float(j)) + .5) / 5.) * cell), S - 1); float e = texelFetch(tDepth, s, 0).r; if (isSky(e)) continue; float z = viewDist(e); if (z < best) { best = z; q = s; } }
        gl_FragColor = q.x < 0 ? vec4(0.) : vec4(at(q) + uCamPos, best); }`, { tDepth: { value: null }, ...cam.u })
  }

  async read(depth: THREE.Texture, camera: THREE.PerspectiveCamera, now = false): Promise<void> {
    const old = this.r.getRenderTarget(); this.cam.update(camera); this.pass.u.tDepth.value = depth; this.pass.render(this.r, this.rt); this.r.setRenderTarget(old)
    if (now) this.r.readRenderTargetPixels(this.rt, 0, 0, W, H * 3, this.data); else await this.r.readRenderTargetPixelsAsync(this.rt, 0, 0, W, H * 3, this.data)
    this.sort(camera)
  }

  private sort(camera: THREE.PerspectiveCamera): void {
    const d = this.data, a = this.at, c = camera.position, F = this.faces; let n = 0, lo = 1e9, hi = 0, solid = 0; F.fill(0)
    for (const part of [0, 2]) for (let i = 0, k = part * N * 4; i < N; i++, k += 4) {
      const z = d[k + 3]; if (!(z > 0) || z > 4000) continue; if (!part) solid++
      const x = d[k], y = d[k + 1], w = d[k + 2], q = Math.hypot(x - c.x, y - c.y, w - c.z); a[n * 4] = x; a[n * 4 + 1] = y; a[n * 4 + 2] = w; a[n * 4 + 3] = q; n++; if (q < lo) lo = q; if (q > hi) hi = q
    }
    this.n = n; this.solid = solid / N; if (!n) { lo = 1; hi = 100 } this.near = Math.max(lo, 0.05); this.far = Math.max(hi, this.near * 1.5)
    const k = BINS / Math.log(this.far / this.near); for (let i = 0; i < n; i++) a[i * 4 + 3] = Math.min(BINS - 1, Math.max(0, Math.floor(Math.log(a[i * 4 + 3] / this.near) * k)))
    for (let i = 0; i < BINS; i++) this.dist[i] = this.near * Math.exp((i + 0.5) / k)
    // which way the surfaces face, in 64 octahedral cells
    for (let i = 0, q = N * 4; i < N; i++, q += 4) {
      if (d[q + 3] < 0.5) continue; const x = d[q], y = d[q + 1], z = d[q + 2], s = 1 / (Math.abs(x) + Math.abs(y) + Math.abs(z) || 1); let u = x * s, v = z * s
      if (y < 0) { const t = u; u = (1 - Math.abs(v)) * (u < 0 ? -1 : 1); v = (1 - Math.abs(t)) * (v < 0 ? -1 : 1) }
      const o = (Math.min(7, Math.floor((v * 0.5 + 0.5) * 8)) * 8 + Math.min(7, Math.floor((u * 0.5 + 0.5) * 8))) * 4; F[o] += x; F[o + 1] += y; F[o + 2] += z; F[o + 3]++
    }
  }

  /** Root mean square, over what is in view, of how squarely light from a direction falls. */
  want = (x: number, y: number, z: number): number => {
    const F = this.faces; let s = 0, t = 0; for (let o = 0; o < 256; o += 4) { const n = F[o + 3]; if (!n) continue; const c = (F[o] * x + F[o + 1] * y + F[o + 2] * z) / n; t += n; if (c > 0) s += n * c * c }
    return t ? Math.sqrt(s / t) + 0.06 : 0.5 * y + 0.3
  }
}
