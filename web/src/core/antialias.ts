// Antialiasing and resolution. The scene is drawn a fraction of a pixel aside every frame, often smaller than the screen, and the frames are gathered
// into one full-size picture: the past is carried to where it is now with the depth buffer, checked against the present, and kept as long as it agrees.
//
//   const { w, h, samples } = aa.setSize(W, H)      size of the scene target
//   aa.begin(camera) ... scene, air, mist ... aa.end(camera)
//   const full = aa.resolve(renderer, { color, depth, camera, exposure })    a render target, linear HDR at W x H
//
// Modes: 'temporal' (default), 'msaa' (4 samples, no history), 'none'. ?aa=msaa to compare.
import * as THREE from 'three'
import { Pass, rt } from './post/fullscreen'
import { MOTION_READ } from './motion'

/** Filter width of the present (how sharp one frame is taken), how fast trust in a sample falls with distance, spread allowed to the past while moving,
 *  how firmly the past is held to it, longest memory in frames while moving, sharpening at rest, sharpening while moving, filter width (in scene pixels) where there is no past. */
const TUNE = [3.5, 0.6, 1.2, 0.85, 7, 0.35, 0.8, 2.2]

export type AAMode = 'temporal' | 'msaa' | 'none'
export interface ResolveInput { color: THREE.WebGLRenderTarget; depth: THREE.Texture; camera: THREE.PerspectiveCamera; exposure?: number; /** How bright a lit thing comes out: light times exposure. */ level?: number; /** Hour or weather are gliding: what lit the picture a moment ago is out of date. */ glide?: boolean }

const halton = (i: number, b: number) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b) } return r }

const COMMON = /* glsl */`
// History lives in a space where a lamp counts for as much as the screen can show of it, so that one bright sample cannot make an edge crawl.
float lum(vec3 c) { return dot(c, vec3(.25, .5, .25)); }
vec3 squash(vec3 c) { return c / (4. + lum(c)); }      // 4: a lamp of 2000 still keeps its brightness in half floats
vec3 unsquash(vec3 c) { return 4. * c / max(1. - lum(c), 5e-4); }
vec3 toY(vec3 c) { return vec3(dot(c, vec3(.25, .5, .25)), .5 * (c.r - c.b), dot(c, vec3(-.25, .5, -.25))); }
vec3 fromY(vec3 y) { return vec3(y.x + y.y - y.z, y.x + y.z, y.x - y.y - y.z); }
`

const RESOLVE = /* glsl */`
precision highp float; precision highp sampler2D;
layout(location = 0) out vec4 oColor; layout(location = 1) out vec4 oDist;
in vec2 vUv;
uniform sampler2D tColor, tDepth, tHist, tDist;
uniform vec4 uIn, uOut;        // size and 1 / size of the scene target and of the picture
uniform vec2 uJit;             // where this frame stands inside the pixel, in scene pixels
uniform vec4 uProj, uDepthK;   // projection without the jitter; depth to distance
uniform mat3 uRot; uniform mat4 uPrev; uniform vec3 uShift;   // view to world, world directions to last frame's clip space, how far the eye moved
uniform float uGlide;          // hour or weather are gliding
uniform float uKeep, uGain;    // longest memory in frames, change of exposure
uniform vec4 uTa, uTb;         // tuned by eye and by measure, see TUNE
${COMMON}
${MOTION_READ}
bool sky(float d) { return uDepthK.z > .5 ? d <= 0. : d >= 1.; }
float dist(float d) { return sky(d) ? 1e5 : uDepthK.y / (d + uDepthK.x); }
vec3 ray(vec2 uv) { return uRot * vec3((uv * 2. - 1. + uProj.zw) / uProj.xy, -1.); }

vec3 catmull(vec2 uv) {
  vec2 p = uv * uOut.xy - .5, c = floor(p), f = p - c; c += .5;
  vec2 w0 = f * (-.5 + f * (1. - .5 * f)), w1 = 1. + f * f * (-2.5 + 1.5 * f), w2 = f * (.5 + f * (2. - 1.5 * f)), w3 = f * f * (-.5 + .5 * f), w12 = w1 + w2, o = w2 / w12;
  vec2 a = (c - 1.) * uOut.zw, b = (c + o) * uOut.zw, d = (c + 2.) * uOut.zw;
  vec4 s = vec4(textureLod(tHist, vec2(b.x, a.y), 0.).rgb, 1.) * (w12.x * w0.y) + vec4(textureLod(tHist, vec2(a.x, b.y), 0.).rgb, 1.) * (w0.x * w12.y) + vec4(textureLod(tHist, b, 0.).rgb, 1.) * (w12.x * w12.y)
    + vec4(textureLod(tHist, vec2(d.x, b.y), 0.).rgb, 1.) * (w3.x * w12.y) + vec4(textureLod(tHist, vec2(b.x, d.y), 0.).rgb, 1.) * (w12.x * w3.y);
  return max(s.rgb / s.a, vec3(0.));
}

// Where a point seen at uv, z metres away, stood in the last picture. zw: its distance then.
vec2 before(vec2 uv, float z, out float zw) { vec3 P = ray(uv) * z; vec4 c = uPrev * vec4(z > 9e4 ? P : P + uShift, z > 9e4 ? 0. : 1.); zw = c.w; return c.w > 0. ? c.xy / c.w * .5 + .5 : vec2(9.); }
bool inside(vec2 u) { return all(greaterThanEqual(u, vec2(0.))) && all(lessThanEqual(u, vec2(1.))); }

void main() {
  vec2 at = vUv * uIn.xy; ivec2 k = ivec2(floor(at + uJit)), top = ivec2(uIn.xy) - 1; float ratio = uOut.x * uIn.z;
  // The present: nine samples around this pixel, the nearer the more they count.
  vec3 m1 = vec3(0.), m2 = vec3(0.), lo = vec3(1e9), hi = vec3(-1e9), sum = vec3(0.), soft = vec3(0.); float ws = 0., wt = 0., conf = 0., go = 0., dn = 1e9, zc = 1e9, best = 1e9, limb = 0.; vec2 un = vUv, uc = vUv;
  for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
    ivec2 q = clamp(k + ivec2(x, y), ivec2(0), top); vec4 c4 = texelFetch(tColor, q, 0); vec3 c = toY(squash(max(c4.rgb, vec3(0.)))); go = max(go, c4.a); float z = dist(texelFetch(tDepth, q, 0).r);
    vec2 d = vec2(q) + .5 - uJit - at; float r = dot(d, d) * ratio * ratio, w = exp(-uTa.x * r) + 1e-4;
    sum += c * w; ws += w; { float g = exp(-uTb.y * r / (ratio * ratio)); soft += c * g; wt += g; } conf = max(conf, exp(-uTa.y * r)); m1 += c; m2 += c * c; lo = min(lo, c); hi = max(hi, c);
    if (z < dn) { dn = z; limb = c4.a; un = (vec2(q) + .5 - uJit) * uIn.zw; }
    if (r < best) { best = r; zc = z; uc = (vec2(q) + .5 - uJit) * uIn.zw; }
  }
  vec3 now = sum / ws; soft /= wt; m1 /= 9.; m2 = sqrt(max(m2 / 9. - m1 * m1, vec3(0.)));
  // Open sky has no edges to gather. While it changes, every pixel takes the smooth present with the same weight: otherwise neighbours show it at different ages, as a fine screen.
  if (uGlide > .5 && dn > 9e4) { now = soft; conf = 1.; }
  // Where was it? The nearest thing around decides, so that an edge moves with what is in front.
  bool mine = motionIn(limb); go = min(go, 1.);      // a person says exactly where each point of the body was
  float zw; vec2 mv = un - before(un, dn, zw), uv = vUv - mv; if (mine) { mv = un - before(un, dn, zw) - motionOf(limb); uv = vUv - mv; } float zt = dn;
  vec3 h = inside(uv) ? catmull(uv) : vec3(0.); if (uGain != 1.) h = squash(unsquash(h) * uGain); h = toY(h);
  // Behind a railing or a branch both things may be right: what is in front, or what is seen past it. Take the one that looks like the present.
  if (!mine && dn < zc * .92 && uKeep > 0.) {
    float z2; vec2 m2v = uc - before(uc, zc, z2), u2 = vUv - m2v;
    if (inside(u2) && length((m2v - mv) * uOut.xy) > .25) { vec3 g = catmull(u2); if (uGain != 1.) g = squash(unsquash(g) * uGain); g = toY(g); if (!inside(uv) || dot(abs(g - now), vec3(1., .7, .7)) * 1.15 < dot(abs(h - now), vec3(1., .7, .7))) { h = g; uv = u2; mv = m2v; zw = z2; zt = zc; } }
  }
  float px = length(mv * uOut.xy), still = 1. - smoothstep(.02, .6, px);
  // What moves by itself (leaves, people) says so, here or in the last few frames: its past is somewhere else.
  float gone = inside(uv) ? textureLod(tDist, uv, 0.).g : 0.; oDist = vec4(min(zc, 6e4), mine ? 2. : max(go, min(gone, 1.) - .2), 0., 1.); go = mine ? .3 : max(go, min(gone, 1.)); still *= 1. - go;
  if (uKeep <= 0. || !inside(uv)) { oColor = vec4(fromY(soft), conf); return; }
  // Was it hidden then? Only if everything around that spot was clearly nearer.
  float far = 0.; vec2 e = uOut.zw * 1.2;
  vec4 f4 = vec4(textureLod(tDist, uv + vec2(e.x, e.y), 0.).r, textureLod(tDist, uv + vec2(-e.x, e.y), 0.).r, textureLod(tDist, uv + vec2(e.x, -e.y), 0.).r, textureLod(tDist, uv - e, 0.).r); float f0 = textureLod(tDist, uv, 0.).r, close = min(min(min(f4.x, f4.y), min(f4.z, f4.w)), f0); far = max(max(max(f4.x, f4.y), max(f4.z, f4.w)), f0);
  float hidden = zt > 9e4 ? step(far, 5e4) : smoothstep(.03, .08, (zw - far) / zw);
  // Sky where a moment ago the edge of something stood: that edge must not stay behind as a line. A thing in front that is still here keeps its memory, since the nearest around decides.
  // While one walks straight on, the sky itself does not move: how far the eye went decides, not how far the sky did. At rest nothing is taken away, or branches would flicker.
  float edge = zt > 9e4 && close < 5e4 ? smoothstep(.002, .01, length(uShift)) : 0.;
  float W = textureLod(tHist, uv, 0.).a;
  // Has the place changed? Compare a patch then with a patch now: a wire that the samples keep missing changes one pixel, a passing person changes the patch.
  vec2 g = uOut.xy * uIn.zw * uOut.zw; vec3 h0 = textureLod(tHist, uv + g * vec2(.75, .25), 0.).rgb, h1 = textureLod(tHist, uv + g * vec2(-.25, .75), 0.).rgb, h2 = textureLod(tHist, uv + g * vec2(-.75, -.25), 0.).rgb, h3 = textureLod(tHist, uv + g * vec2(.25, -.75), 0.).rgb;
  vec3 hm = toY((h0 + h1 + h2 + h3) * .25), df = abs(hm - m1); vec4 hl = vec4(lum(h0), lum(h1), lum(h2), lum(h3));
  float hs = max(max(hl.x, hl.y), max(hl.z, hl.w)) - min(min(hl.x, hl.y), min(hl.z, hl.w)); hs = max(hs, abs(h.x - hm.x));
  float change = smoothstep(.6, 1.7, max(df.x, max(df.y, df.z) * 1.5) / (max(m2.x, .7 * hs) + .02 * m1.x + .0008));
  // The past may not stray further from the present than its own spread allows.
  vec3 s = m2 * mix(uTa.z, 1.6, still) + .0005, a = max(m1 - s, lo - m2 * .25), b = min(m1 + s, hi + m2 * .25), v = h - m1, u = abs(v) / max(mix(m1 - a, b - m1, step(0., v)), 1e-5);
  float over = max(u.x, max(u.y, u.z)); vec3 hc = over > 1. ? m1 + v / over : h;
  bool open_ = uGlide > .5 && dn > 9e4;
  if (!open_) h = mix(h, hc, clamp(mix(mix(uTa.w, 1., go), 0., still) + change + edge, 0., 1.));
  W *= 1. - hidden; W *= mix(1., .3, max(change, edge)); W = min(W, mix(uTb.x, uKeep, still)); if (go > .2) W = min(W, mine ? 9. : 3.5);
  if (open_) W = 5. * (1. - hidden);
  now = mix(soft, now, smoothstep(.5, 4., W));      // little past to lean on: one frame alone is a staircase, so take it wider
  float al = conf / (W + conf); vec3 o = mix(h, now, clamp(al, 0., 1.));
  oColor = vec4(max(fromY(o), vec3(0.)), W + conf);
}`

// What the lens would give: undo a little of the softness that gathering adds. Never overshoots its neighbours.
/** GLSL: the gathered frames under this pixel, a little sharpened, as light. The film pass does it itself; a pass of its own only for what needs the finished picture (lens, stills). */
export const SHARPEN = /* glsl */`
uniform sampler2D tHist, tDist; uniform vec2 uCrisp; uniform float uReach; ${COMMON}
vec3 sharpened() {
  ivec2 p = ivec2(gl_FragCoord.xy), t = textureSize(tHist, 0) - 1;
  // The softness left is as wide as a pixel of the scene, so the neighbours to compare with stand that far away.
  vec4 ew = texelFetch(tHist, p, 0); vec2 one = uReach / vec2(t + 1), at = gl_FragCoord.xy / vec2(t + 1); vec3 e = ew.rgb, b = textureLod(tHist, at + vec2(0., one.y), 0.).rgb, d = textureLod(tHist, at - vec2(one.x, 0.), 0.).rgb, f = textureLod(tHist, at + vec2(one.x, 0.), 0.).rgb, h = textureLod(tHist, at - vec2(0., one.y), 0.).rgb;
  // Few frames gathered here (the walking student, a leaf, what just came out from behind): smooth along the edge instead.
  float few = 1. - smoothstep(3., 7., ew.a);
  // The outline of a person (2 in the second channel) against what is behind: the eye rests on it, so it is always smoothed.
  vec2 z0 = texelFetch(tDist, p, 0).rg;
  if (z0.g > 1.5) { vec4 z4 = vec4(texelFetch(tDist, clamp(p + ivec2(1, 0), ivec2(0), t), 0).r, texelFetch(tDist, clamp(p - ivec2(1, 0), ivec2(0), t), 0).r, texelFetch(tDist, clamp(p + ivec2(0, 1), ivec2(0), t), 0).r, texelFetch(tDist, clamp(p - ivec2(0, 1), ivec2(0), t), 0).r); if (max(max(z4.x, z4.y), max(z4.z, z4.w)) > 1.1 * min(min(z4.x, z4.y), min(z4.z, z4.w))) few = 1.; }
  if (few > 0.) {
    // Leaves are small: with a step as wide as the scene's pixels a crown smeared into strokes at scooter speed. For them one pixel of the picture, as it was.
    vec2 px = (z0.g > .02 && z0.g < 1.5 ? min(uReach, 1.) : uReach) / vec2(t + 1), q = gl_FragCoord.xy / vec2(t + 1); float le = lum(e)     /* a stair step is as tall as a pixel of the scene */, n0 = lum(textureLod(tHist, q + px * vec2(-1., -1.), 0.).rgb), n1 = lum(textureLod(tHist, q + px * vec2(1., -1.), 0.).rgb), n2 = lum(textureLod(tHist, q + px * vec2(-1., 1.), 0.).rgb), n3 = lum(textureLod(tHist, q + px, 0.).rgb);
    float mn = min(le, min(min(n0, n1), min(n2, n3))), mx = max(le, max(max(n0, n1), max(n2, n3)));
    if (mx - mn > .12 * mx) {
      vec2 dir = vec2(n2 + n3 - n0 - n1, n0 + n2 - n1 - n3); dir = clamp(dir / (min(abs(dir.x), abs(dir.y)) + (n0 + n1 + n2 + n3) * .03 + 1e-5), -6., 6.) * px;
      vec3 A = .5 * (textureLod(tHist, q - dir / 6., 0.).rgb + textureLod(tHist, q + dir / 6., 0.).rgb), B = A * .5 + .25 * (textureLod(tHist, q - dir * .5, 0.).rgb + textureLod(tHist, q + dir * .5, 0.).rgb); float lb = lum(B);
      e = mix(e, lb < mn || lb > mx ? A : B, few);
    }
  }
  vec3 lo = min(min(b, d), min(f, h)), hi = max(max(b, d), max(f, h)), l3 = min(lo, e) / (4. * hi + 1e-4), h3 = (1. - max(hi, e)) / (4. * lo - 4. - 1e-4), k = max(-l3, h3);
  float w = max(-.1875, min(max(k.r, max(k.g, k.b)), 0.)) * mix(uCrisp.y, uCrisp.x, smoothstep(10., 18., ew.a)) * (1. - .9 * few);
  // Strong edges are sharp enough by themselves, and near leaves (they say how lively they are in the second channel) would look etched.
  { float a = lum(lo), z = lum(hi); w *= mix(1., .45, smoothstep(.3, .8, (z - a) / (z + a + 1e-4))) * (z0.g > .02 && z0.g < 1.5 ? .6 : 1.); }
  vec3 c = max((w * (b + d + f + h) + e) / (4. * w + 1.), vec3(0.)); float l = lum(c); return unsquash(l > .9995 ? c * (.9995 / l) : c);   /* by brightness, never channel by channel: a warm lamp has red above 1 */
}`

export class Antialias {
  mode: AAMode
  /** Scene pixels per picture pixel along one side, 0.5 to 1. Change it with setScale(). */
  scale = 1
  /** Goes up when the scene target has to be resized: call setSize() again. */
  version = 0
  /** Longest memory in frames when nothing moves. */
  keep = 20
  tune = [...TUNE]
  /** Sharpening at rest and while moving. */
  crisp = { value: new THREE.Vector2() }
  /** How far away the sharpening looks, in pixels of the picture. */
  reach = { value: 1 }
  /** The gathered frames themselves, in their packed form: colour and how many frames, distance and what moves. */
  get gathered(): THREE.WebGLRenderTarget { return this.hist[this.side] }
  w = 4; h = 4
  jitter = new THREE.Vector2()
  private W = 4; private H = 4; private n = 0; private fresh = true; private exposure = 1; private level = 1
  private hist: THREE.WebGLRenderTarget[] = []; private out = rt(4, 4); private side = 0
  private gather: Pass; private sharpen: Pass
  private p = new THREE.Vector4(); private prevVP = new THREE.Matrix4(); private prevPos = new THREE.Vector3(); private rot = new THREE.Quaternion(); private prevRot = new THREE.Quaternion(); private saved = new THREE.Vector4()
  private on = false

  constructor(private reversed: boolean, mode?: AAMode) {
    this.mode = mode ?? ((new URLSearchParams(location.search).get('aa') as AAMode) || 'temporal')
    const sc = new URLSearchParams(location.search).get('aascale'); if (sc) this.scale = +sc
    const g3 = { glslVersion: THREE.GLSL3, vertexShader: 'out vec2 vUv; void main(){ vUv = position.xy * .5 + .5; gl_Position = vec4(position.xy, 0., 1.); }' } as any
    this.gather = new Pass('aa-gather', RESOLVE, {
      tColor: { value: null }, tDepth: { value: null }, tHist: { value: null }, tDist: { value: null }, uIn: { value: new THREE.Vector4() }, uOut: { value: new THREE.Vector4() }, uJit: { value: this.jitter }, uProj: { value: new THREE.Vector4() }, uDepthK: { value: new THREE.Vector4() },
      uRot: { value: new THREE.Matrix3() }, uPrev: { value: new THREE.Matrix4() }, uShift: { value: new THREE.Vector3() }, uKeep: { value: 0 }, uGlide: { value: 0 }, uGain: { value: 1 }, uTa: { value: new THREE.Vector4() }, uTb: { value: new THREE.Vector4() },
    }, g3)
    this.sharpen = new Pass('aa-sharpen', 'precision highp float; in vec2 vUv; out vec4 o;\n' + SHARPEN + '\nvoid main() { o = vec4(sharpened(), 1.); }', { tHist: { value: null }, tDist: { value: null }, uCrisp: this.crisp, uReach: this.reach }, g3)
  }

  get samples(): number { return this.mode === 'msaa' ? 4 : 0 }

  setSize(W: number, H: number): { w: number; h: number; samples: number } {
    this.w = this.mode === 'temporal' ? Math.max(1, Math.round(W * this.scale)) : W; this.h = this.mode === 'temporal' ? Math.max(1, Math.round(H * this.scale)) : H
    if (W !== this.W || H !== this.H || !this.hist.length) {
      this.W = W; this.H = H; for (const t of this.hist) t.dispose(); this.hist = []
      if (this.mode === 'temporal') {
        for (let i = 0; i < 2; i++) { const t = rt(W, H, { count: 2 } as any); const d = t.textures[1]; d.format = THREE.RGFormat; d.type = THREE.HalfFloatType; d.minFilter = d.magFilter = THREE.NearestFilter; this.hist.push(t) }
        this.out.setSize(W, H)
      }
      this.fresh = true
    }
    return { w: this.w, h: this.h, samples: this.samples }
  }

  /** Changes the size of the scene target. The picture keeps its size and its history. */
  setScale(s: number): void { s = Math.min(1, Math.max(0.4, s)); if (Math.abs(s - this.scale) > 1e-3) { this.scale = s; this.version++ } }
  setMode(m: AAMode): void { if (m !== this.mode) { this.mode = m; this.hist.forEach(t => t.dispose()); this.hist = []; this.version++; this.fresh = true } }

  /** Forget the past: after a cut. */
  reset(): void { this.fresh = true }

  begin(camera: THREE.PerspectiveCamera): void {
    if (this.mode !== 'temporal') return
    const e = camera.projectionMatrix.elements, len = Math.max(8, Math.ceil(8 / (this.scale * this.scale))), i = (this.n++ % len) + 1
    this.saved.set(e[8], e[9], 0, 0); this.jitter.set(halton(i, 2) - 0.5, halton(i, 3) - 0.5)
    e[8] -= 2 * this.jitter.x / this.w; e[9] -= 2 * this.jitter.y / this.h
    camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert(); this.on = true
  }

  end(camera: THREE.PerspectiveCamera): void {
    if (!this.on) return
    const e = camera.projectionMatrix.elements; e[8] = this.saved.x; e[9] = this.saved.y; camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert(); this.on = false
  }

  /** The finished picture at full size, linear HDR. In the other modes it is the picture you gave. finish = false: only gather; whoever shows it sharpens with SHARPEN. */
  resolve(r: THREE.WebGLRenderer, i: ResolveInput, finish = true): THREE.WebGLRenderTarget {
    if (this.mode !== 'temporal') return i.color
    this.end(i.camera)
    const u = this.gather.u, c = i.camera, e = c.projectionMatrix.elements, m = c.matrixWorld, pos = new THREE.Vector3().setFromMatrixPosition(m), old = this.hist[this.side], cur = this.hist[this.side ^= 1], ex = i.exposure ?? 1
    this.rot.setFromRotationMatrix(m)
    // A jump is not a movement.
    if (pos.distanceTo(this.prevPos) > 15 || this.rot.angleTo(this.prevRot) > 0.45) this.fresh = true
    u.tColor.value = i.color.texture; u.tDepth.value = i.depth; u.tHist.value = old.textures[0]; u.tDist.value = old.textures[1]
    const w = i.color.width, h = i.color.height
    u.uIn.value.set(w, h, 1 / w, 1 / h); u.uOut.value.set(this.W, this.H, 1 / this.W, 1 / this.H); u.uProj.value.set(e[0], e[5], e[8], e[9])
    if (this.reversed) u.uDepthK.value.set(e[10], e[14], 1, c.far); else u.uDepthK.value.set((e[10] - 1) * 0.5, e[14] * 0.5, 0, c.far)
    u.uRot.value.setFromMatrix4(m); u.uShift.value.copy(pos).sub(this.prevPos); u.uPrev.value.copy(this.prevVP); 
    // The exposure follows the light: when it doubles, the light has halved, and the picture stays as it was. So the memory is not multiplied by the change of exposure (it turned dusk white), only by what the picture really gains.
    // While the light is on the move old frames are worth less: a tenth of a stop a frame leaves an eighth of the memory.
    const lv = i.level ?? 1, turn = Math.abs(Math.log2(ex / this.exposure))
    u.uGlide.value = i.glide ? 1 : 0; u.uKeep.value = this.fresh ? 0 : Math.min(i.glide ? 6 : 1e3, Math.max(3, this.keep / (1 + 70 * turn)))      // clouds that roll in at night change the sky and not the exposure: with a long memory single pixels lagged behind as dark dots
   ; u.uGain.value = this.fresh ? 1 : lv / this.level
    const t = this.tune; u.uTa.value.set(t[0], t[1], t[2], t[3]); u.uTb.value.set(t[4], t[7], 0, 0)
    this.gather.render(r, cur)
    this.sharpen.u.tHist.value = cur.textures[0]; this.sharpen.u.tDist.value = cur.textures[1]; { const k = Math.min(1, (1 - this.scale) * 2.2); this.reach.value = Math.max(1, Math.min(2, (this.tune[8] ?? .85) / this.scale)); this.crisp.value.set(this.tune[5] + 0.4 * k, this.tune[6]) }     // the smaller the scene, the more softness there is to undo. Only at rest: while moving it made leaves sizzle
    if (finish) this.sharpen.render(r, this.out)
    // Last frame's view without its position: distances are taken from the eye, which keeps them exact 2 km from the origin.
    const v = c.matrixWorldInverse.clone(); v.elements[12] = v.elements[13] = v.elements[14] = 0; this.prevVP.multiplyMatrices(c.projectionMatrix, v)
    this.prevPos.copy(pos); this.prevRot.copy(this.rot); this.exposure = ex; this.level = i.level ?? 1; this.fresh = false
    return this.out
  }

  dispose(): void { this.hist.forEach(t => t.dispose()); this.out.dispose() }
}
