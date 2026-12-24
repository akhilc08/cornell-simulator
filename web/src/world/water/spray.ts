// Spray and mist. Every point is a place where the simulated water strikes rock or pool and loses its energy; its strength is that loss.
// Splashes fly up on short arcs and fall back. Mist rises slowly and goes with the wind.
import * as THREE from 'three'
import type { Ctx } from '../../core/types'
import { WATER_SKY } from './glsl'
import type { Shared } from './open'

const VERT = /* glsl */`
#include <common>
#include <fa_light>
#include <fa_shadow>
attribute vec4 at; attribute vec3 go;   // x, y, z, strength; velocity east and south, random
uniform float uTime, uKind; uniform vec3 uWind; varying vec2 vUv; varying vec4 vC; varying float vR;
float h(float n) { return fract(sin(n * 127.1) * 43758.5453); }
void main(){
  float r = go.z, life = uKind < .5 ? .45 + .5 * h(r + 1.7) : 5. + 5. * h(r + 2.3), a = uTime / life + r * 17., k = fract(a), n = floor(a) + r * 91., s = at.w; vec3 P = at.xyz; float t = k * life, size, al;
  if (uKind < .5) {
    float an = h(n) * 6.2832, up = (1.1 + 2.3 * h(n + 3.1)) * sqrt(s), out_ = (.35 + 1.0 * h(n + 5.7)) * sqrt(s);
    P += vec3(cos(an) * out_ + go.x * .35, up, sin(an) * out_ + go.y * .35) * t + vec3(0., -4.9 * t * t, 0.); size = (.10 + .24 * h(n + 7.)) * (.6 + 1.4 * k) * (.6 + .5 * s); al = smoothstep(0., .12, k) * (1. - k) * .85;
  } else {
    P += vec3(h(n) - .5, .2 * h(n + 1.), h(n + 2.) - .5) * 1.6 + vec3(go.x * .25, .28 + .35 * h(n + 4.), go.y * .25) * t * exp(-t * .12) + uWind * vec3(.55, 0., .55) * t * smoothstep(0., .5, k); size = (1.1 + 2.6 * k) * (.7 + .5 * s); al = smoothstep(0., .25, k) * (1. - k) * .16 * min(s, 1.2);
  }
  vec4 v = viewMatrix * vec4(P, 1.); float d = -v.z, sn = sin(n * 7.), cs = cos(n * 7.); al *= smoothstep(.6, 2.2, d) * (1. - smoothstep(uKind < .5 ? 90. : 260., uKind < .5 ? 160. : 420., d));
  vec2 q = position.xy; v.xy += (uKind < .5 ? q : vec2(cs * q.x - sn * q.y, sn * q.x + cs * q.y)) * size; vUv = position.xy * .5 + .5; vR = fract(n * .37);
  vec3 V = normalize(cameraPosition - P); float mu = dot(-V, faKeyDir), ph = uKind < .5 ? .9 + .8 * pow(max(mu, 0.), 6.) : .55 + 3.2 * pow(max(mu, 0.), 10.) + .5 * max(mu, 0.);
  vC = vec4(vec3(.86) * RECIPROCAL_PI * (faAmbientLeaf(P + vec3(0., .5, 0.)) * 1.15 + faKeyE * faSunShadowFast(P) * ph * .8), al); gl_Position = al < .002 ? vec4(2., 2., 2., 1.) : projectionMatrix * v;
}`
const FRAG = /* glsl */`
uniform sampler2D uFoam, uNoise; uniform float uKind; varying vec2 vUv; varying vec4 vC; varying float vR;
void main(){ vec2 p = vUv * 2. - 1.; float r = dot(p, p); if (r > 1.) discard; float a;
  if (uKind < .5) { vec4 t = texture2D(uFoam, vUv * .16 + vec2(vR, fract(vR * 7.3))); a = smoothstep(.42, .8, t.g * .9 + t.a * .35) * (1. - r); a = max(a, (1. - r) * (1. - r) * .22); }
  else { float n = texture2D(uNoise, vUv * .33 + vec2(vR, fract(vR * 5.1))).r; a = (1. - r) * (1. - r) * smoothstep(.2, .75, n); }
  a *= vC.a; gl_FragColor = vec4(vC.rgb * a, a); }`

export class Spray {
  group = new THREE.Group()
  private parts: { mesh: THREE.Mesh; c: THREE.Vector3; r: number; far: number }[] = []
  constructor(ctx: Ctx, data: Float32Array, shared: Shared, foam: THREE.Texture) {
    this.group.name = 'spray'; const quad = new THREE.PlaneGeometry(2, 2), n = data.length / 6, cells = new Map<string, number[]>()
    for (let i = 0; i < n; i++) { const k = `${Math.floor(data[i * 6] / 40)}_${Math.floor(data[i * 6 + 2] / 40)}`; (cells.get(k) ?? cells.set(k, []).get(k)!).push(i) }
    const mats = [0, 1].map(k => ctx.shade(new THREE.ShaderMaterial({ name: k ? 'water-mist' : 'water-spray', vertexShader: VERT, fragmentShader: FRAG, transparent: true, depthWrite: false, toneMapped: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { uTime: ctx.globals.uTime, uWind: ctx.globals.uWind, uNoise: shared.uNoise, uFoam: { value: foam }, uKind: { value: k } } })))
    for (const list of cells.values()) for (const kind of [0, 1]) {
      const use = kind ? list.filter((_, i) => i % 7 === 0) : list; if (!use.length) continue
      const at = new Float32Array(use.length * 4), go = new Float32Array(use.length * 3), box = new THREE.Box3()
      use.forEach((i, j) => { const o = i * 6; at.set([data[o], data[o + 1], data[o + 2], data[o + 3]], j * 4); go.set([data[o + 4], data[o + 5], Math.abs(Math.sin(i * 12.9898) * 43758.5453) % 1], j * 3); box.expandByPoint(new THREE.Vector3(data[o], data[o + 1], data[o + 2])) })
      const g = new THREE.InstancedBufferGeometry(); g.index = quad.index; g.setAttribute('position', quad.getAttribute('position')); g.setAttribute('at', new THREE.InstancedBufferAttribute(at, 4)); g.setAttribute('go', new THREE.InstancedBufferAttribute(go, 3)); g.instanceCount = use.length
      box.expandByScalar(kind ? 9 : 2); g.boundingBox = box; g.boundingSphere = box.getBoundingSphere(new THREE.Sphere())
      const m = new THREE.Mesh(g, mats[kind]); m.name = kind ? 'mist' : 'spray'; m.renderOrder = 70 + kind; this.group.add(m); this.parts.push({ mesh: m, c: g.boundingSphere.center, r: g.boundingSphere.radius, far: kind ? 420 : 160 })
    }
  }
  update(ctx: Ctx): void { const w = ctx.globals.uSeason.value.w; for (const p of this.parts) p.mesh.visible = p.c.distanceTo(ctx.camera.position) - p.r < p.far && w < 0.97 }
}
