// Unpacks deflate away from the page: at the start 30 MB in 30 files, a third of a second in which nothing else could happen.
const CODE = `onmessage = async e => { const { id, b } = e.data; try { const u = await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer(); postMessage({ id, u }, [u]) } catch (x) { postMessage({ id, x: String(x && x.message || x) }) } }`
const wait = new Map<number, { ok: (u: Uint8Array) => void; no: (e: Error) => void }>(); let pool: Worker[] | null = null, next = 0
function start(): Worker[] {
  const url = URL.createObjectURL(new Blob([CODE], { type: 'text/javascript' }))
  return [0, 1].map(() => { const w = new Worker(url); w.onmessage = e => { const { id, u, x } = e.data, j = wait.get(id)!; wait.delete(id); x === undefined ? j.ok(new Uint8Array(u)) : j.no(new Error('unpack: ' + x)) }; return w })
}
/** The buffer is handed over: afterwards it is empty here. */
export function unpack(b: ArrayBuffer): Promise<Uint8Array> {
  pool ??= start(); const id = next++; return new Promise((ok, no) => { wait.set(id, { ok, no }); pool![id % 2].postMessage({ id, b }, [b]) })
}
