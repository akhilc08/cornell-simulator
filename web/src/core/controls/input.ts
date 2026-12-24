// Hands: mouse, trackpad, touch and movement keys, turned into a few plain gestures. The modes (fly, walk) decide what they mean.
import { clamp } from './rig'

export interface Ptr { id: number; touch: boolean; x: number; y: number; x0: number; y0: number; t0: number; t: number; dx: number; dy: number; turn: boolean; moved: boolean; button: number }
export interface Tap { x: number; y: number; button: number; touch: boolean; locked: boolean; double: boolean }

export interface Hands {
  down(p: Ptr, all: Ptr[]): void
  move(p: Ptr, all: Ptr[]): void
  up(p: Ptr, all: Ptr[]): void
  /** Mouse movement while the pointer is locked, pixels. */
  look(dx: number, dy: number): void
  /** Wheel, two-finger scroll or pinch. dz is the natural logarithm of the zoom factor, positive goes in. dx is a sideways swipe in pixels. */
  wheel(x: number, y: number, dz: number, dx: number, pinch: boolean): void
  /** Two-finger twist on a trackpad (Safari), radians clockwise. */
  twist(x: number, y: number, a: number): void
}

const MOVES = new Set(['KeyW', 'KeyA', 'KeyS', 'KeyD', 'KeyQ', 'KeyE', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'PageUp', 'PageDown', 'ShiftLeft', 'ShiftRight'])

export class Input {
  hands: Hands | null = null
  enabled = true
  locked = false
  /** Where the pointer last was over the picture, in CSS pixels, and when it moved. */
  pointer = { x: -1, y: -1, t: -1e9, over: false }
  /** Called for every deliberate act of the visitor, before the act is passed on. */
  onAct: (what: 'key' | 'press' | 'wheel' | 'look') => void = () => {}
  onTap: (t: Tap) => void = () => {}
  onJump: () => void = () => {}
  onRide: () => void = () => {}
  /** E belongs to the scooter while walking; in the air it means up. */
  walking = false
  private keys = new Set<string>()
  /** Movement keys that are down, whether they count at the moment or not: somebody may lean on W before the world is there. */
  private down1 = new Set<string>()
  private ptrs = new Map<number, Ptr>()
  private wheelT = -1e9; private wheelAxis: 'x' | 'y' | null = null; private wheelDead = false; private wheelSum = { x: 0, y: 0 }
  private skipLook = 0
  private tapT = -1e9; private tapX = 0; private tapY = 0
  private off: (() => void)[] = []

  constructor(private el: HTMLElement) {
    const on = (t: EventTarget, ev: string, fn: (e: any) => void, o: AddEventListenerOptions = {}) => { t.addEventListener(ev, fn, o); this.off.push(() => t.removeEventListener(ev, fn, o)) }
    on(el, 'pointerdown', e => this.down(e)); on(el, 'pointermove', e => this.move(e)); on(el, 'pointerup', e => this.up(e)); on(el, 'pointercancel', e => this.up(e, true)); on(el, 'lostpointercapture', e => this.up(e, true))
    on(el, 'pointerleave', () => { this.pointer.over = false })
    on(el, 'contextmenu', e => e.preventDefault()); on(el, 'dragstart', e => e.preventDefault())
    on(el, 'wheel', e => this.wheel(e), { passive: false })
    // iOS: stop the page from scrolling, zooming or selecting under the fingers.
    on(el, 'touchstart', e => { if (e.cancelable) e.preventDefault() }, { passive: false }); on(el, 'touchmove', e => { if (e.cancelable) e.preventDefault() }, { passive: false })
    let gs = 1, gr = 0
    on(el, 'gesturestart', e => { e.preventDefault(); gs = e.scale; gr = e.rotation }, { passive: false })
    on(el, 'gesturechange', e => {
      e.preventDefault(); if (!this.enabled || [...this.ptrs.values()].some(p => p.touch)) return
      const r = el.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top, dz = Math.log(e.scale / gs), a = ((e.rotation - gr) * Math.PI) / 180; gs = e.scale; gr = e.rotation
      this.onAct('wheel'); this.hands?.wheel(x, y, dz, 0, true); if (Math.abs(a) > 0.0005) this.hands?.twist(x, y, a)
    }, { passive: false })
    on(el, 'gestureend', e => e.preventDefault(), { passive: false })
    on(window, 'keydown', e => this.key(e, true)); on(window, 'keyup', e => this.key(e, false))
    on(window, 'blur', () => { this.down1.clear(); this.release() }); on(document, 'visibilitychange', () => { if (document.hidden) this.release() })
    on(document, 'pointerlockchange', () => { this.locked = document.pointerLockElement === el; this.skipLook = 2; if (this.locked) for (const p of [...this.ptrs.values()]) this.drop(p) })
    on(document, 'mousemove', e => { if (!this.locked || !this.enabled) return; if (this.skipLook > 0) { this.skipLook--; return } if (Math.abs(e.movementX) > 400 || Math.abs(e.movementY) > 400) return; if (e.movementX || e.movementY) { this.onAct('look'); this.hands?.look(e.movementX, e.movementY) } })
  }
  dispose(): void { this.off.forEach(f => f()); this.off = [] }

  /** Forgets everything that is held down. */
  release(): void { this.keys.clear(); for (const p of [...this.ptrs.values()]) this.drop(p) }
  setEnabled(on: boolean): void { this.enabled = on; if (on) for (const c of this.down1) this.keys.add(c); if (!on) { this.release(); if (this.locked) document.exitPointerLock?.() } }
  /** A glide is starting: whatever still rolls out of the trackpad belongs to the gesture before and must not stop it. */
  settleWheel(): void { this.wheelDead = true }
  /** After landing or lifting off by scrolling: the same swipe, or an eager second one, should not go on into the next thing. */
  pauseWheel(ms: number): void { this.wheelDead = true; this.wheelHold = performance.now() + ms }
  private wheelHold = 0

  async lock(): Promise<boolean> {
    if (this.locked) return true
    if (!this.el.requestPointerLock) return false
    try { await (this.el.requestPointerLock as any)(); return true } catch { return false }
  }
  unlock(): void { if (this.locked) document.exitPointerLock() }

  held(c: string): boolean { return this.keys.has(c) }
  /** What the keys ask for: right, forward, up, turn right, each -1..1, and running. */
  axes(): { x: number; z: number; y: number; turn: number; run: boolean; any: boolean } {
    const k = (a: string, b = '') => (this.keys.has(a) || this.keys.has(b) ? 1 : 0)
    const x = k('KeyD') - k('KeyA'), z = k('KeyW', 'ArrowUp') - k('KeyS', 'ArrowDown'), y = k('KeyE', 'PageUp') - k('KeyQ', 'PageDown'), turn = k('ArrowRight') - k('ArrowLeft')
    return { x, z, y, turn, run: this.keys.has('ShiftLeft') || this.keys.has('ShiftRight'), any: !!(x || z || y || turn) }
  }
  get dragging(): boolean { return this.ptrs.size > 0 }

  private key(e: KeyboardEvent, down: boolean): void {
    if (e.code === 'Space' && !/^(INPUT|TEXTAREA)$/.test((e.target as HTMLElement | null)?.tagName ?? '')) { e.preventDefault(); if (down && !e.repeat && this.enabled) this.onJump(); return }     // never the button that has the focus
    if (e.code === 'KeyE' && this.walking) { if (down && !e.repeat && this.enabled && !e.metaKey && !e.ctrlKey && !e.altKey && !/^(INPUT|TEXTAREA)$/.test((e.target as HTMLElement | null)?.tagName ?? '')) this.onRide(); return }
    if (!down) { this.keys.delete(e.code); this.down1.delete(e.code); if (e.key === 'Meta' || e.key === 'Control') { this.keys.clear(); this.down1.clear() } return }
    if (MOVES.has(e.code) && !e.metaKey && !e.ctrlKey && !e.altKey && !/^(INPUT|TEXTAREA|SELECT)$/.test((e.target as HTMLElement | null)?.tagName ?? '')) this.down1.add(e.code)
    if (!MOVES.has(e.code) || !this.enabled || e.metaKey || e.ctrlKey || e.altKey) return
    const t = e.target as HTMLElement | null; if (t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))) return
    if (!e.code.startsWith('Shift')) e.preventDefault()
    if (this.keys.has(e.code)) return               // a key held since before the world was there counts from its first repeat
    this.keys.add(e.code); if (!e.code.startsWith('Shift')) this.onAct('key')
  }

  private at(e: { clientX: number; clientY: number }): { x: number; y: number } { const r = this.el.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top } }

  private down(e: PointerEvent): void {
    const { x, y } = this.at(e); this.pointer = { x, y, t: e.timeStamp, over: true }; this.wheelDead = true
    if (!this.enabled) return
    ;(document.activeElement as HTMLElement | null)?.blur?.()
    if (this.locked) { if (e.button === 0) this.onTap({ x: this.el.clientWidth / 2, y: this.el.clientHeight / 2, button: 0, touch: false, locked: true, double: false }); return }
    const touch = e.pointerType === 'touch', p: Ptr = { id: e.pointerId, touch, x, y, x0: x, y0: y, t0: e.timeStamp, t: e.timeStamp, dx: 0, dy: 0, turn: !touch && (e.button !== 0 || e.ctrlKey || e.shiftKey || e.altKey || e.metaKey), moved: false, button: e.button }
    if (!touch && this.ptrs.size) return
    this.ptrs.set(p.id, p); try { this.el.setPointerCapture(e.pointerId) } catch { /* already gone */ }
    this.onAct('press'); this.hands?.down(p, [...this.ptrs.values()])
  }

  private move(e: PointerEvent): void {
    const { x, y } = this.at(e); if (!this.locked) { this.pointer.x = x; this.pointer.y = y; this.pointer.t = e.timeStamp; this.pointer.over = true }
    const p = this.ptrs.get(e.pointerId); if (!p || !this.enabled) return
    p.dx = x - p.x; p.dy = y - p.y; p.x = x; p.y = y; p.t = e.timeStamp
    if (!p.moved && Math.hypot(x - p.x0, y - p.y0) > (p.touch ? 9 : 4)) p.moved = true
    if (p.dx || p.dy) this.hands?.move(p, [...this.ptrs.values()])
  }

  private up(e: PointerEvent, cancelled = false): void {
    const p = this.ptrs.get(e.pointerId); if (!p) return
    const alone = this.ptrs.size === 1; p.t = e.timeStamp; this.drop(p)
    if (cancelled || p.moved || !alone || e.timeStamp - p.t0 > 400) return
    const double = e.timeStamp - this.tapT < 330 && Math.hypot(p.x - this.tapX, p.y - this.tapY) < 28; this.tapT = double ? -1e9 : e.timeStamp; this.tapX = p.x; this.tapY = p.y
    this.onTap({ x: p.x, y: p.y, button: p.button, touch: p.touch, locked: false, double })
  }

  private drop(p: Ptr): void { this.ptrs.delete(p.id); this.hands?.up(p, [...this.ptrs.values()]) }

  private wheel(e: WheelEvent): void {
    e.preventDefault(); if (!this.enabled) return
    const gap = e.timeStamp - this.wheelT; this.wheelT = e.timeStamp
    if (gap > 160) { this.wheelAxis = null; this.wheelSum.x = this.wheelSum.y = 0; this.wheelDead = false }
    if (this.wheelHold > performance.now()) { this.wheelDead = true; return }
    if (this.wheelDead) return                                    // what is left of a swipe after something else began
    const { x, y } = this.at(e), unit = e.deltaMode === 1 ? 18 : e.deltaMode === 2 ? 500 : 1; let dx = e.deltaX * unit, dy = e.deltaY * unit
    if (gap > 160) this.onAct('wheel')
    if (e.ctrlKey) { this.hands?.wheel(x, y, -clamp(dy, -28, 28) * 0.0125, 0, true); return }   // a pinch on a trackpad arrives as ctrl + wheel
    if (e.shiftKey && !dx) { dx = dy; dy = 0 }
    // One swipe does one thing: in and out, or around.
    this.wheelSum.x += Math.abs(dx); this.wheelSum.y += Math.abs(dy)
    if (!this.wheelAxis && this.wheelSum.x + this.wheelSum.y > 6) this.wheelAxis = this.wheelSum.x > this.wheelSum.y * 1.4 ? 'x' : 'y'
    if (this.wheelAxis === 'x') this.hands?.wheel(x, y, 0, clamp(dx, -160, 160), false)
    else this.hands?.wheel(x, y, -clamp(dy, -160, 160) * 0.002, 0, false)
  }
}
