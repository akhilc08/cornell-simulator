// Light that spreads inside the lens and the eye: a wide, faint glow with no threshold, so nothing pops in and out of it.
// The same pyramid ends in a tiny picture that the light meter reads.
import * as THREE from 'three'
import { Pass, SMALL, rt } from './fullscreen'

export class Bloom {
  private levels: THREE.WebGLRenderTarget[] = []
  private ups: THREE.WebGLRenderTarget[] = []
  private first: Pass
  private down: Pass
  private up: Pass
  private mean: Pass
  private wide: Pass
  private local = [rt(4, 4, { format: THREE.RGFormat }), rt(4, 4, { format: THREE.RGFormat })]
  constructor(private r: THREE.WebGLRenderer, private n = 6) {
    for (let i = 0; i < n; i++) { this.levels.push(rt(4, 4, i === 4 ? {} : SMALL)); if (i < n - 1) this.ups.push(rt(4, 4, SMALL)) }
    // 13 taps in five overlapping boxes. On the first level each box is weighed by how dark it is, so a single glittering pixel cannot flash. That level is a quarter of the size: the glow is wide and faint, and the two half-size passes it saves were the dearest of all.
    const body = (karis: boolean) => `varying vec2 vUv; uniform sampler2D tIn; uniform vec2 uPx; uniform float uGain, uPacked;
      vec3 S(float x, float y) { vec3 c = texture(tIn, vUv + vec2(x, y) * uPx).rgb; ${karis ? 'if (uPacked > .5) c = 4. * c / max(1. - dot(c, vec3(.25, .5, .25)), 5e-4);' : ''} return min(c * uGain, vec3(900.)); } float W(vec3 c) { return ${karis ? '1. / (1. + max(c.r, max(c.g, c.b)))' : '1.'}; }
      void main(){ vec3 a = S(-2., 2.), b = S(0., 2.), c = S(2., 2.), d = S(-2., 0.), e = S(0., 0.), f = S(2., 0.), g = S(-2., -2.), h = S(0., -2.), i = S(2., -2.), j = S(-1., 1.), k = S(1., 1.), l = S(-1., -1.), m = S(1., -1.);
        vec3 A = (j + k + l + m) * .25, B = (a + b + d + e) * .25, C = (b + c + e + f) * .25, D = (d + e + g + h) * .25, E = (e + f + h + i) * .25;
        vec4 s = vec4(A, 1.) * .5 * W(A) + (vec4(B, 1.) * W(B) + vec4(C, 1.) * W(C) + vec4(D, 1.) * W(D) + vec4(E, 1.) * W(E)) * .125; gl_FragColor = vec4(s.rgb / s.a, 1.); }`
    const u = () => ({ tIn: { value: null }, uPx: { value: new THREE.Vector2() }, uGain: { value: 1 }, uPacked: { value: 0 } })
    this.first = new Pass('bloom-first', body(true), u()); this.down = new Pass('bloom-down', body(false), u())
    this.up = new Pass('bloom-up', `varying vec2 vUv; uniform sampler2D tIn, tSame; uniform vec2 uPx; uniform float uMix;
      vec3 S(float x, float y) { return texture(tIn, vUv + vec2(x, y) * uPx).rgb; }
      void main(){ vec3 s = (S(-1., 1.) + S(1., 1.) + S(-1., -1.) + S(1., -1.) + 2. * (S(0., 1.) + S(0., -1.) + S(-1., 0.) + S(1., 0.)) + 4. * S(0., 0.)) / 16.; gl_FragColor = vec4(mix(texture(tSame, vUv).rgb, s, uMix), 1.); }`,
      { tIn: { value: null }, tSame: { value: null }, uPx: { value: new THREE.Vector2() }, uMix: { value: 0.6 } })
    this.mean = new Pass('around', `varying vec2 vUv; uniform sampler2D tIn; void main(){ float l = dot(textureLod(tIn, vUv, 0.).rgb, vec3(.2126, .7152, .0722)), w = 1. / (1. + pow(l / .34, 5.)) + 1e-3; gl_FragColor = vec4(log2(max(l, 1e-4)) * w, w, 0., 1.); }`, { tIn: { value: null } })
    this.wide = new Pass('around-wide', `varying vec2 vUv; uniform sampler2D tIn; uniform vec2 uStep; uniform float uLast; void main(){ vec2 s = vec2(0.); float t = 0.; for (int i = -6; i < 7; i++) { float x = float(i), g = exp(-x * x / 14.); s += texture(tIn, vUv + uStep * x * 1.5).rg * g; t += g; } s /= t; gl_FragColor = uLast > .5 ? vec4(s.r / s.g, s.g, 0., 1.) : vec4(s, 0., 1.); }`, { tIn: { value: null }, uStep: { value: new THREE.Vector2() }, uLast: { value: 0 } })
  }
  get texture(): THREE.Texture { return this.ups[0].texture }
  /** Mean brightness around each place, in stops (r), sky and lamps left out. */
  get around(): THREE.Texture { return this.local[0].texture }
  /** The picture an eighth as large: fine enough that dark twigs before snow are still dark. */
  get fine(): THREE.WebGLRenderTarget { return this.levels[Math.min(1, this.n - 1)] }
  /** Small picture for the light meter. */
  get small(): THREE.WebGLRenderTarget { return this.levels[Math.min(4, this.n - 1)] }
  setSize(w: number, h: number): void { for (let i = 0; i < this.n; i++) { const q = i ? 2 : 4; w = Math.max(2, Math.round(w / q)); h = Math.max(2, Math.round(h / q)); this.levels[i].setSize(w, h); this.ups[i]?.setSize(w, h); if (i === 2) for (const t of this.local) t.setSize(w, h) } }
  /** packed: src holds the gathered frames in the form antialias.ts keeps them in. */
  render(src: THREE.WebGLRenderTarget, gain: number, packed = false): void {
    let s: THREE.WebGLRenderTarget = src; this.first.u.uPacked.value = packed ? 1 : 0
    this.levels.forEach((t, i) => { const p = i ? this.down : this.first; p.u.tIn.value = s.texture; p.u.uPx.value.set((i ? 1 : 2) / s.width, (i ? 1 : 2) / s.height); p.u.uGain.value = i ? 1 : gain; p.render(this.r, t); s = t })
    const a = this.local[0], b = this.local[1], W = this.wide.u; this.mean.u.tIn.value = this.levels[2].texture; this.mean.render(this.r, a)
    W.tIn.value = a.texture; W.uStep.value.set(1 / a.width, 0); W.uLast.value = 0; this.wide.render(this.r, b); W.tIn.value = b.texture; W.uStep.value.set(0, 1 / a.height); W.uLast.value = 1; this.wide.render(this.r, a)
    for (let i = this.n - 2; i >= 0; i--) { this.up.u.tIn.value = s.texture; this.up.u.uPx.value.set(1 / s.width, 1 / s.height); this.up.u.tSame.value = this.levels[i].texture; this.up.u.uMix.value = 0.62; this.up.render(this.r, this.ups[i]); s = this.ups[i] }
  }
}
