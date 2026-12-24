// Depth of field, for stills and the lens panel: blur the size a real lens would give on a 36 mm wide picture.
// Gathered at half size over a golden spiral; a sample counts only as far as its own blur reaches, so sharp things keep their edges.
import * as THREE from 'three'
import { CamUniforms, DEPTH_GLSL, Pass, rt } from './fullscreen'
import type { Lens } from '../pipeline'

export class LensBlur {
  private half = rt(4, 4); private blurred = rt(4, 4); private out = rt(4, 4)
  private pre: Pass; private gather: Pass; private join: Pass
  constructor(private r: THREE.WebGLRenderer, cam: CamUniforms, depth: THREE.Texture) {
    // Signed blur in pixels of the full picture: behind the focus positive, in front negative.
    const coc = `uniform vec3 uLens; float coc(float z) { return clamp(uLens.x * (1. - uLens.y / max(z, .05)), -uLens.z, uLens.z); }`
    const u = () => ({ tIn: { value: null }, tDepth: { value: depth }, uLens: { value: new THREE.Vector3() }, ...cam.u })
    this.pre = new Pass('lens-pre', `${DEPTH_GLSL} ${coc} varying vec2 vUv; uniform sampler2D tIn; uniform highp sampler2D tDepth; void main(){ ivec2 p = ivec2(gl_FragCoord.xy) * 2, S = textureSize(tDepth, 0) - 1; vec4 s = vec4(0.); float c = 1e9;
      for (int i = 0; i < 4; i++) { ivec2 q = min(p + ivec2(i & 1, i >> 1), S); vec3 v = min(texelFetch(tIn, q, 0).rgb, vec3(400.)); float w = 1. / (1. + max(v.r, max(v.g, v.b)) * .15); s += vec4(v, 1.) * w; float k = coc(viewDist(texelFetch(tDepth, q, 0).r)); if (abs(k) < abs(c)) c = k; } gl_FragColor = vec4(s.rgb / s.a, c); }`, u())
    this.gather = new Pass('lens-gather', `varying vec2 vUv; uniform sampler2D tIn; uniform vec3 uLens; void main(){ vec2 px = 1. / vec2(textureSize(tIn, 0)); vec4 m = textureLod(tIn, vUv, 0.); vec3 s = m.rgb; float w = 1., R = uLens.z * .5, me = abs(m.a) * .5, near = 0.;
      float rot = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) * 6.2831853; const int N = 96;
      for (int i = 0; i < N; i++) { float r = sqrt((float(i) + .5) / float(N)) * R, a = float(i) * 2.399963 + rot; vec4 q = textureLod(tIn, vUv + vec2(cos(a), sin(a)) * r * px, 0.); float c = abs(q.a) * .5; if (q.a > m.a + 1.) c = min(c, me * 1.5); float k = smoothstep(r - 1., r + 1., c); s += mix(s / w, q.rgb, k); w += 1.; if (q.a < -1.) near += k; }
      gl_FragColor = vec4(s / w, clamp(near / float(N) * 3., 0., 1.)); }`, { tIn: { value: null }, uLens: { value: new THREE.Vector3() } })
    this.join = new Pass('lens-join', `${DEPTH_GLSL} ${coc} varying vec2 vUv; uniform sampler2D tIn, tBlur; uniform highp sampler2D tDepth; void main(){ vec3 c = texture2D(tIn, vUv).rgb; vec4 b = texture2D(tBlur, vUv); float k = abs(coc(viewDist(texture2D(tDepth, vUv).r))); gl_FragColor = vec4(mix(c, b.rgb, max(smoothstep(.6, 2.4, k), b.a)), 1.); }`, { ...u(), tBlur: { value: this.blurred.texture } })
  }
  setSize(w: number, h: number): void { this.half.setSize(w >> 1, h >> 1); this.blurred.setSize(w >> 1, h >> 1); this.out.setSize(w, h) }
  render(src: THREE.WebGLRenderTarget, l: Lens): THREE.WebGLRenderTarget {
    const f = l.focalLength, focus = Math.max(l.focus, 0.2), mm = f * f / Math.max(l.aperture, 0.7) / (focus * 1000 - f), px = mm / 36 * src.width
    for (const p of [this.pre, this.gather, this.join]) p.u.uLens.value.set(px, focus, Math.min(src.width * 0.022, 64))
    this.pre.u.tIn.value = src.texture; this.pre.render(this.r, this.half); this.gather.u.tIn.value = this.half.texture; this.gather.render(this.r, this.blurred); this.join.u.tIn.value = src.texture; this.join.render(this.r, this.out); return this.out
  }
}
