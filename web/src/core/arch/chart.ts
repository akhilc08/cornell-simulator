// The wall chart, ?only=chart: every material on a wall and a sphere, in sun and in shade, and a street of windows. Stands on its own floor 600 m up, in the open.
//   __chart.see('llenroc_ashlar', 3)          stand 3 m in front of the sunny side; negative = the shady side
//   __chart.all() / __chart.all(-1)           everything at once, sun or shade
//   __chart.glass(0..3) and .facade()         windows
import * as THREE from 'three'
import type { Ctx } from '../types'
import { createArchMaterials, MATERIALS, matId } from '../arch-material'

export const CHART_Y = 600
interface Buf { p: number[]; n: number[]; uv: number[]; c: number[]; id: number[]; ix: number[] }
interface GBuf { p: number[]; n: number[]; uv: number[]; uv1: number[]; c: number[]; l: number[]; f: number[]; ix: number[] }
const buf = (): Buf => ({ p: [], n: [], uv: [], c: [], id: [], ix: [] })
const gbuf = (): GBuf => ({ p: [], n: [], uv: [], uv1: [], c: [], l: [], f: [], ix: [] })
type V3 = [number, number, number]

/** A flat rectangle: origin o, along u, up v, both in metres, with rows of weathering. */
function rect(b: Buf, o: V3, u: V3, v: V3, w: number, h: number, id: number, W: [number, number][] = [[0, 0.35], [h, 0.35]], tint: V3 = [1, 1, 1], uv0: [number, number] = [0, 0]): void {
  const n = new THREE.Vector3(...u).cross(new THREE.Vector3(...v)).normalize(), k = b.p.length / 3
  W.forEach(([y, a], j) => { for (const x of [0, w]) { b.p.push(o[0] + u[0] * x + v[0] * y, o[1] + u[1] * x + v[1] * y, o[2] + u[2] * x + v[2] * y); b.n.push(n.x, n.y, n.z); b.uv.push(uv0[0] + x, uv0[1] + y); b.c.push(...tint, a); b.id.push(id) } if (j) { const q = k + (j - 1) * 2; b.ix.push(q, q + 1, q + 3, q, q + 3, q + 2) } })
}
/** Axis-aligned box, front towards +z. */
function box(b: Buf, x0: number, y0: number, z0: number, x1: number, y1: number, z1: number, id: number, W?: [number, number][], tint?: V3): void {
  const w = x1 - x0, h = y1 - y0, d = z1 - z0
  rect(b, [x0, y0, z1], [1, 0, 0], [0, 1, 0], w, h, id, W, tint); rect(b, [x1, y0, z0], [-1, 0, 0], [0, 1, 0], w, h, id, W, tint)
  rect(b, [x1, y0, z1], [0, 0, -1], [0, 1, 0], d, h, id, W, tint); rect(b, [x0, y0, z0], [0, 0, 1], [0, 1, 0], d, h, id, W, tint)
  rect(b, [x0, y1, z1], [1, 0, 0], [0, 0, -1], w, d, id, undefined, tint); rect(b, [x0, y0, z0], [1, 0, 0], [0, 0, 1], w, d, id, undefined, tint)
}
function sphere(b: Buf, cx: number, cy: number, cz: number, r: number, id: number): void {
  const k = b.p.length / 3, m = 64, q = 32
  for (let j = 0; j <= q; j++) for (let i = 0; i <= m; i++) {
    const a = (i / m) * Math.PI * 2, t = (j / q - 0.5) * Math.PI, n = [Math.sin(a) * Math.cos(t), Math.sin(t), Math.cos(a) * Math.cos(t)]
    b.p.push(cx + n[0] * r, cy + n[1] * r, cz + n[2] * r); b.n.push(...n); b.uv.push(a * r, t * r); b.c.push(1, 1, 1, 0.35); b.id.push(id)
    if (i < m && j < q) { const s = k + j * (m + 1) + i; b.ix.push(s, s + 1, s + m + 2, s, s + m + 2, s + m + 1) }
  }
}
/** One pane facing +z. */
function pane(g: GBuf, x: number, y: number, z: number, w: number, h: number, size: [number, number], org: [number, number], c: [number, number, number, number], l: [number, number, number, number], f: V3 = [0.78, 0.76, 0.7]): void {
  const k = g.p.length / 3
  for (const [i, j] of [[0, 0], [1, 0], [1, 1], [0, 1]]) { g.p.push(x + i * w, y + j * h, z); g.n.push(0, 0, 1); g.uv.push(x + i * w - org[0], y + j * h - org[1]); g.uv1.push(...size); g.c.push(...c); g.l.push(...l); g.f.push(...f) }
  g.ix.push(k, k + 1, k + 2, k, k + 2, k + 3)
}
const f32 = (a: number[], n: number) => new THREE.Float32BufferAttribute(a, n)
export function opaqueGeometry(b: Buf): THREE.BufferGeometry { const g = new THREE.BufferGeometry(); g.setAttribute('position', f32(b.p, 3)); g.setAttribute('normal', f32(b.n, 3)); g.setAttribute('uv', f32(b.uv, 2)); g.setAttribute('color', f32(b.c, 4)); g.setAttribute('_matid', f32(b.id, 1)); g.setIndex(b.ix); return g }
export function glassGeometry(b: GBuf): THREE.BufferGeometry { const g = new THREE.BufferGeometry(); g.setAttribute('position', f32(b.p, 3)); g.setAttribute('normal', f32(b.n, 3)); g.setAttribute('uv', f32(b.uv, 2)); g.setAttribute('uv1', f32(b.uv1, 2)); g.setAttribute('color', f32(b.c, 4)); g.setAttribute('_lights', f32(b.l, 4)); g.setAttribute('_frame', f32(b.f, 3)); g.setIndex(b.ix); return g }

function label(ctx: Ctx, lines: string[], w: number, h: number): THREE.Mesh {
  const c = document.createElement('canvas'); c.width = 512; c.height = Math.round((512 * h) / w); const x = c.getContext('2d')!
  x.fillStyle = '#e8e6e0'; x.fillRect(0, 0, c.width, c.height); x.fillStyle = '#222'; lines.forEach((l, i) => { x.font = `${i ? 26 : 40}px sans-serif`; x.fillText(l, 14, 44 + i * 36, 484) })
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8
  return new THREE.Mesh(new THREE.PlaneGeometry(w, h), ctx.shade(new THREE.MeshStandardMaterial({ map: t, roughness: 0.9 }), { snow: 0 }))
}

/** A window with its joinery, facing +z, wall face at z. Returns nothing, writes into both buffers. */
function sash(b: Buf, g: GBuf, x: number, y: number, z: number, w: number, h: number, nx: number, ny: number, rnd: () => number, o: { recess?: number; bar?: number; fw?: number; mat?: number; tint?: V3; blind?: number; lit?: number; frost?: number } = {}): void {
  const { recess = 0.14, bar = 0.024, fw = 0.05, mat = matId('paint_smooth'), tint = [0.8, 0.78, 0.72] } = o, zz = z - recess, seed = rnd()
  const bl = o.blind ?? (rnd() < 0.5 ? 0 : [0.15, 0.3, 0.5, 0.75, 1][Math.floor(rnd() * 5)]), lit = o.lit ?? [0.15, 0.35, 0.6, 0.8][Math.floor(rnd() * 4)]
  pane(g, x, y, zz - 0.03, w, h, [w, h], [x, y], [seed, lit, bl, o.frost ?? 0], [nx, ny, 0, 0])
  for (let i = 0; i <= nx; i++) { const e = i === 0 || i === nx, q = e ? fw : bar, c = x + (w * i) / nx + (i === 0 ? fw / 2 : i === nx ? -fw / 2 : 0); box(b, c - q / 2, y, zz - 0.05, c + q / 2, y + h, zz, mat, undefined, tint) }
  for (let j = 0; j <= ny; j++) { const e = j === 0 || j === ny || (ny > 1 && j === ny / 2), q = e ? fw : bar, c = y + (h * j) / ny + (j === 0 ? fw / 2 : j === ny ? -fw / 2 : 0); box(b, x, c - q / 2, zz - 0.05, x + w, c + q / 2, zz + (e ? 0.008 : 0), mat, undefined, tint) }
}
/** Wall in the plane z with rectangular holes, reveals and stone sills. */
function wall(b: Buf, x0: number, x1: number, y0: number, y1: number, z: number, holes: [number, number, number, number][], id: number, trim: number, recess = 0.16): void {
  const xs = [...new Set([x0, x1, ...holes.flatMap(h => [h[0], h[0] + h[2]])])].sort((a, c) => a - c), ys = [...new Set([y0, y1, ...holes.flatMap(h => [h[1], h[1] + h[3]])])].sort((a, c) => a - c)
  for (let i = 0; i < xs.length - 1; i++) for (let j = 0; j < ys.length - 1; j++) {
    const cx = (xs[i] + xs[i + 1]) / 2, cy = (ys[j] + ys[j + 1]) / 2; if (holes.some(h => cx > h[0] && cx < h[0] + h[2] && cy > h[1] && cy < h[1] + h[3])) continue
    const under = holes.some(h => cx > h[0] && cx < h[0] + h[2] && Math.abs(h[1] - ys[j + 1]) < 1e-6), H = ys[j + 1] - ys[j]
    const W: [number, number][] = ys[j] === y0 && !under ? [[0, 0.7], [Math.min(0.6, H * 0.9), 0.35], [H, 0.35]] : under ? [[0, 0.35], [Math.max(0.01, H - 1.2), 0.35], [H, 0.85]] : [[0, 0.35], [H, 0.35]]
    rect(b, [xs[i], ys[j], z], [1, 0, 0], [0, 1, 0], xs[i + 1] - xs[i], H, id, W, [1, 1, 1], [xs[i] - x0, ys[j] - y0])
  }
  for (const [x, y, w, h] of holes) {
    rect(b, [x, y, z], [0, 0, -1], [0, 1, 0], recess, h, id); rect(b, [x + w, y, z - recess], [0, 0, 1], [0, 1, 0], recess, h, id); rect(b, [x, y + h, z - recess], [1, 0, 0], [0, 0, 1], w, recess, trim)
    box(b, x - 0.08, y - 0.13, z - recess, x + w + 0.08, y, z + 0.06, trim, [[0, 0.5], [0.13, 0.3]])
  }
}

export async function buildChart(ctx: Ctx): Promise<void> {
  const { opaque, glass, set } = await createArchMaterials(ctx); await set.ready
  const root = new THREE.Group(); root.position.set(0, CHART_Y, 0); root.name = 'chart'; ctx.scene.add(root)
  const add = (g: THREE.BufferGeometry, m: THREE.Material, x = 0, z = 0) => { const o = new THREE.Mesh(g, m); o.position.set(x, 0, z); o.castShadow = o.receiveShadow = true; root.add(o); return o }
  const floor = buf(); rect(floor, [-600, 0, 600], [1, 0, 0], [0, 0, -1], 1200, 1200, matId('concrete_walk')); add(opaqueGeometry(floor), opaque)

  // 1. Free-standing walls, 6 x 4 m, 10 across and 8 deep. Sunny side faces +z (south), shady side -z.
  const at = (i: number) => [((i % 10) - 4.5) * 9, -Math.floor(i / 10) * 16] as const, walls = buf()
  MATERIALS.forEach((m, i) => {
    const [x, z] = at(i), k = m.id, W: [number, number][] = [[0, 0.7], [0.6, 0.35], [2.7, 0.35], [3.88, 0.85], [4, 0.6]]
    if (m.kind === 'ground' || m.kind === 'roof') box(walls, x - 3, 0, z - 0.2, x + 3, 4, z + 0.2, k, [[0, 0.35], [4, 0.35]]); else { box(walls, x - 3, 0, z - 0.2, x + 3, 4, z + 0.2, k, W); box(walls, x - 3.1, 3.98, z - 0.3, x + 3.1, 4.12, z + 0.3, matId('limestone_smooth')) }
    sphere(walls, x + 2.1, 0.8, z + 1.5, 0.8, k); sphere(walls, x - 2.1, 0.8, z - 1.5, 0.8, k)
    for (const s of [1, -1]) { const l = label(ctx, [`${m.id}  ${m.name}`, `rough ${m.rough}  metal ${m.metal}  tile ${m.tile[0]} m`], 1.6, 0.36); l.position.set(x - s * 1.9, 0.2, z + s * 1.0); l.rotation.set(-0.5, s > 0 ? 0 : Math.PI, 0, 'YXZ'); root.add(l) }
  })
  add(opaqueGeometry(walls), opaque)

  // 2. One big board with all of them side by side, 16 x 5 squares of 2 m.
  const board = buf(); MATERIALS.forEach((m, i) => { const x = -16 + (i % 16) * 2, y = 0.5 + (5 - Math.floor(i / 16)) * 2; rect(board, [x + 0.04, y + 0.04, 60], [1, 0, 0], [0, 1, 0], 1.92, 1.92, m.id); rect(board, [x + 1.96, y + 0.04, 59.6], [-1, 0, 0], [0, 1, 0], 1.92, 1.92, m.id) })
  box(board, -16.2, 0, 59.7, 16.2, 12.6, 59.9, matId('concrete_smooth')); add(opaqueGeometry(board), opaque)

  // 3. Windows. Group i stands at x = 80 + 30 i, facing south.
  let seed = 7; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647 }
  const b = buf(), g = gbuf(), X = (i: number) => 80 + 30 * i, T = matId('limestone_smooth')
  { const x = X(0), H: [number, number, number, number][] = []; for (let j = 0; j < 3; j++) for (let i = 0; i < 6; i++) H.push([x - 9 + i * 3 + 0.9, 1.1 + j * 3.6, 1.15, 2.1]); wall(b, x - 9, x + 9, 0, 11.4, 0, H, matId('brick_red_old'), T); for (const h of H) sash(b, g, h[0], h[1], 0, h[2], h[3], 2, 4, rnd) }
  { const x = X(1), H: [number, number, number, number][] = []; for (let j = 0; j < 3; j++) for (let i = 0; i < 5; i++) H.push([x - 9 + i * 3.6 + 0.6, 1.0 + j * 3.6, 2.4, 1.8]); wall(b, x - 9, x + 9, 0, 11.4, 0, H, matId('limestone_panel'), T); for (const h of H) sash(b, g, h[0], h[1], 0, h[2], h[3], 2, 1, rnd, { bar: 0.05, mat: matId('aluminium'), tint: [0.9, 0.9, 0.9] }) }
  { // curtain wall, 18 x 10.8 m, three storeys of three rooms each, spandrels between
    const x = X(2), al = matId('aluminium'), sp = matId('spandrel_glass')
    for (let j = 0; j < 3; j++) { const y = j * 3.6; for (let i = 0; i < 4; i++) pane(g, x - 9 + i * 4.5, y + 0.6, -0.12, 4.5, 3.0, [4.5, 3.0], [x - 9 + i * 4.5, y + 0.6], [rnd(), 0.6, rnd() < 0.7 ? 0 : rnd() * 0.6, 0], [3, 1, 0, 0]); rect(b, [x - 9, y, -0.12], [1, 0, 0], [0, 1, 0], 18, 0.6, sp, undefined, [0.6, 0.9, 1]) }
    for (let i = 0; i <= 12; i++) box(b, x - 9 + i * 1.5 - 0.03, 0, -0.16, x - 9 + i * 1.5 + 0.03, 10.8, 0.05, al); for (let j = 0; j < 3; j++) for (const y of [0, 0.6]) box(b, x - 9, j * 3.6 + y - 0.03, -0.16, x + 9, j * 3.6 + y + 0.03, 0.03, al)
    box(b, x - 9.4, 0, -8, x - 9.05, 11, 0.1, matId('concrete_smooth')); box(b, x + 9.05, 0, -8, x + 9.4, 11, 0.1, matId('concrete_smooth')); box(b, x - 9.4, 10.8, -8, x + 9.4, 11.1, 0.1, matId('metal_dark')) }
  { // the same windows as the first group, but flat: bars and frames drawn by the shader (LOD1)
    const x = X(3); for (let j = 0; j < 3; j++) for (let i = 0; i < 6; i++) { const h = [x - 9 + i * 3 + 0.9, 1.1 + j * 3.6, 1.15, 2.1]; pane(g, h[0], h[1], 0.005, h[2], h[3], [h[2], h[3]], [h[0], h[1]], [rnd(), [0.15, 0.35, 0.6, 0.8][Math.floor(rnd() * 4)], rnd() < 0.5 ? 0 : rnd(), 0], [2, 4, 0.024, 0.06]) } rect(b, [x - 9, 0, 0], [1, 0, 0], [0, 1, 0], 18, 11.4, matId('brick_red_old')) }
  { // a long slab, 24 windows by 7 storeys, to judge repetition and the night
    const x = X(5) + 20, H: [number, number, number, number][] = []; for (let j = 0; j < 7; j++) for (let i = 0; i < 24; i++) H.push([x - 36 + i * 3 + 0.75, 1.1 + j * 3.4, 1.5, 1.7]); wall(b, x - 36, x + 36, 0, 25, 0, H, matId('brick_buff'), T); for (const h of H) sash(b, g, h[0], h[1], 0, h[2], h[3], 2, 2, rnd, { recess: 0.12 }) }
  const win = new THREE.Group(); win.add(add(opaqueGeometry(b), opaque), add(glassGeometry(g), glass)); root.add(win)

  const view = (p: V3, l: V3, fov = 45) => { root.updateMatrixWorld(true); const [a, c] = [p, l].map(q => (q[0] > 60 ? win : root).localToWorld(new THREE.Vector3(...q))); (window as any).__fa.setView({ pos: [a.x, -a.z, a.y], look: [c.x, -c.z, c.y], fov }) }
  ;(window as any).__chart = {
    see(name: string, d = 6, o: { x?: number; y?: number; fov?: number } = {}) { const [x, z] = at(MATERIALS.findIndex(m => m.name === name)), s = Math.sign(d); view([x + (o.x ?? 0), o.y ?? 1.7, z + d + s * 0.2], [x + (o.x ?? 0) * 0.3, o.y ?? 1.8, z], o.fov ?? 50) },
    all(s = 1) { view([0, 6.4, 59.8 + s * 21], [0, 6.4, 59.8], 52) },
    row(j = 0, s = 1) { view([0, 5, -16 * j + s * 13], [0, 1.2, -16 * j], 100) },
    glass(i = 0, d = 14, o: { x?: number; y?: number; tx?: number; ty?: number; fov?: number } = {}) { view([X(i) + (o.x ?? -4), o.y ?? 1.7, d], [X(i) + (o.tx ?? 0), o.ty ?? 4.6, 0], o.fov ?? 55) },
    /** Puts window group i on real ground: its centre at campus east, north, facing az degrees clockwise from north. */
    stand(i: number, e: number, n: number, az: number) { win.rotation.y = Math.PI - (az * Math.PI) / 180; win.position.set(0, 0, 0); win.updateMatrixWorld(true); const c = win.localToWorld(new THREE.Vector3(X(i), 0, 0)); win.position.set(e - c.x, ctx.heightAt(e, -n) - CHART_Y, -n - c.z); win.updateMatrixWorld(true) },
    /** GPU milliseconds of whole frames: [best tenth, median]. Then the same with the glass and with everything opaque hidden. */
    async cost(n = 60) {
      const gl = ctx.renderer.getContext() as WebGL2RenderingContext, X = gl.getExtension('EXT_disjoint_timer_query_webgl2'), e = (window as any).__fa.engine; if (!X) return 'no timer'
      const run = async () => { const t: number[] = []; for (let i = 0; i < n; i++) { const q = gl.createQuery()!; gl.beginQuery(X.TIME_ELAPSED_EXT, q); e.frame(1 / 60); gl.endQuery(X.TIME_ELAPSED_EXT); while (!gl.getQueryParameter(q, gl.QUERY_RESULT_AVAILABLE)) await new Promise(r => setTimeout(r, 1)); t.push(gl.getQueryParameter(q, gl.QUERY_RESULT) / 1e6); gl.deleteQuery(q) } t.sort((a, b) => a - b); return [t[Math.floor(n / 10)], t[n >> 1]].map(v => +v.toFixed(2)) }
      const set_ = (m: THREE.Material, v: boolean) => root.traverse(o => { if ((o as THREE.Mesh).material === m) o.visible = v })
      const all = await run(); set_(glass, false); const noGlass = await run(); set_(opaque, false); const none = await run(); set_(opaque, true)
      // The same walls in a bare standard material: what light and shadow cost by themselves
      const bare = ctx.shade(new THREE.MeshStandardMaterial({ color: 0x808080, roughness: 0.85 })); root.traverse(o => { if ((o as THREE.Mesh).material === opaque) (o as THREE.Mesh).material = bare }); e.frame(0); const plain = await run(); root.traverse(o => { if ((o as THREE.Mesh).material === bare) (o as THREE.Mesh).material = opaque }); set_(glass, true)
      return { size: [ctx.renderer.domElement.width, ctx.renderer.domElement.height], all, noGlass, plain, none }
    },
    facade(d = 60) { view([X(5) + 20 - 30, 1.7, d], [X(5) + 20, 11, 0], 50) },
  }
}
