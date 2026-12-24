// The campus frame (geo/frame.py) in TypeScript: transverse Mercator on GRS80, centred on McGraw Tower.
// Snyder's series. Good to a millimetre within 60 km; web/src/ui/geo.test.mjs checks it against pyproj.
export const LAT0 = 42.44757626, LON0 = -76.48505048
const A = 6378137, F = 1 / 298.257222101, E2 = F * (2 - F), EP2 = E2 / (1 - E2), D2R = Math.PI / 180
const arc = (p: number) => A * ((1 - E2 / 4 - 3 * E2 ** 2 / 64 - 5 * E2 ** 3 / 256) * p - (3 * E2 / 8 + 3 * E2 ** 2 / 32 + 45 * E2 ** 3 / 1024) * Math.sin(2 * p)
  + (15 * E2 ** 2 / 256 + 45 * E2 ** 3 / 1024) * Math.sin(4 * p) - (35 * E2 ** 3 / 3072) * Math.sin(6 * p))
const M0 = arc(LAT0 * D2R)

export function toCampus(lat: number, lng: number): [number, number] {
  const p = lat * D2R, s = Math.sin(p), c = Math.cos(p), t = Math.tan(p) ** 2, k = EP2 * c * c, a = (lng - LON0) * D2R * c, n = A / Math.sqrt(1 - E2 * s * s)
  const e = n * (a + (1 - t + k) * a ** 3 / 6 + (5 - 18 * t + t * t + 72 * k - 58 * EP2) * a ** 5 / 120)
  const y = arc(p) - M0 + n * Math.tan(p) * (a * a / 2 + (5 - t + 9 * k + 4 * k * k) * a ** 4 / 24 + (61 - 58 * t + t * t + 600 * k - 330 * EP2) * a ** 6 / 720)
  return [e, y]
}

export function toLatLng(e: number, n: number): { lat: number; lng: number } {
  const mu = (M0 + n) / (A * (1 - E2 / 4 - 3 * E2 ** 2 / 64 - 5 * E2 ** 3 / 256)), q = (1 - Math.sqrt(1 - E2)) / (1 + Math.sqrt(1 - E2))
  const p = mu + (3 * q / 2 - 27 * q ** 3 / 32) * Math.sin(2 * mu) + (21 * q * q / 16 - 55 * q ** 4 / 32) * Math.sin(4 * mu) + (151 * q ** 3 / 96) * Math.sin(6 * mu) + (1097 * q ** 4 / 512) * Math.sin(8 * mu)
  const s = Math.sin(p), c = Math.cos(p), t = Math.tan(p) ** 2, k = EP2 * c * c, v = A / Math.sqrt(1 - E2 * s * s), r = A * (1 - E2) / (1 - E2 * s * s) ** 1.5, d = e / v
  const lat = p - (v * Math.tan(p) / r) * (d * d / 2 - (5 + 3 * t + 10 * k - 4 * k * k - 9 * EP2) * d ** 4 / 24 + (61 + 90 * t + 298 * k + 45 * t * t - 252 * EP2 - 3 * k * k) * d ** 6 / 720)
  const lng = (d - (1 + 2 * t + k) * d ** 3 / 6 + (5 - 2 * k + 28 * t - 3 * k * k + 8 * EP2 + 24 * t * t) * d ** 5 / 120) / c
  return { lat: lat / D2R, lng: LON0 + lng / D2R }
}

/** Google's documented Maps URL for a panorama. No key. fov there is horizontal and runs 10 to 100. */
export function streetViewUrl(e: number, n: number, heading: number, pitch: number, hfov: number): string {
  const { lat, lng } = toLatLng(e, n), clamp = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v))
  const h = ((heading % 360) + 360) % 360
  return `https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=${lat.toFixed(7)}%2C${lng.toFixed(7)}&heading=${h.toFixed(1)}&pitch=${clamp(pitch, -90, 90).toFixed(1)}&fov=${clamp(hfov, 10, 100).toFixed(0)}`
}

const POINTS = ['north', 'north-east', 'east', 'south-east', 'south', 'south-west', 'west', 'north-west']
export const compass = (h: number) => POINTS[Math.round((((h % 360) + 360) % 360) / 45) % 8]
