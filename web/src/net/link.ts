// The line to the others. It says where the visitor is, hears where the others are, and is silent about everything that goes wrong: without a server the game is what it always was.
import { address } from './address'
import { company } from './company'
import { Play } from './play'
import { BODY, BYE, COUNT, ENTRY, GONE, HELLO, PEOPLE, SAY, STATE, VERSION, read, write, type Say } from './wire'

/** Ten times a second on the way, now and then at rest. */
const OFTEN = 100, REST = 10000
/** Away from the keys this long, or the page out of sight: the line closes. The next key or look opens it again. */
const IDLE = 4 * 60e3, HIDDEN = 5000, PATIENCE = 9000

export class Link {
  people = new Map<number, Play>()
  /** For the tests. */ stats = { up: 0, down: 0, opened: 0 }
  private ws: WebSocket | null = null; private key = ''; private tries = 0; private timer = 0; private said = { ...NOTHING }; private at = -1e9; private last = -1e9; private input = performance.now(); private asleep = false; private live = false; private hide = 0; private stir = 0; private broke = 0; private old = new Set<number>(); private since = 0
  private out = new DataView(new ArrayBuffer(STATE)); private s = {} as Say
  static make(me: () => Say | null): Link | null { const url = address(); return url ? new Link(url, me) : null }

  private constructor(private url: string, private me: () => Say | null) {
    const woke = () => { this.input = performance.now(); if (this.asleep && !document.hidden) { this.asleep = false; this.tries = 0; this.again(0) } }
    for (const e of ['keydown', 'pointerdown', 'pointermove', 'wheel', 'touchstart']) addEventListener(e, woke, { passive: true, capture: true })
    document.addEventListener('visibilitychange', () => { clearTimeout(this.hide); if (document.hidden) this.hide = window.setTimeout(() => this.sleep(), HIDDEN); else woke() })
    addEventListener('pagehide', () => this.ws?.close()); if (document.hidden) this.asleep = true; else this.again(0)
  }
  private sleep(): void { this.asleep = true; clearTimeout(this.timer); this.ws?.close(); this.lost(); this.forget() }
  /** A short break in the line, or a server that starts anew, should not be seen: the others stand for a moment, and whoever is still there goes on. */
  private lost(): void { this.ws = null; if (this.live) this.broke = performance.now(); this.live = false }
  private forget(): void { this.people.clear(); this.old.clear(); company.count = 0; this.broke = 0 }
  private again(ms: number): void { clearTimeout(this.timer); if (!this.ws) this.timer = window.setTimeout(() => this.open(), ms) }

  private open(): void {
    if (this.ws || this.asleep) return; let ws: WebSocket; try { ws = new WebSocket(`${this.url}?v=${VERSION}${this.key ? '&k=' + this.key : ''}`) } catch { return }
    this.ws = ws; ws.binaryType = 'arraybuffer'; const slow = setTimeout(() => { if (this.ws === ws && !this.live) ws.close() }, 12000)
    ws.onmessage = e => { if (this.ws === ws && e.data instanceof ArrayBuffer) this.hear(new DataView(e.data)) }
    ws.onclose = e => {
      clearTimeout(slow); if (this.ws !== ws) return; const was = this.live; this.lost(); if (e.code === BYE.idle || e.code === BYE.moved) { this.asleep = true; return }
      // Everybody finds back within seconds after a restart, but not all in the same instant. Where there is no server, or no room, it asks more and more rarely.
      if (was) this.tries = 0; const n = this.tries++; this.again(e.code === BYE.full ? 6e4 + Math.random() * 6e4 : Math.min(18e4, 700 * 1.9 ** n) * (.6 + Math.random() * .8))
    }
  }

  private hear(b: DataView): void {
    this.stats.down += b.byteLength; const now = performance.now(), kind = b.byteLength ? b.getUint8(0) : 0
    if (kind === HELLO && b.byteLength === 13) { this.live = true; this.broke = 0; this.since = now; this.old = new Set(this.people.keys()); this.stats.opened++; this.tries = Math.min(this.tries, 1); company.count = b.getUint16(3, true); let k = ''; for (const i of [1, 2, 5, 6, 7, 8, 9, 10, 11, 12]) k += b.getUint8(i).toString(16).padStart(2, '0'); this.key = k; this.at = this.last = -1e9 }
    else if (kind === PEOPLE) for (let o = 1; o + ENTRY <= b.byteLength; o += ENTRY) { const id = b.getUint16(o, true); let p = this.people.get(id); if (!p) this.people.set(id, p = new Play()); this.old.delete(id); p.push(read(b, o + ENTRY - BODY, this.s), now) }
    else if (kind === GONE) for (let o = 1; o + 2 <= b.byteLength; o += 2) this.people.delete(b.getUint16(o, true))
    else if (kind === COUNT && b.byteLength === 3) company.count = b.getUint16(1, true)
  }

  /** Once a frame: says what there is to say. */
  tick(): void {
    const now = performance.now(); if (this.broke && now - this.broke > PATIENCE) this.forget(); if (this.old.size && now - this.since > 3500) { for (const id of this.old) this.people.delete(id); this.old.clear() }
    if (now - this.input > IDLE && !this.asleep) { this.sleep(); return }
    const ws = this.ws; if (!ws || !this.live || ws.readyState !== 1 || now - this.at < OFTEN / 2) return
    const s = this.me(), o = this.said; if (!s) { if (now - this.last > REST && this.at > -1e8) { this.last = now; this.put(ws, o, now) } return }      // in the air above it all: the others keep the last place they knew
    const news = s.pose !== o.pose || s.wave !== o.wave || (Math.abs(s.v) > .06) !== (Math.abs(o.v) > .06), moved = Math.abs(s.x - o.x) + Math.abs(s.z - o.z) > .012 || Math.abs(s.y - o.y) > .03 || Math.abs(Math.atan2(Math.sin(s.yaw - o.yaw), Math.cos(s.yaw - o.yaw))) > .05
    if (moved || news) this.stir = now      // and a little longer, so that the place where somebody stops is surely known
    if (!news && now - this.at < (now - this.stir < 700 ? OFTEN - 6 : REST)) return
    Object.assign(o, s); this.at = this.last = now; this.put(ws, o, now)
  }
  private put(ws: WebSocket, s: Say, now: number): void { if (ws.bufferedAmount > 4000) return; s.t = Math.round(now) & 65535; this.out.setUint8(0, SAY); write(this.out, 1, s); ws.send(this.out.buffer as ArrayBuffer); this.stats.up += STATE }
}
const NOTHING: Say = { t: 0, x: 0, y: 0, z: 0, yaw: 0, v: 0, pose: 0, wave: false }
