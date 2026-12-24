// Files of the world lie in packs (w/*.bin). Everything the game asks for under gen/, data/ or lib/ is answered from them.
// window.PACKS = { p: [[name, bytes], ...], f: { path: [pack, from, length, type, size in the page, kind, size inside] } }, window.WORKERS = { file: source } (files.js)
{
  const { p: packs, f: files } = window.PACKS, page = document.baseURI, real = window.fetch.bind(window), held = new Map()
  const key = u => { let s; try { s = new URL(u, page).pathname } catch { s = String(u).split(/[?#]/)[0] } const m = /\/((?:gen|data|lib)\/.*)$/.exec(decodeURIComponent(s)); return m ? m[1].replace(/\/(?:\.\/)+/g, '/') : null }
  const open = (i, priority) => {
    let h = held.get(i)
    if (!h) {
      const [name, size] = packs[i], buf = new Uint8Array(size); let at = 0, waiting = []
      const wake = e => { waiting = waiting.filter(w => { if (e) w.no(e); else if (at >= w.end) w.ok(); else return true }) }
      h = { buf, used: 0, done: false, until: end => new Promise((ok, no) => { if (at >= end) ok(); else waiting.push({ end, ok, no }) }) }
      const load = async tries => {
        try {
          const r = await real(new URL(name, page).href, { priority }); if (!r.ok) throw new Error(name + ': ' + r.status)
          const rd = r.body.getReader(); let n = 0; for (;;) { const { done, value } = await rd.read(); if (done) break; if (n + value.length > size) throw new Error(name + ': too long'); buf.set(value, n); n += value.length; if (n > at) { at = n; wake() } }
          if (n !== size) throw new Error(name + ': ended early'); h.done = true
        } catch (e) { if (tries) { await new Promise(r => setTimeout(r, 1200)); return load(tries - 1) } held.delete(i); wake(e) }
      }
      held.set(i, h); void load(2)
    }
    h.used = performance.now(); return h
  }
  // A pack that nobody asked for in a while goes; the browser's own cache still has it.
  setInterval(() => { const t = performance.now(); for (const [i, h] of held) if (h.done && t - h.used > 15000) held.delete(i) }, 5000)
  const Plain = window.Worker, crew = [], jobs = new Map(); let count = 0
  const unpack = (b, kind, inner) => new Promise((ok, no) => {
    if (!crew.length) for (let i = 0; i < 2; i++) { const u = URL.createObjectURL(new Blob([window.UNPACK], { type: 'text/javascript' })), w = new Plain(u); w.onmessage = e => { const j = jobs.get(e.data.n); jobs.delete(e.data.n); e.data.error ? j.no(new Error(e.data.error)) : j.ok(e.data.b) }; w.onerror = e => { for (const [n, j] of jobs) { jobs.delete(n); j.no(new Error('unpacking: ' + e.message)) } }; crew.push(w) }
    const n = ++count; jobs.set(n, { ok, no }); crew[n % crew.length].postMessage({ n, b, kind, inner }, [b])
  })
  const take = async (k, priority) => { const f = files[k]; if (!f) return null; const h = open(f[0], priority); await h.until(f[1] + f[2]); h.used = performance.now(); const b = h.buf.slice(f[1], f[1] + f[2]).buffer; return f[5] ? unpack(b, f[5], f[6]) : b }
  const none = () => new Response('not here', { status: 404, headers: { 'content-type': 'text/plain' } })
  // Pictures inside a model come as blob: addresses, and the page's rules may forbid fetching those: they are answered from memory.
  const blobs = new Map(), make = URL.createObjectURL.bind(URL), revoke = URL.revokeObjectURL.bind(URL)
  URL.createObjectURL = b => { const u = make(b); if (b instanceof Blob) blobs.set(u, b); return u }
  URL.revokeObjectURL = u => { blobs.delete(u); revoke(u) }
  window.fetch = async (what, init) => {
    const u = what instanceof Request ? what.url : String(what)
    if (u.startsWith('data:')) { const c = u.indexOf(','), b = u.slice(0, c).endsWith(';base64') ? Uint8Array.from(atob(u.slice(c + 1)), x => x.charCodeAt(0)) : new TextEncoder().encode(decodeURIComponent(u.slice(c + 1))); return new Response(b, { headers: { 'content-type': u.slice(5, c).split(';')[0] || 'text/plain' } }) }
    const own = blobs.get(u); if (own) return new Response(own, { headers: { 'content-type': own.type || 'application/octet-stream' } })
    const k = /^blob:/.test(u) ? null : key(u); if (!k) return real(what, init)
    const f = files[k]; if (!f) { (window.ABSENT ??= new Set()).add(k); return none() }
    const headers = { 'content-type': f[3], 'content-length': String(f[4] ?? f[2]) }; if (init?.method === 'HEAD') return new Response(null, { headers })
    return new Response(await take(k, init?.priority), { headers })
  }
  // Workers start from their source, and ask the page for files.
  const front = `{ let port, n = 0; const want = new Map(), early = [], first = e => { if (!e.data || !e.data.farPort) return; e.stopImmediatePropagation(); removeEventListener('message', first); port = e.data.farPort; port.onmessage = m => { const w = want.get(m.data.n); want.delete(m.data.n); w(m.data.b ? new Response(m.data.b, { headers: { 'content-type': m.data.t } }) : new Response('not here', { status: 404 })) }; for (const m of early) port.postMessage(m) }
    addEventListener('message', first); self.fetch = u => new Promise(ok => { const m = { n: ++n, u: typeof u === 'string' ? u : u.url || u.href }; want.set(m.n, ok); port ? port.postMessage(m) : early.push(m) }) }\n`
  window.Worker = class extends Plain {
    constructor(u, o) {
      const src = window.WORKERS[String(u).split(/[?#]/)[0].split('/').pop()]; if (!src || String(u).startsWith('blob:')) { super(u, o); return }
      const b = URL.createObjectURL(new Blob([front, src], { type: 'text/javascript' })); super(b) /* plain, not a module: a frame without an origin refuses module workers from blobs */; setTimeout(() => URL.revokeObjectURL(b), 60000)
      const c = new MessageChannel(); c.port1.onmessage = async m => { const { n, u } = m.data, k = key(u); let b = null; try { b = k && await take(k) } catch (e) { console.warn(String(e)) } if (!b && k) (window.ABSENT ??= new Set()).add(k); c.port1.postMessage({ n, b, t: k && files[k]?.[3] }, b ? [b] : []) }
      this.postMessage({ farPort: c.port2 }, [c.port2])
    }
  }
}
