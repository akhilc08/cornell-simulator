// How buildings age. The GLSL that turns the four weathering channels into colour, roughness and small-scale breakup, and the light copies of the opaque
// material that carry one building's own map. What the channels mean and how the maps are made: docs/notes/weathering.md, art/weather/.
//
// Landmarks: the map comes from a simulation (rain, run-off, soot, damp, wear), 4 to 10 cm per texel. The noise and the stone's own relief below
// decide what happens inside a texel, so its size never shows. Everything else: the same looks, led by the painted value COLOR_0.a.
import { sendPicture } from '../uploads'
import * as THREE from 'three'
import type { Ctx } from '../types'

/** Neutral: open, clean, no metal stain, neither washed nor sheltered. */
const NEUTRAL = [255, 0, 89, 128]

/** Needs MATERIAL_GLSL (uArchNoise) before it. */
export const WEATHER_GLSL = /* glsl */`
uniform sampler2D uWeather;               // R fine occlusion, G dark, B metal stain < .35 < moss and damp, A sheltered < .5 < washed and worn
uniform vec4 uWeatherP;                   // 1 with a map, age 0..1, tone of metal stain (0 rust, 1 copper), spare
float aCave = 1.;                         // fine occlusion from the map

/** Turns a soft amount into patches with an edge, without changing how much there is of it. A little stays an even tone, much breaks up. n: noise around .5, k: how crisp. */
float archPatch(float d, float n, float k) { return clamp(d + (n - .5) * k * 5.5 * d * d * (1. - d), 0., 1.); }

/** Broken stone faces: soot and lichen settle on what looks up and turn it dark, the undercut stays clean and pale. Some stones take more than others.
    n: normal in the frame of the wall, y up. open: how much weather gets here. lod: mip level the material is read at (far away only the mean is left). */
float archCrust(inout vec3 col, vec3 n, float share, float relief, float lod, float open, float age, vec4 fine, vec4 n2) {
  float rock = smoothstep(.012, .045, relief), far = smoothstep(2.5, 5.5, lod), s = share > 0. ? share : .5, own = fract(s * 13.7), tilt = n.y + (fine.b - .5) * .35;
  col *= 1. + rock * (1. - far) * smoothstep(.1, .5, -n.y) * .16 * open;
  return clamp(mix(smoothstep(.08, .5, tilt), .34, far) * rock * open * (.35 + .75 * age) * (.45 + .75 * own + .7 * step(.86, fract(s * 5.31))) * (.6 + .8 * n2.b), 0., .8);
}
vec3 archFilm(vec3 col) { return vec3(.036, .034, .033) + col * .17; }
/** col, rough: the clean surface. n: its normal in the frame of the wall (y up the wall). hgt, ao, share: from the material. w: metres along the wall and height, uv: metres on the surface.
    up: how far the surface itself faces up (-1..1), north: 1 on the north side. A: tile and relief, D: how this material ages. n1..n3: noises the caller has read already. */
void archWeather(vec4 M, inout vec3 col, inout float rough, vec3 n, float hgt, float ao, float share, vec2 w, vec2 uv, float up, float north, float lod, vec4 A, vec4 D, vec4 n1, vec4 n2, vec4 n3) {
  float age = uWeatherP.y, dark = M.g, green = max(M.b - .36, 0.) / .64, metal = clamp((.34 - M.b) / .34, 0., 1.), wash = max(M.a - .51, 0.) / .49, dry = max(.49 - M.a, 0.) / .49;
  vec4 f = texture2D(uArchNoise, uv * 1.13 + n2.rg * .6), t = texture2D(uArchNoise, vec2(w.x * .37, w.y * .045));     // fine grain, pushed about so that it never repeats; tall streaks
  float grey = dot(col, vec3(.3, .55, .15)), own = fract((share > 0. ? share : .5) * 13.7), pit = clamp(1. - ao, 0., 1.) + .5 * clamp(.5 - hgt, 0., .5);
  vec3 film = archFilm(col);

  // Under shelter stone keeps the warm colour it came with; rain takes it out and leaves it paler and greyer.
  col *= mix(vec3(1.), vec3(1.05, .965, .83), dry * (.7 + .6 * n1.b));
  col = mix(col, (mix(vec3(grey), col, .5) * 1.16 + .012) , wash * (.7 + .3 * n2.r) * (.8 + .4 * own));

  float crust = archCrust(col, n, share, A.z, lod, 1. - .75 * dry, age, f, n2);

  // Run-off, soot and dark film. Joints and hollows first; threads inside a streak.
  float d = dark * mix(1., .62 + .76 * own, step(.001, share)); d = clamp(d + .35 * d * pit, 0., 1.);
  float thread = mix(f.r * .45 + n3.b * .25 + n2.b * .3, t.g * .6 + f.r * .4, smoothstep(.75, .3, abs(up))); d = archPatch(d, thread, 1.25);
  d = 1. - (1. - d) * (1. - crust * .8);
  col = mix(col, film, d * .92); rough = mix(rough, .93, d * .6);

  // Metal stain, then damp and what grows in it: a film on walls, cushions on ledges.
  float m = archPatch(metal, t.g * .55 + f.r * .45, 1.); vec3 mc = uWeatherP.z < .5 ? vec3(.19, .072, .024) : vec3(.13, .27, .20); col = mix(col, mix(col * mc * 3.1, mc, .45), m * .8);
  float g = archPatch(green, n3.b * .5 + f.b * .3 + n2.b * .2 + (pit - .15) * .5 + .3 * n.y, 1.5), lawn = smoothstep(.35, .8, g) * smoothstep(-.2, .5, up + .5 * n.y + pit); vec3 algae = vec3(.052, .060, .034) + col * vec3(.34, .37, .27), moss = mix(vec3(.030, .043, .010), vec3(.085, .105, .026), f.r * .7 + f.a * .3);
  col = mix(col, algae, g * .75); col = mix(col, moss, lawn * .9); rough = mix(rough, 1., g * .6);

  // Lichen: small round spots on old stone in sun and rain.
  float li = D.z * age * wash * (.35 + .65 * smoothstep(-.1, .6, up)) * smoothstep(.80, .90, n3.b * .62 + f.b * .38) * smoothstep(.3, .75, n1.b + n2.r * .3); col = mix(col, mix(vec3(.33, .34, .27), vec3(.36, .27, .09), step(.72, n2.g)), clamp(li * 1.6, 0., .75));
  aCave = M.r;
}
/** Occlusion as light sees it: pale stone fills its own corners. */
vec3 archCave(vec3 albedo) { float a = aCave; vec3 x = 2.0404 * albedo - .3324, y = -4.7951 * albedo + .6417, z = 2.7552 * albedo + .6903; return max(vec3(a), ((a * x + y) * a + z) * a); }
`

export interface WeatherInfo { map: string; age?: number; tone?: number }

let blank: THREE.DataTexture | null = null
/** One neutral texel, for everything without a map. */
export function neutral(): THREE.DataTexture { if (!blank) { blank = new THREE.DataTexture(new Uint8Array(NEUTRAL), 1, 1, THREE.RGBAFormat); blank.name = 'weather-none'; blank.needsUpdate = true } return blank }
/** The uniforms of the shared material. */
export const plainWeather = (): Record<string, THREE.IUniform> => ({ uWeather: { value: neutral() }, uWeatherP: { value: new THREE.Vector4(0, .5, 0, 0) } })

/** A copy of the shared opaque material that differs in its map only. Same program, same shared uniforms; whatever is hooked onto the shared one later (a dissolve, say) works here too. */
export function weathered(shared: THREE.Material, map: THREE.Texture, i: WeatherInfo): THREE.Material {
  const m = shared.clone(), own = { uWeather: { value: map }, uWeatherP: { value: new THREE.Vector4(1, i.age ?? .5, i.tone ?? 0, 0) } }; m.name = 'arch-opaque ' + i.map
  Object.defineProperty(m, 'onBeforeCompile', { configurable: true, get: () => (s: any, r: any) => { (shared as any).onBeforeCompile(s, r); Object.assign(s.uniforms, own) }, set: () => {} })
  Object.defineProperty(m, 'customProgramCacheKey', { configurable: true, get: () => () => (shared as any).customProgramCacheKey(), set: () => {} })
  m.userData = { ...m.userData, weather: i }
  return m
}

const inUse = new Map<string, { n: number; m: Promise<THREE.Material> }>()
/** The material for one mesh of a landmark. Resolves when its map is there, so that nothing changes colour in view. Without a map, or if it fails: the shared one. */
export async function dress(ctx: Ctx, shared: THREE.Material, i?: WeatherInfo | null): Promise<THREE.Material> {
  if (!i?.map || ctx.flags.get('weathering') === '0') return shared
  let u = inUse.get(i.map)
  if (!u) inUse.set(i.map, u = { n: 0, m: ctx.assets.ktx2(i.map).then(async t => { t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.colorSpace = THREE.NoColorSpace; t.anisotropy = 4; t.needsUpdate = true; await sendPicture(ctx.renderer, t); return weathered(shared, t, i) }).catch(e => { console.warn('weathering:', e.message); return shared }) })
  u.n++; return u.m
}
/** Give it back when the mesh goes. The last one frees the map. */
export async function undress(ctx: Ctx, m: THREE.Material): Promise<void> {
  const i = m.userData.weather as WeatherInfo | undefined, u = i && inUse.get(i.map); if (!i || !u || --u.n > 0) return
  inUse.delete(i.map); const t = await ctx.assets.ktx2(i.map); (ctx.assets as any).forget?.(i.map); t.dispose(); m.dispose()
}
