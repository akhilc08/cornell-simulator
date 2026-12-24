// Simulated visitors in the real app, no drawing. Runs on the forge, called by tools/playtest.
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { createRequire } from 'node:module'
const j = JSON.parse(process.argv[2]), dir = process.argv[3], here = path.dirname(new URL(import.meta.url).pathname)
const { default: pp } = await import('file://' + createRequire(path.join(here, '../web/package.json')).resolve('puppeteer-core'))
const act = fs.readFileSync(path.join(os.homedir(), '.cache/far-above-chrome/DevToolsActivePort'), 'utf8').trim().split('\n')
const b = await pp.connect({ browserWSEndpoint: `ws://127.0.0.1:${act[0]}${act[1]}`, protocolTimeout: 900000, defaultViewport: null }); let own = null, code = 0; const log = []

/** Ways from OpenStreetMap that a person walks, in campus metres. */
function ways() {
  const LAT0 = 42.44757626, LON0 = -76.48505048, o = JSON.parse(fs.readFileSync(path.join(here, '../data/raw/osm_core.json'), 'utf8')), A = 6378137, E2 = 0.00669438002290, R = Math.PI / 180
  const s = Math.sin(LAT0 * R), N = A / Math.sqrt(1 - E2 * s * s), M = (A * (1 - E2)) / (1 - E2 * s * s) ** 1.5, out = []
  for (const w of o.elements ?? o) {
    const t = w.tags ?? {}; if (w.type !== 'way' || !w.geometry || !/^(footway|steps|path|pedestrian|living_street)$/.test(t.highway ?? '')) continue
    if (t.indoor === 'yes' || t.tunnel || t.level || t.covered === 'yes' || t.area === 'yes') continue; if (j.steps && t.highway !== 'steps') continue; if (j['only-ways'] && !j['only-ways'].split(',').includes(String(w.id))) continue
    const p = w.geometry.filter(Boolean).map(g => { const dl = (g.lon - LON0) * R, dp = (g.lat - LAT0) * R, c = Math.cos(LAT0 * R); return [N * c * dl - N * s * dl * dp * 1.0, M * dp + (N * s * c * dl * dl) / 2] })
    const box = j.area ?? [-1450, -1450, 1950, 1450]; if (p.length < 2 || !p.every(q => q[0] > box[0] && q[1] > box[1] && q[0] < box[2] && q[1] < box[3])) continue
    out.push({ id: w.id, kind: t.highway, bridge: !!t.bridge, name: t.name ?? '', p })
  }
  return out
}

/** In the page: walk along polylines. */
function walkWays(list) {
  const eng = __fa.engine, B = eng.controls.walk.body, sp = eng.space, F = 1 / 60, trouble = [], trails = [], hist = new Array(13).fill(0); let metres = 0, steps = 0, jolts = 0, falls = 0, worst = 0; B.onStep = () => {}
  const note = (x, z, kind, id, more) => trouble.push([+x.toFixed(2), +(-z).toFixed(2), kind, id, more ?? ''])
  const why = (x, z, y, dx, dz) => { const g = eng.ground.sample(x, z, y + 0.47), a = sp.floor(x + dx * 0.5, z + dz * 0.5, y + 0.47) - y, near = [...eng.colliders.near(x, z, 0.6)].filter(i => { const c = eng.colliders.list[i]; return c.y1 > y + 0.42 && c.y0 < y + 1.78 && sp.depth(i, x, z) < 0.5 }).map(i => { const c = eng.colliders.list[i]; return `solid ${(c.x1 - c.x0).toFixed(1)}x${(c.z1 - c.z0).toFixed(1)} top +${(c.y1 - y).toFixed(1)}` }); return near.length ? near.slice(0, 2).join('; ') : `ground ahead ${a.toFixed(2)}, ${g.surface}` }
  for (const w of list) {
    const q = w.p.map(([e, n]) => [e, -n]), st = sp.stand(q[0][0], q[0][1], 6); if (!st) { note(q[0][0], q[0][1], 'nowhere to stand', w.id); continue }
    B.place(st.x, st.y, st.z); let k = 1, best = Infinity, since = 0, ev = 0, stuck = false; const tr = []
    for (let n = 0; n < 60 * 400 && k < q.length; n++) {
      let dx = q[k][0] - B.x, dz = q[k][1] - B.z; const d = Math.hypot(dx, dz), ax = q[k][0] - q[k - 1][0], az = q[k][1] - q[k - 1][1], past = dx * ax + dz * az < 0
      if (d < 0.9 || (past && d < 2.2)) { k++; best = Infinity; since = 0; continue }
      if (d < best - 0.25) { best = d; since = 0 } else since += F
      const x0 = B.x, z0 = B.z, e0 = B.eye, y0 = B.y, air = !B.grounded; B.step(F, dx / d, dz / d, false); steps++; metres += Math.hypot(B.x - x0, B.z - z0)
      const v = (B.eye - e0) / F, acc = Math.abs(v - ev) / F; ev = v; if (B.grounded && !air) hist[Math.min(12, Math.floor(acc / 2.5))]++; if (acc > 25 && B.grounded && !air) { jolts++; if (jolts < 60) note(B.x, B.z, 'jolt', w.id, acc.toFixed(0) + ' m/s2') } worst = Math.max(worst, B.grounded ? acc : 0)
      if (!air && !B.grounded) { falls++; note(B.x, B.z, 'fall', w.id, 'from ' + y0.toFixed(1)) }
      if (Math.hypot(B.x - x0, B.z - z0) > 0.35) note(B.x, B.z, 'jump', w.id, Math.hypot(B.x - x0, B.z - z0).toFixed(2))
      if (!(B.x === B.x && B.eye === B.eye)) { note(q[k][0], q[k][1], 'NaN', w.id); break }
      if (n % 20 === 0) tr.push(+B.x.toFixed(1), +(-B.z).toFixed(1))
      if (since > 2.6) { note(B.x, B.z, w.kind === 'steps' ? 'stuck on stairs' : 'stuck', w.id, why(B.x, B.z, B.y, dx / d, dz / d)); stuck = true; const to = sp.stand(q[k][0], q[k][1], 4); if (!to) { k++; best = Infinity; since = 0; continue } B.place(to.x, to.y, to.z); k++; best = Infinity; since = 0; ev = 0 }
    }
    trails.push([w.id, stuck ? 1 : 0, w.kind === 'steps' ? 1 : 0, tr])
  }
  return { trouble, trails, sum: { ways: list.length, metres: Math.round(metres), steps, jolts, falls, worstEyeAcceleration: +worst.toFixed(1), hist } }
}

/** In the page: every measured staircase, up and down, walking and running. */
async function stairs() {
  const eng = __fa.engine, B = eng.controls.walk.body, sp = eng.space, F = 1 / 60, trouble = [], trails = [], J = await (await fetch('/gen/ground/built.json')).json(), list = J.stairs ?? []; let ok = 0, worst = 0, dip = 0, top = 0, all = [], steps = 0
  B.onStep = () => {}
  for (const [id, s] of list.entries()) for (const [up, run] of [[1, false], [0, false], [1, true], [0, true]]) {
    const L = Math.hypot(s[2] - s[0], s[3] - s[1]), ux = (s[2] - s[0]) / L, uy = (s[3] - s[1]) / L, m = (s[4] + s[5]) / 2, at = q => [s[0] + ux * q - uy * m, -(s[1] + uy * q + ux * m)], [a, b] = up ? [at(-2.2), at(L + 2)] : [at(L + 2), at(-2.2)]
    const y0 = up ? s[6] : s[7], st = sp.stand(a[0], a[1], 1.2, y0 + 1.2); if (!st || Math.abs(st.y - y0) > 0.9) { if (!run) trouble.push([+a[0].toFixed(1), +(-a[1]).toFixed(1), 'no room at the end', id, `${up ? 'foot' : 'head'} wants ${y0.toFixed(1)}, ground ${sp.floor(a[0], a[1], y0 + 1.2).toFixed(1)}`]); continue }
    B.place(st.x, st.y, st.z); let t = 0, ev = 0, best = 1e9, since = 0, done = false, lag = 0; const v = [], tr = []
    while (t < 25) {
      const dx = b[0] - B.x, dz = b[1] - B.z, d = Math.hypot(dx, dz); if (d < 0.7) { done = true; break } if (d < best - 0.1) { best = d; since = 0 } else since += F; if (since > 1.6) break
      const e0 = B.eye; B.step(F, dx / d, dz / d, run); t += F; steps++; const w = (B.eye - e0) / F; if (t > 0.1) { const acc = Math.abs(w - ev) / F; worst = Math.max(worst, acc); all.push(acc); if (acc > 30) trouble.push([+B.x.toFixed(2), +(-B.z).toFixed(2), 'jolt', id, `${acc.toFixed(0)} m/s2, ${up ? 'up' : 'down'}${run ? ' running' : ''} t ${t.toFixed(2)} eye ${(B.eye - B.y).toFixed(2)} feet ${B.y.toFixed(2)} ${B.grounded ? '' : 'in the air'}`]) } ev = w; lag = Math.max(lag, Math.abs(B.eye - B.y - 1.68)); if (Math.round(t * 60) % 10 === 0) tr.push(+B.x.toFixed(2), +(-B.z).toFixed(2))
    }
    dip = Math.max(dip, lag); if (done) ok++; else trouble.push([+B.x.toFixed(2), +(-B.z).toFixed(2), 'stuck on stairs', id, `${up ? 'up' : 'down'}${run ? ' running' : ''}, ${s[8]} steps, at ${(B.y - s[6]).toFixed(2)} of ${(s[7] - s[6]).toFixed(2)} m; ` + [...eng.colliders.near(B.x, B.z, 0.6)].filter(i => { const c = eng.colliders.list[i]; return c.y1 > B.y + 0.42 && c.y0 < B.y + 1.78 && sp.depth(i, B.x, B.z) < 0.5 }).map(i => { const c = eng.colliders.list[i]; return `solid ${(c.x1 - c.x0).toFixed(1)}x${(c.z1 - c.z0).toFixed(1)} top +${(c.y1 - B.y).toFixed(1)}` }).slice(0, 2).join('; ')])
    trails.push([id, done ? 0 : 1, 1, tr])
  }
  all.sort((p, q) => p - q); return { trouble, trails, sum: { staircases: list.length, runs: trails.length, passed: ok, eyeAccelerationMedian: +all[all.length >> 1].toFixed(2), p99: +all[Math.floor(all.length * 0.99)].toFixed(1), worst: +worst.toFixed(1), eyeOffLevelMost: +dip.toFixed(2) } }
}

/** In the page: along points you give, e,n;e,n;... Prints what happens every half second. */
function route(o) {
  const eng = __fa.engine, B = eng.controls.walk.body, sp = eng.space, F = 1 / 60, P = o.to.split(';').map(q => q.split(':').map(Number)), trail = [], trouble = [], say = []; const st = sp.stand(P[0][0], -P[0][1], 4, P[0][2] ?? Infinity); if (!st) return { trouble: [[P[0][0], P[0][1], 'nowhere to stand', 0, '']], trails: [], sum: {} }
  B.place(st.x, st.y, st.z); let k = 1, t = 0, best = 1e9, since = 0, m = 0, ev = 0, worst = 0; B.onStep = () => {}
  while (k < P.length && t < 900) {
    const dx = P[k][0] - B.x, dz = -P[k][1] - B.z, d = Math.hypot(dx, dz); if (d < 0.6) { k++; best = 1e9; since = 0; continue } if (d < best - 0.1) { best = d; since = 0 } else since += F; if (since > 2) { trouble.push([+B.x.toFixed(2), +(-B.z).toFixed(2), 'stuck', k, `y ${B.y.toFixed(2)}; ` + [...eng.colliders.near(B.x, B.z, 0.6)].filter(i => { const c = eng.colliders.list[i]; return c.y1 > B.y + 0.42 && c.y0 < B.y + 1.78 && sp.depth(i, B.x, B.z) < 0.5 }).map(i => { const c = eng.colliders.list[i]; return `solid ${(c.x1 - c.x0).toFixed(1)}x${(c.z1 - c.z0).toFixed(1)} from ${(c.y0 - B.y).toFixed(1)} to +${(c.y1 - B.y).toFixed(1)}` }).join('; ') + ` ground ahead ${[0.3, 0.6, 1].map(q => (sp.floor(B.x + dx / d * q, B.z + dz / d * q, B.y + 0.47) - B.y).toFixed(2))}`]); const q = sp.stand(P[k][0], -P[k][1], 3, B.y + 6); if (!q) break; B.place(q.x, q.y, q.z); k++; best = 1e9; since = 0; ev = 0; continue }
    const x0 = B.x, z0 = B.z, e0 = B.eye; B.step(F, dx / d, dz / d, !!o.run); t += F; m += Math.hypot(B.x - x0, B.z - z0); const w = (B.eye - e0) / F; worst = Math.max(worst, Math.abs(w - ev) / F); ev = w
    if (Math.round(t * 60) % 6 === 0) trail.push(+B.x.toFixed(2), +(-B.z).toFixed(2)); if (Math.round(t * 60) % 60 === 0) say.push(`${t.toFixed(0)}s (${B.x.toFixed(1)}, ${(-B.z).toFixed(1)}) feet ${B.y.toFixed(2)} eye +${(B.eye - B.y).toFixed(2)} ${B.surface}`)
  }
  return { trouble, trails: [[0, trouble.length ? 1 : 0, 0, trail]], say, sum: { metres: Math.round(m), seconds: Math.round(t), worstEyeAcceleration: +worst.toFixed(1), reached: k + ' of ' + P.length } }
}

/** In the page: people who wander about. */
function roam(o) {
  const eng = __fa.engine, B = eng.controls.walk.body, sp = eng.space, F = 1 / 60, trouble = [], trails = []; let s = o.seed ?? 7, metres = 0, inside = 0, falls = 0, jolts = 0, worst = 0, still = 0, all = 0, wet = 0; B.onStep = () => {}
  const R = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296 }, box = o.area ?? [-450, -700, 900, 1000]
  const note = (kind, more) => { if (trouble.filter(t => t[2] === kind).length < 80) trouble.push([+B.x.toFixed(2), +(-B.z).toFixed(2), kind, 0, more ?? '']) }
  for (let i = 0; i < (o.n ?? 300); i++) {
    const st = sp.stand(box[0] + R() * (box[2] - box[0]), -(box[1] + R() * (box[3] - box[1])), 40); if (!st) continue
    B.place(st.x, st.y, st.z); let yaw = R() * 6.283, turn = 0, run = false, go = 1, ev = 0; const tr = []
    for (let n = 0; n < 60 * (o.secs ?? 60); n++) {
      if (n % 45 === 0) { turn = R() < 0.35 ? (R() - 0.5) * 3.2 : 0; run = R() < 0.4; go = R() < 0.88 ? 1 : R() < 0.5 ? -1 : 0 }
      yaw += turn * F; const x0 = B.x, z0 = B.z, e0 = B.eye, air = !B.grounded; B.step(F, Math.sin(yaw) * go, -Math.cos(yaw) * go, run); const m = Math.hypot(B.x - x0, B.z - z0); metres += m; all += go ? 1 : 0; still += go && m < 0.002 ? 1 : 0
      const v = (B.eye - e0) / F, acc = Math.abs(v - ev) / F; ev = v; if (B.grounded && !air) { worst = Math.max(worst, acc); if (acc > 45) { jolts++; note('jolt', acc.toFixed(0)) } }
      if (!air && !B.grounded) { falls++; note('fall', (B.y - sp.floor(B.x, B.z, B.y)).toFixed(1)) } if (m > 0.35) note('jump', m.toFixed(2)); if (B.x !== B.x || B.eye !== B.eye) { note('NaN'); break }
      if (n % 10 === 0) for (const id of eng.colliders.near(B.x, B.z, 0.1)) { const c = eng.colliders.list[id]; if (c.y1 > B.y + 0.5 && c.y0 < B.y + 1.6 && sp.depth(id, B.x, B.z) < -0.05) { inside++; note('inside a solid', sp.depth(id, B.x, B.z).toFixed(2)); break } }
      if (B.surface === 'water') wet++
      if (n % 20 === 0) tr.push(+B.x.toFixed(1), +(-B.z).toFixed(1))
    }
    trails.push([i, 0, 0, tr])
  }
  return { trouble, trails, sum: { people: trails.length, metres: Math.round(metres), blockedShare: +(still / all).toFixed(3), insideSolids: inside, inWater: wet, falls, jolts, worstEyeAcceleration: +worst.toFixed(1) } }
}

/** In the page: random hands in the air. */
function air(o) {
  const eng = __fa.engine, C = eng.controls, sp = eng.space, trouble = [], trails = []; const dumps = []; let lastA = 0, s = o.seed ?? 11, n = 0, metres = 0, low = 1e9, jolts = 0, worst = 0, top = 0; const R = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296 }, I = (a, b) => Math.round(a + R() * (b - a)), F = 1 / 60
  // Without a picture the surface comes from the ray caster.
  eng.surface = (x, y) => { const w = eng.renderer.domElement.clientWidth, h = eng.renderer.domElement.clientHeight, d = C.fly.dir(x, y); return sp.ray(C.rig, d) }
  const gest = () => { const k = R(); return `at:${(0.15 + R() * 0.7).toFixed(2)}:${(0.2 + R() * 0.7).toFixed(2)},` + (k < 0.22 ? `mouse:${I(-400, 400)}:${I(-250, 250)}${R() < 0.5 ? ':flick' : ''}` : k < 0.4 ? `right:${I(-300, 300)}:${I(-200, 200)}${R() < 0.4 ? ':flick' : ''}` : k < 0.62 ? `scroll:${I(-900, 700)}` : k < 0.7 ? `swipe:${I(-400, 400)}` : k < 0.78 ? `pinch:${I(-70, 70)}` : k < 0.95 ? `${R() < 0.3 ? 'Shift+' : ''}${'WASDQE'[I(0, 5)]}${(0.4 + R() * 1.8).toFixed(1)}` : `ArrowLeft${(R() * 1.2).toFixed(1)}`) }
  for (let i = 0; i < (o.n ?? 60); i++) {
    const x = -500 + R() * 1400, z = -(-600 + R() * 1500), y = Math.max(sp.crest(x, z), sp.roof(x, z, 2)) + 4 + R() ** 2 * 200; C.place({ x, y, z, yaw: R() * 6.283, pitch: -R() * 0.9, fov: 50 }); C.setMode('fly', 0)
    const script = Array.from({ length: 14 }, gest).join(','); __play.load(script); let more = true, p = null, v = null, k = 0; const tr = []
    const ring = []; let dump = 0
    while (more && k++ < 60 * 90) {
      more = __play.step(false); { const q = C.rig, f = C.fly; ring.push([k, +q.x.toFixed(2), +q.y.toFixed(2), +q.z.toFixed(2), +(q.yaw * 57.3).toFixed(1), +(q.pitch * 57.3).toFixed(1), +(q.y - sp.floor(q.x, q.z, q.y + 0.3)).toFixed(1), f.act, +f.zq.toFixed(3), +f.sq.toFixed(3), +f.rise.toFixed(2), +f.v.x.toFixed(0), +f.v.z.toFixed(0), +f.kv.x.toFixed(0), +f.kv.z.toFixed(0), f.pivot ? +Math.hypot(f.pivot.x - q.x, f.pivot.z - q.z).toFixed(0) : -1, f.za ? +Math.hypot(f.za.x - q.x, f.za.y - q.y, f.za.z - q.z).toFixed(1) : -1]); if (ring.length > 7) ring.shift(); if (dump && !--dump) dumps.push({ session: i, a: lastA, ring: ring.map(q => [...q]) }) } const r = C.rig; n++; const g = sp.floor(r.x, r.z, r.y + 0.3); low = Math.min(low, r.y - g)
      if (!(r.x === r.x && r.y === r.y && r.yaw === r.yaw)) { trouble.push([0, 0, 'NaN', i, script]); break }
      if (r.y - g < 1.0 && C.mode === 'fly') trouble.push([+r.x.toFixed(1), +(-r.z).toFixed(1), 'under ground', i, (r.y - g).toFixed(2)])
      for (const id of eng.colliders.near(r.x, r.z, 0.1)) { const c = eng.colliders.list[id]; if (r.y < c.y1 && r.y > c.y0 && sp.depth(id, r.x, r.z) < -0.05 && (c.x1 - c.x0) * (c.z1 - c.z0) > 2) { trouble.push([+r.x.toFixed(1), +(-r.z).toFixed(1), 'inside a building', i, '']); break } }
      if (p) { const u = [(r.x - p[0]) / F, (r.y - p[1]) / F, (r.z - p[2]) / F], h = Math.max(r.y - g, 1.7); metres += Math.hypot(...u) * F; top = Math.max(top, Math.hypot(...u) / h); if (v) { const a = Math.hypot(u[0] - v[0], u[1] - v[1], u[2] - v[2]) / h; worst = Math.max(worst, a); if (a > 2) { if (!dump && a > 4 && dumps.length < 40) { dump = 3; lastA = +a.toFixed(1) } jolts++; if (jolts < 200) trouble.push([+r.x.toFixed(1), +(-r.z).toFixed(1), 'jolt', i, `${a.toFixed(1)} heights/s at ${(k / 60).toFixed(1)} s, h ${h.toFixed(1)}, ${C.fly.act}, ${C.mode}`]) } } v = u }
      p = [r.x, r.y, r.z]; if (k % 10 === 0) tr.push(+r.x.toFixed(1), +(-r.z).toFixed(1)); if (C.mode !== 'fly') { C.setMode('fly', 0); p = v = null }
    }
    trails.push([i, 0, 0, tr, script])
  }
  return { dumps, trouble, trails, sum: { sessions: trails.length, seconds: Math.round(n / 60), kilometres: +(metres / 1000).toFixed(1), lowest: +low.toFixed(2), jolts, worstJolt: +worst.toFixed(2), fastest: +top.toFixed(1) + ' heights/s' } }
}

/** In the page: flights from place to place, landings and lift-offs, a third of them interrupted halfway. */
async function flights(o) {
  const eng = __fa.engine, C = eng.controls, sp = eng.space, trouble = [], trails = [], F = 1 / 60; let s = o.seed ?? 5; const R = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296 }
  eng.surface = (x, y) => sp.ray(C.rig, C.fly.dir(x, y)); const spot = air => { const x = -420 + R() * 1250, z = -(-560 + R() * 1450); if (air) return { x, z, y: Math.max(sp.crest(x, z), sp.roof(x, z, 3)) + 8 + R() * 110, yaw: R() * 6.283, pitch: -0.05 - R() * 0.8, fov: 40 + R() * 20 }; const q = sp.stand(x, z, 90); return { x: q.x, z: q.z, y: q.y + 1.68, yaw: R() * 6.283, pitch: 0, fov: 62 } }
  let n = 0, low = 0, through = 0, worst = 0, turn = 0, cut = 0, cutWorst = 0, longest = 0, fastest = 0, seconds = 0
  for (let i = 0; i < (o.n ?? 200); i++) {
    const kind = R() < 0.7 ? 'travel' : R() < 0.5 ? 'land' : 'lift', a = spot(kind === 'land' ? true : kind === 'lift' ? false : R() < 0.5), b = spot(R() < 0.5); C.place(a); C.update(F); if (kind === 'land' && C.mode === 'walk') continue
    if (kind === 'travel') void C.travel(b); else C.setMode(kind === 'land' ? 'walk' : 'fly'); const stop = R() < 0.33 ? 0.2 + R() * 2.5 : 1e9; let t = 0, p = null, v = null, yaw = null, w = null, was = C.mode, after = 0, under = 0, m = 0; const tr = []
    while (t < 14 && (C.flying || after < 0.8)) {
      if (t > stop && C.flying && kind !== 'land') { C.stop(); cut++; after = 1e-6 } C.update(F); t += F; seconds += F; if (!C.flying) after += F
      const r = C.rig, near = Math.min(Math.hypot(r.x - a.x, r.z - a.z), kind === 'travel' ? Math.hypot(r.x - b.x, r.z - b.z) : 1e9), end = kind === 'land' && t > 0.6 ? 0 : near
      if (C.flying && end > 16) { const c = Math.max(sp.crest(r.x, r.z)); if (r.y < c - 0.5) under++ }
      if (p) { const u = [(r.x - p[0]) / F, (r.y - p[1]) / F, (r.z - p[2]) / F], sv = Math.hypot(...u); m += sv * F; fastest = Math.max(fastest, sv); if (v) { const acc = Math.hypot(u[0] - v[0], u[1] - v[1], u[2] - v[2]) / F, h = Math.max(2, r.y - sp.floor(r.x, r.z, r.y + 0.3)), rel = acc / h; if (after > 0 && after < 0.1 && stop < 1e8) cutWorst = Math.max(cutWorst, acc); worst = Math.max(worst, rel); if (rel > 45) trouble.push([+r.x.toFixed(1), +(-r.z).toFixed(1), 'jolt', i, `${acc.toFixed(0)} m/s2 at ${t.toFixed(2)} s, ${kind}${after ? ' after' : ''}, h ${h.toFixed(1)}`]) } v = u }
      if (yaw !== null) { let d = r.yaw - yaw; d = Math.atan2(Math.sin(d), Math.cos(d)) / F; turn = Math.max(turn, Math.abs(d) * 57.3); if (w !== null && Math.abs(d - w) * 57.3 > 25) trouble.push([+r.x.toFixed(1), +(-r.z).toFixed(1), 'turn jolt', i, `${(Math.abs(d - w) * 57.3).toFixed(0)} deg/s at ${t.toFixed(2)} s, ${kind}`]); w = d } yaw = r.yaw
      p = [r.x, r.y, r.z]; if (Math.round(t * 60) % 6 === 0) tr.push(+r.x.toFixed(1), +(-r.z).toFixed(1))
      if (!(r.x === r.x && r.y === r.y && r.yaw === r.yaw)) { trouble.push([0, 0, 'NaN', i, kind]); break }
    }
    if (under > 3) { low++; trouble.push([+a.x.toFixed(1), +(-a.z).toFixed(1), 'through roofs or crowns', i, `${(under / 60).toFixed(2)} s of ${t.toFixed(1)}, ${kind}`]) } longest = Math.max(longest, t); n++; trails.push([i, under > 3 ? 1 : 0, 0, tr]); await 0
  }
  return { trouble, trails, sum: { flights: n, meanSeconds: +(seconds / n).toFixed(2), longest: +longest.toFixed(1), throughThings: low, interrupted: cut, handoverAcceleration: +cutWorst.toFixed(0), worstPerHeight: +worst.toFixed(1), fastestTurn: +turn.toFixed(0) + ' deg/s', fastest: +fastest.toFixed(0) + ' m/s' } }
}

try {
  own = await b.createBrowserContext(); const p = await own.newPage(); await p.setViewport({ width: 1280, height: 800, deviceScaleFactor: 0.5 }); p.on('pageerror', e => log.push(String(e).slice(0, 300))); p.on('console', m => { if (m.type() === 'error') log.push(m.text().slice(0, 300)) })
  const q = new URLSearchParams({ ui: '0', shot: '1', drive: '1', view: 'arts-quad-south' }); for (const k of ['only', 'skip', 'season']) if (j[k]) q.set(k, j[k])
  await p.goto(`${process.env.FA_APP ?? 'http://127.0.0.1:5173/'}?${q}`, { waitUntil: 'domcontentloaded' }); await p.waitForFunction('window.__fa', { timeout: 60000 }); await p.evaluate(() => __fa.ready); await p.evaluate(fs.readFileSync(path.join(here, 'play.js'), 'utf8'))
  await p.evaluate(async () => { for (let i = 0; i < 200 && !__fa.engine.space.top; i++) await new Promise(r => setTimeout(r, 25)) })
  const info = await p.evaluate(() => ({ solids: __fa.engine.colliders.list.length, modules: __fa.stats().modules })); console.log(`${info.solids} solids;`, Object.entries(info.modules).map(([k, v]) => `${k} ${v}`).join(', ').slice(0, 600))
  let out; const t0 = Date.now()
  if (j.what === 'walk') {
    const w = ways(), parts = []; for (let i = 0; i < w.length; i += 120) parts.push(await p.evaluate(walkWays, w.slice(i, i + 120)))
    out = { trouble: parts.flatMap(q => q.trouble), trails: parts.flatMap(q => q.trails), sum: parts.reduce((a, q) => { for (const k in q.sum) a[k] = k === 'hist' ? q.sum.hist.map((n, i) => n + (a.hist?.[i] ?? 0)) : k.startsWith('worst') ? Math.max(a[k] ?? 0, q.sum[k]) : (a[k] ?? 0) + q.sum[k]; return a }, {}) }
  } else if (j.what === 'roam') out = await p.evaluate(roam, j); else if (j.what === 'flights') out = await p.evaluate(flights, j); else if (j.what === 'stairs') out = await p.evaluate(stairs); else if (j.what === 'gestures') { const { default: g } = await import('./playtest-gestures.mjs'); console.log((await p.evaluate(g)).join('\n')); throw 0 } else if (j.what === 'js') { console.log(await p.evaluate(fs.readFileSync(0, 'utf8'))); throw 0 } else if (j.what === 'route') { out = await p.evaluate(route, j); console.log((out.say ?? []).join('\n')) } else out = await p.evaluate(air, j)
  out.solids = await p.evaluate(() => __fa.engine.colliders.list.filter(c => (c.x1 - c.x0) * (c.z1 - c.z0) > 0.05).map(c => c.poly.flatMap(q => [+q[0].toFixed(1), +(-q[1]).toFixed(1)])))
  if (out.sum.hist) { const n = out.sum.hist.reduce((a, b) => a + b, 0), c = i => (100 * out.sum.hist.slice(i).reduce((a, b) => a + b, 0) / n).toFixed(3); console.log(`eye acceleration above 5 m/s2 in ${c(2)}% of steps, 10: ${c(4)}%, 15: ${c(6)}%, 20: ${c(8)}%, 25: ${c(10)}%`); delete out.sum.hist }
  fs.writeFileSync(path.join(dir, 'playtest.json'), JSON.stringify(out)); console.log(JSON.stringify(out.sum), `in ${((Date.now() - t0) / 1000).toFixed(1)} s`)
} catch (e) { if (e !== 0) log.push('FAILED ' + (e?.stack ?? e)); code = 1 } finally { await own?.close().catch(() => 0); b.disconnect(); if (log.length) console.log([...new Set(log)].slice(0, 8).join('\n')) }
process.exit(code)
