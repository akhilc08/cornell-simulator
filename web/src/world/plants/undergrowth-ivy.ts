// Creeper on old walls. The leaf clusters were placed on the real landmark models (geo/plants/ivy.mjs), hanging like shingles, crimson in October, bare stems in winter.
import * as THREE from 'three'
import type { Ctx } from '../../core/types'
import { SprigBuilder } from './shrubs'

interface Patch { name: string; kind: 'creeper' | 'evergreen'; first: number; count: number; stem: number; stems: number; box: number[] }

export class Ivy {
  readonly group = new THREE.Group()
  private list: { p: Patch; geo: THREE.InstancedBufferGeometry; mesh: THREE.Mesh; box: THREE.Box3; grow: { value: number } }[] = []
  detail = 1
  /** 0..1 while it grows in. */
  come = 1
  private constructor(private ctx: Ctx) { this.group.name = 'ivy' }

  static async load(ctx: Ctx, atlas: THREE.Texture): Promise<Ivy | null> {
    if (!await ctx.assets.exists('plants/ivy.json')) return null
    const j = await ctx.assets.json<any>('plants/ivy.json'), F = new Float32Array(await ctx.assets.bin('plants/' + j.file)), v = new Ivy(ctx); if (!j.leaves) return null
    // One cluster: leaves overlap downwards, each tilted a little out from the wall. Local frame: z away from the wall, y up.
    const b = new SprigBuilder(5), N = 7; for (let i = 0; i < N; i++) { const a = b.rnd(-0.9, 0.9), s = b.rnd(0.075, 0.125), out = b.rnd(0.12, 0.5); b.leaf(12, [b.rnd(-0.075, 0.075), b.rnd(-0.02, 0.1), b.rnd(0, 0.03)], [Math.sin(a) * 0.8, -Math.cos(a), out], [0, 0.35, 1], s, s * 0.95, { droop: -0.35, fold: 0.3, seg: 2 }) }
    const U = { tLeaves: { value: atlas }, uEver: { value: 0 } }
    for (const p of j.patches as Patch[]) {
      if (!p.count) continue
      const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(b.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(b.n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(b.uv, 2)); g.setIndex(b.idx)
      const I = new THREE.InstancedInterleavedBuffer(F.slice(p.first * 8, (p.first + p.count) * 8), 8); g.setAttribute('iP', new THREE.InterleavedBufferAttribute(I, 3, 0)); g.setAttribute('iN', new THREE.InterleavedBufferAttribute(I, 3, 3)); g.setAttribute('iS', new THREE.InterleavedBufferAttribute(I, 2, 6)); g.instanceCount = p.count
      const grow = { value: 1 }, u = { ...U, uGrow: grow, uEver: { value: p.kind === 'evergreen' ? 1 : 0 } }, m = new THREE.MeshLambertMaterial({ side: THREE.DoubleSide }), V = /* glsl */`
        vec3 Nw = normalize(iN), Xw = normalize(cross(vec3(0., 1., 0.), Nw)), Yw = cross(Nw, Xw); float r = iS.x, r2 = fract(r * 57.3), r3 = fract(r * 131.7), cover = uEver > .5 ? 1. : dot(uSeason, vec4(.9, 1., .74 + .26 * iS.y, 0.)), on = step(r3, cover), ang = (r2 - .5) * 1.2; mat2 T = mat2(cos(ang), -sin(ang), sin(ang), cos(ang));
        vec3 lp = position * mix(.8, 1.25, r) * uGrow * on * mix(1., .72, uSeason.x * (1. - uEver)); lp.xy = T * lp.xy; vec3 ln = normal; ln.xy = T * ln.xy; lp.z += sin(uTime * (1.5 + r) + r2 * 6.3) * .006 * length(uWind.xz) * step(position.y, 0.);
        vec3 transformed = iP + Xw * lp.x + Yw * lp.y + Nw * lp.z, objectNormal = normalize(Xw * ln.x + Yw * ln.y + Nw * ln.z); vU2 = uv; vR = vec4(r, r2, iS.y, 0.);`
      const wire = (m: THREE.Material, depth: boolean) => { m.onBeforeCompile = s => {
        Object.assign(s.uniforms, ctx.globals, u); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 iP, iN; attribute vec2 iS; uniform float uGrow, uEver, uTime; uniform vec4 uSeason; uniform vec3 uWind; varying vec2 vU2; varying vec4 vR;')
        if (depth) { s.vertexShader = s.vertexShader.replace('#include <begin_vertex>', V); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vU2; uniform sampler2D tLeaves;').replace('#include <map_fragment>', 'if (texture2D(tLeaves, vU2).a < .45) discard;'); return }
        s.vertexShader = s.vertexShader.replace('#include <beginnormal_vertex>', V).replace('#include <begin_vertex>', '')
        s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vU2; varying vec4 vR; uniform sampler2D tLeaves; uniform vec4 uSeason; uniform float uEver;').replace('#include <color_fragment>', /* glsl */`{ vec4 q = texture2D(tLeaves, vU2); if (q.a < .45) discard; vec3 c = q.rgb; float l = dot(c, vec3(.3, .6, .1)) / .08;
          // October: outer leaves go first, green to orange to deep red.
          float turn = clamp(uSeason.z * (1. - uEver) * (1.45 - .55 * vR.z + (vR.x - .5) * .9), 0., 1.); vec3 red = mix(vec3(.36, .035, .028), vec3(.46, .13, .025), smoothstep(.62, .95, vR.y)); red = mix(red, vec3(.52, .23, .03), smoothstep(.55, .8, fract(vR.y * 7.7 + vR.x * 3.1)) * .85); red = mix(red, vec3(.17, .018, .024), step(vR.y, .15));      // crimson, orange and gold side by side, as on the Uris terrace
          c = mix(c * mix(vec3(1.), vec3(1.08, 1.28, .62), uSeason.x * (1. - uEver)) * mix(vec3(1.15, 1.02, .8), vec3(.9, 1., 1.05), vR.y), red * l, turn); c = mix(c, c * vec3(1.05, .8, .85), uSeason.w * uEver); diffuseColor.rgb = c * mix(.72, 1.2, vR.x); }`) } }
      wire(m, false); m.customProgramCacheKey = () => 'ivy'; ctx.shade(m, { snow: 0.5, translucent: 0.35 })
      const mesh = new THREE.Mesh(g, m); mesh.name = 'ivy-' + p.name; g.boundingSphere = new THREE.Box3(new THREE.Vector3(p.box[0], p.box[1], p.box[2]), new THREE.Vector3(p.box[3], p.box[4], p.box[5])).getBoundingSphere(new THREE.Sphere()); g.boundingSphere.radius += .6; mesh.castShadow = mesh.receiveShadow = true; mesh.userData.shadow = { max: 0.03 }; const d = new THREE.MeshDepthMaterial({ side: THREE.DoubleSide }); wire(d, true); d.customProgramCacheKey = () => 'ivy-depth'; mesh.customDepthMaterial = d
      v.list.push({ p, geo: g, mesh, grow, box: new THREE.Box3(new THREE.Vector3(p.box[0], p.box[1], p.box[2]), new THREE.Vector3(p.box[3], p.box[4], p.box[5])) }); v.group.add(mesh)
    }
    // Stems: thin ribbons lying on the stone.
    const L = F.subarray(j.leaves * 8), pos: number[] = [], nor: number[] = [], idx: number[] = [], a = new THREE.Vector3(), e = new THREE.Vector3(), n = new THREE.Vector3(), x = new THREE.Vector3()
    for (const p of j.patches as Patch[]) { n.set(0, 0, 0); for (let i = 0; i < Math.min(60, p.count); i++) n.add(a.fromArray(F, (p.first + i) * 8 + 3)); n.normalize()
      for (let i = p.stem; i < p.stem + p.stems; i++) { a.fromArray(L, i * 7); e.fromArray(L, i * 7 + 3); const r = L[i * 7 + 6]; x.copy(e).sub(a).normalize().cross(n).normalize(); const k = pos.length / 3; for (const q of [a, e]) for (const s of [-1, 1]) { pos.push(q.x + x.x * s * r + n.x * 0.004, q.y + x.y * s * r + n.y * 0.004, q.z + x.z * s * r + n.z * 0.004); nor.push(n.x * 0.6 + x.x * s, n.y * 0.6 + x.y * s, n.z * 0.6 + x.z * s) } idx.push(k, k + 1, k + 2, k + 1, k + 3, k + 2) } }
    if (idx.length) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setIndex(idx); const m = ctx.shade(new THREE.MeshLambertMaterial({ color: new THREE.Color(0.105, 0.075, 0.052), side: THREE.DoubleSide }), { snow: 0.2 }), me = new THREE.Mesh(g, m); me.name = 'ivy-stems'; me.receiveShadow = true; v.group.add(me) }
    return v
  }

  update(): void {
    const c = this.ctx.camera, lens = Math.tan(THREE.MathUtils.degToRad(c.fov / 2)) / 0.57735
    // Fewer, larger clusters further away.
    for (const q of this.list) { const d = Math.max(1, q.box.distanceToPoint(c.position) * lens), k = Math.min(3.2, Math.max(1, d / 11)); q.mesh.visible = d < 420; q.grow.value = k; q.geo.instanceCount = Math.max(1, Math.round(this.come * q.p.count * Math.min(1, 1 / (k * k)) * Math.min(1, this.detail))) }
  }
}
