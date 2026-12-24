// The belfry of McGraw Tower, lit from below. All other lamps are in core/lamps.ts. Only in the shader of the walls, and only for points inside the belfry's box.
// world/heroes/lights.ts fills in the numbers.
import * as THREE from 'three'

export const BELFRY_UNIFORMS = {
  uBelfry: { value: new THREE.Vector4() },      // foot of the tower's axis, strength
  uBelfryX: { value: new THREE.Vector2(1, 0) }, // the tower's own east in x, z
}

export const BELFRY_GLSL = /* glsl */`
uniform vec4 uBelfry; uniform vec2 uBelfryX;
float archLampLine(vec3 P, vec3 N, vec3 a, vec3 b, float reach) {
  vec3 ab = b - a, d = a + ab * clamp(dot(P - a, ab) / max(dot(ab, ab), 1e-4), 0., 1.) - P; float q = dot(d, d), w = max(1. - q / (reach * reach), 0.);
  return max(dot(N, d), 0.) / sqrt(q + 1e-4) * w * w / (q + .35);
}
vec3 archBelfry(vec3 P, vec3 N) {
  float bell = 0.;
  vec3 q = P - uBelfry.xyz;
  if (uBelfry.w > 0. && q.y > 32.9 && q.y < 39.6 && dot(q.xz, q.xz) < 40.) {
    /* All four sides are alike: turn the point to one of them. x along the wall, y up, z out. */
    vec2 Z = vec2(-uBelfryX.y, uBelfryX.x), p = vec2(dot(q.xz, uBelfryX), dot(q.xz, Z)), n = vec2(dot(N.xz, uBelfryX), dot(N.xz, Z));
    if (abs(p.x) > abs(p.y)) { p = p.yx; n = n.yx; } if (p.y < 0.) { p.y = -p.y; n.y = -n.y; }
    vec3 a = vec3(p.x, q.y, p.y), m = vec3(n.x, N.y, n.y);
    bell = uBelfry.w * (.75 * (a.z < 3.37 ? 1. + 1.1 * (a.y - 33.2) : (1. - smoothstep(1.9, 3.1, abs(a.x)))) /* spots aimed up the columns: they stay bright to the top */ * archLampLine(a, m, vec3(-1.5, 33.22, 3.5), vec3(1.5, 33.22, 3.5), a.z < 3.37 ? 9. : 5.) + 1.7 * archLampLine(a, m, vec3(-1.9, 33.5, 2.05), vec3(1.9, 33.5, 2.05), 8.));
  }
  return vec3(1., .54, .06) * bell;
}
`
