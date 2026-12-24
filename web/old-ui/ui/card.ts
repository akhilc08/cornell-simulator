// The label for a building: its place on the map, its name, who and when, and one or two true things. A hair line ties it to the real walls.
import type { App } from './app'
import { h, s, show } from './dom'
import { DAY, NIGHT, type View } from './cartographer'
import type { Place } from './places'
import { quotes } from './words'

export class Card {
  el: HTMLElement; tie: SVGSVGElement; place: Place | null = null; private plan = h<HTMLCanvasElement>('canvas.plan', { 'aria-hidden': 'true' }); private line = s('path'); private dot = s('circle', { r: 3 }); private at: [number, number, number] | null = null
  constructor(private app: App) { this.el = h('aside.card.paper.fade.off', { role: 'dialog', 'aria-label': 'About this place' }); this.tie = s('svg', { class: 'tie fade off', 'aria-hidden': 'true' }, this.line, this.dot) }
  open(p: Place, hit?: { e: number; n: number; z: number } | null): void {
    this.place = p; const { app } = this, facts = [p.year, p.architect].filter(Boolean).join(', '), go = !app.here(p), bells = p.slug === 'mcgraw-tower' || p.slug === 'cornell-chimes'
    this.el.replaceChildren(h('button.x', { type: 'button', 'aria-label': 'Close', onclick: () => app.close() }, s('svg', { viewBox: '0 0 14 14' }, s('path', { d: 'M2 2l10 10M12 2L2 12' }))), h('div.roll', null, this.plan, h('h2', null, quotes(p.name)), ...(facts ? [h('p.facts', null, facts)] : []), ...(p.text ? [h('p.text', null, quotes(p.text))] : []), ...(go || bells ? [h('p.acts', null, go ? h('button.word', { type: 'button', onclick: () => void app.go(p) }, 'Take me there') : null, bells && app.chimes ? h('button.word', { type: 'button', onclick: () => app.openPanel('chimes') }, 'Play the chimes') : null)] : [])))
    const r = app.where.outlines.get(p.slug), g = (e: number, n: number) => app.host.groundAt(e, n); this.at = hit ? [hit.e, hit.n, hit.z] : [p.e, p.n, (p.top ?? p.z ?? g(p.e, p.n)) + (p.top ? -1 : r ? 12 : 2)]; show(this.el, true); void this.draw(p)
  }
  close(): void { this.place = null; show(this.el, false); this.tie.classList.add('off') }
  /** The building on the map, seen from straight above, with its neighbours. */
  private async draw(p: Place): Promise<void> {
    const r = this.app.where.outlines.get(p.slug), w = this.el.clientWidth || 344, hh = innerWidth < 720 ? 96 : 150, d = Math.min(2, devicePixelRatio); this.plan.style.height = `${hh}px`; this.plan.width = w * d; this.plan.height = hh * d; let k = 1.05, e = p.e, n = p.n
    if (r) { let b = [1e9, 1e9, -1e9, -1e9]; for (const q of r) for (let i = 0; i < q.length; i += 2) b = [Math.min(b[0], q[i]), Math.min(b[1], q[i + 1]), Math.max(b[2], q[i]), Math.max(b[3], q[i + 1])]; k = Math.min(2.2, Math.max(.75, Math.min(w * .5 / (b[2] - b[0]), hh * .56 / (b[3] - b[1])))); e = (b[0] + b[2]) / 2; n = (b[1] + b[3]) / 2 }
    const night = this.app.root.dataset.paper === 'night', view: View = { e, n, k, w, h: hh }, bm = await this.app.sheet.picture(view, night); if (!bm || this.place !== p) return; const g = this.plan.getContext('2d')!, S = night ? NIGHT : DAY; g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(bm, 0, 0, this.plan.width, this.plan.height); bm.close(); g.setTransform(d * k, 0, 0, d * k, d * (w / 2 - e * k), d * (hh / 2 + n * k)); g.fillStyle = night ? '#e8664e' : '#b1281c'
    if (r) { g.beginPath(); for (const q of r) { for (let i = 0; i < q.length; i += 2) i ? g.lineTo(q[i], -q[i + 1]) : g.moveTo(q[i], -q[i + 1]); g.closePath() } g.fill('evenodd') } else { g.beginPath(); g.arc(p.e, -p.n, 5 / k, 0, 7); g.fill(); g.lineWidth = 2 / k; g.strokeStyle = S.paper; g.stroke() }
  }
  frame(): void {
    if (!this.place || !this.at || innerWidth < 720) { this.tie.classList.add('off'); return } const q = this.app.host.project(...this.at), r = this.el.getBoundingClientRect(), x1 = r.left > q.x ? r.left : r.right, y1 = r.top + 178, off = !q.visible || (q.x > r.left - 12 && q.x < r.right + 12 && q.y > r.top - 12 && q.y < r.bottom + 12); this.tie.classList.toggle('off', off); if (off) return
    const bend = x1 + (r.left > q.x ? -1 : 1) * Math.min(46, Math.abs(q.x - x1) * .4); this.line.setAttribute('d', `M${x1.toFixed(1)} ${y1.toFixed(1)}H${bend.toFixed(1)}L${q.x.toFixed(1)} ${q.y.toFixed(1)}`); this.dot.setAttribute('cx', q.x.toFixed(1)); this.dot.setAttribute('cy', q.y.toFixed(1))
  }
}
