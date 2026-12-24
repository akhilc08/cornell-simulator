// Everything between the eye and the thing it looks at: clean air (tables), haze (more aerosol, thins out with height),
// and mist lying in the valley. One set of uniforms and one chunk of GLSL, used by the sky, the composite and the probe, so that
// a far hill fades into exactly the sky behind it.
import * as THREE from 'three'
import { ATMOSPHERE_GLSL, EARTH_R } from './sky-atmosphere'
import { CLOUD_GLSL, DOME_GLSL } from './sky-clouds'

/** Fills the table of the clear sky (night glow included) for the eye's height: drawn once a frame, read by everything else. */
export const SKY_TABLE = /* glsl */`
${ATMOSPHERE_GLSL}
${DOME_GLSL}
uniform vec3 uGlow, uTownGlow, uEye; varying vec2 vUv;
void main(){ vec3 T, d = domeDir((vUv - .5) * ${(256 / 255).toFixed(6)} + .5); d = normalize(vec3(d.x, max(d.y, .0008), d.z)); float h = d.y;
  gl_FragColor = vec4(min(atmSky(uEye, d, T) + uGlow * (1. + 1.2 * exp(-h * 5.)) + uTownGlow * exp(-h * 7.), vec3(6e4)), 1.); }`

export const AIR_GLSL = /* glsl */`
${DOME_GLSL}
#ifndef FA_AIR
#define FA_AIR
uniform sampler2D tSkyTable; uniform float uSkyGain;
/** Clean air seen from the eye towards the sky, no haze, no sun disc. */
vec3 clearSky(vec3 d) { return textureLod(tSkyTable, (domeUV(d) - .5) * ${(255 / 256).toFixed(6)} + .5, 0.).rgb * uSkyGain; }
uniform vec4 uHaze;      // x extinction per metre at the reference height, y scale height, z reference height, w forward lobe g
uniform vec3 uHazeSun;   // sun (or moon) irradiance that reaches the haze
uniform vec3 uHazeAmb, uTownAir;   // mean radiance around a point in the haze
uniform vec3 uKeyDir;    // direction of that sun or moon
float airHG(float mu, float g) { float k = 1. + g * g - 2. * g * mu; return (1. - g * g) / (12.56637 * k * sqrt(k)); }
/** Haze and mist droplets: a strong forward lobe, a broad one, a little backwards. */
float hazePhase(float mu) { return .55 * airHG(mu, uHaze.w) + .38 * airHG(mu, .35) + .07 * airHG(mu, -.3); }
float avgT(float t) { return t < 1e-3 ? 1. - .5 * t : (1. - exp(-t)) / t; }
vec3 avgT(vec3 t) { return mix((1. - exp(-t)) / max(t, 1e-6), 1. - .5 * t, vec3(lessThan(t, vec3(1e-3)))); }
/** Optical depth of a layer that thins out exponentially, from height y0 to y1 over length L. */
float expDepth(float y0, float y1, float L, float ref, float H) {
  float a = exp(-clamp((y0 - ref) / H, -6., 60.)), b = exp(-clamp((y1 - ref) / H, -6., 60.)), d = (y1 - y0) / H;
  return L * (abs(d) < 1e-3 ? .5 * (a + b) : (a - b) / d);
}
/** The same up to space along a direction, with the bend of the earth. */
float expDepthSky(float y0, float dy, float ref, float H) {
  float a = exp(-clamp((y0 - ref) / H, -6., 60.)), c = sqrt(H * 2. / (3.14159 * ${EARTH_R.toFixed(1)}));
  return a * H / sqrt(dy * dy * step(0., dy) + c * c) * (dy < 0. ? 1. + min(-dy, .05) * 20. : 1.);
}
/** Mean depth, 0..1 of the path, that light scattered by an even medium of optical depth t comes from. */
float meanDepth(float t) { return t < .05 ? .5 - t / 12. : 1. / t - exp(-t) / (1. - exp(-t)); }
uniform vec4 uSea;       // a sea of fog in the valley: extinction per metre, top (m above sea), height over which it thins out, waviness
/** Optical depth of a layer that is even below its top and thins out above it. */
float seaDepth(vec3 p, vec3 q, float L) {
  if (uSea.x <= 0.) return 0.; float top = uSea.y, H = uSea.z, a = min(p.y, q.y), b = max(p.y, q.y);
  if (a > top + 6. * H) return 0.;
  if (uSea.w > 0.) { vec3 r = q - p; float t = clamp((top - p.y) / (abs(r.y) < .01 ? -.01 : r.y), 0., 1.); vec2 c = (p + r * t).xz; top += uSea.w * (sin(c.x * .0051 + 1.3 * sin(c.y * .0032)) + sin(c.y * .0074 + 1.7 * sin(c.x * .0047)) + .5 * sin((c.x + c.y) * .019)); }
  float v = max(min(b, top) - min(a, top), 0.) + H * (exp(-max(a - top, 0.) / H) - exp(-max(b - top, 0.) / H)), dy = b - a;
  return uSea.x * (dy < .5 ? L * exp(-max(a - top, 0.) / H) : v * L / dy);
}
vec3 hazeSource(vec3 d) { return uHazeSun * hazePhase(dot(d, uKeyDir)) + uHazeAmb + uTownAir * (.55 - .45 * dot(d, vec3(.75, 0., -.66))) * exp(-7. * max(d.y, 0.)); }
const vec3 AIR_R = vec3(5.802e-6, 1.3558e-5, 3.31e-5); const float AIR_M = 4.44e-6;
/** What clean air lets through from space. */
vec3 skyT(vec3 p, vec3 d) { return exp(-AIR_R * expDepthSky(p.y, d.y, 0., 8000.) - AIR_M * expDepthSky(p.y, d.y, 0., 1200.)); }
/** Towards a low evening sun: what is bright is held back, its colour is not. x how much, y colour. */
uniform vec4 uHold;
vec3 skyHold(vec3 c) {
  if (uHold.x <= 0.) return c; float l = dot(c, vec3(.2126, .7152, .0722)); c *= pow(1. + uHold.x * l, -uHold.y);
  float w = clamp((c.r - c.b) / max(c.r + c.b, 1e-4) * 3., -1., 1.); l = dot(c, vec3(.2126, .7152, .0722)); return max(l + (c - l) * (1. + (w > 0. ? uHold.z : uHold.w) * abs(w)), vec3(0.));
}
/** Light added between p and q, and the share of q's light that arrives. The clean air part is the sky in that direction, as much of it as fits in the path:
    no difference of two large table values, so it stays clean over short paths and in deep twilight, and ends exactly in the sky. */
vec3 airTo(vec3 p, vec3 q, out vec3 T) {
  vec3 r = q - p; float L = length(r); vec3 d = r / max(L, 1e-4); float y1 = max(q.y, 0.);
  vec3 t = AIR_R * expDepth(p.y, y1, L, 0., 8000.) + AIR_M * expDepth(p.y, y1, L, 0., 1200.); T = exp(-t);
  vec3 u = normalize(vec3(d.x, max(d.y, .004), d.z)), s = clearSky(u), Ts = skyT(p, u);
  s *= min((1. - T) / max(1. - Ts, vec3(1e-3)), vec3(1.));
  float th = uHaze.x * expDepth(p.y, y1, L, uHaze.z, uHaze.y) + seaDepth(p, q, L), h = exp(-th);
  s = s * avgT(th) + hazeSource(d) * (1. - h) * exp(-t * meanDepth(th)); T *= h; return skyHold(s);
}
/** What haze does to a sky of colour c, of which the part air comes from clean air alone (Ts lets through). Ends as airTo ends for land at the horizon. */
vec3 hazeOver(vec3 p, vec3 d, vec3 c, vec3 air, vec3 Ts) {
  float L = expDepthSky(p.y, d.y, uHaze.z, uHaze.y), t = uHaze.x * L, h = exp(-t); vec3 k = (AIR_R + AIR_M) * L, f = air * min((1. - exp(-k)) / max(1. - Ts, vec3(1e-3)), vec3(1.));
  return max(c - f, vec3(0.)) * h + f * avgT(t) + hazeSource(d) * (1. - h) * exp(-k * meanDepth(t));
}
#endif
`

/** The whole sky: air, sun, moon and stars, cirrus, clouds, haze. `skyAll(eye, direction, light behind the clouds)`. */
export const SKY_GLSL = /* glsl */`
${AIR_GLSL}
${CLOUD_GLSL}
#ifndef FA_SKY
#define FA_SKY
vec3 airT(vec3 p, float y1, float L) { return exp(-AIR_R * expDepth(p.y, y1, L, 0., 8000.) - AIR_M * expDepth(p.y, y1, L, 0., 1200.)); }
uniform float uRim;
vec3 skyAll(vec3 p, vec3 d, vec3 far) {
  vec3 Ts = skyT(p, d), s = clearSky(d), c = s + far * Ts; float mu = dot(d, uKeyDir);
  vec2 ci = cirrusAt(d, mu);
  if (ci.y < 1.) { float L = min(uCirrus.w / max(d.y, .02), 1.5e5); vec3 T = airT(p, p.y + uCirrus.w, L), f = s * min((1. - T) / max(1. - Ts, vec3(1e-3)), vec3(1.)); c = c * ci.y + f * (1. - ci.y) + T * (uCirrusSun * ci.x + uCloudSky * .22 * (1. - ci.y)); }
  if (uCloudsOn > 0.) { vec4 k = cloudsAt(d); float L = k.a; vec3 T = airT(p, p.y + L * d.y, L), f = s * min((1. - T) / max(1. - Ts, vec3(1e-3)), vec3(1.));
    c = c * k.b + f * (1. - k.b) + T * (uCloudSun * k.r + uCloudSky * k.g + uCloudTown * (1. - k.b));
    if (uRim > 0.) c += T * uCloudSun * uRim * (1. - k.b) * pow(max(k.b, 0.), .35) * pow(max(mu, 0.), 6.); }          // against a low sun the thin edges of a cloud light up
  return hazeOver(p, d, c, s, Ts);
}
#endif
`

export class AirUniforms {
  u = {
    uHaze: { value: new THREE.Vector4(5e-5, 900, 240, 0.78) }, uHazeSun: { value: new THREE.Color() }, uHazeAmb: { value: new THREE.Color() }, uTownAir: { value: new THREE.Color() }, uHold: { value: new THREE.Vector4() }, uRim: { value: 0 }, uKeyDir: { value: new THREE.Vector3(0, 1, 0) },
    tSkyTable: { value: null as THREE.Texture | null }, uSkyGain: { value: 1 }, uSea: { value: new THREE.Vector4(0, 195, 14, 7) },
  }
}
