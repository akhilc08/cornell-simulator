// People throw a soft shadow by lamplight: a flat dark shape per person and lamp, away from the lamp, multiplied over the ground. By day it is not there.
import * as THREE from 'three'
import type { Ctx } from '../../core/types'
import { lamps } from '../../core/lamps'

const MAX = 24
export class LampShadow {
  private mesh: THREE.Mesh; private at: THREE.InstancedBufferAttribute; private way: THREE.InstancedBufferAttribute; private how: THREE.InstancedBufferAttribute; private n = 0; private open = 0; private hit = [{ x: 0, y: 0, z: 0, e: 0 }, { x: 0, y: 0, z: 0, e: 0 }]
  constructor(private ctx: Ctx, to: THREE.Object3D) {
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3])
    const a = () => { const b = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4); b.setUsage(THREE.DynamicDrawUsage); return b }
    g.setAttribute('sAt', this.at = a()); g.setAttribute('sWay', this.way = a()); g.setAttribute('sHow', this.how = a()); g.instanceCount = 0
    // sAt: foot, strength. sWay: way to the end of the shadow (x, y, z), distance to the lamp. sHow: height of the lamp and of the person.
    const m = new THREE.ShaderMaterial({ name: 'lamp-shadow', transparent: true, depthWrite: false, toneMapped: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.ZeroFactor, blendDst: THREE.SrcColorFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
      vertexShader: `attribute vec4 sAt, sWay, sHow; varying vec2 vS; varying vec4 vH; varying float vLen;
        void main(){ vLen = length(sWay.xz); vec2 d = sWay.xz / max(vLen, 1e-3), n = vec2(-d.y, d.x); float w = .75 * sHow.x / max(sHow.x - sHow.y, .5), s = mix(-.35, vLen + .3, position.y);
          vec3 p = sAt.xyz + vec3(d.x * s + n.x * position.x * w, sWay.y * clamp(s / max(vLen, .1), 0., 1.) + .02, d.y * s + n.y * position.x * w); vS = vec2(position.x * w, s); vH = vec4(sAt.w, sWay.w, sHow.xy);
          vec4 v = viewMatrix * vec4(p, 1.); v.xyz *= .994; gl_Position = projectionMatrix * v; }`,
      fragmentShader: `varying vec2 vS; varying vec4 vH; varying float vLen;
        void main(){ float s = vS.y, D = max(vH.y, .15), y = vH.z * max(s, 0.) / (D + max(s, 0.)), t = y / vH.w, grow = (D + max(s, 0.)) / D;      // which height of the body stands before the lamp here, and how much larger it is thrown
          float half_ = (t < .5 ? mix(.15, .19, t * 2.) : t < .8 ? .25 : mix(.25, .1, smoothstep(.8, .87, t))) * grow, soft = .05 + .1 * y * grow * .6 + .02 * s;
          float a = (1. - smoothstep(half_ - soft, half_ + soft, abs(vS.x))) * (1. - smoothstep(.93, 1.04, t)) * smoothstep(-.3, .05, s) * (1. - smoothstep(vLen * .55, vLen + .25, s));
          gl_FragColor = vec4(1. - vH.x * a * vec3(1., .92, .75), 1.); }` })
    const o = this.mesh = new THREE.Mesh(g, m); o.name = 'lamp-shadow'; o.frustumCulled = false; o.renderOrder = 1; o.visible = false; o.raycast = () => {}; to.add(o)
  }
  begin(): void { this.n = 0; const g = this.ctx.globals; this.open = g.uSkyE.value.g + ((g as any).uMoonE?.value.g ?? 0) * Math.max(0, g.uMoonDir.value.y) + g.uSunE.value.g * Math.max(0, g.uSunDir.value.y) }
  /** x, y, z: where they stand. h: how tall they are as they stand or sit. */
  add(x: number, y: number, z: number, h: number, fade: number): void {
    const rest = lamps.strongest(x, y, z, this.hit, this.open); if (!rest) return
    for (const l of this.hit) {
      const H = l.y - y; if (l.e <= 0 || H < h + .35 || this.n >= MAX) continue
      const k = l.e / rest * fade; if (k < .05) continue
      const dx = x - l.x, dz = z - l.z, D = Math.hypot(dx, dz), len = Math.min(4.5, D * h / (H - h)), q = 1 / Math.max(D, .05), ex = dx * q * len, ez = dz * q * len, dy = this.ctx.heightAt(x + ex, z + ez, y + 1) - y; if (Math.abs(dy) > .6) continue      // steps, a wall: no level ground to fall on
      const i = this.n++; this.at.setXYZW(i, x, y, z, Math.min(.85, k)); this.way.setXYZW(i, ex, dy, ez, D); this.how.setXYZW(i, H, h, 0, 0)
    }
  }
  end(): void { const g = this.mesh.geometry as THREE.InstancedBufferGeometry; g.instanceCount = this.n; this.mesh.visible = this.n > 0; if (this.n) this.at.needsUpdate = this.way.needsUpdate = this.how.needsUpdate = true }
}
