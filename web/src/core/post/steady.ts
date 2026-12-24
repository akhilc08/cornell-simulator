// Keeps the picture calm while the hour glides through twilight. In three seconds from evening to night the light falls by twelve stops; on the way the sky is bright over dark ground, then all is black before the
// light meter has caught up. So the card measures every frame and, as long as the sun is in twilight, the film keeps the brightness the picture had before. Then it eases over to what the new hour looks like.
// One pixel holds the state: r the brightness that is kept (mean of the finished picture), g the correction in stops. No reading back, so it is never late. Outside such a glide it does nothing.
import * as THREE from 'three'
import { Pass, rt } from './fullscreen'

/** Places the picture is read at, and steps of the correction the mean is worked out for, from -7 to 7 stops. */
const NX = 28, NY = 18, STEPS = 64

export class Steady {
  private a = rt(1, 1, { type: THREE.FloatType }); private b = rt(1, 1, { type: THREE.FloatType }); private idle = 9; private on = false; private clean = false
  // In three passes, so that the card can work side by side: all in one pixel these are ten thousand lookups one after the other, more than a millisecond.
  private at = rt(NX, NY, { type: THREE.FloatType, format: THREE.RedFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); private curve = rt(STEPS, 1, { type: THREE.FloatType, format: THREE.RedFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter })
  private places: Pass; private means: Pass; private pass: Pass
  constructor(private r: THREE.WebGLRenderer) {
    // 1. How bright each place is before the curve, in stops from grey. The lift for broad shade is localGain() of film.ts: change both together. A fairly sharp picture: in a blurred one black twigs before snow
    // are lost, and the hold drifted by 7 of 255 between snow and fog.
    this.places = new Pass('steady-places', `varying vec2 vUv; uniform sampler2D tSmall, tLocal; uniform float uLift, uExp; uniform vec3 uWhite;
      void main(){ vec3 q = textureLod(tSmall, vUv, 0.).rgb; vec2 l = textureLod(tLocal, vUv, 0.).rg; float own = log2(max(dot(q, vec3(.2126, .7152, .0722)), 1e-4)) - l.r, x = dot(q * uWhite, vec3(.2126, .7152, .0722)) * uExp * exp2(clamp((-2.45 - l.r) * uLift, 0., .9) * mix(1., smoothstep(.4, .9, l.g), smoothstep(1., 2.2, own)));
        gl_FragColor = vec4(log2(max(x, 1e-7) / .18), 0., 0., 1.); }`, { tSmall: { value: null }, tLocal: { value: null }, uLift: { value: 0 }, uWhite: { value: new THREE.Vector3(1, 1, 1) }, uExp: { value: 1 } })
    // 2. Mean of the finished picture for each step of the correction: the film's curve on all places.
    this.means = new Pass('steady-means', `uniform highp sampler2D tAt;
      void main(){ float c = -7. + 14. * floor(gl_FragCoord.x) / ${STEPS - 1}., m = 0.; for (int j = 0; j < ${NY}; j++) for (int i = 0; i < ${NX}; i++) { float t = (texelFetch(tAt, ivec2(i, j), 0).r + c) * .192, u = max(t, 0.), d = max(-t, 0.); m += .4587 + u / pow(1. + pow(u / .5413, 2.5), .4) - d / pow(1. + pow(d / .4587, 1.65), .60606); } gl_FragColor = vec4(m / ${NX * NY}., 0., 0., 1.); }`, { tAt: { value: this.at.texture } })
    // 3. Where that line, which only rises, passes the brightness that is kept.
    this.pass = new Pass('steady', `uniform highp sampler2D tOld, tCurve; uniform float uHold, uEase; float at(int i) { return texelFetch(tCurve, ivec2(i, 0), 0).r; }
      void main(){ vec4 o = texelFetch(tOld, ivec2(0), 0); float c = o.g * uEase;
        if (uHold > .5) { int lo = 0, hi = ${STEPS - 1}; for (int k = 0; k < 6; k++) { if (hi - lo < 2) break; int m = (lo + hi) / 2; if (at(m) < o.r) lo = m; else hi = m; } float p = at(lo), q = at(hi); gl_FragColor = vec4(o.r, -7. + 14. * (float(lo) + clamp((o.r - p) / max(q - p, 1e-6), 0., 1.)) / ${STEPS - 1}., 0., 1.); return; }
        float x = clamp((c + 7.) / 14. * ${STEPS - 1}., 0., ${STEPS - 1}. - .001); int i = int(x); gl_FragColor = vec4(mix(at(i), at(i + 1), fract(x)), c, 0., 1.); }`, { tOld: { value: null }, tCurve: { value: this.curve.texture }, uHold: { value: 0 }, uEase: { value: 0 } })
  }
  get texture(): THREE.Texture { return this.a.texture }
  /** local, lift: the film's own help for broad shade. exposure: what the film will use. now: a jump or a still, nothing to keep. */
  update(small: THREE.Texture, local: THREE.Texture, lift: number, white: THREE.Vector3, exposure: number, glide: boolean, hold: boolean, dt: number, now: boolean): void {
    // Outside a glide, and three seconds after it, nothing is drawn: the state stands at 0.
    if (!glide && this.idle > 3) { this.on = false; if (this.clean) return; this.clean = true } else this.clean = false
    const first = glide && !this.on; if (glide) this.on = true                      // its first frame measures what is to be kept
    const p = this.places.u, u = this.pass.u; p.tSmall.value = small; p.tLocal.value = local; p.uLift.value = lift; p.uWhite.value.copy(white); p.uExp.value = exposure; u.tOld.value = this.a.texture; u.uHold.value = hold && !now && !first ? 1 : 0; u.uEase.value = now || first || this.clean ? 0 : Math.exp(-dt / 0.42); this.idle = glide ? 0 : now ? 9 : this.idle + dt
    this.places.render(this.r, this.at); this.means.render(this.r, this.curve); this.pass.render(this.r, this.b); [this.a, this.b] = [this.b, this.a]
  }
}
