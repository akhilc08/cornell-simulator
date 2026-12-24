// Running water: the creeks in their gorges and the falls. The surface, depth, speed and foam come from a flow simulation over the rock (geo/water/flow.py).
// The rock under it is drawn by the gorge itself (it knows how deep it lies); this draws what the surface adds: mirrored light, foam, and falling water.
import * as THREE from 'three'
import { breather } from '../../core/uploads'
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js'
import type { Ctx } from '../../core/types'
import { WATER_MIRROR, WATER_OPTICS, WATER_SKY } from './glsl'
import { Spray } from './spray'
import type { Shared } from './open'

interface CreekTile { name: string; box: number[]; at: [number, number, number, number]; lod: [number, number, number, number, number][] }

const VERT = /* glsl */`
attribute float depth; attribute vec4 flow; varying vec3 vP; varying float vDepth, vLift; varying vec4 vFlow; uniform sampler2D uNoise; uniform float uTime;
float lump(vec2 p) { return textureLod(uNoise, p / 5.3, 0.).g + .55 * textureLod(uNoise, p / 2.1 + .3, 0.).r - .78; }
void main(){ vec3 P = position; vDepth = depth; vFlow = vec4(sign(flow.xy) * flow.xy * flow.xy * 9., flow.zw * 2.);
  // rough water heaves: lumps that ride on the current, over standing waves that stay behind each rock
  float w = smoothstep(.08, .8, vFlow.z) * (1. - vFlow.w * .8), a = uTime / 1.3, f0 = fract(a), f1 = fract(a + .5), k = abs(2. * f0 - 1.); vec2 v = vFlow.xy;
  vLift = w * (mix(lump(P.xz - v * (f0 - .5) * .9), lump(P.xz - v * (f1 - .5) * .9 + 3.7), k) * .30 + (textureLod(uNoise, P.xz / 7.9, 0.).r - .5) * .22); P.y += vLift; vP = P; gl_Position = projectionMatrix * (viewMatrix * vec4(P, 1.)); }`

const FRAG = /* glsl */`
#include <common>
#include <fa_light>
#include <fa_shadow>
${WATER_OPTICS}
${WATER_SKY}
${WATER_MIRROR}
varying vec3 vP; varying float vDepth, vLift; varying vec4 vFlow;
uniform vec3 uSkyE; uniform vec4 uSeason; uniform float uTime, uLeaf;
uniform sampler2D uWaveA, uFoam, uNoise;
vec2 slope(vec2 p, float size, vec2 off) { return texture2D(uWaveA, p / size + off).xy; }
void main(){
  vec3 P = vP, V = cameraPosition - P; float dist = length(V); V /= dist;
  vec3 gN = normalize(cross(dFdx(P), dFdy(P))); if (gN.y < 0.) gN = -gN;
  vec2 v = vFlow.xy; float sp = length(v), foam = vFlow.z, fall = vFlow.w, steep = smoothstep(.75, .35, gN.y);
  // --- ripples ride on the current: two copies of the pattern, each carried for a while and then renewed out of sight
  float T = 1.5, a = uTime / T + .35 * texture2D(uNoise, P.xz / 37.).r, f0 = fract(a), f1 = fract(a + .5), w1 = abs(2. * f0 - 1.); vec2 o0 = v * (f0 - .5) * T, o1 = v * (f1 - .5) * T, j0 = vec2(floor(a) * .37, floor(a) * .61), j1 = vec2(floor(a + .5) * .37 + .5, floor(a + .5) * .61);
  float rough = smoothstep(.15, 1.6, sp) * (1. - .5 * smoothstep(.2, .9, vDepth));
  float amp = .022 + .06 * smoothstep(.02, .3, sp) + .20 * rough + .12 * foam;
  vec2 s = mix(slope(P.xz - o0, 1.7, j0) + .7 * slope(P.xz - o0, 5.3, j0.yx), slope(P.xz - o1, 1.7, j1) + .7 * slope(P.xz - o1, 5.3, j1.yx), w1) * amp;
  float px = dist * .0011, un = amp * .5 * smoothstep(.02, .5, px / max(V.y, .08)) + .02;                // slope the pixel cannot show
  vec3 n = normalize(vec3(gN.x / max(gN.y, .25) - s.x, 1., gN.z / max(gN.y, .25) - s.y)); n = normalize(mix(n, gN, steep));
  // --- mirrored light: sky where it can be seen, else the dark leafy walls
  float cv = max(dot(V, n), .02); vec3 R = reflect(-V, n); if (R.y < .02) R.y = .04 - R.y; R = normalize(R);
  float vis = faSkyVis(P + vec3(0., .3, 0.), R); vec3 amb = faAmbient(P + vec3(0., .2, 0.), vec3(0., 1., 0.));
  vec3 leaf = mix(mix(vec3(.05, .066, .024), vec3(.15, .085, .03), uSeason.z), vec3(.075, .068, .058), 1. - uLeaf);
  vec3 refl = wSky(R, sqrt(clamp(un * 2., .02, .5))) * vis + leaf * RECIPROCAL_PI * amb * (1. - vis) * 1.6;
  if (uMirOn.x > 0.) { float m = uMirOn.x * smoothstep(.32, .1, abs(uMirOn.y - P.y + vLift)) * (1. - steep); if (m > 0.) { vec3 vh = V - vec3(0., V.y, 0.); refl = mix(refl, mirSmear(P, V, n, vh / max(length(vh), 1e-3), un, un, V.y), m); } }
  float F = wMeanFresnel(cv, un + .02);
  float sh = faSunShadow(P + vec3(0., .05, 0.), vec3(0., 1., 0.)); vec3 sunE = faKeyE * sh;
  vec3 H = normalize(V + faKeyDir); float hy = max(H.y, .05); vec2 dz = -H.xz / hy + vec2(n.x, n.z) / max(n.y, .2); float sv = un * un + .0012 + .006 * rough;
  float gl = exp(-.5 * dot(dz, dz) / sv) / (6.2832 * sv) * wFresnel(dot(V, H)) / (4. * hy * hy * hy * hy * max(cv, .15));
  vec3 water = refl * F + sunE * min(gl, 60.);
  // --- foam on level water, carried by the current
  vec2 q0 = (P.xz - o0) / 1.9 + j0, q1 = (P.xz - o1) / 1.9 + j1; vec4 A = mix(texture2D(uFoam, q0), texture2D(uFoam, q1), w1), B = mix(texture2D(uFoam, q0 * .37 + .3), texture2D(uFoam, q1 * .37 + .3), w1);
  float lace = clamp(A.r * .62 + B.r * .5, 0., 1.), c = clamp(foam * 1.45, 0., 1.), cover = smoothstep(1. - c, 1.25 - c * .75, lace + .12) * smoothstep(.0, .06, c); cover = max(cover, smoothstep(.55, 1., foam) * (.75 + .25 * A.b));
  // --- falling water: threads where it is thin, torn white fingers where it is heavy
  float load = clamp(vDepth * sp * 9., 0., 1.), wx = abs(gN.x) / (abs(gN.x) + abs(gN.z) + 1e-4); float side = mix(P.x, P.z, step(.5, wx)), down = P.y, vf = 2.6 + 1.2 * fall;
  vec2 u0 = vec2(side / 1.5, (down + uTime * vf) / 3.), u1 = vec2(side / 2.3 + .4, (down + uTime * vf * 1.25) / 4.2);
  float th = max(texture2D(uFoam, u0).g, texture2D(uFoam, u1 * 1.7).g * .8), hv = texture2D(uFoam, u1).b * .62 + texture2D(uFoam, u0 * 1.6 + .2).b * .38, big = texture2D(uFoam, vec2(side / 6.1, (down + uTime * vf) / 9.)).b;
  float thick = clamp(load * 1.1 + foam * .25 - .25 + (big - .35) * .9, 0., 1.);                      // where the fall is heavy it tears into fingers, where it is thin it hangs in threads
  float sheet = clamp(mix(smoothstep(.30, .85, th) * (.45 + .5 * load), smoothstep(.95 - thick * 1.05, 1.35 - thick * .75, hv + th * .25), smoothstep(.08, .5, thick)), 0., 1.);
  float white = mix(cover, sheet, max(steep, fall * .8)), grain = mix(A.r * .6 + A.b * .4, hv * .6 + th * .4, max(steep, fall * .8));
  // white water is lumpy: light it as a rough surface, drops shade each other
  float hgt = (grain * .5 + white * .35) * .09; vec3 px_ = dFdx(P), py_ = dFdy(P), r1 = cross(py_, gN), r2 = cross(gN, px_); float det = dot(px_, r1); vec3 fn = normalize(abs(det) * gN - sign(det) * (dFdx(hgt) * r1 + dFdy(hgt) * r2) * (1. - smoothstep(.01, .06, px)));
  float lit = .42 + .62 * smoothstep(.1, .85, grain) + .9 * clamp(vLift, -.25, .3), nl = dot(fn, faKeyDir), sss = .22 + .10 * pow(max(dot(-V, faKeyDir), 0.), 3.);
  vec3 white3 = vec3(.80, .82, .815) * lit * RECIPROCAL_PI * (amb * (.72 + .33 * fn.y) + sunE * (max(nl, 0.) * .72 + sss));
  vec3 bodyC = vec3(.030, .027, .012) * RECIPROCAL_PI * (amb + sunE * max(faKeyDir.y, 0.)) * (1. - exp(-vDepth * 1.6));
  float edge = smoothstep(.0, .02, vDepth), veil = (1. - exp(-vDepth * .55)) * .5, alpha = clamp((F + (1. - F) * veil) * (1. - white) + white, 0., 1.) * mix(edge, 1., white);
  vec3 col = ((water + (1. - F) * bodyC) * (1. - white) + white3 * white) * mix(edge, 1., white);
  gl_FragColor = vec4(min(col, vec3(3e4)), alpha);
}`

export class Creek {
  group = new THREE.Group()
  blocks: { mesh: THREE.Mesh; geo: THREE.BufferGeometry[]; box: THREE.Box3 }[] = []
  pools: { level: number; area: number; box: THREE.Box3 }[] = []
  private spray?: Spray
  constructor() { this.group.name = 'creek' }

  async load(ctx: Ctx, shared: Shared): Promise<void> {
    const [meta, bin, foam] = await Promise.all([ctx.assets.json<{ tiles: CreekTile[]; pools: { level: number; area: number; box: [number, number, number, number] }[]; spray: { at: number; count: number } }>('water/creek.json'), ctx.assets.bin('water/creek.bin'), ctx.assets.image('water/foam.png', { repeat: true })]); await MeshoptDecoder.ready
    const mat = ctx.shade(new THREE.ShaderMaterial({ name: 'water-creek', vertexShader: VERT, fragmentShader: FRAG, transparent: true, depthWrite: true, side: THREE.DoubleSide, toneMapped: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { ...shared, uFoam: { value: foam } } }))
    this.pools = meta.pools.map(p => ({ level: p.level, area: p.area, box: new THREE.Box3(new THREE.Vector3(p.box[0], p.level - 0.2, -p.box[3]), new THREE.Vector3(p.box[2], p.level + 0.2, -p.box[1])) }))
    this.spray = new Spray(ctx, new Float32Array(bin.slice(meta.spray.at, meta.spray.at + meta.spray.count * 24)), shared, foam); this.group.add(this.spray.group)
    const all = new Uint8Array(bin), groups = new Map<string, CreekTile[]>()
    for (const t of meta.tiles) { const [r, x, y] = t.name.split('_'), k = `${r}_${Math.floor(+x / 4)}_${Math.floor(+y / 4)}`; (groups.get(k) ?? groups.set(k, []).get(k)!).push(t) }
    const rest = breather(); for (const [k, list] of groups) {
      await rest()
      const geo = [0, 1].map(l => merge(all, list, l)), box = new THREE.Box3(); for (const t of list) box.union(new THREE.Box3(new THREE.Vector3(t.box[0], t.box[1], t.box[2]), new THREE.Vector3(t.box[3], t.box[4], t.box[5])))
      for (const g of geo) { g.boundingBox = box; g.boundingSphere = box.getBoundingSphere(new THREE.Sphere()) }
      const mesh = new THREE.Mesh(geo[1], mat); mesh.name = 'creek ' + k; mesh.renderOrder = 60; this.group.add(mesh); this.blocks.push({ mesh, geo, box })
    }
  }
  update(ctx: Ctx): void { this.spray?.update(ctx); for (const b of this.blocks) { const g = b.geo[b.box.distanceToPoint(ctx.camera.position) < 260 ? 0 : 1]; if (b.mesh.geometry !== g) b.mesh.geometry = g } }
}

function merge(all: Uint8Array, list: CreekTile[], l: number): THREE.BufferGeometry {
  const nv = list.reduce((s, t) => s + t.lod[l][0], 0), ni = list.reduce((s, t) => s + t.lod[l][1], 0), pos = new Float32Array(nv * 3), depth = new Float32Array(nv), flow = new Uint8Array(nv * 4), idx = nv < 65536 ? new Uint16Array(ni) : new Uint32Array(ni); let v0 = 0, i0 = 0
  const vel = new Int8Array(flow.buffer)
  for (const t of list) {
    const [n, m, vb, ib, off] = t.lod[l], v = new Uint8Array(n * 16), small = n < 65536, ix = new Uint8Array(m * (small ? 2 : 4)); MeshoptDecoder.decodeVertexBuffer(v, n, 16, all.subarray(off, off + vb)); const p = off + vb + ((4 - (vb % 4)) % 4); MeshoptDecoder.decodeIndexBuffer(ix, m, small ? 2 : 4, all.subarray(p, p + ib))
    const u = new Uint16Array(v.buffer), s8 = new Int8Array(v.buffer), I = small ? new Uint16Array(ix.buffer) : new Uint32Array(ix.buffer), [x, y, z, s] = t.at
    for (let i = 0; i < n; i++) { const o = v0 + i; pos[o * 3] = x + u[i * 8] * s; pos[o * 3 + 1] = y + u[i * 8 + 1] * s; pos[o * 3 + 2] = z + u[i * 8 + 2] * s; depth[o] = u[i * 8 + 3] / 1000; vel[o * 4] = s8[i * 16 + 8]; vel[o * 4 + 1] = s8[i * 16 + 9]; vel[o * 4 + 2] = v[i * 16 + 10] >> 1; vel[o * 4 + 3] = v[i * 16 + 11] >> 1 }
    for (let i = 0; i < m; i++) idx[i0 + i] = I[i] + v0; v0 += n; i0 += m
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('depth', new THREE.BufferAttribute(depth, 1)); g.setAttribute('flow', new THREE.BufferAttribute(vel, 4, true)); g.setIndex(new THREE.BufferAttribute(idx, 1)); return g
}
