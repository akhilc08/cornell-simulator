// The one place where everybody on the quad meets. It keeps in memory where people are at this moment, tells each page about the others, and forgets them when they leave.
// It stores nothing about anybody and writes no addresses anywhere. All settings come from the environment (see far-above-live.env.example).
import http from 'node:http'; import fs from 'node:fs'; import crypto from 'node:crypto'; import { WebSocketServer, type WebSocket } from 'ws'
import { BODY, BYE, COUNT, ENTRY, FASTEST, GONE, HELLO, PEOPLE, SAY, STATE, VERSION, read, sound, type Say } from '../web/src/net/wire.ts'
import { reachable } from './area.ts'

const E = process.env, num = (k: string, d: number) => { const v = Number(E[k]); return E[k] && Number.isFinite(v) && v >= 0 ? v : d }
const PORT = num('PORT', 8080), HOST = E.HOST ?? '0.0.0.0', WAY = E.WAY ?? '/live', ORIGINS = new Set((E.ORIGINS ?? '').split(',').map(s => s.trim()).filter(Boolean)), SECRET = E.EDGE_SECRET ?? ''
const MOST = Math.min(2000, num('MAX_PEOPLE', 600)), PER_ADDRESS = num('MAX_PER_ADDRESS', 40), DAY = num('MAX_GB_PER_DAY', 25) * 1e9, HOUR = num('MAX_GB_PER_HOUR', 8) * 1e9, IDLE = num('IDLE_MINUTES', 10) * 60e3, STATE_FILE = E.STATE_FILE ?? ''
if (!ORIGINS.size) { console.error('ORIGINS is empty: nobody could come in. Set it to the address of the page.'); process.exit(2) }
if (SECRET.length < 16 && E.OPEN !== '1') { console.error('EDGE_SECRET is missing or short: without it anybody could go round CloudFront. OPEN=1 allows that for tests.'); process.exit(2) }

// ---- how much has gone over the line. What outlives a restart: two sums, when they began, and a key of the server's own. Nothing about anybody.
/** What a message costs on the line besides its own bytes: WebSocket, TLS, TCP and IP, roughly. */
const OVER = 62
const used = { day: '', bytes: 0, hour: 0, hourBytes: 0 }; /** Signs the numbers that are given out, so that everybody is the same person after a restart. */ let KEY = crypto.randomBytes(32); { try { const j = JSON.parse(fs.readFileSync(STATE_FILE, 'utf8')); if (typeof j.day === 'string' && j.bytes >= 0 && j.hour >= 0 && j.hourBytes >= 0) Object.assign(used, { day: j.day, bytes: +j.bytes, hour: +j.hour, hourBytes: +j.hourBytes }); if (/^[0-9a-f]{64}$/.test(j.key ?? '')) KEY = Buffer.from(j.key, 'hex') } catch { /* the first time */ } }
const calendar = () => { const n = Date.now(), d = new Date(n).toISOString().slice(0, 10), h = Math.floor(n / 36e5); if (d !== used.day) { used.day = d; used.bytes = 0 } if (h !== used.hour) { used.hour = h; used.hourBytes = 0 } }
const keep = () => { if (!STATE_FILE) return; try { fs.writeFileSync(STATE_FILE + '.new', JSON.stringify({ ...used, key: KEY.toString('hex') }), { mode: 0o600 }); fs.renameSync(STATE_FILE + '.new', STATE_FILE) } catch (e) { console.error('usage not saved:', (e as Error).message) } }
/** 0 all is well, 1 and 2 fewer updates, the far people first, 3 nobody new comes in, 4 closed until the hour or the day is over. */
const thrift = () => { const s = Math.max(used.bytes / DAY, used.hourBytes / HOUR); return s < .6 ? 0 : s < .8 ? 1 : s < .92 ? 2 : s < 1 ? 3 : 4 }

// ---- people
const COLOURS = 12
/** Ticks of 100 ms between two updates: of the nearest, of those behind them, of everybody else. How many belong to the first two. */
const PLANS = [{ near: 24, every: [1, 4, 15], mid: 72 }, { near: 20, every: [1, 6, 40], mid: 56 }, { near: 14, every: [2, 10, 100], mid: 40 }, { near: 10, every: [2, 14, 200], mid: 30 }]
interface One {
  ws: WebSocket; id: number; slot: number; addr: string; here: boolean; s: Say; body: Uint8Array
  /** Grows with everything new about them. */ seq: number
  heard: number; moved: number; room: number; rise: number; /** Messages they may still send. */ words: number; wordsAt: number; odd: number; oddAt: number; oddX: number; oddZ: number; leapt: number
  /** What this page was told last about each other person: which news, and when. */ told: Uint32Array; toldId: Uint16Array; order: number[]; ranked: number; mid: number; near: number
}
const slots: (One | null)[] = Array(MOST).fill(null), byId = new Map<number, One>(), addresses = new Map<string, number>(), SALT = crypto.randomBytes(16); let open = 0, tick = 0
const token = (id: number) => crypto.createHmac('sha256', KEY).update(String(id)).digest().subarray(0, 8)
const send = (o: One, b: Uint8Array) => { o.ws.send(b, { binary: true }); const n = b.byteLength + OVER; used.bytes += n; used.hourBytes += n }
const list = (kind: number, ids: number[]) => { const b = Buffer.alloc(1 + ids.length * 2); b[0] = kind; ids.forEach((id, i) => b.writeUInt16LE(id, 1 + i * 2)); return b }

const server = http.createServer((q, r) => { const ok = q.url === '/health'; r.writeHead(ok ? 200 : 404, { 'content-type': 'text/plain', 'cache-control': 'no-store' }); r.end(ok ? 'ok' : '') })
server.headersTimeout = 8000; server.requestTimeout = 8000; server.maxHeadersCount = 64; server.maxConnections = MOST + 200
const wss = new WebSocketServer({ noServer: true, maxPayload: 64, perMessageDeflate: false, clientTracking: false })
const same = (a: string, b: string) => { const h = (s: string) => crypto.createHash('sha256').update(s).digest(); return crypto.timingSafeEqual(h(a), h(b)) }

server.on('upgrade', (q, sock, head) => {
  sock.on('error', () => {}); const no = (code: number) => { sock.end(`HTTP/1.1 ${code} ${http.STATUS_CODES[code]}\r\nConnection: close\r\nContent-Length: 0\r\n\r\n`) }
  let u: URL; try { u = new URL(q.url ?? '', 'http://x') } catch { return no(400) }
  if (u.pathname !== WAY) return no(404); if (SECRET && !same(String(q.headers['x-far-above-edge'] ?? ''), SECRET)) return no(403); if (!ORIGINS.has(String(q.headers.origin ?? ''))) return no(403); if (u.searchParams.get('v') !== String(VERSION)) return no(426)
  calendar(); if (thrift() >= 3) return no(503)
  // Who it is matters only for counting doors: the address as CloudFront saw it (nobody else can come in), mixed with a number that is new at every start, and gone when they leave.
  const via = String(q.headers['cloudfront-viewer-address'] ?? '').replace(/:\d+$/, '') || String(q.headers['x-forwarded-for'] ?? '').split(',').pop()!.trim() || sock.remoteAddress || '', addr = crypto.createHash('sha256').update(SALT).update(via).digest('base64').slice(0, 16)
  if ((addresses.get(addr) ?? 0) >= PER_ADDRESS) return no(429)
  // Whoever comes back after a break in the line is the same person as before: the key they were given says so.
  const k = u.searchParams.get('k') ?? ''; let id = 0; if (/^[0-9a-f]{20}$/.test(k)) { const b = Buffer.from(k, 'hex'), was = b.readUInt16LE(0); if (was && crypto.timingSafeEqual(b.subarray(2), token(was))) { id = was; const o = byId.get(was); if (o) { o.ws.close(BYE.moved); leave(o) } } }
  if (open >= MOST) return no(503)
  wss.handleUpgrade(q, sock, head, ws => enter(ws, addr, id))
})

function enter(ws: WebSocket, addr: string, id: number): void {
  const slot = slots.indexOf(null); if (slot < 0) return ws.close(BYE.full); if (!id) {      // looks follow from the number (others/look.ts): a newcomer gets the pullover that is rarest at the moment
    const worn = Array(COLOURS).fill(0); for (const o of byId.values()) worn[o.id % COLOURS]++; const least = Math.min(...worn), free = worn.flatMap((n, i) => n === least ? [i] : []), c = free[crypto.randomInt(free.length)]; do id = crypto.randomInt(1, Math.floor(65535 / COLOURS)) * COLOURS + c; while (byId.has(id))
  }
  const now = Date.now(), o: One = { ws, id, slot, addr, here: false, s: {} as Say, body: new Uint8Array(BODY), seq: 0, heard: now, moved: now, room: 0, rise: 0, words: 50, wordsAt: now, odd: 0, oddAt: 0, oddX: 0, oddZ: 0, leapt: 0, told: new Uint32Array(MOST), toldId: new Uint16Array(MOST), order: [], ranked: -99, mid: 0, near: 0 }
  slots[slot] = o; byId.set(id, o); open++; addresses.set(addr, (addresses.get(addr) ?? 0) + 1)
  ws.on('error', () => {}); ws.on('close', () => leave(o)); ws.on('message', (d, bin) => { if (!bin || !hear(o, d as Buffer)) { ws.close(BYE.bad); leave(o); setTimeout(() => ws.terminate(), 2000).unref() } })
  const b = Buffer.alloc(13); b[0] = HELLO; b.writeUInt16LE(id, 1); b.writeUInt16LE(open, 3); token(id).copy(b, 5); send(o, b)
}
function leave(o: One): void {
  if (slots[o.slot] !== o) return; away.delete(o); slots[o.slot] = null; byId.delete(o.id); open--; const n = addresses.get(o.addr)! - 1; if (n > 0) addresses.set(o.addr, n); else addresses.delete(o.addr); gone(o)
}
/** Everybody who knows them hears that they are away. */
const away = new Map<One, number[]>()
function gone(o: One): void { for (const v of slots) if (v && v !== o && v.told[o.slot] && v.toldId[o.slot] === o.id) { v.told[o.slot] = 0; let l = away.get(v); if (!l) away.set(v, l = []); l.push(o.id) } o.here = false }

/** One message of a page. False: this is no page of ours. */
const heard = {} as Say
function hear(o: One, d: Buffer): boolean {
  const now = Date.now(); used.bytes += 0; o.words = Math.min(50, o.words + (now - o.wordsAt) * .025) - 1; o.wordsAt = now; if (o.words < 0 || d.byteLength !== STATE || d[0] !== SAY) return false
  const v = new DataView(d.buffer, d.byteOffset, d.byteLength), s = read(v, 1, heard); if (!sound(s, d[STATE - 1])) return false
  const first = !o.here, dt = Math.max(0, now - o.heard) / 1000; o.heard = now
  // Nobody is faster than the scooter. A bad line brings many messages at once, so what counts is the way they could have gone since, up to three seconds of it.
  o.room = Math.min(FASTEST * 3, o.room + dt * FASTEST); o.rise = Math.min(24, o.rise + dt * 12); if (!reachable(s.x, s.z)) return true      // not taken; the others see them where they were
  if (!first) {
    const way = Math.hypot(s.x - o.s.x, s.z - o.s.z), up = Math.abs(s.y - o.s.y)
    if (way > o.room + .3 || up > o.rise + .6) {
      // A real page does this when its visitor is set down somewhere else. Now and then that is allowed, if they stay there: they vanish here and appear there.
      if (now - o.oddAt > 3000 || Math.hypot(s.x - o.oddX, s.z - o.oddZ) > 2.5) { o.odd = 0; o.oddAt = now; o.oddX = s.x; o.oddZ = s.z } if (++o.odd < 4 || now - o.leapt < 10000) return true; o.leapt = now; gone(o); o.room = FASTEST; o.rise = 12
    } else { o.room -= way; o.rise -= up }
  } else { o.room = FASTEST * 2; o.rise = 12 }
  o.odd = 0; const b = d.subarray(1); let still = o.body[12] === b[12]; for (let i = 2; still && i < 11; i++) if (o.body[i] !== b[i]) still = false
  o.here = true; Object.assign(o.s, s); if (still && !first && o.body[11] === b[11]) return true      // a sign of life, nothing new for anybody
  o.body.set(b); o.seq = o.seq + 1 >>> 0 || 1; o.moved = now; return true
}

// ---- ten times a second
const dist = new Float64Array(MOST), buf = Buffer.alloc(1 + MOST * ENTRY); let counted = 0
function rank(v: One): void {
  const L = v.order; L.length = 0; for (const o of slots) if (o && o !== v && o.here) { const dx = o.s.x - v.s.x, dz = o.s.z - v.s.z; dist[o.slot] = dx * dx + dz * dz; L.push(o.slot) } L.sort((a, b) => dist[a] - dist[b]); v.ranked = tick
  v.near = 0; v.mid = 0; for (const i of L) { if (dist[i] < 70 * 70) v.near++; if (dist[i] < 180 * 180) v.mid++; else break }      // how many are close enough at all to be worth it
}
function step(): void {
  tick++; const now = Date.now(); if (tick % 10 === 0) calendar(); const care = thrift(), P = PLANS[Math.min(3, care)]
  if (care > 3) { for (const o of slots) if (o) { o.ws.close(BYE.full); leave(o) } away.clear(); return }
  const full = tick % 20 === 0 && open !== counted; if (full) counted = open
  for (const v of slots) {
    if (!v) continue; if (now - v.heard > 25000) { v.ws.terminate(); leave(v); continue } if (now - v.moved > IDLE) { v.ws.close(BYE.idle); leave(v); continue }
    const g = away.get(v); if (g) { away.delete(v); if (v.ws.readyState === 1) send(v, list(GONE, g)) }
    if (full) send(v, list(COUNT, [open])); if (!v.here) continue
    const late = v.ws.bufferedAmount; if (late > 24000) { if (late > 400000) { v.ws.terminate(); leave(v) } continue }      // a line that does not keep up is not fed more
    if (tick - v.ranked >= 5) rank(v); let n = 0; const L = v.order, near = Math.min(P.near, v.near), mid = Math.min(P.mid, v.mid)
    for (let r = 0; r < L.length; r++) {
      const o = slots[L[r]]; if (!o || !o.here || o === v) continue; const i = o.slot, seen = v.toldId[i] === o.id && v.told[i]; if (seen === o.seq) continue
      const every = r < near ? P.every[0] : r < mid ? P.every[1] : P.every[2]; if (seen && (tick + i) % every) continue
      if (!seen && n > 60) continue      // a crowd arrives over a few ticks, the nearest first
      buf.writeUInt16LE(o.id, 1 + n * ENTRY); buf.set(o.body, 3 + n * ENTRY); v.told[i] = o.seq; v.toldId[i] = o.id; n++
    }
    if (n) { buf[0] = PEOPLE; send(v, Buffer.from(buf.subarray(0, 1 + n * ENTRY))) }
  }
}
let due = performance.now(), busy = 0; const beat = () => { const t = performance.now(); try { step() } catch (e) { console.error(e); process.exit(1) } busy += performance.now() - t; due = Math.max(due + 100, performance.now() + 10); setTimeout(beat, due - performance.now()) }; beat()
// Once a minute, numbers only: how many, how busy, how much went out.
let cpu = process.cpuUsage(), then = Date.now(); setInterval(() => { const c = process.cpuUsage(cpu), t = Date.now() - then; cpu = process.cpuUsage(); then = Date.now(); if (open || E.CHATTY === '1') console.log(`${open} here, ${((c.user + c.system) / t / 10).toFixed(1)} % of a core, ${(busy / t * 100).toFixed(1)} % in ticks, ${(used.hourBytes / 1e9).toFixed(3)} GB this hour, ${(used.bytes / 1e9).toFixed(3)} today, thrift ${thrift()}, ${Math.round(process.memoryUsage().rss / 1e6)} MB`); busy = 0 }, num('REPORT_SECONDS', 60) * 1000)
keep(); setInterval(keep, 20e3); const end = () => { keep(); for (const o of slots) if (o) o.ws.close(1012); setTimeout(() => process.exit(0), 300) }; process.on('SIGTERM', end); process.on('SIGINT', end)
process.on('uncaughtException', e => { console.error(e); keep(); process.exit(1) }); server.on('error', e => { console.error(e.message); process.exit(1) })
server.listen(PORT, HOST, () => console.log(`far-above-live on ${HOST}:${PORT}${WAY}, up to ${MOST} people, ${DAY / 1e9} GB a day, ${HOUR / 1e9} an hour`))
