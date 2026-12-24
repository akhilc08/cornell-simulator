// The campus ground inside CORE: shape, colour, close-up material, seasons, and the answer to "how high is it here and what am I standing on".
// Parts: terrain/tiles.ts (mesh levels), terrain/pages.ts (maps on the GPU), terrain/ground-material.ts (the look). Notes: docs/notes/ground-look.md.
import { behindFirst, breather } from '../core/uploads'
import * as THREE from 'three'
import type { Ctx, WorldModule, Quality } from '../core/types'
import { materialSet } from '../core/arch-material'
import { loadGround } from './terrain/ground-data'
import { GroundPages, LayerStore, type TerrainIndex } from './terrain/pages'
import { TerrainTiles } from './terrain/tiles'
import { createGroundMaterial } from './terrain/ground-material'
import { SnowBanks } from './terrain/snow-banks'
import { updatePrints } from './terrain/snow-prints'

const STANDIN = { index: 'terrain-standin/index.json', surf: 'terrain-standin/surf', albedo: 'terrain-standin/albedo' }
const REAL = { index: 'terrain/index.json', surf: 'ground/surf', albedo: 'ground/albedo' }

let pages: GroundPages | undefined, tiles: TerrainTiles | undefined, banks: SnowBanks | undefined

/** Fallen leaves and the age of paving, one array with mips. Made by geo/ground-look. */
async function leafTextures(ctx: Ctx): Promise<LayerStore> {
  const gl = ctx.renderer.getContext() as WebGL2RenderingContext, s = new LayerStore(ctx.renderer, 5, gl.RGBA8, 11, 1024, { linear: true, aniso: 8, repeat: true })
  const first = ctx.assets as any
  const put = async (n: string, i: number, small = false) => { const f = `terrain-look/${n}.webp`, t = await ctx.assets.image((first.small?.(f) ? 'first/' : small ? 'half/' : '') + f, { mips: false }); let b = t.image as ImageBitmap; if (b.width < 1024) { const q = await createImageBitmap(b, { resizeWidth: 1024, resizeHeight: 1024, resizeQuality: 'high', colorSpaceConversion: 'none', premultiplyAlpha: 'none' }); b.close(); b = q } s.image(i, b as any); b.close?.(); t.dispose() }
  const leaves = ['leaves_0c', 'leaves_0n', 'leaves_1c', 'leaves_1n'], tiny = first.small?.('terrain-look/wear.webp') > 0
  // The first picture makes do with half the size; the full ones replace them, one by one, when the walls in view are done.
  await Promise.all([put('wear', 4), ...leaves.map((n, i) => put(n, i, true).catch(() => put(n, i)))])
  ctx.on('near', () => { void (first.rest?.() ?? Promise.resolve()).then(async () => { for (const [i, n] of [...leaves, ...(tiny ? ['wear'] : [])].entries()) { await put(n, i).catch((e: any) => console.warn(e.message)); s.mips(); await new Promise(r => setTimeout(r, 300)) } }) })
  s.mips(); return s
}

const mod: WorldModule = {
  name: 'terrain',
  async load(ctx, progress) {
    const g = await loadGround(ctx.assets); progress(0.2)
    const has = async (p: string) => ctx.assets.exists(p), mesh = await has(REAL.index), maps = (await has(REAL.surf + '/2/0_0.png')) && (await has(REAL.albedo + '/2/0_0.ktx2')) ? REAL : STANDIN
    const index = await ctx.assets.json<TerrainIndex>(mesh ? REAL.index : STANDIN.index)
    pages = new GroundPages(ctx.renderer, ctx.assets, index, maps, g.height, 24)
    // Everything is asked for at once, down to the finest tiles where the visit begins; the material comes when it comes. One after the other this took the last 3 s of the start.
    tiles = new TerrainTiles(ctx.assets, index, g, new THREE.MeshBasicMaterial(), mesh)
    let a = 0, b = 0; const tell = () => progress(0.2 + 0.4 * a + 0.4 * b), P = pages, T = tiles, base = Promise.all([P.loadBase(f => { a = f; tell() }), T.loadBase(f => { b = f; tell() })]); base.catch(() => {})
    const look = () => { const c = ctx.camera; P.update(c.position, 0); T.update(c.position, Math.max(0.35, 0.4663 / Math.tan((c.fov * Math.PI) / 360))) }, turn = setInterval(look, 40); look()
    const [set, leaves, survey] = await Promise.all([materialSet(ctx), leafTextures(ctx), ctx.assets.json('terrain-look/means.json').catch(() => null), pages.mask(0, 'terrain-look/masks_a-quad.webp'), pages.mask(1, 'terrain-look/masks_b.webp')]), material = createGroundMaterial(ctx, set, pages, leaves.tex, mesh, survey)
    tiles.use(material); await base; clearInterval(turn)
    ctx.scene.add(tiles.group); void behindFirst(ctx, 600).then(() => P.sharpen(breather(4))).then(() => P.masks()).catch(e => console.warn('[terrain] ' + e.message))
    const abs = (p: string) => new URL((import.meta.env.VITE_GEN_BASE ?? '/gen/') + p, location.href).href
    banks = new SnowBanks(ctx, tiles, set.uniforms.uArchNoise.value, (ix, jz) => abs(`${maps.surf}/0/${ix}_${23 - jz}.png`)); ctx.scene.add(banks.group)
    ctx.addGround((x, z) => {
      if (x < -1500 || x > 2000 || z < -1500 || z > 1500) return null
      return { y: tiles!.height(x, z) ?? g.height(x, z), surface: g.surface(x, z) }
    }, { base: true })
  },
  update(ctx, dt) {
    const c = ctx.camera, zoom = Math.max(0.35, 0.4663 / Math.tan((c.fov * Math.PI) / 360))
    pages?.update(c.position, dt); tiles?.update(c.position, zoom); banks?.update(c.position); updatePrints(dt, ctx.globals.uSnow.value)
  },
  setQuality(q: Quality) { pages?.setQuality(q); tiles?.setQuality(q) },
  pending() { return (pages?.pending() ?? 0) + (tiles?.pending() ?? 0) + (banks?.pending() ?? 0) },
  dispose() { pages?.dispose(); banks?.dispose() },
}
export default mod
