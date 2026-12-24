// Every tree on and around campus, one by one, where the lidar found it. See docs/notes/forest.md.
import type { Ctx, WorldModule } from '../core/types'
import { assign, borrowImpostors, loadTrees } from './plants/placement'
import { Forest } from './plants/cells'
import { LeafFall } from './plants/leaf-fall'
import { standInImpostors, standInKit, type Impostors, type TreeKit } from './plants/cells-standin'
import { quadIndex, withoutQuad } from './plants/quad-trees'

const kits = import.meta.glob('./plants/tree-material.ts')

async function loadKit(ctx: Ctx): Promise<TreeKit> {
  const load = Object.values(kits)[0]
  if (load && ctx.flags.get('treekit') !== 'standin') {
    try { return await ((await load()) as any).loadTreeKit(ctx) } catch (e) { console.warn('trees: the model kit is not usable yet, stand-ins instead.', e) }
  }
  return standInKit(ctx)
}

const mod: WorldModule & { forest?: Forest; leaves?: LeafFall } = {
  name: 'trees',
  async load(ctx, progress) {
    const [all, kit, quad] = await Promise.all([loadTrees(ctx.assets), loadKit(ctx), quadIndex(ctx)]); progress(0.5)
    const T = withoutQuad(all, quad)      // the trees of the Arts Quad are drawn by quad-trees.ts
    const models = assign(T, kit.species), k = kit as any
    let imp: Impostors | null = null
    if (typeof k.impostorGeometry === 'function') {
      try { const m = k.impostorMaterial(), d = k.impostorDepth(); imp = { geometry: n => k.impostorGeometry(n), material: () => m, depth: () => d, layer: borrowImpostors(models, kit.species) } } catch (e) { console.warn('trees: the impostors of the kit do not fit its files, stand-ins instead.', e) }
    }
    imp ??= standInImpostors(ctx, models)
    const forest = this.forest = new Forest(ctx, kit, imp, T, models)
    forest.setQuality(ctx.quality); forest.buildFar(); ctx.scene.add(forest.root)
    ctx.on('season', () => forest.season())
    // the trunks of the quad are solid too
    for (const q of quad?.trees ?? []) { const r = q.dbh * 0.55, x = q.foot[0], z = -q.foot[1]; ctx.addCollider({ poly: [0, 1, 2, 3, 4, 5].map(i => [x + Math.cos(i * 1.0472) * r, z + Math.sin(i * 1.0472) * r] as [number, number]), y0: q.foot[2] - 1, y1: q.foot[2] + 4 }) }
    // terrain, stairs and bridges are in by now: stand on them
    ctx.on('ready', () => { forest.seat(ctx.heightAt) })
    this.leaves = new LeafFall(ctx, all); void this.leaves.load().catch(e => console.warn('falling leaves:', e?.message ?? e))
    ;(globalThis as any).__trees = forest; (globalThis as any).__leaves = this.leaves
    progress(1)
  },
  update() { this.forest!.update(); this.leaves?.update() },
  setQuality(q) { this.forest?.setQuality(q) },
  pending() { return this.forest?.pending() ?? 0 },
  dispose() { this.forest?.dispose(); this.leaves?.dispose() },
}
export default mod
