// The land beyond the campus: West Hill, the lake shores, the hills to the skyline 60 km away. Notes: docs/notes/valley.md.
import * as THREE from 'three'
import type { Ctx, WorldModule } from '../core/types'
import { breather, pace } from '../core/uploads'
import { clumpTexture } from './valley/noise'
import { hero } from '../core/controls/hero'
import { ValleyStore, type ValleyIndex } from './valley/store'
import { valleyMaterial } from './valley/shader'

/** The quad between its halls: metres east and north. The fine part of this land begins 1,500 m from here and is 42 MB, so it is fetched for those who are on their way out. */
const QUAD = [-8, 330, 66, 357]
/** Settles when somebody will be out of the quad to the west, north or south in 40 s, gets on the scooter, or looks from above. All the files take about that long. ?valley=all: at once, as before. */
function leaving(ctx: Ctx): Promise<void> {
  if (ctx.flags.get('valley') === 'all') return Promise.resolve()
  return new Promise(ok => {
    let x0 = NaN, y0 = 0, t0 = 0; const id = setInterval(() => {
      const p = ctx.camera.position, x = p.x, y = -p.z, t = performance.now() / 1000, dt = Math.max(.05, t - t0), vx = (x - x0) / dt, vy = (y - y0) / dt; x0 = x; y0 = y; t0 = t; if (!pace.walking) return
      const soon = (left: number, v: number) => left < 0 || (v > .3 && left / v < 40)
      const high = p.y > 258      // the lawn lies at 244
      if (high || hero.ride || soon(x - QUAD[0], -vx) || soon(QUAD[1] - x, vx) || soon(y - QUAD[2], -vy) || soon(QUAD[3] - y, vy)) { clearInterval(id); ok() }
    }, 500)
  })
}

let store: ValleyStore | undefined, material: THREE.ShaderMaterial, group: THREE.Group
const size = new THREE.Vector2()

const mod: WorldModule = {
  name: 'valley',
  async load(ctx: Ctx, progress) {
    const index = await ctx.assets.json<ValleyIndex>('valley/index.json'), s = store = new ValleyStore(ctx.renderer, ctx.assets, index)
    // GLSL wants the extension named on its first line, and three.js writes that line.
    const gl = ctx.renderer.getContext() as WebGL2RenderingContext, early = !!gl.getExtension('EXT_conservative_depth')
    if (early) { const put = gl.shaderSource; gl.shaderSource = (sh, src) => put.call(gl, sh, src.includes('VALLEY_EARLY') ? src.replace('#version 300 es', '#version 300 es\n#extension GL_EXT_conservative_depth : require') : src) }
    await s.base(progress)
    const rest = breather(4); material = valleyMaterial(ctx.globals, s.uniforms, await clumpTexture(), early); group = new THREE.Group(); group.name = 'valley'; material.uniforms.uDbg.value = +(ctx.flags.get('vdbg') ?? 0)
    for (const [i, h] of s.hull.entries()) { await rest()
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(h.pos, 3)); g.setIndex(new THREE.BufferAttribute(h.idx, 1)); g.computeBoundingSphere()
      const m = new THREE.Mesh(g, material); m.name = 'valley-' + i; m.matrixAutoUpdate = false; m.renderOrder = 40; group.add(m)     // after everything solid: this shader is dear
    }
    ctx.scene.add(group)
    const C = index.core
    ctx.addGround((x, z) => { if (x > C[0] && x < C[2] && -z > C[1] && -z < C[3]) return null; const y = s.ground.height(x, z); return y === null ? null : { y, surface: 'grass' } }, { base: true })
    void leaving(ctx).then(() => s.fine(() => ctx.camera.position)).catch(e => console.warn('[valley]', e))
    ;(globalThis as any).__valley = { store, material, group }
  },
  update(ctx: Ctx, dt: number) {
    if (store && group?.parent === ctx.scene) { const v = store.uniforms.vShow; v.value = pace.walking ? Math.min(1, v.value + dt / 1.6) : 1 }
    const g = ctx.globals as any, u = material.uniforms, c = ctx.camera; store!.flush(performance.now() / 1000)
    ctx.renderer.getDrawingBufferSize(size); u.uPix.value = (2 * Math.tan((c.fov * Math.PI) / 360)) / size.y
    const day = g.uSunE.value.g * Math.max(g.uSunDir.value.y, 0) >= (g.uMoonE?.value.g ?? 0) * Math.max(g.uMoonDir.value.y, 0)
    u.vKeyDir.value.copy(day ? g.uSunDir.value : g.uMoonDir.value); u.vKeyE.value.copy(day ? g.uSunE.value : g.uMoonE.value)
  },
  pending() { return store?.waiting ?? 0 },
  dispose() { store?.dispose() },
}
export default mod
