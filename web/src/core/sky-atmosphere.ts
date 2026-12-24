// Air and sunlight. Eric Bruneton's precomputed scattering, with the tables and GLSL of @takram/three-atmosphere,
// used directly in our own frame: scene axes, metres, sea level at y = 0, earth centre at y = -6360 km. No ECEF.
//
// Units. The library works in "relative luminance", 1 = 75,717 cd/m2 (or lux). The scene works in 1 = 30,000 cd/m2 at pre-exposure 1.
// uAtmScale converts, and carries the pre-exposure, so everything below returns finished scene values.
import { unpack } from './unpack'
import { GEN_BASE } from './assets'
import * as THREE from 'three'
import { AtmosphereParameters } from '@takram/three-atmosphere'
import { common, definitions, runtime } from '@takram/three-atmosphere/shaders/bruneton'
import { sunlight } from './sunlight'

export const EARTH_R = 6360000
/** Scene units per library unit, before pre-exposure. */
export const REL_TO_SCENE = 75717 / 30000
/** The full moon is 400,000 times dimmer than the sun. We give it four times its real light: eyes at night see more than a camera does. */
export const MOON_RATIO = 4 * 2.5e-6

const P = AtmosphereParameters.DEFAULT
const f = (x: number) => { const s = String(+x.toPrecision(9)); return /[.e]/.test(s) ? s : s + '.' }
const v3 = (v: { x?: number; y?: number; z?: number; r?: number; g?: number; b?: number }) => `vec3(${f(v.x ?? v.r!)}, ${f(v.y ?? v.g!)}, ${f(v.z ?? v.b!)})`
const layers = (l: any[]) => `DensityProfile(DensityProfileLayer[2](${l.map(q => `DensityProfileLayer(${[q.width, q.expTerm, q.expScale, q.linearTerm, q.constantTerm].map(f).join(', ')})`).join(', ')}))`

/** Put after `#include <common>` or on its own. Needs GLSL3 (three's ShaderMaterial is). Uniforms come from Atmosphere.uniforms. */
export const ATMOSPHERE_GLSL = /* glsl */`
#ifndef FA_ATMOSPHERE
#define FA_ATMOSPHERE
precision highp sampler3D;
#define TRANSMITTANCE_TEXTURE_WIDTH 256
#define TRANSMITTANCE_TEXTURE_HEIGHT 64
#define SCATTERING_TEXTURE_R_SIZE 32
#define SCATTERING_TEXTURE_MU_SIZE 128
#define SCATTERING_TEXTURE_MU_S_SIZE 32
#define SCATTERING_TEXTURE_NU_SIZE 8
#define IRRADIANCE_TEXTURE_WIDTH 64
#define IRRADIANCE_TEXTURE_HEIGHT 16
#define COMBINED_SCATTERING_TEXTURES
#define GROUND
${definitions}
const AtmosphereParameters ATMOSPHERE = AtmosphereParameters(
  ${v3(P.solarIrradiance)}, ${f(P.sunAngularRadius)}, ${f(P.bottomRadius / 1000)}, ${f(P.topRadius / 1000)},
  ${layers(P.rayleighDensity)}, ${v3(P.rayleighScattering)}, ${layers(P.mieDensity)}, ${v3(P.mieScattering)}, ${v3(P.mieExtinction)}, ${f(P.miePhaseFunctionG)},
  ${layers(P.absorptionDensity)}, ${v3(P.absorptionExtinction)}, ${v3(P.groundAlbedo)}, ${f(P.muSMin)});
const vec3 SUN_SPECTRAL_RADIANCE_TO_LUMINANCE = ${v3(P.sunRadianceToRelativeLuminance)};
const vec3 SKY_SPECTRAL_RADIANCE_TO_LUMINANCE = ${v3(P.skyRadianceToRelativeLuminance)};
uniform sampler2D transmittance_texture, irradiance_texture;
uniform sampler3D scattering_texture, single_mie_scattering_texture; // the second is part of the first and never read
${common}
${runtime}
uniform vec3 uAtmLow;          // the same at the horizon
uniform vec3 uAtmTint;         // what three wavelengths miss: the ozone layer takes more red and orange from long twilight paths
uniform float uAtmScale;       // library units to scene units, with pre-exposure
uniform vec3 uAtmSun, uAtmMoon; // directions
uniform vec2 uAtmE;            // share of sunlight from the sun (falls to 0 in deep twilight, where the tables end) and from the moon (0 by day)
vec3 atmPos(vec3 p) { return vec3(p.x, p.y + ${f(EARTH_R)}, p.z) * 1e-3; }
/** Radiance of the clear sky seen from p along d, and the transmittance to space. */
vec3 atmSky(vec3 p, vec3 d, out vec3 T) {
  vec3 c = atmPos(p), s = vec3(0.); T = vec3(1.);
  if (uAtmE.x > 0.) s = GetSkyRadiance(c, d, 0., uAtmSun, T) * uAtmE.x;
  if (uAtmE.y > 0.) s += GetSkyRadiance(c, d, 0., uAtmMoon, T) * uAtmE.y;
  return s * uAtmScale * mix(uAtmLow, uAtmTint, smoothstep(.0, .35, d.y));
}
#endif
`

function half(buf: ArrayBuffer): Float32Array<ArrayBuffer> {
  const u = new Uint16Array(buf), o = new Float32Array(u.length)
  for (let i = 0; i < u.length; i++) o[i] = THREE.DataUtils.fromHalfFloat(u[i])
  return o
}

/** Loads the tables and answers questions about sunlight on the CPU. */
export class Atmosphere {
  uniforms = {
    transmittance_texture: { value: null as THREE.Texture | null }, irradiance_texture: { value: null as THREE.Texture | null }, scattering_texture: { value: null as THREE.Data3DTexture | null }, single_mie_scattering_texture: { value: null as THREE.Data3DTexture | null },
    uAtmLow: { value: new THREE.Vector3(1, 1, 1) }, uAtmScale: { value: REL_TO_SCENE }, uAtmSun: { value: new THREE.Vector3(0, 1, 0) }, uAtmMoon: { value: new THREE.Vector3(0, 1, 0) }, uAtmE: { value: new THREE.Vector2(1, 0) }, uAtmTint: { value: new THREE.Vector3(1, 1, 1) },
  }
  ready = false
  private T = new Float32Array(4).fill(1)
  private I = new Float32Array(4).fill(0.1)
  private fit: THREE.Color | null = null

  async load(base = '/lib/atmosphere/'): Promise<void> {
    const get = async (n: string) => { const r = await fetch(base + n + '.bin'); if (!r.ok) throw new Error(`${base + n}.bin: ${r.status}`); return r.arrayBuffer() }
    const [t, i, s] = await Promise.all([get('transmittance'), get('irradiance'), this.scattering().catch(() => get('scattering'))])
    const set = (x: THREE.DataTexture | THREE.Data3DTexture) => { x.format = THREE.RGBAFormat; x.type = THREE.HalfFloatType; x.minFilter = x.magFilter = THREE.LinearFilter; x.wrapS = x.wrapT = THREE.ClampToEdgeWrapping; x.generateMipmaps = false; x.needsUpdate = true; return x }
    this.uniforms.transmittance_texture.value = set(new THREE.DataTexture(new Uint16Array(t) as any, 256, 64))
    this.uniforms.irradiance_texture.value = set(new THREE.DataTexture(new Uint16Array(i) as any, 64, 16))
    const v = new THREE.Data3DTexture(new Uint16Array(s) as any, 256, 128, 32); v.wrapR = THREE.ClampToEdgeWrapping
    this.uniforms.scattering_texture.value = this.uniforms.single_mie_scattering_texture.value = set(v) as THREE.Data3DTexture
    this.T = half(t); this.I = half(i); this.fit = null; this.ready = true
  }

  /** The big table comes with its bytes sorted and packed (art/materials/skytable.py): less than half the size, bit for bit the same. */
  private partly = false
  /** The heights above 4 km, once there is time. */
  async rest(r: THREE.WebGLRenderer): Promise<void> {
    if (!this.partly) return; this.partly = false; const s = new Uint16Array(await this.scattering(true)), t = this.uniforms.scattering_texture.value!, gl = r.getContext() as WebGL2RenderingContext, st = r.state as any, one = 256 * 128 * 4
    ;(t.image as any).data.set(s); const g = (r.properties.get(t) as any).__webglTexture; if (!g) return
    for (let h = 0; h < 32; h += 4) { st.activeTexture(gl.TEXTURE0); st.bindTexture(gl.TEXTURE_3D, g); st.pixelStorei(gl.UNPACK_ALIGNMENT, 4); st.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); st.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); st.pixelStorei(gl.UNPACK_ROW_LENGTH, 0); st.pixelStorei(gl.UNPACK_IMAGE_HEIGHT, 0); st.pixelStorei(gl.UNPACK_SKIP_PIXELS, 0); st.pixelStorei(gl.UNPACK_SKIP_ROWS, 0); st.pixelStorei(gl.UNPACK_SKIP_IMAGES, 0); gl.texSubImage3D(gl.TEXTURE_3D, 0, 0, 0, h, 256, 128, 4, gl.RGBA, gl.HALF_FLOAT, s, h * one); await new Promise(q => requestAnimationFrame(q)) }
    st.unbindTexture()
  }
  private async scattering(whole = false): Promise<ArrayBuffer> {
    // The eye stays near the ground: the first 8 of 32 heights reach up to 4 km (gen/first/sky/scattering.z, the same numbers). The rest follows behind the first picture.
    if (!whole) { const r = await fetch(GEN_BASE + 'first/sky/scattering.z').catch(() => null); if (r?.ok && !(r.headers.get('content-type') ?? '').startsWith('text/html')) { const b = await unpack(await r.arrayBuffer()), one = 256 * 128 * 4, L = b.length / 2 / one, m = one * L / 4, n = one * L, o = new Uint16Array(one * 32); for (let c = 0; c < 4; c++) for (let i = 0, k = c * m, q = c; i < m; i++, k++, q += 4) o[q] = b[k] | b[n + k] << 8; for (let h = L; h < 32; h++) o.copyWithin(h * one, (L - 1) * one, L * one); this.partly = true; return o.buffer } }
    const r = await fetch(GEN_BASE + 'sky/scattering.z'); if (!r.ok || !r.body || (r.headers.get('content-type') ?? '').startsWith('text/html')) throw new Error('no packed table')
    const b = await unpack(await r.arrayBuffer()), n = b.length / 2, m = n / 4, o = new Uint16Array(n); if (n !== 256 * 128 * 32 * 4) throw new Error('packed table of another size')
    for (let c = 0; c < 4; c++) for (let i = 0, k = c * m, q = c; i < m; i++, k++, q += 4) o[q] = b[k] | b[n + k] << 8
    return o.buffer
  }

  private sample(a: Float32Array, w: number, h: number, x: number, y: number, o: THREE.Color): THREE.Color {
    if (a.length < w * h * 4) return o.setRGB(a[0], a[1], a[2])
    x = Math.min(Math.max(x, 0), 1) * (w - 1); y = Math.min(Math.max(y, 0), 1) * (h - 1)
    const i = Math.min(x | 0, w - 2), j = Math.min(y | 0, h - 2), u = x - i, v = y - j, k = (j * w + i) * 4, q = [0, 0, 0]
    for (let c = 0; c < 3; c++) q[c] = (a[k + c] * (1 - u) + a[k + 4 + c] * u) * (1 - v) + (a[k + w * 4 + c] * (1 - u) + a[k + w * 4 + 4 + c] * u) * v
    return o.setRGB(q[0], q[1], q[2])
  }

  /** 1 while the disc is up, 0 once it has sunk below the horizon as seen from height y (metres). */
  private disc(mu: number, y: number): number {
    const r = P.bottomRadius + Math.max(y, 1), st = P.bottomRadius / r, ct = -Math.sqrt(1 - st * st), a = P.sunAngularRadius
    return THREE.MathUtils.smoothstep(mu - ct, -st * a, st * a)
  }
  /** Sunlight by the tables, for a clear sky. */
  private tableSun(mu: number, y: number, o: THREE.Color): THREE.Color {
    const B = P.bottomRadius, A = P.topRadius, r = B + Math.max(y, 1), H = Math.sqrt(A * A - B * B), rho = Math.sqrt(r * r - B * B)
    const d = Math.max(0, -r * mu + Math.sqrt(Math.max(0, r * r * (mu * mu - 1) + A * A))), dMin = A - r, dMax = rho + H, s = P.solarIrradiance, k = P.sunRadianceToRelativeLuminance
    this.sample(this.T, 256, 64, (d - dMin) / (dMax - dMin), rho / H, o)
    return o.setRGB(o.r * s.x * k.x * REL_TO_SCENE, o.g * s.y * k.y * REL_TO_SCENE, o.b * s.z * k.z * REL_TO_SCENE)
  }

  /** Sunlight on a surface that faces the sun, scene units before pre-exposure. Its colour is summed over the spectrum (sunlight.ts); the tables only set the scale, at 35 degrees. haze: optical depth on the way. */
  sun(mu: number, y: number, o = new THREE.Color(), haze = 0): THREE.Color {
    if (!this.fit) { const a = Math.sin(THREE.MathUtils.degToRad(35)); this.fit = this.tableSun(a, 250, new THREE.Color()); const s = sunlight(a, 250, 0); this.fit.setRGB(this.fit.r / s.r, this.fit.g / s.g, this.fit.b / s.b) }
    const up = this.disc(mu, y); return up > 0 ? sunlight(mu, y, haze, o).multiply(this.fit).multiplyScalar(up) : o.setRGB(0, 0, 0)
  }

  /** Skylight on open level ground from a clear sky, scene units before pre-exposure. */
  sky(mu: number, y: number, o = new THREE.Color()): THREE.Color {
    this.sample(this.I, 64, 16, mu * 0.5 + 0.5, y / (P.topRadius - P.bottomRadius), o); const k = P.skyRadianceToRelativeLuminance
    return o.setRGB(o.r * k.x * REL_TO_SCENE, o.g * k.y * REL_TO_SCENE, o.b * k.z * REL_TO_SCENE)
  }
}
