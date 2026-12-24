// For the workers: which materials a shape uses and the box of each. No imports here, so that a worker stays small.
type List = [id: number, x0: number, y0: number, z0: number, x1: number, y1: number, z1: number][]
/** ids and positions with their strides; with an index only the corners between a and b. */
export function extents(ids: ArrayLike<number>, si: number, P: ArrayLike<number>, sp: number, index: ArrayLike<number> | null, a: number, b: number): List {
  const m = new Map<number, List[number]>(); let was = -1, e: List[number] | undefined
  for (let q = a; q < b; q++) {
    const i = index ? index[q] : q, id = Math.round(ids[i * si]), x = P[i * sp], y = P[i * sp + 1], z = P[i * sp + 2]
    if (id !== was) { was = id; e = m.get(id); if (!e) m.set(id, e = [id, x, y, z, x, y, z]) }
    const o = e!; if (x < o[1]) o[1] = x; if (y < o[2]) o[2] = y; if (z < o[3]) o[3] = z; if (x > o[4]) o[4] = x; if (y > o[5]) o[5] = y; if (z > o[6]) o[6] = z
  }
  return [...m.values()]
}
