// The student's footprints in the snow: the last steps as a short list in uniforms. The ground's shader has no texture slot left, and out of the snow this costs one comparison.
import * as THREE from 'three'
import { hero } from '../../core/controls/hero'

const N = 20
/** x, z of the middle of the sole; sine and cosine of its heading, times how fresh it is (0 none .. 1). */
export const printUniforms = { uPrints: { value: Array.from({ length: N }, () => new THREE.Vector4(0, 0, 0, 0)) }, uPrintBox: { value: new THREE.Vector4(1, 1, -1, -1) } }
export const PRINTS_GLSL = /* glsl */`
uniform vec4 uPrints[${N}], uPrintBox;   /* the box round all of them: x0, z0, x1, z1 */
float gSq2(float x) { return x * x; }
/** How deep (0..1) the snow is trodden here; slope: which way its wall leans, times how steep. */
float gPrints(vec2 xz, float rough, out vec2 slope) {
  slope = vec2(0.); if (xz.x < uPrintBox.x || xz.y < uPrintBox.y || xz.x > uPrintBox.z || xz.y > uPrintBox.w) return 0.; float deep = 0.;
  for (int i = 0; i < ${N}; i++) {
    vec4 q = uPrints[i]; float w = length(q.zw); if (w < .01) continue; vec2 f = q.zw / w, r = xz - q.xy; if (dot(r, r) > .09) continue;
    vec2 l = vec2(dot(r, vec2(f.y, -f.x)), dot(r, f)); float half_ = .054 + .013 * smoothstep(-.02, .09, l.y) - .010 * smoothstep(.03, -.05, abs(l.y + .035));      /* broad ball, narrow waist */
    vec2 e = vec2(l.x / half_, l.y / .168); float d = length(e) + (rough - .5) * .28, in_ = smoothstep(1.35, .62, d) * w, wall = exp(-gSq2((d - .92) / .34)) - .30 * exp(-gSq2((d - 1.45) / .30));      /* the rim crumbles */
    vec2 g = e / max(d, .01); slope += (vec2(f.y, -f.x) * g.x + f * g.y) * wall * w; deep = max(deep, in_);
  }
  return deep;
}
`
type Foot = { a: boolean; x: number; z: number }
const was = [false, false]; let next = 0, still = 0, stood = false
function put(x: number, z: number, yaw: number): void { const s = Math.sin(yaw), c = Math.cos(yaw), o = .055; printUniforms.uPrints.value[next].set(x + s * o, z + c * o, s, c); next = (next + 1) % N }
/** Once a frame. Old prints fill up slowly, all of them go with the snow. */
export function updatePrints(dt: number, snow: number): void {
  const P = printUniforms.uPrints.value, B = printUniforms.uPrintBox.value
  if (snow < .15) { if (B.z > B.x) { for (const p of P) p.set(0, 0, 0, 0); B.set(1, 1, -1, -1) } return }
  const a = (globalThis as any).__life?.hero?.a as { x: number; z: number; yaw: number; speed: number; feet: [Foot, Foot] } | undefined
  if (a && hero.on && !hero.ride && !hero.air) {
    const moving = Math.hypot(hero.vx, hero.vz) > .08
    for (let i = 0; i < 2; i++) { const f = a.feet[i]; if (moving && f.a && !was[i]) put(f.x, f.z, a.yaw); was[i] = f.a }
    still = moving ? 0 : still + dt; if (moving) stood = false
    if (!stood && still > .45) { stood = true; const s = Math.sin(a.yaw), c = Math.cos(a.yaw); for (const k of [-1, 1]) put(a.x + c * .095 * k, a.z - s * .095 * k, a.yaw - k * .12) }     // where he comes to stand
  }
  const fill = Math.exp(-dt / 90); let x0 = 1e9, z0 = 1e9, x1 = -1e9, z1 = -1e9
  for (const p of P) { if (!p.z && !p.w) continue; p.z *= fill; p.w *= fill; x0 = Math.min(x0, p.x); z0 = Math.min(z0, p.y); x1 = Math.max(x1, p.x); z1 = Math.max(z1, p.y) }
  if (x1 < x0) B.set(1, 1, -1, -1); else B.set(x0 - .25, z0 - .25, x1 + .25, z1 + .25)
}
