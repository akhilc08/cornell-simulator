// Draws the map in a worker, so that the world never drops a frame for it. Ink on paper: contours, every measured tree, water lined like an engraved chart, walls in solid ink.
export interface Style { paper: string; ink: string; contour: string; water: string; shore: string; line: string; tree: string; needle: string; town: string; campus: string; hall: string; way: string }
export const DAY: Style = { paper: '#f3efe5', ink: '#1d1b17', contour: '156,112,70', water: '#d3dee1', shore: '#3c6172', line: '74,114,132', tree: '104,118,78', needle: '70,92,70', town: '#c3bbab', campus: '#837a6b', hall: '#23201b', way: '#8d8474' }
export const NIGHT: Style = { paper: '#1a1d22', ink: '#e9e2d2', contour: '176,142,104', water: '#222f39', shore: '#7ea3b5', line: '116,152,170', tree: '122,136,100', needle: '104,128,108', town: '#3b3d40', campus: '#7c7669', hall: '#e2dac8', way: '#8b8579' }
export interface View { e: number; n: number; k: number; w: number; h: number }          // centre, pixels per metre, size in CSS pixels
interface Layer { at: number; len: number; n: number; slugs?: string[] }
export interface Chart { origin: [number, number]; box: number[]; layers: Record<string, Layer>; data: Int16Array; falls: [number, number, string][]; roads: [number, number, number, number, string][] }

export async function readChart(url: string): Promise<Chart> {
  const r = await fetch(url); if (!r.ok) throw new Error('map ' + r.status); const b = await new Response(r.body!.pipeThrough(new DecompressionStream('deflate'))).arrayBuffer(), n = new Uint32Array(b, 0, 1)[0]
  return { ...JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))), data: new Int16Array(b, 4 + n) }
}
/** Walks the lines of a layer in campus metres. */
export function each(c: Chart, name: string, fn: (pts: Float64Array, i: number) => void): void {
  const l = c.layers[name]; if (!l) return; const d = c.data, [ox, oy] = c.origin; let p = l.at; for (let i = 0; p < l.at + l.len; i++) { const n = d[p++], q = new Float64Array(n * 2); let x = d[p++], y = d[p++]; q[0] = ox + x * .1; q[1] = oy + y * .1; for (let j = 1; j < n; j++) { x += d[p++]; y += d[p++]; q[j * 2] = ox + x * .1; q[j * 2 + 1] = oy + y * .1 } fn(q, i) }
}
const AREA = new Set(['water', 'hall', 'campus', 'town', 'field'])

export class Cartographer {
  private p: Record<string, Path2D> = {}; private trees: { tiles: Map<number, number[]>; x: Float32Array; y: Float32Array; r: Float32Array } | null = null; private shoreK: { p: Path2D; k: number }[] = []
  constructor(public chart: Chart) {
    for (const name of Object.keys(chart.layers)) { if (name === 'tree') continue; const path = this.p[name] = new Path2D(); each(chart, name, q => { path.moveTo(q[0], -q[1]); for (let i = 2; i < q.length; i += 2) path.lineTo(q[i], -q[i + 1]); if (AREA.has(name)) path.closePath() }) }
    const l = chart.layers.tree, n = l.n, d = chart.data, x = new Float32Array(n), y = new Float32Array(n), r = new Float32Array(n), tiles = new Map<number, number[]>()
    for (let i = 0; i < n; i++) { x[i] = chart.origin[0] + d[l.at + i] * .1; y[i] = -(chart.origin[1] + d[l.at + n + i] * .1); r[i] = d[l.at + 2 * n + i] * .1; const k = Math.floor(x[i] / 100) * 4096 + Math.floor(y[i] / 100) + 2048; let t = tiles.get(k); if (!t) tiles.set(k, t = []); t.push(i) } this.trees = { tiles, x, y, r }
  }
  draw(g: OffscreenCanvasRenderingContext2D | CanvasRenderingContext2D, v: View, dpr: number, s: Style): void {
    const { k } = v, px = 1 / k, m = (min: number, metres: number) => Math.max(min * px, metres)
    g.setTransform(dpr, 0, 0, dpr, 0, 0); g.fillStyle = s.paper; g.fillRect(0, 0, v.w, v.h); g.setTransform(dpr * k, 0, 0, dpr * k, dpr * (v.w / 2 - v.e * k), dpr * (v.h / 2 + v.n * k)); g.lineJoin = 'round'; g.lineCap = 'round'
    const x0 = v.e - v.w / 2 * px, x1 = v.e + v.w / 2 * px, y0 = -v.n - v.h / 2 * px, y1 = -v.n + v.h / 2 * px, stroke = (name: string, w: number, c: string) => { g.lineWidth = w; g.strokeStyle = c; g.stroke(this.p[name]) }
    // the lie of the land
    if (k > .42) stroke('contour', .55 * px, `rgba(${s.contour},${k > .9 ? .42 : .3})`); stroke('index', .85 * px, `rgba(${s.contour},.62)`)
    // trees, each where it stands and as wide as it is
    if (this.trees) {
      const { tiles, x, y, r } = this.trees, leaf = new Path2D(), pine = new Path2D(), T = Math.PI * 2; for (let a = Math.floor(x0 / 100); a <= Math.floor(x1 / 100); a++) for (let b = Math.floor(y0 / 100); b <= Math.floor(y1 / 100); b++) for (const i of tiles.get(a * 4096 + b + 2048) ?? []) { const q = Math.abs(r[i]) * .86, o = r[i] < 0 ? pine : leaf; if (k < .42) o.rect(x[i] - q * .8, y[i] - q * .8, q * 1.6, q * 1.6); else { o.moveTo(x[i] + q, y[i]); o.arc(x[i], y[i], q, 0, T) } }
      const soft = k < .8 ? .2 : .15; g.fillStyle = `rgba(${s.tree},${soft})`; g.fill(leaf); g.fillStyle = `rgba(${s.needle},${soft + .12})`; g.fill(pine); if (k > .8) { g.lineWidth = Math.min(.8, .3 + k * .14) * px; g.strokeStyle = `rgba(${s.tree},${Math.min(.75, .22 + k * .16)})`; g.stroke(leaf); g.strokeStyle = `rgba(${s.needle},${Math.min(.9, .34 + k * .18)})`; g.stroke(pine) }
    }
    // water, lined along its shore
    g.fillStyle = s.water; g.fill(this.p.water, 'evenodd'); stroke('creek', Math.min(2.4 * px, Math.max(1 * px, 1.4)), s.shore); stroke('shore', .5 * px, `rgba(${s.line},.5)`); stroke('water', .9 * px, s.shore)
    if (k > .6) stroke('field', .7 * px, `rgba(${s.line.length ? s.contour : ''},.9)`)
    // ways: casing first, then paper
    const W: [string, number, number][] = [['lane', 1.1, 5], ['minor', 1.7, 8], ['major', 2.4, 12]]; if (k < .5) W.shift(); for (const [n, a, b] of W) stroke(n, m(a, b) + 1.3 * px, s.way); for (const [n, a, b] of W) stroke(n, m(a, b), s.paper)
    if (k > .42) stroke('path', k > 1.6 ? 1 * px : .75 * px, s.way); if (k > .8) { g.lineCap = 'butt'; g.setLineDash([.55, .75]); stroke('steps', m(2.4, 2.6), s.hall); g.setLineDash([]); g.lineCap = 'round' }
    g.setLineDash([4 * px, 3 * px]); stroke('rail', 1 * px, s.way); g.setLineDash([])
    // walls
    g.fillStyle = s.town; g.fill(this.p.town, 'evenodd'); g.fillStyle = s.campus; g.fill(this.p.campus, 'evenodd'); g.fillStyle = s.hall; g.fill(this.p.hall, 'evenodd')
  }
}

declare const self: any
if (typeof (globalThis as any).document === 'undefined') {
  let c: Cartographer | null = null, canvas: OffscreenCanvas | null = null
  self.onmessage = async (m: MessageEvent) => {
    const q = m.data; try {
      if (q.url) { c = new Cartographer(await readChart(q.url)); self.postMessage({ ready: true }); return } if (!c || !q.view) return
      const v = q.view as View, W = Math.round(v.w * q.dpr), H = Math.round(v.h * q.dpr); if (!canvas || canvas.width !== W || canvas.height !== H) canvas = new OffscreenCanvas(W, H); const t = performance.now(); c.draw(canvas.getContext('2d', { alpha: false })!, v, q.dpr, q.style); const b = canvas.transferToImageBitmap(); self.postMessage({ id: q.id, view: v, bitmap: b, night: q.night, ms: performance.now() - t }, [b])
    } catch (e: any) { self.postMessage({ error: String(e?.message ?? e) }) }
  }
}
