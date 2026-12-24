// When the visitor stands still, the picture settles into a photograph.
//
// The world slows down and stops, and the same view is drawn again and again into a float buffer: each time from a slightly different place in the pixel,
// lit by a point on the sun's disc and by one direction of the sky, picked by how bright it is, each with shadows of its own. The average has true
// penumbras, true skylight in every corner of the geometry, and no edge or leaf that is not resolved. It starts from the live picture and melts back into it
// when something moves. Parts: still/sequence.ts (where to sample), still/seen.ts (what is in view), still/sky-light.ts (the sky as a lamp),
// still/maps.ts (shadow maps cut to the view), still/variant.ts (second set of programs). Notes: docs/notes/still.md.
import * as THREE from 'three'
import type { Engine } from './engine'
import { CamUniforms, DEPTH_GLSL, Pass, rt } from './post/fullscreen'
import { ASK, PixelFilter, aperture, pair, sunRadius } from './still/sequence'
import { Seen } from './still/seen'
import { SkyLight, type SkySample } from './still/sky-light'
import { StillMaps, type Layout } from './still/maps'
import { Variant } from './still/variant'

export interface StillState {
  /** Settle by itself when nothing moves. */ auto: boolean
  /** The settled picture is on screen. */ active: boolean
  /** 0 .. 1: how far it has come. 1 = nothing left that an eye could see. */ progress: number
  /** Sub-frames so far, and when it stops. */ count: number; goal: number
}

const tick = () => new Promise<void>(r => { const c = new MessageChannel(); c.port1.onmessage = () => { c.port1.close(); r() }; c.port2.postMessage(0) })
const lum = (c: { r: number; g: number; b: number }) => c.r * 0.2126 + c.g * 0.7152 + c.b * 0.0722
/** Seconds without any change before the picture begins to settle. */
const WAIT = 0.12
/** Angular radius of the sun and the moon. */
const DISC = 0.00465

export class Still {
  state: StillState = { auto: false, active: false, progress: 0, count: 0, goal: 512 }
  maps: StillMaps; variant: Variant; seen: Seen; sky: SkyLight
  /** Directions of the sky per sub-frame. */
  skies = 1
  /** Sub-frames per frame, for tests and recordings. 0: as many as the machine can do. */
  steady = 0
  private r: THREE.WebGLRenderer
  private cam: CamUniforms
  private camera = new THREE.PerspectiveCamera()
  private sub: THREE.WebGLRenderTarget
  private air = rt(4, 4)
  private sum = rt(4, 4, { type: THREE.FloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter })
  private out = rt(4, 4)
  private addPass: Pass; private meanPass: Pass
  private filter = new PixelFilter(1.8)
  private n = 0; private w = 1; private seed = 0
  private phase: 'live' | 'ask' | 'run' = 'live'; private turn = 0
  private calm = 0; private tempo = 1; private fade = 0; private quantum = 1; private owed = 0; private last = 0; private fences: WebGLSync[] = []
  private ref = new Float64Array(64); private cur = new Float64Array(64); private pre = 1; private sig = 0; private warm = 0
  private mix = rt(4, 4); private meltPass: Pass; private stillVP = new THREE.Matrix4()
  private fwd = new THREE.Vector3(); private pixel = 1e-3; private base = new THREE.Matrix4(); private world = new THREE.Matrix4()
  private px = new Uint8Array(4)

  constructor(private e: Engine, stock: Function) {
    const r = this.r = e.renderer; this.gl = r.getContext() as WebGL2RenderingContext; this.gl.getExtension('EXT_float_blend')
    this.cam = new CamUniforms(r.capabilities.reversedDepthBuffer); this.seen = new Seen(r, this.cam); this.sky = new SkyLight(r); this.maps = new StillMaps(r, stock); this.variant = new Variant(this.maps.uniforms); this.sub = this.variant.target(4, 4)
    this.addPass = new Pass('still-add', `uniform sampler2D tIn; uniform float uW; void main(){ vec3 c = texelFetch(tIn, ivec2(gl_FragCoord.xy), 0).rgb; if (!(dot(c, vec3(1.)) < 1e7)) c = vec3(0.); gl_FragColor = vec4(max(c, vec3(0.)) * uW, uW); }`, { tIn: { value: null }, uW: { value: 1 } },
      { transparent: true, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneFactor })
    this.meanPass = new Pass('still-mean', `uniform sampler2D tSum; void main(){ vec4 s = texelFetch(tSum, ivec2(gl_FragCoord.xy), 0); gl_FragColor = vec4(s.rgb / max(s.a, 1e-20), 1.); }`, { tSum: { value: this.sum.texture } })
    // What is left of the settled picture, laid over the live one where it still belongs: seen from the new place, and only on the same surfaces.
    this.meltPass = new Pass('still-melt', `${DEPTH_GLSL} varying vec2 vUv; uniform sampler2D tLive, tStill; uniform highp sampler2D tZ, tStillZ; uniform mat4 uStillVP; uniform float uMix, uGain;
      void main(){ vec3 c = texture2D(tLive, vUv).rgb; float d = texture2D(tZ, vUv).r; bool far = isSky(d); vec3 w = worldRay(vUv); vec4 q = uStillVP * (far ? vec4(w, 0.) : vec4(uCamPos + w * viewDist(d), 1.)); vec2 u = q.xy / q.w * .5 + .5;
        if (q.w <= 0. || max(abs(u.x - .5), abs(u.y - .5)) > .5) { gl_FragColor = vec4(c, 1.); return; }
        // Leaves and blades are never at quite the same depth: it is enough if something close by is.
        ivec2 c0 = ivec2(u * vec2(textureSize(tStillZ, 0))), S = textureSize(tStillZ, 0) - 1; float lo = 1e9, hi = 0.; for (int y = -1; y < 2; y++) for (int x = -1; x < 2; x++) { float t = viewDist(texelFetch(tStillZ, clamp(c0 + ivec2(x, y) * 2, ivec2(0), S), 0).r); lo = min(lo, t); hi = max(hi, t); }
        float z = far ? uDepthK.w : q.w, k = exp(-max(max(lo - z, z - hi), 0.) / (.03 * z + .05)); gl_FragColor = vec4(mix(c, texture2D(tStill, u).rgb * uGain, uMix * k), 1.); }`,
      { tLive: { value: null }, tStill: { value: this.out.texture }, tZ: { value: null }, tStillZ: { value: this.sub.depthTexture }, uStillVP: { value: this.stillVP }, uMix: { value: 0 }, uGain: { value: 1 }, ...this.cam.u })
    e.pipeline.after = hdr => this.after(hdr); e.pipeline.afterOn = () => this.state.active || this.state.auto || this.fade > 0; e.ctx.still = this.state; const f = e.flags.get('still'); this.state.auto = f !== null && f !== '0'     // ?still=1. Off until its second set of shaders no longer makes a walk stop for a second (docs/notes/speed.md)
  }

  private layout(): Layout {
    const q = this.e.state.quality, S = q === 'low' || q === 'medium' ? 2048 : 4096
    return { size: S, key: { levels: 4, tile: S }, sky: { lights: this.skies, levels: 4, tile: S / 2 } }
  }

  private resize(): void {
    const s = this.r.getDrawingBufferSize(new THREE.Vector2()); if (this.sum.width === s.x && this.sum.height === s.y) return
    for (const t of [this.sub, this.air, this.sum, this.out, this.mix]) t.setSize(s.x, s.y)
  }

  /** Looks at the picture as it is: what is in view, where the light comes from. */
  private async prepare(now: boolean): Promise<void> {
    const e = this.e, p = e.pipeline, c = this.camera; this.resize(); this.maps.configure(this.layout())
    c.copy(e.camera, false); (c as any)._reversedDepth = (e.camera as any)._reversedDepth; c.matrixAutoUpdate = c.matrixWorldAutoUpdate = false; c.matrixWorld.copy(e.camera.matrixWorld); c.matrixWorldInverse.copy(e.camera.matrixWorldInverse); c.projectionMatrix.copy(e.camera.projectionMatrix)
    this.base.copy(c.projectionMatrix); this.world.copy(c.matrixWorld); c.getWorldDirection(this.fwd); this.pixel = (2 * Math.tan(THREE.MathUtils.degToRad(c.fov / 2))) / this.sum.height
    const a = this.seen.read(p.depth, e.camera, now), b = this.sky.read(e.sky.probe.cube.texture, e.sky.probeGain, now); this.sig = this.maps.collect(e.scene); if (!now) await Promise.all([a, b]); else { await a; await b }
    this.sky.plan(this.seen.want)
  }

  private clear(): void { const r = this.r, old = r.getRenderTarget(), c = new THREE.Color(), a = r.getClearAlpha(); r.getClearColor(c); r.setClearColor(0, 0); r.setRenderTarget(this.sum); r.clear(true, false, false); r.setClearColor(c, a); r.setRenderTarget(old); this.n = 0; this.w = 1; this.shown = false }

  private s: SkySample = { dir: new THREE.Vector3(), E: new THREE.Color() }
  private add(t: THREE.Texture, w: number): void { const r = this.r, auto = r.autoClear; this.addPass.u.tIn.value = t; this.addPass.u.uW.value = w; r.autoClear = false; this.addPass.render(r, this.sum); r.autoClear = auto }

  /** One more look at the same view. */
  private look(i: number, weight = 1): void {
    const e = this.e, r = this.r, m = this.maps, q = this.seed, sh = e.shadows.uniforms, K = sh.faKeyDir.value as THREE.Vector3, E = sh.faKeyE.value as THREE.Color, list: { from: number; only?: number }[] = [], turn = pair(i, ASK.turn, q), J = [turn[0], turn[1], pair(i, ASK.time, q)[0]]
    let light = 0; const total = lum(E) + lum(this.sky.flat)
    if (lum(E) > 1e-5 * total) {
      const [u, v] = pair(i, ASK.key, q), rad = sunRadius(u) * DISC, a = 2 * Math.PI * v, t = new THREE.Vector3(0, 1, 0).cross(K).normalize(), b = new THREE.Vector3().crossVectors(K, t), d = K.clone().addScaledVector(t, Math.cos(a) * rad).addScaledVector(b, Math.sin(a) * rad).normalize()
      const only = this.n === 0 ? -1 : i % m.layout.key.levels; m.setKey(light++, d, E, this.seen, this.fwd, this.pixel, J, only); list.push({ from: -1, only })
    }
    const keys = light
    for (let k = 0; k < this.skies; k++) { const [u, v] = pair(i * this.skies + k, ASK.sky, q), s = this.sky.pick(u, v, this.s), g = lum(s.E), f = e.sky.greyer; s.E.setRGB(s.E.r + (g - s.E.r) * f, s.E.g + (g - s.E.g) * f, s.E.b + (g - s.E.b) * f).multiplyScalar(1 / this.skies); m.setSky(light++, k, s.dir, s.E, this.seen, this.fwd, this.pixel, [J[1], (J[0] + k * 0.618) % 1, J[2]]); list.push({ from: k }) }
    this.variant.uniforms.stTown.value.copy(e.sky.town); this.variant.uniforms.stSky.value.copy(e.globals.uSkyE.value); m.uniforms.stN.value.set(light, keys, 1.5 / m.layout.size, i); m.draw(list)
    // where in the pixel, and where in the opening of the lens: the eye moves aside, the picture is sheared back so that the plane in focus stays where it is
    const [x, y] = pair(i, ASK.pixel, q), c = this.camera, P = c.projectionMatrix.copy(this.base).elements, lens = e.pipeline.lens; P[8] += (2 * this.filter.at(x)) / this.sum.width; P[9] += (2 * this.filter.at(y)) / this.sum.height
    if (lens) {
      const [u, v] = pair(i, ASK.lens, q), [ax, ay] = aperture(u, v), R = lens.focalLength / Math.max(lens.aperture, 0.7) / 2000, f = Math.max(lens.focus, 0.2), W = c.matrixWorld.copy(this.world).elements, dx = ax * R, dy = ay * R
      for (let k = 0; k < 3; k++) W[12 + k] += W[k] * dx + W[4 + k] * dy; P[8] -= (P[0] * dx) / f; P[9] -= (P[5] * dy) / f; c.matrixWorldInverse.copy(c.matrixWorld).invert()
    }
    c.projectionMatrixInverse.copy(c.projectionMatrix).invert()
    const fr = (globalThis as any).__trees?.kit?.frame, gf = (e.globals as any).uFrame; if (fr) fr.value = i % 64; if (gf) gf.value = i % 64      // dither patterns move on and average out
    // Nothing moves, so no matrix needs to be worked out again.
    const au = e.scene.matrixWorldAutoUpdate; e.scene.matrixWorldAutoUpdate = false; this.variant.render(r, e.scene, c, this.sub); e.scene.matrixWorldAutoUpdate = au
    this.through(); this.add(this.air.texture, weight); this.n++
  }

  /** The air between the eye and things, as in the live picture. */
  private through(): void {
    const p = this.e.pipeline as any, a = p.air as Pass, u = a.u, keep = [u.tColor.value, u.tDepth.value, u.uAO?.value]; p.cam.update(this.camera)
    u.tColor.value = this.sub.texture; u.tDepth.value = this.sub.depthTexture; if (u.uAO) u.uAO.value = 0; a.render(this.r, this.air); u.tColor.value = keep[0]; u.tDepth.value = keep[1]; if (u.uAO) u.uAO.value = keep[2]
  }

  /** Mean so far, then glow, exposure and film as in the live picture. `same`: nothing new since the last time. */
  private show(same = false): void {
    const p = this.e.pipeline as any, f = p.film.u; if (!same || !this.shown) { this.shown = true; this.meanPass.render(this.r, this.out); p.bloom.render(this.out, 1) }
    f.tColor.value = this.out.texture; f.tBloom.value = p.bloom.texture; if (f.tLocal) f.tLocal.value = p.bloom.around; p.film.render(this.r, null)
  }

  // ---- settling by itself. engine.frame() asks: pace() first, hold() once the camera has moved, draw() instead of the live picture, after() on the live one.

  /** How much time passes for the world in this frame: less and less once nothing moves, all of it again soon after the first touch. */
  pace(dt: number): number {
    this.fade = Math.max(0, this.fade - dt / 0.45); if (!this.state.auto) { this.tempo = 1; return dt }
    const to = this.phase !== 'live' || (this.calm > WAIT && this.warm > 1) ? 0 : 1, d = to - this.tempo; this.tempo += Math.sign(d) * Math.min(Math.abs(d), dt / (to ? 0.4 : 0.55)); return dt * this.tempo * this.tempo * (3 - 2 * this.tempo)
  }

  /** Everything the picture depends on, in one row of numbers. */
  private read(o: Float64Array): number {
    const e = this.e, g = e.globals, w = e.weather.mix as any, c = e.camera; o.set(c.matrixWorld.elements, 0); o.set(c.projectionMatrix.elements, 16); let i = 32
    for (const v of [g.uSunDir.value.x, g.uSunDir.value.y, g.uSunDir.value.z, ...g.uSeason.value.toArray(), g.uSnow.value, g.uLeaf.value, ...Object.values(w) as number[]]) o[i++] = v * 20
    const l = e.pipeline.lens, s = this.r.domElement; o[i++] = s.width; o[i++] = s.height; o[i++] = l?.aperture ?? 0; o[i++] = l ? Math.log(l.focus) * 10 : 0; o[i++] = 'lowmediumhighultra'.indexOf(e.state.quality); return i
  }
  /** Largest change since `o`, in pixels of the picture for the camera, in rough steps of visibility for the rest. */
  private change(o: Float64Array, c: Float64Array, n: number): number {
    const px = 1 / Math.max(this.pixel, 1e-5), near = Math.max(this.seen.near, 0.3); let m = 0; for (let i = 0; i < n; i++) { const d = Math.abs(c[i] - o[i]), k = i < 12 ? d * px : i < 15 ? (d * px) / near : i < 32 ? d * 500 : d * 20; if (k > m) m = k } return m
  }

  /** Watches for change. True: the picture is at rest, this frame is done and the world need not be updated. */
  hold(dt: number): boolean {
    if (!this.state.auto) return false
    const n = this.read(this.cur), d = this.change(this.ref, this.cur, n), moving = d > (this.phase === 'run' ? 0.3 : 0.04) || !!this.e.clock.busy
    if (moving) { this.calm = 0; if (this.phase !== 'live') this.wake() } else this.calm += dt
    if (this.phase !== 'run') this.ref.set(this.cur)
    if (this.phase === 'run' && this.tempo <= 0 && !this.e.busy()) { this.work(); return true }
    return false
  }

  /** Called where the live picture would be drawn. True: this frame shows the settling one. */
  draw(): boolean {
    if (!this.state.auto) return false
    if (this.phase === 'run') { this.work(); return true }
    if (this.warm < 2) { try { const j = this.job ??= this.rehearse(); j.next() } catch (e) { console.warn('[still]', e); this.state.auto = false } return false }
    if (this.phase === 'live' && this.calm > WAIT) {
      if (!(this.job ??= this.programs()).next().done) return false; this.job = null
      const t = ++this.turn; this.phase = 'ask'
      void this.prepare(false).then(() => { if (t !== this.turn || this.phase !== 'ask') return; this.phase = 'run'; this.state.active = true; this.seed = 0; this.quantum = 1; this.owed = 0; this.clear(); this.add((this.e.pipeline as any).film.u.tColor.value, 14); this.r.setRenderTarget(null) }).catch(e => { console.warn('[still]', e); this.state.auto = false; this.wake() })
    }
    return false
  }

  /** Back to the living world. The settled picture melts into it. */
  wake(): void { this.turn++; if (this.phase === 'run' && this.n > 2) { this.fade = 1; this.pre = this.e.sky.pre; this.stillVP.multiplyMatrices(this.base, this.world.clone().invert()) } this.phase = 'live'; this.calm = 0; this.state.active = false; this.state.progress = 0; this.state.count = 0; for (const f of this.fences) this.gl.deleteSync(f); this.fences = [] }

  /** The live picture in linear light, before glow and film. While waking, the rest of the settled one lies over it. */
  after(hdr: THREE.WebGLRenderTarget): THREE.WebGLRenderTarget {
    if (this.fade <= 0) return hdr; const m = (this.e.pipeline as any).meter; if (m && 'wait' in m) m.wait = 8      // the light meter looks again when the live picture is alone
    const u = this.meltPass.u, t = this.fade; this.cam.update(this.e.camera); u.tLive.value = hdr.texture; u.tZ.value = this.e.pipeline.depth; u.uMix.value = t * t * (3 - 2 * t); u.uGain.value = this.e.sky.pre / this.pre; this.meltPass.render(this.r, this.mix); return this.mix
  }

  private gl: WebGL2RenderingContext
  /** As many sub-frames as fit into this frame without making the page wait. */
  private work(): void {
    const gl = this.gl, S = this.state, now = performance.now(), gap = now - this.last; this.last = now
    this.fences = this.fences.filter(f => { const s = gl.clientWaitSync(f, 0, 0); if (s !== gl.ALREADY_SIGNALED && s !== gl.CONDITION_SATISFIED) return true; gl.deleteSync(f); return false })
    if (this.n >= S.goal || (this.fences.length > 1 && !this.steady)) { this.show(true); if (this.fences.length > 1) this.quantum = Math.max(0.3, this.quantum * 0.8); return }
    if (this.steady) this.quantum = this.steady; else if (this.fences.length || gap > 30) this.quantum = Math.max(0.3, this.quantum * 0.85); else if (gap < 21) this.quantum = Math.min(12, this.quantum * 1.12)
    this.owed = Math.min(this.owed + this.quantum, 12); const cpu = performance.now(); let k = 0
    while (this.owed >= 1 && this.n < S.goal && (k === 0 || (performance.now() - cpu) * (1 + 1 / k) < 11)) { this.w *= this.tempo > 0 ? 1.1 : this.n < 70 ? 1.04 : 1; this.look(this.n, this.w); this.owed--; k++ }
    if (this.owed > 1) this.owed = 1
    this.show(k === 0); if (k) { this.fences.push(gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0)!); gl.flush() }
    S.count = this.n; S.progress = Math.min(1, Math.log2(1 + this.n) / Math.log2(1 + Math.min(S.goal, 256)))
    // Something is still arriving: take it into the shadows, and begin again from what is on screen when the last of it is there.
    const b = this.e.busy(); if (b ? ++this.beat % 6 === 0 : this.late) { const s = this.maps.collect(this.e.scene); if (s !== this.sig || !b) { this.sig = s; this.clear(); this.add(this.out.texture, 6) } } this.late = b
  }
  private late = false; private beat = 0; private shown = false

  /** Everything that takes time only once, a little in every live frame after loading, so that the first rest begins without a hitch. */
  private *rehearse(): Generator<void> {
    const e = this.e, r = this.r, m = this.maps; while (e.busy()) yield
    this.resize(); yield; m.configure(this.layout()); yield; yield* this.programs()
    let there = false; this.prepare(false).then(() => { there = true }, () => { there = true }); while (!there) yield
    const up = new THREE.Vector3(0.3, 0.9, 0.2).normalize(), white = new THREE.Color(1, 1, 1), J = [0.5, 0.5, 0.5]; m.setKey(0, up, white, this.seen, this.fwd, this.pixel, J); for (let k = 0; k < this.skies; k++) m.setSky(1 + k, k, up, white, this.seen, this.fwd, this.pixel, J)
    for (let l = 0; l < m.layout.key.levels; l++) { m.draw([{ from: -1, only: l }]); yield } for (let k = 0; k < this.skies; k++) for (let l = 0; l < m.layout.sky.levels; l++) { m.draw([{ from: k, only: l }]); yield }
    // One part of the world after the other, so that no single frame pays for all of it.
    const all = e.scene.children, lots = Math.max(1, Math.ceil(all.length / 12)); for (let i = 0; i < all.length; i += lots) { const seen = all.map(o => o.visible); all.forEach((o, k) => { if (k < i || k >= i + lots) o.visible = false }); this.variant.render(r, e.scene, this.camera, this.sub); all.forEach((o, k) => { o.visible = seen[k] }); r.setRenderTarget(null); yield }
    this.through(); this.clear(); this.add(this.air.texture, 1); yield; this.meanPass.render(r, this.out); const f = this.fade; this.fade = 0.5; this.after(this.out); this.fade = f; r.setRenderTarget(null); this.warm = 2; this.job = null
  }
  /** Second programs for whatever does not have one yet. The driver builds them in the background, a few at a time. */
  private *programs(): Generator<void> {
    const e = this.e, todo = this.variant.missing(e.scene); while (todo.length) { this.variant.build(this.r, e.scene, e.camera, todo.splice(0, 3), this.sub); do yield; while (!this.variant.ready(this.r)) }
  }
  private job: Generator<void> | null = null

  private sync(): void { const gl = this.r.getContext() as WebGL2RenderingContext; this.r.setRenderTarget(null); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, this.px) }

  /** The settled picture at once: n sub-frames of the view as it stands, left on the canvas. For stills, screenshots and tests. */
  async take(n = 256, o: { seed?: number; more?: boolean; each?: (i: number) => void } = {}): Promise<{ n: number; ms: number }> {
    const e = this.e, t0 = performance.now(), miss = this.variant.missing(e.scene)
    if (miss.length) { this.resize(); this.variant.build(this.r, e.scene, e.camera, miss, this.sub); const t = performance.now(); while (!this.variant.ready(this.r) && performance.now() - t < 120000) await new Promise(r => setTimeout(r, 20)) }
    if (!o.more) { await this.prepare(true); this.clear(); this.seed = o.seed ?? 0 }
    const t1 = performance.now(); for (let i = 0; i < n; i++) { this.look(this.n); if (i % 4 === 3) { this.sync(); await tick() } o.each?.(this.n) }
    this.show(); this.sync(); this.state.count = this.n; return { n: this.n, ms: (performance.now() - t1) / n, build: Math.round(t1 - t0) } as any
  }
}

export { aperture }
