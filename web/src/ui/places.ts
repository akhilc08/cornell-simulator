// The place book: everything with a name, how to find it, and what to call the spot where the visitor stands.
import type { Hit, Host } from './host'

export interface Place {
  slug: string; name: string; aka: string[]; kind: string; area: string; rank: number; e: number; n: number; z: number; top?: number
  year?: string | null; built?: number | null; architect?: string | null; text?: string | null; view?: { p: number[]; l: number[]; fov: number } | null; osm?: string[]
}
const plain = (s: string) => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[’'.]/g, '').replace(/[^a-z0-9]+/g, ' ').trim()

export class PlaceBook {
  list: Place[] = []; private slug = new Map<string, Place>(); private osm = new Map<string, Place>(); private key: { p: Place; names: string[] }[] = []
  async load(): Promise<void> {
    const get = (u: string) => fetch(u).then(r => r.ok && /json/.test(r.headers.get('content-type') ?? '') ? r.json() : null).catch(() => null)
    const d = await get('/data/places.json')
    if (d?.places?.length) this.list = d.places
    else { // until the place book is written: bare names from the map
      const m = await get('/data/map.json'); const seen = new Set<string>()
      for (const [ring, name, id] of m?.building ?? []) { if (!name || seen.has(name)) continue; seen.add(name); let e = 0, n = 0; for (let i = 0; i < ring.length; i += 2) { e += ring[i]; n += ring[i + 1] } const k = ring.length / 2; this.list.push({ slug: plain(name).replace(/ /g, '-'), name, aka: [], kind: 'building', area: '', rank: 2, e: e / k, n: n / k, z: 245, osm: [id] }) }
    }
    for (const p of this.list) { this.slug.set(p.slug, p); for (const o of p.osm ?? []) this.osm.set(o, p); this.key.push({ p, names: [p.name, ...(p.aka ?? [])].map(plain) }) }
  }
  get(id: string): Place | undefined { return this.slug.get(id) ?? this.osm.get(id) }
  of(hit: Hit): Place | undefined { return this.get(hit.id) }

  /** Best first. Every typed word must begin a word of the name, or sit inside it (weaker). */
  search(q: string, max = 7): Place[] {
    const w = plain(q).split(' ').filter(Boolean); if (!w.length) return []
    const out: { p: Place; s: number }[] = []
    for (const { p, names } of this.key) {
      let best = 0
      names.forEach((name, i) => {
        let s = 0; for (const t of w) { const at = (' ' + name).indexOf(' ' + t); if (at === 0) s += 3; else if (at > 0) s += 2; else if (t.length > 2 && name.includes(t)) s += .8; else { s = -99; break } }
        if (s > 0) { s += name === w.join(' ') ? 3 : 0; s -= name.length * .008 + (i ? .4 : 0); best = Math.max(best, s) }
      })
      if (best > 0) out.push({ p, s: best + (3 - (p.rank || 3)) * .35 })
    }
    return out.sort((a, b) => b.s - a.s).slice(0, max).map(o => o.p)
  }
  /** The best known things around a spot, nearest first. */
  near(e: number, n: number, max = 6): Place[] { const f = (p: Place) => Math.hypot(p.e - e, p.n - n) * (.7 + .3 * (p.rank || 3)); return this.list.filter(p => p.kind !== 'vanished' && p.kind !== 'tradition').sort((a, b) => f(a) - f(b)).slice(0, max) }
  nearest(e: number, n: number, max = 90, ok: (p: Place) => boolean = () => true): Place | null {
    let b: Place | null = null, d = max; for (const p of this.list) { if (!ok(p)) continue; const x = Math.hypot(p.e - e, p.n - n); if (x < d) { d = x; b = p } } return b
  }
}

/** Where to stand for a look at a place that has no view of its own: south-west of it, a little above, facing it. */
export function lookAt(p: Place, host: Host): { p: number[]; l: number[]; fov: number } {
  if (p.view) return p.view
  const e = p.e - 62, n = p.n - 66, z = Math.max(host.groundAt(e, n), p.z) + 24; return { p: [e, n, z], l: [p.e, p.n, p.z + 9], fov: 48 }
}
