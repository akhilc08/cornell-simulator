// The one place for the address of the server that lets people see each other. Set VITE_LIVE when building, or put it here. Empty: everybody is alone with the computer people, as before.
const BUILT = ((import.meta as any).env?.VITE_LIVE as string | undefined) ?? ''

/** ?solo=1 plays alone. ?live=ws://127.0.0.1:8080/live tries another server, only on a page from this very machine: a link must not be able to send visitors elsewhere. Such a page never asks the real server, which would refuse it. */
export function address(): string {
  const q = new URLSearchParams(location.search); if (q.get('solo') === '1') return ''
  const own = /^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname); return own ? q.get('live') ?? '' : BUILT
}
