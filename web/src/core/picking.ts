// What is under the pointer. Reads the depth of the picture itself, so it sees leaves, wires and roofs exactly as drawn.
// A handful of samples comes back one or two frames late without stalling the graphics card; a click reads its own pixel at once.
import * as THREE from 'three'
import type { Pickable } from './types'
import type { P3, Space } from './controls/space'

export interface Found extends P3 { distance: number }
export interface Picked extends Found { id: string; name: string }

const W = 32, H = 22, N = 16            // row 0: 16 samples round the pointer, 16 round the centre. The other rows: a grid over the picture.

interface Shot { buf: WebGLBuffer; sync: WebGLSync | null; inv: THREE.Matrix4; cam: THREE.Matrix4; px: number; py: number; t: number }

export class Probe {
  /** Distances along the view for the grid, metres, Infinity for sky. Row 0 is the bottom of the picture. */
  grid = new Float32Array(W * (H - 1)).fill(Infinity)
  centre: Found | null = null
  under: Found | null = null
  underAt = { x: -1, y: -1 }
  fresh = 0
  private rt = new THREE.WebGLRenderTarget(W, H, { type: THREE.FloatType, format: THREE.RGBAFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: false })
  private mat = new THREE.ShaderMaterial({
    uniforms: { tDepth: { value: null }, uPtr: { value: new THREE.Vector2(-1, -1) }, uRes: { value: new THREE.Vector2(1, 1) } },
    vertexShader: 'void main(){ gl_Position = vec4(position.xy, 0., 1.); }',
    fragmentShader: /* glsl */`uniform highp sampler2D tDepth; uniform vec2 uPtr, uRes;
      void main(){ ivec2 p = ivec2(gl_FragCoord.xy); vec2 uv;
        if (p.y == 0) { int k = p.x % ${N}; float a = float(k) * 2.39996, r = sqrt(float(k) / ${N - 1}.) * 7.; uv = (p.x < ${N} ? uPtr : vec2(.5)) + vec2(cos(a), sin(a)) * r / uRes; }
        else uv = (vec2(p.x, p.y - 1) + .5) / vec2(${W}., ${H - 1}.);
        gl_FragColor = vec4(uv.x < 0. || uv.y < 0. || uv.x > 1. || uv.y > 1. ? 0. : texture2D(tDepth, uv).r, 0., 0., 1.); }`,
    depthTest: false, depthWrite: false, blending: THREE.NoBlending,
  })
  private scene = new THREE.Scene()
  private cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1)
  private ring: Shot[] = []
  private next = 0
  private data = new Float32Array(W * H * 4)
  private v = new THREE.Vector4()

  constructor(private r: THREE.WebGLRenderer, private space: Space, private el: HTMLElement) {
    const q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.mat); q.frustumCulled = false; this.scene.add(q)
    const gl = r.getContext() as WebGL2RenderingContext
    for (let i = 0; i < 3; i++) { const buf = gl.createBuffer()!; gl.bindBuffer(gl.PIXEL_PACK_BUFFER, buf); gl.bufferData(gl.PIXEL_PACK_BUFFER, W * H * 16, gl.STREAM_READ); this.ring.push({ buf, sync: null, inv: new THREE.Matrix4(), cam: new THREE.Matrix4(), px: -1, py: -1, t: 0 }) }
    gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null)
  }

  private draw(depth: THREE.Texture, x: number, y: number): void {
    const u = this.mat.uniforms, im = depth.image as { width: number; height: number }; u.tDepth.value = depth; u.uPtr.value.set(x / this.el.clientWidth, 1 - y / this.el.clientHeight); u.uRes.value.set(im?.width || 1280, im?.height || 720)
    const old = this.r.getRenderTarget(), auto = this.r.autoClear; this.r.autoClear = false; this.r.setRenderTarget(this.rt); this.r.render(this.scene, this.cam); this.r.autoClear = auto; this.r.setRenderTarget(old)
  }

  private beat = 0
  /** Nothing is asked before this time: while the world comes in, an answer can take a quarter of a second, and the page waits for it. A click still reads its own pixel. */
  rest = 0
  /** After each frame: collect what has arrived, ask for the next. */
  after(depth: THREE.Texture | null | undefined, camera: THREE.PerspectiveCamera, x: number, y: number): void {
    if (!depth) return
    const now = performance.now()
    const gl = this.r.getContext() as WebGL2RenderingContext
    for (let i = 1; i <= this.ring.length; i++) {
      const s = this.ring[(this.next + i) % this.ring.length]; if (!s.sync) continue
      if (now - s.t > 600) { gl.deleteSync(s.sync); s.sync = null; continue }      // from before a pause: where it points has moved
      const st = gl.clientWaitSync(s.sync, 0, 0); if (st !== gl.ALREADY_SIGNALED && st !== gl.CONDITION_SATISFIED) continue
      gl.deleteSync(s.sync); s.sync = null
      gl.bindBuffer(gl.PIXEL_PACK_BUFFER, s.buf); gl.getBufferSubData(gl.PIXEL_PACK_BUFFER, 0, this.data); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null)
      this.take(s)
    }
    if (this.beat++ % 4 || this.rest > performance.now()) return     // collecting stops the page until the card's process answers: 2 to 5 ms, and far more when that is busy. Fifteen times a second is enough
    const s = this.ring[this.next]; if (s.sync) return
    this.next = (this.next + 1) % this.ring.length
    this.draw(depth, x, y); s.inv.copy(camera.projectionMatrixInverse); s.cam.copy(camera.matrixWorld); s.px = x; s.py = y; s.t = now
    const old = this.r.getRenderTarget(); this.r.setRenderTarget(this.rt)
    gl.bindBuffer(gl.PIXEL_PACK_BUFFER, s.buf); gl.readPixels(0, 0, W, H, gl.RGBA, gl.FLOAT, 0); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null)
    s.sync = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); this.r.setRenderTarget(old)
  }

  private take(s: Shot): void {
    const d = this.data, w = this.el.clientWidth, h = this.el.clientHeight
    this.under = s.px < 0 ? null : this.group(d, 0, s.px / w, 1 - s.py / h, s); this.underAt.x = s.px; this.underAt.y = s.py
    this.centre = this.group(d, N, 0.5, 0.5, s)
    for (let j = 1, k = 0; j < H; j++) for (let i = 0; i < W; i++, k++) {
      const z = d[(j * W + i) * 4]; if (z <= 0) { this.grid[k] = Infinity; continue }
      const v = this.v.set(((i + 0.5) / W) * 2 - 1, ((j - 0.5) / (H - 1)) * 2 - 1, z, 1).applyMatrix4(s.inv); this.grid[k] = -v.z / v.w
    }
    this.fresh = performance.now()
  }

  private world(u: number, v: number, z: number, inv: THREE.Matrix4, cam: THREE.Matrix4): Found {
    const p = this.v.set(u * 2 - 1, v * 2 - 1, z, 1).applyMatrix4(inv), w = p.w; p.set(p.x / w, p.y / w, p.z / w, 1); const distance = Math.hypot(p.x, p.y, p.z); p.applyMatrix4(cam); return { x: p.x, y: p.y, z: p.z, distance }
  }

  /** A crown is full of holes: take the middle depth of the samples that hit something, unless nearly all of them see the sky. */
  private group(d: Float32Array, at: number, u: number, v: number, s: { inv: THREE.Matrix4; cam: THREE.Matrix4 }): Found | null {
    const a: number[] = []; for (let k = 0; k < N; k++) { const z = d[(at + k) * 4]; if (z > 0) a.push(z) }
    if (a.length < 3) return null
    a.sort((p, q) => q - p); return this.world(u, v, a[Math.floor(a.length * 0.4)], s.inv, s.cam)
  }

  /** The surface under a point of the picture, right now. exact = the very pixel, for a click. */
  at(x: number, y: number, camera: THREE.PerspectiveCamera, depth: THREE.Texture | null | undefined, exact = false): Found | null {
    if (depth) {
      const gl = this.r.getContext() as WebGL2RenderingContext, d = this.data
      this.draw(depth, x, y); const old = this.r.getRenderTarget(); this.r.setRenderTarget(this.rt); gl.readPixels(0, 0, W, 1, gl.RGBA, gl.FLOAT, d); this.r.setRenderTarget(old)
      const u = x / this.el.clientWidth, v = 1 - y / this.el.clientHeight, m = { inv: camera.projectionMatrixInverse, cam: camera.matrixWorld }
      if (exact && d[0] > 0) return this.world(u, v, d[0], m.inv, m.cam)
      return this.group(d, 0, u, v, m)
    }
    const o = camera.position, p = new THREE.Vector3((x / this.el.clientWidth) * 2 - 1, 1 - (y / this.el.clientHeight) * 2, 0.5).unproject(camera).sub(o).normalize(), hit = this.space.ray(o, p); return hit
  }
}

/** The pickable that a surface point belongs to: the smallest one whose outline or box holds it. */
export function owner(list: Pickable[], p: P3): Pickable | null {
  let best: Pickable | null = null, size = Infinity
  for (const k of list) {
    let v = Infinity
    if (k.poly) {
      if (p.y < (k.y0 ?? -1e9) - 1.5 || p.y > (k.y1 ?? 1e9) + 1.5 || !near(k.poly, p.x, p.z, 1.2)) continue
      let a = 0; for (let i = 0, j = k.poly.length - 1; i < k.poly.length; j = i++) a += k.poly[j][0] * k.poly[i][1] - k.poly[i][0] * k.poly[j][1]
      v = (Math.abs(a) / 2) * Math.max(1, (k.y1 ?? 20) - (k.y0 ?? 0))
    } else {
      const b = k.box ?? (k.object ? (k.box = new THREE.Box3().setFromObject(k.object)) : null)
      if (!b || p.x < b.min.x - 0.6 || p.x > b.max.x + 0.6 || p.y < b.min.y - 1 || p.y > b.max.y + 1 || p.z < b.min.z - 0.6 || p.z > b.max.z + 0.6) continue
      v = (b.max.x - b.min.x) * (b.max.y - b.min.y) * (b.max.z - b.min.z)
    }
    if (v < size) { size = v; best = k }
  }
  return best
}

function near(q: [number, number][], x: number, z: number, r: number): boolean {
  let inside = false
  for (let i = 0, j = q.length - 1; i < q.length; j = i++) {
    const [ax, az] = q[j], [bx, bz] = q[i], ex = bx - ax, ez = bz - az
    if ((bz > z) !== (az > z) && x < ((ax - bx) * (z - bz)) / (az - bz) + bx) inside = !inside
    const t = Math.min(1, Math.max(0, ((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez || 1))); if ((x - ax - ex * t) ** 2 + (z - az - ez * t) ** 2 < r * r) return true
  }
  return inside
}
