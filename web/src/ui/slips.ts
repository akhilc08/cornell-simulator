// The slip in the corner: menu, search, about.
import type { App } from './app'
import type { Extras } from './extras'
import type { Place } from './places'
import { h, show, clamp, touch } from './dom'
import { glyph } from './glyphs'
import { quotes } from './words'

export class Slip {
  el = h('aside.slip.paper.fade.off'); constructor(private app: App, private x: Extras) {}
  close(): void { show(this.el, false) }
  // The paper itself never scrolls: a scrolling box with a solid ground makes Chrome paint black over the picture above it.
  private put(name: string, ...kids: (Node | string)[]): void { this.el.className = `slip ${name} paper fade off`; this.el.setAttribute('aria-label', name); this.el.replaceChildren(h('div.roll', null, ...kids)); show(this.el, true) }

  search(first = ''): void {
    const { app } = this, list = h('ul', { role: 'listbox', id: 'found', 'aria-label': 'Places' }), note = h('p.note'), input = h<HTMLInputElement>('input', { type: 'text', placeholder: 'A hall, a gorge, a statue', 'aria-label': 'Search the campus', role: 'combobox', 'aria-controls': 'found', 'aria-expanded': 'true', autocomplete: 'off', autocapitalize: 'off', spellcheck: 'false', enterkeyhint: 'go' }); input.value = first; let found: Place[] = [], at = 0
    const draw = () => {
      const q = input.value.trim(), p = app.host.pose(); found = q ? this.x.places.search(q, 8) : this.x.places.near(p.e, p.n, 6); at = clamp(at, 0, Math.max(0, found.length - 1)); note.textContent = q ? found.length ? '' : 'Nothing by that name here.' : 'Near you'; note.hidden = !!q && !!found.length
      list.replaceChildren(...found.map((x, i) => h('li', { role: 'option', id: 'f' + i, 'aria-selected': String(i === at && !!q), onclick: () => void app.go(x), onpointerenter: () => { if (at !== i) { at = i; mark() } } }, glyph(x, this.x.where.outlines.get(x.slug)), h('b', null, quotes(x.name)), h('i', null, x.year ?? '')))); input.setAttribute('aria-activedescendant', found.length && q ? 'f' + at : '')
    }, mark = () => { [...list.children].forEach((li, i) => li.setAttribute('aria-selected', String(i === at))); input.setAttribute('aria-activedescendant', 'f' + at); list.children[at]?.scrollIntoView({ block: 'nearest' }) }
    input.addEventListener('input', () => { at = 0; draw() }); input.addEventListener('keydown', e => { e.stopPropagation(); if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { at = (at + (e.key === 'ArrowDown' ? 1 : found.length - 1)) % Math.max(1, found.length); mark(); e.preventDefault() } else if (e.key === 'Enter') { if (found[at]) void app.go(found[at]) } else if (e.key === 'Escape') app.close() })
    this.put('search', h('div.field', null, input), note, list); app.host.setInput(false); draw(); input.focus({ preventScroll: true })
  }
  menu(): void {
    const { app } = this, row = (t: string, k: string, on: () => void) => h('li', null, h('button', { type: 'button', onclick: on }, h('b', null, t), k && !touch() ? h('kbd', null, k) : null))
    this.put('menu', h('ul', null,
      row(app.soundOn ? 'Sound off' : 'Sound on', 'N', () => { app.setSound(!app.soundOn); app.close() }), row('Map', 'M', () => void app.openPanel('map')), row('Find a place', '/', () => void app.openPanel('search')), row('Name what I see', 'I', () => { app.close(); void app.look() }),
      row(app.host.mode() === 'walk' ? 'Fly' : 'Walk', 'F', () => app.fly()), row('Take a picture', 'P', () => void app.openPanel('stills')), row('About', '', () => void app.openPanel('about'))))
  }
  about(): void {
    this.put('about', h('h2', null, 'Far Above'), h('p.text', null, 'Cornell’s campus as it stands above Cayuga Lake. The ground, the roofs and every tree were measured by aircraft in 2020; the sun, the moon and the stars stand where they stand over Ithaca on the day you choose.'),
      h('p.text', null, 'This is an unofficial work. It is not made, checked or endorsed by the university.'), h('p.note', null, 'Survey: USGS 3D Elevation Program. Aerials: New York State and USDA. Paths and walls: © OpenStreetMap contributors. Trees: Cornell Grounds and City of Ithaca inventories. Type: Sorts Mill Goudy and Alegreya Sans.'))
  }
}
