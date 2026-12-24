// The slip on the right: search, tours, keys, about.
import type { App } from './app'
import type { Place } from './places'
import { h, show, clamp, touch } from './dom'
import { glyph } from './glyphs'
import { minutes, quotes } from './words'

export class Slip {
  el = h('aside.slip.paper.fade.off'); constructor(private app: App) {}
  close(): void { show(this.el, false) }
  // The paper itself never scrolls: a scrolling box with a solid ground makes Chrome paint black over the picture above it.
  private put(name: string, ...kids: (Node | string)[]): void { this.el.className = `slip ${name} paper fade off`; this.el.setAttribute('aria-label', name); this.el.replaceChildren(h('div.roll', null, ...kids)); show(this.el, true) }

  search(first = ''): void {
    const { app } = this, list = h('ul', { role: 'listbox', id: 'found', 'aria-label': 'Places' }), note = h('p.note'), input = h<HTMLInputElement>('input', { type: 'text', placeholder: 'A hall, a gorge, a statue', 'aria-label': 'Search the campus', role: 'combobox', 'aria-controls': 'found', 'aria-expanded': 'true', autocomplete: 'off', autocapitalize: 'off', spellcheck: 'false', enterkeyhint: 'go' }); input.value = first; let found: Place[] = [], at = 0
    const draw = () => {
      const q = input.value.trim(), p = app.host.pose(); found = q ? app.places.search(q, 8) : app.places.near(p.e, p.n, 6); at = clamp(at, 0, Math.max(0, found.length - 1)); note.textContent = q ? found.length ? '' : 'Nothing by that name here.' : 'Near you'; note.hidden = !!q && !!found.length
      list.replaceChildren(...found.map((x, i) => h('li', { role: 'option', id: 'f' + i, 'aria-selected': String(i === at && !!q), onclick: () => void app.go(x), onpointerenter: () => { if (at !== i) { at = i; mark() } } }, glyph(x, app.where.outlines.get(x.slug)), h('b', null, quotes(x.name)), h('i', null, x.year ?? '')))); input.setAttribute('aria-activedescendant', found.length && q ? 'f' + at : '')
    }, mark = () => { [...list.children].forEach((li, i) => li.setAttribute('aria-selected', String(i === at))); input.setAttribute('aria-activedescendant', 'f' + at); list.children[at]?.scrollIntoView({ block: 'nearest' }) }
    input.addEventListener('input', () => { at = 0; draw() }); input.addEventListener('keydown', e => { e.stopPropagation(); if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { at = (at + (e.key === 'ArrowDown' ? 1 : found.length - 1)) % Math.max(1, found.length); mark(); e.preventDefault() } else if (e.key === 'Enter') { if (found[at]) void app.go(found[at]) } else if (e.key === 'Escape') app.close() })
    this.put('search', h('div.field', null, input), note, list); app.host.setInput(false); draw(); input.focus({ preventScroll: true })
  }
  tours(): void {
    const { app } = this; this.put('tours', ...(app.tours.length ? [h('ul', null, ...app.tours.map(t => h('li', null, h('button', { type: 'button', onclick: () => void app.tour(t) }, h('b', null, quotes(t.name)), h('i', null, minutes(t.seconds)), h('span', null, quotes(t.about)))))), h('p.note', null, 'Touch anything to leave a tour and look around by yourself.')] : [h('p.note', null, 'The tours are not here yet.')]), h('button.word.film', { type: 'button', onclick: () => { app.close(false); void app.arrive() } }, 'See the arrival again')); (this.el.querySelector('button') as HTMLElement)?.focus({ preventScroll: true })
  }
  keys(): void {
    const k: [string[], string][] = [[['W', 'A', 'S', 'D'], 'go, or use the arrows'], [['Shift'], 'faster'], [['F'], 'walk or fly'], [['[', ']'], 'earlier, later'], [['L'], 'let the day run'], [['1', '2', '3', '4'], 'spring, summer, autumn, winter'], [['5', '6', '7', '8', '9', '0'], 'clear, clouds, overcast, mist, rain, snow'], [['/'], 'search'], [['M'], 'map'], [['T'], 'tours'], [['P'], 'stills'], [['C'], 'chimes'], [['G'], 'the real view'], [['N'], 'sound'], [['H'], 'hide all of this'], [['Esc'], 'back']]
    this.put('keys', h('dl', null, ...k.flatMap(([a, b]) => [h('dt', null, ...a.map(x => h('kbd', null, x))), h('dd', null, b)])))
  }
  more(): void { const { app } = this, b = (t: string, on: () => void) => h('li', null, h('button', { type: 'button', onclick: on }, h('b', null, t))); this.put('more', h('ul', null, b('Tours', () => app.openPanel('tours')), b('Stills', () => app.openPanel('stills')), app.chimes ? b('Chimes', () => app.openPanel('chimes')) : '', b(app.soundOn ? 'Sound off' : 'Sound on', () => { app.setSound(!app.soundOn); app.close() }), b('About', () => app.openPanel('about')))) }
  about(): void {
    this.put('about', h('h2', null, 'Far Above'), h('p.text', null, 'Cornell’s campus as it stands above Cayuga Lake. The ground, the roofs and every tree were measured by aircraft in 2020; the sun, the moon and the stars stand where they stand over Ithaca on the day you choose.'),
      h('p.text', null, 'This is an unofficial work. It is not made, checked or endorsed by the university.'), h('p.note', null, 'Survey: USGS 3D Elevation Program. Aerials: New York State and USDA. Paths and walls: © OpenStreetMap contributors. Trees: Cornell Grounds and City of Ithaca inventories. Type: Sorts Mill Goudy and Alegreya Sans.'))
  }
}
void touch
