// The interface, as main.ts sees it. Small on purpose: it runs before three.js is fetched.
import '../style.css'
import { Loading } from './loading'
import type { Host } from './host'

export interface UI {
  /** Names of the world parts about to load. */
  expect(ids: string[]): void
  progress(id: string, f: number): void
  /** Something that knows better how far the loading is, 0 to 1. */
  follow(f: () => number): void
  /** The view around the visitor is on the canvas and calm. */
  ready(host: Host): void
  fail(message: string): void
}

/** ?ui=0 leaves the interface out (main.ts). ?ui=map, ?ui=menu, ?ui=card:sage-chapel and so on open it in one state, for pictures (App.state). */
export function boot(root: HTMLElement): UI {
  const q = new URLSearchParams(location.search), loading = new Loading(), app = import('./app'); app.catch(() => {})
  return {
    expect: ids => loading.expect(ids), progress: (id, f) => loading.progress(id, f), follow: f => loading.follow(f), fail: m => loading.fail(m),
    ready: host => { app.then(m => m.open(root, host, q)).catch(e => console.error('[ui]', e)).finally(() => { host.setInput(true); window.focus(); host.canvas.tabIndex = -1; host.canvas.focus({ preventScroll: true }); void loading.gone(q.has('shot') ? 0 : 900) }) },
  }
}
