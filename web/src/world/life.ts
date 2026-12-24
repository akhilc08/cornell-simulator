// People and animals. Notes: docs/notes/people.md.
import type { Ctx, WorldModule } from '../core/types'
import { loadClips } from './life/clips'
import { Figures } from './life/figures'
import { loadNetwork } from './life/network'
import { Crowd } from './life/crowd'
import type { Spots } from './life/still'
import { Hero, OUTFIT } from './life/hero'
import { address } from '../net/address'
import { hero } from '../core/controls/hero'

let tick: ((dt: number, ctx: Ctx) => void) | null = null, figures: Figures | null = null, crowd: Crowd | null = null

const mod: WorldModule = {
  name: 'life',
  async load(ctx, progress) {
    const clips = await loadClips(ctx.assets); progress(0.2)
    figures = new Figures(ctx, clips); figures.many = !!address(); await figures.load(f => progress(0.2 + f * 0.6))
    if (ctx.flags.get('life') === 'lineup') tick = (await import('./life/debug')).lineup(ctx, figures, clips)
    else {
      crowd = new Crowd(ctx, figures, clips, await loadNetwork(ctx.assets), { ...(await ctx.assets.json<Spots>('life/spots.json')), seats: (await ctx.assets.json<{ seats: Spots['seats'] }>('life/seats.json').catch(() => null))?.seats }); crowd.hero = new Hero(ctx, figures, clips, crowd.body, hero, crowd.reserve(), crowd.reserve()); if (address()) ctx.on('near', () => { void import('./life/others').then(m => m.join(ctx, crowd!)).catch(e => console.warn('[others]', e)) });      // real people: fetched and begun only now, when the visitor can walk
      (globalThis as any).__life = { crowd, figures, clips, hero: crowd.hero, OUTFIT }
      let dirty = true; const now = () => { const w = ctx.globals.uSeason.value.toArray(), i = w.indexOf(Math.max(...w)); return 'suaw'[i] }
      ctx.on('season', () => { dirty = true }); ctx.on('time', h => { if (typeof h === 'number') { if (Math.abs(h - crowd!.hour) > 1) dirty = true; crowd!.hour = h } }); (ctx.on as any)('weather', (w: any) => { crowd!.weather = typeof w === 'string' ? w : w?.now ?? 'fair'; dirty = true })
      tick = dt => { const s = now(); if (s !== crowd!.season) { crowd!.season = s; dirty = true } if (dirty) { dirty = false; crowd!.populate(true) } crowd!.update(dt) }
    }
    progress(1)
  },
  update(ctx, dt) { tick?.(dt, ctx) },
  pending() { return figures && !figures.textured ? 1 : 0 },
}
export default mod
