// The colour of direct sunlight, summed over the visible spectrum.
// The tables of sky-atmosphere.ts know three wavelengths. Over a short path that is enough; with the sun low it leaves too much red for the blue that is left:
// at 8 degrees red/green 1.86 instead of about 1.6, which on pale stone is salmon, not gold. Real sunlight stays close to the line of glowing bodies: white, yellow, gold, orange.
// So the path through air, ozone and haze is measured here, and each of 41 wavelengths is dimmed on its own before they become red, green and blue.
import * as THREE from 'three'

const R = 6360, H_AIR = 8, H_OZONE = 25, W_OZONE = 15, STEPS = 40
const L: { air: number; ozone: number; haze: number; r: number; g: number; b: number }[] = []
{
  const lobe = (x: number, m: number, a: number, b: number) => Math.exp(-0.5 * ((x - m) / (x < m ? a : b)) ** 2)
  // Chappuis band of ozone, optical depth of the 340 Dobson units over Ithaca, looking straight up
  const O = [[380, 0], [440, .001], [460, .0029], [480, .0068], [500, .0109], [520, .016], [540, .0272], [560, .0357], [575, .0401], [590, .0381], [602, .0432], [620, .0357], [640, .0255], [660, .0177], [680, .0112], [700, .0071], [740, .0031], [780, .0014]]
  for (let w = 380; w <= 780; w += 10) {
    const u = w / 1000, i = Math.max(1, O.findIndex(q => q[0] >= w)), [a, b] = [O[i - 1], O[i]]
    const sun = (1 - .18 * Math.exp(-(((w - 392) / 14) ** 2)) - .08 * Math.exp(-(((w - 430) / 12) ** 2))) / (u ** 5 * (Math.exp(14.388 / (u * 5.772)) - 1))
    // How the eye sees one wavelength (Wyman, Sloan and Shirley's fit of the CIE 1931 curves), then to linear sRGB
    const X = 1.056 * lobe(w, 599.8, 37.9, 31) + .362 * lobe(w, 442, 16, 26.7) - .065 * lobe(w, 501.1, 20.4, 26.2), Y = .821 * lobe(w, 568.8, 46.9, 40.5) + .286 * lobe(w, 530.9, 16.3, 31.1), Z = 1.217 * lobe(w, 437, 11.8, 36) + .681 * lobe(w, 459, 26, 13.8)
    L.push({ air: .008569 * u ** -4 * (1 + .0113 * u ** -2 + .00013 * u ** -4), ozone: a[1] + (b[1] - a[1]) * (w - a[0]) / (b[0] - a[0]), haze: (u / .55) ** -1.3,
      r: sun * (3.2406 * X - 1.5372 * Y - .4986 * Z), g: sun * (-.9689 * X + 1.8758 * Y + .0415 * Z), b: sun * (.0557 * X - .204 * Y + 1.057 * Z) })
  }
}

/** The scattered light of the sky has the same fault. How much of the tables' red is really there, by the sine of the sun's height: the single scattering of a clear sky summed over the spectrum,
    against the same sum with the three wavelengths of the tables, mean of twelve directions, 1 at 35 degrees. It hardly depends on where one looks. */
const RED: [number, number][] = [[0, .622], [.017, .657], [.035, .691], [.061, .74], [.087, .784], [.122, .831], [.156, .868], [.208, .907], [.259, .934], [.342, .963], [.469, .988], [.574, 1]]
export function skyRed(y: number): number { const i = RED.findIndex(q => q[0] >= y); if (i < 0) return 1; if (!i) return RED[0][1]; const [a, b] = [RED[i - 1], RED[i]]; return a[1] + (b[1] - a[1]) * (y - a[0]) / (b[0] - a[0]) }

/** Air and ozone along the ray, 1 = straight up from sea level. y in metres; the ray may dip below the level of a high eye. */
function path(mu: number, y: number): [number, number] {
  const r = R + Math.max(y, 0) / 1000, end = -r * mu + Math.sqrt(Math.max(0, r * r * (mu * mu - 1) + (R + 60) ** 2)); let a = 0, o = 0, s0 = 0
  for (let i = 1; i <= STEPS; i++) {                                       // short steps where the air is thick
    const s1 = end * (i / STEPS) ** 2, s = (s0 + s1) / 2, h = Math.max(Math.sqrt(r * r + s * s + 2 * r * s * mu) - R, 0); a += Math.exp(-h / H_AIR) * (s1 - s0); o += Math.max(0, 1 - Math.abs(h - H_OZONE) / W_OZONE) * (s1 - s0); s0 = s1
  }
  return [a / H_AIR, o / W_OZONE]
}

/** Colour and strength of sunlight after that path. `haze`: optical depth of the haze along it at 550 nm; its small grains take blue first. Same unit for every call; Atmosphere.load() fits it to the tables. */
export function sunlight(mu: number, y: number, haze: number, o = new THREE.Color()): THREE.Color {
  const [a, z] = path(mu, y); let r = 0, g = 0, b = 0
  for (const q of L) { const t = Math.exp(-q.air * a - q.ozone * z - q.haze * haze); r += q.r * t; g += q.g * t; b += q.b * t }
  return o.setRGB(Math.max(r, 0), Math.max(g, 0), Math.max(b, 0))
}
