// From light to picture: white balance, film curve, vignette, grain, dither.
export const FILM_GLSL = /* glsl */`
uniform vec3 uWhite;
uniform sampler2D tLocal; uniform float uLift;
/** Lifts what lies in broad shade, as eyes and phones do. Read from a wide mean that leaves the sky out, so nothing glows along the skyline. */
// The mean's second channel says how much of the surroundings it speaks for. On snow or against the sky that can be one dark figure or a roof alone, and what is
// bright beside it is not in its shade: lifting that drew a pale halo round the student. Dark places keep their lift whole.
// steady.ts reckons with the same rule: change both together.
float localGain(vec2 uv, vec3 c) { vec2 l = texture(tLocal, uv).rg; float own = log2(max(dot(c, vec3(.2126, .7152, .0722)), 1e-4)) - l.r;
  return exp2(clamp((-2.45 - l.r) * uLift, 0., .9) * mix(1., smoothstep(.4, .9, l.g), smoothstep(1., 2.2, own))); }
const mat3 F_2020 = mat3(vec3(.6274, .0691, .0164), vec3(.3293, .9195, .0880), vec3(.0433, .0113, .8956));
const mat3 F_709 = mat3(vec3(1.6605, -.1246, -.0182), vec3(-.5876, 1.1329, -.1006), vec3(-.0728, -.0083, 1.1187));
// A little of each colour spills into the others before the curve and most of it is taken back after: bright saturated light pales towards white instead of clipping.
const mat3 F_IN = mat3(vec3(.856627153315983, .137318972929847, .11189821299995), vec3(.0951212405381588, .761241990602591, .0767994186031903), vec3(.0482516061458583, .101439036467562, .811302368396859));
const mat3 F_OUT = mat3(vec3(1.1271005818144368, -.1413297634984383, -.14132976349843826), vec3(-.11060664309660323, 1.157823702216272, -.11060664309660294), vec3(-.016493938717834573, -.016493938717834257, 1.2519364065950405));
// The curve of a camera's own JPEGs, fitted to daylight photographs of the quad: 0.18 stays 0.18, about 1.4 times the contrast of the scene around it,
// white is near at three and a half stops above, black fades out over six below. Encoded values, input in stops from grey.
vec3 filmTone(vec3 c) {
  vec3 t = log2(max(c, vec3(1e-7)) / .18) * .192, up = max(t, vec3(0.)), dn = max(-t, vec3(0.));
  return .4587 + up / pow(1. + pow(up / .5413, vec3(2.5)), vec3(.4)) - dn / pow(1. + pow(dn / .4587, vec3(1.65)), vec3(.60606));
}
vec3 filmCurve(vec3 c) {
  c = max(c, vec3(0.));
  // Cameras know a few colours by heart. The blue of the sky is one: they give it about half as much colour again.
  float blue = smoothstep(.12, .62, (c.b - max(c.r, c.g)) / max(c.b, 1e-6)), l = dot(c, vec3(.2126, .7152, .0722)); c = max(l + (c - l) * (1. + .5 * blue), c * .2);
  c = filmTone(F_IN * (F_2020 * c)); l = dot(c, vec3(.2126, .7152, .0722)); c = l + (c - l) * 1.05;
  return clamp(F_709 * pow(max(F_OUT * c, vec3(0.)), vec3(2.2)), 0., 1.);
}
float filmHash(vec3 p) { p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
vec3 film(vec3 c, vec2 uv, vec2 size, float t) {
  vec2 q = (uv - .5) * vec2(size.x / size.y, 1.); c *= mix(1., .84, smoothstep(.35, 1.15, length(q)));
  c = filmCurve(c * uWhite);
  c = mix(c * 12.92, 1.055 * pow(c, vec3(1. / 2.4)) - .055, step(.0031308, c));
  float n = filmHash(vec3(gl_FragCoord.xy, floor(t * 24.))) + filmHash(vec3(gl_FragCoord.yx + 17., floor(t * 24.) + 3.)) - 1.;
  float l = dot(c, vec3(.3, .6, .1)); c += n * (.004 + .012 * l * (1. - l) * 4. * .6);
  return c;
}
`
