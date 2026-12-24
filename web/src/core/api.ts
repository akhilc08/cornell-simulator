// The engine in campus terms: everything ui/host.ts asks for, nothing else. Campus frame: e east, n north, z up. Degrees.
import type { Host, Hit, Pose } from '../ui/host'
import type { Engine } from './engine'
import { DEG, type Rig } from './controls/rig'
import { hero } from './controls/hero'
import { address } from '../net/address'
import { company } from '../net/company'

export { trackFromKeys } from './controls/path'
export type { Key } from './controls/path'

export function poseOf(r: Rig): Pose { return { e: r.x, n: -r.z, z: r.y, heading: ((r.yaw / DEG) % 360 + 360) % 360, pitch: r.pitch / DEG, fov: r.fov } }
export function rigOf(p: Partial<Pose>): Partial<Rig> {
  const r: Partial<Rig> = {}; if (p.e !== undefined) r.x = p.e; if (p.n !== undefined) r.z = -p.n; if (p.z !== undefined) r.y = p.z
  if (p.heading !== undefined) r.yaw = p.heading * DEG; if (p.pitch !== undefined) r.pitch = p.pitch * DEG; if (p.fov !== undefined) r.fov = p.fov; return r
}

export function createHost(engine: Engine): Host {
  const c = engine.controls, k = engine.clock
  return {
    ctx: engine.ctx, canvas: engine.renderer.domElement,
    hour: () => k.hour, setHour: (h, s) => k.setHour(h, s), season: () => k.season, setSeason: (s, t) => k.setSeason(s, t), snow: () => k.snowAsked, setSnow: (v, s) => k.setSnow(v, s), weather: () => k.weather.now, setWeather: (w, s) => k.setWeather(w, s), sunAt: h => k.sunAt(h),
    mode: () => c.mode, setMode: m => c.setMode(m), pose: () => poseOf(c.rig), setPose: p => c.place(rigOf(p)), travel: (p, s) => c.travel(rigOf(p), s), play: (t, f) => c.play(t, f), stop: () => c.stop(), setInput: on => c.input.setEnabled(on),
    stick: () => c.walk.stick, third: () => c.third, jump: () => c.jump(), wave: () => { if (c.mode === 'walk' && address()) hero.wave = 2.4 }, company: () => company, scooter: () => c.scooter(), riding: () => c.walk.ride.on, wheels: () => c.walk.ride.on ? { v: Math.abs(c.walk.ride.v), push: c.walk.ride.push, air: !c.walk.body.grounded } : null, feet: () => c.mode === 'walk' ? { e: c.walk.body.x, n: -c.walk.body.z } : { e: c.rig.x, n: -c.rig.z }, setThird: on => c.setThird(on), setLock: on => { c.lockOnClick = on },
    pick(x, y): Hit | null { const b = engine.renderer.domElement.getBoundingClientRect(), p = engine.pick(x - b.left, y - b.top); return p && { id: p.id, name: p.name, e: p.x, n: -p.z, z: p.y, distance: p.distance } },
    project(e, n, z) { const p = engine.project(e, z, -n), b = engine.renderer.domElement.getBoundingClientRect(); return { x: p.x + b.left, y: p.y + b.top, visible: p.visible } },
    setLens: l => engine.setLens(l), capture: (w, h) => engine.photo(w, h),
    groundAt: (e, n) => engine.ctx.heightAt(e, -n), surfaceAt: (e, n) => engine.ctx.surfaceAt(e, -n), onFrame: fn => engine.onFrame(fn),
  }
}
