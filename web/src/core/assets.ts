// Loading of generated assets. Every path is relative to /gen/.
import * as THREE from 'three'
import { GLTFLoader, type GLTF } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { KTX2Loader } from 'three/examples/jsm/loaders/KTX2Loader.js'
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js'
import type { Assets } from './types'

/** Files that only make a finished picture finer. They wait until the first one is on the screen, so that it comes as soon as it can. Nothing here may be awaited by a module's load(). */
const LATER = /^(tex\/w\/|tex\/.*-1024|light\/(sky|ground)\.ktx2|life\/(low\/normal|top\/)|valley\/[ac]\/|heroes[\w-]*\/.*\.lod0\.glb|trees\/quad\/.*\.qt|arch\/rooms)/
/** Of those, what nobody waits for: it comes in single file. Walls, landmarks and trees do not queue, one may be riding towards them. */
const POLITE = /^(tex\/.*-1024|light\/(sky|ground)\.ktx2|life\/(low\/normal|top\/)|valley\/[ac]\/|arch\/rooms)/

/** Read in any size, and replaced by better ones later anyway. */
const SWAPPED = /^(trees\/small\/|monuments\/bronze-.*-512\.)/

export const GEN_BASE: string = (import.meta.env.VITE_GEN_BASE as string | undefined) ?? '/gen/'

const NOTHING = new Uint8Array(0)

export class AssetStore implements Assets {
  /** Requests in flight. settle() waits for this to reach zero. */
  pending = 0
  /** How many of them only make the finished picture finer. The loading picture does not wait for these. */
  late = 0
  /** Bytes for the first picture that have really arrived, file by file as they come in. Late files do not count. */
  got = 0
  /** Only while the loading picture stands: afterwards nobody asks. */
  counting = true
  /** This page begins on a low step: smaller textures where they exist. Set once, before anything is loaded. */
  lean = false
  private halves: Promise<Record<string, 1>> | null = null
  /** gen/first/<path>: still smaller copies for the first picture alone, and how many levels each lacks. Whoever asks for one here fetches the real file behind the first picture (or has done so all along). ?first=0: without. */
  private firsts: Record<string, number> = {}
  private early = true
  async findFirsts(): Promise<void> { if (!this.lean || new URLSearchParams(location.search).get('first') === '0') return; this.firsts = await fetch(this.url('first/all.json')).then(r => r.ok && !(r.headers.get('content-type') ?? '').startsWith('text/html') ? r.json() : {}).catch(() => ({})) }
  /** Levels that the small copy lacks; 0 when there is none or its time is over. */
  small(path: string): number { return this.early ? this.firsts[path.split('?')[0]] ?? 0 : 0 }
  loaded = 0
  bytes = 0
  missing = new Set<string>()
  private gltfs = new Map<string, Promise<GLTF>>()
  private textures = new Map<string, Promise<THREE.Texture>>()
  private gltfLoader = new GLTFLoader()
  private ktx2Loader = new KTX2Loader()
  private bitmaps = new THREE.ImageBitmapLoader()
  private maxAniso: number

  private open!: () => void
  private shown = new Promise<void>(r => { this.open = r })
  private openRest!: () => void
  private walled = new Promise<void>(r => { this.openRest = r })
  /** The first picture is on the screen: the walls in view may go sharp. Everything else waits for them (wallsDone), but never longer than 25 s. */
  release(): void { this.early = false; this.open(); setTimeout(() => this.openRest(), 25000) }
  /** The walls in view are sharp: the rest may come. */
  wallsDone(): void { this.openRest() }
  /** Settles when the rest may come. */
  rest(): Promise<void> { return this.walled }
  private line: Promise<unknown> = Promise.resolve(); private queued = 0
  /** One after the other, with a breath in between for unpacking and handing over. All at once they made fifteen late frames in a row, five seconds after the start. */
  private inTurn(path: string): Promise<Response> {
    this.queued++
    const mine = this.line.then(async () => { const r = await this.get(path); return new Response(await r.arrayBuffer(), { headers: r.headers, status: r.status }) })
    this.line = mine.catch(() => {}).then(() => new Promise(r => setTimeout(r, 110))).then(() => { this.queued-- }); return mine
  }
  /** Settles when the rest may come and that queue is through, after 12 s at the latest: time for the far parts of the world. */
  async quiet(): Promise<void> { await this.walled; const t0 = performance.now(); do await new Promise(r => setTimeout(r, 300)); while (this.queued > 0 && performance.now() - t0 < 12000) }

  constructor(renderer: THREE.WebGLRenderer) {
    this.ktx2Loader.setTranscoderPath('/lib/basis/').setWorkerLimit(4).detectSupport(renderer)
    this.gltfLoader.setMeshoptDecoder(MeshoptDecoder).setKTX2Loader(this.ktx2Loader)
    this.maxAniso = Math.min(8, renderer.capabilities.getMaxAnisotropy())
  }

  url(path: string): string { return /^(https?:|data:|blob:|\/)/.test(path) ? path : GEN_BASE + path }

  private track<T>(p: Promise<T>, path = ''): Promise<T> {
    const late = LATER.test(path); this.pending++; if (late) this.late++
    return p.finally(() => { this.pending--; if (late) this.late--; this.loaded++ })
  }

  private async fetch(path: string): Promise<Response> {
    if (LATER.test(path)) await (path.startsWith('tex/w/') ? this.shown : this.walled)
    return POLITE.test(path) ? this.inTurn(path) : this.get(path)
  }
  private async get(path: string): Promise<Response> {
    if (SWAPPED.test(path) && this.small(path.replace('/./', '/'))) path = 'first/' + path.replace('/./', '/')
    // Small machines get copies without the finest level where there are any (art/materials/halve.mjs). The valley's season map shows no more than that anywhere. './' in a path: the quad trees stack these sheets, and their shaders know the size of a leaf sheet, so of those only bark is halved.
    if ((this.lean && (!path.includes('/./') || path.includes('/bark_'))) || path.startsWith('valley/s.')) { const p = path.replace('/./', '/').split('?')[0], h = await (this.halves ??= fetch(this.url('half/all.json')).then(r => r.ok && !(r.headers.get('content-type') ?? '').startsWith('text/html') ? r.json() : {}).catch(() => ({}))); if (h[p]) path = 'half/' + p }
    // The walls in view go before everything else that only makes the picture finer.
    let r = await fetch(this.url(path), { priority: /^tex\/w\//.test(path) ? 'high' : LATER.test(path) ? 'low' : 'auto' } as RequestInit)
    if (r.ok && r.body && !LATER.test(path) && this.counting) { const h = r.headers, st = r.status, count = new TransformStream<Uint8Array, Uint8Array>({ transform: (b, c) => { this.got += b.byteLength; c.enqueue(b) } }); r = new Response(r.body.pipeThrough(count), { headers: h, status: st }) }
    // A dev server or a static host may answer a missing file with the HTML page, so check for that too.
    if (!r.ok || (r.headers.get('content-type') ?? '').startsWith('text/html')) { this.missing.add(path); throw new Error(`gen/${path}: ${r.ok ? 'not found' : r.status}`) }
    return r
  }

  gltf(path: string): Promise<GLTF> {
    let p = this.gltfs.get(path)
    if (!p) {
      p = this.track((async () => {
        const buf = await (await this.fetch(path)).arrayBuffer()
        this.bytes += buf.byteLength
        const url = this.url(path)
        const g = await this.gltfLoader.parseAsync(buf, url.slice(0, url.lastIndexOf('/') + 1))
        return g
      })(), path)
      p.catch(() => this.gltfs.delete(path))
      this.gltfs.set(path, p)
    }
    return p
  }

  /** Drops the cached copy so that a streamed tile can be freed. */
  forget(path: string): void { this.gltfs.delete(path); this.textures.delete(path) }

  /** A KTX2 file that is already here. Not kept, and the caller frees it. */
  parseKtx2(buf: ArrayBuffer): Promise<THREE.CompressedTexture> { return new Promise((ok, no) => (this.ktx2Loader as any).parse(buf, ok, no)) }

  ktx2(path: string): Promise<THREE.CompressedTexture> {
    let p = this.textures.get(path) as Promise<THREE.CompressedTexture> | undefined
    if (!p) {
      p = this.track((async () => {
        const buf = await (await this.fetch(path)).arrayBuffer()
        this.bytes += buf.byteLength
        const t = await new Promise<THREE.CompressedTexture>((ok, no) => (this.ktx2Loader as any).parse(buf, ok, no))
        t.name = path
        t.anisotropy = this.maxAniso
        // Once it is on the card the page's own copy goes: on a laptop both live in the same memory.
        t.onUpdate = () => { t.onUpdate = null; t.mipmaps = t.mipmaps!.map((m: any) => ({ width: m.width, height: m.height, data: NOTHING })) as any; Object.defineProperty(t, 'needsUpdate', { configurable: true, set: () => {}, get: () => false }) }
        return t
      })(), path)
      p.catch(() => this.textures.delete(path))
      this.textures.set(path, p)
    }
    return p
  }

  /** Row 0 of the file is v = 0, the same convention as glTF and KTX2. */
  image(path: string, o: { srgb?: boolean; repeat?: boolean; mips?: boolean } = {}): Promise<THREE.Texture> {
    const key = `${path}|${+!!o.srgb}${+!!o.repeat}${+(o.mips ?? true)}`
    let p = this.textures.get(key)
    if (!p) {
      p = this.track((async () => {
        const blob = await (await this.fetch(path)).blob()
        this.bytes += blob.size
        const bmp = await createImageBitmap(blob, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' })
        const t = new THREE.Texture(bmp as any)
        t.name = path
        t.flipY = false
        t.colorSpace = o.srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace
        t.wrapS = t.wrapT = o.repeat ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping
        t.generateMipmaps = o.mips ?? true
        t.minFilter = t.generateMipmaps ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter
        t.anisotropy = t.generateMipmaps ? this.maxAniso : 1
        t.needsUpdate = true
        return t
      })(), path)
      p.catch(() => this.textures.delete(key))
      this.textures.set(key, p)
    }
    return p
  }

  bin(path: string): Promise<ArrayBuffer> {
    return this.track(this.fetch(path).then(r => r.arrayBuffer()).then(b => { this.bytes += b.byteLength; return b }), path)
  }

  json<T = any>(path: string): Promise<T> { return this.track(this.fetch(path).then(r => r.json()), path) }

  async exists(path: string): Promise<boolean> {
    try {
      const r = await fetch(this.url(path), { method: 'HEAD' })
      return r.ok && !(r.headers.get('content-type') ?? '').startsWith('text/html')
    } catch { return false }
  }
}
