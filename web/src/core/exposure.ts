// The light meter. The hour and the weather set the exposure (sky.pre); the meter only leans on it, by about a stop, for what is in front of the camera:
// up in the shade of big trees, down against the sun or over fresh snow. Slow like an eye, at once after a jump.
import * as THREE from 'three'

export class Meter {
  /** Factor on top of sky.pre. */
  value = 1
  /** Mean of the logarithm (base 2) of what the picture's middle shows, before the film curve. */
  seen = NaN
  /** How far the brightest eighth lies above middle grey, in stops. */
  top = NaN
  private want = 1
  /** How much of the picture's middle is snow, 0..1. */
  share = 0
  /** That share as the eye has got used to it: it takes a few seconds, so nothing pumps while one turns. */
  private used = 0
  private since = 0
  private snow = 0
  private white = new THREE.Vector3(1, 1, 1)
  private shade = new THREE.Color(1, 1, 1)
  private buf?: Uint16Array
  private busy = false
  private wait = 0
  constructor(private r: THREE.WebGLRenderer) {}

  /** `small`: a tiny copy of the picture, exposed by sky.pre alone. `now`: wait for it (after a jump, and in stills).
   *  `snow`: how much lies on the ground; `white`: gains of the white balance; `sky`: light of the sky on open ground. */
  /** Frames between two readings. No more often while the hour or the weather glides: each reading makes the page wait until the card has caught up, up to 145 ms just then, and the value glides anyway. */
  every = 6
  update(small: THREE.WebGLRenderTarget, dt: number, now: boolean, snow = 0, white?: THREE.Vector3, sky?: THREE.Color, hurry = false): void {
    this.snow = snow; if (white) this.white.copy(white); if (sky) this.shade.copy(sky).multiplyScalar(0.8 / Math.PI)
    this.since = now ? Infinity : this.since + dt
    if (now) { const b = this.alloc(small); this.r.setRenderTarget(null); this.r.readRenderTargetPixels(small, 0, 0, small.width, small.height, b); this.solve(b, small.width, small.height); this.value = this.want; return }
    if (!this.busy && --this.wait < 0) {
      this.wait = this.every; this.busy = true; const b = this.alloc(small), w = small.width, h = small.height; this.r.setRenderTarget(null)
      this.r.readRenderTargetPixelsAsync(small, 0, 0, w, h, b).then(() => { this.busy = false; if (b.length === w * h * 4) this.solve(b, w, h) }, () => { this.busy = false })
    }
    const k = Math.log2(this.want / this.value); this.value *= 2 ** (k * (1 - Math.exp(-dt / (k < 0 ? 0.7 : 1.6) * (hurry ? 4 : 1))))
  }
  private alloc(t: THREE.WebGLRenderTarget): Uint16Array { const n = t.width * t.height * 4; if (this.buf?.length !== n) this.buf = new Uint16Array(n); return this.buf }

  private solve(b: Uint16Array, w: number, h: number): void {
    const f = THREE.DataUtils.fromHalfFloat, v: [number, number][] = [], all: number[] = [], s_ = THREE.MathUtils.smoothstep, G = this.white, Y = this.shade, D = Y.r * 0.2126 + Y.g * 0.7152 + Y.b * 0.0722; let W = 0, S = 0
    /** 0 grey, 1 pure colour, after these gains. */
    const tone = (b: Uint16Array, k: number, x: number, y: number, z: number) => { x *= f(b[k]); y *= f(b[k + 1]); z *= f(b[k + 2]); return 1 - Math.min(x, y, z) / Math.max(x, y, z, 1e-6) }
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
      const k = (j * w + i) * 4, l = f(b[k]) * 0.2126 + f(b[k + 1]) * 0.7152 + f(b[k + 2]) * 0.0722, x = (i + 0.5) / w - 0.5, y = (j + 0.5) / h - 0.42, g = Math.exp(-(x * x * 5 + y * y * 7))
      if (Number.isFinite(l)) { const q = Math.log2(Math.max(l, 1e-4)); v.push([q, g]); all.push(q); W += g
        // Snow is what has no colour of its own, in the light of the sun or in that of the sky, and is at least as bright as snow in the shade. Bright cloud passes too: over snow both have to come out white.
        if (this.snow > 0) { S += g * s_(l, 0.45 * D, 0.9 * D) * (1 - s_(Math.min(tone(b, k, G.x, G.y, G.z), tone(b, k, D / Y.r, D / Y.g, D / Y.b)), 0.2, 0.36)) } }
    }
    if (!v.length) return
    // The darkest tenth and the brightest tenth do not vote: a lamp or a black doorway should not change the picture.
    v.sort((a, c) => a[0] - c[0]); let s = 0, t = 0, u = 0
    for (const [l, g] of v) { const a = u / W; u += g; if (a > 0.1 && a < 0.9) { s += l * g; t += g } }
    // A bright sky keeps its colour: the brightest eighth of the picture should not lie much more than one and a half stops above grey.
    all.sort((a, c) => a - c); const top = all[Math.floor(all.length * 0.88)] + 2.47
    this.seen = s / t; this.top = top
    // Snow has to come out white, so a picture with much of it may be brighter than others. It is the snow in the picture that counts, not the snow on the ground: a wall in the sun is no brighter for it.
    this.share = S / W; this.used += (s_(this.share, 0.03, 0.3) - this.used) * (1 - Math.exp(-this.since / 3)); this.since = 0; const white = this.snow * this.used; this.want = 2 ** Math.max(-1.3, Math.min(0.9, Math.min((-2.1 + 1.5 * white - this.seen) * 0.42, 0.9 + (1.75 + 1.2 * white - top) * 0.75)))
  }
}
