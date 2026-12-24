// Runs inside the page (tools/walkmap). Looks straight down onto what is really drawn and writes it as a grid of heights for feet.
// Every cell: height of the highest drawn surface below head height, and flags: 1 a wall or a post stands here at chest height, 2 also above head height, 4 the surface is a thing (bench, bin, statue).
window.__walkmap = (() => {
  const e = __fa.engine, S = e.scene, R = e.renderer, T3 = { V3: e.camera.position.constructor }, gl = R.getContext(); let THREE = null
  const SIZE = 8, PX = 320, CELL = 0.125, N = SIZE / CELL, F = PX / N
  const GROUND = new Set(['terrain', 'built-ground', 'sites', 'heroes', 'buildings', 'bridges', 'town']), THINGS = /^(monuments|sites|Mesh)$/, SOLID = new Set([...GROUND, 'monuments', 'Mesh'])
  let mat, rt, cam, data, hmTex
  async function init() {
    THREE = window.__THREE = window.__THREE ?? await import('/node_modules/three/build/three.module.js')
    rt = new THREE.WebGLRenderTarget(PX, PX, { type: THREE.FloatType, format: THREE.RGBAFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: false }); gl.getExtension('EXT_float_blend'); gl.getExtension('EXT_color_buffer_float')
    cam = new THREE.OrthographicCamera(-SIZE / 2, SIZE / 2, SIZE / 2, -SIZE / 2, 1, 400); cam.up.set(0, 0, -1); cam.layers.enableAll()      // what the engine parks on another layer because the visitor cannot see it now is there all the same
    data = new Float32Array(N * N * 2); hmTex = new THREE.DataTexture(data, N, N, THREE.RGFormat, THREE.FloatType); hmTex.minFilter = hmTex.magFilter = THREE.NearestFilter
    mat = new THREE.ShaderMaterial({ side: THREE.DoubleSide, depthTest: false, depthWrite: false, transparent: true, blending: THREE.CustomBlending, blendEquation: THREE.MaxEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor,
      uniforms: { uRef: { value: 0 }, uShear: { value: new THREE.Vector2() }, tRef: { value: hmTex }, uO: { value: new THREE.Vector2() }, uWall: { value: 0 } },
      vertexShader: `#include <common>
#include <batching_pars_vertex>
varying vec3 vW; uniform float uRef; uniform vec2 uShear;
void main(){
#include <batching_vertex>
vec4 p = vec4(position, 1.);
#ifdef USE_BATCHING
p = batchingMatrix * p;
#endif
#ifdef USE_INSTANCING
p = instanceMatrix * p;
#endif
vec4 w = modelMatrix * p; vW = w.xyz; w.xz += uShear * (w.y - uRef); gl_Position = projectionMatrix * viewMatrix * w; }`,
      fragmentShader: `varying vec3 vW; uniform float uRef, uWall; uniform vec2 uO; uniform sampler2D tRef;
void main(){ vec2 q = (vW.xz - uO) / ${SIZE.toFixed(1)}; if (uWall > .5 && (min(q.x, q.y) < 0. || max(q.x, q.y) > 1.)) discard; vec2 r = texture2D(tRef, clamp(q, 0., .9999)).rg;
  if (uWall < .5) { if (vW.y > r.r) discard; gl_FragColor = vec4(vW.y - uRef, 0., 0., 1.); }
  else { float d = vW.y - r.g; if (d < .5 || d > 2.7) discard; gl_FragColor = vec4(d < 1.5 ? 1. : 0., d > 1.7 ? 1. : 0., 0., 1.); } }` })
  }
  const buf = new Float32Array(PX * PX * 4)
  function draw(pick) { const old = R.getRenderTarget(), ov = S.overrideMaterial, vis = S.children.map(c => c.visible), env = S.environment, bg = S.background; S.children.forEach(c => { c.visible = c.visible && pick(c) }); S.overrideMaterial = mat; S.environment = null; const sh = R.shadowMap.autoUpdate; R.shadowMap.autoUpdate = false
    const hid = []; S.traverseVisible(o => { if (o.isMesh && /decal|drape|paint|far shadow|card$|glow|glass|print/.test(o.name)) hid.push(o) }); hid.forEach(o => { o.visible = false }); const cc = R.getClearColor(new THREE.Color()), ca = R.getClearAlpha(); R.setClearColor(0, 0); R.setRenderTarget(rt); R.clear(); R.render(S, cam); R.readRenderTargetPixels(rt, 0, 0, PX, PX, buf); R.setClearColor(cc, ca)
    hid.forEach(o => { o.visible = true }); S.overrideMaterial = ov; S.environment = env; S.background = bg; R.shadowMap.autoUpdate = sh; S.children.forEach((c, i) => { c.visible = vis[i] }); R.setRenderTarget(old) }
  const isPart = o => o.isInstancedMesh
  /** One tile with its north-west corner at scene x0, z0. Returns N x N of [height, flags]. */
  function tile(x0, z0) {
    const W = new Float32Array(N * N); let lo = 1e9; for (let j = 0; j < N; j += 4) for (let i = 0; i < N; i += 4) { const y = e.ground.old(x0 + (i + 2) * CELL, z0 + (j + 2) * CELL); lo = Math.min(lo, y); for (let b = 0; b < 4; b++) for (let a = 0; a < 4; a++) W[(j + b) * N + i + a] = y }
    const ref = lo - 3, U = mat.uniforms; U.uRef.value = ref; U.uShear.value.set(0, 0); U.uWall.value = 0; U.uO.value.set(x0, z0); cam.position.set(x0 + SIZE / 2, lo + 200, z0 + SIZE / 2); cam.lookAt(x0 + SIZE / 2, lo, z0 + SIZE / 2); cam.updateMatrixWorld()
    for (let k = 0; k < N * N; k++) { data[k * 2] = W[k] + 1.35; data[k * 2 + 1] = 0 } hmTex.needsUpdate = true
    const parts = S.getObjectByName('sites')?.children.flatMap(function f(o) { return o.isInstancedMesh ? [o] : o.children.flatMap(f) }) ?? [], hold = (on, l) => l.forEach(o => { if (on) { o.visible = o.userData._v ?? o.visible; delete o.userData._v } else { o.userData._v = o.visible; o.visible = false } })
    const H = new Float32Array(N * N), G = new Uint8Array(N * N), at = (i, j) => { const v = []; for (let b = 0; b < F; b++) for (let a = 0; a < F; a++) { const q = buf[((PX - 1 - (j * F + b)) * PX + i * F + a) * 4]; if (q > 0) v.push(q) } return v }
    hold(false, parts); draw(c => GROUND.has(c.name)); hold(true, parts)
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const v = at(i, j).sort((a, b) => a - b); if (v.length) H[j * N + i] = v[v.length >> 1] + ref }
    const cells = []; S.getObjectByName('sites')?.traverse(o => { if (o.isMesh && !o.isInstancedMesh && o.visible) cells.push(o) }); hold(false, cells); draw(c => THINGS.test(c.name)); hold(true, cells)
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const k = j * N + i, v = at(i, j); if (v.length > F * F * .3) { const y = Math.max(...v) + ref; if (y > H[k] + .03) { H[k] = y; G[k] |= 4 } } }
    // Walls and posts seen a little from each side, so that upright faces have an area.
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { let m = 1e9; for (let b = -2; b < 3; b++) for (let a = -2; a < 3; a++) { const p = i + a, q = j + b; if (p >= 0 && q >= 0 && p < N && q < N && H[q * N + p]) m = Math.min(m, H[q * N + p]) } data[(j * N + i) * 2 + 1] = m > 1e8 ? 1e6 : m } hmTex.needsUpdate = true; U.uWall.value = 1
    const K = .06; for (const [sx, sz] of [[K, 0], [-K, 0], [0, K], [0, -K]]) { U.uShear.value.set(sx, sz); draw(c => SOLID.has(c.name)); for (let j = 0; j < PX; j++) for (let i = 0; i < PX; i++) { const q = ((PX - 1 - j) * PX + i) * 4, w = buf[q], t = buf[q + 1]; if (!w && !t) continue; const y = w ? 1 : 2.2; let X = (i + .5) / F, Z = (j + .5) / F; const a = Math.floor(X), b = Math.floor(Z), g = data[(Math.min(N - 1, b) * N + Math.min(N - 1, a)) * 2 + 1]; if (g > 1e5) continue; X -= sx * (g + y - ref) / CELL; Z -= sz * (g + y - ref) / CELL; const p = Math.floor(X), r = Math.floor(Z); if (p < 0 || r < 0 || p >= N || r >= N) continue; if (w) G[r * N + p] |= 1; if (t) G[r * N + p] |= 2 } }
    return { H, G }
  }
  return { init, tile, SIZE, CELL, N, PX }
})()
