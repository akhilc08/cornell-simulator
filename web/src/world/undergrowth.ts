// Everything low that is not grass: shrubs and hedges, ivy on walls, ferns and weeds in the woods and gorges. See docs/notes/grass.md.
import type { WorldModule } from '../core/types'
import { ShrubField, loadShrubs } from './plants/shrubs'
import { WildPlants } from './plants/undergrowth-plants'
import { Ivy } from './plants/undergrowth-ivy'
import { loadLitter } from './plants/grass-litter'
import { behindFirst, comeIn } from '../core/uploads'
import { loadGround } from './terrain/ground-data'

const mod: WorldModule & { shrubs?: ShrubField; wild?: WildPlants; ivy?: Ivy | null; wildDetail: number } = {
  wildDetail: 1,
  name: 'undergrowth',
  async load(ctx, progress) {
    const [d, atlas] = await Promise.all([loadShrubs(ctx), ctx.assets.image('plants/leaves.webp', { srgb: true })]); progress(0.7)
    this.shrubs = new ShrubField(ctx, d, atlas); ctx.scene.add(this.shrubs.group); progress(1)
    // Ivy and the wild plants: 6 MB, and from where one begins hardly anything to see of them. They grow in behind the first picture.
    void behindFirst(ctx, 3200).then(() => Ivy.load(ctx, atlas)).then(async v => { this.ivy = v; if (!v) return; v.come = 0; await ctx.prepare(v.group); ctx.scene.add(v.group); await comeIn(k => { v.come = k }) }).catch(e => console.warn('[undergrowth] ivy: ' + (e?.stack ?? e)))
    void behindFirst(ctx, 3800).then(() => Promise.all([loadGround(ctx.assets), loadLitter(ctx.assets)])).then(([g, l]) => WildPlants.load(ctx, g, l)).then(async w => { const full = this.wildDetail; w.detail = 0; await ctx.prepare(w.group); this.wild = w; ctx.scene.add(w.group); await comeIn(k => { w.detail = k * (this.wildDetail ?? full) }) }).catch(e => console.warn('[undergrowth] plants: ' + (e?.stack ?? e)))
  },
  update() { this.shrubs?.update(); this.wild?.update(); this.ivy?.update() },
  setQuality(q) { const k = q === 'low' ? 0.35 : q === 'medium' ? 0.6 : q === 'high' ? 1 : 1.4; if (this.shrubs) this.shrubs.detail = k; this.wildDetail = Math.min(1, k); if (this.wild) this.wild.detail = this.wildDetail },
}
export default mod
