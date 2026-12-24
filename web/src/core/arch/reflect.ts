// What a smooth surface sees: the sky, and in front of it the trees, buildings and slopes that really stand there.
// The surroundings are a height map of the whole campus (lidar, 2 m) with side colours per season (gen/arch/surround.py). Each reflected ray walks through it.
import { behindFirst, breather, comeIn } from '../uploads'
import { unpack } from '../unpack'
import * as THREE from 'three'
import type { Ctx } from '../types'

/** The sky alone, no texture of its own. archWorldLite(P, R, rough): sky where the baked light says it can be seen, a mean of ground and trees elsewhere. */
export const SKY_GLSL = /* glsl */`
uniform vec4 uSeason; uniform float uLeaf; uniform vec3 uSunDir, uSunE, uSkyE;
vec3 archSky(vec3 d, float rough) {
  #if defined(USE_ENVMAP) && defined(ENVMAP_TYPE_PMREM)
    return textureLod(envMap, envMapRotation * d, roughnessToMip(rough)).rgb * envMapIntensity;
  #else
    return uSkyE * RECIPROCAL_PI * mix(vec3(2.1, 1.9, 1.7), vec3(.75, .85, 1.), pow(max(d.y, 0.), .4));
  #endif
}
vec3 archWorldLite(vec3 P, vec3 R, float rough) {
  vec3 low = mix(vec3(.10, .095, .07), vec3(.45, .47, .5), uSnow * .7) * RECIPROCAL_PI * (uSkyE * .6 + uSunE * (.4 * max(dot(-R, uSunDir), 0.) + .3 * max(uSunDir.y, 0.)));
  return mix(low, archSky(normalize(vec3(R.x, max(R.y, .012), R.z)), rough), smoothstep(-.04, .06, R.y) * smoothstep(.15, .75, faSkyVis(P, R)));
}
`
/** vec3 archWorld(P, N, R, rough): radiance arriving at P (wall normal N) from direction R. Needs the envmap chunk, the engine's globals and the arch noise. Two texture units more. */
export const WORLD_GLSL = SKY_GLSL + /* glsl */`
uniform sampler2D uSurH;                  // r = top of whatever stands there, minus 240 m, g = share of leaves that fall; smaller mips keep the highest top
uniform highp sampler2DArray uSurC;       // colour seen from the side: summer, autumn, bare
uniform vec4 uSur;                        // west edge, north edge (scene z), 1 / width, 1 / depth in metres
uniform vec2 uSurOn;                      // 1 once loaded, highest top minus 240
vec2 surUv(vec2 p) { return (p - uSur.xy) * uSur.zw; }
/** Patterns on far things are laid out over the height and a sideways measure. Taken from the ray (g x R is the same as P x R) that measure would not change with distance, and leaves smear into bands.
    So there are two fixed ones, along the mirroring wall (surT) and away from it, and the ray's direction decides which counts (surK, 0..1): one of them always runs across the line of sight. */
vec2 surT; float surK;
/** Noise n times per metre on something at that distance. The blur is stated: inside the march, neighbouring pixels are at different places and the card would guess. */
vec4 surNoise(vec2 g, float y, float n, float dist) {
  float lod = max(log2(dist * n * .35), 0.); vec4 a = vec4(0.), b = a;
  if (surK < .99) a = textureLod(uArchNoise, vec2(dot(g, surT), y) * n, lod); if (surK > .01) b = textureLod(uArchNoise, vec2(dot(g, vec2(surT.y, -surT.x)) + 17., y) * n, lod); return mix(a, b, surK); }
/** Crowns are not columns: clumps of leaves, large to small, push the measured top in and out. q in metres. */
float surLump(vec2 q, float y, float dist) { return (surNoise(q, y, .055, dist).r + surNoise(q + 3.1, y, .16, dist).b * .5 - .75) * 5. + (surNoise(q, y, .55, dist).r - .5) * 2.2; }
/** The nearest thing along the ray: rgb its radiance, a how much of the sky it hides. */
vec4 archTrace(vec3 P, vec3 R, float wide) {
  P.y -= 240.; float flatR = length(R.xz), t = .5, end = R.y > .001 ? min(900., (uSurOn.y - P.y) / R.y) : 900., cov = 0., hit = -1., last = 0.; vec2 h = vec2(0.);
  for (int i = 0; i < 26; i++) {
    if (t > end || hit > 0.) break;
    float s = max(1.6, t * .24), lo = P.y + min(R.y * t, R.y * (t + s)); vec2 m = surUv(P.xz + R.xz * (t + s * .5));
    if (m.x < 0. || m.y < 0. || m.x > 1. || m.y > 1.) break;
    if (lo < textureLod(uSurH, m, log2(max(s * flatR * .5, 1.)) + .6).r + 1.) for (int j = 0; j < 4; j++) {
      float q = t + s * (float(j) + 1.) * .25, y = P.y + R.y * q; vec2 g = P.xz + R.xz * q; h = textureLod(uSurH, surUv(g), 0.).rg; float gap = y - h.r; if (h.g > .02 && gap < 4.) gap -= surLump(g, y, q) * min(h.g * 2., 1.);
      if (gap < 0.) {                                                    // inside: step back to the skin
        float a = q - s * .25, b = q; for (int k = 0; k < 5; k++) { float c = .5 * (a + b), v = P.y + R.y * c; vec2 f = P.xz + R.xz * c, z = textureLod(uSurH, surUv(f), 0.).rg; float e = v - z.r; if (z.g > .02) e -= surLump(f, v, c) * min(z.g * 2., 1.); if (e < 0.) { b = c; h = z; } else a = c; }
        hit = b; cov = 1.; break;
      }
      float w = .15 + q * wide; if (gap < w) { cov = max(cov, 1. - gap / w); last = q; }                          // a near miss softens the edge
    }
    t += s;
  }
  if (cov <= 0.) return vec4(0.);
  if (hit < 0.) { hit = last; h = textureLod(uSurH, surUv(P.xz + R.xz * hit), 0.).rg; }
  // The height map steps along a wall that does not run with its grid; a sharp mirror drew the steps as stripes. Walls are looked up a little behind their skin, blurred.
  if (h.g < .3) h.r = max(h.r, textureLod(uSurH, surUv(P.xz + R.xz * hit + R.xz / max(flatR, .05) * 2.2), 1.5).r);
  vec2 g = P.xz + R.xz * hit, hu = surUv(h.g < .3 ? g + R.xz / max(flatR, .05) * 1.2 : g); float y = P.y + R.y * hit, below = h.r - y, leaf = h.g;
  vec3 c = texture(uSurC, vec3(hu, 0.)).rgb * (uSeason.x + uSeason.y) + texture(uSurC, vec3(hu, 1.)).rgb * uSeason.z + texture(uSurC, vec3(hu, 2.)).rgb * uSeason.w;
  float top = 1. - smoothstep(.2, 1.2, below); vec3 n = normalize(mix(vec3(-R.x, 0., -R.z) / max(flatR, .01), vec3(0., 1., 0.), max(top, leaf * .45)));
  float sun = max(dot(n, uSunDir), 0.); if (uSunDir.y > .01 && sun > 0.) for (float k = 7.; k < 60.; k *= 2.4) sun *= smoothstep(1.5, -1.5, textureLod(uSurH, surUv(g + n.xz * 1.5 + uSunDir.xz * k), log2(k * .12 + 1.)).r - y - uSunDir.y * k - 1.);
  c = mix(c, vec3(.78, .8, .84), uSnow * top * (1. - leaf));
  if (leaf > .02) { vec2 v = vec2(mix(dot(g, surT), dot(g, vec2(surT.y, -surT.x)), step(.5, surK)), y); float fray = surNoise(g, y, 1.3, hit).r; c *= .3 + 1.4 * (surNoise(g, y, .11, hit).r * .4 + surNoise(g, y, .43, hit).b * .3 + fray * .3);
    // The rim is leaves with sky between them, but only where there is sky behind: in the middle of a wood it drew white specks.
    float back = 0.; for (float k = 5.; k < 90.; k *= 2.6) back = max(back, smoothstep(-1.5, .5, textureLod(uSurH, surUv(g + R.xz * k), log2(max(k * .15, 1.))).r - y - R.y * k));
    cov *= mix(1., max(smoothstep(.1, .32, fray + .35 * max(below, 0.)), back), leaf);
   
    if (uLeaf < .95) {                                                   // bare trees: trunks and branches against the sky
      float fine = 1. - smoothstep(.004, .02, wide * hit * .05), a1 = texture2D(uArchNoise, vec2(v.x * .055 + y * .02, y * .016)).r, a2 = texture2D(uArchNoise, vec2(v.x * .15 - y * .06, y * .05) + .3).r, up = clamp(below / 9., 0., 1.);
      float twig = max(1. - abs(a1 - .5) * mix(14., 7., up), (.8 - abs(a2 - .5) * 6.5) * mix(1., .55, up)); twig = mix(.3, smoothstep(.05, .75, twig) * .8, fine); cov *= mix(1., mix(max(twig, .08), 1., uLeaf), leaf);
    } }
  return vec4(c * RECIPROCAL_PI * (uSunE * sun + uSkyE * (.32 + .42 * n.y) + uSunE * .05 * max(uSunDir.y, 0.)), cov);
}
vec3 archWorld(vec3 P, vec3 N, vec3 R, float rough) {
  surT = length(N.xz) > .3 ? normalize(vec2(-N.z, N.x)) : normalize(vec2(-R.z, R.x) + 1e-5); { float c = dot(R.xz, surT) / max(length(R.xz), .01); surK = smoothstep(.3, .7, c * c); }
  vec3 sky = archSky(normalize(vec3(R.x, max(R.y, .012), R.z)), rough); float az = atan(R.z, R.x);
  // Far hills, and beyond the measured campus a band of trees
  float hz = .012 + .02 * texture2D(uArchNoise, vec2(az * .4, .31)).r; vec3 far = mix(sky * .62, uSkyE * vec3(.05, .055, .045) + uSunE * .02 * max(uSunDir.y, 0.), .45);
  sky = mix(sky, far, smoothstep(hz + .012, hz - .012, R.y));
  if (uSurOn.x <= 0.) return sky;
  vec4 s = archTrace(P + N * 3., R, .004 + rough * .35); return mix(sky, s.rgb, s.a * uSurOn.x);
}
`

/** Uniforms for WORLD_GLSL. The data streams in on its own; until then only sky and hills are reflected. */
export function createSurround(ctx: Ctx): { uniforms: Record<string, THREE.IUniform>; ready: Promise<void> } {
  const g = ctx.globals, one = new THREE.DataTexture(new Uint16Array(2), 1, 1, THREE.RGFormat, THREE.HalfFloatType); one.needsUpdate = true
  const oneC = new THREE.DataArrayTexture(new Uint8Array(12), 1, 1, 3); oneC.needsUpdate = true
  const uniforms = { uSeason: g.uSeason, uLeaf: g.uLeaf, uSunDir: g.uSunDir, uSunE: g.uSunE, uSkyE: g.uSkyE, uSurH: { value: one as THREE.Texture }, uSurC: { value: oneC as THREE.Texture }, uSur: { value: new THREE.Vector4() }, uSurOn: { value: new THREE.Vector2() } }
  const ready = (async () => {
    if (ctx.flags.get('first') !== '0') await behindFirst(ctx, 4600); const rest = breather(5)      // 5 MB, and in the first picture the panes make do with the sky
    const [m, z, ...img] = await Promise.all([ctx.assets.json<{ w: number; h: number; res: number; x0: number; zN: number; base: number; range: number }>('arch/surround.json'), ctx.assets.bin('arch/surround.bin.z'), ...['summer', 'autumn', 'bare'].map(s => ctx.assets.image(`arch/surround-${s}.jpg`, { mips: false }))])
    const raw = await unpack(z), n = m.w * m.h, half = THREE.DataUtils.toHalfFloat
    const tab = new Uint16Array(65536), share = new Uint16Array(256); for (let i = 0; i < 65536; i++) { if (!(i & 8191)) await rest(); tab[i] = half(m.base + (m.range * i) / 65535 - 240) } for (let i = 0; i < 256; i++) share[i] = half(i / 255)
    let w = m.w, h = m.h, H = new Uint16Array(n), D = raw.subarray(2 * n); for (let j = 0, i = 0; j < h; j++) { await rest(); let a = 0; for (let x = 0; x < w; x++, i++) { a = (a + raw[i] + (raw[n + i] << 8)) & 65535; H[i] = a } }
    let high = 0; for (let i = 0; i < n; i++) { if (!(i & 131071)) await rest(); if (H[i] > high) high = H[i] }
    const mips: { data: Uint16Array; width: number; height: number }[] = []
    for (;;) { await rest();                                                             // each smaller level keeps the highest of its cells
      const d = new Uint16Array(w * h * 2); for (let i = 0; i < w * h; i++) { if (!(i & 65535)) await rest(); d[i * 2] = tab[H[i]]; d[i * 2 + 1] = share[D[i]] } mips.push({ data: d, width: w, height: h }); if (w < 2 && h < 2) break
      const W = Math.max(1, w >> 1), K = Math.max(1, h >> 1), H2 = new Uint16Array(W * K), D2 = new Uint8Array(W * K)
      for (let j = 0; j < K; j++) { await rest(); for (let x = 0; x < W; x++) { let v = 0, s = 0, c = 0; for (let b = j * 2; b < Math.min(h, j === K - 1 ? h : j * 2 + 2); b++) for (let a = x * 2; a < Math.min(w, x === W - 1 ? w : x * 2 + 2); a++) { const q = b * w + a; if (H[q] > v) v = H[q]; s += D[q]; c++ } H2[j * W + x] = v; D2[j * W + x] = s / Math.max(c, 1) } }
      w = W; h = K; H = H2; D = D2
    }
    const t = new THREE.DataTexture(mips[0].data, m.w, m.h, THREE.RGFormat, THREE.HalfFloatType); t.mipmaps = mips as any; t.generateMipmaps = false; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.name = 'arch-surround'; t.needsUpdate = true
    const cv = document.createElement('canvas'), b = img[0].image as ImageBitmap; cv.width = b.width; cv.height = b.height; const x = cv.getContext('2d', { willReadFrequently: true })!, px = new Uint8Array(b.width * b.height * 4 * 3)
    for (const [k, i] of img.entries()) { x.drawImage(i.image as ImageBitmap, 0, 0); for (let y = 0; y < b.height; y += 128) { await rest(); const q = Math.min(128, b.height - y); px.set(x.getImageData(0, y, b.width, q).data, (k * b.height + y) * b.width * 4) } i.dispose() }
    const c = new THREE.DataArrayTexture(px, b.width, b.height, 3); c.format = THREE.RGBAFormat; c.colorSpace = THREE.SRGBColorSpace; c.minFilter = c.magFilter = THREE.LinearFilter; c.name = 'arch-surround-color'; c.needsUpdate = true
    uniforms.uSurH.value = t; uniforms.uSurC.value = c; uniforms.uSur.value.set(m.x0, m.zN, 1 / (m.w * m.res), 1 / (m.h * m.res)); ctx.renderer.initTexture(t); await rest(); ctx.renderer.initTexture(c); uniforms.uSurOn.value.set(0, m.base + (m.range * high) / 65535 - 240); await comeIn(v => { uniforms.uSurOn.value.x = v }, 2)
  })().catch(e => { console.warn('arch: no surroundings in reflections,', e.message) })
  return { uniforms, ready }
}
