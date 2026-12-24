// Everything that is not on the picture by default: map, search, labels, the camera. Built the first time one of them is asked for.
import type { App, Panel } from './app'
import type { Hit } from './host'
import { PlaceBook, lookAt, type Place } from './places'
import { Whereabouts } from './where'
import { Sheet } from './sheet'
import { Card } from './card'
import { Slip } from './slips'
import { Stills } from './stills'
import { Glide } from './glide'

export class Extras {
  places = new PlaceBook(); where = new Whereabouts(this.places); sheet: Sheet; card: Card; slip: Slip; stills: Stills; glide: Glide
  constructor(private app: App) {
    this.sheet = new Sheet(app, this); this.card = new Card(app, this); this.slip = new Slip(app, this); this.stills = new Stills(app, this); this.glide = new Glide(app)
    app.root.append(this.card.tie, this.card.el, this.slip.el, this.sheet.el, this.stills.el, this.glide.el)
  }
  frame(): void { if (this.app.panel === 'map') this.sheet.frame(); else if (this.app.panel === 'card') this.card.frame() }
  open(p: Panel, a?: any, b?: any): void { if (p === 'card') this.card.open(a, b); else if (p === 'map') this.sheet.open(a === 'big' || undefined); else if (p === 'stills') this.stills.open(); else this.slip[p](a) }
  close(p: Panel): void { if (p === 'card') this.card.close(); else if (p === 'map') this.sheet.close(); else if (p === 'stills') this.stills.close(); else this.slip.close() }
  /** The named thing in the middle of the view. */
  ahead(): { p: Place; hit: Hit } | null { const r = this.app.host.canvas.getBoundingClientRect(), hit = this.app.host.pick(r.left + r.width / 2, r.top + r.height * .4); if (!hit) return null; const p = this.places.of(hit) ?? this.where.at(hit.e, hit.n); return p ? { p, hit } : null }
  /** Is the visitor already standing where this place is seen best? */
  here(p: Place): boolean { const v = lookAt(p, this.app.host), q = this.app.host.pose(); return Math.hypot(v.p[0] - q.e, v.p[1] - q.n) < 14 }
  async go(p: Place): Promise<void> {
    const { host } = this.app, v = lookAt(p, host), dx = v.l[0] - v.p[0], dy = v.l[1] - v.p[1], ok = await this.glide.move({ e: v.p[0], n: v.p[1], z: v.p[2], heading: (Math.atan2(dx, dy) * 180 / Math.PI + 360) % 360, pitch: Math.atan2(v.l[2] - v.p[2], Math.hypot(dx, dy)) * 180 / Math.PI, fov: v.fov })
    if (ok && host.mode() === 'fly') host.setMode('walk')
  }
}
export async function make(app: App): Promise<Extras> { const x = new Extras(app); await x.places.load(); void x.sheet.start().then(c => x.where.learn(c)).catch(e => console.warn('[ui] map', e)); return x }
