// What a place is on disk. Written by art/sites/lib.py, read by sites.ts. Campus metres everywhere (x east, y north, z up); scene = (x, z, -y).
// Notes and the builder's side: docs/notes/sites.md

/** x0, y0, z0, x1, y1, z1 */
export type Box6 = [number, number, number, number, number, number]

/** gen/sites/index.json */
export interface SiteIndex { version: 1; places: Record<string, { name: string; box: Box6; v: string }> }

export interface CellInfo { id: string; box: Box6; lods: { file: string; tris: number; kb: number }[] }

/** gen/sites/<slug>/place.json */
export interface PlaceInfo {
  version: 1; slug: string; name: string; v: string; box: Box6
  /** about 40 m each. lod0 = every stone and joint, lod1 = the same stones flat, lod2 = only what stands up. Meshes in a file: opaque, flat (paving, casts no shadow), drape (y = height above the ground on screen, laid down in the browser), glass, print, decal (on our paving), drape_decal (on ground others draw) */
  cells: CellInfo[]
  /** <slug>/card.glb: one coarse mesh of everything that can be walked on. Never drawn; it answers heightAt, and shows the grass that nothing grows here. */
  card?: string
  /** repeated things: part name -> x, y, z of the ground, yaw in degrees, scale, metres above the ground, for each copy. In the browser each copy is stood on what is really drawn there */
  put?: Record<string, number[]>
  solids?: { poly: [number, number][]; y0: number; y1: number }[]
  picks?: { id: string; name: string; poly: [number, number][]; y0: number; y1: number }[]
  /** convex pieces under which the drawn ground is let down, so that it never shows through the paving */
  cut?: [number, number][][]
  /** ground heights the place was built on (z0 + cm / 100, rows from south to north). If the ground has changed since, everything is moved along. */
  base?: { x0: number; y0: number; step: number; w: number; h: number; z0: number; cm: number[] }
  /** picture with posters, maps, signs for the mesh `print`, and the one for `decal` (rgb and cover) */
  print?: string; decal?: string
}

/** gen/sites/parts.json: name -> this. Files are sites/parts/<name>.glb with meshes opaque0, glass0, print0 ... opaque1 ... (the number is the level) */
export interface PartInfo {
  v: string; tris: number[]
  /** metres: up to `near` level 0, up to `mid` level 1, up to `reach` the last one */
  near: number; mid: number; reach: number
  /** what a walker bumps into, in the part's own metres */
  solids?: { poly: [number, number][]; h: number }[]
  print?: string
}
