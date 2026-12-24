// How things that move by themselves tell the antialiasing where each of their points was in the last picture. The scene has one number to spare per
// pixel, the alpha of a half float target. Everything up to 28 is taken (share of ambient light, how lively a leaf is). The half floats from 28 to the
// largest one are 11,900 different bit patterns: 109 x 109 steps, 54 each way, finer for small moves. The rest of the chain must copy that alpha as it is.
/** Largest move over the picture that can be told, as a share of its width or height. */
const MOST = 0.035
/** Fragment shader of a thing: alpha for a move of m (in 0..1 of the picture, old place minus new place). */
export const MOTION_CODE = `float motionCode(vec2 m) { m = clamp(m / ${MOST}, -1., 1.); vec2 q = floor(sign(m) * sqrt(abs(m)) * 54. + 54.5); return unpackHalf2x16(uint(19712. + q.x * 109. + q.y)).x; }`
/** The other end: does this alpha hold a move, and which. */
export const MOTION_READ = `bool motionIn(float a) { return a > 27.99; }
vec2 motionOf(float a) { float n = float(packHalf2x16(vec2(a, 0.)) & 65535u) - 19712.; vec2 q = (vec2(floor(n / 109.), mod(n, 109.)) - 54.) / 54.; return q * abs(q) * ${MOST}; }`
