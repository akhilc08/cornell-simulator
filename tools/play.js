// Runs inside the page. Plays a script of keys and gestures on a simulated clock, one fixed step at a time, so that motion can be
// judged and measured whatever the machine is doing. Used by tools/clip --smooth and tools/playtest.
//   W2  Shift+W3  ArrowLeft1  at:.5:.6  mouse:dx:dy[:flick]  right:dx:dy[:flick]  wheel:dy  scroll:n  swipe:n  pinch:n  look:dx:dy  wait:s
//   route:e:n/e:n/...[!] walks there by itself, looking where it goes (! = running)   travel:e:n:z:heading:pitch:fov[:s[:go on after]]
//   go:walk go:fly  hour:h:s  season:name:s  weather:name:s  click  touch:x0:y0:x1:y1:s[:flick]  two:x0:y0:x1:y1/x0:y0:x1:y1:s   (touch in shares of the picture)
window.__play = (() => {
  const fa = window.__fa, eng = fa.engine, cv = eng.renderer.domElement; let now = Math.max(1e6, performance.now() + 1e5)
  performance.now = () => now
  const W = () => cv.clientWidth, H = () => cv.clientHeight, rect = () => cv.getBoundingClientRect()
  const fire = (to, type, C, init) => { const e = new C(type, { bubbles: true, cancelable: true, composed: true, view: window, ...init }); Object.defineProperty(e, 'timeStamp', { value: now }); to.dispatchEvent(e) }
  const ptr = (type, x, y, o = {}) => { const r = rect(); fire(cv, type, PointerEvent, { clientX: r.left + x, clientY: r.top + y, pointerId: o.id ?? 1, pointerType: o.touch ? 'touch' : 'mouse', isPrimary: true, button: type === 'pointermove' ? -1 : o.button ?? 0, buttons: type === 'pointerup' ? 0 : (o.button === 2 ? 2 : 1) }) }
  const key = (code, down) => fire(window, down ? 'keydown' : 'keyup', KeyboardEvent, { code, key: code.replace(/^Key/, '').toLowerCase() })
  const wheel = (x, y, dx, dy, ctrl) => { const r = rect(); fire(cv, 'wheel', WheelEvent, { clientX: r.left + x, clientY: r.top + y, deltaX: dx, deltaY: dy, deltaMode: 0, ctrlKey: !!ctrl }) }
  const MOD = { Shift: 'ShiftLeft' }, F = 1 / 60

  /** Script to a list of { t, f } and a length in seconds. */
  function compile(text) {
    const ev = []; let t = 0.1, c = { x: 0.5, y: 0.5 }; const at = (d, f) => ev.push({ t: t + d, f }), px = () => ({ x: c.x * W(), y: c.y * H() })
    for (const s of text.split(',').map(q => q.trim()).filter(Boolean)) {
      const a = s.split(':'), v = a.slice(1).map(Number), soft = u => (1 - Math.cos(u * Math.PI)) / 2
      if (a[0] === 'at') { c = { x: v[0], y: v[1] }; const q = px(); at(0, () => ptr('pointermove', q.x, q.y)); t += 0.1 }
      else if (a[0] === 'mouse' || a[0] === 'right') {
        const q = px(), o = { button: a[0] === 'right' ? 2 : 0 }, flick = a[3] === 'flick', D = flick ? 0.32 : 0.8, n = Math.round(D / F); at(0, () => { ptr('pointermove', q.x, q.y); ptr('pointerdown', q.x, q.y, o) })
        for (let k = 1; k <= n; k++) { const u = flick ? (k / n) ** 1.3 : soft(k / n); at(k * F, () => ptr('pointermove', q.x + v[0] * u, q.y + v[1] * u, o)) }
        const e = D + (flick ? 0.004 : 0.18); at(e, () => ptr('pointerup', q.x + v[0], q.y + v[1], o)); t += e + (flick ? 1.1 : 0.35)
      } else if (a[0] === 'touch') {
        const [x0, y0, x1, y1, D] = v, flick = a[6] === 'flick', n = Math.max(1, Math.round(D / F)), o = { touch: true, id: 11 }; at(0, () => ptr('pointerdown', x0 * W(), y0 * H(), o))
        for (let k = 1; k <= n; k++) { const u = flick ? k / n : soft(k / n); at(k * F, () => ptr('pointermove', (x0 + (x1 - x0) * u) * W(), (y0 + (y1 - y0) * u) * H(), o)) }
        const e = D + (flick ? 0.004 : 0.15); at(e, () => ptr('pointerup', x1 * W(), y1 * H(), o)); t += e + 0.8
      } else if (a[0] === 'two') {
        const [p, q] = s.slice(4).split('/'), A = p.split(':').map(Number), B = q.split(':').map(Number), D = B[4] ?? 1, n = Math.round(D / F)
        for (const [i, w] of [A, B].entries()) { const o = { touch: true, id: 21 + i }; at(i * 0.02, () => ptr('pointerdown', w[0] * W(), w[1] * H(), o)); for (let k = 1; k <= n; k++) { const u = soft(k / n); at(0.05 + k * F, () => ptr('pointermove', (w[0] + (w[2] - w[0]) * u) * W(), (w[1] + (w[3] - w[1]) * u) * H(), o)) } at(D + 0.12 + i * 0.03, () => ptr('pointerup', w[2] * W(), w[3] * H(), o)) }
        t += D + 0.9
      } else if (a[0] === 'wheel') { const q = px(); at(0, () => wheel(q.x, q.y, 0, v[0])); t += 0.8 }
      else if (['scroll', 'swipe', 'pinch'].includes(a[0])) {
        const q = px(), n = 44, g = k => Math.min(1, (k + 1) / 8) * Math.exp(-Math.max(0, k - 14) / 9); let sum = 0; for (let k = 0; k < n; k++) sum += g(k)
        for (let k = 0; k < n; k++) at(k * F, () => wheel(q.x, q.y, a[0] === 'swipe' ? (v[0] * g(k)) / sum : 0, a[0] === 'swipe' ? 0 : (v[0] * g(k)) / sum, a[0] === 'pinch')); t += n * F + 0.5
      } else if (a[0] === 'look') { const D = v[2] || 0.8, n = Math.round(D / F); let lx = 0, ly = 0; for (let k = 1; k <= n; k++) { const u = soft(k / n); at(k * F, () => { const x = Math.round(v[0] * u), y = Math.round(v[1] * u); eng.controls.input.onAct('look'); eng.controls.input.hands.look(x - lx, y - ly); lx = x; ly = y }) } t += D + 0.1 }
      else if (a[0] === 'wait') t += v[0]
      else if (a[0] === 'route') { const run = s.endsWith('!'), P = s.slice(6).replace('!', '').split('/').map(q => q.split(':').map(Number)); let L = 0; for (let k = 1; k < P.length; k++) L += Math.hypot(P[k][0] - P[k - 1][0], P[k][1] - P[k - 1][1]); at(0, () => { pilot = { P, k: 0, run, w: 0, since: 0, best: 1e9 } }); t += (L / (run ? 6.4 : 2.45)) * 1.12 + 2 }
      else if (a[0] === 'click') { const q = px(); at(0, () => ptr('pointerdown', q.x, q.y)); at(0.06, () => ptr('pointerup', q.x, q.y)); t += 0.4 }
      else if (a[0] === 'travel') { const R = Math.PI / 180, o = { x: v[0], z: -v[1], y: v[2] < 60 ? eng.space.floor(v[0], -v[1]) + v[2] : v[2], yaw: v[3] * R, pitch: v[4] * R, fov: v[5] }; at(0, () => void eng.controls.travel(o, v[6] || undefined)); t += v[7] ?? (v[6] || 6) }   // travel:e:n:z:heading:pitch:fov[:seconds[:go on after]]
      else if (a[0] === 'double') { const q = px(); for (const d of [0, 0.16]) { at(d, () => ptr('pointerdown', q.x, q.y)); at(d + 0.05, () => ptr('pointerup', q.x, q.y)) } t += 0.5 }
      else if (a[0] === 'go') { at(0, () => eng.setMode(a[1])); t += v[1] || 0.3 }
      else if (a[0] === 'hour') { at(0, () => eng.setHour(v[0], v[1] || 0)) } else if (a[0] === 'season') { at(0, () => eng.setSeason(a[1], v[1] || 0)) } else if (a[0] === 'weather') { at(0, () => eng.setWeather(a[1], v[1] || 0)) }
      else { const m = s.match(/^((?:\w+\+)*)([A-Za-z]+?)([\d.]*)$/); if (!m) throw new Error('what is "' + s + '"?'); const ks = m[1].split('+').filter(Boolean).map(k => MOD[k] ?? (k.length === 1 ? 'Key' + k.toUpperCase() : k)).concat(m[2].length === 1 ? 'Key' + m[2].toUpperCase() : m[2]), D = +(m[3] || 0.2); for (const k of ks) { at(0, () => key(k, true)); at(D, () => key(k, false)) } t += D }
    }
    ev.sort((p, q) => p.t - q.t); return { ev, length: t + 0.6 }
  }
  let prog = null, i = 0, T = 0, pilot = null; const track = []
  /** Steers like a person: looks a few metres ahead, turns no faster than a head does, holds the key. */
  function steer(dt) {
    const g = pilot, C = eng.controls, B = C.walk.body; if (!g) return; const p = g.P[g.k]; if (!p) { key('KeyW', false); if (g.run) key('ShiftLeft', false); pilot = null; return }
    const dx = p[0] - B.x, dz = -p[1] - B.z, d = Math.hypot(dx, dz); const o = g.P[g.k - 1], past = o && dx * (p[0] - o[0]) - dz * (p[1] - o[1]) < 0 && d < 3; if (past || d < (g.run ? 2.2 : 0.8)) { g.k++; g.best = 1e9; g.since = 0; return } if (d < g.best - 0.1) { g.best = d; g.since = 0 } else if ((g.since += dt) > 3) { console.error(`route stuck at ${B.x.toFixed(1)}, ${(-B.z).toFixed(1)} on the way to ${p}`); g.k++; g.best = 1e9; g.since = 0 }
    if (!C.input.held('KeyW')) { key('KeyW', true); if (g.run) key('ShiftLeft', true) }
    const n = g.P[g.k + 1], ahead = n && d < 5 ? [dx + (n[0] - p[0]) * (1 - d / 5) * 0.5, dz - (n[1] - p[1]) * (1 - d / 5) * 0.5] : [dx, dz]; let e = Math.atan2(ahead[0], -ahead[1]) - C.rig.yaw; e = Math.atan2(Math.sin(e), Math.cos(e))
    const want = Math.max(-1.9, Math.min(1.9, e * 2.6)); g.w += (want - g.w) * (1 - Math.exp(-dt / 0.18)); C.rig.yaw += g.w * dt; const slope = B.slope ?? 0; C.rig.pitch += (Math.max(-0.32, Math.min(0.1, slope * 0.45)) - C.rig.pitch) * (1 - Math.exp(-dt / 0.7))
  }
  const note = () => { const c = fa.ctx.camera, p = c.position, r = eng.controls.rig, g = fa.ctx.heightAt(p.x, p.z, p.y); track.push([+(T * 1000).toFixed(1), +p.x.toFixed(4), +p.y.toFixed(4), +p.z.toFixed(4), +(p.y - g).toFixed(4), +(F * 1000).toFixed(1), +(r.yaw * 57.29578).toFixed(3), +(r.pitch * 57.29578).toFixed(3), +r.fov.toFixed(3), ['walk', 'fly', 'path'].indexOf(eng.controls.mode)]) }
  return {
    track, load(text) { prog = compile(text); i = 0; T = 0; track.length = 0; return prog.length },
    /** One step of dt seconds. draw: also render. Returns false at the end. */
    step(draw, dt = F) {
      T += dt; now += dt * 1000; eng.probe.fresh = -1e9; while (i < prog.ev.length && prog.ev[i].t <= T) prog.ev[i++].f(); steer(dt)
      if (draw) eng.frame(dt); else { eng.clock.update(dt); eng.controls.update(dt) } note(); return T < prog.length || eng.controls.flying
    },
  }
})()
