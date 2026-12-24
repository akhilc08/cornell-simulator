// Optics of a rough water surface, shared by lakes, ponds, creeks and pools.
//
// A pixel far away holds thousands of little waves, so nothing here is a "normal map with a mirror". The slope of the water is a
// distribution (variance s2 along the view) and we ask what that distribution shows: at a grazing angle one mostly sees the sides of
// waves that lean towards the eye, so a ruffled lake mirrors the sky at 15 or 20 degrees, not the horizon, and looks darker and bluer
// than a calm one. Slope statistics after Cox and Munk, masking after Smith, mean Fresnel after Bruneton.
export const WATER_OPTICS = /* glsl */`
#ifndef FA_WATER_OPTICS
#define FA_WATER_OPTICS
float wPhi(float x) { return .39894228 * exp(-.5 * x * x); }
float wCdf(float x) { return .5 * (1. + sign(x) * sqrt(max(1. - exp(-.63662 * x * x), 0.))); }
float wFresnel(float c) { c = clamp(c, 0., 1.); float g = sqrt(.7771 + c * c), a = (g - c) / (g + c), b = (c * (g + c) - 1.) / (c * (g - c) + 1.); return clamp(.5 * a * a * (1. + b * b), 0., 1.); }
/** What the eye meets at one place on ruffled water. c: tangent of the grazing angle, s: standard deviation of the slope along the view. */
struct Facets { float tilt; float norm; float a; };
Facets wFacets(float c, float s) {
  Facets f; f.a = c / s; float p = wPhi(f.a), q = wCdf(f.a);
  f.norm = c * q + s * p;                     // projected area of what is visible, per unit of level water, over sin(view zenith)
  f.tilt = s * s * q / max(f.norm, 1e-6);     // mean slope towards the eye among the visible facets
  return f;
}
/** Share of the visible facets that lean towards the eye by less than t. */
float wBelow(Facets f, float c, float s, float t) { float b = t / s; return clamp((c * (wCdf(b) - wCdf(-f.a)) + s * (wPhi(f.a) - wPhi(b))) / max(f.norm, 1e-6), 0., 1.); }
/** Mean reflectance of water with slope deviation s. */
float wMeanFresnel(float cv, float s) { return .02 + .98 * pow(1. - clamp(cv, 0., 1.), 5. * exp(-2.69 * s)) / (1. + 22.7 * s * sqrt(s)); }
/** Sun (or moon) glint: radiance per unit of irradiance. dz: slope needed minus mean slope, sd: deviations, both in the wind frame. */
float wGlint(vec3 V, vec3 L, vec3 up, vec2 dz, vec2 sd, float hy, Facets f, float svz) {
  float p = exp(-.5 * (dz.x * dz.x / (sd.x * sd.x) + dz.y * dz.y / (sd.y * sd.y))) / (6.2831853 * sd.x * sd.y), hy2 = hy * hy;
  float cl = max(dot(L, up), 0.), sl = sqrt(max(1. - cl * cl, 1e-4)), b = cl / sl / max(sd.x, sd.y), ml = 1. / (1. + max(wPhi(b) / max(b, 1e-3) - (1. - wCdf(b)), 0.));
  return p * wFresnel(dot(V, normalize(V + L))) * ml / (4. * hy2 * hy2 * max(f.norm * svz, 1e-4));
}
#endif
`

/** The sky by direction and roughness, from the engine's filtered sky cube. */
export const WATER_SKY = /* glsl */`
uniform samplerCube uEnv; uniform vec2 uEnvK;   // intensity, highest mip
vec3 wSky(vec3 d, float rough) { float r = clamp(rough, 0., 1.); d.y = max(d.y, .012 + .3 * r * r); return textureLod(uEnv, normalize(d), uEnvK.y * r * (2. - r)).rgb * uEnvK.x; }
`

/** The mirror pass, shared by whichever water it was drawn for. uMirOn: strength, level of that water. */
export const WATER_MIRROR = /* glsl */`
uniform sampler2D uMir; uniform mat4 uMirM; uniform vec2 uMirOn; uniform vec2 uMirPx;
vec3 mirAt(vec3 P, vec3 R, float lod) { vec4 q = uMirM * vec4(P + R * 45., 1.); vec2 uv = q.xy / q.w; uv = clamp(uv, vec2(.002), vec2(.998)); return textureLod(uMir, uv, lod).rgb; }
/** Slopes smear a mirror image up and down much more than sideways: taps along the lean of the waves. s: slope deviation the pixel cannot show. */
vec3 mirSmear(vec3 P, vec3 V, vec3 n, vec3 vh, float tilt, float s, float gz) {
  float px = uMirPx.y * s * 1.2 / max(gz + .12, .12), lod = clamp(log2(max(px * .22, 1.)), 0., 6.); vec3 acc = vec3(0.); float ws = 0.;
  for (int i = -3; i <= 3; i++) { float z = float(i) * .62, w = exp(-.5 * z * z); vec3 ni = normalize(n + vh * (tilt * .55 + z * s)), Ri = reflect(-V, ni); Ri.y = max(Ri.y, .002); acc += w * mirAt(P, Ri, lod); ws += w; }
  return acc / ws;
}
`
