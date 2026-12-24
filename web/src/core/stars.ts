// The night sky: 9,096 real stars, four planets and the moon as they stand over Ithaca at that minute.
import * as THREE from 'three'
import { Body, Equator, Horizon, Illumination, Observer, RotateVector, RotationAxis, Rotation_EQJ_HOR, type RotationMatrix, type Vector } from 'astronomy-engine'
import { HEIGHT, LAT, LON } from './time'
import { SKY_GLSL } from './sky-air'

const here = new Observer(LAT, LON, HEIGHT)
/** astronomy-engine's horizontal frame is x north, y west, z up. Ours: x east, y up, z south. */
const toScene = (v: { x: number; y: number; z: number }, o = new THREE.Vector3()) => o.set(-v.y, v.z, -v.x)

export const MOON_GLSL = /* glsl */`
uniform vec3 uMoonRight, uMoonUp;
float moonHash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float moonNoise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(moonHash(i), moonHash(i + vec2(1, 0)), f.x), mix(moonHash(i + vec2(0, 1)), moonHash(i + vec2(1, 1)), f.x), f.y); }
float moonSea(vec2 q, vec4 m) { vec2 d = (q - m.xy) / m.zw; return 1. - smoothstep(.75, 1.15, length(d)); }
/** Reflectance of the moon at a point of its disc, x to the right and y to its north, radius 1. Seas and bright craters stand where they do. */
float moonFace(vec2 p) {
  float z = sqrt(max(1. - dot(p, p), 0.)); vec2 q = vec2(atan(p.x, z), asin(clamp(p.y, -1., 1.))) * 57.2958;
  vec2 w = q + (vec2(moonNoise(q * .11), moonNoise(q * .11 + 40.)) - .5) * 11. + (vec2(moonNoise(q * .3), moonNoise(q * .3 + 9.)) - .5) * 5.;
  float s = max(moonSea(w, vec4(59, 17, 9, 7)), moonSea(w, vec4(17.5, 28, 11, 10))); s = max(s, moonSea(w, vec4(31, 8.5, 15, 11))); s = max(s, moonSea(w, vec4(51, -8, 9, 14))); s = max(s, moonSea(w, vec4(35, -15, 6, 6)));
  s = max(s, moonSea(w, vec4(-16, 33, 21, 17))); s = max(s, moonSea(w, vec4(-55, 20, 17, 28))); s = max(s, moonSea(w, vec4(-39, -24, 7, 7))); s = max(s, moonSea(w, vec4(-17, -20, 13, 10))); s = max(s, moonSea(w, vec4(-32, 4, 14, 10))); s = max(s, .7 * moonSea(w, vec4(0, 56, 42, 4.5))); s = max(s, .7 * moonSea(w, vec4(4, 13, 6, 5)));
  float a = mix(1., .52, s * (.85 + .3 * moonNoise(q * .5))) * (.9 + .2 * moonNoise(q * .22));
  vec2 t = q - vec2(-11, -43); float r = length(t); a += .35 * exp(-r * .22) + .16 * exp(-r * .03) * pow(.5 + .5 * sin(atan(t.y, t.x) * 9. + 2. * moonNoise(t * .1)), 6.);
  a += .3 * exp(-length(q - vec2(-20, 10)) * .3) + .22 * exp(-length(q - vec2(-38, 8)) * .4) + .3 * exp(-length(q - vec2(-47, 24)) * .6);
  return a;
}
/** Light of the moon in direction d, given its direction, the sun's, and the brightness of its full face. */
vec3 moonDisc(vec3 d, vec3 m, vec3 sun, vec3 full, float px) {
  const float R = .00452; vec2 p = vec2(dot(d, uMoonRight), dot(d, uMoonUp)) / R; float r = length(p); if (r > 1. + px / R || dot(d, m) < 0.) return vec3(0.);
  vec2 c = p / max(r, 1.); float z = sqrt(max(1. - dot(c, c), 0.)); vec3 n = uMoonRight * c.x + uMoonUp * c.y - m * z;
  float l = dot(n, sun), lit = smoothstep(-.02, .12, l) * mix(1., sqrt(max(l, 0.)), .45);
  return full * (moonFace(c) * lit + .0025 * vec3(.6, .8, 1.3)) * (1. - smoothstep(1. - px / R, 1. + px / R, r));
}
`

const PLANETS: [Body, number, number, number][] = [[Body.Venus, 1, 0.97, 0.88], [Body.Jupiter, 1, 0.93, 0.82], [Body.Mars, 1, 0.62, 0.4], [Body.Saturn, 1, 0.9, 0.7]]

export class Stars {
  points: THREE.Points
  uniforms = { uMoonRight: { value: new THREE.Vector3(1, 0, 0) }, uMoonUp: { value: new THREE.Vector3(0, 1, 0) } }
  private rot = { value: new THREE.Matrix3() }
  private gain = { value: 1 }
  private pixel = { value: 1e-3 }
  private geo = new THREE.BufferGeometry()
  private count = 0
  private at = 0

  constructor(sky: Record<string, THREE.IUniform>, time: THREE.IUniform) {
    const mat = new THREE.ShaderMaterial({
      name: 'stars', transparent: true, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, depthWrite: false, depthTest: true, toneMapped: false,
      uniforms: { ...sky, uStarRot: this.rot, uStarGain: this.gain, uStarPixel: this.pixel, uTime: time },
      vertexShader: /* glsl */`#include <common>
        ${SKY_GLSL}
        attribute vec4 star; varying vec3 vC; uniform mat3 uStarRot; uniform float uStarGain, uStarPixel, uFarZ, uTime;
        void main(){ vec3 d = position; if (star.w >= 0.) d = uStarRot * d; vec4 v = projectionMatrix * vec4(mat3(viewMatrix) * d, 1.);
          float h = max(d.y, 0.), T = exp(-.28 / (h + .06)) * step(0., d.y); if (uCloudsOn > 0.) T *= max(cloudsAt(d).b, 0.); T *= cirrusAt(d, 0.).y;
          float s = 2.3, tw = 1. + .35 * exp(-h * 3.) * sin(uTime * (7. + 5. * fract(star.w * 7.3)) + star.w * 40.);
          vC = star.rgb * uStarGain * T * tw / (uStarPixel * uStarPixel * s * s * .55); if (max(vC.r, vC.b) < 2e-4 || v.w <= 0.) v = vec4(2., 2., 2., 1.);
          gl_Position = vec4(v.xy / v.w, uFarZ, 1.); gl_PointSize = s; }`,
      fragmentShader: `varying vec3 vC; void main(){ vec2 p = gl_PointCoord * 2. - 1.; gl_FragColor = vec4(min(vC * exp(-dot(p, p) * 2.2), vec3(60.)), 1.); }`,
    })
    this.points = new THREE.Points(this.geo, mat); this.points.frustumCulled = false; this.points.renderOrder = 1001; this.points.visible = false; this.points.name = 'stars'; this.points.raycast = () => {}
  }

  async load(url = '/lib/atmosphere/stars.bin'): Promise<void> {
    const r = await fetch(url); if (!r.ok) throw new Error(url + ': ' + r.status)
    const b = new DataView(await r.arrayBuffer()), n = b.byteLength / 10, N = n + PLANETS.length, pos = new Float32Array(N * 3), col = new Float32Array(N * 4)
    for (let i = 0; i < n; i++) {
      const o = i * 10; pos.set([b.getInt16(o, true) / 32767, b.getInt16(o + 2, true) / 32767, b.getInt16(o + 4, true) / 32767], i * 3)
      const E = this.lux(b.getUint8(o + 6) / 255 * 10 - 2), c = [b.getUint8(o + 7), b.getUint8(o + 8), b.getUint8(o + 9)].map(x => (x / 255) ** 1.6), l = c[0] * 0.2126 + c[1] * 0.7152 + c[2] * 0.0722 || 1
      col.set([c[0] / l * E, c[1] / l * E, c[2] / l * E, (i % 997) / 997], i * 4)
    }
    this.count = n; this.geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); this.geo.setAttribute('star', new THREE.BufferAttribute(col, 4)); this.at = 0
  }
  /** Illuminance of a star in our unit (30,000 lux), from its magnitude. Lifted and evened out, as a long exposure would show them. */
  private lux(mag: number): number { return 14 * 2.54e-6 * 10 ** (-0.31 * mag) / 30000 }

  /** `pixel`: radians per pixel at the middle of the picture. */
  update(date: Date, pre: number, pixel: number, sunY: number, moon: THREE.Vector3): void {
    this.gain.value = pre; this.pixel.value = pixel; this.points.visible = this.count > 0 && sunY < -0.08
    if (Math.abs(date.getTime() - this.at) < 20000) return
    this.at = date.getTime(); const R: RotationMatrix = Rotation_EQJ_HOR(date, here), m = R.rot, e = this.rot.value
    // Columns of m act on (x, y, z): out_j = sum_i m[i][j] v_i. Then our axes: x = -y', y = z', z = -x'.
    e.set(-m[0][1], -m[1][1], -m[2][1], m[0][2], m[1][2], m[2][2], -m[0][0], -m[1][0], -m[2][0])
    const up = toScene(RotateVector(R, RotationAxis(Body.Moon, date).north as Vector)); this.uniforms.uMoonUp.value.copy(up).addScaledVector(moon, -up.dot(moon)).normalize(); this.uniforms.uMoonRight.value.crossVectors(moon, this.uniforms.uMoonUp.value).normalize()
    if (!this.count) return
    const p = this.geo.getAttribute('position') as THREE.BufferAttribute, c = this.geo.getAttribute('star') as THREE.BufferAttribute
    PLANETS.forEach(([b, r, g, q], i) => {
      const k = Equator(b, date, here, true, true), h = Horizon(date, here, k.ra, k.dec, 'normal'), a = THREE.MathUtils.degToRad(h.azimuth), t = THREE.MathUtils.degToRad(h.altitude), E = this.lux(Illumination(b, date).mag), l = r * 0.2126 + g * 0.7152 + q * 0.0722
      p.setXYZ(this.count + i, Math.sin(a) * Math.cos(t), Math.sin(t), -Math.cos(a) * Math.cos(t)); c.setXYZW(this.count + i, r / l * E, g / l * E, q / l * E, -0.01 - i * 0.1)
    }); p.needsUpdate = c.needsUpdate = true
  }
}
