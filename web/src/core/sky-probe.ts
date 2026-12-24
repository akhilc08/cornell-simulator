// The sky as light: a small cube map of the whole sky (clouds included, sun disc excluded), its blurred copy for reflections,
// and spherical harmonics for the diffuse light. Redrawn only when the sky has changed enough to matter.
import * as THREE from 'three'
import { Pass } from './post/fullscreen'

const FACE = /* glsl */`
uniform int uFace;
vec3 faceDir(vec2 uv) { vec2 p = uv * 2. - 1.;
  return normalize(uFace == 0 ? vec3(1., -p.y, -p.x) : uFace == 1 ? vec3(-1., -p.y, p.x) : uFace == 2 ? vec3(p.x, 1., p.y) : uFace == 3 ? vec3(p.x, -1., -p.y) : uFace == 4 ? vec3(p.x, -p.y, 1.) : vec3(-p.x, -p.y, -1.)); }
`
const DIR = [
  (x: number, y: number) => [1, -y, -x], (x: number, y: number) => [-1, -y, x], (x: number, y: number) => [x, 1, y],
  (x: number, y: number) => [x, -1, -y], (x: number, y: number) => [x, -y, 1], (x: number, y: number) => [-x, -y, -1],
] as ((x: number, y: number) => [number, number, number])[]
const S = 16

export class SkyProbe {
  cube: THREE.WebGLCubeRenderTarget
  sh = new THREE.SphericalHarmonics3()
  /** The six faces side by side, so that one reading back brings them all: each makes the page wait for the card. */
  private small = new THREE.WebGLRenderTarget(S * 6, S, { type: THREE.HalfFloatType, generateMipmaps: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: false })
  private pmrem: THREE.PMREMGenerator
  private pmremRT?: THREE.WebGLRenderTarget
  private draw: Pass
  private copy: Pass
  private filter: Pass
  private buf = new Uint16Array(S * S * 6 * 4)
  private busy = false

  /** `radiance` is GLSL: vec3 skyRadianceEnv(vec3 dir), in scene units. */
  constructor(private r: THREE.WebGLRenderer, radiance: string, uniforms: Record<string, THREE.IUniform>, size = 128) {
    this.cube = new THREE.WebGLCubeRenderTarget(size, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false })
    this.cube.texture.name = 'sky-cube'
    this.draw = new Pass('sky-cube', `#include <common>\n${radiance}\n${FACE}\nvarying vec2 vUv; void main(){ gl_FragColor = vec4(min(skyRadianceEnv(faceDir(vUv)), vec3(6e4)), 1.); }`, { ...uniforms, uFace: { value: 0 } })
    this.copy = new Pass('sky-cube-small', `${FACE}\nvarying vec2 vUv; uniform samplerCube tCube; uniform float uLod; void main(){ gl_FragColor = textureLod(tCube, faceDir(vUv), uLod); }`, { tCube: { value: this.cube.texture }, uFace: { value: 0 }, uLod: { value: Math.log2(size / S) } })
    this.pmrem = new THREE.PMREMGenerator(r)
    this.filter = new Pass('sky-cube-filter', `${FACE}\nvarying vec2 vUv; uniform samplerCube tCube; uniform float uRough, uBias; uniform int uN;
      void main(){ vec3 N = faceDir(vUv); if (uRough < .001) { gl_FragColor = textureLod(tCube, N, 0.); return; }
        float a2 = uRough * uRough * uRough * uRough, w = 0.; vec3 up = abs(N.y) < .99 ? vec3(0., 1., 0.) : vec3(1., 0., 0.), t = normalize(cross(up, N)), b = cross(N, t), c = vec3(0.);
        for (int i = 0; i < uN; i++) { float x = (float(i) + .5) / float(uN), q = 1. / (1. - x + a2 * x), l = (1. - x - a2 * x) * q; if (l <= 0.) continue;
          float f = float(i) * 2.399963, s = sqrt(max(1. - l * l, 0.)); c += textureLod(tCube, N * l + (t * cos(f) + b * sin(f)) * s, max(log2(a2 * q) + uBias, 0.)).rgb * l; w += l; }
        gl_FragColor = vec4(c / w, 1.); }`, { tCube: { value: this.cube.texture }, uFace: { value: 0 }, uRough: { value: 0 }, uBias: { value: 0 }, uN: { value: 24 } })
  }

  /** Redraws one face. */
  face(i: number): void { this.draw.u.uFace.value = i; this.cube.texture.generateMipmaps = i === 5; this.draw.render(this.r, this.cube, i) }

  /** Reflections for three's materials: the texture for scene.environment. The same object for good, so no material has to be set up again. */
  reflections(): THREE.Texture { this.pmremRT ??= this.pmrem.fromCubemap(this.cube.texture as any); for (let i = 0; i < 6; i++) this.refine(i); return this.pmremRT.texture }

  /** Filters one face for all roughnesses. */
  refine(face: number): void {
    const t = this.pmremRT!, n = t.width, top = t.texture.mipmaps!.length - 1, f = this.filter.u, size = this.cube.width; f.uFace.value = face
    for (let l = 0; l <= top; l++) {
      const R = 1 - Math.sqrt(1 - l / top), N = l < 3 ? 24 : 40; f.uRough.value = R; f.uN.value = N; f.uBias.value = R > 0 ? Math.log2(size) + 0.5 * Math.log2(6 / (N * R ** 4)) + 0.5 : 0
      t.viewport.set(0, 0, n >> l, n >> l); this.filter.render(this.r, t, face, l)
    }
    t.viewport.set(0, 0, n, n)
  }

  /** Spherical harmonics of the sky. now = true waits for the GPU, false delivers a few frames later. */
  project(now: boolean, done: (sh: THREE.SphericalHarmonics3) => void): void {
    if (this.busy && !now) return
    const t = this.small, auto = this.r.autoClear; this.r.autoClear = false;      // clearing takes the whole strip, not the face
    for (let i = 0; i < 6; i++) { this.copy.u.uFace.value = i; t.viewport.set(i * S, 0, S, S); this.copy.render(this.r, t) } t.viewport.set(0, 0, S * 6, S); this.r.autoClear = auto
    this.r.setRenderTarget(null) // three restores the current target after reading, and cannot do that for a cube
    if (now) { this.r.readRenderTargetPixels(t, 0, 0, S * 6, S, this.buf); this.solve(); done(this.sh); return }
    this.busy = true
    void this.r.readRenderTargetPixelsAsync(t, 0, 0, S * 6, S, this.buf).then(() => { this.busy = false; this.solve(); done(this.sh) }, () => { this.busy = false })
  }

  private solve(): void {
    const c = this.sh.coefficients, basis = new Array(9).fill(0), d = new THREE.Vector3(), h = THREE.DataUtils.fromHalfFloat; let W = 0
    for (const v of c) v.set(0, 0, 0)
    const b = this.buf; for (let i = 0; i < 6; i++) for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
      const u = (x + 0.5) / S * 2 - 1, v = (y + 0.5) / S * 2 - 1, l = 1 + u * u + v * v, w = 4 / (Math.sqrt(l) * l), k = (y * S * 6 + i * S + x) * 4
      d.fromArray(DIR[i](u, v)).normalize(); THREE.SphericalHarmonics3.getBasisAt(d, basis); W += w
      const r = h(b[k]) * w, g = h(b[k + 1]) * w, q = h(b[k + 2]) * w
      for (let j = 0; j < 9; j++) { c[j].x += basis[j] * r; c[j].y += basis[j] * g; c[j].z += basis[j] * q }
    }
    for (const v of c) v.multiplyScalar(4 * Math.PI / W)
  }
}
