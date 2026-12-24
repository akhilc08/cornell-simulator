// Runs inside the page: own clock, a rider and a walker that follow a line with the game's own physics, and a film camera that the game's controls do not notice.
window.__film = (() => {
  if (window.__pump) clearInterval(window.__pump)
  const fa = __fa, E = fa.engine, C = E.controls, cam = fa.ctx.camera, V3 = cam.position.constructor, F = 1 / 60, D = Math.PI / 180
  let now = Math.max(1e6, performance.now() + 1e5); const realNow = performance.now.bind(performance); performance.now = () => now
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v)), wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), lerp = (a, b, t) => a + (b - a) * t, sm = t => { t = clamp(t, 0, 1); return t * t * t * (t * (t * 6 - 15) + 10) }
  const tick = () => new Promise(r => { const c = new MessageChannel(); c.port1.onmessage = () => { c.port1.close(); r() }; c.port2.postMessage(0) }), rest = ms => new Promise(r => setTimeout(r, ms))
  C.input.enabled = false
  // full quality, and nothing may lower it
  const q = E.quality; q.adaptive = false; q.rung = 0; const FULL = window.__scale ?? 1; q.aa.setScale(FULL)
  const setScale = s => { q.aa.setScale(s); E.resize() }
  // the film camera
  let saved = null, place = null, pilot = null; const S = { t: 0, x: 0, y: 0, z: 0, yaw: 0, v: 0, dt: 0 }
  const W = () => window.__life.crowd.hero.W, orig = C.update.bind(C)
  const put = (p, l, fov, roll = 0) => { cam.position.set(p[0], p[2], -p[1]); const dx = l[0] - p[0], dn = l[1] - p[1], dz = l[2] - p[2]; cam.rotation.set(Math.atan2(dz, Math.hypot(dx, dn)), -Math.atan2(dx, dn), roll, 'YXZ'); if (cam.fov !== fov) { cam.fov = fov; cam.updateProjectionMatrix() } cam.updateMatrixWorld() }
  C.update = dt => {
    if (saved) { cam.position.copy(saved.p); cam.quaternion.copy(saved.q); if (cam.fov !== saved.f) { cam.fov = saved.f; cam.updateProjectionMatrix() } cam.updateMatrixWorld() }
    pilot?.(dt); orig(dt); saved = { p: cam.position.clone(), q: cam.quaternion.clone(), f: cam.fov }
    const w = W(), R = C.walk.ride; S.t += dt; S.dt = dt; S.x = w.x; S.z = w.z; S.e = w.x; S.n = -w.z; S.y = w.y; S.yaw = R.on ? R.yaw : C.rig.yaw; S.v = R.on ? R.v : C.walk.body.speed
    if (place) { const c = place(S); put(c.p, c.l, c.fov, c.roll); w.on = true; w.fade = 1; w.away = Math.hypot(cam.position.x - w.x, cam.position.y - w.y - 1.2, cam.position.z - w.z); w.look = Math.PI - (S.yaw + (S.glance ?? 0)); w.up = 0 }
  }
  // Trees come close one after the other, half a megabyte a frame. For a film they all come before the picture that needs them.
  const drain = async (most = 200) => { const Q = window.__quad, t0 = realNow(); if (!Q) return 0; for (;;) { while (Q.jobs.length) { const j = Q.jobs.shift(); while (j.run.length) j.run.shift()(); j.done() } await tick(); if (!Q.busy && !Q.jobs.length) { const f = Q.frame; Q.dirty = true; Q.update(); Q.frame = f; Q.look.frame.value = f % 64; if (!Q.busy) break } else await rest(1); if (realNow() - t0 > most) break } return realNow() - t0 }
  // Other people, as the game's own line would bring them: ten times a second, 13 bytes each (net/wire.ts)
  let folk = null, sent = -1e9, known = new Set(); const people = () => {
    if (now - sent < 99 || !window.__wire?.onmessage) return; sent = now; const L = folk ? folk(S.t) : [], ids = new Set(L.map(p => p.id)), gone = [...known].filter(i => !ids.has(i)); known = ids
    if (gone.length) { const b = new DataView(new ArrayBuffer(1 + gone.length * 2)); b.setUint8(0, 3); gone.forEach((g, i) => b.setUint16(1 + i * 2, g, true)); __wire.onmessage({ data: b.buffer }) } if (!L.length) return
    const b = new DataView(new ArrayBuffer(1 + L.length * 15)), put24 = (o, v) => { b.setInt16(o, v >> 8, true); b.setUint8(o + 2, v & 255) }; b.setUint8(0, 2); L.forEach((p, i) => { const o = 1 + i * 15, y = p.y ?? floor(p.e, p.n, 400); b.setUint16(o, p.id, true); b.setUint16(o + 2, Math.round(now) & 65535, true); put24(o + 4, Math.round(p.e * 100)); put24(o + 7, Math.round(-p.n * 100)); b.setUint16(o + 10, Math.round(y * 100), true); b.setUint8(o + 12, Math.round((Math.PI - p.head * D) / (2 * Math.PI) * 256) & 255); b.setInt8(o + 13, Math.round((p.v ?? 0) * 7)); b.setUint8(o + 14, (p.ride ? 2 : 0) | (p.wave ? 8 : 0)) }); __wire.onmessage({ data: b.buffer }) }
  const step = (draw, dt = F) => { now += dt * 1000; E.probe.fresh = -1e9; people(); if (draw) E.frame(dt); else { E.clock.update(dt); C.update(dt) } }
  const floor = (e, n, y = 1e3) => E.space.floor(e, -n, y)
  // a smooth line through points, sampled every 10 cm
  const line = P => { const o = [], N = P.length; for (let i = 0; i < N - 1; i++) { const a = P[Math.max(0, i - 1)], b = P[i], c = P[i + 1], d = P[Math.min(N - 1, i + 2)], L = Math.hypot(c[0] - b[0], c[1] - b[1]), n = Math.max(2, Math.ceil(L / .1)); const t1 = Math.sqrt(Math.hypot(b[0] - a[0], b[1] - a[1])) || 1e-3, t2 = Math.sqrt(L), t3 = Math.sqrt(Math.hypot(d[0] - c[0], d[1] - c[1])) || 1e-3
      const m = k => [i ? t2 * ((b[k] - a[k]) / t1 - (c[k] - a[k]) / (t1 + t2) + (c[k] - b[k]) / t2) : c[k] - b[k], i < N - 2 ? t2 * ((c[k] - b[k]) / t2 - (d[k] - b[k]) / (t2 + t3) + (d[k] - c[k]) / t3) : c[k] - b[k]]
      const [mx0, mx1] = m(0), [my0, my1] = m(1); for (let j = 0; j < n; j++) { const u = j / n, u2 = u * u, u3 = u2 * u, h = [2 * u3 - 3 * u2 + 1, u3 - 2 * u2 + u, -2 * u3 + 3 * u2, u3 - u2]; o.push([h[0] * b[0] + h[1] * mx0 + h[2] * c[0] + h[3] * mx1, h[0] * b[1] + h[1] * my0 + h[2] * c[1] + h[3] * my1]) } } o.push(P[N - 1]); let s = 0; for (let i = 0; i < o.length; i++) { if (i) s += Math.hypot(o[i][0] - o[i - 1][0], o[i][1] - o[i - 1][1]); o[i][2] = s } return o }
  const near = (L, e, n, from = 0, span = 400) => { let b = 1e9, k = from; for (let i = from; i < Math.min(L.length, from + span); i++) { const d = (L[i][0] - e) ** 2 + (L[i][1] - n) ** 2; if (d < b) { b = d; k = i } } return k }
  const val = (v, t) => typeof v === 'number' ? v : (() => { for (let i = 1; i < v.length; i++) if (t < v[i][0]) { const a = v[i - 1], b = v[i]; return lerp(a[1], b[1], clamp((t - a[0]) / (b[0] - a[0]), 0, 1)) } return v[v.length - 1][1] })()
  let ax = { x: 0, z: 0, y: 0, turn: 0, run: false, any: false }; C.input.axes = () => ax
  /** Rides or walks along a line. v: metres a second, or [[t, v], ...] with t from the first kept frame. */
  const follow = (s, L) => { let k = 0; return dt => {
    const t = S.t - s.pre, v = val(s.v ?? 6, t), R = C.walk.ride, b = C.walk.body, e = b.x, n = -b.z; k = near(L, e, n, k); for (const j of s.jump ?? []) if (t < j && t + dt >= j) C.jump()
    if (R.on) { const ld = Math.max(1.5, R.v * .42); let i = k; while (i < L.length - 1 && L[i][2] - L[k][2] < ld) i++; const a = wrap(Math.atan2(L[i][0] - e, L[i][1] - n) - R.yaw), kap = 2 * Math.sin(a) / ld, sp = Math.abs(R.v), r = clamp((sp - 4) / 7, 0, 1), most = Math.min(38 * D, Math.atan(1.02 * lerp(4.6, 6.4, r * r * (3 - 2 * r)) / Math.max(sp * sp, .3)))
      const er = v - R.v, hold = (.55 + .02 * R.v * R.v) / 7.6; ax = { x: clamp(Math.atan(1.02 * kap) / most, -1, 1), z: er > -.25 ? clamp(hold + er * .9, 0, 1) : er < -1.2 ? -clamp(-er * .25, 0, 1) : 0, y: 0, turn: 0, run: v > 10, any: true } }
    else { const ld = 1.4; let i = k; while (i < L.length - 1 && L[i][2] - L[k][2] < ld) i++; const end = L[L.length - 1][2] - L[k][2] < .25, a = wrap(Math.atan2(L[i][0] - e, L[i][1] - n) - C.rig.yaw); C.rig.yaw += a * (1 - Math.exp(-dt / .18)); const go = v > .05 && !end; ax = { x: 0, z: go ? 1 : 0, y: 0, turn: 0, run: v > 3, any: go }; }
  } }
  // While something is still coming: the world's own housekeeping without a picture, time enough for its dissolves to finish.
  const idle = async n => { const t0 = realNow(); for (let k = 0; k < n && E.busy() && realNow() - t0 < 25000; k++) { why(); for (const [, m] of E.modules) if (m.state === 'ready') m.mod?.update?.(fa.ctx, 1 / 60); await drain(500); await rest(2); if (k % 20 === 19) E.frame(1e-5) } }
  const whys = {}; const why = () => { for (const [k, m] of E.modules) if (m.state === 'loading' || m.mod?.pending?.() > 0) whys[k] = (whys[k] ?? 0) + 1; if (E.assets.pending) whys.assets = (whys.assets ?? 0) + 1; if (E.sky.busy()) whys.sky = (whys.sky ?? 0) + 1 }
  const calm = async (n = 90, most = 60000) => { const t0 = realNow(); let c = 0; step(true, 1 / 60); await idle(3000); while (realNow() - t0 < most && c < 6) { step(true, 1 / 60); await drain(2000); if (E.busy()) { why(); c = 0; await rest(4) } else c++ } for (let i = 0; i < n; i++) { step(true, 1 / 60); if (i % 3 === 0) await tick() } return Math.round(realNow() - t0) }
  let last = ''; const climate = async s => { const key = [s.season, s.weather, s.snow, s.hour].join(); E.setSeason(s.season ?? 'autumn'); E.setWeather(s.weather ?? 'fair'); if (s.snow !== undefined) E.setSnow(s.snow); E.setHour(s.hour ?? 14); const ch = key !== last; last = key; return ch }
  /** Puts the figure at the start of the line. */
  const begin = (s, L) => {
    const p = L[0], g = L[Math.min(12, L.length - 1)], yaw = Math.atan2(g[0] - p[0], g[1] - p[1]); saved = null; pilot = null; place = null; ax = { x: 0, z: 0, y: 0, turn: 0, run: false, any: false }
    if (C.walk.ride.on) C.walk.scooter(); C.setThird(true); cam.position.set(p[0], floor(p[0], p[1], s.y0 ?? 1e3) + 1.68, -p[1]); cam.rotation.set(0, -yaw, 0, 'YXZ'); cam.fov = 55; cam.updateProjectionMatrix(); cam.updateMatrixWorld(); C.adopt(); C.setThird(true); C.follow
    const v = val(s.v ?? 0, -s.pre); if (s.ride) { C.walk.scooter(); C.walk.ride.v = v; C.walk.ride.yaw = yaw } else { C.walk.body.vx = Math.sin(yaw) * v; C.walk.body.vz = -Math.cos(yaw) * v }
    S.t = 0; pilot = follow(s, L)
  }
  // Nobody in the way: whoever stands or walks on the line that will be ridden is somewhere else today.
  const clear = (s, L) => { const w = s.clear ?? 1.7, K = window.__life.crowd, end = L[0][2] + 12 * (s.dur + s.pre); let n = 0; const hit = (x, z) => { for (let i = 0; i < L.length && L[i][2] < end; i += 6) if (Math.hypot(L[i][0] - x, -L[i][1] - z) < w) return true; return false }; const X = s.empty, inX = a => X && a.x > X[0] && a.x < X[1] && -a.z > X[2] && -a.z < X[3]; for (const a of K.agents) if (!a.gone && (inX(a) || hit(a.x, a.z) || (a.lead && a.lead.gone))) { a.gone = true; a.fade = -.01; n++ } return n }
  const save = (path, qual = .97) => new Promise((ok, no) => E.renderer.domElement.toBlob(b => fetch(path, { method: 'PUT', body: b }).then(ok, no), 'image/jpeg', qual))
  const marks = []; const mark = s => marks.push((s.marks ?? []).map(([e, n]) => { const v = new V3(e, floor(e, n) + 1.5, -n).project(cam), z = new V3(e, 246, -n).applyMatrix4(cam.matrixWorldInverse).z; return z < 0 ? +(v.x / 2 + .5).toFixed(5) : -9 }))
  const todo = []; const later = (s, fn) => todo.push([S.t + s, fn])
  const snap = p => window.__snap(p)
  const info = []; const note = s => { const w = W(), h = window.__life.crowd.hero, R = C.walk.ride; info.push([+(S.t - s.pre).toFixed(4), +S.e.toFixed(3), +S.n.toFixed(3), +S.y.toFixed(3), +S.v.toFixed(3), +(S.yaw / D).toFixed(2), +(cam.position.x).toFixed(3), +(-cam.position.z).toFixed(3), +(cam.position.y).toFixed(3), +(cam.rotation.y / -D).toFixed(2), +(cam.rotation.x / D).toFixed(2), R.on ? +R.push.toFixed(2) : 0, w.air ? 1 : 0, h.a.feet[0].a ? 1 : 0, h.a.feet[1].a ? 1 : 0, +E.clock.hour.toFixed(3), fa.ctx.surfaceAt(S.x, S.z)]) }
  /** One shot. o: { dir, every (keep every nth frame), from, to (seconds) } */
  const shoot = async (s, o = {}) => {
    const t0 = realNow(), laps = {}; let tl = t0; const lap = k => { const n = realNow(); laps[k] = Math.round((n - tl) / 100) / 10; tl = n }; s = { pre: 1.5, dur: 4, ...s }; if (s.portrait && cam.aspect < 1) Object.assign(s, s.portrait); __seed(s.seed ?? 7); let L = line(s.path); if (s.hit) { const i = near(L, s.hit[0], s.hit[1], 0, 1e9), vv = typeof s.v === 'number' ? s.v : val(s.v, 0), s0 = Math.max(0, L[i][2] - vv * (s.hit[2] + s.pre)); L = L.filter(p => p[2] >= s0) } const N = Math.round((s.pre + s.dur) / F), every = o.every ?? 1; const mk = () => { window.__c = null; return s.cam(API, s, L) }; const film = c => S2 => { S2.k = S2.t - s.pre; const r = c(S2, S2.k); if (cam.aspect < 1) r.fov = Math.min(82, r.fov * (s.tall ?? 1.35)); return r }      // upright: a wider lens, and the figure nearer the middle (up)
    await climate(s); s.setup?.(API); const F2 = s.folk?.(API, s, L); folk = F2 ? T => F2(T - s.pre) : null
    // Rehearsal: the whole shot with a picture now and then, until everything on the way is loaded in its finest form.
    begin(s, L); place = s.cam ? film(mk()) : null; step(false, 1e-3); await calm(s.settle ?? 60); lap('calm1')
    begin(s, L); place = s.cam ? film(mk()) : null; const evs = (s.at ?? []).map(a => [...a]); for (let i = 0; i < N; i++) { const d = i % (o.rough ? 20 : 10) === 0; step(d); if (d) { await tick(); await drain(3000); await idle(150) } }
    lap('rehearse'); __seed((s.seed ?? 7) + 1); await climate(s); begin(s, L); place = s.cam ? film(mk()) : null; step(false, 1e-3); { const p2 = pilot; pilot = null; ax = { x: 0, z: 0, y: 0, turn: 0, run: false, any: false }; const v = C.walk.ride.v; /* stands and waits for light and air to settle */ if (C.walk.ride.on) C.walk.ride.v = 0; await calm(s.wait ?? 100); } begin(s, L); place = s.cam ? film(mk()) : null; laps.cleared = clear(s, L); for (const e of evs) e.done = false
    lap('calm2'); info.length = 0; marks.length = 0; let n = 0, slow = 0; const pend = []
    for (let i = 0; i < N; i++) {
      const t = (i + 1) * F - s.pre; for (const e of evs) if (!e.done && t >= e[0]) { e.done = true; e[1](API) }
      for (let q = todo.length; q--;) if (S.t >= todo[q][0]) todo.splice(q, 1)[0][1]()
      const sub = o.sub ?? 1; for (let k = 1; k < sub; k++) step(true, F / sub); step(true, F / sub); if (i % 4 === 0) await tick();      // finer steps than pictures: the smoothing over time then follows thin trunks that rush past if (await drain(400) > 150) slow++; let w = 0; while (E.assets.pending && w++ < 20) await rest(4)
      if (t < -1e-6) continue; note(s); mark(s); if ((n % every) === 0 && (s.keep?.[0] ?? 0) <= t && t <= (s.keep?.[1] ?? 1e9)) await (s.ui ? snap : save)(`/${o.dir}/${String(n / every | 0).padStart(5, '0')}.jpg`, o.q); n++
    }
    await fetch(`/${o.dir}/track.json`, { method: 'PUT', body: JSON.stringify({ id: s.id, dur: s.dur, season: s.season ?? 'autumn', weather: s.weather ?? 'fair', ride: !!s.ride, hour: s.hour, rows: info, marks }) }); pilot = null; s.after?.(API)
    lap('film'); return { id: s.id, laps, why: whys, n, slow, sec: Math.round((realNow() - t0) / 100) / 10, tri: E.renderer.info.render.triangles, end: [S.e, S.n, S.v].map(v => +v.toFixed(1)) }
  }
  // ---- cameras. All in campus metres [east, north, elevation]. spring(): follows a number with weight.
  const spring = (tau, x) => { let v = 0; return (to, dt) => { if (x === undefined || !dt) { x ??= to; return x } const w = 2 / tau, n = 4, h = dt / n; for (let i = 0; i < n; i++) { v += (w * w * (to - x) - 2 * w * v) * h; x += v * h } return x } }
  const spring3 = (tau) => { const a = [spring(tau), spring(tau), spring(tau)]; return (p, dt) => p.map((v, i) => a[i](v, dt)) }
  const key = (K, t) => { if (t <= K[0][0]) return K[0][1]; for (let i = 1; i < K.length; i++) if (t < K[i][0]) { const a = K[i - 1], b = K[i], u = sm((t - a[0]) / (b[0] - a[0])); return Array.isArray(a[1]) ? a[1].map((v, j) => lerp(v, b[1][j], u)) : lerp(a[1], b[1], u) } return K[K.length - 1][1] }
  // Hands on the bar: the fist is turned so that the bar runs through it, and the wrist goes where that puts it. P: pose, C: clip set, inv: world to person, k: 1 / size.
  const qr = (q, v) => { const [x, y, z, w] = q, t = [2 * (y * v[2] - z * v[1]), 2 * (z * v[0] - x * v[2]), 2 * (x * v[1] - y * v[0])]; return [v[0] + w * t[0] + y * t[2] - z * t[1], v[1] + w * t[1] + z * t[0] - x * t[2], v[2] + w * t[2] + x * t[1] - y * t[0]] }, nrm = v => { const l = Math.hypot(...v) || 1; return v.map(a => a / l) }, dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], crs = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], sub = (a, b) => a.map((v, i) => v - b[i])
  const G = window.__gripset = { down: .45, ahead: .012, under: .027, curl: [.45, .75, .5], up: 0, elbow: [.7, -.5, -.6] }
  window.__grip = (H, P, C, inv, k, s, arm, fore, hand, reach, v, GRIP) => {
    const pt = i => [P.p[i * 3], P.p[i * 3 + 1], P.p[i * 3 + 2]], S = s > 0 ? 'L' : 'R'; if (!G[S]) G[S] = [1, 2, 3, 4].map(n => [0, 1, 2].map(j => P.set.bones.indexOf('f' + S + n + j)))
    const at = e => { v.set(e * GRIP.x, GRIP.y + G.up, GRIP.z).applyMatrix4(H.sc.hand).applyMatrix4(inv).multiplyScalar(k); return [v.x, v.y, v.z] }, g = at(s), g2 = at(-s), d = P.d, n = hand * 4, B = G[S], w = pt(hand), mean = L => L.map(pt).reduce((a, b) => a.map((x, i) => x + b[i] / L.length), [0, 0, 0])
    const A = nrm(sub(pt(B[0][0]), pt(B[3][0]))), kn = mean(B.map(b => b[0])), F0 = sub(kn, w), Fo = nrm(sub(F0, A.map(a => a * dot(A, F0)))), N = crs(A, Fo), c0 = F0.map((q, i) => q + Fo[i] * G.ahead - s * N[i] * G.under)      // where the bar lies in the hand: under the first finger bones, seen from the wrist
    for (const b of B) for (let j = 0; j < 3; j++) { const m = (j ? b[j - 1] : hand) * 4, ax = qr([-d[m], -d[m + 1], -d[m + 2], d[m + 3]], A.map(a => -s * a)), h = G.curl[j] / 2, r = [ax[0] * Math.sin(h), ax[1] * Math.sin(h), ax[2] * Math.sin(h), Math.cos(h)], o = b[j] * 4, Q = P.q, [x, y, z, ww] = [Q[o], Q[o + 1], Q[o + 2], Q[o + 3]]; Q[o] = r[3] * x + r[0] * ww + r[1] * z - r[2] * y; Q[o + 1] = r[3] * y - r[0] * z + r[1] * ww + r[2] * x; Q[o + 2] = r[3] * z + r[0] * y - r[1] * x + r[2] * ww; Q[o + 3] = r[3] * ww - r[0] * x - r[1] * y - r[2] * z }
    const At = nrm(sub(g2, g)), f0 = [0, -G.down, 1], Ft = nrm(sub(f0, At.map(a => a * dot(At, f0)))), Nt = crs(At, Ft), R = [0, 1, 2].map(i => [0, 1, 2].map(j => At[i] * A[j] + Ft[i] * Fo[j] + Nt[i] * N[j])), ap = q => [0, 1, 2].map(i => dot(R[i], q)), c = ap(c0), t = sub(g, c)
    const old = [d[n], d[n + 1], d[n + 2], d[n + 3]]; reach(P, arm, fore, hand, t[0], t[1], t[2], s * G.elbow[0], G.elbow[1], G.elbow[2])
    const M = R, tr = M[0][0] + M[1][1] + M[2][2]; let q; if (tr > 0) { const z = Math.sqrt(tr + 1) * 2; q = [(M[2][1] - M[1][2]) / z, (M[0][2] - M[2][0]) / z, (M[1][0] - M[0][1]) / z, z / 4] } else { const i = M[0][0] > M[1][1] && M[0][0] > M[2][2] ? 0 : M[1][1] > M[2][2] ? 1 : 2, j = (i + 1) % 3, l = (i + 2) % 3, z = Math.sqrt(1 + M[i][i] - M[j][j] - M[l][l]) * 2; q = [0, 0, 0, (M[l][j] - M[j][l]) / z]; q[i] = z / 4; q[j] = (M[j][i] + M[i][j]) / z; q[l] = (M[l][i] + M[i][l]) / z }
    const [ax, ay, az, aw] = q, [x, y, z, ww] = old; d[n] = aw * x + ax * ww + ay * z - az * y; d[n + 1] = aw * y - ax * z + ay * ww + az * x; d[n + 2] = aw * z + ax * y - ay * x + az * ww; d[n + 3] = aw * ww - ax * x - ay * y - az * z; G.miss = Math.hypot(...sub(t, pt(hand)))
  }
  const API = { near, S, E, cam, clamp, wrap, lerp, sm, spring, spring3, key, floor, D, val, C, fa, W, line,
    /** Behind (back > 0) or ahead of him, to the side (right > 0), up: all numbers or keys over time. Follows late, as something with weight. */
    chase: o => (A, s) => { const yaw = spring(o.lag ?? .5), P = spring3(o.soft ?? .16), L = spring3(o.eye ?? .12); let y0 = null, acc = 0; return (S, t) => { const g = v => typeof v === 'number' ? v : key(v, t); if (y0 === null) y0 = S.yaw; else y0 += wrap(S.yaw - y0); const y = yaw(y0, S.dt) + g(o.swing ?? 0) * D, b = g(o.back), r = g(o.right ?? 0), h = P([S.e, S.n, S.y], S.dt), ld = g(o.lead ?? 0) * (cam.aspect < 1 ? .45 : 1), lr = g(o.lookRight ?? 0)
      const e = h[0] - Math.sin(y) * b + Math.cos(y) * r, n = h[1] - Math.cos(y) * b - Math.sin(y) * r; let z = h[2] + g(o.up); const f = floor(e, n, h[2] + 2.2) + (o.low ?? .22); if (z < f) z = f; const k = L([S.e + Math.sin(S.yaw) * ld, S.n + Math.cos(S.yaw) * ld, S.y + g(o.look ?? 1.15)], S.dt); return { p: [e, n, z], l: [k[0] + Math.cos(y) * lr, k[1] - Math.sin(y) * lr, k[2]], fov: g(o.fov ?? 45) } } },
    /** Stands still or slides between places, and pans after him. */
    tripod: o => (A, s) => { const L = spring3(o.eye ?? .22); return (S, t) => { const g = v => typeof v === 'number' ? v : key(v, t), p = [...(typeof o.at[0] === 'number' ? o.at : key(o.at, t))]; if (o.ground !== false) p[2] += floor(p[0], p[1]); const ld = g(o.lead ?? .8) * (cam.aspect < 1 ? .45 : 1), k = L([S.e + Math.sin(S.yaw) * ld, S.n + Math.cos(S.yaw) * ld, S.y + g(o.look ?? 1.1)], S.dt); return { p, l: k, fov: g(o.fov ?? 40) } } },
    /** Free: place and target over time. */
    move: o => () => (S, t) => { const p = [...key(o.p, t)], l = [...key(o.l, t)]; if (o.ground) { p[2] += floor(p[0], p[1]) } return { p, l, fov: typeof o.fov === 'number' ? o.fov : key(o.fov, t) } } }
  /** A picture of any view, for looking: { e, n, up or z, le, ln, lz, fov } */
  const look = async (o, file) => { place = () => ({ p: [o.e, o.n, o.z ?? floor(o.e, o.n) + (o.up ?? 1.7)], l: [o.le, o.ln, o.lz], fov: o.fov ?? 50 }); step(true); await calm(o.settle ?? 40); await save('/' + file) }
  return { later, G: window.__gripset, drain, API, shoot, look, step, calm, climate, begin, line, near, save, setScale, S, floor, info, realNow, set place(f) { place = f }, set pilot(f) { pilot = f }, uiStep: null }
})()
