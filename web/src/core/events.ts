export class Events {
  private m = new Map<string, Set<(v: any) => void>>()
  on(ev: string, fn: (v: any) => void): () => void {
    let s = this.m.get(ev); if (!s) this.m.set(ev, s = new Set()); s.add(fn)
    return () => { s!.delete(fn) }
  }
  emit(ev: string, v?: any): void { for (const fn of this.m.get(ev) ?? []) { try { fn(v) } catch (e) { console.error(`[event ${ev}]`, e) } } }
}
