// Street lamps of the town at night: a point for the lamp itself, as bright as it would look from here, and a pool of light on the street.
import * as THREE from 'three'
import type { Ctx } from '../../core/types'

const COLOUR = /* glsl */`vec3 lampC(float k) { return k > .5 && k < 1.5 ? vec3(1., .5, .16) : k > 1.5 ? vec3(1., .86, .68) : vec3(1., .82, .6); }`
export interface TownLights { group: THREE.Group; update(ctx: Ctx): void }

export function townLights(ctx: Ctx, a: Float32Array): TownLights {
  const n = a.length / 6, group = new THREE.Group(); group.name = 'town-lights'; group.visible = false
  const uPix = { value: 1e-3 }, uOn = { value: 0 }, u = { uPix, uOn, uNits: ctx.globals.uNits, uSnow: ctx.globals.uSnow, uWet: ctx.globals.uWet }
  // the lamps
  const pos = new Float32Array(n * 3), dat = new Float32Array(n * 2)
  for (let i = 0; i < n; i++) { pos[i * 3] = a[i * 6]; pos[i * 3 + 1] = a[i * 6 + 1] + a[i * 6 + 3]; pos[i * 3 + 2] = a[i * 6 + 2]; dat[i * 2] = a[i * 6 + 4]; dat[i * 2 + 1] = (i * 0.754877666) % 1 }
  const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(pos, 3)); pg.setAttribute('aD', new THREE.BufferAttribute(dat, 2)); pg.computeBoundingSphere()
  const pm = new THREE.ShaderMaterial({
    uniforms: u, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, name: 'town-lamp',
    vertexShader: /* glsl */`attribute vec2 aD; uniform float uPix, uOn; varying vec3 vC; ${COLOUR}
      void main() {
        vec4 p = viewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * p; float d = max(length(p.xyz), 1.), own = .5 / (d * uPix), S = clamp(own, 2.2, 14.); gl_PointSize = S;
        float I = aD.x > 1.5 ? 420. : aD.x > .5 ? 260. : 190.; I *= .5 + aD.y;                       // candela towards someone looking down on it
        float A = .7854 * pow(S * d * uPix, 2.); vC = lampC(aD.x) * min(I / A, 6000.) * uOn * step(.03, aD.y);
      }`,
    fragmentShader: /* glsl */`uniform float uNits; varying vec3 vC; void main() { float r = length(gl_PointCoord - .5) * 2.; gl_FragColor = vec4(vC * uNits * smoothstep(1., .2, r) * 1.6, 1.); }`,
  })
  const pts = new THREE.Points(pg, pm); pts.renderOrder = 6; group.add(pts)
  // the pools
  const q = new THREE.InstancedBufferGeometry(); q.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, 0, -1, -1, 0, 1, 1, 0, 1, 1, 0, -1]), 3)); q.setIndex([0, 1, 2, 0, 2, 3]); q.instanceCount = n
  const at = new Float32Array(n * 4), kd = new Float32Array(n * 2); for (let i = 0; i < n; i++) { at[i * 4] = a[i * 6]; at[i * 4 + 1] = a[i * 6 + 1]; at[i * 4 + 2] = a[i * 6 + 2]; at[i * 4 + 3] = a[i * 6 + 5]; kd[i * 2] = a[i * 6 + 3]; kd[i * 2 + 1] = a[i * 6 + 4] }
  q.setAttribute('aAt', new THREE.InstancedBufferAttribute(at, 4)); q.setAttribute('aK', new THREE.InstancedBufferAttribute(kd, 2)); q.boundingSphere = pg.boundingSphere!.clone()
  const qm = new THREE.ShaderMaterial({
    uniforms: u, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, name: 'town-pool', polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -40,
    vertexShader: /* glsl */`attribute vec4 aAt; attribute vec2 aK; uniform float uOn, uPix; varying vec2 vP; varying vec3 vC; varying float vH; ${COLOUR}
      void main() {
        float R = aK.x * 2.6; vH = aK.x; vP = position.xz * R; float c = cos(aAt.w), s = sin(aAt.w); vec3 w = aAt.xyz + vec3(vP.x * c + vP.y * s, .22, -vP.x * s + vP.y * c); vec4 p = viewMatrix * vec4(w, 1.); gl_Position = projectionMatrix * p;
        float lm = aK.y > 1.5 ? 14000. : 5200.; vC = lampC(aK.y) * lm / 3.6 * uOn;                    // candela straight down
      }`,
    fragmentShader: /* glsl */`uniform float uNits, uSnow, uWet; varying vec2 vP; varying vec3 vC; varying float vH;
      void main() { vec2 q = vP - vec2(0., -1.5); q.x *= .72; float r2 = dot(q, q), h2 = vH * vH, E = vH / pow(h2 + r2, 1.5) * smoothstep(5.6 * h2, 1.2 * h2, r2); gl_FragColor = vec4(vC * E * mix(.085, .62, uSnow) * .3183 * uNits, 1.); }`,
  })
  const pools = new THREE.Mesh(q, qm); pools.renderOrder = 5; pools.frustumCulled = false; group.add(pools)
  const s = new THREE.Vector2()
  return {
    group,
    update(c) {
      const t = Math.min(1, Math.max(0, (c.globals.uNight.value - 0.22) / 0.2)); uOn.value = t; group.visible = t > 0.001
      if (group.visible) { c.renderer.getDrawingBufferSize(s); uPix.value = 2 * Math.tan(c.camera.fov * Math.PI / 360) / Math.max(1, s.y) }
    },
  }
}
