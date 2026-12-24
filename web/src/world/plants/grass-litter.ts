// Fallen leaves in autumn: real scanned leaves lying on the grass, the paths and the woodland floor, as many and as coloured as the trees around them say.
import { breather } from '../../core/uploads'
import * as THREE from 'three'
import type { Assets } from '../../core/types'
import { inflate } from '../terrain/ground-data'
import { MASK, sheets, type FieldSpec } from './grass-field'

export interface LitterMap { x0: number; z0: number; step: number; w: number; h: number; p: Uint8Array }
let shared: Promise<LitterMap | null> | null = null
/** 0..1 while the leaves come in, one by one, behind the first picture. */
export const litterCome = { value: 1 }
export function loadLitter(assets: Assets): Promise<LitterMap | null> { return shared ??= read(assets) }
async function read(assets: Assets): Promise<LitterMap | null> {
  try {
    const j = await assets.json<any>('plants/litter-quad.json'), p = await inflate(await assets.bin('plants/' + j.file)), n = j.w * j.h, rest = breather(4)
    for (let k = 0; k < p.length; k += j.w) { await rest(); let v = 0; for (let i = 0; i < j.w; i++) p[k + i] = v = (v + p[k + i]) & 255 }
    if (p.length !== n * j.planes.length) throw new Error('litter: size')
    return { x0: j.x0, z0: -j.y1, step: j.step, w: j.w, h: j.h, p }
  } catch (e: any) { console.warn('no litter map: ' + e.message); return null }
}

export const litterSpec = (atlas: THREE.Texture, grid: number): FieldSpec => ({
  name: 'litter', mask: MASK.lawn | MASK.rough | MASK.meadow | MASK.woods | MASK.hard | MASK.bed, shapes: sheets, chunk: 8, shadowShape: 1, dying: 1, order: -5, depthFrag: 'if (texture2D(tAtlas, vLu).a < .5) discard;',
  layers: [
    { tile: .5, side: 4, per: 1, r0: 4, r1: 6.5 },
    { tile: 1, side: 6, per: 1, r0: 7, r1: 11 },
    { tile: 4, side: 18, per: 1, r0: 12, r1: 19 },
    { tile: 4, side: 14, per: 1, r0: 20, r1: 32 },
    { tile: 8, side: 16, per: 1, r0: 34, r1: 52 },
  ],
  parts: [{ layers: [0], shape: 0, near: true, shadow: 1 }, { layers: [0, 1], shape: 1, near: false, shadow: 2 }, { layers: [2], shape: 1 }, { layers: [3, 4], shape: 2 }],
  uniforms: { tAtlas: { value: atlas }, uCome: litterCome },
  vertPars: /* glsl */`varying vec2 vLu; varying vec3 vTint; varying float vBright, vPale; uniform sampler2D tWinLitter, tWinLitCol, tAtlas; uniform float uCome;`,
  vert: /* glsl */`
    int bid = int(position.x + iTile.z + .5), side = int(uLayer.y), lay = int(uLayer.w) + 8; ivec2 tc = ivec2(iTile.xy), cell = cellOf(tc, bid, lay); float rank = (float(bid) + h3(tc, 3, lay).y) / float(side * side); /* the fraction is drawn anew for each tile: where leaves are few, some tiles get one and some none */
    vec3 a1 = h3(tc, bid, lay), b1 = h3(tc, bid + 20000, lay), b2 = h3(tc, bid + 40000, lay), b3 = h3(tc, bid + 60000, lay);
    vec2 root = (iTile.xy + (vec2(cell) + a1.xy) / float(side)) * uLayer.x, wu = (root - uWin.xy) * uWin.z;
    vec4 am = textureLod(tWinLitter, wu, 0.), kd = winKind(root); vec3 lc = textureLod(tWinLitCol, wu, 0.).rgb; float gy = winY(root), tot = am.x + am.y + am.z + am.w;
    vec3 toEye = uEye - vec3(root.x, gy, root.y); float dist = length(toEye), dl = reachOf(dist * uLens), far = dist * uPx;
    // Leaves gather in drifts, thin out with distance, and grow a little so that the ground stays as full.
    float drift = .35 + 1.3 * wNoise(root * .8) * (.5 + wNoise(root * 4.)), dens = 3. * drift * (tot * uSeason.z + am.y * uSeason.w * .05 * (1. - uSnow)) + .045 * uSeason.w * (1. - uSnow) * step(.02, kd.x) * drift, alive = 1. - smoothstep(uFade.x, uFade.y, dl);
    dens *= uCome; float keep = step(rank, 1.) * clamp((min(dens, 1.) * alive - rank) / clamp(dens * .4, .003, .125), 0., 1.);
    // Which leaf: maple 0..7, oak 8..11, oval 12..15, small ones reuse the oval row at a third of the size.
    float pick = mix(b1.x * tot, b1.x < .8 ? am.x + am.y * .5 : am.x + am.y, step(.5, uSeason.w)); int kind = pick < am.x ? int(b1.y * 7.99) : pick < am.x + am.y ? 8 + int(b1.y * 3.99) : 12 + int(b1.y * 3.99); if (uSeason.w > .5 && tot < .02) kind = b1.x < .8 ? 8 + int(b1.y * 3.99) : int(b1.y * 7.99); bool small = uSeason.w < .5 && pick >= tot - am.w;
    float size = (small ? .022 : kind >= 12 ? .042 : kind >= 8 ? .075 : .062) * mix(.7, 1.25, b1.z) * keep * clamp(dl / 16., 1., 1.7);
    float yaw = b2.x * 6.2832, c = cos(yaw), s = sin(yaw); vec2 q = position.yz, e = vec2(c * q.x - s * q.y, s * q.x + c * q.y);
    float curl = (b2.y - .2) * 1.5, roll = b3.x * 6.2832, lift = (curl * dot(q, q) * .32 + (b3.z - .4) * 1.1 * pow(dot(q, vec2(cos(roll), sin(roll))), 2.)) * size, grass = kd.x * step(.02, kd.x);
    #ifdef FA_SHADOW_PASS
      float simple = 1.;
    #else
      float simple = lay > 8 ? 0. : SIMPLER(far);
    #endif
    /* Points between those of the simple sheet move onto its flat pieces, so that nobody sees when it takes over. */
    vec2 odd = step(.25, fract(q)) * step(fract(q), vec2(.75)); odd.y = -odd.y; lift += simple * .25 * (curl * .32 * dot(odd, odd) + (b3.z - .4) * 1.1 * pow(dot(odd, vec2(cos(roll), sin(roll))), 2.)) * size;
    float tip = (b2.z - .5) * mix(.5, 1.3, step(.02, grass)) * (1. - .5 * smoothstep(5., 20., dl)); vec2 tilt = vec2(cos(yaw * 3.), sin(yaw * 3.)) * tip;
    float base = grass * mix(.3, .8, b3.y) * (1. - .65 * uSeason.w) * (1. - .5 * smoothstep(6., 25., dl)) + .006 - uSnow * .3;
    vec3 bp = vec3(root.x + e.x * size, gy + base + lift + dot(e, tilt) * size, root.y + e.y * size);
    vec2 rl = vec2(cos(roll), sin(roll)), dq = q * curl * .64 + rl * dot(q, rl) * (b3.z - .4) * 2.2; vec3 objectNormal = normalize(vec3(-tilt.x - (c * dq.x - s * dq.y), 1., -tilt.y - (s * dq.x + c * dq.y)));
    vLu = (vec2(float(kind % ${grid}), float(kind / ${grid})) + q * .5 + .5) / ${grid}.;
    // The scan brings veins and blotches, the map brings the colour of the trees standing here. Older leaves are browner.
    bool under = fract(b1.z * 7.3) > .55; float old = max(smoothstep(.35, 1., fract(b3.z * 5.7)), uSeason.w * .55); vTint = mix(lc, vec3(.17, .085, .035), old * .75) * (.75 + .5 * b2.x); vBright = mix(1.05, mix(.5, .85, uSeason.w), old) * (.75 + .5 * b2.x); vPale = max(under ? .5 : 0., uSeason.w * (under ? .96 : .72));
  `,
  fragPars: /* glsl */`varying vec2 vLu; varying vec3 vTint; varying float vBright, vPale; uniform sampler2D tAtlas;`,
  fragColor: /* glsl */`{ vec4 q = texture2D(tAtlas, vLu); if (q.a < .5) discard; float l = dot(q.rgb, vec3(.3, .6, .1)); vec3 c = mix(q.rgb * vBright, vTint * l * 4.5, .55); c *= .55 + .45 * smoothstep(.05, .3, l); diffuseColor.rgb = mix(c, vec3(1.17, .98, .80) * dot(c, vec3(.3, .6, .1)) * mix(1.35, 2.3, smoothstep(.6, .9, vPale)), vPale); }`,
  shade: { snow: 0, translucent: 0.3 },
})
