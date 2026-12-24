// Banks of thrown-up snow beside shovelled walks and ploughed roads, as real shapes near the eye. Farther out the ground shader draws them.
import * as THREE from 'three'
import type { Ctx } from '../../core/types'
import type { TerrainTiles } from './tiles'
import type { SnowMesh } from './snow-worker'

/** Tiles closer than this get banks, metres. The shader (ground-material.ts) starts drawing its own where these end. */
export const BANK_REACH = 85

interface Bank { mesh: THREE.Mesh | null; state: 'wait' | 'ready' | 'none'; used: number }

export class SnowBanks {
  readonly group = new THREE.Group()
  private banks = new Map<string, Bank>()
  private worker: Worker | null = null
  private material: THREE.MeshStandardMaterial
  private grow = { value: 0 }
  private frame = 0
  private busy = 0

  constructor(private ctx: Ctx, private tiles: TerrainTiles, private noise: THREE.DataTexture, private surfUrl: (ix: number, jz: number) => string) {
    this.group.name = 'snow banks'; const g = ctx.globals
    const m = this.material = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.8, metalness: 0 }); m.name = 'snow-bank'; { const q = new THREE.Mesh(new THREE.BufferGeometry(), m); q.visible = false; q.castShadow = q.receiveShadow = true; q.name = 'snow bank shader'; this.group.add(q) }     // never drawn: lets the engine build the shader before the first snow
    m.onBeforeCompile = s => {
      Object.assign(s.uniforms, { uGrow: this.grow, uNoiseB: { value: noise }, uBSun: g.uSunDir })
      s.vertexShader = s.vertexShader.replace('void main() {', 'attribute float aUp; uniform float uGrow; varying vec3 vB; varying float vUp;\nvoid main() {')
        .replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nobjectNormal = normalize(mix(vec3(0., 1., 0.), objectNormal, uGrow));')
        .replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed.y += aUp * uGrow - (1. - uGrow) * .03; vB = position; vUp = aUp;')
      s.fragmentShader = s.fragmentShader.replace('void main() {', 'varying vec3 vB; varying float vUp; uniform sampler2D uNoiseB; uniform vec3 uBSun;\nvoid main() {')
        .replace('#include <normal_fragment_maps>', /* glsl */`
          { vec3 nW = normalize(inverseTransformDirection(normal, viewMatrix)); float D = length(vViewPosition), f = 1. - smoothstep(6., 28., D);
            vec2 p = vB.xz * 1.9 + nW.xz * .23 + vec2(vUp * 1.7, -vUp * 1.3); vec4 a = texture2D(uNoiseB, p), b = texture2D(uNoiseB, vB.xz * .31 + vUp);
            vec2 e = vec2(texture2D(uNoiseB, p + vec2(.012, 0.)).b - a.b, texture2D(uNoiseB, p + vec2(0., .012)).b - a.b) * 5.5 + (vec2(texture2D(uNoiseB, p * 3.1 + vec2(.02, 0.)).r, texture2D(uNoiseB, p * 3.1 + vec2(0., .02)).r) - texture2D(uNoiseB, p * 3.1).r) * 2.2;
            float rise = smoothstep(.004, .10, vUp); nW = normalize(mix(vec3(0., 1., 0.), nW, .25 + .75 * rise) - vec3(e.x, 0., e.y) * .42 * f * rise);      /* its foot melts into the snow that lies there */
            normal = normalize((viewMatrix * vec4(nW, 0.)).xyz);
            // Clean on top; grit, salt and a little soil towards the foot.
            float foot = 1. - smoothstep(.015, .11, vUp); vec3 c = mix(vec3(.82, .85, .895), vec3(.83, .86, .905) * (.97 + .06 * b.r), rise); c = mix(c, vec3(.42, .40, .37), foot * (.03 + .26 * smoothstep(.45, .85, a.r)) * rise); c = mix(c, vec3(.30, .27, .23), smoothstep(.80, .97, b.b * .6 + a.a * .4) * .08 * rise);
            diffuseColor.rgb = c; roughnessFactor = .78; }
          #include <normal_fragment_maps>`)
    }
    m.customProgramCacheKey = () => 'snow-bank'
    ctx.shade(m, { snow: 0, wet: 0 })
  }

  private start(): Worker {
    const w = new Worker(new URL('./snow-worker.ts', import.meta.url), { type: 'module' })
    w.onmessage = (e: MessageEvent<SnowMesh & { error?: string }>) => {
      this.busy--; const b = this.banks.get(e.data.id); if (!b) return
      if (e.data.error || !e.data.idx.length) { if (e.data.error) console.warn('[terrain] snow', e.data.error); b.state = 'none'; return }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(e.data.pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(e.data.nor, 3)); g.setAttribute('aUp', new THREE.BufferAttribute(e.data.up, 1)); g.setIndex(new THREE.BufferAttribute(e.data.idx, 1)); g.computeBoundingSphere()
      const m = new THREE.Mesh(g, this.material); m.name = 'snow bank ' + e.data.id; m.castShadow = m.receiveShadow = true; m.matrixAutoUpdate = false; b.mesh = m; b.state = 'ready'; this.group.add(m)
    }
    w.onerror = e => { this.busy = 0; console.warn('[terrain] snow worker', e.message) }
    return w
  }

  update(eye: THREE.Vector3): void {
    this.frame++; const snow = this.ctx.globals.uSnow.value, on = snow > 0.12 && this.ctx.quality !== 'low'
    this.group.visible = on; if (!on) return
    this.grow.value = THREE.MathUtils.smoothstep(snow, 0.12, 0.85)
    const R = BANK_REACH, a = Math.floor((eye.x - R + 1500) / 125), b = Math.floor((eye.x + R + 1500) / 125), c = Math.floor((eye.z - R + 1500) / 125), d = Math.floor((eye.z + R + 1500) / 125)
    for (let jz = Math.max(0, c); jz <= Math.min(23, d); jz++) for (let ix = Math.max(0, a); ix <= Math.min(27, b); ix++) {
      const dx = Math.max(-1500 + ix * 125 - eye.x, 0, eye.x + 1500 - (ix + 1) * 125), dz = Math.max(-1500 + jz * 125 - eye.z, 0, eye.z + 1500 - (jz + 1) * 125); if (Math.hypot(dx, dz) > R) continue
      const id = `${ix}_${jz}`; let k = this.banks.get(id)
      if (!k) {
        if (this.busy > 1) continue
        const src = this.tiles.triangles(ix, jz); if (!src) continue
        k = { mesh: null, state: 'wait', used: this.frame }; this.banks.set(id, k); this.busy++
        const noise = new Uint8Array(this.noise.image.data as Uint8Array); this.worker ??= this.start()
        this.worker.postMessage({ id, url: this.surfUrl(ix, jz), x0: -1500 + ix * 125, z0: -1500 + jz * 125, pos: src.pos, idx: src.idx, noise, step: 0.12 }, [src.pos.buffer, src.idx.buffer, noise.buffer])
      }
      k.used = this.frame
    }
    if (this.frame % 97 === 0) for (const [id, k] of this.banks) if (this.frame - k.used > 600 && k.state !== 'wait') { if (k.mesh) { this.group.remove(k.mesh); k.mesh.geometry.dispose() } this.banks.delete(id) }
  }
  pending(): number { return this.group.visible ? this.busy : 0 }
  dispose(): void { this.worker?.terminate() }
}
