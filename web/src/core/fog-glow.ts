// The clock tower in fog. Its dials and belfry are many times brighter than the picture shows of them, so where fog lets only a tenth through they still show, and the fog
// around them glows. One light only: world/heroes/lights.ts says where and how bright, pipeline.ts adds the glow after the air. Costs nothing without fog and by day.
import * as THREE from 'three'

export const FOG_GLOW = {
  /** Middle of the light in the scene, and its colour in the picture's own unit. Black: no light. */
  at: new THREE.Vector3(), color: new THREE.Color(0, 0, 0),
  /** Share of light that reaches the eye through the fog, as of the last picture. */
  through: 1,
}
export const FOG_GLOW_UNIFORMS = { uFogGlowP: { value: new THREE.Vector4() }, uFogGlowC: { value: new THREE.Color() } }

/** Before the air pass. haze: sky-air's uHaze, mist: 0..1. */
export function updateFogGlow(eye: THREE.Vector3, haze: THREE.Vector4, mist: number): void {
  const g = FOG_GLOW, u = FOG_GLOW_UNIFORMS, D = eye.distanceTo(g.at), mid = (eye.y + g.at.y) / 2, s = haze.x * Math.exp(-(mid - haze.z) / haze.y) + 0.0035 * mist
  g.through = Math.exp(-s * D); const thick = THREE.MathUtils.smoothstep(s, 0.0004, 0.009), on = g.color.r > 0 && thick > 0.01
  u.uFogGlowP.value.set(g.at.x, g.at.y, g.at.z, on ? 5 + 7 * thick : 0); if (on) u.uFogGlowC.value.copy(g.color).multiplyScalar(0.5 * Math.min(1, D / 120) * thick * g.through ** 0.45)
}

export const FOG_GLOW_GLSL = /* glsl */`
uniform vec4 uFogGlowP; uniform vec3 uFogGlowC;   // w: size of the glow in metres, 0 = none
/** d: direction of the pixel, L: metres to what it shows. */
vec3 fogGlow(vec3 eye, vec3 d, float L) {
  if (uFogGlowP.w <= 0.) return vec3(0.); vec3 q = uFogGlowP.xyz - eye; float b = dot(q, d); if (b <= 0.) return vec3(0.);
  q -= d * b; float r = dot(q, q) / (uFogGlowP.w * uFogGlowP.w); return uFogGlowC * smoothstep(-14., -2., L - b) / ((1. + r) * sqrt(1. + r));
}
`
