// Every material exists twice: as it is drawn live, and for the still picture, where the light of the sky comes from single directions with real shadows and
// the baked volume adds only what other surfaces throw back. The second kind is made by swapping the functions that ctx.shade() put in (same names, other
// bodies), so whatever a material does with its light, it does the same in both. Nothing here touches the live programs.
//
// How three.js is brought to keep two programs per material without recompiling at every change: programs are looked up by the colour space of the target.
// The still target has a colour space of its own, equal to the linear one in every number, so three keeps a second program for it and swaps in no time.
import * as THREE from 'three'
import { FA_LIGHT_GLSL } from '../light-volume'
import { FA_SHADOW_GLSL } from '../shadows'
import { STILL_SHADOW_GLSL } from './maps'

const SPACE = 'far-above-still'
const cm = THREE.ColorManagement as any
if (cm.spaces && !cm.spaces[SPACE]) cm.define({ [SPACE]: { ...cm.spaces[THREE.LinearSRGBColorSpace] } })

/** The baked light without its sky. It is added BELOW the live code: what that declares (faLampPart, faLeafLamp, faLeafHold) must not be declared here again. */
const LIGHT = FA_LIGHT_GLSL.replace(/\bvec3 (faAmbient(?:Ground|Leaf)?)\(/g, 'vec3 $1Live(') + /* glsl */`
#ifndef FA_STILL_LIGHT
#define FA_STILL_LIGHT
uniform float stBounceGain; uniform vec3 stTown, stSky;      // the town's light at night, which is in no picture of the sky (radiance); all light of the sky on open ground, for telling lamp light apart
vec3 stTownOn(vec3 P, vec3 N) { return dot(stTown, vec3(1.)) > 0. ? stTown * PI * faSkyVis(P, N) : vec3(0.); }
vec3 stBounce(vec3 P, vec3 N) { return faLvBounce(P, N, faLvAbove(P), false) * stBounceGain; }
#ifdef ST_LIVE_AMBIENT
vec3 faAmbient(vec3 P, vec3 N) { return faAmbientLive(P, N); }
#else
vec3 faAmbient(vec3 P, vec3 N) { return stBounce(P, N) + stTownOn(P, N) + (faLampPart = faLamps(P, N)); }
#endif
vec3 faAmbientGround(vec3 P, vec3 N) {
  float h = faLvAbove(P); vec3 o = faLvBounce(P, N, h, false) * stBounceGain + stTownOn(P, N);
  if (dot(faLvLamp, vec3(1.)) > 0.) { vec2 u = (P.xz - faLvGndBox.xy) * faLvGndBox.zw; float b = texture(faLvGnd, u).b; o += faLampPart = faLvLamp * (b * b * faLvIn(u, vec2(1.), .02) * faLvMix.z * (1. - smoothstep(1.5, 3., abs(h))) * max(N.y, 0.)); }
  return o;
}
vec3 faAmbientLeaf(vec3 P) { return faLvBounce(P, vec3(0.), faLvAbove(P), true) * stBounceGain + .7 * stTownOn(P, vec3(0., 1., 0.)) + (faLeafLamp = faLampsLeaf(P)); }
#endif
`

/** Alpha of the still target: 2 + thirty steps for the share of bounced light + albedo. 1 or less: a material that says nothing. */
export const UNPACK_GLSL = /* glsl */`
void stUnpack(float a, out float share, out float albedo) { if (a < 1.5) { share = 0.; albedo = 0.; } else { a -= 2.; float s = floor(a); share = s / 30.; albedo = (a - s); } }
`
const PACK = /* glsl */`
{ const vec3 L = vec3(.2126, .7152, .0722); float s = dot(reflectedLight.indirectDiffuse, L) / max(dot(outgoingLight, L), 1e-7); gl_FragColor.a = 2. + floor(clamp(s, 0., 1.) * 30. + .5) + clamp(dot(diffuseColor.rgb, L), 0., .96); }
`

type Shader = THREE.WebGLProgramParametersWithUniforms

export class Variant {
  /** True while programs for the still target are being chosen. */
  on = false
  uniforms: Record<string, THREE.IUniform> = { stBounceGain: { value: 1 }, stTown: { value: new THREE.Color(0, 0, 0) }, stSky: { value: new THREE.Color(0, 0, 0) } }
  private known = new WeakSet<THREE.Material>()
  private made = new WeakSet<THREE.Material>()
  private odd = new Set<string>()

  constructor(maps: Record<string, THREE.IUniform>) { Object.assign(this.uniforms, maps) }

  /** A target that brings out the second programs. */
  target(w: number, h: number): THREE.WebGLRenderTarget {
    const depthTexture = new THREE.DepthTexture(w, h, THREE.FloatType), t = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, depthTexture, depthBuffer: true, colorSpace: SPACE as any, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter })
    ;(t as any).isXRRenderTarget = true; return t
  }

  /** Draws the scene with the still programs. */
  render(r: THREE.WebGLRenderer, scene: THREE.Scene, camera: THREE.Camera, target: THREE.WebGLRenderTarget): void {
    this.on = true; try { r.setRenderTarget(target); r.clear(); r.render(scene, camera) } finally { this.on = false }
  }

  /** Gives a material its second kind. Only those that went through ctx.shade(). */
  private adopt(m: THREE.Material): void {
    if (this.known.has(m)) return; this.known.add(m)
    const a = Object.getOwnPropertyDescriptor(m, 'onBeforeCompile'), k = Object.getOwnPropertyDescriptor(m, 'customProgramCacheKey'); if ((m as any).isShaderMaterial || !a?.get || !k?.get) return
    // three.js keeps one set of uniforms per material, that of the program built last. So the live kind has to know ours too, although it never reads them.
    const compile = () => { const f = a.get!.call(m), still = this.on; return (s: Shader, r: THREE.WebGLRenderer) => { f(s, r); Object.assign(s.uniforms, this.uniforms); if (still) try { this.patch(s, m) } catch (e: any) { this.complain(m, e.message) } } }
    const key = () => { const f = k.get!.call(m); return this.on ? () => f() + '|still1' : f }
    Object.defineProperty(m, 'onBeforeCompile', { configurable: true, enumerable: false, get: compile, set: f => a.set!.call(m, f) }); Object.defineProperty(m, 'customProgramCacheKey', { configurable: true, enumerable: false, get: key, set: f => k.set!.call(m, f) })
  }
  private complain(m: THREE.Material, what: string): void { const t = `${m.name || m.type}: ${what}`; if (!this.odd.has(t)) { this.odd.add(t); console.warn('[still] ' + t) } }

  private patch(s: Shader, m: THREE.Material): void {
    let f = s.fragmentShader; if (!f.includes(FA_SHADOW_GLSL)) return
    // Panes look into rooms and have reflections of their own: they keep the live light of the sky and take only the sun from here.
    const pane = m.name === 'arch-glass', swap = (a: string | RegExp, b: string) => { const g = f.replace(a as any, () => b); if (g === f) this.complain(m, 'not found: ' + String(a).slice(0, 60)); f = g }
    swap(FA_SHADOW_GLSL, STILL_SHADOW_GLSL); swap(FA_LIGHT_GLSL, (pane ? '#define ST_LIVE_AMBIENT\n' : '') + LIGHT)
    const lit = f.includes('#include <lights_fragment_begin>'); if (!lit) { s.fragmentShader = f; return }
    // One pass through ctx.shade()'s block of direct light for every light of this sub-frame.
    const at = /#if defined\( RE_Direct \)\s*\{/.exec(f)
    if (at) {
      const open = at.index + at[0].length - 1; let d = 0, end = open; for (; end < f.length; end++) { if (f[end] === '{') d++; else if (f[end] === '}' && --d === 0) break }
      // The shade of clouds and the glitter of snow belong to the sun alone: the clouds are in the picture of the sky already.
      let body = f.slice(open + 1, end).replace('float faSh = vFaCloud;', 'float faSh = stA[stI].z > .5 ? 1. : vFaCloud;').replace('if (faPx < .06)', 'if (stA[stI].z < .5 && faPx < .06)')
      if (body.includes('vFaCloud') && !body.includes('.5 ? 1. : vFaCloud')) this.complain(m, 'cloud shade falls on skylight')
      f = f.slice(0, open) + /* glsl */`
        float stRough = 1.;
        #ifdef STANDARD
          stRough = smoothstep(.3, .6, material.roughness);
        #endif
        for (stI = 0; stI < int(stN.x); stI++) { ${pane ? 'if (stA[stI].z > .5) continue;' : ''}
          vec3 stS = reflectedLight.directSpecular;
          { ${body} }
          // Smooth surfaces mirror the whole sky (below), rough ones take its gleam from the same single directions as its light.
          if (stA[stI].z > .5) reflectedLight.directSpecular = mix(stS, reflectedLight.directSpecular, stRough);
        }
        stI = 0;` + f.slice(end + 1)
    } else this.complain(m, 'no block of direct light')
    if (!pane) {
      swap(/mix\(\s*faSkyOpen\(\s*faWN\s*\),\s*faAmbient\(\s*vFaPos,\s*faWN\s*\),\s*uShadeOpt\.z\s*\)/, 'faAmbient(vFaPos, faWN)')
      if ((m as any).isMeshStandardMaterial) swap(/radiance \*= mix\(1\., faSkyVis\(vFaPos, r\), uShadeOpt\.z\);/, `{ float v = mix(1., faSkyVis(vFaPos, r), uShadeOpt.z); vec3 b = stBounce(vFaPos, r) * RECIPROCAL_PI; radiance = mix(radiance * v + b * (1. - v), b, stRough); }`)
    }
    if (!m.transparent) swap('#include <tonemapping_fragment>', PACK + '\n#include <tonemapping_fragment>')
    s.fragmentShader = f
  }

  /** Materials in the scene whose second program does not exist yet, one object for each. */
  missing(scene: THREE.Object3D): THREE.Object3D[] {
    const out: THREE.Object3D[] = []
    scene.traverse((o: any) => {
      if (!(o.isMesh || o.isPoints || o.isLine || o.isSprite) || !o.material) return
      for (const m of Array.isArray(o.material) ? o.material : [o.material]) { if (this.made.has(m)) continue; this.adopt(m); this.made.add(m); out.push(o) }
    })
    return out
  }

  /** Starts building the second programs of some objects. The graphics driver works on them in the background. */
  build(r: THREE.WebGLRenderer, scene: THREE.Scene, camera: THREE.Camera, some: THREE.Object3D[], target: THREE.WebGLRenderTarget): void {
    if (!some.length) return
    const old = r.getRenderTarget(), hold = new THREE.Object3D(); hold.children = some.map(o => { const p: any = Object.create(o); p.children = []; return p })
    this.on = true; try { r.setRenderTarget(target); r.compile(hold, camera, scene) } finally { this.on = false; r.setRenderTarget(old) }
  }
  /** True once the driver has finished with all of them. */
  ready(r: THREE.WebGLRenderer): boolean { for (const p of (r.info.programs ?? []) as any[]) if (!p.isReady()) return false; return true }
}
