// Things that stand behind something else are not drawn. The card itself says which: every mesh is drawn inside a query, and one that left no pixel in the picture
// sits out the next ten frames, then is tried again. What comes round a corner is therefore at most a sixth of a second late, by a sliver of a pixel or two at walking pace.
// It keeps its place in the shadow maps: only the layer that the eye looks at is switched off.
import * as THREE from 'three'
import { SHADOW_ONLY_LAYER } from './shadows'

const REST = 10, SHADOW = 1 << SHADOW_ONLY_LAYER
interface Item { q: WebGLQuery; state: 0 | 1 | 2; until: number; drawn: number; none: number; before: THREE.Object3D['onBeforeRender']; after: THREE.Object3D['onAfterRender'] }

/** An invisible box round a mesh, drawn after everything solid: would it leave a pixel? */
interface Box { mesh: THREE.Mesh; q: WebGLQuery; state: 0 | 1 | 2; none: number; turn: number; b: THREE.Box3 }

/** From 8,000 triangles on it pays to ask with a box: an extra call, but the answer is right. Smaller things are asked while they are drawn. */
const big = (m: any): boolean => (m.geometry?.index?.count ?? 0) >= 24000 && !(m.isBatchedMesh && !m.userData.bounds)

export class Hidden {
  /** Big things (?boxes=0: not): asks with boxes after everything solid is drawn. While something is being drawn itself, the trees and houses in front of it are often still missing, and the card says "seen". */
  boxes = new URLSearchParams(location.search).get('boxes') !== '0'
  private box = new Map<THREE.Mesh, Box>(); private room = new THREE.Group(); private geo = new THREE.BoxGeometry(); private mat = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false, transparent: true })
  private fr = new THREE.Frustum(); private m4 = new THREE.Matrix4(); private was = new THREE.Vector3(1e9, 0, 0); private wide = new THREE.Box3(); private wide2 = new THREE.Box3(); private turns = 0
  /** Off for pictures seen from elsewhere (the mirror of a lake shows what the eye does not). */
  on = true
  count = 0
  private items = new Map<THREE.Mesh, Item>(); private frame = 0; private gl: WebGL2RenderingContext
  constructor(r: THREE.WebGLRenderer, private scene: THREE.Scene, private camera: THREE.Camera) { this.gl = r.getContext() as WebGL2RenderingContext }

  /** What leaves goes as it came: without our hooks, whose query is gone, and not hidden, or it would come back unseen and stay so. */
  private show(m: THREE.Mesh): void { if (!(m.layers.mask & 1)) m.layers.mask = (m.layers.mask | 1) & ~SHADOW }
  private take(m: THREE.Mesh): void {
    const gl = this.gl, T = gl.ANY_SAMPLES_PASSED_CONSERVATIVE, i: Item = { q: gl.createQuery()!, state: 0, until: 0, drawn: -9, none: 0, before: m.onBeforeRender, after: m.onAfterRender }, { before, after } = i; this.items.set(m, i)
    m.onBeforeRender = (r, s, c, g, a, o) => { before.call(m, r, s, c, g, a, o); if (c === this.camera) { i.drawn = this.frame; if (this.on && i.state === 0) { gl.beginQuery(T, i.q); i.state = 1 } } }
    m.onAfterRender = (r, s, c, g, a, o) => { if (i.state === 1) { gl.endQuery(T); i.state = 2 } after.call(m, r, s, c, g, a, o) }
  }

  private put(m: THREE.Mesh): void {
    const gl = this.gl, T = gl.ANY_SAMPLES_PASSED_CONSERVATIVE, b = new THREE.Box3(), mesh = new THREE.Mesh(this.geo, this.mat), x: Box = { mesh, q: gl.createQuery()!, state: 0, none: 0, turn: this.turns++, b }
    mesh.name = 'hidden box'; mesh.renderOrder = 40; mesh.matrixAutoUpdate = false; mesh.frustumCulled = false; mesh.visible = false; mesh.raycast = () => {}; this.room.add(mesh); this.box.set(m, x)
    mesh.onBeforeRender = (_r, _s, c) => { if (c === this.camera && x.state === 0) { gl.beginQuery(T, x.q); x.state = 1 } }; mesh.onAfterRender = () => { if (x.state === 1) { gl.endQuery(T); x.state = 2 } }
  }
  private withBoxes(n: number): void {
    const gl = this.gl, c = this.camera as THREE.PerspectiveCamera, eye = c.position; if (!this.room.parent) { this.room.name = 'hidden boxes'; this.scene.add(this.room); this.mat.name = 'hidden-box' }
    if (n % 45 === 1) {
      const seen = new Set<THREE.Mesh>()
      this.scene.traverse(o => { const m = o as any; if (!m.isMesh || m.isInstancedMesh || m.isSkinnedMesh || m.frustumCulled === false || m.renderOrder >= 40 || m.material?.transparent || !((m.layers.mask & 1) || this.box.has(m)) || !big(m)) return; seen.add(m); if (!this.box.has(m)) this.put(m) })
      for (const [m, x] of this.box) if (!seen.has(m)) { gl.deleteQuery(x.q); this.room.remove(x.mesh); this.box.delete(m); this.show(m) }
    }
    c.updateMatrixWorld(); this.fr.setFromProjectionMatrix(this.m4.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse), (c as any).coordinateSystem, (c as any).reversedDepth)
    // The answer is two or three frames old: the box is wider by the way one covers in six.
    const step = Math.min(3, eye.distanceTo(this.was)), far = step > 2.9, pad = .4 + step * 6; this.was.copy(eye); this.count = 0
    // As near to the box as the near plane reaches, up to its corners, the camera cuts the front of the box away, and its back is not drawn: "nothing seen", and White Hall lost its walls 10 cm outside its box. So that counts as round the eye too.
    const t = Math.tan(c.fov * Math.PI / 360) / (c.zoom || 1), close = c.near * Math.hypot(1, t, t * c.aspect) + .25, round = this.wide2
    for (const [m, x] of this.box) {
      if (x.state === 2 && gl.getQueryParameter(x.q, gl.QUERY_RESULT_AVAILABLE)) { x.state = 0; x.none = gl.getQueryParameter(x.q, gl.QUERY_RESULT) ? 0 : x.none + 1 }
      const w = m.userData.bounds as THREE.Box3 | undefined; if (w) x.b.copy(w); else { const g = m.geometry; if (!g.boundingBox) g.computeBoundingBox(); x.b.copy(g.boundingBox!).applyMatrix4(m.matrixWorld) } this.wide.copy(x.b).expandByScalar(pad); round.copy(this.wide).expandByScalar(close)
      let up = true; for (let o: THREE.Object3D | null = m; o; o = o.parent) if (!o.visible) { up = false; break }
      // Out of the picture, round the eye, or after a jump: draw it, ask later. So whatever comes in from the side is there at once.
      if (!this.on || far || !up || x.b.isEmpty() || !Number.isFinite(x.b.min.x + x.b.max.y) || !this.fr.intersectsBox(x.b) || round.containsPoint(eye)) x.none = 0
      const out = x.none > 1, ask = this.on && up && x.state === 0 && (n + x.turn) % (out ? 3 : 9) === 0 && this.fr.intersectsBox(x.b) && !round.containsPoint(eye)
      if (out) { m.layers.mask = (m.layers.mask & ~1) | SHADOW; this.count++ } else if (!(m.layers.mask & 1)) m.layers.mask = (m.layers.mask | 1) & ~SHADOW
      x.mesh.visible = ask; if (ask) { this.wide.getCenter(x.mesh.position); this.wide.getSize(x.mesh.scale); x.mesh.updateMatrix(); x.mesh.matrixWorld.copy(x.mesh.matrix) }
    }
  }

  /** Before the picture is drawn. */
  update(): void {
    const gl = this.gl, n = ++this.frame; let boxed = 0; if (this.boxes) { this.withBoxes(n); boxed = this.count }
    if (n % 45 === 1) {
      const seen = new Set<THREE.Mesh>()
      this.scene.traverse(o => { const m = o as any; if (!m.isMesh || (this.boxes && big(m)) || m.isInstancedMesh || m.isSkinnedMesh || m.frustumCulled === false || m.renderOrder >= 50 || m.material?.transparent || !((m.layers.mask & 1) || this.items.has(m))) return; if (m.onBeforeRender !== THREE.Object3D.prototype.onBeforeRender && !this.items.has(m)) return; seen.add(m); if (!this.items.has(m)) this.take(m) })
      for (const [m, i] of this.items) if (!seen.has(m)) { gl.deleteQuery(i.q); this.items.delete(m); m.onBeforeRender = i.before; m.onAfterRender = i.after; this.show(m) }
    }
    this.count = boxed
    for (const [m, i] of this.items) {
      const off = !(m.layers.mask & 1)
      if (off) { if (n >= i.until || !this.on) m.layers.mask = (m.layers.mask | 1) & ~SHADOW; else this.count++ }
      if (i.state === 2 && gl.getQueryParameter(i.q, gl.QUERY_RESULT_AVAILABLE)) {
        i.state = 0; i.none = gl.getQueryParameter(i.q, gl.QUERY_RESULT) ? 0 : i.none + 1
        // Twice in a row, so that nothing blinks; not if it has just come into view from the side.
        if (this.on && i.none > 1 && i.drawn >= n - 3) { m.layers.mask = (m.layers.mask & ~1) | SHADOW; i.until = n + REST + (m.id % 5); this.count++ }
      }
    }
  }
}
