// Reads the compact building tiles written by geo/buildings/facades/write.py. The layout is documented there; keep the two in step.
export interface Mat { id: number; r: number; g: number; b: number; w: number }
export interface Face { role: number; gu: number; gv: number; tri: number[] }
export interface Edge { au: number; av: number; az: number; bu: number; bv: number; bz: number; iau: number; iav: number; ibu: number; ibv: number; kind: number; nb: number; face: number; o: number }
export interface Wall { au: number; av: number; bu: number; bv: number; L: number; kind: number; nb: number; role: number; top: number[]; g0: number; g1: number; on: number }
export interface Block { flat: boolean; open: boolean; eave: number; ridge: number; role: number; v: number[]; faces: Face[]; edges: Edge[]; walls: Wall[]; steps: number[][] }
export interface Building { id: string; num: number; flags: number; x: number; y: number; c: number; s: number; z: number; mats: Mat[]; styles: number[][]; blocks: Block[]; elements: { t: number; a: number[] }[] }

class Rd {
  i = 0
  b: Uint8Array
  constructor(b: Uint8Array) { this.b = b }
  u(): number { let r = 0, m = 1, c = 0; do { c = this.b[this.i++]; r += (c & 127) * m; m *= 128 } while (c & 128); return r }
  s(): number { const x = this.u(); return x % 2 ? -(x + 1) / 2 : x / 2 }
  cm(): number { return this.s() / 100 }
  ints(): number[] { const n = this.u(), a = new Array(n); for (let i = 0; i < n; i++) a[i] = this.s(); return a }
}

export async function inflate(buf: ArrayBuffer): Promise<Uint8Array> {
  const s = new Blob([buf]).stream().pipeThrough(new DecompressionStream('deflate'))
  return new Uint8Array(await new Response(s).arrayBuffer())
}

export function parse(bytes: Uint8Array): Building[] {
  const r = new Rd(bytes); if (r.u() !== 2) throw new Error('buildings: unknown tile version')
  const n = r.u(), out: Building[] = []
  for (let q = 0; q < n; q++) {
    const len = r.u(), end = r.i + len
    const ty = r.u(), num = r.u(), part = r.u(), flags = r.u(), x = r.cm(), y = r.cm(), a = r.s() / 1e4, z = r.cm()
    const b: Building = { id: 'wr'[ty] + num + (part ? '.' + part : ''), num, flags, x, y, c: Math.cos(a), s: Math.sin(a), z, mats: [], styles: [], blocks: [], elements: [] }
    for (let k = r.u(); k > 0; k--) b.mats.push({ id: r.u(), r: r.u(), g: r.u(), b: r.u(), w: r.u() / 100 })
    for (let k = r.u(); k > 0; k--) b.styles.push(r.ints())
    for (let k = r.u(); k > 0; k--) {
      const fl = r.u(), B: Block = { flat: (fl & 1) === 1, open: (fl & 2) === 2, eave: r.cm(), ridge: r.cm(), role: r.u(), v: [], faces: [], edges: [], walls: [], steps: [] }
      for (let m = r.u(); m > 0; m--) B.v.push(r.cm(), r.cm(), r.cm())
      for (let m = r.u(); m > 0; m--) { const f: Face = { role: r.u(), gu: r.s() / 1e4, gv: r.s() / 1e4, tri: [] }; for (let t = r.u() * 3; t > 0; t--) f.tri.push(r.u()); B.faces.push(f) }
      for (let m = r.u(); m > 0; m--) { const e: any = { au: r.cm(), av: r.cm(), az: r.cm(), bu: r.cm(), bv: r.cm(), bz: r.cm(), iau: r.cm(), iav: r.cm(), ibu: r.cm(), ibv: r.cm() }; const t = r.u(); e.kind = t & 3; e.nb = t >> 2; e.face = r.u(); e.o = r.cm(); B.edges.push(e) }
      for (let m = r.u(); m > 0; m--) {
        const w: any = { au: r.cm(), av: r.cm(), bu: r.cm(), bv: r.cm() }; const t = r.u(); w.kind = t & 3; w.nb = t >> 2; w.role = r.u(); w.top = []
        for (let k2 = r.u(); k2 > 0; k2--) w.top.push(r.cm(), r.cm())
        w.g0 = r.cm(); w.g1 = r.cm(); w.on = r.u(); w.L = Math.hypot(w.bu - w.au, w.bv - w.av); B.walls.push(w)
      }
      for (let m = r.u(); m > 0; m--) B.steps.push([r.cm(), r.cm(), r.cm(), r.cm(), r.cm(), r.cm(), r.cm(), r.cm()])
      b.blocks.push(B)
    }
    for (let k = r.u(); k > 0; k--) { const t = r.u(); b.elements.push({ t, a: r.ints() }) }
    r.i = end; out.push(b)
  }
  return out
}
