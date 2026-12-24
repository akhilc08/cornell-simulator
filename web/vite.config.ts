import { defineConfig, type Plugin } from 'vite'
import fs from 'node:fs'
import path from 'node:path'

const here = import.meta.dirname
const GEN = path.join(here, 'public/gen')
// Decoder binaries come straight from the three package, the sky tables from the atmosphere and cloud packages.
const LIBS: Record<string, string> = {
  '/lib/basis/': path.join(here, 'node_modules/three/examples/jsm/libs/basis'),
  '/lib/atmosphere/': path.join(here, 'node_modules/@takram/three-atmosphere/assets'),
  '/lib/clouds/': path.join(here, 'node_modules/@takram/three-clouds/assets'),
  '/lib/geospatial/': path.join(here, 'node_modules/@takram/three-geospatial/assets'),
}
const TYPES: Record<string, string> = {
  '.json': 'application/json', '.glb': 'model/gltf-binary', '.gltf': 'model/gltf+json', '.bin': 'application/octet-stream', '.ktx2': 'image/ktx2',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.avif': 'image/avif', '.hdr': 'application/octet-stream', '.exr': 'application/octet-stream',
  '.js': 'text/javascript', '.wasm': 'application/wasm', '.mp3': 'audio/mpeg', '.ogg': 'audio/ogg', '.wav': 'audio/wav', '.m4a': 'audio/mp4', '.opus': 'audio/ogg',
}

/** Serves generated assets straight from disk: new files appear at once, missing ones are a real 404, and nothing under gen is watched. */
function gen(): Plugin {
  const serve = (root: string, prefix: string) => (req: any, res: any, next: () => void) => {
    const url = decodeURIComponent((req.url ?? '').split('?')[0])
    if (!url.startsWith(prefix)) return next()
    const file = path.join(root, path.normalize(url.slice(prefix.length)))
    if (!file.startsWith(root)) { res.statusCode = 403; return res.end() }
    fs.stat(file, (err, st) => {
      if (err || !st.isFile()) { res.statusCode = 404; res.setHeader('content-type', 'text/plain'); return res.end('not found: ' + url) }
      const tag = `"${st.size.toString(36)}-${Math.round(st.mtimeMs).toString(36)}"`
      res.setHeader('etag', tag); res.setHeader('cache-control', 'no-cache'); res.setHeader('accept-ranges', 'bytes')
      res.setHeader('content-type', TYPES[path.extname(file).toLowerCase()] ?? 'application/octet-stream')
      if (req.headers['if-none-match'] === tag) { res.statusCode = 304; return res.end() }
      let start = 0, end = st.size - 1
      const m = /^bytes=(\d*)-(\d*)$/.exec(req.headers.range ?? '')
      if (m && (m[1] || m[2])) {
        if (m[1]) { start = +m[1]; if (m[2]) end = Math.min(end, +m[2]) } else start = Math.max(0, st.size - +m[2])
        if (start > end) { res.statusCode = 416; res.setHeader('content-range', `bytes */${st.size}`); return res.end() }
        res.statusCode = 206; res.setHeader('content-range', `bytes ${start}-${end}/${st.size}`)
      }
      res.setHeader('content-length', String(st.size ? end - start + 1 : 0))
      if (req.method === 'HEAD' || !st.size) return res.end()
      const s = fs.createReadStream(file, { start, end }); s.on('error', () => res.destroy()); res.on('close', () => s.destroy()); s.pipe(res)
    })
  }
  const add = (mw: any) => {
    mw.use(serve(GEN, '/gen/'))
    mw.use(serve(path.join(here, 'public/data'), '/data/'))
    for (const [p, dir] of Object.entries(LIBS)) mw.use(serve(dir, p))
  }
  return {
    name: 'far-above-gen',
    configureServer(s) {
      add(s.middlewares)
      // With HMR off Vite does not notice files that match import.meta.glob coming and going. Do it here.
      const refresh = (f: string) => {
        if (!/\/src\/(world|ui)\//.test(f)) return
        for (const m of s.environments.client.moduleGraph.getModulesByFile(path.join(here, 'src/main.ts')) ?? []) s.environments.client.moduleGraph.invalidateModule(m)
      }
      s.watcher.on('add', refresh); s.watcher.on('unlink', refresh)
    },
    configurePreviewServer(s) { add(s.middlewares) },
    generateBundle() {
      this.emitFile({ type: 'asset', fileName: 'credits.html', source: fs.readFileSync(path.join(here, 'credits.html')) })
      this.emitFile({ type: 'asset', fileName: 'licences.txt', source: fs.readFileSync(path.join(here, 'licences.txt')) })
      for (const [p, dir] of Object.entries(LIBS)) {
        if (!fs.existsSync(dir)) continue
        for (const f of fs.readdirSync(dir)) {
          const full = path.join(dir, f)
          if (!fs.statSync(full).isFile() || /\.(exr|md)$/i.test(f)) continue
          this.emitFile({ type: 'asset', fileName: p.slice(1) + f, source: fs.readFileSync(full) })
        }
      }
    },
  }
}

export default defineConfig({
  root: here,
  // Everything is native ES modules, so nothing needs pre-bundling. Without the optimiser a new import never invalidates a page someone else has open.
  optimizeDeps: { noDiscovery: true, include: [] },
  server: { host: '127.0.0.1', port: 5173, strictPort: true, hmr: false, fs: { allow: [path.join(here, '..')] }, watch: { ignored: ['**/public/gen/**', '**/dist/**', '**/data/**'] } },
  preview: { host: '127.0.0.1', port: 5174 },
  build: { target: 'es2022', sourcemap: false, chunkSizeWarningLimit: 4000, assetsInlineLimit: 0, copyPublicDir: false },
  plugins: [gen()],
})
