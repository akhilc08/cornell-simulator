// Casts bells away from the main thread.
import { renderBell } from './bell-render'
self.onmessage = (e: MessageEvent) => { const { i, rate, tail } = e.data, s = renderBell(i, rate, tail); (self as any).postMessage({ i, sound: s }, [s.low.buffer, s.mid.buffer, s.top.buffer]) }
