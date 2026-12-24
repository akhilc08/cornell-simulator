// Runs inside the page, before the app starts (tools/perf.mjs puts it there). Watches WebGL and the engine from outside: the app itself knows nothing about it.
//   __perf.mem()                    texture, buffer and target memory now, biggest first
//   await __perf.measure({...})     GPU time per pass and per module, CPU time per part, triangles and calls per pass
//
// How the GPU is timed on a card that others use at the same time. Every pass and every run of draws of one module gets a timer query of its own. The card hands out
// slices of a few milliseconds, so a short query is either clean or has somebody else's slice in it. Over many frames the low fifth of each query's times is clean,
// and the frame is the sum of those. What is not drawn in every frame (far shadow maps, sky map) counts by how often it is drawn.
(() => {
  const P = window.__perf = { t0: performance.now(), marks: {} }, G = WebGL2RenderingContext.prototype; Error.stackTraceLimit = 80
  performance.setResourceTimingBufferSize?.(20000)

  // ------------------------------------------------------------------ memory: every texture, buffer and renderbuffer with its size
  const BPP = { 0x8229: 1, 0x822b: 2, 0x8051: 4, 0x8058: 4, 0x8c43: 4, 0x8c41: 4, 0x822d: 2, 0x822f: 4, 0x881b: 8, 0x881a: 8, 0x822e: 4, 0x8230: 8, 0x8814: 16, 0x8815: 16, 0x8c3a: 4, 0x8c3d: 4, 0x8059: 4, 0x81a5: 2, 0x81a6: 4, 0x8cac: 4, 0x88f0: 4, 0x8cad: 8, 0x8232: 1, 0x8234: 2, 0x8236: 4, 0x8d7c: 4, 0x8d70: 16, 0x8d82: 16, 0x823c: 8,
    0x83f0: .5, 0x83f1: .5, 0x8c4c: .5, 0x8c4d: .5, 0x83f2: 1, 0x83f3: 1, 0x8c4e: 1, 0x8c4f: 1, 0x8e8c: 1, 0x8e8d: 1, 0x8e8e: 1, 0x8e8f: 1, 0x8dbb: .5, 0x8dbd: 1, 0x8d64: .5, 0x9274: .5, 0x9275: .5, 0x9278: 1, 0x9279: 1, 0x9270: .5, 0x9272: 1, 0x93b0: 1, 0x93d0: 1 }
  const NAMES = { 0x8058: 'RGBA8', 0x8c43: 'sRGB8A8', 0x881a: 'RGBA16F', 0x8814: 'RGBA32F', 0x822e: 'R32F', 0x8230: 'RG32F', 0x822d: 'R16F', 0x822f: 'RG16F', 0x8c3a: 'R11G11B10F', 0x81a5: 'D16', 0x81a6: 'D24', 0x8cac: 'D32F', 0x88f0: 'D24S8', 0x8e8c: 'BC7', 0x8e8d: 'BC7 sRGB', 0x83f0: 'BC1', 0x83f3: 'BC3', 0x8c4f: 'BC3 sRGB', 0x8c4c: 'BC1 sRGB', 0x8229: 'R8', 0x822b: 'RG8', 0x8dbd: 'BC5' }
  const unsized = (f, t) => { const n = { 0x1908: 4, 0x1907: 3, 0x8227: 2, 0x1903: 1, 0x1909: 1, 0x190a: 2, 0x1902: 1 }[f] ?? 4; return n * (t === 0x1406 ? 4 : t === 0x140b ? 2 : 1) }
  const res = new Map(), bound = { unit: 0, tex: new Map(), buf: new Map(), rb: null }; let up = 0
  const info = o => { let i = res.get(o); if (!i) res.set(o, i = { bytes: 0, kind: '', what: '', at: performance.now() }); return i }
  const patch = (n, f) => { const old = G[n]; if (old) G[n] = function (...a) { f.call(this, a, old); return old.apply(this, a) } }
  const tex = t => bound.tex.get(bound.unit + ':' + (t >= 0x8515 && t <= 0x851a ? 0x8513 : t))
  patch('activeTexture', a => { bound.unit = a[0] }); patch('bindTexture', a => { bound.tex.set(bound.unit + ':' + a[0], a[1]) }); patch('bindBuffer', a => { bound.buf.set(a[0], a[1]) }); patch('bindRenderbuffer', a => { bound.rb = a[1] })
  const setTex = (o, bytes, what) => { if (!o) return; const i = info(o); i.bytes = bytes; i.kind = 'texture'; i.what = what }
  patch('texStorage2D', ([t, l, f, w, h]) => { let b = 0; for (let k = 0; k < l; k++) b += Math.max(1, w >> k) * Math.max(1, h >> k) * (BPP[f] ?? 4); setTex(tex(t), b * (t === 0x8513 ? 6 : 1), `${w}x${h} ${NAMES[f] ?? '0x' + f.toString(16)}`) })
  patch('texStorage3D', ([t, l, f, w, h, d]) => { let b = 0; for (let k = 0; k < l; k++) b += Math.max(1, w >> k) * Math.max(1, h >> k) * (t === 0x806f ? Math.max(1, d >> k) : d) * (BPP[f] ?? 4); setTex(tex(t), b, `${w}x${h}x${d} ${NAMES[f] ?? '0x' + f.toString(16)}`) })
  patch('texImage2D', a => { const [t, l, f] = a, o = tex(t); if (!o || l) return; const w = a.length > 6 ? a[3] : a[5]?.width ?? 1, h = a.length > 6 ? a[4] : a[5]?.height ?? 1, b = w * h * (BPP[f] ?? unsized(f, a.length > 6 ? a[7] : a[4])); setTex(o, b, `${w}x${h}`); info(o).flat = true; up += b })
  patch('compressedTexImage2D', a => { const o = tex(a[0]), i = o && info(o); if (!i) return; const n = a[6]?.byteLength ?? 0; i.bytes = (a[1] ? i.bytes : 0) + n; i.kind = 'texture'; if (!a[1]) i.what = `${a[3]}x${a[4]} ${NAMES[a[2]] ?? ''}`; up += n })
  patch('texSubImage2D', a => { const s = a[a.length > 7 ? 8 : 6]; up += s?.byteLength ?? (s?.width ?? 0) * (s?.height ?? 0) * 4 }); patch('texSubImage3D', a => { up += a[10]?.byteLength ?? a[5] * a[6] * a[7] * 4 })
  patch('compressedTexSubImage2D', a => { up += a[7]?.byteLength ?? 0 }); patch('compressedTexSubImage3D', a => { up += a[9]?.byteLength ?? 0 })
  patch('generateMipmap', ([t]) => { const o = tex(t), i = o && res.get(o); if (i?.flat) { i.flat = false; i.bytes *= 4 / 3 } })
  patch('deleteTexture', ([o]) => res.delete(o)); patch('deleteBuffer', ([o]) => res.delete(o)); patch('deleteRenderbuffer', ([o]) => res.delete(o))
  patch('bufferData', a => { const o = bound.buf.get(a[0]); if (!o) return; const i = info(o), n = typeof a[1] === 'number' ? a[1] : a[1]?.byteLength ?? 0; i.bytes = n; i.kind = 'buffer'; i.what = a[0] === 0x8893 ? 'index' : 'vertex'; up += n })
  patch('bufferSubData', a => { up += a[4] ? a[4] * (a[2].BYTES_PER_ELEMENT ?? 1) : a[2]?.byteLength ?? 0 })
  patch('renderbufferStorage', ([, f, w, h]) => { if (bound.rb) Object.assign(info(bound.rb), { bytes: w * h * (BPP[f] ?? 4), kind: 'target', what: `${w}x${h} ${NAMES[f] ?? ''}` }) })
  patch('renderbufferStorageMultisample', ([, s, f, w, h]) => { if (bound.rb) Object.assign(info(bound.rb), { bytes: w * h * (BPP[f] ?? 4) * Math.max(1, s), kind: 'target', what: `${w}x${h} ${NAMES[f] ?? ''} x${s}` }) })
  P.mem = (top = 14) => {
    const by = {}, list = []; for (const i of res.values()) { by[i.kind || '?'] = (by[i.kind || '?'] ?? 0) + i.bytes; list.push(i) }
    const same = new Map(); for (const i of list) { const k = i.kind === 'buffer' ? 'buffer ' + i.what : `${i.kind} ${i.what}`, q = same.get(k) ?? { k, n: 0, mb: 0 }; q.n++; q.mb += i.bytes / 1e6; same.set(k, q) }
    return { mb: Object.fromEntries(Object.entries(by).map(([k, v]) => [k, +(v / 1e6).toFixed(1)])), total: +(Object.values(by).reduce((a, b) => a + b, 0) / 1e6).toFixed(1), counts: { textures: list.filter(i => i.kind === 'texture').length, buffers: list.filter(i => i.kind === 'buffer').length }, top: [...same.values()].sort((a, b) => b.mb - a.mb).slice(0, top).map(q => `${q.mb.toFixed(1)} MB  ${q.n > 1 ? q.n + ' x ' : ''}${q.k}`) }
  }

  // ------------------------------------------------------------------ shaders: how long the page stands still for them
  const sh = P.shaders = { programs: 0, ms: 0, worst: 0 }
  for (const n of ['compileShader', 'linkProgram', 'getProgramParameter', 'getShaderParameter', 'getProgramInfoLog', 'getActiveUniform', 'getUniformLocation']) { const old = G[n]; G[n] = function (...a) { const t = performance.now(), r = old.apply(this, a), d = performance.now() - t; sh.ms += d; if (d > sh.worst) sh.worst = d; if (n === 'linkProgram') sh.programs++; return r } }

  // ------------------------------------------------------------------ draws
  let pass = 'other', part = '', cnt = null
  const tally = (n, tris) => { if (!cnt) return; const k = pass + '|' + part, c = cnt[k] ??= [0, 0]; c[0] += n; c[1] += tris }
  const T3 = (mode, n) => mode === 4 ? n / 3 : mode === 5 || mode === 6 ? Math.max(0, n - 2) : 0
  patch('drawElements', ([m, n]) => tally(1, T3(m, n))); patch('drawArrays', ([m, , n]) => tally(1, T3(m, n))); patch('drawElementsInstanced', ([m, n, , , i]) => tally(1, T3(m, n) * i)); patch('drawArraysInstanced', ([m, , n, i]) => tally(1, T3(m, n) * i))
  const getExt = G.getExtension; const seenExt = new WeakSet()
  G.getExtension = function (n) {
    const e = getExt.call(this, n); if (e && n === 'WEBGL_multi_draw' && !seenExt.has(e)) { seenExt.add(e); const old = e.multiDrawElementsWEBGL.bind(e); e.multiDrawElementsWEBGL = (m, c, co, t, o, oo, d) => { let s = 0; for (let i = 0; i < d; i++) s += c[co + i]; tally(1, T3(m, s)); if (cnt) cnt.multi = (cnt.multi ?? 0) + d; old(m, c, co, t, o, oo, d) } }
    return e
  }

  const chan = new MessageChannel(), turns = []; chan.port1.onmessage = () => turns.shift()?.(); const turn = () => new Promise(r => { turns.push(r); chan.port2.postMessage(0) })
  // ------------------------------------------------------------------ the engine, as soon as it exists
  let fa, mode = 'off', gl, ext, cur = null, segs = null, inShadow = false; const pool = [], cpu = {}, modOf = new WeakMap(), byName = new Map()
  const close = () => { if (cur) { gl.endQuery(ext.TIME_ELAPSED_EXT); cur = null } }
  const open = k => { close(); const q = pool.pop() ?? gl.createQuery(); gl.beginQuery(ext.TIME_ELAPSED_EXT, q); cur = { k, q }; segs.push(cur) }
  const who = () => { const s = new Error().stack ?? '', m = [...s.matchAll(/\/src\/world\/([\w-]+)\.ts/g)]; return m.length ? m[m.length - 1][1] : '' }
  const moduleOf = o => {
    const k = modOf.get(o); if (k) return k; let r = ''
    for (let p = o; p; p = p.parent) if (p.userData?.__mod) { r = p.userData.__mod; break }
    if (!r && o.name) r = byName.get(o.name.replace(/ level\d$/, '')) ?? ''
    if (!r) { let p = o; while (p.parent && !p.parent.isScene) p = p.parent; r = p.name || o.name || o.material?.name || 'engine'; r = /^(sky|stars|fall)/.test(r) ? 'sky' : r.split(' ')[0] }
    if (o.name) byName.set(o.name, r); modOf.set(o, r); return r
  }
  function attach(v) {
    const e = v.engine, r = e.renderer, S = e.scene, add = S.add; gl = r.getContext(); ext = gl.getExtension('EXT_disjoint_timer_query_webgl2'); P.timer = !!ext; P.marks.engine = performance.now()
    S.add = function (...o) { const m = who(); if (m) for (const x of o) if (x?.userData) x.userData.__mod ??= m; return add.apply(this, o) }
    const render = r.render, rbd = r.renderBufferDirect, srt = r.setRenderTarget
    r.render = function (sc, cam) {
      if (mode === 'off') return render.call(this, sc, cam); const was = pass, wasPart = part
      pass = sc === S ? (cam === e.camera ? 'main' : cam.isOrthographicCamera ? 'ground photo' : 'scene again') : sc === e.shadows.dummy ? 'shadow' : sc.children[0]?.material?.name || 'pass'; part = ''; inShadow = pass === 'shadow'
      if (segs && mode !== 'frame') open(pass + '|'); try { return render.call(this, sc, cam) } finally { if (segs && mode !== 'frame') close(); pass = was; part = wasPart; inShadow = false }
    }
    r.setRenderTarget = function (t, ...a) { const x = srt.call(this, t, ...a); if (inShadow && mode !== 'off') { const l = e.shadows.levels?.find(l => l.target === t); if (l) { pass = 'shadow ' + l.i; part = ''; if (segs && mode !== 'frame') open(pass + '|') } } return x }
    r.renderBufferDirect = function (c, sc, g, m, o, gr) { if (mode === 'off') return rbd.call(this, c, sc, g, m, o, gr); const p = pass === 'main' || inShadow || pass.startsWith('shadow ') ? moduleOf(o) : ''; if (p !== part) { part = p; if (segs && mode === 'modules') open(pass + '|' + p) } return rbd.call(this, c, sc, g, m, o, gr) }
    const blit = gl.blitFramebuffer; gl.blitFramebuffer = function (...a) { if (segs && mode !== 'frame' && cur) { const k = cur.k; open('resolve|'); blit.apply(gl, a); open(k) } else blit.apply(gl, a) }
    const timed = (o, f, k) => { const old = o?.[f]; if (typeof old !== 'function') return; o[f] = function (...a) { const t = performance.now(); try { return old.apply(this, a) } finally { if (cpu.on) cpu.now[k] = (cpu.now[k] ?? 0) + performance.now() - t } } }
    timed(e.sky, 'update', 'sky'); timed(e.light, 'update', 'light'); timed(e.shadows, 'update', 'shadows'); timed(e.pipeline, 'render', 'draw picture'); timed(e.controls, 'update', 'controls'); timed(e.clock, 'update', 'clock')
    const set = e.modules.set; e.modules.set = function (k, m) { if (m && !m.__t) { m.__t = true; let mod = m.mod; Object.defineProperty(m, 'mod', { configurable: true, enumerable: true, get: () => mod, set: x => { mod = x; timed(x, 'update', k) } }); if (mod) timed(mod, 'update', k) } return set.call(this, k, m) }
    v.ready.then(() => { P.marks.ready = performance.now() }, () => {})
  }
  Object.defineProperty(window, '__fa', { configurable: true, get: () => fa, set: v => { fa = v; try { attach(v) } catch (e) { console.error('[perf] cannot attach', e) } } })

  // ------------------------------------------------------------------ the stopper: work that keeps the card busy until the page has handed over the whole frame. Without it a query
  // also counts the time in which the card waits for the page, and everything looks as slow as the page's own drawing code.
  let stop = null
  function stopper(ms) {
    if (!stop) {
      const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o }, p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, '#version 300 es\nvoid main(){ vec2 p = vec2(gl_VertexID == 1 ? 3. : -1., gl_VertexID == 2 ? 3. : -1.); gl_Position = vec4(p, 0., 1.); }')); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, '#version 300 es\nprecision highp float; uniform float s; out vec4 o; void main(){ vec2 a = gl_FragCoord.xy * .01 + s; for (int i = 0; i < 400; i++) a = fract(a.yx * 1.37 + a.x * a.y * .71 + .13); o = vec4(a, 0., 1.); }')); gl.linkProgram(p)
      const t = gl.createTexture(), f = gl.createFramebuffer(), v = gl.createVertexArray(); stop = { p, t, f, v, n: 0, s: gl.getUniformLocation(p, 's'), one: 0 }
      const u = gl.getParameter(gl.TEXTURE_BINDING_2D); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA8, 1024, 1024); gl.bindTexture(gl.TEXTURE_2D, u); const F = gl.getParameter(gl.DRAW_FRAMEBUFFER_BINDING); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, f); gl.framebufferTexture2D(gl.DRAW_FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, F)
    }
    const was = [gl.getParameter(gl.CURRENT_PROGRAM), gl.getParameter(gl.DRAW_FRAMEBUFFER_BINDING), gl.getParameter(gl.VERTEX_ARRAY_BINDING), gl.getParameter(gl.VIEWPORT), ...[gl.BLEND, gl.DEPTH_TEST, gl.SCISSOR_TEST, gl.CULL_FACE, gl.STENCIL_TEST].map(k => gl.isEnabled(k)), gl.getParameter(gl.COLOR_WRITEMASK)]
    gl.useProgram(stop.p); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, stop.f); gl.bindVertexArray(stop.v); gl.viewport(0, 0, 1024, 1024); for (const k of [gl.BLEND, gl.DEPTH_TEST, gl.SCISSOR_TEST, gl.CULL_FACE, gl.STENCIL_TEST]) gl.disable(k); gl.colorMask(true, true, true, true)
    const n = stop.one ? Math.min(400, Math.ceil(ms / stop.one)) : 4; for (let i = 0; i < n; i++) { gl.uniform1f(stop.s, (stop.n++ % 97) * .1); gl.drawArrays(gl.TRIANGLES, 0, 3) }
    gl.useProgram(was[0]); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, was[1]); gl.bindVertexArray(was[2]); gl.viewport(...was[3]); [gl.BLEND, gl.DEPTH_TEST, gl.SCISSOR_TEST, gl.CULL_FACE, gl.STENCIL_TEST].forEach((k, i) => { if (was[4 + i]) gl.enable(k) }); gl.colorMask(...was[9]); return n
  }
  async function gauge() { if (!ext || stop?.one) return; stopper(1); const a = []; for (let i = 0; i < 7; i++) { const q = gl.createQuery(); gl.beginQuery(ext.TIME_ELAPSED_EXT, q); const n = stopper(1); gl.endQuery(ext.TIME_ELAPSED_EXT); gl.flush(); for (let w = 0; w < 4000 && !gl.getQueryParameter(q, gl.QUERY_RESULT_AVAILABLE); w++) await turn(); a.push(gl.getQueryParameter(q, gl.QUERY_RESULT) / 1e6 / n); gl.deleteQuery(q) } stop.one = Math.max(.02, Math.min(...a)); P.stopper = stop.one }

  // ------------------------------------------------------------------ measuring
  const q = (a, f) => { if (!a.length) return 0; const s = [...a].sort((x, y) => x - y), i = f * (s.length - 1), k = Math.floor(i); return s[k] + ((s[Math.min(k + 1, s.length - 1)] - s[k]) * (i - k)) }
  /**
   * n: frames per kind of measurement. walk: metres per second along the view (0 stands still). modules: also split by module.
   * Gives milliseconds; `spread` = how much the middle of the clean half scatters, `load` = median over clean, 1 on an idle card.
   */
  P.measure = async ({ n = 24, walk = 0, turnBy = 0, modules = true, low = .2, dt = 1 / 60, busy = 1.35 } = {}) => {
    await gauge(); let took = 25
    const e = fa.engine, c = e.camera, V = c.position.constructor, times = {}, seen = {}, whole = [], cpus = {}, cpuAll = [], counts = {}, uploads = [], kinds = modules ? ['passes', 'modules', 'frame'] : ['passes', 'frame'], start = c.position.clone(), rot = c.quaternion.clone()
    const fwd = c.getWorldDirection(new V()); fwd.y = 0; fwd.normalize(); let shadowDraws = {}, frames = { passes: 0, modules: 0 }
    for (let i = 0; i < n * kinds.length; i++) {
      const k = kinds[i % kinds.length]
      if (walk) { c.position.addScaledVector(fwd, walk * dt); c.position.y = e.ground.sample(c.position.x, c.position.z, c.position.y).y + (start.y - e.ground.sample(start.x, start.z, start.y).y); c.updateMatrixWorld() } if (turnBy) { c.rotateOnWorldAxis(new V(0, 1, 0), turnBy * dt); c.updateMatrixWorld() }
      mode = k; segs = ext ? [] : null; cnt = k === 'passes' ? {} : null; up = 0; cpu.on = k === 'frame'; cpu.now = {}
      if (busy && ext) { stopper(Math.min(120, took * busy + 3)); gl.flush() }
      if (k === 'frame' && ext) open('frame'); const t = performance.now(); e.frame(dt); const ms = performance.now() - t; close(); gl.flush(); mode = 'off'; took = took * .5 + ms * .5
      if (k === 'frame') { cpuAll.push(ms); uploads.push(up); for (const [a, b] of Object.entries(cpu.now)) (cpus[a] ??= []).push(b) }
      if (cnt) { for (const [a, b] of Object.entries(cnt)) { if (a === 'multi') continue; const o = counts[a] ??= [0, 0]; o[0] += b[0]; o[1] += b[1] } cnt = null }
      const mine = segs; segs = null; if (!mine) continue
      const last = mine[mine.length - 1]; for (let w = 0; last && w < 20000 && !gl.getQueryParameter(last.q, gl.QUERY_RESULT_AVAILABLE); w++) { await turn(); if (w > 200) await new Promise(r => setTimeout(r, 1)) }
      const bad = gl.getParameter(ext.GPU_DISJOINT_EXT), sum = {}
      for (const s of mine) { if (!bad) sum[s.k] = (sum[s.k] ?? 0) + gl.getQueryParameter(s.q, gl.QUERY_RESULT) / 1e6; pool.push(s.q) }
      if (bad) continue
      if (k === 'frame') whole.push(sum.frame); else { frames[k]++; const T = times[k] ??= {}; for (const [a, b] of Object.entries(sum)) (T[a] ??= []).push(b) }
    }
    c.position.copy(start); c.quaternion.copy(rot); c.updateMatrixWorld()
    const tidy = (T, N) => Object.fromEntries(Object.entries(T ?? {}).map(([k, a]) => [k, { ms: q(a, low), mid: q(a, .5), per: a.length / N, spread: q(a, .4) - q(a, .05) }]))
    const passes = tidy(times.passes, frames.passes), mods = tidy(times.modules, frames.modules), sum = o => Object.values(o).reduce((s, v) => s + v.ms * v.per, 0)
    return { gpu: { passes, modules: mods, sum: sum(passes), sumModules: sum(mods), whole: { low: q(whole, low), min: q(whole, 0), mid: q(whole, .5) }, load: q(whole, .5) / Math.max(1e-6, q(whole, .02)) }, frames,
      counts: Object.fromEntries(Object.entries(counts).map(([k, v]) => [k, [v[0] / Math.max(1, frames.passes || n), v[1] / Math.max(1, frames.passes || n)]])), cpu: { all: { low: q(cpuAll, low), mid: q(cpuAll, .5), p95: q(cpuAll, .95), max: q(cpuAll, 1) }, parts: Object.fromEntries(Object.entries(cpus).map(([k, a]) => [k, { low: q(a, low), mid: q(a, .5), max: q(a, 1) }])) }, upload: { mid: q(uploads, .5) / 1e6, max: q(uploads, 1) / 1e6 } }
  }
  /** Walks through the world in real time, sixty steps a second where the machine can, and notes every hitch: frame work, and what runs between frames. */
  P.stroll = async ({ path, speed = 3, dt = 1 / 60, seconds = 12 } = {}) => {
    const e = fa.engine, c = e.camera, V = c.position.constructor, L = []; let on = true; const long = []; let ob; try { ob = new PerformanceObserver(l => { for (const x of l.getEntries()) long.push(Math.round(x.duration)) }); ob.observe({ entryTypes: ['longtask'] }) } catch { }
    const P3 = path.map(p => new V(p[0], 0, -p[1])); let leg = 0, s = 0; const h = (x, z, y) => e.ground.sample(x, z, y).y; let y = h(P3[0].x, P3[0].z) + 1.7
    const N = Math.round(seconds / dt); let gap = 0, last = performance.now(); const beat = async () => { while (on) { await turn(); const t = performance.now(); if (t - last > gap) gap = t - last; last = t } }; const b = beat()
    for (let i = 0; i < N && leg < P3.length - 1; i++) {
      s += speed * dt; let D = P3[leg].distanceTo(P3[leg + 1]); while (s > D && leg < P3.length - 2) { s -= D; leg++; D = P3[leg].distanceTo(P3[leg + 1]) } if (s > D) break
      const p = P3[leg].clone().lerp(P3[leg + 1], s / D), ahead = P3[leg].clone().lerp(P3[leg + 1], Math.min(1, (s + 4) / D)); if (s + 4 > D && leg < P3.length - 2) ahead.lerp(P3[leg + 2], Math.min(1, (s + 4 - D) / P3[leg + 1].distanceTo(P3[leg + 2])))
      y += (h(p.x, p.z, y) + 1.7 - y) * .3; c.position.set(p.x, y, p.z); ahead.y = y - .15; const m = c.quaternion.clone(); c.lookAt(ahead); const q2 = c.quaternion.clone(); c.quaternion.copy(m).slerp(q2, i ? .06 : 1); c.updateMatrixWorld()
      cpu.on = true; cpu.now = {}; const up0 = up, t = performance.now(); e.frame(dt); const ms = performance.now() - t; cpu.on = false; last = performance.now(); gap = 0; gl.flush(); const wait = Math.max(0, dt * 1000 - ms); await new Promise(r => setTimeout(r, wait)); await turn()
      L.push({ ms, gap, up: (up - up0) / 1e6, top: Object.entries(cpu.now).sort((a, b) => b[1] - a[1]).slice(0, 3).map(([k, v]) => k + ' ' + v.toFixed(1)).join(', ') })
    }
    on = false; await b; ob?.disconnect(); const f = L.map(x => x.ms), g = L.map(x => x.gap)
    return { frames: L.length, frame: { mid: q(f, .5), p95: q(f, .95), p99: q(f, .99), max: q(f, 1) }, between: { mid: q(g, .5), p95: q(g, .95), max: q(g, 1) }, over16: L.filter(x => x.ms + x.gap > 16.7).length, over33: L.filter(x => x.ms + x.gap > 33).length, long: long.sort((a, b) => b - a).slice(0, 12), worst: L.map((x, i) => ({ i, ...x })).sort((a, b) => b.ms + b.gap - a.ms - a.gap).slice(0, 8), up: L.reduce((s, x) => s + x.up, 0) }
  }
})()
