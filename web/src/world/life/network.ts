// The walking network and the library of walks, from art/people/paths.py. Scene coordinates (z south).
import type { Assets } from '../../core/types'
import { inflate } from '../terrain/ground-data'

export interface Network {
  x: Float32Array; z: Float32Array; a: Uint16Array; b: Uint16Array; len: Float32Array
  /** room to the left and right of the line, walking from a to b */ left: Float32Array; right: Float32Array
  /** 1 road, 2 steps, 4 crossing */ kind: Uint8Array
  walks: { at: number; n: number; length: number }[]; seq: Uint16Array
  /** walks that begin near a node, for going on from where one arrived */ from: Map<number, number[]>
}
export async function loadNetwork(assets: Assets): Promise<Network> {
  const [m, z] = await Promise.all([assets.json<any>('life/paths.json'), assets.bin('life/paths.bin.z').then(inflate)]), B = z.buffer.slice(z.byteOffset, z.byteOffset + z.byteLength), N = m.nodes, E = m.edges; let o = 0
  const u16 = (n: number) => { const r = new Uint16Array(B.slice(o, o + n * 2)); o += n * 2; return r }, u8 = (n: number) => { const r = new Uint8Array(B, o, n); o += n; return r }
  const nx = u16(N), ny = u16(N), a = u16(E), b = u16(E), hl = u8(E), hr = u8(E), kind = u8(E).slice(), lens = u16(m.walks), seq = u16(m.steps)
  const x = Float32Array.from(nx, v => v / m.scale - m.offset), zz = Float32Array.from(ny, v => -(v / m.scale - m.offset)), len = new Float32Array(E), walks: Network['walks'] = [], from = new Map<number, number[]>()
  for (let i = 0; i < E; i++) len[i] = Math.hypot(x[a[i]] - x[b[i]], zz[a[i]] - zz[b[i]])
  for (let i = 0, at = 0; i < lens.length; i++) { let L = 0; for (let k = 0; k < lens[i]; k++) L += len[seq[at + k] >> 1]; walks.push({ at, n: lens[i], length: L }); if (lens[i]) { const e = seq[at], s = e & 1 ? b[e >> 1] : a[e >> 1]; let l = from.get(s); if (!l) from.set(s, l = []); l.push(i) } at += lens[i] }
  return { x, z: zz, a, b, len, left: Float32Array.from(hl, v => v / 40), right: Float32Array.from(hr, v => v / 40), kind, walks, seq, from }
}
