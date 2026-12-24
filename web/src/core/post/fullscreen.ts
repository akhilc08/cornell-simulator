// A full-screen pass: one triangle, one material. Rays, depth and position helpers shared by everything in post.
import * as THREE from 'three'

const tri = new THREE.BufferGeometry()
tri.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3))
const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1)

export const VERT = /* glsl */`varying vec2 vUv; void main(){ vUv = position.xy * .5 + .5; gl_Position = vec4(position.xy, 0., 1.); }`

/** Camera state for post passes. Fill once a frame with camUniforms.update(). */
export const DEPTH_GLSL = /* glsl */`
#ifndef FA_DEPTH
#define FA_DEPTH
uniform vec4 uProj;      // P00, P11, P20, P21
uniform vec4 uDepthK;    // x, y: view distance = y / (depth + x); z: 1 when depth is reversed (sky = 0); w: far
uniform mat3 uCamRot;    // view to world
uniform vec3 uCamPos;
bool isSky(float d) { return uDepthK.z > .5 ? d <= 0. : d >= 1.; }
/** Distance along the camera axis, metres. */
float viewDist(float d) { return isSky(d) ? uDepthK.w : uDepthK.y / (d + uDepthK.x); }
/** View-space ray with z = -1. */
vec3 viewRay(vec2 uv) { return vec3((uv * 2. - 1. + uProj.zw) / uProj.xy, -1.); }
vec3 worldRay(vec2 uv) { return uCamRot * viewRay(uv); }
#endif
`

export class CamUniforms {
  u = {
    uProj: { value: new THREE.Vector4() }, uDepthK: { value: new THREE.Vector4() }, uCamRot: { value: new THREE.Matrix3() }, uCamPos: { value: new THREE.Vector3() },
    uViewProj: { value: new THREE.Matrix4() }, uPrevViewProj: { value: new THREE.Matrix4() }, uPrevCamPos: { value: new THREE.Vector3() },
  }
  private first = true
  constructor(private reversed: boolean) {}
  update(c: THREE.PerspectiveCamera): void {
    const e = c.projectionMatrix.elements, u = this.u
    u.uPrevViewProj.value.copy(u.uViewProj.value); u.uPrevCamPos.value.copy(u.uCamPos.value)
    u.uProj.value.set(e[0], e[5], e[8], e[9])
    // Clip z = e10 * z + e14, w = -z. Depth is z/w (reversed, 0..1) or 0.5 * z/w + 0.5 (standard).
    if (this.reversed) u.uDepthK.value.set(e[10], e[14], 1, c.far); else u.uDepthK.value.set((e[10] - 1) * 0.5, e[14] * 0.5, 0, c.far)
    u.uCamRot.value.setFromMatrix4(c.matrixWorld); u.uCamPos.value.setFromMatrixPosition(c.matrixWorld)
    u.uViewProj.value.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse)
    if (this.first) { this.first = false; u.uPrevViewProj.value.copy(u.uViewProj.value); u.uPrevCamPos.value.copy(u.uCamPos.value) }
  }
}

export class Pass {
  mat: THREE.ShaderMaterial
  private scene = new THREE.Scene()
  constructor(public name: string, fragmentShader: string, uniforms: Record<string, THREE.IUniform>, o: Partial<THREE.ShaderMaterialParameters> = {}) {
    this.mat = new THREE.ShaderMaterial({ name, vertexShader: VERT, fragmentShader, uniforms, depthTest: false, depthWrite: false, toneMapped: false, blending: THREE.NoBlending, ...o })
    const m = new THREE.Mesh(tri, this.mat); m.frustumCulled = false; this.scene.add(m)
    this.scene.matrixWorldAutoUpdate = false
  }
  get u(): Record<string, THREE.IUniform> { return this.mat.uniforms }
  render(r: THREE.WebGLRenderer, target: THREE.WebGLRenderTarget | null, layer = 0, level = 0): void { r.setRenderTarget(target, layer, level); r.render(this.scene, cam) }
}

export function rt(w: number, h: number, o: THREE.RenderTargetOptions = {}): THREE.WebGLRenderTarget {
  return new THREE.WebGLRenderTarget(Math.max(1, w), Math.max(1, h), { type: THREE.HalfFloatType, depthBuffer: false, stencilBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false, ...o })
}

/** Colours without alpha in 32 bits a pixel: 11, 11 and 10 bit floats. Half the traffic of half floats. */
export const SMALL = { format: THREE.RGBFormat, type: THREE.UnsignedInt101111Type } as const
