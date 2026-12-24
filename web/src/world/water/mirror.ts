// The world upside down: draws the scene as the water sees it, for the one calm surface that matters most in this view.
import * as THREE from 'three'
import type { Ctx } from '../../core/types'

export class Mirror {
  rt: THREE.WebGLRenderTarget
  /** World position to texture coordinates (divide by w). Valid for points in the real world, seen by the mirrored eye. */
  matrix = new THREE.Matrix4()
  /** 0 = nothing drawn yet or switched off. */
  on = 0
  y = 0
  private cam = new THREE.PerspectiveCamera()
  private size = new THREE.Vector2()

  constructor(private ctx: Ctx, public scale = 0.5) {
    this.rt = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, depthBuffer: true, samples: 0 })
    this.rt.texture.name = 'water-mirror'
  }

  /** `hide`: things that must not appear in the mirror (the water itself, fine things that cost much and show little). */
  render(y: number, hide: THREE.Object3D[]): void {
    const { renderer: r, camera, scene } = this.ctx, c = this.cam as any
    r.getDrawingBufferSize(this.size); const w = Math.max(8, Math.round(this.size.x * this.scale)), h = Math.max(8, Math.round(this.size.y * this.scale))
    if (this.rt.width !== w || this.rt.height !== h) this.rt.setSize(w, h)
    this.y = y; this.on = 1
    // Reflect the eye in the plane, then flip x so that the frame stays right-handed.
    const S = new THREE.Matrix4().set(1, 0, 0, 0, 0, -1, 0, 2 * y, 0, 0, 1, 0, 0, 0, 0, 1), F = new THREE.Matrix4().makeScale(-1, 1, 1)
    camera.updateMatrixWorld(); c.matrixAutoUpdate = c.matrixWorldAutoUpdate = false
    c.matrixWorld.copy(S).multiply(camera.matrixWorld).multiply(F); c.matrixWorldInverse.copy(c.matrixWorld).invert(); c.position.setFromMatrixPosition(c.matrixWorld); c.quaternion.setFromRotationMatrix(c.matrixWorld)
    c.fov = camera.fov; c.aspect = camera.aspect; c.near = camera.near; c.far = camera.far; c._reversedDepth = (camera as any).reversedDepth
    const P = c.projectionMatrix as THREE.Matrix4; P.copy(camera.projectionMatrix); P.elements[8] *= -1; P.elements[12] *= -1
    this.matrix.set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1).multiply(P).multiply(c.matrixWorldInverse)
    // Cut away everything under water: the near plane becomes the water itself (after Lengyel), for reversed or normal depth.
    const n = new THREE.Vector4(0, 1, 0, -(y - 0.03)).applyMatrix4(new THREE.Matrix4().copy(c.matrixWorld).transpose()), rev = !!c._reversedDepth, e = P.elements
    const q = new THREE.Vector4(Math.sign(n.x), Math.sign(n.y), rev ? 0 : 1, 1).applyMatrix4(new THREE.Matrix4().copy(P).invert()), k = (rev ? 1 : 2) / n.dot(q)
    // Clip rows: reversed keeps w - z >= 0 at the plane and z = 0 far away, normal keeps z + w >= 0.
    for (let i = 0; i < 4; i++) { const v = n.getComponent(i) * k, row4 = e[3 + i * 4]; e[2 + i * 4] = rev ? row4 - v : v - row4 }
    c.projectionMatrixInverse.copy(P).invert()
    const was = hide.map(o => o.visible); hide.forEach(o => { o.visible = false })
    const old = r.getRenderTarget(), sh = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false
    r.setRenderTarget(this.rt); r.state.buffers.depth.setMask(true); r.clear(); r.render(scene, c)
    r.shadowMap.autoUpdate = sh; r.setRenderTarget(old); hide.forEach((o, i) => { o.visible = was[i] })
  }
}
