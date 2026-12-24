// Rain and snow in the air. Drops and flakes fill a box that travels with the camera and wrap round at its walls, so they never run out and never jump.
// Everything moves in the vertex shader. Farther rain and snow is drawn as curtains in the air pass (FALL_GLSL), and beyond that it is haze.
import * as THREE from 'three'
import type { Globals } from './types'

export class Fall {
  group = new THREE.Group()
  private rain: THREE.Mesh
  private snow: THREE.Mesh
  private u: Record<string, THREE.IUniform>
  constructor(g: Globals, private drops = 16000, private flakes = 14000) {
    const any = g as any
    this.u = { uTime: g.uTime, uWind: g.uWind, uSkyE: g.uSkyE, uSunE: g.uSunE, uMoonE: any.uMoonE, uSunDir: g.uSunDir, uFall: { value: 0 }, uFlake: { value: 1 }, uFrame: { value: 1 / 50 }, uPixel: { value: 1e-3 }, uEye: { value: new THREE.Vector3() }, uBox: { value: 1 } }
    const quad = (n: number) => { const b = new THREE.InstancedBufferGeometry(); b.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); b.setIndex([0, 1, 2, 0, 2, 3]); const s = new Float32Array(n * 4); let x = 12345; const r = () => (x = (x * 1103515245 + 12345) % 2147483648) / 2147483648; for (let i = 0; i < s.length; i++) s[i] = r(); b.setAttribute('seed', new THREE.InstancedBufferAttribute(s, 4)); b.instanceCount = n; return b }
    const head = /* glsl */`attribute vec4 seed; varying vec2 vP; varying float vA; uniform float uTime, uFall, uPixel, uFrame; uniform vec3 uWind, uEye;`
    const mat = (name: string, vs: string, fs: string) => new THREE.ShaderMaterial({ name, uniforms: this.u, transparent: true, depthWrite: false, toneMapped: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, vertexShader: `#include <common>\n${head}\n${vs}`, fragmentShader: `varying vec2 vP; varying float vA; uniform vec3 uSkyE, uSunE, uMoonE; uniform float uFlake; ${fs}` })
    this.rain = new THREE.Mesh(quad(drops), mat('rain', /* glsl */`
      void main(){ const vec3 B = vec3(26., 15., 26.); float sp = 7.5 + 2.5 * seed.w; vec3 v = vec3(uWind.x * 3.2, -sp, uWind.z * 3.2);
        vec3 p = mod(seed.xyz * B + v * uTime - uEye, B) - B * .5; float r = length(p); vec3 w = uEye + p, s = v * .019;      // what a shutter of 1/50 s smears it to
        vec4 a = viewMatrix * vec4(w, 1.), b = viewMatrix * vec4(w + s, 1.); vec2 d = normalize(b.xy / -b.z - a.xy / -a.z + 1e-6), n = vec2(-d.y, d.x);
        float z = -a.z, thick = max(.0011, uPixel * z * .62); a.xyz = mix(a.xyz, b.xyz, position.y * .5 + .5); a.xy += n * position.x * thick;
        vP = position.xy; vA = step(seed.w * .999, uFall) * .0011 / thick * smoothstep(.35, 1.3, z) * (1. - smoothstep(10., 13., r)); gl_Position = vA > 0. ? projectionMatrix * a : vec4(2., 2., 2., 1.); }`,
      // A drop shows the sky behind and above it, upside down: a little brighter than the mean of what surrounds it.
      `void main(){ float e = (1. - vP.x * vP.x) * (1. - vP.y * vP.y * vP.y * vP.y), a = vA * e * .62; gl_FragColor = vec4((uSkyE * .42 + (uSunE + uMoonE) * .06) * a, a * .45); }`))
    this.snow = new THREE.Mesh(quad(flakes), mat('snow', /* glsl */`
      void main(){ const vec3 B = vec3(30., 17., 30.); float sp = .8 + .7 * seed.w, t = uTime; vec3 v = vec3(uWind.x * 1.6, -sp, uWind.z * 1.6);
        vec3 q = seed.xyz * B + v * t; q.xz += vec2(sin(t * (.7 + seed.w) + seed.x * 40.), cos(t * (.6 + seed.y) + seed.z * 40.)) * (.25 + .35 * seed.y); q.x += .8 * sin(q.y * .35 + t * .4); q.z += .8 * cos(q.y * .3 + t * .33);
        vec3 p = mod(q - uEye, B) - B * .5; float r = length(p); vec3 o = v; o.xz += vec2(cos(t * (.7 + seed.w) + seed.x * 40.) * (.7 + seed.w), -sin(t * (.6 + seed.y) + seed.z * 40.) * (.6 + seed.y)) * (.25 + .35 * seed.y);
        vec4 a = viewMatrix * vec4(uEye + p, 1.); vec2 way = (viewMatrix * vec4(o * uFrame, 0.)).xy * .5; float z = -a.z, size = mix(.0022, .0062, seed.w * seed.w), blur = .0016 * abs(1. / max(z, .05) - .12) * z * 3.;   // out of focus close by
        float s = max(size + blur, uPixel * z * .75); float len = length(way); vec2 e = len > 1e-5 ? way / len : vec2(0., 1.); a.xy += e * position.y * (s + len) + vec2(-e.y, e.x) * position.x * s; vP = position.xy; vA = step(fract(seed.w * 7.7), uFall) * min((size * size * 1.6) / (s * (s + len)), 1.) * smoothstep(.25, .9, z) * (1. - smoothstep(12., 15., r)); gl_Position = vA > 0.002 ? projectionMatrix * a : vec4(2., 2., 2., 1.); }`,
      `void main(){ float d = dot(vP, vP); if (d > 1.) discard; float a = vA * (1. - smoothstep(.45, 1., d)); gl_FragColor = vec4((uSkyE * uFlake * .34 + (uSunE + uMoonE) * .16) * a, a); }`))
    for (const m of [this.rain, this.snow]) { m.frustumCulled = false; m.renderOrder = 1010; m.visible = false; m.raycast = () => {}; this.group.add(m) }
    this.group.name = 'fall'
  }
  update(eye: THREE.Vector3, rain: number, snow: number, pixel: number, flake = 1): void { this.u.uFlake.value = flake;
    this.u.uEye.value.copy(eye); this.u.uPixel.value = pixel; this.u.uFall.value = Math.max(rain, snow); this.rain.visible = rain > 0.01; this.snow.visible = snow > 0.01
    if (this.rain.visible && this.snow.visible) { const r = rain >= snow; this.rain.visible = r; this.snow.visible = !r }
  }
}

/** Curtains of rain or snow between 14 and 120 metres, for the air pass. x: rain, y: snow. */
export const FALL_GLSL = /* glsl */`
uniform vec2 uFalling; uniform vec3 uFallLight; uniform float uFallTime; uniform vec2 uFallWind;
float fallHash(vec2 p) { vec3 q = fract(vec3(p.xyx) * vec3(.1031, .1030, .0973)); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
vec3 fallOver(vec3 c, vec3 d, float dist) {
  if (uFalling.x + uFalling.y <= .01) return c; float az = atan(d.z, d.x), up = d.y / max(length(d.xz), .2), snow = step(uFalling.x, uFalling.y), k = max(uFalling.x, uFalling.y), sum = 0.;
  for (int i = 0; i < 4; i++) { float D = 15. * pow(1.9, float(i)); if (dist < D) break; float n = floor(6.2831853 * D / mix(.09, .22, snow)), cell = mix(1.5, .22, snow);
    vec2 q = vec2(az / 6.2831853 * n, up * D / cell); float sp = mix(8.2, 1.1, snow) / cell; q.x += uFallWind.x * (snow > .5 ? uFallTime * 1.5 / .22 : up * D * 1.4); float col = floor(q.x), h = fallHash(vec2(col, float(i) * 17.)); q.y += uFallTime * sp * (.85 + .3 * h) + h * 57.;
    vec2 id = vec2(col, floor(q.y)), f = fract(q); float e = fallHash(id + float(i) * 31.); vec2 o = vec2(.25 + .5 * fallHash(id + 3.), .3 + .4 * fallHash(id + 7.));
    float s = snow > .5 ? 1. - smoothstep(.05, .2, length((f - o) * vec2(1., 1.))) : (1. - smoothstep(.0, .09, abs(f.x - o.x))) * smoothstep(0., .1, f.y) * (1. - smoothstep(.16, .34, f.y)); sum += s * step(e, k * mix(.5, .34, snow)) * mix(.11, .5, snow) / (1. + .5 * float(i)); }
  float a = min(sum, .8) * mix(.55, 1., snow); return mix(c, uFallLight, a);
}
`
