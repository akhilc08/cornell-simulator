"""Split the shared outline of Lyon, memorial and McFaddin into two, and write measure files with the true rotation for all four."""
import json, math, os, sys
import numpy as np, shapely
from shapely.geometry import box, Polygon
R = os.path.expanduser('~/far-above'); out = R + '/art/kit_ext/west_a_measure'; os.makedirs(out, exist_ok=True)
def world(P, o, rot): c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot)); P = np.asarray(P, float); return np.stack([P[:, 0] * c - P[:, 1] * s + o[0], P[:, 0] * s + P[:, 1] * c + o[1]], 1)
W = json.load(open(R + '/data/refs/war-memorial/measure.json')); o = W['origin']; rot = 1.27
hall = lambda k: shapely.unary_union([box(-16.1, min(k * 25.45, k * 35.6), 8.95, max(k * 25.45, k * 35.6)), box(-2.3, min(k * 24.85, k * 27), 1.3, max(k * 24.85, k * 27))])
tower = lambda k: shapely.unary_union([box(1.1, k * 22.37 - 4.7, 10.47, k * 22.37 + 4.7), box(3.5, min(k * 22, k * 28), 8.6, max(k * 22, k * 28))])
wm = shapely.unary_union([hall(-1), tower(1), tower(-1), box(3.1, -18, 8.5, 18), box(2.6, -2.55, 9.05, 2.55), box(3.1, 17, 8.5, 18.5)]).difference(hall(1))
def save(slug, P, org, base):
    m = {k: v for k, v in base.items() if k not in ('edges', 'roof', 'peaks', 'footprint_osm', 'parts', 'neighbours', 'perimeter')}; m.update(slug=slug, origin=[round(v, 2) for v in org], rotation=rot, footprint=[np.round(world(np.array(P.exterior.coords)[:-1], o, rot), 2).tolist()], footprint_source='west-a: lidar outline, squared, twins split', edges=[], roof=[], peaks=[]); json.dump(m, open(f'{out}/{slug}.json', 'w'))
    print(slug, m['origin'], len(m['footprint'][0]))
save('war-memorial', wm, o, W); c = world([[-3.6, 30.55]], o, rot)[0]; save('lyon-hall', hall(1), [c[0], c[1], o[2]], W)
