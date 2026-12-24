// The engine: renderer, clock, seasons, world modules, and the small API that the interface and the capture tool use.
import { lamps } from './lamps'
import * as THREE from 'three'
import { lookAhead } from './ahead'
import type { Ctx, Globals, Quality, Season, WorldModule, Pickable } from './types'
import { AssetStore } from './assets'
import { Colliders, Ground } from './ground'
import { Events } from './events'
import { createShade } from './shade'
import { SunShadows } from './shadows'
import { createLightVolume, type LightVolume } from './light-volume'
import { Sky } from './sky'
import { Pipeline } from './pipeline'
import { QualityControl } from './quality'
import { Uploads, behindFirst, sendGeometry, takeShared, pace } from './uploads'
import { Hidden } from './hidden'
import { hero } from './controls/hero'
import { VIEWS, resolvePoint, type View } from './views'
import { Clock } from './api-clock'
import { Controls } from './controls'
import { Space, type P3 } from './controls/space'
import { Probe, owner, type Picked } from './picking'
import { fovFor, type Lens } from './camera'
import type { Weather } from '../ui/host'
import { loadGround } from '../world/terrain/ground-data'
import { greyBuildings, greyTerrain } from './greybox'

// three.js calls this on every camera it renders with when depth is reversed, but a bare THREE.Camera (used for full-screen passes) has none.
;(THREE.Camera.prototype as any).updateProjectionMatrix ??= function () {}
const tick = () => new Promise<void>(r => { const c = new MessageChannel(); c.port1.onmessage = () => { c.port1.close(); r() }; c.port2.postMessage(0) })

/** Parts of the world that nobody sees from the quad. */
const FAR = /(^|\/)(bridges|gorge|town|water)\.ts$/
/** Right behind the first picture, before anything gets finer: from the quad one sees only a strip of it between the halls, and it comes out of the haze. */
const NEXT = /(^|\/)(valley)\.ts$/

export class Engine {
  flags = new URLSearchParams(location.search)
  scene = new THREE.Scene()
  camera = new THREE.PerspectiveCamera(50, 1, 0.1, 120000)
  renderer: THREE.WebGLRenderer
  assets: AssetStore
  ground = new Ground()
  colliders = new Colliders()
  pickables: Pickable[] = []
  events = new Events()
  globals: Globals
  ctx: Ctx
  sky: Sky
  light: LightVolume
  shadows: SunShadows
  pipeline: Pipeline
  /** Quality level and the resolution that adapts to the machine. */
  quality: QualityControl
  private uploads: Uploads
  hidden: Hidden
  modules = new Map<string, { mod?: WorldModule; state: 'loading' | 'ready' | 'error' | 'skipped'; error?: string; progress: number; ms?: number }>()
  state = { hour: 16.9, season: 'autumn' as Season, quality: 'high' as Quality, view: '' }
  clock: Clock
  space: Space
  controls: Controls
  probe: Probe
  /** Weather as a blend: engine.weather.mix holds weights that sum to 1. */
  get weather() { return this.clock.weather }
  target = new THREE.Vector3(0, 250, 0)
  /** The settled picture (core/still.ts), or null while it is not there. */
  still: import('./still').Still | null = null
  private shot: boolean
  /** Off while a capture places the camera itself. ?drive=1 turns the controls on in a capture (tools/clip --smooth). */
  private driven = true
  private last = 0
  private pageMs = 0
  private fps = 0
  private grey: THREE.Object3D[] = []
  private worldDone = false
  private beat = 0
  private beat2 = 0
  /** With a loading picture in front there is no point in drawing every frame before the world is there. */
  quiet = false
  /** Where a visit begins when the address does not say (main.ts). */
  home: string | View = 'signature'
  onPart: (id: string, f: number) => void = () => {}

  constructor(private el: HTMLElement) {
    this.shot = this.flags.has('shot'); this.driven = !this.shot || this.flags.has('drive')
    const r = this.renderer = new THREE.WebGLRenderer({ antialias: false, alpha: false, depth: false, stencil: false, powerPreference: 'high-performance', reversedDepthBuffer: true, preserveDrawingBuffer: this.shot } as any)
    r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.info.autoReset = false; r.toneMapping = THREE.NoToneMapping
    el.appendChild(r.domElement)
    this.assets = new AssetStore(r)
    this.globals = {
      uTime: { value: 0 }, uSunDir: { value: new THREE.Vector3(0, 1, 0) }, uSunE: { value: new THREE.Color(1, 1, 1) }, uSkyE: { value: new THREE.Color(0.2, 0.2, 0.3) }, uMoonDir: { value: new THREE.Vector3(0, 1, 0) },
      uNight: { value: 0 }, uDusk: { value: 0 }, uSeason: { value: new THREE.Vector4(0, 0, 1, 0) }, uLeaf: { value: 1 }, uSnow: { value: 0 }, uWet: { value: 0 }, uWind: { value: new THREE.Vector3(0.7, 0, 0.25) }, uNits: { value: 1 / 30000 }, uMove: { value: 0 }, uSharp: { value: 1 }, uMe: { value: new THREE.Vector3() }, uFrame: { value: 0 },
    }
    this.light = createLightVolume(this.globals, { nits: this.globals.uNits })
    const stock = (r.shadowMap as any).render; this.shadows = new SunShadows(r, this.globals)
    void import('./still').then(m => { this.still = new m.Still(this, stock) }).catch(e => console.warn('[still]', e))
    const { shade } = createShade(this.globals, this.light.uniforms, this.shadows.uniforms, () => this.sky.clouds.shadow as any)
    this.hidden = new Hidden(r, this.scene, this.camera); this.hidden.on = !this.flags.has('nohide')
    this.uploads = new Uploads(r); this.uploads.add(this.light.uniforms); this.uploads.add(this.shadows.uniforms)
    this.scene.matrixWorldAutoUpdate = false      // once a frame, in frame(), not once per picture and shadow map
    r.debug.checkShaderErrors = this.shot          // asking for errors makes the page wait for the compiler; captures still report them
    this.pipeline = new Pipeline(r, this.globals); this.quality = new QualityControl(r, this.shadows); this.quality.adaptive = !this.shot && !this.flags.has('aascale'); if (!this.flags.has('aascale')) this.quality.attach(this.pipeline.aa)
    if (!this.flags.has('quality')) this.quality.apply2 = r => {
      if (r.q !== this.state.quality) { this.state.quality = r.q; this.adapt = [...[...this.modules.values()].filter(m => m.state === 'ready').map(m => () => m.mod?.setQuality?.(this.state.quality, this.ctx)), () => this.events.emit('quality', this.state.quality)] }     // one part of the world a frame, so that nobody feels it. Not setQuality(): new shadow maps would make a hitch of their own
      this.shadows.pace = r.shadows; if (r.out !== this.quality.output && !this.flags.has('dpr')) { this.quality.output = r.out; this.resize() }
    }
    this.quality.arriving = () => this.assets.pending > 0 || this.adapt.length > 0
    this.sky = new Sky(r, this.scene, this.globals); this.scene.remove(this.sky.sun, this.sky.sun.target)
    const self = this
    this.ctx = {
      prepare: (...o: THREE.Object3D[]) => this.prepare(o),
      scene: this.scene, camera: this.camera, renderer: r, globals: this.globals, get quality() { return self.state.quality }, flags: this.flags, assets: this.assets, shade,
      heightAt: (x, z, fromY) => this.ground.sample(x, z, fromY).y,
      surfaceAt: (x, z) => this.ground.sample(x, z).surface,
      addGround: (fn, o) => this.ground.add(fn, o),
      addCollider: c => this.colliders.add(c),
      addPickable: p => { this.pickables.push(p) },
      on: (ev, fn) => { this.events.on(ev, fn) }, emit: (ev, v) => this.events.emit(ev, v),
    }
    this.clock = new Clock(this.globals); this.clock.onChange = (what, v) => { if (what === 'time') this.state.hour = v; else if (what === 'season') this.state.season = v; this.events.emit(what, v) }
    this.space = new Space(this.ground, this.colliders); this.probe = new Probe(r, this.space, r.domElement)
    const eyes = { size: () => ({ w: Math.max(1, el.clientWidth), h: Math.max(1, el.clientHeight) }), hit: (x: number, y: number) => this.surface(x, y), centre: () => this.surface(el.clientWidth / 2, el.clientHeight / 2) }
    const c = this.controls = new Controls(this.camera, r.domElement, this.space, eyes)
    c.onMode = m => this.events.emit('mode', m); c.onTap = t => this.events.emit('tap', t); c.onHour = h => this.clock.setHour(h); c.walk.body.onStep = (foot, speed, surface) => this.events.emit('step', { foot, speed, surface })
    new ResizeObserver(() => this.resize()).observe(el); this.resize()
  }

  resize(): void {
    const w = Math.max(1, this.el.clientWidth), h = Math.max(1, this.el.clientHeight), dpr = +(this.flags.get('dpr') ?? Math.min(devicePixelRatio, this.quality?.output ?? 1.5))
    this.renderer.setPixelRatio(dpr); this.renderer.setSize(w, h, false); const s = this.renderer.getDrawingBufferSize(new THREE.Vector2())
    this.pipeline.setSize(s.x, s.y); this.camera.aspect = w / h; this.camera.updateProjectionMatrix()
  }

  async start(files: Record<string, () => Promise<any>>): Promise<void> {
    const f = this.flags; this.covered = this.quiet && !f.has('covered')
    await loadGround(this.assets).then(g => this.ground.lite.from(g as any)).catch(() => this.assets.bin('terrain-lite.bin').then(b => this.ground.lite.parse(b))).catch(e => console.warn(e.message))
    void behindFirst(this.ctx, 2000).then(() => this.space.load(this.assets)).catch(e => console.warn(e.message)); void behindFirst(this.ctx, 2600).then(() => (this.sky as any).atm?.rest?.(this.renderer)).catch((e: any) => console.warn('[sky] ' + e.message)); if (!f.has('nomap')) void this.space.loadMap(this.assets).catch(e => console.warn('[walk map] ' + e.message))
    this.setSeason((f.get('season') as Season) ?? 'autumn'); this.setHour(+(f.get('hour') ?? 16.9)); this.setQuality((f.get('quality') as Quality) ?? 'high'); this.setWeather((f.get('weather') as Weather) ?? 'fair'); this.quality.start(); this.assets.lean = this.quality.rung > 2; await this.assets.findFirsts(); if (f.has('snow')) this.setSnow(+f.get('snow')!)
    this.setView(f.get('view') ?? this.home)
    if (!this.shot) { this.last = performance.now(); this.renderer.setAnimationLoop(t => { if (t - this.last < 14) return; /* a 120 Hz screen: every second turn, always, instead of now 8 and now 17 ms */ const dt = Math.min(0.1, (t - this.last) / 1000); this.last = t; if (this.paused || (this.quiet && !this.worldDone && ++this.beat % (this.flags.has('covered') ? 15 : 3))) return; this.fps += ((dt > 0 ? 1 / dt : 0) - this.fps) * 0.05; if (this.worldDone && !this.quiet && this.controls.input.enabled /* behind the loading picture every machine is slow */ && !document.hidden && !this.still?.state.active) this.quality.tick(dt); const p = performance.now(); this.frame(dt); this.pageMs += (performance.now() - p - this.pageMs) * 0.1 }) }
    void this.shadows.sample      // makes the maps: the lawn photographs the ground before the first picture, and a shadow sampler with no map behind it fails the draw
    if (this.covered) { const r = this.renderer, old = r.getRenderTarget(); try { this.pipeline.warm(this.sky) } catch (e) { console.warn('[engine] warm-up', e) } finally { r.setRenderTarget(old) } }      // the driver builds them while the files come in
    void this.light.load(this.assets)
    const only = f.get('only')?.split(',').filter(Boolean), skip = f.get('skip')?.split(',') ?? []
    const bring = (some: [string, () => Promise<any>][], ctx = this.ctx) => Promise.all(some.map(async ([path, load]) => {
      const name = path.replace(/^.*\//, '').replace(/\.ts$/, '')
      if ((only && !only.includes(name)) || skip.includes(name)) { this.modules.set(name, { state: 'skipped', progress: 1 }); return }
      const e: any = { state: 'loading', progress: 0 }; const t0 = performance.now()
      try {
        const mod = (await load()).default as WorldModule | undefined
        if (typeof mod?.load !== 'function') return
        this.modules.set(name, e); e.mod = mod
        await mod.load(ctx, v => { e.progress = v; this.onPart(name, v); this.events.emit('progress', this.progress()) })
        mod.setQuality?.(this.state.quality, ctx); e.state = 'ready'; if (ctx === this.ctx) this.order()
      } catch (err: any) { this.modules.set(name, e); e.state = 'error'; e.error = String(err?.stack ?? err); console.error(`[world/${name}]`, err) }
      e.progress = 1; e.ms = Math.round(performance.now() - t0); this.onPart(name, 1)
    }))
    // What cannot be seen from where one begins comes after the first picture: on a slow line that is 40 MB less to wait for. Captures and test pages take everything at once.
    const all = Object.entries(files), soon = this.quiet && !f.has('view'), next = soon ? all.filter(([p]) => NEXT.test(p)) : [], far = soon ? all.filter(([p]) => FAR.test(p)) : []; for (const [p] of [...next, ...far]) this.modules.set(p.replace(/^.*\//, '').replace(/\.ts$/, ''), { state: 'loading', progress: 0 } as any)
    await bring(all.filter(e => !far.includes(e) && !next.includes(e)))
    await this.greyWorld()
    if (f.has('lab')) (await import('./shadows-lab')).default(this.ctx)
    this.worldDone = true; performance.mark('start: world here'); if (!this.shot) this.warmUp(); performance.mark('start: shaders ordered')
    this.events.emit('ready'); void this.drawn(2).then(async () => { if (this.quiet || far.length) await this.calm(); this.assets.release(); this.events.emit('near'); if (next.length) { await new Promise(r => setTimeout(r, 500)); await this.behind(c => bring(next, c)) } if (far.length) { await this.assets.quiet(); await this.behind(c => bring(far, c)) } })     // what only makes the picture finer waits until it is whole: on a slow line both together cost half a minute
  }

  /** Behind the loading picture: has the shaders of what has just come in built, so that the driver works while the rest loads. */
  private ordered = new WeakSet<THREE.Object3D>()
  private order(): void { if (!this.quiet || this.worldDone) return; const fresh = this.scene.children.filter(o => !this.ordered.has(o)); for (const o of fresh) this.ordered.add(o); if (fresh.length) void this.prepare(fresh) }

  /** Behind the loading picture: builds the shaders of everything that is there but hidden (stars, lamps, rain, snow, mist), so that the first night or the first snow does not stop the walk. The driver works on them by itself. */
  private warming = 0
  /** What still has to hear of a new quality level. */
  private adapt: (() => void)[] = []
  private warmUp(): void {
    const r = this.renderer, old = r.getRenderTarget(), t0 = performance.now()
    try { this.pipeline.warm(this.sky); r.setRenderTarget(this.pipeline.target); r.compile(this.scene, this.camera); this.warmShadows() } catch (e) { console.warn('[engine] warm-up', e) } finally { r.setRenderTarget(old) }
    this.warming = 1; const look = () => { if (performance.now() - t0 > 5000 || (r.info.programs as any[]).every(p => p.isReady())) { this.warming = 0; performance.mark('start: shaders built') } else setTimeout(look, 50) }; setTimeout(look, 50)
  }

  /** The shaders that throw shadows are not among those: three.js builds each one in the frame that first needs it, 65 ms for three kinds of trees on the way to Lincoln Hall. */
  private warmShadows(): void {
    const r = this.renderer, seen = new Set<string>(), empty = new THREE.Scene(), list: THREE.Mesh[] = []
    this.scene.traverse(o => { const m = o as any; if (!m.isMesh || !m.customDepthMaterial || !m.castShadow) return; const k = m.customDepthMaterial.uuid + (m.isInstancedMesh ? 'i' : '') + (m.isBatchedMesh ? 'b' : ''); if (!seen.has(k)) { seen.add(k); list.push(m) } })
    r.setRenderTarget(this.shadows.sample); for (const m of list) { const own = m.material as THREE.Material, d = m.customDepthMaterial as any; m.material = d; /* as three.js does before it draws: cut-out and side come from what is seen, and both are part of the shader */ d.side = own.shadowSide ?? [THREE.BackSide, THREE.FrontSide, THREE.DoubleSide][own.side]; d.alphaTest = own.alphaToCoverage ? .5 : own.alphaTest; d.alphaMap = (own as any).alphaMap ?? null; d.map = (own as any).map ?? null; try { r.compile(m, this.camera, empty) } finally { m.material = own } }
  }

  /** For what arrives while people walk about: has its shaders built by the driver in its own time, and resolves when they can be used. Without it three.js builds them in the frame that first shows the thing and waits: 130 ms for the window panes, more for a statue. */
  private prepared = new WeakMap<THREE.Material, string>()
  private async prepare(list: THREE.Object3D[]): Promise<void> {
    const r = this.renderer, wait = new Set<THREE.Material>(), of = (o: any): THREE.Material[] => o.isMesh ? [o.material].flat() : []
    for (const top of list) {
      const fresh: THREE.Object3D[] = []; top.traverse((o: any) => { const kind = `${+!!o.isBatchedMesh}${+!!o.isInstancedMesh}${+!!o.isSkinnedMesh}`; for (const m of of(o)) { const k = kind + m.version; if (this.prepared.get(m) !== k) { this.prepared.set(m, k); wait.add(m); fresh.push(o) } } })
      for (const o of fresh) { const old = r.getRenderTarget(); try { r.setRenderTarget(this.pipeline.target); r.compile(o, this.camera, this.scene) } catch (e) { console.warn('[engine] prepare', e) } finally { r.setRenderTarget(old) } if (pace.walking) await this.drawn(1) }
    }
    if (!pace.walking) return      // behind the loading picture the order is enough: nobody sees a frame wait, and the thing may stay hidden for minutes
    const t0 = performance.now(), ready = (m: THREE.Material) => (r.properties.get(m) as any).currentProgram?.isReady() ?? true
    while (performance.now() - t0 < 4000 && ![...wait].every(ready)) await this.drawn(1)
  }

  /** Loads parts of the world into a room nobody sees, builds their shaders there and only then puts them into the scene: people are walking about by now. */
  private async behind(load: (ctx: Ctx) => Promise<any>): Promise<void> {
    const room = new THREE.Group(), real = this.scene, r = this.renderer; let hidden = true; room.visible = false; real.add(room)
    const ctx = Object.create(this.ctx, { scene: { get: () => hidden ? room : real } }) as Ctx; await load(ctx)
    const old = r.getRenderTarget(); try { r.setRenderTarget(this.pipeline.target); for (const o of [...room.children]) { r.setRenderTarget(this.pipeline.target); r.compile(o, this.camera, real); r.setRenderTarget(old); await this.drawn(1) } } catch (e) { console.warn('[engine] behind', e) } finally { r.setRenderTarget(old) }
    const t0 = performance.now(); while (performance.now() - t0 < 8000 && !(r.info.programs as any[]).every(p => p.isReady())) await this.drawn(2)
    // Their geometry goes over in pieces, still unseen: 16 MB in the frame that shows them first was felt.
    const G = new Set<THREE.BufferGeometry>(); room.traverse(o => { const m = o as THREE.Mesh; if (m.isMesh && m.geometry?.attributes) G.add(m.geometry) }); for (const g of G) await sendGeometry(r, g).catch(() => {})
    hidden = false; for (const o of [...room.children]) { real.add(o); await this.drawn(1) } real.remove(room)
  }

  /** Grey ground and boxes stand in for whatever real layer is not there. ?grey=0 turns them off, ?grey=1 forces both. */
  private async greyWorld(): Promise<void> {
    const g = this.flags.get('grey'); if (g === '0') return
    const has = (n: RegExp) => [...this.modules].some(([k, v]) => n.test(k) && v.state === 'ready')
    if (g === '1' || !has(/^(terrain|ground)/)) this.grey.push(greyTerrain(this.ctx, this.ground.lite))
    if (g === '1' || (!this.flags.has('only') && !has(/^(buildings|heroes)/))) await greyBuildings(this.ctx).then(m => this.grey.push(m)).catch(e => console.warn(e.message))
    if (this.grey.length) this.scene.add(...this.grey)
  }

  progress(): number { const a = [...this.modules.values()].filter(m => m.state !== 'skipped'); return a.length ? a.reduce((s, m) => s + m.progress, 0) / a.length : 1 }

  setHour(h: number, seconds = 0): void { this.clock.setHour(h, seconds); if (!seconds) this.clock.now() }
  setSeason(q: Season, seconds = 0): void { this.clock.setSeason(q, seconds); if (!seconds) this.clock.now() }
  /** Lying snow 0..1, separate from the season: setSeason('winter') and setSnow(0) is March. */
  setSnow(v: number, seconds = 0): void { this.clock.setSnow(v, seconds); if (!seconds) this.clock.now() }
  setWeather(w: Weather, seconds = 0): void { this.clock.setWeather(w, seconds); if (!seconds) this.clock.now() }
  setQuality(q: Quality): void { this.state.quality = q; this.quality.set(q); for (const m of this.modules.values()) if (m.state === 'ready') m.mod?.setQuality?.(q, this.ctx); this.events.emit('quality', q) }

  setView(v: string | View): void {
    const o = typeof v === 'string' ? VIEWS[v] : v
    if (!o) throw new Error(`unknown view "${v}". Known: ${Object.keys(VIEWS).join(', ')}`)
    if (typeof v === 'string') this.state.view = v
    if (o.season) this.setSeason(o.season); if (o.season === 'winter' || o.snow !== undefined) this.setSnow(o.snow ?? 0.85); if (o.hour !== undefined) this.setHour(o.hour)
    const h = (x: number, z: number, y?: number) => this.ground.sample(x, z, y).y
    resolvePoint(o.pos, h, this.camera.position); resolvePoint(o.look, h, this.target)
    if (o.fov) { this.camera.fov = o.fov; this.camera.updateProjectionMatrix() }
    this.camera.lookAt(this.target); this.camera.updateMatrixWorld(); this.controls.adopt()
  }

  // ---- movement and picking, in scene units. core/api.ts turns this into campus terms for the interface.
  setMode(m: 'walk' | 'fly', seconds?: number): void { this.controls.setMode(m, seconds) }
  /** When somebody last wanted to know. Only then, and for the lens, the picture is read back all the time: a walk needs none of it. */
  private asked = -1e9
  /** Surface under a point of the picture (CSS pixels in the canvas), null for sky. Uses the sample that came with the last frames if the pointer is there. */
  surface(x: number, y: number): P3 | null {
    const p = this.probe, now = performance.now(), u = p.underAt; this.asked = now
    if (now - p.fresh < 120) { if (Math.hypot(x - u.x, y - u.y) < 2.5) return p.under; if (Math.hypot(x - this.el.clientWidth / 2, y - this.el.clientHeight / 2) < 2) return p.centre }
    return p.at(x, y, this.camera, this.pipeline.depth)
  }
  pick(x: number, y: number): Picked | null {
    const h = this.probe.at(x, y, this.camera, this.pipeline.depth, true); if (!h) return null
    const k = owner(this.pickables, h); return { ...h, id: k?.id ?? '', name: k?.name ?? '' }
  }
  project(x: number, y: number, z: number): { x: number; y: number; visible: boolean } {
    const v = new THREE.Vector3(x, y, z).project(this.camera), w = this.el.clientWidth, h = this.el.clientHeight, front = new THREE.Vector3(x, y, z).applyMatrix4(this.camera.matrixWorldInverse).z < 0
    return { x: ((v.x + 1) / 2) * w, y: ((1 - v.y) / 2) * h, visible: front && Math.abs(v.x) <= 1 && Math.abs(v.y) <= 1 }
  }
  /** A photographer's lens for stills: focal length on a 36 mm frame, aperture, focus distance (null = whatever is in the middle). null = the normal eye. */
  setLens(l: Lens | null): void {
    const c = this.controls; if (l && !this.lens) this.eyeFov = c.rig.fov
    this.lens = l; c.setFov(l ? fovFor(l.focalLength, this.camera.aspect) : this.eyeFov); if (!l) this.pipeline.lens = null; this.focus = 0
  }
  private lens: Lens | null = null
  private eyeFov = 50
  private focus = 0
  private paused = false
  /** Picture of any size, without the interface. The screen keeps showing the frame it had. */
  async photo(w: number, h: number, type = 'image/png', q = 0.95): Promise<Blob> {
    while (this.paused) await new Promise(r => setTimeout(r, 50))
    const r = this.renderer, cv = r.domElement, c = this.camera, max = Math.min(r.capabilities.maxTextureSize, 8192), k = Math.min(1, max / Math.max(w, h)); w = Math.max(16, Math.round(w * k)); h = Math.max(16, Math.round(h * k))
    this.frame(0); const cover = document.createElement('canvas'); cover.width = cv.width; cover.height = cv.height; cover.getContext('2d')!.drawImage(cv, 0, 0); cover.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;pointer-events:none'
    this.el.appendChild(cover); this.paused = true
    try {
      r.setPixelRatio(1); r.setSize(w, h, false); this.pipeline.setSize(w, h); c.aspect = w / h; if (this.lens) c.fov = fovFor(this.lens.focalLength, c.aspect); c.updateProjectionMatrix()
      for (let i = 0; i < 24; i++) { this.frame(0); if (i % 4 === 3) await tick() }
      this.frame(0); return await new Promise<Blob>((ok, no) => cv.toBlob(b => (b ? ok(b) : no(new Error('the picture could not be written'))), type, q))
    } finally { c.fov = this.controls.rig.fov; this.resize(); this.paused = false; this.frame(0); cover.remove() }
  }
  /** Resolves when n more frames are on the canvas. */
  drawn(n = 1): Promise<void> { return new Promise(r => { const off = this.onFrame(() => { if (--n <= 0) { off(); r() } }) }) }
  private hooks = new Set<(dt: number) => void>()
  onFrame(fn: (dt: number) => void): () => void { this.hooks.add(fn); return () => { this.hooks.delete(fn) } }

  frame(dt: number): void {
    const real = dt, still = this.still; if (still) dt = still.pace(real)                 // the world slows down and stops while the picture settles (core/still.ts)
    this.renderer.info.reset(); this.globals.uTime.value += dt; this.globals.uFrame.value = (this.pipeline as any).aa?.mode === 'temporal' ? (this.globals.uFrame.value + 1) % 64 : 0
    this.globals.uMove.value = this.pipeline.aa.mode === 'temporal' ? this.pipeline.aa.h / (2 * Math.tan(this.camera.fov * Math.PI / 360)) / 60 : 0
    this.globals.uSharp.value = this.sky.scale = this.pipeline.aa.mode === 'temporal' ? this.pipeline.aa.scale : 1
    this.clock.update(this.clock.busy ? real : dt); if (this.driven) this.controls.update(real)
    if (still?.hold(real)) return this.drew(real)
    if (!dt) dt = real * 1e-4                                                              // 0 means a still of its own to the sky and the light meter
    lookAhead(this.camera.position, dt)
    for (const [name, m] of this.modules) if (m.state === 'ready' && m.mod?.update) { try { m.mod.update(this.ctx, dt) } catch (e: any) { m.state = 'error'; m.error = String(e?.stack ?? e); console.error(`[world/${name}] update`, e) } }
    this.sky.gliding = this.clock.busy; this.sky.changing = this.clock.changing; this.sky.toDay = this.clock.busy && this.clock.sunAt(this.clock.goal).alt > 3; this.sky.update(this.camera, this.target, this.light, dt, this.weather.mix, this.state)
    this.light.update(this.renderer); lamps.update(this.camera, Math.max(this.globals.uNight.value, 0.3 * this.globals.uDusk.value), this.globals.uNits.value)
    this.scene.updateMatrixWorld(); takeShared(this.uploads); this.uploads.check()
    if (still?.draw()) return this.drew(real)
    if (this.covered && !this.started && (!this.worldDone || this.warming > 0)) return this.drew(real)      // nobody sees it behind the loading picture, and each one kept the page from loading: 2 to 3 s in all
    this.shadows.update(this.scene, this.camera, this.camera.position.y - this.ground.sample(this.camera.position.x, this.camera.position.z).y, dt)
    { const g = QualityControl.LADDER[this.quality.rung]; if (this.quality.apply2) for (const f of Object.values((this.modules.get('grass')?.mod as any)?.fields ?? {}) as { reach: number; share: number }[]) { f.reach = g.grass; f.share = g.blades } }
    this.adapt.shift()?.(); pace.walking = this.worldDone && this.controls.input.enabled; this.uploads.check(); this.hidden.update(); this.globals.uMe.value.set(hero.x, hero.z, hero.on ? 1 : 0);
    this.pipeline.settling = this.covered && !this.started; this.pipeline.terrain = this.ground.lite; this.pipeline.shadow = this.shadows.uniforms; this.pipeline.render(this.scene, this.camera, this.sky, dt)
    if (this.lens) { const d = this.lens.focus ?? this.probe.centre?.distance ?? 50; this.focus = this.focus && dt ? this.focus * (d / this.focus) ** (1 - Math.exp(-dt / 0.18)) : this.focus || d; this.pipeline.lens = { focalLength: this.lens.focalLength, aperture: this.lens.aperture, focus: this.focus } }
    this.drew(real)
  }
  /** After every picture, live or settled. */
  private drew(dt: number): void {
    // Reading back makes the page wait for the graphics process: seven times a second is enough for the pointer, surface() asks for itself when it needs a fresh answer.
    if (this.assets.pending > 0) this.probe.rest = performance.now() + 1500
    if (!this.shot && !this.paused && (this.lens || performance.now() - this.asked < 2000) && ++this.beat2 % 9 === 0) this.probe.after(this.pipeline.depth, this.camera, this.controls.input.pointer.x, this.controls.input.pointer.y)
    for (const fn of this.hooks) { try { fn(dt) } catch (e) { console.error('[frame hook]', e) } }
  }

  /** How far the first picture is, 0..1, for the loading picture. By bytes that arrived against what this kind of visit needs (gen/first/start.json, measured with tools: { low, high } in bytes); never goes back, never says 1 before it is true. */
  private far01 = 0; private needs: { low: number; high: number } | null = null
  loading(): number {
    if (this.started) return 1
    if (!this.needs) { this.needs = { low: 1.6e8, high: 2.6e8 }; void fetch(this.assets.url('first/start.json')).then(r => r.ok ? r.json() : null).then(j => { if (j?.low && j?.high) this.needs = j }).catch(() => {}) }
    const byte = this.assets.got / (this.assets.lean ? this.needs.low : this.needs.high), mods = [...this.modules].filter(([n]) => !FAR.test(n + '.ts') && !NEXT.test(n + '.ts')), part = mods.reduce((a, [, m]) => a + (m.state === 'loading' ? m.progress : 1), 0) / Math.max(1, mods.length)
    return this.far01 = Math.max(this.far01, Math.min(.99, .8 * Math.min(1, byte) + .2 * part))
  }
  private started = false
  /** The loading picture lies over everything. */
  private covered = false

  /** Something is still missing from the picture around the visitor. What only makes it finer (AssetStore.late) or lies far off does not count. */
  unready(): boolean { return !this.worldDone || this.warming > 0 || this.assets.pending > this.assets.late || this.sky.busy() || [...this.modules].some(([n, m]) => !FAR.test(n + '.ts') && !NEXT.test(n + '.ts') && !/^(heroes|valley)$/.test(n) && (m.state === 'loading' || (m.state === 'ready' && (m.mod?.pending?.() ?? 0) > 0))) }
  /** Waits until nothing near is missing, however slow the line, and then for six quick frames in a row, but for those not longer than `most` ms. Better a longer loading picture than a quad without its trees. */
  async calm(most = 2500): Promise<void> {
    try { await this.whole(most) } finally { this.started = true; this.assets.counting = false }
  }
  private async whole(most: number): Promise<void> {
    const t0 = performance.now(); let n = 0, last = t0, whole = 0
    for (;;) { await this.drawn(1); const t = performance.now(), miss = this.unready() && t - t0 < 120000; if (miss) { n = 0; whole = 0 } else { if (!whole) performance.mark('start: nothing missing'); whole ||= t; n = t - last < 45 ? n + 1 : 0; if (n >= 6 || t - whole > most) return } last = t }
  }
  busy(): boolean { return !this.worldDone || this.warming > 0 || this.assets.pending > 0 || this.sky.busy() || [...this.modules.values()].some(m => m.state === 'loading' || (m.state === 'ready' && (m.mod?.pending?.() ?? 0) > 0)) }

  /** Runs frames until everything is loaded and the picture has stopped changing. */
  async settle(o: { timeout?: number; frames?: number } = {}): Promise<void> {
    const t0 = performance.now(); let calm = 0
    while (calm < 5 && performance.now() - t0 < (o.timeout ?? 60000)) { this.frame(1 / 60); await tick(); if (this.busy()) { calm = 0; await new Promise(r => setTimeout(r, 15)) } else calm++ }
    for (let i = 0; i < (o.frames ?? (this.pipeline.aa.mode === 'temporal' ? 24 : 4)); i++) { this.frame(1 / 60); await tick() }
  }

  /** Picture of the canvas alone, as a base64 data URL. */
  capture(type = 'image/jpeg', q = 0.93): string { this.frame(0); return this.renderer.domElement.toDataURL(type, q) }

  private px = new Uint8Array(4)
  sync(): void { const gl = this.renderer.getContext() as WebGL2RenderingContext; this.renderer.setRenderTarget(null); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, this.px) }

  /** Time per frame with the GPU drained, over n frames. */
  measure(n = 12): number { this.sync(); const t = performance.now(); for (let i = 0; i < n; i++) { this.frame(1 / 60); this.sync() } return (performance.now() - t) / n }

  stats(): any {
    const r = this.renderer, gl = r.getContext() as WebGL2RenderingContext, ext = gl.getExtension('WEBGL_debug_renderer_info')
    const samplers: { name: string; n: number }[] = []
    for (const p of (r.info.programs ?? []) as any[]) {
      let n = 0; const c = gl.getProgramParameter(p.program, gl.ACTIVE_UNIFORMS) ?? 0
      for (let i = 0; i < c; i++) { const a = gl.getActiveUniform(p.program, i)!; if ([gl.SAMPLER_2D, gl.SAMPLER_3D, gl.SAMPLER_CUBE, gl.SAMPLER_2D_SHADOW, gl.SAMPLER_2D_ARRAY, gl.SAMPLER_2D_ARRAY_SHADOW, gl.SAMPLER_CUBE_SHADOW, gl.INT_SAMPLER_2D, gl.INT_SAMPLER_3D, gl.INT_SAMPLER_2D_ARRAY, gl.UNSIGNED_INT_SAMPLER_2D, gl.UNSIGNED_INT_SAMPLER_3D, gl.UNSIGNED_INT_SAMPLER_2D_ARRAY].includes(a.type as any)) n += a.size }
      samplers.push({ name: p.name || p.type || '?', n })
    }
    samplers.sort((a, b) => b.n - a.n)
    return {
      renderer: ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : 'unknown', size: [r.domElement.width, r.domElement.height], fps: Math.round(this.fps), triangles: r.info.render.triangles, calls: r.info.render.calls, points: r.info.render.points,
      programs: r.info.programs?.length, geometries: r.info.memory.geometries, textures: r.info.memory.textures, megabytes: Math.round(this.assets.bytes / 1e5) / 10, missing: [...this.assets.missing], samplers: samplers.slice(0, 3), glError: gl.getError(),
      modules: Object.fromEntries([...this.modules].filter(([, m]) => m.state !== 'skipped').map(([k, m]) => [k, m.state === 'error' ? 'ERROR ' + m.error : `${m.state}${m.ms ? ` ${m.ms} ms` : ''}`])), state: { ...this.state },
    }
  }
}
