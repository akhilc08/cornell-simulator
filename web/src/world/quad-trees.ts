// The real trees of the Arts Quad. Everything is in plants/quad-trees.ts, notes in docs/notes/quad/trees.md. ?quadtrees=0 gives them back to trees.ts.
import type { WorldModule } from '../core/types'
import { loadQuadTrees, type QuadTrees } from './plants/quad-trees'

const mod: WorldModule & { quad?: QuadTrees | null } = {
  name: 'quad-trees',
  async load(ctx, progress) {
    const q = this.quad = await loadQuadTrees(ctx); progress(1); if (!q) return
    q.setQuality(ctx.quality); ctx.scene.add(q.root); ctx.on('ready', () => q.seat(ctx.heightAt))
  },
  update() { this.quad?.update() },
  setQuality(q) { this.quad?.setQuality(q) },
  pending() { return this.quad?.pending() ?? 0 },
  dispose() { this.quad?.dispose() },
}
export default mod
