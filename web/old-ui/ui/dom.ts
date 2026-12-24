// Small helpers for building the interface by hand. No framework.
type Attrs = Record<string, any> | null | undefined
type Kid = Node | string | number | null | undefined | false
const SVG = 'http://www.w3.org/2000/svg'

function apply(el: Element, a: Attrs): void {
  for (const [k, v] of Object.entries(a ?? {})) {
    if (v === undefined || v === null || v === false) continue
    if (k.startsWith('on') && typeof v === 'function') el.addEventListener(k.slice(2).toLowerCase(), v)
    else if (k === 'text') el.textContent = v
    else el.setAttribute(k, v === true ? '' : String(v))
  }
}
/** h('p.caption', { id: 'x' }, 'text', node) */
export function h<T extends HTMLElement = HTMLElement>(spec: string, a?: Attrs, ...kids: (Kid | Kid[])[]): T {
  const [tag, ...cls] = spec.split('.'), el = document.createElement(tag || 'div')
  if (cls.length) el.className = cls.join(' ')
  apply(el, a); el.append(...kids.flat().filter(k => k !== null && k !== undefined && k !== false).map(k => typeof k === 'number' ? String(k) : k as Node | string))
  return el as T
}
export function s<T extends SVGElement = SVGElement>(tag: string, a?: Attrs, ...kids: (SVGElement | null | false | undefined)[]): T {
  const el = document.createElementNS(SVG, tag); apply(el, a); el.append(...kids.filter(Boolean) as SVGElement[]); return el as T
}
export const clamp = (v: number, a: number, b: number) => v < a ? a : v > b ? b : v
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t
export const wait = (ms: number) => new Promise<void>(r => setTimeout(r, ms))
export const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches
export const narrow = () => innerWidth < 720
export const touch = () => matchMedia('(pointer: coarse)').matches
/** Text that changes only when it must, so screen readers and layout stay quiet. */
export function say(el: Element, t: string): void { if (el.textContent !== t) el.textContent = t }
/** Shows or hides with the CSS class .off (faded, and out of reach of keyboard and pointer). */
export function show(el: HTMLElement, on: boolean): void { el.classList.toggle('off', !on); el.inert = !on; el.setAttribute('aria-hidden', String(!on)) }
