// Runs in the app's page: evaluates the shipped baked light on the reference's own pixels and measures the difference. Copied to gen/light/proof/.
import * as THREE from '/node_modules/three/build/three.module.js'
import { FA_LIGHT_GLSL } from '/src/core/light-volume.ts'
const sleep = ms => new Promise(r => setTimeout(r, ms))
export async function run(fa, name, o = {}) {
  const e = fa.engine, r = e.renderer, g = e.globals, L = e.light, J = await (await fetch(`/gen/light/proof/${name}.json?${Date.now()}`)).json(), B = new Float32Array(await (await fetch(`/gen/light/proof/${name}.bin?${Date.now()}`)).arrayBuffer())
  const [W, H] = J.size, n = W * H, F = J.fields; const frame = e.frame; e.frame = () => {}
  for (let i = 0; i < 400 && L.ready < 2; i++) await sleep(50)
  g.uSunDir.value.fromArray(J.sun); g.uSunE.value.setRGB(...J.sunE); g.uSkyE.value.setRGB(...J.skyE); if (g.uMoonE) g.uMoonE.value.setRGB(0, 0, 0); g.uNight.value = 0
  const k = ['spring', 'summer', 'autumn', 'bare'].indexOf(J.set); g.uSeason.value.set(0, 0, 0, 0).setComponent(k < 0 ? 3 : k, 1); g.uLeaf.value = k >= 0 && k < 3 ? 1 : 0; g.uSnow.value = J.set === 'snow' ? 1 : 0; L.setSky(null)
  for (let i = 0, calm = 0; i < 400 && calm < 6; i++) { L.update(r); await sleep(30); calm = e.assets.pending === 0 ? calm + 1 : 0 }
  const tex = off => { const a = new Float32Array(n * 4); for (let i = 0; i < n; i++) { a[i * 4] = B[i * F + off]; a[i * 4 + 1] = B[i * F + off + 1]; a[i * 4 + 2] = B[i * F + off + 2]; a[i * 4 + 3] = B[i * F + 6] } const t = new THREE.DataTexture(a, W, H, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; return t }
  const m = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, toneMapped: false, uniforms: { ...L.uniforms, tP: { value: tex(0) }, tN: { value: tex(3) } }, vertexShader: 'void main(){ gl_Position = vec4(position.xy, 0., 1.); }',
    fragmentShader: `${FA_LIGHT_GLSL}\nuniform highp sampler2D tP, tN; void main(){ ivec2 p = ivec2(gl_FragCoord.xy); vec4 a = texelFetch(tP, p, 0); vec3 N = texelFetch(tN, p, 0).xyz, c = vec3(0.); vec3 q = faAmbientGround(a.xyz, vec3(0., 1., 0.)); if (a.w > .5 && a.w < 1.5) c = ${o.volume ? 'faAmbient(a.xyz, N)' : 'faAmbientGround(a.xyz, N)'}; else if (a.w > 4.5 && a.w < 5.5) c = faAmbientLeaf(a.xyz); else if (a.w > .5 && a.w < 5.) c = faAmbient(a.xyz, N); gl_FragColor = vec4(c, 1.); }` })
  const s = new THREE.Scene(), q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m); q.frustumCulled = false; s.add(q)
  const rt = new THREE.WebGLRenderTarget(W, H, { type: THREE.FloatType, depthBuffer: false }); r.setRenderTarget(rt); r.render(s, new THREE.Camera()); const A = new Float32Array(n * 4); r.readRenderTargetPixels(rt, 0, 0, W, H, A); r.setRenderTarget(null)
  // numbers: relative to what the reference says, floor at 2% of the open sky
  const lum = (x, i) => x[i] * .2126 + x[i + 1] * .7152 + x[i + 2] * .0722, floor = .02 * lum(J.skyE, 0), names = { 1: 'ground', 2: 'wall', 3: 'roof', 4: 'soffit', 5: 'crown' }, st = {}
  for (let i = 0; i < n; i++) { const t = names[B[i * F + 6]]; if (!t) continue; const a = lum(A, i * 4), b = lum(B, i * F + 7), d = (a - b) / Math.max(b, floor); (st[t] ??= []).push(d) }
  const out = {}; for (const [t, v] of Object.entries(st)) { const ab = v.map(Math.abs).sort((a, b) => a - b); out[t] = { px: v.length, bias: +(v.reduce((a, b) => a + b, 0) / v.length).toFixed(3), mean: +(ab.reduce((a, b) => a + b, 0) / ab.length).toFixed(3), median: +ab[ab.length >> 1].toFixed(3), p95: +ab[Math.floor(ab.length * .95)].toFixed(3) } }
  // picture: reference | app over light alone (reference | app) over difference
  const S = 1, K = document.createElement('canvas'); K.width = W * 2; K.height = H * 3; const c = K.getContext('2d'), film = x => { x = Math.max(x * 1.15, 0); x = x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14); return 255 * Math.pow(Math.min(Math.max(x, 0), 1), 1 / 2.2) }
  const put = (x0, y0, f) => { const d = c.createImageData(W, H); for (let i = 0; i < n; i++) { const v = f(i); d.data[i * 4] = v[0]; d.data[i * 4 + 1] = v[1]; d.data[i * 4 + 2] = v[2]; d.data[i * 4 + 3] = 255 } c.putImageData(d, x0, y0) }
  const sky = i => [118, 150, 190], lit = (E, j) => i => { if (B[i * F + 6] < .5 || B[i * F + 6] > 5.5) return sky(i); const v = B[i * F + 10]; return [0, 1, 2].map(k => film(B[i * F + 11 + k] / Math.PI * (E[i * j[0] + j[1] + k] + v * J.sunE[k]) * 1.6)) }, amb = (E, j) => i => B[i * F + 6] < .5 || B[i * F + 6] > 5.5 ? sky(i) : [0, 1, 2].map(k => film(E[i * j[0] + j[1] + k] * .45))
  put(0, 0, lit(B, [F, 7])); put(W, 0, lit(A, [4, 0])); put(0, H, amb(B, [F, 7])); put(W, H, amb(A, [4, 0]))
  put(0, H * 2, i => { if (!names[B[i * F + 6]]) return [128, 128, 128]; const a = lum(A, i * 4), b = lum(B, i * F + 7), d = (a - b) / Math.max(b, floor) * 255; return d > 0 ? [128 + d * .5, 128 - d * .35, 128 - d * .5] : [128 + d * .5, 128 + d * .2, 128 - d * .5] })
  c.fillStyle = '#222'; c.fillRect(W, H * 2, W, H); c.fillStyle = '#fff'; c.font = '15px monospace'; c.fillText(`${name} (${J.set}): app minus reference, of the reference`, W + 14, H * 2 + 26); c.fillText('red brighter, blue darker, full colour = 100%', W + 14, H * 2 + 46)
  Object.entries(out).forEach(([t, v], i) => c.fillText(`${t.padEnd(7)} bias ${(v.bias * 100).toFixed(0).padStart(4)}%  mean ${(v.mean * 100).toFixed(0).padStart(3)}%  median ${(v.median * 100).toFixed(0).padStart(3)}%  p95 ${(v.p95 * 100).toFixed(0).padStart(3)}%  (${v.px} px)`, W + 14, H * 2 + 80 + i * 22))
  for (const [t, x, y] of [['path traced', 8, 20], ['app', W + 8, 20], ['light alone, path traced', 8, H + 20], ['light alone, app', W + 8, H + 20], ['difference', 8, H * 2 + 20]]) { c.fillStyle = '#0008'; c.fillRect(x - 4, y - 15, t.length * 9 + 10, 20); c.fillStyle = '#fff'; c.fillText(t, x, y) }
  fa.capture = (t, ql) => K.toDataURL('image/jpeg', .93); window.__proof = { name, set: J.set, ...out }; return out
}
