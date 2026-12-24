import{_r as e}from"./three.core-H9HhZSc1.js";var t={uGroundOut:{value:0},uGrassEye:{value:new e(0,0,8,0)},uMow:{value:0},uMat:{value:0}},n=`
#ifndef FA_MOW
#define FA_MOW
uniform float uMow;
vec2 grassMow(vec2 p) {
  vec2 q = p + 5. * vec2(sin(p.y * .021 + 1.), sin(p.x * .017)); const vec2 d = vec2(.809, -.588); float v = dot(q, vec2(-d.y, d.x)) / 1.75;
  float fresh = smoothstep(-.35, .55, sin(p.x * .043 + sin(p.y * .031) * 1.7) + .5 * sin(p.y * .057 + 2.)); return d * clamp(sin(v * 3.14159) * 3.5, -1., 1.) * uMow * (.35 + .65 * fresh);
}
#endif
`,r=`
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
`,i=`
#ifndef FA_GRASS_GROUND
#define FA_GRASS_GROUND
${n}
uniform float uGroundOut, uMat; uniform vec4 uGrassEye;
${r}
vec3 grassGround(vec3 albedo, float cover, vec3 P, vec3 V, vec3 L) {
  // Bands leaning away from the eye show their lit faces, those leaning towards it their dark feet.
  albedo *= 1. - .10 * dot(grassMow(P.xz), V.xz) * cover;
  float d = distance(P.xz, uGrassEye.xy); return albedo * mix(1., mix(mix(.62, 1.06, uMat), 1., smoothstep(uGrassEye.z * .35, uGrassEye.z, d)), uGrassEye.w * cover);
}
#endif
`;export{t as i,r as n,n as r,i as t};