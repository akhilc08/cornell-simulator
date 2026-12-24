// Tree lab: contact sheets of tree models, rendered by the real app's engine. Not part of the site. Used through art/trees/look.
// The page is the normal app (only=none, grey=0); this file is imported at run time and replaces fa.capture() with the finished sheet.
import * as THREE from '/node_modules/three/build/three.module.js'
import { GLTFLoader } from '/node_modules/three/examples/jsm/loaders/GLTFLoader.js'
import { MeshoptDecoder } from '/node_modules/three/examples/jsm/libs/meshopt_decoder.module.js'

const AT = new THREE.Vector3(3000, 300, -3000)     // the lab stands here, away from everything
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
const cache = new Map()
const raw = (p: string) => { let g = cache.get(p); if (!g) cache.set(p, g = loader.loadAsync(p + '?' + Math.random())); return g }

let ground: any, group: any
function stage(fa: any, albedo = [0.085, 0.115, 0.045]) {
  const s = fa.ctx.scene
  if (!group) {
    group = new THREE.Group(); s.add(group)
    const m = fa.ctx.shade(new THREE.MeshStandardMaterial({ color: new THREE.Color(...albedo as [number, number, number]), roughness: 1 }), {})
    ground = new THREE.Mesh(new THREE.CircleGeometry(900, 96).rotateX(-Math.PI / 2), m); ground.position.copy(AT); ground.receiveShadow = true; s.add(ground)
  }
  group.clear()
}

/** The raw generator output with plain materials: what: 'bare' | 'leaf' */
async function rawTree(fa: any, file: string, what: string) {
  const g = (await raw('/gen/trees/_lab/' + file)).scene.clone(), o = new THREE.Group()
  const mats: any = rawTree.mats ??= {
    bark: fa.ctx.shade(new THREE.MeshStandardMaterial({ color: new THREE.Color(0.13, 0.11, 0.09), roughness: 0.95 })),
    leaves: fa.ctx.shade(new THREE.MeshStandardMaterial({ color: new THREE.Color(0.06, 0.11, 0.025), roughness: 0.6, side: THREE.DoubleSide })),
  }
  g.traverse((m: any) => { if (!m.isMesh) return; m.castShadow = m.receiveShadow = true; m.material = m.name === 'leaves' ? mats.leaves : mats.bark; if (m.name === 'twigs') { m.visible = false } if (what === 'dark' && m.name === 'bark') m.material = mats.dark ??= new THREE.MeshBasicMaterial({ color: 0x18130f }); if (m.name === 'leaves') m.visible = what === 'leaf' })
  o.add(g); return o
}
rawTree.mats = undefined as any

let kitP: any
export function kit(fa: any) { return kitP ??= import('/src/world/plants/tree-material.ts?t=' + Date.now()).then((m: any) => m.loadTreeKit(fa.ctx)) }
/** One tree with the real materials: { file, lod, seed, timing, hold, fall } */
export async function tree(fa: any, o: any) { const k = await kit(fa); return k.tree(o.file, o.lod ?? 0, o) }

/** tiles: [{ add: async (fa, group) => void | items:[{raw|kit, x, z, rot, what}], pos:[x,y,z], look:[x,y,z], fov, season, hour, leaf, label }] ; positions are metres from the lab's middle, y up */
export async function sheet(fa: any, tiles: any[], o: { cols?: number; w?: number; h?: number; frames?: number; ref?: any[] } = {}) {
  const w = o.w ?? 480, h = o.h ?? 560, cols = o.cols ?? 4, rows = Math.ceil(tiles.length / cols), C = document.createElement('canvas'), x = C.getContext('2d')!
  C.width = cols * w; C.height = rows * h; x.fillStyle = '#ddd'; x.fillRect(0, 0, C.width, C.height); x.font = '14px sans-serif'
  const E = fa.engine, el = document.getElementById('app')!
  el.style.cssText = `position:fixed;left:0;top:0;width:${w}px;height:${h}px`
  E.resize()
  const real = fa.captureReal ??= fa.engine.capture.bind(fa.engine)
  for (const [i, t] of tiles.entries()) {
    stage(fa)
    for (const it of t.items ?? []) {
      const ob = it.raw ? await rawTree(fa, it.raw, it.what ?? 'leaf') : it.file && it.lod < 2 ? await tree(fa, it) : it.file ? await (async () => { const k = await kit(fa), m = k.impostor(it.file, AT.x + (it.x ?? 0), AT.y + (it.y ?? 0), AT.z + (it.z ?? 0), { ...it, rot: it.rot ?? 0 }); while (!k.impostorsReady) await new Promise(r => setTimeout(r, 30)); return m })() : await it.make(fa)
      if (it.lod === 2) { group.add(ob); continue }
      ob.position.set(AT.x + (it.x ?? 0), AT.y + (it.y ?? 0), AT.z + (it.z ?? 0)); ob.rotation.y = it.rot ?? 0; if (it.s) ob.scale.setScalar(it.s); ob.updateMatrixWorld(true); if (it.file) for (const m of ob.children) { m.setMatrixAt(0, m.matrixWorld); m.matrixAutoUpdate = false; m.matrix.identity(); m.matrixWorldAutoUpdate = false; m.matrixWorld.identity(); m.instanceMatrix.needsUpdate = true } group.add(ob)
    }
    if (t.season) E.setSeason(t.season); if (t.hour !== undefined) E.setHour(t.hour); if (E.clock?.snap) E.clock.snap(); if (t.leaf !== undefined) E.globals.uLeaf.value = t.leaf; if (t.snow !== undefined) E.globals.uSnow.value = t.snow
    const p = t.pos, l = t.look
    E.camera.position.set(AT.x + p[0], AT.y + p[1], AT.z + p[2]); E.target.set(AT.x + l[0], AT.y + l[1], AT.z + l[2]); E.camera.fov = t.fov ?? 40; E.camera.updateProjectionMatrix(); E.camera.lookAt(E.target); E.camera.updateMatrixWorld()
    for (let k = 0; k < (o.frames ?? 3); k++) { E.frame(1 / 60); await new Promise(r => setTimeout(r, 5)) }
    const im = new Image(); im.src = real('image/png'); await im.decode()
    x.drawImage(im, (i % cols) * w, Math.floor(i / cols) * h, w, h)
    if (t.label) { x.fillStyle = 'rgba(0,0,0,.55)'; x.fillRect((i % cols) * w, Math.floor(i / cols) * h, x.measureText(t.label).width + 10, 20); x.fillStyle = '#fff'; x.fillText(t.label, (i % cols) * w + 5, Math.floor(i / cols) * h + 15) }
  }
  if (o.ref) for (const r of o.ref) { const im = new Image(); im.src = r.url; await im.decode(); x.drawImage(im, r.sx, r.sy, r.sw, r.sh, r.col * w, r.row * h, w * (r.cw ?? 1), h * (r.ch ?? 1)); x.fillStyle = 'rgba(0,0,0,.6)'; x.fillRect(r.col * w, r.row * h, 120, 22); x.fillStyle = '#fff'; x.fillText('REAL PHOTO', r.col * w + 6, r.row * h + 16) }
  fa.capture = (t = 'image/jpeg', q = 0.9) => C.toDataURL(t, q)
  fa.measure = () => 0
}
