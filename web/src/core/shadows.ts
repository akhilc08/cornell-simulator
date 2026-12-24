// Shadows of the sun and the moon, from a step at your feet to the whole campus.
//
// How it works. A handful of square depth maps ("levels") lie around the camera like the rings of a target, each about three times as wide as the one
// inside it; the last one covers the whole campus and stays put. Near levels are drawn every frame because leaves and people move. Far levels are kept and
// drawn again only when the light has moved, the camera has left their middle, or new things have streamed in, one or two a frame at most.
//
// Why it does not swim. A level moves in whole texels around an anchor that stays near the camera, so its texel grid never slides over the ground and turns
// about the visitor, not about some far origin, when the sun moves.
//
// Why it looks right. The sun is a disc half a degree wide, so an edge gets 9 mm softer for every metre between the thing and its shadow. The shader looks up how
// far away the nearest thing towards the sun is (a small map of blocker distances, drawn from each level) and averages the depth map over a disc of just that
// size. When the disc grows wide it moves to the next coarser level, so the number of samples stays the same and there is no noise to speak of.
import * as THREE from 'three'
import type { Globals } from './types'

/** Objects on this layer alone are drawn into the shadow maps and never into the picture: `mesh.layers.set(SHADOW_ONLY_LAYER)`. */
export const SHADOW_ONLY_LAYER = 29
const MAX = 6

export const FA_SHADOW_GLSL = /* glsl */`
#ifndef FA_SHADOW_GLSL
#define FA_SHADOW_GLSL
precision highp sampler2DArray; precision highp sampler2DArrayShadow;
uniform sampler2DArrayShadow faShMap; uniform sampler2DArray faShBlk;
uniform vec4 faShX[${MAX}], faShY[${MAX}], faShZ[${MAX}]; // world to map x, map y (0..1) and metres away from the light
uniform vec4 faShP[${MAX}];  // metres per texel, depth scale, depth offset, usable half width of the map
uniform vec4 faShC;          // levels in use, map size, block map size, taps
uniform vec4 faShS;          // width of the light as seen from here (tangent), number of the picture 0..63, block size in texels, -
uniform vec3 faKeyDir, faKeyE; // the light that casts shadows now: sun by day, moon by night
float faIGN(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
vec3 faShUv(int i, vec3 P) { vec4 p = vec4(P, 1.); return vec3(dot(faShX[i], p), dot(faShY[i], p), dot(faShZ[i], p)); }
// Below 0 inside the level, above 0 outside it, sideways or past its far end.
float faShIn(int i, vec3 q) { vec2 e = abs(q.xy - .5); return q.z * abs(faShP[i].y) > 1. ? 1. : max(e.x, e.y) - faShP[i].w; }
float faShRef(int i, float z) { return z * faShP[i].y + faShP[i].z; }

// Smooth 4 x 4 texel filter from four lookups (cubic B-spline): hides the staircase of the depth map without any noise. slope: see below, per map unit.
float faShCubic(int i, vec3 q, vec2 slope) {
  float S = faShC.y; vec2 p = q.xy * S - .5, f = fract(p), g = 1. - f; p -= f;
  vec2 w0 = g * g * g / 6., w1 = (4. - 6. * f * f + 3. * f * f * f) / 6., w3 = f * f * f / 6., w2 = 1. - w0 - w1 - w3, a = w0 + w1, b = w2 + w3;
  vec2 lo = (p - .5 + w1 / a) / S, hi = (p + 1.5 + w3 / b) / S; vec4 x = vec4(lo.x, hi.x, lo.x, hi.x), y = vec4(lo.y, lo.y, hi.y, hi.y);
  vec4 z = (q.z + (x - q.x) * slope.x + (y - q.y) * slope.y) * faShP[i].y + faShP[i].z; float l = float(i);
  return a.y * (a.x * texture(faShMap, vec4(x.x, y.x, l, z.x)) + b.x * texture(faShMap, vec4(x.y, y.y, l, z.y))) + b.y * (a.x * texture(faShMap, vec4(x.z, y.z, l, z.z)) + b.x * texture(faShMap, vec4(x.w, y.w, l, z.w)));
}
// The point to test from. Lifted off the surface by about a texel: that hides the grain of the depth map, and unlike a shift towards the light
// it does not let light in where two surfaces meet.
vec3 faShLift(int i, vec3 P, vec3 N, float NL) { return P + N * faShP[i].x * (.12 + 1.05 * sqrt(max(1. - NL * NL, 0.))); }

float faShFrom(int a, int n, vec3 P, vec3 N, float NL) {
  // The surface as a plane in map space: how much further from the light it is per metre to the right and up.
  vec3 R = normalize(faShX[a].xyz), U = normalize(faShY[a].xyz), q;
  vec2 slope = vec2(dot(N, R), dot(N, U)) / max(NL, .1); float steep = length(slope); slope *= min(1., 6. / max(steep, 1e-3)); steep = min(steep, 6.);
  vec2 acc = vec2(0.); float full[3]; full[0] = 1.; full[1] = 1.; full[2] = 1.;
  float reach = 0., any = 0.;
  for (int k = 0; k < 3; k++) {
    int i = a + k; if (i >= n) break;
    float t = faShP[i].x, bm = t * faShS.z, own = t * (.3 + 1.4 * steep);
    q = faShUv(i, faShLift(i, P, N, NL));
    vec2 p = q.xy * faShC.z, c = floor(p), f = p - c - .5; ivec2 ic = ivec2(c), top = ivec2(int(faShC.z) - 1);
    vec3 wx = vec3(.5 * (.5 - f.x) * (.5 - f.x), .75 - f.x * f.x, .5 * (.5 + f.x) * (.5 + f.x)), wy = vec3(.5 * (.5 - f.y) * (.5 - f.y), .75 - f.y * f.y, .5 * (.5 + f.y) * (.5 + f.y));
    float covered = 1.;
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
      vec2 b = texelFetch(faShBlk, ivec3(clamp(ic + ivec2(x, y), ivec2(0), top), i), 0).rg;
      vec2 o = (vec2(x, y) - f) * bm; float zr = q.z + dot(o, slope), d = zr - b.x, r = length(o);
      // A blocker counts if the light, seen from here, is wide enough to reach round to it.
      float cone = .5 * faShS.x * d + 1.2 * t, h = 1. - smoothstep(cone, cone + bm, r);
      if (k > 0) h *= smoothstep(.35 * reach, .7 * reach, d); else any = max(any, step(.05 * t, d) * step(r, 2.2 * bm));
      h *= smoothstep(own * .5, own * 1.3, d) * wx[x + 1] * wy[y + 1]; if (b.x < .01 / abs(faShP[i].y)) h *= .02; acc += vec2(h * d, h);
      covered = min(covered, step(own * 1.3, zr - b.y));
    }
    full[k] = covered; reach = 10. * t / faShS.x;
  }
  #ifndef XT1
  if (acc.y < 1e-6 && any < .5) return 1.;
  #endif
  // No threshold worth mentioning: where the weights ran out below one, the softness fell to nothing in a single step and drew a thin bright line round every patch of light.
  float w = acc.y < 1e-6 ? 0. : faShS.x * acc.x / acc.y; int l = 0;
  for (int k = 0; k < 2; k++) { int j = a + l + 1; if (j < n && w > 10. * faShP[a + l].x) { if (faShIn(j, faShUv(j, P)) < 0.) l++; } }
  #ifdef FA_SHOW
    faDbgL = l; faDbgW = w;
  #endif
  #ifndef XT2
  if (full[l] > .5) return 0.;
  #endif
  int i = a + l; float t = faShP[i].x, rad = .5 * w, m = t * faShC.y; q = faShUv(i, faShLift(i, P, N, NL)); q.z -= .25 * t; slope *= m;
  #ifdef XT3
  return faShCubic(i, q, slope);
  #endif
  // A tree high above softens the light and so asks for a coarser map; that one is some pictures old and does not know the visitor. What stands close above the ground therefore always counts
  // from the finest map: covered as seen from here, but not from a little further up. (Before, his shadow had bright holes next to the shadows of trees.)
  float near = 1.;
  if (l > 0 && a == 0) { float t0 = faShP[0].x; vec3 q0 = faShUv(0, faShLift(0, P, N, NL)), up0 = q0; q0.z -= .25 * t0; up0.z -= min(10. * t0 / faShS.x, 2.2 / max(faKeyDir.y, .15)) /* what reaches up to 2.2 m above this point: a person, not the leaves of a tree */; vec2 s0 = slope / m * (t0 * faShC.y); near = 1. - clamp(faShCubic(0, up0, s0) - faShCubic(0, q0, s0), 0., 1.); }
  if (rad < 1.25 * t) return min(faShCubic(i, q, slope), near);
  int taps = int(faShC.w);
  float s = 0.; vec2 v = vec2(.7986, .6018);
  // A few lookups on a wide disc copy every gap between leaves as often as there are lookups: a grid of dots under each tree. Turned a little for every pixel and picture, the gathering of pictures fills the disc. By chance, not by a pattern: with interleaved noise a fine weave showed while walking.
  // Only in fragment shaders (core/shade.ts defines FA_PIXEL); spray and creek use this file in the vertex stage.
  #ifdef FA_PIXEL
  { uvec2 h = uvec2(ivec2(FA_PIXEL)) * uvec2(1597334677u, 3812015801u); uint n = (h.x ^ h.y) * 1597334677u; float c = fract(float(n >> 8) / 16777216. + .618034 * faShS.y), g = 6.2832 * c; v = vec2(cos(g), sin(g));
    // Half as many further away, where the edges are small. From 11 to 17 m by chance, pixel by pixel, so that no line shows.
    if (fract(c * 7.31) < smoothstep(11., 17., distance(P, cameraPosition))) taps = max(8, taps / 2); }
  #endif
  mat2 G = mat2(-.7373688, .6754903, -.6754903, -.7373688);
  for (int j = 0; j < taps; j++) { vec2 o = v * rad / m * sqrt((float(j) + .5) / float(taps)); v = G * v; s += texture(faShMap, vec4(q.xy + o, float(i), faShRef(i, q.z + dot(o, slope)))); }
  return min(s / float(taps), near);
}

/** 0 in shadow .. 1 in full light. P world position, N the normal of the surface itself (not of a normal map). */
float faSunShadow(vec3 P, vec3 N) {
  int n = int(faShC.x), a = n; float e = 1.;
  for (int i = 0; i < n; i++) { e = faShIn(i, faShUv(i, P)); if (e < 0.) { a = i; break; } }
  #ifdef FA_SHOW
    faDbgA = a; faDbgL = 0; faDbgW = 0.;
  #endif
  if (a == n) return 1.;
  float NL = dot(N, faKeyDir); if (NL <= 0.) return 0.;
  float s = faShFrom(a, n, P, N, NL), fade = smoothstep(-.03, 0., e);
  // The outer rim of a level melts into the next one.
  if (fade > 0.) s = mix(s, a + 1 < n ? faShFrom(a + 1, n, P, N, NL) : 1., fade);
  return s;
}

/** For leaves and grass, which have no surface to speak of: four lookups, tested from a little nearer to the light. */
float faSunShadowLeaf(vec3 P) {
  int n = int(faShC.x);
  for (int i = 0; i < n; i++) {
    vec3 q = faShUv(i, P); float e = faShIn(i, q); if (e >= 0.) continue;
    q.z -= 1.2 * faShP[i].x + .015; float s = faShCubic(i, q, vec2(0.)), fade = smoothstep(-.03, 0., e);
    if (fade > 0. && i + 1 < n) { q = faShUv(i + 1, P); q.z -= 1.2 * faShP[i + 1].x + .015; s = mix(s, faShCubic(i + 1, q, vec2(0.)), fade); }
    return s;
  }
  return 1.;
}

/** One lookup: for vertex shaders, particles, far things. */
float faSunShadowFast(vec3 P) {
  int n = int(faShC.x);
  for (int i = 0; i < n; i++) { vec3 q = faShUv(i, P); if (faShIn(i, q) < 0.) return texture(faShMap, vec4(q.xy, float(i), faShRef(i, q.z - 2. * faShP[i].x - .03))); }
  return 1.;
}
#endif
`

/** `mesh.userData.shadow = { own: true }`: moves with the visitor, so it belongs into the innermost map alone. That one is new in every picture; the others are kept for a while and would show it where it was. */
const OWN = 20

export interface ShadowSettings { levels: number; size: number; taps: number }

interface Level {
  i: number; r: number; texel: number; anchor: THREE.Vector3; dir: THREE.Vector3; right: THREE.Vector3; up: THREE.Vector3
  toward: number; range: number; drawn: number; age: number; content: number; camera: THREE.OrthographicCamera; light: any; target: THREE.WebGLRenderTarget; fb: WebGLFramebuffer | null
}

const UP = new THREE.Vector3(0, 1, 0), ONE = new THREE.Vector2(1, 1), FULL = new THREE.Vector4(0, 0, 1, 1)
const lum = (c: THREE.Color) => c.r * 0.2126 + c.g * 0.7152 + c.b * 0.0722

const YES = { intersectsObject: () => true, intersectsSphere: () => true, intersectsSprite: () => false, intersectsBox: () => true, containsPoint: () => true }
const NONE: THREE.Object3D[] = []
/** Frees the vertex array of a stand-in geometry, but not the buffers it shares with the real one. */
const release = (g: THREE.BufferGeometry) => { g.index = null; g.attributes = {} as any; g.dispose() }

/** The copies of one InstancedMesh that matter to one level, packed together. Parts of a tree share their instance buffers, so they share this too. */
interface Pack { n: number; frame: number; cap: number; attrs: Map<string, THREE.InstancedBufferAttribute>; matrix: THREE.InstancedBufferAttribute }
interface Proxy { mesh: THREE.InstancedMesh; geometry: THREE.BufferGeometry; pack: Pack; range: string }

export class SunShadows {
  settings: ShadowSettings = { levels: 6, size: 4096, taps: 16 }
  /** Shared by reference with every material. */
  uniforms: Record<string, THREE.IUniform>
  /** Which light casts now. */
  key: 'sun' | 'moon' = 'sun'
  /** Middle and half width of the outermost level: the campus. */
  campus = { centre: new THREE.Vector3(250, 235, 0), r: 2450 }
  /** How many times longer a map is kept than on a fast machine (core/quality.ts). */
  pace = 1
  stats = { drawn: [] as number[], casters: 0, objects: 0 }
  private levels: Level[] = []
  private depth: WebGLTexture | null = null
  private depthTex = new THREE.ExternalTexture(null)
  private blk: THREE.WebGLArrayRenderTarget
  private reduce: THREE.ShaderMaterial
  private quad: THREE.Mesh; private quadScene = new THREE.Scene(); private quadCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1)
  private dummy = new THREE.Scene(); private tiny = new THREE.WebGLRenderTarget(1, 1, { depthBuffer: false })
  private queue: Level[] = []
  private lists: THREE.Object3D[][] = []
  private packs = new WeakMap<object, Pack[]>(); private proxies = new WeakMap<object, Proxy[]>()
  private sphere = new THREE.Sphere(); private v = new THREE.Vector3(); private identity = new THREE.Matrix4()
  private reversed: boolean
  private clampExt: any
  private frame = 0; private keys: number[] = []; private near = -99; private force = true
  private gl: WebGL2RenderingContext
  private keyDir = new THREE.Vector3(0, 1, 0)

  constructor(private r: THREE.WebGLRenderer, private g: Globals) {
    this.gl = r.getContext() as WebGL2RenderingContext; this.reversed = r.capabilities.reversedDepthBuffer === true
    this.clampExt = this.gl.getExtension('EXT_depth_clamp')
    const vec = () => Array.from({ length: MAX }, () => new THREE.Vector4())
    this.uniforms = {
      faShMap: { value: this.depthTex }, faShBlk: { value: null }, faShX: { value: vec() }, faShY: { value: vec() }, faShZ: { value: vec() }, faShP: { value: vec() },
      faShC: { value: new THREE.Vector4(0, 2048, 512, 16) }, faShS: { value: new THREE.Vector4(0.0093, 0, 4, 1) }, faKeyDir: { value: new THREE.Vector3(0, 1, 0) }, faKeyE: { value: new THREE.Color(0, 0, 0) },
    }
    this.reduce = new THREE.ShaderMaterial({
      name: 'shadow-blockers', glslVersion: THREE.GLSL3, depthTest: false, depthWrite: false, uniforms: { tDepth: { value: this.depthTex }, uLayer: { value: 0 }, uK: { value: 4 }, uZ: { value: new THREE.Vector2() } },
      vertexShader: 'void main(){ gl_Position = vec4(position.xy, 0., 1.); }',
      // Per block: distance of the thing nearest to the light, and the furthest distance (is the whole block covered?).
      fragmentShader: /* glsl */`precision highp sampler2DArray; uniform sampler2DArray tDepth; uniform int uLayer, uK; uniform vec2 uZ; out vec4 o;
        void main(){ ivec2 b = ivec2(gl_FragCoord.xy) * uK; float lo = 1e9, hi = -1e9;
          for (int y = 0; y < uK; y++) for (int x = 0; x < uK; x++) { float d = texelFetch(tDepth, ivec3(b + ivec2(x, y), uLayer), 0).r * uZ.x + uZ.y; lo = min(lo, d); hi = max(hi, d); }
          o = vec4(lo, hi, 0., 1.); }`,
    })
    const tri = new THREE.BufferGeometry(); tri.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3))
    this.quad = new THREE.Mesh(tri, this.reduce); this.quad.frustumCulled = false; this.quadScene.add(this.quad)
    // three.js draws the depth maps (it knows about instances, skins, alpha tests and custom depth materials); what is drawn, where and when is decided here.
    const map = r.shadowMap as any, stock = map.render as Function
    map.enabled = true; map.autoUpdate = true
    map.render = (_l: any, scene: any, camera: any) => {
      if (scene === this.dummy) this.queue.forEach((l, i) => stock.call(map, [l.light], { visible: true, layers: { test: () => false }, children: this.lists[i] }, camera))
    }
  }
  /** The maps are made when they are first needed: at the start three settings follow one another, and each time the page waited for the card, 0.36 s in all. */
  private due = true
  private made(): void { if (this.due) { this.due = false; this.build() } }

  configure(s: Partial<ShadowSettings>): void {
    const o = this.settings, n = { ...o, ...s }
    this.uniforms.faShC.value.w = n.taps; this.settings = n
    if (n.levels !== o.levels || n.size !== o.size) this.due = true
  }

  /** One of the maps: shaders are built for the kind of target they draw into. */
  get sample(): THREE.WebGLRenderTarget { this.made(); return this.levels[0].target }
  /** Draw everything again on the next frame: after a jump, or when the world has changed in a way that cannot be seen from outside. */
  invalidate(): void { this.force = true }

  private build(): void {
    const gl = this.gl, st = this.r.state as any, { size: S, levels: N } = this.settings
    for (const l of this.levels) { if (l.fb) gl.deleteFramebuffer(l.fb); l.target.dispose() }
    if (this.depth) gl.deleteTexture(this.depth); this.blk?.dispose()
    const t = this.depth = gl.createTexture()!
    st.activeTexture(gl.TEXTURE0); st.bindTexture(gl.TEXTURE_2D_ARRAY, t)
    gl.texStorage3D(gl.TEXTURE_2D_ARRAY, 1, this.clampExt ? gl.DEPTH_COMPONENT16 : gl.DEPTH_COMPONENT32F, S, S, N)
    gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE)
    gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_COMPARE_FUNC, this.reversed ? gl.GEQUAL : gl.LEQUAL)
    this.compare(true)
    this.depthTex.sourceTexture = t; this.depthTex.name = 'sun-shadows'
    const K = Math.max(4, S / 512), B = S / K
    this.blk = new THREE.WebGLArrayRenderTarget(B, B, N, { format: THREE.RGFormat, type: THREE.FloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: false, generateMipmaps: false } as any)
    this.uniforms.faShBlk.value = this.blk.texture; this.uniforms.faShC.value.set(N, S, B, this.settings.taps); this.uniforms.faShS.value.z = K; this.reduce.uniforms.uK.value = K
    this.levels = Array.from({ length: N }, (_, i) => {
      const target = new THREE.WebGLRenderTarget(S, S), fb = gl.createFramebuffer()!
      st.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTextureLayer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, t, 0, i); gl.drawBuffers([gl.NONE]); gl.readBuffer(gl.NONE)
      const s = gl.checkFramebufferStatus(gl.FRAMEBUFFER); if (s !== gl.FRAMEBUFFER_COMPLETE) console.error('[shadows] framebuffer', s.toString(16))
      st.bindFramebuffer(gl.FRAMEBUFFER, null); (this.r as any).setRenderTargetFramebuffer(target, fb)
      const camera = new THREE.OrthographicCamera(); camera.layers.enable(SHADOW_ONLY_LAYER); camera.matrixAutoUpdate = false; camera.matrixWorldAutoUpdate = false; (camera as any)._reversedDepth = this.reversed
      const l: Level = { i, r: 0, texel: 1, anchor: new THREE.Vector3(), dir: new THREE.Vector3(), right: new THREE.Vector3(), up: new THREE.Vector3(), toward: 0, range: 1, drawn: -1, age: 1e9, content: -1, camera, target, fb, light: null }
      // The least that three.js' shadow renderer asks of a light.
      l.light = { name: 'level' + i, isPointLight: false, shadow: { autoUpdate: true, needsUpdate: true, mapSize: new THREE.Vector2(S, S), map: target, camera, getFrameExtents: () => ONE, getViewportCount: () => 1, getViewport: () => FULL, getCamera: () => camera, getFrustum: () => YES, updateMatrices() {} } }
      return l
    })
    this.r.setRenderTarget(null); this.force = true; this.near = -99
  }

  private compare(on: boolean): void {
    const gl = this.gl, T = gl.TEXTURE_2D_ARRAY, st = this.r.state as any
    st.activeTexture(gl.TEXTURE0); st.bindTexture(T, this.depth)
    gl.texParameteri(T, gl.TEXTURE_COMPARE_MODE, on ? gl.COMPARE_REF_TO_TEXTURE : gl.NONE)
    gl.texParameteri(T, gl.TEXTURE_MIN_FILTER, on ? gl.LINEAR : gl.NEAREST); gl.texParameteri(T, gl.TEXTURE_MAG_FILTER, on ? gl.LINEAR : gl.NEAREST)
  }

  /** Sun or moon, whichever is worth casting shadows. */
  private pickKey(): THREE.Vector3 {
    const g = this.g as any, s = lum(g.uSunE.value), m = g.uMoonE ? lum(g.uMoonE.value) : 0, was = this.key
    this.key = g.uSunDir.value.y > -0.02 && s > m * (was === 'sun' ? 0.5 : 2) ? 'sun' : m > 0 ? 'moon' : 'sun'
    if (this.key !== was) this.force = true
    const d = this.key === 'sun' ? g.uSunDir.value : g.uMoonDir.value
    this.uniforms.faKeyDir.value.copy(d); this.uniforms.faKeyE.value.copy(this.key === 'sun' ? g.uSunE.value : g.uMoonE.value)
    // Shadow maps cannot look along the ground or up from below it.
    this.keyDir.copy(d); if (this.keyDir.y < 0.02) { this.keyDir.y = 0.02; this.keyDir.normalize() }
    return this.keyDir
  }

  /** Once a frame, before the picture is drawn. `above` = height of the camera over the ground. */
  update(scene: THREE.Scene, camera: THREE.PerspectiveCamera, above: number, dt: number): void {
    const L = this.pickKey(), N = this.levels.length; ++this.frame; this.uniforms.faShS.value.y = this.frame % 64
    this.made(); this.stats.drawn = []
    if (lum(this.uniforms.faKeyE.value) <= 0 && !this.force) return
    // The innermost level grows with height above ground: from 400 m up nothing near the camera can be in shadow.
    const want = Math.max(0, Math.log2(Math.max(above, 1) / 8) * 2); if (Math.abs(want - this.near) > 0.75) this.near = Math.round(want)
    const r0 = Math.min(8 * Math.pow(2, this.near / 2), this.campus.r * 0.4), ratio = Math.pow(this.campus.r / r0, 1 / (N - 1))
    const fwd = camera.getWorldDirection(new THREE.Vector3()), target = new THREE.Vector3(), d = new THREE.Vector3()
    const due: { l: Level; p: number }[] = [], now: Level[] = []
    for (const l of this.levels) {
      l.age += dt
      const last = l.i === N - 1, r = last ? this.campus.r : r0 * Math.pow(ratio, l.i)
      if (last) target.copy(this.campus.centre); else target.copy(camera.position).addScaledVector(fwd, r * 0.35)
      const fresh = l.r !== r || l.drawn < 0, every = r < OWN && (this.pace <= 1 || l.i === 0)     // the innermost holds the visitor: one picture old, and the shadow of a scooter at 30 km/h trails 15 cm behind its wheels
      if (this.force || every || fresh) { this.place(l, L, r, target, fresh || last); now.push(l); continue }
      const err = Math.acos(Math.min(1, l.dir.dot(L))), tol = 0.0003 * Math.min(4, 1 + l.i * 0.5)
      const off = last ? 0 : Math.max(Math.abs(d.copy(target).sub(l.anchor).dot(l.right)), Math.abs(d.dot(l.up))) / r
      const rest = [0.03, 0.03, 0.064, 0.5, 4, 15][Math.min(5, l.i + (6 - N))] * (l.i === 1 ? Math.max(1, this.pace) * 1.5 : l.i ? this.pace : 1)
      const p = Math.max(err / tol, off / 0.12, l.content !== (this.keys[l.i] ?? 0) ? Math.min(2, l.age / 0.4) : 0, l.age / Math.max(rest, 0.03) * 0.99)
      if (p >= 0.98) due.push({ l, p })
    }
    // Late ones first, two a frame at most.
    due.sort((a, b) => b.p - a.p)
    for (const { l } of due.slice(0, 2)) {
      const last = l.i === N - 1; if (last) target.copy(this.campus.centre); else target.copy(camera.position).addScaledVector(fwd, l.r * 0.35)
      this.place(l, L, l.r, target, last); now.push(l)
    }
    if (now.length) this.draw(scene, now)
    this.force = false
  }

  /** Puts a level around `target`, in whole texels from where it was. */
  private place(l: Level, L: THREE.Vector3, r: number, target: THREE.Vector3, fresh: boolean): void {
    const S = this.settings.size; l.r = r; l.texel = 2 * r / S
    l.dir.copy(L); l.right.crossVectors(UP, L).normalize(); l.up.crossVectors(L, l.right)
    if (fresh) l.anchor.copy(target)
    else { const d = target.clone().sub(l.anchor), t = l.texel; l.anchor.addScaledVector(l.right, Math.round(d.dot(l.right) / t) * t).addScaledVector(l.up, Math.round(d.dot(l.up) / t) * t).addScaledVector(L, d.dot(L)) }
    // Far enough towards the light to catch everything 110 m tall that can throw a shadow in here.
    const all = Math.min(3200, 110 / Math.max(L.y, 0.03)); l.toward = r * 1.1 + (this.clampExt ? Math.min(all, 60 * r / 8) : all); l.range = l.toward + r * 1.25
    const c = l.camera, p = l.anchor.clone().addScaledVector(L, l.toward)
    c.left = c.bottom = -r; c.right = c.top = r; c.near = 0; c.far = l.range; c.updateProjectionMatrix()
    c.matrixWorld.makeBasis(l.right, l.up, L).setPosition(p); c.matrixWorldInverse.copy(c.matrixWorld).invert()
    const u = this.uniforms, k = 1 / (2 * r)
    u.faShX.value[l.i].set(l.right.x * k, l.right.y * k, l.right.z * k, 0.5 - l.anchor.dot(l.right) * k)
    u.faShY.value[l.i].set(l.up.x * k, l.up.y * k, l.up.z * k, 0.5 - l.anchor.dot(l.up) * k)
    u.faShZ.value[l.i].set(-L.x, -L.y, -L.z, p.dot(L))
    u.faShP.value[l.i].set(l.texel, this.reversed ? -1 / l.range : 1 / l.range, this.reversed ? 1 : 0, 0.5 - 7 / S)
  }

  /** Does a ball touch what this level sees? */
  private touches(l: Level, c: THREE.Vector3, R: number): boolean {
    const v = this.v.copy(c).sub(l.anchor), k = l.r + R; if (Math.abs(v.dot(l.right)) > k || Math.abs(v.dot(l.up)) > k) return false
    const z = v.dot(l.dir); return z < l.toward + 400 + R && z > l.toward - l.range - R
  }

  private draw(scene: THREE.Scene, now: Level[]): void {
    const r = this.r, gl = this.gl, casters: any[] = [], kids: [THREE.Object3D, THREE.Object3D[]][] = []
    // One walk through the scene for all levels.
    const visit = (o: any) => {
      if (!o.visible) return
      if (o.castShadow && (o.isMesh || o.isLine || o.isPoints)) { casters.push(o) }
      const c = o.children; for (let i = 0; i < c.length; i++) visit(c[i])
    }
    visit(scene)
    // What each level holds, as a number. How many near trees are in the picture changes with every step and means nothing to the far maps.
    for (const l of this.levels) {
      let key = 0; for (const o of casters) { const u = o.userData?.shadow; if (u && ((u.min !== undefined && l.texel < u.min) || (u.max !== undefined && l.texel >= u.max))) continue; key = (key * 31 + o.id + (o.isInstancedMesh && l.texel > 0.03 ? 0 : (o.count ?? 0) * 7)) | 0 }
      this.keys[l.i] = key
    }
    this.lists = now.map(() => []); this.queue = now
    for (const o of casters) {
      const u = o.userData?.shadow as { min?: number; max?: number; own?: boolean } | undefined, g = o.geometry as THREE.BufferGeometry
      if (o.isInstancedMesh && o.instanceMatrix && (o.count < 3000 || o.frustumCulled === false)) { this.instances(o, now); continue }
      let R = -1
      if (o.frustumCulled !== false) { const s = this.sphere; if (o.boundingSphere === null) o.computeBoundingSphere(); if (o.boundingSphere) s.copy(o.boundingSphere); else { if (!g.boundingSphere) g.computeBoundingSphere(); s.copy(g.boundingSphere!) } s.applyMatrix4(o.matrixWorld); R = s.radius >= 0 ? s.radius : -1 }
      now.forEach((l, i) => {
        if (u?.own && l.r > OWN) return
        if (u && ((u.min !== undefined && l.texel < u.min) || (u.max !== undefined && l.texel >= u.max))) return
        // Outside, or smaller than a texel: nothing to see.
        if (R >= 0 && (R * 2 < l.texel || !this.touches(l, this.sphere.center, R))) return
        this.lists[i].push(o)
      })
      if (o.children.length) { kids.push([o, o.children]); o.children = NONE }
    }
    const old = r.getRenderTarget(), auto = r.autoClear
    // Things nearer to the light than the map reaches are pressed onto its near end instead of vanishing.
    if (this.clampExt) gl.enable(this.clampExt.DEPTH_CLAMP_EXT)
    r.setRenderTarget(this.tiny); r.render(this.dummy, this.quadCam)
    if (this.clampExt) gl.disable(this.clampExt.DEPTH_CLAMP_EXT)
    for (const [o, c] of kids) o.children = c
    this.stats.casters = casters.length; this.stats.objects = this.lists.reduce((n, l) => n + l.length, 0); this.lists = []; this.queue = []
    // Distances of the blockers, one small map per level.
    this.compare(false); r.autoClear = false
    for (const l of now) {
      const u = this.reduce.uniforms; u.uLayer.value = l.i; u.uZ.value.set(this.reversed ? -l.range : l.range, this.reversed ? l.range : 0)
      r.setRenderTarget(this.blk, l.i); r.render(this.quadScene, this.quadCam)
      l.drawn = this.frame; l.age = 0; l.content = this.keys[l.i]; this.stats.drawn.push(l.i)
    }
    this.compare(true); r.autoClear = auto; r.setRenderTarget(old)
  }

  /** Instances are tested one by one, so that a level at your feet draws the three trees that matter to it and not all six hundred. */
  private instances(o: THREE.InstancedMesh, now: Level[]): void {
    const g = o.geometry, u = o.userData?.shadow as { min?: number; max?: number } | undefined, any = o as any
    // A mesh may show more copies to the light than to the eye: it says so in onBeforeShadow.
    const dm = o.customDepthMaterial ?? o.material, sc = now[0].camera
    any.onBeforeShadow(this.r, o, this.quadCam, sc, g, dm, null); const count = o.count; any.onAfterShadow(this.r, o, this.quadCam, sc, g, dm, null)
    if (!count) return
    if (!g.boundingSphere) g.computeBoundingSphere()
    const M = o.instanceMatrix.array as Float32Array, W = o.matrixWorld, plain = W.equals(this.identity), c = g.boundingSphere!.center, R0 = g.boundingSphere!.radius
    let packs = this.packs.get(o.instanceMatrix); if (!packs) this.packs.set(o.instanceMatrix, packs = [])
    let prox = this.proxies.get(o); if (!prox) this.proxies.set(o, prox = [])
    now.forEach((l, li) => {
      if (u && ((u.min !== undefined && l.texel < u.min) || (u.max !== undefined && l.texel >= u.max))) return
      if (R0 * 2.6 < l.texel) return
      const inst: [string, THREE.InstancedBufferAttribute][] = []; for (const k in g.attributes) if ((g.attributes[k] as any).isInstancedBufferAttribute) inst.push([k, g.attributes[k] as any])
      let p = packs![l.i]
      if (!p || p.cap < count) {
        const cap = Math.max(8, Math.ceil(count * 1.3)), mk = (k: number) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(cap * k), k); a.setUsage(THREE.DynamicDrawUsage); return a }
        p = packs![l.i] = { n: 0, frame: -1, cap, matrix: mk(16), attrs: new Map(inst.map(([k, a]) => [k, mk(a.itemSize)])) }
      }
      if (p.frame !== this.frame) {
        p.frame = this.frame; let n = 0; const D = p.matrix.array as Float32Array, s = this.sphere.center
        for (let i = 0; i < count; i++) {
          const q = i * 16, a = M[q], b = M[q + 1], d = M[q + 2], e = M[q + 4], f = M[q + 5], h = M[q + 6]
          s.set(a * c.x + e * c.y + M[q + 8] * c.z + M[q + 12], b * c.x + f * c.y + M[q + 9] * c.z + M[q + 13], d * c.x + h * c.y + M[q + 10] * c.z + M[q + 14]); if (!plain) s.applyMatrix4(W)
          const k = Math.sqrt(Math.max(a * a + b * b + d * d, e * e + f * f + h * h))
          // The widest part decides for all parts that share the buffers: half as much again covers a crown around its trunk.
          if (!this.touches(l, s, R0 * k * 1.5 + 0.6)) continue
          for (let j = 0; j < 16; j++) D[n * 16 + j] = M[q + j]
          for (const [k2, src] of inst) { const dst = p.attrs.get(k2); if (!dst) continue; const z = src.itemSize, A = dst.array as Float32Array, B = src.array; for (let j = 0; j < z; j++) A[n * z + j] = B[i * z + j] }
          n++
        }
        p.n = n
        if (n) for (const a of [p.matrix, ...p.attrs.values()]) { a.clearUpdateRanges(); a.addUpdateRange(0, n * a.itemSize); a.needsUpdate = true }
      }
      if (!p.n) return
      const range = `${g.id}|${g.index?.id ?? 0}`
      let x = prox![l.i]
      if (!x || x.pack !== p || x.range !== range) {
        if (x) release(x.geometry)
        const k = new THREE.BufferGeometry(); k.setIndex(g.index); for (const n in g.attributes) k.setAttribute(n, p.attrs.get(n) ?? g.attributes[n]); k.groups = g.groups; k.boundingSphere = g.boundingSphere
        const m = new THREE.InstancedMesh(k, o.material, 1); m.instanceMatrix = p.matrix; m.matrixWorld = o.matrixWorld; m.matrixAutoUpdate = false; m.castShadow = true; m.frustumCulled = false; m.name = o.name + ' level' + l.i
        x = prox![l.i] = { mesh: m, geometry: k, pack: p, range }
      }
      x.geometry.drawRange = g.drawRange; x.mesh.material = o.material; x.mesh.customDepthMaterial = o.customDepthMaterial; x.mesh.count = p.n; x.mesh.layers = o.layers
      this.lists[li].push(x.mesh)
    })
  }

  dispose(): void {
    for (const l of this.levels) { this.gl.deleteFramebuffer(l.fb); l.target.dispose() }
    this.gl.deleteTexture(this.depth); this.blk.dispose(); this.tiny.dispose()
  }
}
