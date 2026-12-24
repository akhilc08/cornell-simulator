// What the ground and the grass agree on, so that nobody can see where the real blades end.
// The terrain imports this file and calls three things. grass.ts drives the uniforms. See docs/notes/grass.md.
import * as THREE from 'three'

/** Every terrain mesh that can carry grass: mesh.layers.enable(GROUND_LAYER). grass.ts photographs this layer from straight above to learn colour, cover and height. */
export const GROUND_LAYER = 10

/** Shared by reference: Object.assign(shader.uniforms, grassGroundUniforms). */
export const grassGroundUniforms = {
  /** 1 while the picture from above is taken: write vec4(albedo, cover) and return. */
  uGroundOut: { value: 0 },
  /** x, z of the eye; metres to where the thick blades end; 0..1 how much of all this is active */
  uGrassEye: { value: new THREE.Vector4(0, 0, 8, 0) },
  /** 0..1 how clearly the mower's bands show */
  uMow: { value: 0 },
  /** 0..1 how much the lawn is a dead mat pressed flat by snow: dull, light, hardly any dark between the blades */
  uMat: { value: 0 },
}

/**
 * GLSL for the terrain's fragment shader. All vectors in world space and unit length: N smooth normal of the ground, V to the eye, L to the sun.
 *   vec3 grassGround(vec3 albedo, float cover, vec3 P, vec3 V, vec3 L)   albedo to go on with: darker between real blades close to the eye
 *   vec3 grassDirect(vec3 albedo, vec3 N, vec3 V, vec3 L)                 light a stand of blades sends back, instead of albedo * max(dot(N, L), 0.)
 *   vec3 grassAmbient(vec3 albedo, vec3 N, vec3 V)                        the same for light from the sky, instead of albedo
 * A lawn is not a flat green sheet. Blades catch the low sun that slides over bare ground, their tips hide the dark between them when seen from the side,
 * and light comes through them from behind. The law of a leafy canopy (Lommel-Seeliger with two-sided leaves) says how much: about twice as bright from eye
 * height as from above, four times at sunset, yellower against the sun. Its value from straight above with the sun halfway up is exactly the albedo.
 */
/** The mower's bands: a deck wide, each laid over the way it was driven. Returns which way the blades lean, length 0..1. Used by blades and ground alike. */
export const MOW_GLSL = /* glsl */`
#ifndef FA_MOW
#define FA_MOW
uniform float uMow;
vec2 grassMow(vec2 p) {
  vec2 q = p + 5. * vec2(sin(p.y * .021 + 1.), sin(p.x * .017)); const vec2 d = vec2(.809, -.588); float v = dot(q, vec2(-d.y, d.x)) / 1.75;
  float fresh = smoothstep(-.35, .55, sin(p.x * .043 + sin(p.y * .031) * 1.7) + .5 * sin(p.y * .057 + 2.)); return d * clamp(sin(v * 3.14159) * 3.5, -1., 1.) * uMow * (.35 + .65 * fresh);
}
#endif
`
/** How a stand of grass sends light back. Used by the ground, and by blades far enough away to be part of it. Needs uMat. */
export const GRASS_LIGHT_GLSL = /* glsl */`
#ifndef FA_GRASS_LIGHT
#define FA_GRASS_LIGHT
float grassPhase(float c) { c = clamp(c, -1., 1.); return (sqrt(1. - c * c) + (3.14159 - acos(c)) * c) * .31831; }
vec3 grassDirect(vec3 albedo, vec3 N, vec3 V, vec3 L) {
  float m0 = dot(N, L), mv = max(dot(N, V), 0.), c = dot(V, L), lit = smoothstep(-.02, .06, m0); m0 = max(m0, 0.);
  vec3 through = albedo * vec3(.92, .86, .30);
  return mix(1., .6, uMat) * lit * m0 * (1.36 * (albedo * grassPhase(c) * (1. + .3 * smoothstep(.93, 1., c)) + through * grassPhase(-c)) / .79 / (m0 + mv + .06) * (1.12 - .3 * m0 * m0) + albedo * .2);
}
vec3 grassAmbient(vec3 albedo, vec3 N, vec3 V) { float g = 1. - max(dot(N, V), 0.); return albedo * (1. + mix(.8, .3, uMat) * g * g) * mix(1., 1.7, uMat); }
#endif
`
export const GRASS_GROUND_GLSL = /* glsl */`
#ifndef FA_GRASS_GROUND
#define FA_GRASS_GROUND
${MOW_GLSL}
uniform float uGroundOut, uMat; uniform vec4 uGrassEye;
${GRASS_LIGHT_GLSL}
vec3 grassGround(vec3 albedo, float cover, vec3 P, vec3 V, vec3 L) {
  // Bands leaning away from the eye show their lit faces, those leaning towards it their dark feet.
  albedo *= 1. - .10 * dot(grassMow(P.xz), V.xz) * cover;
  float d = distance(P.xz, uGrassEye.xy); return albedo * mix(1., mix(mix(.62, 1.06, uMat), 1., smoothstep(uGrassEye.z * .35, uGrassEye.z, d)), uGrassEye.w * cover);
}
#endif
`
