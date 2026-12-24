// The contract between the engine and every part of the world.
// Scene axes: X east, Y up (elevation in metres), Z south. North is -Z.
import type * as THREE from 'three'

export type U<T> = { value: T }
export type Season = 'spring' | 'summer' | 'autumn' | 'winter'
export type Quality = 'low' | 'medium' | 'high' | 'ultra'

/** Uniforms shared by reference. Put these same objects into your shaders. */
export interface Globals {
  uTime: U<number>              // seconds, for wind and water
  uSunDir: U<THREE.Vector3>     // unit, towards the sun, scene axes
  uSunE: U<THREE.Color>         // direct sun irradiance at the ground, linear, after the atmosphere
  uSkyE: U<THREE.Color>         // mean sky irradiance on open ground
  uMoonDir: U<THREE.Vector3>
  uDusk: U<number>              // 0..1 low evening sun under an open sky: the first windows are lit
  uNight: U<number>             // 0 day .. 1 night (drives lamps and windows)
  uSeason: U<THREE.Vector4>     // weights: spring, summer, autumn, winter (sum 1)
  uLeaf: U<number>              // broadleaf cover: 1 full .. 0 bare
  uSnow: U<number>              // 0 none .. 1 deep on open ground
  uWet: U<number>               // 0 dry .. 1 after rain
  uWind: U<THREE.Vector3>       // direction times strength (1 = fresh breeze)
  uMove: U<number>             // pixels that something one metre away crosses per frame when it goes one metre a second. 0 when the antialiasing does not work over time
  uSharp: U<number>            // scene pixels per pixel of the finished picture: multiply texture gradients by it
  uMe: U<THREE.Vector3>        // x, z of the visitor's own figure, z = 1 while it is shown
  uFrame: U<number>            // number of the frame, 0..63, for dither patterns: shift the noise by 5.588238 * uFrame. Stands still when the antialiasing does not work over time
  uNits: U<number>              // scene value of 1 cd/m2. Raw shaders: glow = candela per square metre * uNits. ctx.shade() does this for .emissive
}

export type Surface = 'grass' | 'path' | 'road' | 'stone' | 'dirt' | 'water' | 'wood' | 'snow' | 'roof'

export interface ShadeOptions {
  snow?: number          // how readily snow settles, 0..1 (default 1, scaled by how upward the surface faces)
  wet?: number           // how much rain darkens and polishes it, 0..1 (default 1)
  visibility?: number    // strength of baked sky visibility, 0..1 (default 1)
  translucent?: number   // leaves, awnings: light through the back face, 0..1 (default 0)
  moves?: number         // how fast it moves by itself, metres per second in a fresh breeze; negative: whatever the wind does (people). Leaves (translucent) have 0.25 unless you say 0. The antialiasing needs to know
  pale?: boolean         // loses its colour by moonlight and keeps it near a lamp, as leaves do. Default: the crowns of trees (translucent up to .01). A shader may set faPale (0..1) to say how much of a pixel is leaves
  worldNormalUp?: boolean // light as if facing up (grass, small plants)
}

export interface Assets {
  /** All paths are relative to /gen/, for example 'heroes/mcgraw-tower.lod0.glb'. */
  gltf(path: string): Promise<import('three/examples/jsm/loaders/GLTFLoader.js').GLTF>
  ktx2(path: string): Promise<THREE.CompressedTexture>
  image(path: string, o?: { srgb?: boolean; repeat?: boolean; mips?: boolean }): Promise<THREE.Texture>
  bin(path: string): Promise<ArrayBuffer>
  json<T = any>(path: string): Promise<T>
  exists(path: string): Promise<boolean>
}

/** `poly` is the footprint in scene x,z (best for buildings that are not square to the axes), with y0 and y1 as its bottom and top. */
export interface Pickable { id: string; name: string; object?: THREE.Object3D; box?: THREE.Box3; poly?: [number, number][]; y0?: number; y1?: number }

export interface Ctx {
  scene: THREE.Scene
  camera: THREE.PerspectiveCamera
  renderer: THREE.WebGLRenderer
  globals: Globals
  quality: Quality
  /** URL flags, for debugging: ctx.flags.get('wire') */
  flags: URLSearchParams
  assets: Assets
  /** Adds baked light, sun shadows, snow and wetness. Call once on every material you create. Returns the same material. */
  shade<T extends THREE.Material>(m: T, o?: ShadeOptions): T
  /** Builds the shaders of something that arrives during the walk, without holding a frame. Await it before the thing is shown. */
  prepare(...o: THREE.Object3D[]): Promise<void>
  /** Ground height at a scene position, including stairs, decks and bridges once those modules register. */
  heightAt(x: number, z: number, fromY?: number): number
  surfaceAt(x: number, z: number): Surface
  /** Override or refine the ground under foot (bridges, stairs). Return null to pass. */
  /** With { base: true } the function replaces the coarse stand-in terrain wherever it returns something. */
  addGround(fn: (x: number, z: number, fromY: number) => { y: number; surface: Surface } | null, o?: { base?: boolean }): void
  /** Solid things a walker cannot pass: footprint polygons in scene x,z with a vertical range. */
  addCollider(c: { poly: [number, number][]; y0: number; y1: number }): void
  addPickable(p: Pickable): void
  on(ev: 'season' | 'time' | 'quality' | 'mode' | 'ready' | 'near', fn: (v: any) => void): void
  emit(ev: string, v?: any): void
  /** The picture settles into a photograph while nothing moves (core/still.ts). progress runs from 0 to 1, count is the number of sub-frames. Set auto = false to keep the world moving. */
  still?: { auto: boolean; active: boolean; progress: number; count: number; goal: number }
}

export interface WorldModule {
  name: string
  /** Add to ctx.scene. Resolve when the first useful picture is there; keep streaming the rest afterwards. */
  load(ctx: Ctx, progress: (f: number) => void): Promise<void>
  update?(ctx: Ctx, dt: number): void
  setQuality?(q: Quality, ctx: Ctx): void
  /** How many things are still streaming in for the current camera. Captures wait until this is 0. ctx.assets requests are counted already. */
  pending?(): number
  dispose?(ctx: Ctx): void
}
