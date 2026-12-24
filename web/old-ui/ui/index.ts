// The interface, as main.ts sees it. Tiny on purpose: the loading picture must be on screen before three.js is parsed.
import '../style.css'
import { Loading } from './loading'
import type { Host } from './host'

export interface UI {
  /** Names of the world parts about to load. */
  expect(ids: string[]): void
  progress(id: string, f: number): void
  /** The first full frame is on the canvas. */
  ready(host: Host): void
  fail(message: string): void
}

/** ?ui=0 leaves the interface out. ?ui=map, ?ui=card:sage-chapel and so on open it in one state, for pictures (see open() in app.ts). */
export function boot(root: HTMLElement): UI {
  const q = new URLSearchParams(location.search)
  if (q.get('ui') === '0') return { expect() {}, progress() {}, ready() {}, fail() {} }
  const loading = new Loading(root, q), app = import('./app')
  app.catch(e => { console.error('[ui]', e) })
  return {
    expect: ids => loading.expect(ids), progress: (id, f) => loading.progress(id, f), fail: m => loading.fail(m),
    ready: host => { app.then(m => m.open(root, host, loading, q)).catch(e => { console.error('[ui]', e); loading.gone() }) },
  }
}
