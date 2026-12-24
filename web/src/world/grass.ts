// Grass blades, clover, flowers and fallen leaves around the visitor. See docs/notes/grass.md.
import { behindFirst, comeIn } from '../core/uploads'
import * as THREE from 'three'
import type { Ctx, WorldModule } from '../core/types'
import { loadGround } from './terrain/ground-data'
import { GroundWindow } from './plants/grass-window'
import { GroundSummary, TileField } from './plants/grass-field'
import { BLADES } from './plants/grass-blades'
import { litterSpec, litterCome, loadLitter } from './plants/grass-litter'
import { testGround } from './plants/grass-testground'
import { grassGroundUniforms } from './plants/grass-ground'

const mod: WorldModule & { win?: GroundWindow; fields: Record<string, TileField>; /** set from the console to switch fields by hand */ hold?: boolean; test?: THREE.Object3D & { follow(p: THREE.Vector3): void } } = {
  name: 'grass', fields: {},
  async load(ctx, progress) {
    const g = await loadGround(ctx.assets); progress(0.5)
    const win = this.win = new GroundWindow(ctx, g, 128, 8), sum = new GroundSummary(g)
    const add = (f: TileField) => { this.fields[f.group.name] = f; ctx.scene.add(f.group) }
    add(new TileField(ctx, g, sum, win, BLADES))
    if (ctx.flags.has('grassground')) { this.test = testGround(ctx, g); ctx.scene.add(this.test) }
    progress(0.8)
    // Leaves arrive a little later (4 MB), one by one. Without them the grass still stands.
    void behindFirst(ctx, 1500).then(() => Promise.all([loadLitter(ctx.assets), ctx.assets.image('plants/litter-leaves.webp', { srgb: true })])).then(async ([map, atlas]) => {
      win.litter = map; if (!map) return
      litterCome.value = 0; const f = new TileField(ctx, g, sum, win, litterSpec(atlas, 4)); await ctx.prepare(f.group); add(f); win.again(); await comeIn(v => { litterCome.value = v }, 3)
    }).catch(e => console.warn('[grass] litter: ' + e.message))
    progress(1)
  },
  update(ctx) {
    const eye = ctx.camera.position, s = ctx.globals.uSeason.value
    this.test?.follow(eye)
    this.win?.update(eye)
    const lit = this.fields['grass-litter']; if (lit && !this.hold) lit.on = s.z + s.w > 0.02 && ctx.globals.uSnow.value < 0.6
    for (const f of Object.values(this.fields)) f.update()
    // The ground between thick blades lies in their shade. Not when they are switched off or far below.
    const up = eye.y - ctx.heightAt(eye.x, eye.z, eye.y), b = this.fields['grass-blade']
    grassGroundUniforms.uMow.value = s.x * 0.8 + s.y + s.z * 0.45
    grassGroundUniforms.uMat.value = s.w
    grassGroundUniforms.uGrassEye.value.set(eye.x, eye.z, 9, b?.on ? THREE.MathUtils.smoothstep(up, 9, 3) * (1 - ctx.globals.uSnow.value) : 0)
  },
  dispose() { for (const f of Object.values(this.fields)) f.dispose(); this.win?.dispose() },
}
export default mod
