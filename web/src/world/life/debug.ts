// ?life=lineup puts the whole cast in rows on the Arts Quad, for looking at them closely. &lod=0..3, &clip=walk_b, &first=0, &n=12
import type { Ctx } from '../../core/types'
import { Pose, hands, sample, solve, type ClipSet } from './clips'
import { rng, dress, equip } from './wardrobe'
import { Slot, type Figures } from './figures'

export function lineup(ctx: Ctx, F: Figures, clips: ClipSet): (dt: number) => void {
  const f = ctx.flags, lod = +(f.get('lod') ?? 0), clip = f.get('clip') ?? 'idle_a', first = +(f.get('first') ?? 0), n = +(f.get('n') ?? F.people.length), cols = +(f.get('cols') ?? 13), at = (f.get('at') ?? '40,150').split(',').map(Number), gap = +(f.get('gap') ?? 0.95), yaw = +(f.get('yaw') ?? 0) * Math.PI / 180
  const poses = F.people.map(p => new Pose(clips, clips.rig[p.sex])); let t = +(f.get('t') ?? 0); const still = f.has('t')
  F.people.forEach((_, i) => { const r = rng(i + 11 + +(f.get('seed') ?? 0) * 100); dress(F, i, i, r); equip(F, i, r) })
  const gear = (f.get('gear') ?? '').split(/[ +,]/)
  return dt => {
    if (!still) t += dt
    F.begin()
    for (let k = 0; k < n; k++) {
      const i = (first + k) % F.people.length, p = F.people[i], c = clips.get(clip, p.sex), P = poses[i]
      sample(P, c, (t + i * 0.37 * +!still) * c.fps); hands(P, c); solve(P)
      const x = at[0] + (k % cols - (Math.min(cols, n) - 1) / 2) * gap, z = -at[1] - Math.floor(k / cols) * 1.5, row = F.row(P, clips.count)
      const y = ctx.heightAt(x, z), a = yaw + (f.has('fan') ? k * 0.7 : 0); F.person(i, lod, x, y, z, a, 1, row, i)
      if (gear.includes('pack')) F.item(F.gear.pack[+(i % 3 === 1)][i], Slot.pack, lod, x, y, z, a, 1, row, i); if (gear.includes('phones')) F.item(F.gear.phones[i], Slot.phones, lod, x, y, z, a, 1, row, i)
      for (const w of ['phone', 'call', 'cup', 'umbrella']) if (gear.includes(w)) F.item(F.gear.held[w][p.sex], Slot.held, lod, x, y, z, a, 1, row, i)
    }
    F.end()
  }
}
