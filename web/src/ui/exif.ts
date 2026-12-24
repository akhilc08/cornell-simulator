// A still knows where and when it was taken: writes the place, the hour, the lens and the direction into the JPEG, as a camera does.
import { toLatLng } from './geo'
import type { Season } from './host'
const DAY: Record<Season, string> = { spring: '2026:04:30', summer: '2026:06:27', autumn: '2026:10:24', winter: '2027:01:20' }
type Val = string | number | [number, number][] | Uint8Array
interface Tag { id: number; type: 1 | 2 | 3 | 4 | 5 | 7; v: Val }

/** One TIFF directory, little endian, with its long values behind it. */
function ifd(tags: Tag[], at: number, next = 0): Uint8Array {
  tags.sort((a, b) => a.id - b.id); const head = 2 + tags.length * 12 + 4, tail: number[] = [], out = new Uint8Array(4096), d = new DataView(out.buffer); d.setUint16(0, tags.length, true)
  tags.forEach((t, i) => {
    const p = 2 + i * 12; let bytes: number[] = [], n = 1; const u32 = (v: number) => [v & 255, (v >> 8) & 255, (v >> 16) & 255, (v >>> 24) & 255]
    if (t.type === 2) { bytes = [...new TextEncoder().encode(t.v as string), 0]; n = bytes.length } else if (t.type === 3) bytes = [(t.v as number) & 255, (t.v as number) >> 8]; else if (t.type === 4) bytes = u32(t.v as number); else if (t.type === 5) { const r = t.v as [number, number][]; n = r.length; bytes = r.flatMap(([a, b]) => [...u32(a), ...u32(b)]) } else { bytes = [...(t.v as Uint8Array)]; n = bytes.length }
    d.setUint16(p, t.id, true); d.setUint16(p + 2, t.type, true); d.setUint32(p + 4, n, true); if (bytes.length <= 4) bytes.forEach((b, j) => { out[p + 8 + j] = b }); else { if (tail.length % 2) tail.push(0); d.setUint32(p + 8, at + head + tail.length, true); tail.push(...bytes) }
  }); d.setUint32(2 + tags.length * 12, next, true); out.set(tail, head); return out.slice(0, head + tail.length)
}
export interface Shot { e: number; n: number; z: number; heading: number; focal: number; stop: number; season: Season; hour: number; place: string }

export async function stamp(png: Blob, s: Shot, quality = .95): Promise<Blob> {
  const bm = await createImageBitmap(png), c = document.createElement('canvas'); c.width = bm.width; c.height = bm.height; c.getContext('2d')!.drawImage(bm, 0, 0); bm.close(); const jpg = new Uint8Array(await (await new Promise<Blob>((ok, no) => c.toBlob(b => b ? ok(b) : no(new Error('jpeg')), 'image/jpeg', quality))).arrayBuffer())
  const { lat, lng } = toLatLng(s.e, s.n), dms = (v: number): [number, number][] => { v = Math.abs(v); const a = Math.floor(v), m = Math.floor((v - a) * 60); return [[a, 1], [m, 1], [Math.round(((v - a) * 60 - m) * 60 * 10000), 10000]] }, two = (v: number) => String(v).padStart(2, '0'), sec = Math.round(s.hour * 3600), when = `${DAY[s.season]} ${two(Math.floor(sec / 3600) % 24)}:${two(Math.floor(sec / 60) % 60)}:${two(sec % 60)}`, R = (v: number, k = 100): [number, number][] => [[Math.round(v * k), k]]
  const ex: Tag[] = [{ id: 0x829d, type: 5, v: R(s.stop, 10) }, { id: 0x9000, type: 7, v: new TextEncoder().encode('0232') }, { id: 0x9003, type: 2, v: when }, { id: 0x9004, type: 2, v: when }, { id: 0x9011, type: 2, v: s.season === 'winter' ? '-05:00' : '-04:00' }, { id: 0x920a, type: 5, v: R(s.focal, 10) }, { id: 0xa405, type: 3, v: Math.round(s.focal) }, { id: 0xa434, type: 2, v: 'Far Above 18-200 mm' }]
  const gps: Tag[] = [{ id: 0, type: 1, v: new Uint8Array([2, 3, 0, 0]) }, { id: 1, type: 2, v: lat < 0 ? 'S' : 'N' }, { id: 2, type: 5, v: dms(lat) }, { id: 3, type: 2, v: lng < 0 ? 'W' : 'E' }, { id: 4, type: 5, v: dms(lng) }, { id: 5, type: 1, v: new Uint8Array([0]) }, { id: 6, type: 5, v: R(s.z) }, { id: 16, type: 2, v: 'T' }, { id: 17, type: 5, v: R(s.heading) }]
  const main = (e: number, g: number): Tag[] => [{ id: 0x010e, type: 2, v: `${s.place}, Cornell, drawn by Far Above` }, { id: 0x010f, type: 2, v: 'Far Above' }, { id: 0x0110, type: 2, v: 'Far Above' }, { id: 0x0132, type: 2, v: when }, { id: 0x8769, type: 4, v: e }, { id: 0x8825, type: 4, v: g }]
  const a = ifd(main(0, 0), 8).length, pad = a % 2, at1 = 8 + a + pad, b = ifd(ex, at1), at2 = at1 + b.length + (b.length % 2), g = ifd(gps, at2), m = ifd(main(at1, at2), 8), tiff = new Uint8Array(at2 + g.length); tiff.set([0x49, 0x49, 42, 0, 8, 0, 0, 0]); tiff.set(m, 8); tiff.set(b, at1); tiff.set(g, at2)
  const n = tiff.length + 8, app1 = new Uint8Array(4 + 6 + tiff.length); app1.set([0xff, 0xe1, n >> 8, n & 255, 0x45, 0x78, 0x69, 0x66, 0, 0]); app1.set(tiff, 10); return new Blob([jpg.slice(0, 2), app1, jpg.slice(2)], { type: 'image/jpeg' })
}
