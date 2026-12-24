// Wall chart of all building materials and windows. Only with ?only=chart. See core/arch/chart.ts.
import type { WorldModule } from '../core/types'

const mod: WorldModule = {
  name: 'chart',
  async load(ctx) {
    if (!ctx.flags.get('only')?.split(',').includes('chart')) return
    await (await import('../core/arch/chart')).buildChart(ctx)
  },
}
export default mod
