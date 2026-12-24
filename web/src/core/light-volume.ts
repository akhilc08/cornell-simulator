// Baked light: how much sky every place sees, and the light that sun, snow, lawns, walls and lamps throw back into the shade.
//
// Engine side, in short:
//   const light = createLightVolume(globals, { nits: uNits })      // once
//   Object.assign(shader.uniforms, light.uniforms)                 // in every material, shared by reference
//   shader.fragmentShader = ... '#include <common>\n' + FA_LIGHT_GLSL
//   irradiance += faAmbient(vFaPos, worldNormal)                   // instead of ambient, hemisphere, probe or environment diffuse light
//   light.load(assets)                                             // coarse set first, fine sets stream in later
//   light.update(renderer)                                         // once a frame before the main pass; almost free unless sun or season moved
//
// GLSL (vertex or fragment stage, scene axes, metres, normals in world space and unit length):
//   vec3  faAmbient(vec3 P, vec3 N)        irradiance from visible sky + bounce + lamps, same unit as uSkyE and uSunE. Multiply by albedo / PI for radiance.
//   vec3  faAmbientGround(vec3 P, vec3 N)  same, for things lying on the ground: also reads the fine contact map (one more sampler).
//   vec3  faAmbientLeaf(vec3 P)            mean over all directions, for leaves and grass that pass light. Cheaper than faAmbient.
//   float faSkyVis(vec3 P, vec3 N)         0..1, share of the sky that a surface facing N would see in the open which it still sees here. 1 in the open for any N.
//   float faGroundVis(vec3 P)              0..1, the fine contact map alone (1 away from walls and trees).
//   vec3  faSkyOpen(vec3 N)                irradiance from the whole unobstructed sky on a surface facing N.
// Samplers used: 3 (faAmbient, faSkyVis, faAmbientLeaf), one more for the *Ground functions.
//
// How it works. Sky: a texture array with three nested boxes (1 m, 2 m, 9 m cells), layers at growing heights above a smooth reference ground. Each cell knows the share
// of sky on five cube faces, with leaves and without. Bounce: path traced along the real day of each season, kept as one small atlas per hour. Two hours, the sky's own
// bounce and the lamps are mixed into one HDR atlas here on the GPU whenever the light changes. Made by bake/*.py, formats in bake/pack.py.
import { unpack } from './unpack'
import * as THREE from 'three'
import type { Assets, Globals } from './types'
import { sendLayers } from './uploads'
import { LAMPS_GLSL, LAMP_GROUND, LAMP_UNIFORMS } from './lamps'

export const FA_LIGHT_GLSL = /* glsl */`
#ifndef FA_LIGHT_GLSL
#define FA_LIGHT_GLSL
uniform highp sampler2DArray faLvSky;
uniform highp sampler2D faLvBnc, faLvRef, faLvGnd;
uniform vec4 faLvBox[3];     // sky levels: x0, z0, cells per metre, 0 when the level is not there
uniform vec4 faLvDim[3];     // cells x, cells z, layers, tiles per side of a slice
uniform vec3 faLvFirst[3];   // first slice with leaves, bare, up face
uniform vec4 faLvBBox[3];    // bounce levels: the same
uniform vec4 faLvBDim[3];    // cells x, cells z, layers, first tile
uniform vec4 faLvH, faLvBH;  // height above the reference ground -> layer: h0, 1/a, 1/log(r)
uniform vec4 faLvRefBox;     // x0, z0, 1/width, 1/depth, for the reference ground and
uniform vec4 faLvGndBox;     // for the contact map
uniform vec4 faLvAtl;        // bounce atlas: tile width and height, columns, first tile of the all-round mean
uniform vec2 faLvAtlPx;      // 1 / size in pixels
uniform vec4 faLvMix;        // leaf cover, bounce atlas in place, contact map in place, scale of the bounce atlas
uniform vec3 faLvSH[9];      // sky radiance without any ground in it
uniform vec3 faLvFar[6];     // bounce light in an open field, faces +x -x +y -y +z -z
uniform vec3 faLvLamp;       // light of the lamps at full scale of the contact map
${LAMPS_GLSL}
vec3 faLvCube(vec3 c[6], vec3 N) { vec3 w = N * N; return w.x * (N.x > 0. ? c[0] : c[1]) + w.y * (N.y > 0. ? c[2] : c[3]) + w.z * (N.z > 0. ? c[4] : c[5]); }
vec3 faSkyOpen(vec3 N) {
  return max(faLvSH[0] * .886227 + 1.023328 * (faLvSH[1] * N.y + faLvSH[2] * N.z + faLvSH[3] * N.x) + .858086 * (faLvSH[4] * N.x * N.y + faLvSH[5] * N.y * N.z + faLvSH[7] * N.x * N.z)
    + faLvSH[6] * (.743125 * N.z * N.z - .247708) + faLvSH[8] * (.429043 * (N.x * N.x - N.y * N.y)), vec3(0.));
}
float faLvAbove(vec3 P) { return P.y - 244. - textureLod(faLvRef, (P.xz - faLvRefBox.xy) * faLvRefBox.zw, 0.).r; }
float faLvLayer(vec4 q, float h) { return log(1. + max(h - q.x, 0.) * q.y) * q.z; }
// 1 inside a box of n cells, falling to 0 over the outer m cells.
float faLvIn(vec2 c, vec2 n, float m) { vec2 d = min(c, n - c) / m; return clamp(min(d.x, d.y), 0., 1.); }

vec4 faLvTap(vec2 c, float per, float first, float k) {
  if (per > 1.5) { float s = floor(k * .25), t = k - s * 4.; return textureLod(faLvSky, vec3((c + vec2(t - 2. * floor(t * .5), floor(t * .5)) * vec2(384., 448.)) / vec2(768., 896.), first + s), 0.); }
  return textureLod(faLvSky, vec3(c / vec2(768., 896.), first + k), 0.);
}
void faLvSkyLevel(vec2 c, vec4 dim, vec3 first, float w, out vec4 H, out float U) {
  c = clamp(c, vec2(.5), dim.xy - .5); float i = floor(min(w, dim.z - 1.)), j = min(i + 1., dim.z - 1.), f = clamp(w - i, 0., 1.);
  H = faLvMix.x > .003 ? mix(faLvTap(c, dim.w, first.x, i), faLvTap(c, dim.w, first.x, j), f) : vec4(0.);
  if (faLvMix.x < .997) H = mix(mix(faLvTap(c, dim.w, first.y, i), faLvTap(c, dim.w, first.y, j), f), H, faLvMix.x);
  vec4 u = faLvTap(c, dim.w, first.z, i); vec2 v = mix(u.xy, u.zw, f); U = mix(v.y, v.x, faLvMix.x);
}
// Sky share on the faces +x -x +z -z (H) and +y (U). Not yet squared.
void faLvSkyAt(vec3 P, vec3 N, float h, out vec4 H, out float U) {
  float w = faLvLayer(faLvH, h), left = 1.; H = vec4(0.); U = 0.;
  for (int l = 0; l < 3; l++) {
    if (faLvBox[l].w < .5 || left < .004) continue;
    vec2 c = (P.xz - faLvBox[l].xy) * faLvBox[l].z + N.xz * .3; float a = faLvIn(c, faLvDim[l].xy, l == 2 ? 6. : 16.);
    if (l == 0) a *= clamp(faLvDim[0].z - .5 - w, 0., 1.);
    a *= left; if (a < .004) continue;
    vec4 q; float u; faLvSkyLevel(c, faLvDim[l], faLvFirst[l], w, q, u); H += a * q; U += a * u; left -= a;
  }
  H += left; U += left;
}
float faLvShare(vec4 H, float U, vec3 N) {
  vec3 w = N * N; float t = w.x + w.z, q = inversesqrt(max(t, 1e-6)), wy = N.y > 0. ? w.y : 0.;
  vec2 s = 1. - .5 * t * (1. - abs(N.xz) * q);      // what a large flat surface facing N hides from each cube face by itself
  return min((wy * U + w.x * (N.x > 0. ? H.x : H.y) + w.z * (N.z > 0. ? H.z : H.w)) / max(wy * (.5 + .5 * N.y) + w.x * s.x + w.z * s.y, 1e-3), 1.);
}
vec3 faLvBTap(int l, vec2 c, float t) { float r = floor(t / faLvAtl.z); return textureLod(faLvBnc, (vec2(t - r * faLvAtl.z, r) * faLvAtl.xy + c) * faLvAtlPx, 0.).rgb; }
vec3 faLvBFace(int l, vec2 c, float t, float i, float j, float f) { return mix(faLvBTap(l, c, t + i), faLvBTap(l, c, t + j), f); }
vec3 faLvBounce(vec3 P, vec3 N, float h, bool round) {
  if (faLvMix.y < .5) return round ? (faLvFar[0] + faLvFar[1] + faLvFar[2] + faLvFar[3] + faLvFar[4] + faLvFar[5]) / 6. : faLvCube(faLvFar, N);
  float w = faLvLayer(faLvBH, h), left = 1.; vec3 o = vec3(0.), n2 = N * N, far = round ? (faLvFar[0] + faLvFar[1] + faLvFar[2] + faLvFar[3] + faLvFar[4] + faLvFar[5]) / 6. : faLvCube(faLvFar, N);
  for (int l = 0; l < 3; l++) {
    if (left < .004) continue;
    vec4 d = faLvBDim[l]; vec2 c = (P.xz - faLvBBox[l].xy) * faLvBBox[l].z + N.xz * .3; float a = faLvIn(c, d.xy, l == 2 ? 4. : 6.);
    if (l < 2) a *= clamp(d.z - .5 - w, 0., 1.);
    a *= left; if (a < .004) continue;
    c = clamp(c, vec2(.5), d.xy - .5); float i = floor(min(w, d.z - 1.)), j = min(i + 1., d.z - 1.), f = clamp(w - i, 0., 1.); vec3 q = vec3(0.);
    if (round) q = faLvBFace(l, c, faLvAtl.w + faLvBBox[l].w, i, j, f);
    else {
      if (n2.x > .01) q += n2.x * faLvBFace(l, c, d.w + (N.x > 0. ? 0. : d.z), i, j, f);
      if (n2.y > .01) q += n2.y * faLvBFace(l, c, d.w + (N.y > 0. ? 2. : 3.) * d.z, i, j, f);
      if (n2.z > .01) q += n2.z * faLvBFace(l, c, d.w + (N.z > 0. ? 4. : 5.) * d.z, i, j, f);
    }
    o += a * q * faLvMix.w; left -= a;
  }
  return o + left * far;
}
float faSkyVis(vec3 P, vec3 N) { vec4 H; float U; faLvSkyAt(P, N, faLvAbove(P), H, U); return faLvShare(H * H, U * U, N); }
float faGroundVis(vec3 P) { vec2 u = (P.xz - faLvGndBox.xy) * faLvGndBox.zw; vec2 g = texture(faLvGnd, u).rg; float v = mix(g.y, g.x, faLvMix.x), a = faLvIn(u, vec2(1.), .02) * faLvMix.z; return mix(1., v * v, a); }
vec3 faLampPart = vec3(0.);      // what of it came from lamps
vec3 faAmbient(vec3 P, vec3 N) {
  float h = faLvAbove(P); vec4 H; float U; faLvSkyAt(P, N, h, H, U);
  return faSkyOpen(N) * faLvShare(H * H, U * U, N) + faLvBounce(P, N, h, false) + (faLampPart = faLamps(P, N));
}
vec3 faAmbientGround(vec3 P, vec3 N) {
  float h = faLvAbove(P); vec4 H; float U; faLvSkyAt(P, N, h, H, U); H *= H; U *= U;
  vec2 u = (P.xz - faLvGndBox.xy) * faLvGndBox.zw; vec3 g = texture(faLvGnd, u).rgb; float v = mix(g.y, g.x, faLvMix.x), a = faLvIn(u, vec2(1.), .02) * faLvMix.z * (1. - smoothstep(1.5, 3., abs(h)));
  return faSkyOpen(N) * faLvShare(H, mix(U, v * v, a), N) + faLvBounce(P, N, h, false) + (faLampPart = faLvLamp * (g.b * g.b * a * max(N.y, 0.)));
}
/** Right beside a lantern the light on leaves is held: they let it through, but keep their colour instead of bleaching to white. */
vec3 faLeafHold(vec3 c) { float l = dot(c, vec3(.2126, .7152, .0722)) / .8; return c * inversesqrt(1. + l * l); }
vec3 faLeafLamp = vec3(0.);
vec3 faAmbientLeaf(vec3 P) {
  float h = faLvAbove(P); vec4 H; float U; faLvSkyAt(P, vec3(0.), h, H, U); H *= H;
  return max(faLvSH[0], 0.) * .886227 * ((U * U + .5 * (H.x + H.y + H.z + H.w)) / 3.) + faLvBounce(P, vec3(0.), h, true) + (faLeafLamp = faLampsLeaf(P));
}
#endif
`

export interface LightVolume {
  /** Share these objects with every material. Values are swapped in place when finer data arrives. */
  uniforms: Record<string, THREE.IUniform>
  /** Resolves when the coarse set is in. Finer levels stream afterwards. Never rejects: without data the light is that of an open field. */
  load(assets: Assets): Promise<void>
  /** Call once a frame, before the main render. Recomposes bounce light when the sun, season, snow or night changed. */
  update(renderer: THREE.WebGLRenderer): void
  /** Radiance of the sky as three.js spherical harmonics (for example from the atmosphere's SkyLightProbe). null: own estimate from uSkyE and uSunDir. */
  setSky(sh: THREE.SphericalHarmonics3 | null): void
  /** 0 nothing yet, 1 coarse, 2 all levels in. */
  ready: number
  bytes: number
  dispose(): void
}

interface SkyLevel { box: number[]; cells: number[]; cell: number; layers: number; per: number; first: number[] }
interface Meta {
  version: number
  ref: { file: string; box: number[]; size: number[]; step: number; base: number }
  sky: { levels: SkyLevel[]; lo: SkyLevel[]; heights: { h0: number; a: number; r: number } }
  ground: { box: number[] }
  bounce: { levels: { box: number[]; cells: number[]; cell: number; layers: number; first: number }[]; tile: number[]; cols: number; rows: number; heights: { h0: number; a: number; r: number }; sets: Record<string, { dec: number; hours: number[] }>; night?: { lux: number } }
}
interface Key { tex?: THREE.Texture; used: number; free?: () => void }

const FACES = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]].map(f => new THREE.Vector3(...(f as [number, number, number])))
const SLOTS = 8, SIN = Math.sin(42.4476 * Math.PI / 180), COS = Math.cos(42.4476 * Math.PI / 180)
const lum = (c: { r: number; g: number; b: number }) => c.r * 0.2126 + c.g * 0.7152 + c.b * 0.0722

/** Undoes bake/pack.py do_ref(): deflate, two byte planes, zigzag, left-up predictor. Gives half floats, metres above 244. */
async function readRef(buf: ArrayBuffer, w: number, h: number, step: number): Promise<Uint16Array> {
  const b = await unpack(buf), n = w * h, out = new Uint16Array(n), up = new Int32Array(w)
  const half = new Uint16Array(65536); for (let i = 0; i < 65536; i++) half[i] = THREE.DataUtils.toHalfFloat((i - 32768) * step)
  for (let y = 0, k = 0; y < h; y++) { let d = 0; for (let x = 0; x < w; x++, k++) { const z = b[k] | (b[k + n] << 8); d += (z >>> 1) ^ -(z & 1); up[x] += d; out[k] = half[up[x] + 32768] } }
  return out
}

export function createLightVolume(globals: Globals, _o: { nits?: { value: number } } = {}): LightVolume {
  const vec = (n: number) => Array.from({ length: n }, () => new THREE.Vector3()), vec4 = (n: number) => Array.from({ length: n }, () => new THREE.Vector4())
  const none = new THREE.DataArrayTexture(new Uint8Array([255, 255, 255, 255]), 1, 1, 1); none.needsUpdate = true
  const flat = new THREE.DataTexture(new Uint16Array(1), 1, 1, THREE.RedFormat, THREE.HalfFloatType); flat.needsUpdate = true
  const white = new THREE.DataTexture(new Uint8Array([255, 255, 0, 255]), 1, 1); white.needsUpdate = true
  const uniforms: Record<string, THREE.IUniform> = {
    faLvSky: { value: none }, faLvBnc: { value: white }, faLvRef: { value: flat }, faLvGnd: { value: white },
    faLvBox: { value: vec4(3) }, faLvDim: { value: vec4(3) }, faLvFirst: { value: vec(3) }, faLvBBox: { value: vec4(3) }, faLvBDim: { value: vec4(3) },
    faLvH: { value: new THREE.Vector4(0, 1, 1, 0) }, faLvBH: { value: new THREE.Vector4(0, 1, 1, 0) }, faLvRefBox: { value: new THREE.Vector4(0, 0, 1, 1) }, faLvGndBox: { value: new THREE.Vector4(0, 0, 1, 1) },
    faLvAtl: { value: new THREE.Vector4(1, 1, 1, 0) }, faLvAtlPx: { value: new THREE.Vector2(1, 1) }, faLvMix: { value: new THREE.Vector4(1, 0, 0, 1) },
    faLvSH: { value: vec(9) }, faLvFar: { value: vec(6) }, faLvLamp: { value: LAMP_GROUND }, ...LAMP_UNIFORMS,
  }
  const U = <T>(n: string) => uniforms[n].value as T
  let sh: THREE.SphericalHarmonics3 | null = null, meta: Meta | null = null, store: (Assets & { pending?: number }) | null = null
  const own = new THREE.SphericalHarmonics3(), t0 = new THREE.Vector3(), t1 = new THREE.Vector3(), ref = new THREE.Vector3()

  // ---- bounce keyframes
  const keys = new Map<string, Key>()
  let frame = 0
  const STRIPS = 10, line: { rt: THREE.WebGLRenderTarget; parts: ImageBitmap[]; n: number; i: number; done: () => void }[] = []
  /** One strip of the next picture of light. All at once while there is no light yet: nobody is watching then. */
  let R0: THREE.WebGLRenderer | null = null
  function send(R: THREE.WebGLRenderer): void {
    R0 = R
    while (line.length) {
      const q = line[0]; if (!q.i) R.initRenderTarget(q.rt); const gl = R.getContext() as WebGL2RenderingContext, st = R.state as any, b = q.parts[q.i]
      st.activeTexture(gl.TEXTURE0); st.bindTexture(gl.TEXTURE_2D, (R.properties.get(q.rt.texture) as any).__webglTexture); st.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); st.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); st.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); st.pixelStorei(gl.UNPACK_ALIGNMENT, 4)
      st.texSubImage2D(gl.TEXTURE_2D, 0, 0, q.i * q.n, gl.RGBA, gl.UNSIGNED_BYTE, b); b.close(); if (++q.i >= q.parts.length) { line.shift(); q.done() }
      if (U<THREE.Vector4>('faLvMix').y > .5) return
    }
  }
  async function fetchKey(name: string): Promise<void> {
    const k: Key = { used: frame }; keys.set(name, k); const a = store!
    if (a.pending !== undefined) a.pending++       // so that captures wait until it is decoded, not only downloaded
    try {
      const buf = await a.bin(`light/b/${name}.avif?v=${meta!.version}`); self.bytes += buf.byteLength
      const bmp = await createImageBitmap(new Blob([buf], { type: 'image/avif' }), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' })
      // 18 MB in one go hold the picture up for a frame: cut into strips here, off the main thread, and sent one a frame by `send`.
      const w = bmp.width, h = bmp.height, n = Math.ceil(h / STRIPS), parts = await Promise.all(Array.from({ length: Math.ceil(h / n) }, (_, i) => createImageBitmap(bmp, 0, i * n, w, Math.min(n, h - i * n), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }))); bmp.close()
      const rt = new THREE.WebGLRenderTarget(w, h, { depthBuffer: false, generateMipmaps: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, colorSpace: THREE.NoColorSpace }); rt.texture.name = 'light/' + name; k.free = () => rt.dispose()
      await new Promise<void>(done => line.push({ rt, parts, n, i: 0, done })); k.tex = rt.texture
    } catch (e: any) { console.warn('[light] ' + name + ': ' + e.message); k.used = Infinity } finally { if (a.pending !== undefined) a.pending-- }
  }
  function want(name: string): THREE.Texture | undefined { const k = keys.get(name); if (!k) { void fetchKey(name); return undefined } k.used = Math.max(k.used, frame); return k.tex }
  function tidy(): void {
    const old = [...keys].filter(([, k]) => k.tex && k.used < frame - 120).sort((a, b) => a[1].used - b[1].used)
    while (old.length && keys.size > SLOTS + 2) { const [n, k] = old.shift()!; k.free?.(); keys.delete(n) }
  }

  // ---- mixing them into one HDR atlas
  let target: THREE.WebGLRenderTarget | null = null, mat: THREE.ShaderMaterial | null = null
  const scene = new THREE.Scene(), cam = new THREE.Camera()
  const last = { sig: '', w: new Float32Array(SLOTS * 3), at: -1e9 }
  function setupMix(m: Meta): void {
    const b = m.bounce, tiles = b.levels.reduce((s, l) => s + l.layers * 6, 0), mean = b.levels.reduce((s, l) => s + l.layers, 0), rows = Math.ceil((tiles + mean) / b.cols), w = b.cols * b.tile[0], h = rows * b.tile[1]
    target = new THREE.WebGLRenderTarget(w, h, { format: THREE.RGBFormat as any, type: THREE.UnsignedInt101111Type as any, depthBuffer: false, generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, colorSpace: THREE.NoColorSpace })
    target.texture.name = 'light/bounce'; U<THREE.Vector4>('faLvAtl').set(b.tile[0], b.tile[1], b.cols, tiles); U<THREE.Vector2>('faLvAtlPx').set(1 / w, 1 / h)
    let acc = 0; b.levels.forEach((l, i) => { U<THREE.Vector4[]>('faLvBBox')[i].set(l.box[0], l.box[1], 1 / l.cell, acc); U<THREE.Vector4[]>('faLvBDim')[i].set(l.cells[0], l.cells[1], l.layers, l.first); acc += l.layers })
    U<THREE.Vector4>('faLvBH').set(b.heights.h0, 1 / b.heights.a, 1 / Math.log(b.heights.r), 0)
    const slots = Array.from({ length: SLOTS }, (_, i) => i), srcRows = b.rows * b.tile[1]
    mat = new THREE.ShaderMaterial({
      name: 'light-mix', depthTest: false, depthWrite: false, toneMapped: false,
      uniforms: { ...Object.fromEntries(slots.map(i => ['t' + i, { value: null }])), uW: { value: vec(SLOTS) }, uN: { value: 0 } },
      vertexShader: 'void main(){ gl_Position = vec4(position.xy, 0., 1.); }',
      fragmentShader: /* glsl */`precision highp int; ${slots.map(i => `uniform highp sampler2D t${i};`).join(' ')} uniform vec3 uW[${SLOTS}]; uniform int uN;
        vec3 mixAt(ivec2 p) { vec3 c = vec3(0.), q; ${slots.map(i => `if (uN > ${i}) { q = texelFetch(t${i}, p, 0).rgb; c += uW[${i}] * q * q; }`).join(' ')} return c; }
        void main() { ivec2 p = ivec2(gl_FragCoord.xy), T = ivec2(${b.tile.join(', ')}); int t = (p.y / T.y) * ${b.cols} + p.x / T.x; vec3 c = vec3(0.);
          if (t < ${tiles}) c = p.y < ${srcRows} ? mixAt(p) : vec3(0.);
          else { t -= ${tiles}; int first = 0, n = 0; ${b.levels.map(l => `if (n == 0) { if (t < ${l.layers}) { first = ${l.first}; n = ${l.layers}; } else t -= ${l.layers}; }`).join(' ')}
            if (n > 0) for (int f = 0; f < 6; f++) { int s = first + f * n + t; c += mixAt(ivec2(s % ${b.cols}, s / ${b.cols}) * T + p % T) / 6.; } }
          gl_FragColor = vec4(c, 1.); }`,
    })
    const tri = new THREE.BufferGeometry(); tri.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3))
    const mesh = new THREE.Mesh(tri, mat); mesh.frustumCulled = false; scene.add(mesh)
  }

  /** Which keyframes make up the light of this moment, and how much of each. */
  function recipe(m: Meta): { name: string; w: THREE.Vector3 }[] {
    const g = globals, sets = m.bounce.sets, s = g.uSeason.value, snow = Math.min(1, g.uSnow.value / 0.8), day: [string, number][] = [['spring', s.x], ['summer', s.y], ['autumn', s.z], ['bare', s.w]], out = new Map<string, THREE.Vector3>()
    const add = (n: string, c: { r: number; g: number; b: number }, f: number) => { if (f <= 0) return; const v = out.get(n) ?? new THREE.Vector3(); v.x += c.r * f; v.y += c.g * f; v.z += c.b * f; out.set(n, v) }
    const beam = (set: string, f: number, d: THREE.Vector3, E: THREE.Color) => {
      const h = sets[set].hours, H = Math.atan2(-d.x, COS * d.y + SIN * d.z) * 180 / Math.PI, x = THREE.MathUtils.clamp((H - h[0]) / (h[1] - h[0]), 0, h.length - 1), i = Math.min(Math.floor(x), h.length - 2)
      add(`${set}-${i}`, E, f * (1 - x + i)); add(`${set}-${i + 1}`, E, f * (x - i))
    }
    const moon = (g as any).uMoonE?.value as THREE.Color | undefined, bySun = lum(g.uSunE.value) > (moon ? lum(moon) : 0)
    for (const [n, w] of [...day.map(([n, w]) => [n, w * (1 - snow)] as [string, number]), ['snow', snow] as [string, number]]) {
      if (w < 0.004 || !sets[n]) continue
      add(n + '-sky', g.uSkyE.value, w)
      if (bySun) beam(n, w, g.uSunDir.value, g.uSunE.value); else if (moon) beam(n, w, g.uMoonDir.value, moon)
    }
    if (m.bounce.night && g.uNight.value > 0.002) add('night', { r: 1, g: 1, b: 1 }, m.bounce.night.lux * g.uNits.value * g.uNight.value)
    return [...out].map(([name, w]) => ({ name, w })).sort((a, b) => b.w.y - a.w.y).slice(0, SLOTS)
  }

  function mix(renderer: THREE.WebGLRenderer): void {
    const m = meta; if (!m || !target || !mat) return
    const need = recipe(m), have = need.map(k => ({ ...k, tex: want(k.name) })), scale = Math.max(1e-9, lum(globals.uSunE.value) + lum(globals.uSkyE.value) + lum((globals as any).uMoonE?.value ?? { r: 0, g: 0, b: 0 }))
    if (have.some(k => !k.tex)) {          // something is still on its way: keep the last picture, and only start once everything is there
      if (U<THREE.Vector4>('faLvMix').y < 0.5 || performance.now() - last.at < 4000) return
    }
    const use = have.filter(k => k.tex), sig = use.map(k => k.name).join()
    let same = sig === last.sig; use.forEach((k, i) => k.w.toArray(t3, i * 3)); for (let i = 0; i < use.length * 3 && same; i++) same = Math.abs(t3[i] / scale - last.w[i]) < 0.004 * Math.abs(last.w[i]) + 2e-5
    if (same || (sig === last.sig && performance.now() - last.at < 40)) { U<THREE.Vector4>('faLvMix').w = scale; return }
    const u = mat.uniforms; use.forEach((k, i) => { u['t' + i].value = k.tex; (u.uW.value as THREE.Vector3[])[i].copy(k.w).multiplyScalar(1 / scale); last.w[i * 3] = k.w.x / scale; last.w[i * 3 + 1] = k.w.y / scale; last.w[i * 3 + 2] = k.w.z / scale })
    u.uN.value = use.length; last.sig = sig; last.at = performance.now()
    const old = renderer.getRenderTarget(), face = renderer.getActiveCubeFace(), mip = renderer.getActiveMipmapLevel(), auto = renderer.autoClear; renderer.autoClear = false
    renderer.setRenderTarget(target); renderer.render(scene, cam); renderer.setRenderTarget(old, face, mip); renderer.autoClear = auto
    uniforms.faLvBnc.value = target.texture; U<THREE.Vector4>('faLvMix').y = 1; U<THREE.Vector4>('faLvMix').w = scale; tidy()
  }
  const t3 = new Float32Array(SLOTS * 3)

  function useSky(tex: THREE.Texture, levels: SkyLevel[]): void {
    const off = 3 - levels.length, old = uniforms.faLvSky.value as THREE.Texture
    tex.minFilter = tex.magFilter = THREE.LinearFilter; tex.anisotropy = 1; tex.wrapS = tex.wrapT = THREE.ClampToEdgeWrapping; tex.needsUpdate = true
    for (let i = 0; i < 3; i++) { const l = levels[i - off]; if (!l) { U<THREE.Vector4[]>('faLvBox')[i].w = 0; continue } U<THREE.Vector4[]>('faLvBox')[i].set(l.box[0], l.box[1], 1 / l.cell, 1); U<THREE.Vector4[]>('faLvDim')[i].set(l.cells[0], l.cells[1], l.layers, l.per); U<THREE.Vector3[]>('faLvFirst')[i].fromArray(l.first) }
    uniforms.faLvSky.value = tex; if (old !== none) old.dispose()
  }

  const self: LightVolume = {
    uniforms, ready: 0, bytes: 0,
    async load(assets) {
      store = assets
      try {
        const m = await assets.json<Meta>('light/light.json'), v = '?v=' + m.version; meta = m; setupMix(m)
        const [ref, lo] = await Promise.all([assets.bin(`light/${m.ref.file}${v}`), assets.ktx2(`light/sky-lo.ktx2${v}`)])
        const [w, h] = m.ref.size, t = new THREE.DataTexture(await readRef(ref, w, h, m.ref.step), w, h, THREE.RedFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.name = 'light/ref'; t.needsUpdate = true
        uniforms.faLvRef.value = t; U<THREE.Vector4>('faLvRefBox').set(m.ref.box[0], m.ref.box[1], 1 / m.ref.box[2], 1 / m.ref.box[3])
        U<THREE.Vector4>('faLvH').set(m.sky.heights.h0, 1 / m.sky.heights.a, 1 / Math.log(m.sky.heights.r), 0); useSky(lo, m.sky.lo); self.ready = 1; self.bytes += ref.byteLength
        void (async () => {
          const g = await assets.ktx2(`light/ground.ktx2${v}`); g.minFilter = THREE.LinearMipmapLinearFilter; g.magFilter = THREE.LinearFilter; g.wrapS = g.wrapT = THREE.ClampToEdgeWrapping; g.needsUpdate = true
          uniforms.faLvGnd.value = g; U<THREE.Vector4>('faLvGndBox').set(m.ground.box[0], m.ground.box[1], 1 / m.ground.box[2], 1 / m.ground.box[3]); U<THREE.Vector4>('faLvMix').z = 1
          { const x = await assets.ktx2(`light/sky.ktx2${v}`); x.minFilter = x.magFilter = THREE.LinearFilter; x.anisotropy = 1; x.wrapS = x.wrapT = THREE.ClampToEdgeWrapping; while (!R0) await new Promise(q => requestAnimationFrame(q)); await sendLayers(R0, x, 3); useSky(x, m.sky.levels) } self.ready = 2
        })().catch(e => console.warn('[light] fine set: ' + e.message))
      } catch (e: any) { console.warn('[light] no baked light: ' + e.message) }
    },
    setSky(s) { sh = s },
    update(renderer) {
      frame++; const g = globals, E = g.uSkyE.value, S = g.uSunE.value, d = g.uSunDir.value, c = U<THREE.Vector3[]>('faLvSH')
      if (sh) {                              // the lower half of the given sky is ground: take it out, the bounce has it
        sh.coefficients.forEach((q, i) => c[i].copy(q)); sh.getIrradianceAt(FACES[3], t0).max(t1.set(0, 0, 0)).multiplyScalar(1 / Math.PI)
        c[0].addScaledVector(t0, -0.282095 * 2 * Math.PI); c[1].addScaledVector(t0, 0.488603 * Math.PI)
      } else { own.zero(); c.forEach(q => q.set(0, 0, 0)); c[0].set(E.r, E.g, E.b).multiplyScalar(2 * 0.282095); c[1].set(E.r, E.g, E.b).multiplyScalar(0.488603) }
      U<THREE.Vector4>('faLvMix').x = g.uLeaf.value
      // Bounce in an open field, for everything outside the baked area.
      ref.set(E.r + S.r * Math.max(d.y, 0), E.g + S.g * Math.max(d.y, 0), E.b + S.b * Math.max(d.y, 0)).multiply(t0.set(0.09, 0.1, 0.05).lerp(t1.set(0.6, 0.62, 0.66), Math.min(1, g.uSnow.value)))
      FACES.forEach((f, i) => { U<THREE.Vector3[]>('faLvFar')[i].copy(ref).multiplyScalar(0.5 - 0.5 * f.y) })
      send(renderer); mix(renderer)
    },
    dispose() { for (const k of keys.values()) k.free?.(); keys.clear(); target?.dispose(); mat?.dispose(); for (const n of ['faLvSky', 'faLvRef', 'faLvGnd']) (uniforms[n].value as THREE.Texture).dispose() },
  }
  return self
}
