// Dark runs of rain water from the bronze down the granite, as on White's north side. Drawn here, no picture behind them.
import * as THREE from 'three'
import type { Ctx } from '../../core/types'

/** at: top of the run in the middle (campus metres), out: the wall's outward direction, w and h in metres, a: strength. */
export interface Stain { at: [number, number, number]; out: [number, number]; w: number; h: number; a: number }

const c = Math.cos(2.76 * Math.PI / 180), s = Math.sin(2.76 * Math.PI / 180), W = (x: number, y: number, z: number): [number, number, number] => [95.65 + c * x - s * y, 165.56 + s * x + c * y, z]
/** White's plinth: two long runs and a few short ones under the bronze's edge on the north, faint ones on the south and west. */
export const STAINS: Stain[] = [
  ...([[-.30, .075, .74, .9], [-.215, .05, .36, .8], [-.60, .034, .17, .7], [.28, .05, .22, .35], [.62, .04, .30, .3]] as const).map(([x, w, h, a]): Stain => ({ at: W(x, .7165, 248.35), out: [-s, c], w, h, a })),
  ...([[.35, .05, .30, .35], [-.42, .04, .18, .3]] as const).map(([x, w, h, a]): Stain => ({ at: W(x, -.7165, 248.35), out: [s, -c], w, h, a })),
]

function runs(): THREE.DataTexture {
  const w = 128, h = 256, d = new Uint8Array(w * h * 4), r = (x: number, y: number) => { const q = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return q - Math.floor(q) }
  const n = (x: number, y: number) => { const i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j, a = f * f * (3 - 2 * f), b = g * g * (3 - 2 * g); return (r(i, j) * (1 - a) + r(i + 1, j) * a) * (1 - b) + (r(i, j + 1) * (1 - a) + r(i + 1, j + 1) * a) * b }
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
    const t = 1 - (j + .5) / h, x = (i + .5) / w - .5 + (n(3, t * 7) - .5) * .16, half = .40 - .20 * t + (n(9, t * 16) - .5) * .12, edge = Math.min(1, Math.max(0, (half - Math.abs(x)) / .09 + (n(i / 7, j / 9) - .5) * .9))
    const end = Math.min(1, Math.max(0, (1 - t) / .22 + (n(i / 9, 5) - .6) * 1.2)), grain = .72 + .28 * n(i / 2.1, j / 2.6), k = (j * w + i) * 4; d[k] = d[k + 1] = d[k + 2] = 255; d[k + 3] = 255 * edge * end * grain
  }
  const t = new THREE.DataTexture(d, w, h); t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = 8; t.needsUpdate = true; return t
}

export function stains(ctx: Ctx): THREE.Mesh {
  const P: number[] = [], N: number[] = [], U: number[] = [], C: number[] = [], I: number[] = []
  for (const q of STAINS) {
    const [ox, oy] = q.out, ux = -oy, uy = ox, b = P.length / 3
    for (const [e, f] of [[-.5, 1], [.5, 1], [.5, 0], [-.5, 0]]) { P.push(q.at[0] + ux * e * q.w + ox * .0014, q.at[2] - f * q.h, -(q.at[1] + uy * e * q.w + oy * .0014)); N.push(ox, 0, -oy); U.push(e + .5, 1 - f); C.push(1, 1, 1, q.a) }
    I.push(b, b + 1, b + 2, b, b + 2, b + 3)
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 4)); g.setIndex(I)
  const m = new THREE.MeshStandardMaterial({ color: new THREE.Color(.030, .034, .030), map: runs(), vertexColors: true, roughness: .7, transparent: true, opacity: .8, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2, side: THREE.DoubleSide }); m.name = 'stains'
  const o = new THREE.Mesh(g, ctx.shade(m, { snow: 0 })); o.name = 'stains'; o.renderOrder = 1; o.receiveShadow = true; return o
}
