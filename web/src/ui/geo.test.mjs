// node --experimental-strip-types web/src/ui/geo.test.mjs   (needs pyproj: set GEO)
import { execFileSync } from 'node:child_process'
import { toCampus, toLatLng, streetViewUrl } from './geo.ts'
const py = `
import sys, json; sys.path.insert(0,'geo')
from frame import PROJ
from pyproj import Transformer
T=Transformer.from_crs(PROJ, PROJ.replace('+proj=tmerc','+proj=longlat').split(' +lat_0')[0]+' +ellps=GRS80 +no_defs', always_xy=True)
pts=[(0,0),(-1500,-1500),(2000,1500),(130.5,170.25),(-2600,2600),(6000,-6000),(-20000,30000),(7,-150)]
print(json.dumps([[e,n,*T.transform(e,n)] for e,n in pts]))`
const rows = JSON.parse(execFileSync(process.env.GEO, ['-c', py]).toString())
let worst = 0
for (const [e, n, lng, lat] of rows) {
  const g = toLatLng(e, n), [a, b] = toCampus(lat, lng)
  worst = Math.max(worst, Math.hypot((g.lat - lat) * 111070, (g.lng - lng) * 82200), Math.hypot(a - e, b - n))
}
console.log(`worst error ${(worst * 1000).toFixed(3)} mm over ${rows.length} points; ${worst < 1 ? 'PASS' : 'FAIL'}`)
console.log(streetViewUrl(7, -150, 358, 4, 80))
if (worst >= 1) process.exit(1)
