// Small signs for lists: a hall is its own ground plan, everything else a few strokes of the same pen.
import { s } from './dom'
import type { Place } from './places'
const PEN: Record<string, string> = {
  statue: 'M13 4.2a2.6 2.6 0 1 1-.01 0M10.6 10.4h4.8l1 7.2H9.6ZM7.4 21.8h11.2M8.8 17.6h8.4v4.2H8.8Z', bridge: 'M2 10.5h22M3.5 21c0-11 19-11 19 0M6 10.5v4M20 10.5v4', falls: 'M3 6.5h7c1.6 0 2 .8 2 2.4v13M12.4 6.5h3M15.4 8.5V22M18.6 7.4V22M21.6 7V22', gorge: 'M9 2.5c-3 6 2 9-1 14-1 2-1 4-1 7M17 2.5c3 6-2 9 1 14 1 2 1 4 1 7M3 6l4 .8M3 12l5 .6M3 18l3.4.4M23 6l-4 .8M23 12l-5 .6M23 18l-3.4.4',
  lake: 'M3 9c3-2.6 5-2.6 8 0s5 2.6 8 0 4-1.6 4.6-1.6M3 14.5c3-2.6 5-2.6 8 0s5 2.6 8 0 4-1.6 4.6-1.6M3 20c3-2.6 5-2.6 8 0s5 2.6 8 0 4-1.6 4.6-1.6', quad: 'M4 5.5h18v16H4ZM4 5.5l18 16M22 5.5l-18 16', garden: 'M8.6 8.6a4 4 0 1 1-.01 0M18 6.6a3.2 3.2 0 1 1-.01 0M17 15a4.4 4.4 0 1 1-.01 0M8 18.4a2.6 2.6 0 1 1-.01 0', gate: 'M4.5 23V6.4h5V23M16.5 23V6.4h5V23M9.5 12.4c0-4.6 7-4.6 7 0M3.4 6.4h7.2M15.4 6.4h7.2',
  viewpoint: 'M3 20.5l6-9 4 5.4 3.6-7.2L23 20.5M3 23h20', tradition: 'M13 3.5v19M4.8 8.2l16.4 9.6M21.2 8.2L4.8 17.8', vanished: 'M5 7h16v13H5Z',
}
export function glyph(p: Place, rings?: Float64Array[]): SVGElement {
  const g = s('svg', { viewBox: '0 0 26 26', class: 'glyph', 'aria-hidden': 'true' })
  if (rings?.length) {
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (const q of rings) for (let i = 0; i < q.length; i += 2) { x0 = Math.min(x0, q[i]); x1 = Math.max(x1, q[i]); y0 = Math.min(y0, q[i + 1]); y1 = Math.max(y1, q[i + 1]) }
    const k = Math.min(22 / (x1 - x0), 22 / (y1 - y0), .5), cx = (x0 + x1) / 2, cy = (y0 + y1) / 2; g.append(s('path', { class: 'plan', 'fill-rule': 'evenodd', d: rings.map(q => { let d = ''; for (let i = 0; i < q.length; i += 2) d += `${i ? 'L' : 'M'}${(13 + (q[i] - cx) * k).toFixed(1)} ${(13 - (q[i + 1] - cy) * k).toFixed(1)}`; return d + 'Z' }).join('') }))
  } else g.append(p.kind === 'building' || p.kind === 'residence' ? s('path', { class: 'plan', d: 'M8 8.5h10v9H8Z' }) : s('path', { class: 'pen' + (p.kind === 'vanished' ? ' gone' : ''), d: PEN[p.kind] ?? PEN.tradition })); return g
}
