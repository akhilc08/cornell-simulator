// The camera curve of the guided flights: the one definition of how `keys` become motion. No dependencies.
// The interface copies this into web/src/ui; geo/places/check.mjs flies the same curve when it looks for collisions.
//
// shot = { seconds, hour: [a, b], ease?: 'both' | 'in' | 'out' | 'none', keys: [{ t, p: [e, n, z], l: [e, n, z], fov }] }
// ease: 'both' starts and ends at rest (default), 'in' only starts at rest, 'out' only ends at rest, 'none' is moving at both ends.
// Between keys: a cubic Hermite curve. The tangent at a key is the slope between its neighbours, held back where the values
// turn around or level off, so the camera never swings past a key.

const h = (x0, x1, m0, m1, dt, s) => { const a = s * s, b = a * s; return (2 * b - 3 * a + 1) * x0 + (b - 2 * a + s) * dt * m0 + (3 * a - 2 * b) * x1 + (b - a) * dt * m1 }

function slopes(ts, xs, startsAtRest, endsAtRest) {
  const n = xs.length, d = [], m = new Array(n).fill(0)
  for (let i = 0; i < n - 1; i++) d.push((xs[i + 1] - xs[i]) / (ts[i + 1] - ts[i]))
  if (n < 2) return m
  for (let i = 1; i < n - 1; i++) {
    const a = ts[i] - ts[i - 1], b = ts[i + 1] - ts[i]
    m[i] = d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] * b + d[i] * a) / (a + b)
    const lim = 3 * Math.min(Math.abs(d[i - 1]), Math.abs(d[i])); if (Math.abs(m[i]) > lim) m[i] = Math.sign(m[i]) * lim
  }
  m[0] = startsAtRest ? 0 : d[0]; m[n - 1] = endsAtRest ? 0 : d[n - 2]
  return m
}

/** Prepare a shot once, then call the result with t in seconds: { p, l, fov, hour }. */
export function track(shot) {
  const K = shot.keys, ts = K.map(k => k.t), e = shot.ease ?? 'both', a = e === 'both' || e === 'in', b = e === 'both' || e === 'out'
  const chan = [0, 1, 2].map(i => K.map(k => k.p[i])).concat([0, 1, 2].map(i => K.map(k => k.l[i])), [K.map(k => k.fov)])
  const ms = chan.map(xs => slopes(ts, xs, a, b)), [h0, h1] = Array.isArray(shot.hour) ? shot.hour : [shot.hour, shot.hour]
  return t => {
    const x = Math.min(ts[ts.length - 1], Math.max(ts[0], t)); let i = 0
    while (i < ts.length - 2 && x > ts[i + 1]) i++
    const v = chan.map((xs, c) => { if (xs.length < 2) return xs[0]; const dt = ts[i + 1] - ts[i]; return h(xs[i], xs[i + 1], ms[c][i], ms[c][i + 1], dt, (x - ts[i]) / dt) })
    return { p: [v[0], v[1], v[2]], l: [v[3], v[4], v[5]], fov: v[6], hour: h0 + (h1 - h0) * Math.min(1, Math.max(0, t / shot.seconds)) }
  }
}
export const sample = (shot, t) => track(shot)(t)
