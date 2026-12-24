"""Faults a stranger would see, counted over every building.  $GEO geo/buildings/facades/audit.py [--list kind]
fins: walls standing above the roof next to them. blank: long high walls without an opening. nodoor: houses and halls without a way in. sunk / floating windows."""
import os, sys, math, json, collections, numpy as np, concurrent.futures as cf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "../..")]
import dress, make, houses, shell
from parts import T
from shapely.geometry import Point
INV = {v: k for k, v in T.items()}
def one(m):
    out = []
    try: d = dress.building(m, make.ground)
    except Exception as e: return [("error", m["id"], str(e)[:80])]
    if not d: return [("none", m["id"], "")]
    c = collections.Counter(INV[t] for t, _ in d["elements"]); W = [w for b in d["blocks"] for w in b.walls]; per = collections.Counter(a[0] for t, a in d["elements"] if INV[t] in ("window", "door", "shop", "bay")); z0 = m["origin"][2]
    for w in W:
        b = d["blocks"][w.block]
        if b.tag == "open": continue
        h = float(np.mean([z for _, z in w.top]))-(max(w.g)); free = h
        if w.L > 7 and h > 4.5 and per[w.gi] == 0 and not (w.cover and sum(q[1]-q[0] for q in w.cover) > .7*w.L): out.append(("blank", m["id"], f"{d['kind']} {m['use']} {m['slug'] or m['addr']} wall {w.gi} L {w.L:.0f} h {h:.0f} on {w.on}"))
        for s in np.linspace(.3, w.L-.3, 5) if w.L > .8 else []:
            p = w.at(s, -.25); z, _ = houses.roof_at(b, *p)
            if z is not None and w.ztop(s) > z+1.0+(1.2 if not b.flat else 0)*.8: out.append(("fin", m["id"], f"{m['slug'] or m['addr']} wall {w.gi} by {w.ztop(s)-z:.1f} fit {m['fit']['src']}")); break
        if w.top and max(z for _, z in w.top) > z0+m["top"]+.8: out.append(("overtop", m["id"], f"{m['slug'] or m['addr']} {max(z for _, z in w.top)-z0:.1f} against {m['top']}"))
    # inside the rim the walls of all blocks must tile the footprint: a gap is a slit one can look through
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    F = unary_union([b.poly for b in d["blocks"]]).buffer(.01); om = max([e.o or 0 for b in d["blocks"] for e in b.edges] or [0]); G = F.buffer(-om-.06, join_style=2).difference(unary_union([b.wpoly.buffer(.012, join_style=2) for b in d["blocks"] if b.wpoly]))
    for g in shell.polys(G):
        if g.area > .05 and g.length > 1.0: q = g.representative_point(); near = sorted(d["blocks"], key=lambda b: b.poly.distance(q))[:3]; out.append(("slit", m["id"], f"{m['use']} {m['slug'] or m['addr']} {g.area:.2f} m2, about {2*g.area/g.length*100:.0f} cm wide at ({q.x:.1f}, {q.y:.1f}); blocks {[(b.i, round(b.eave-z0, 1), 'flat' if b.flat else 'pitched', b.tag) for b in near]}"))
    # where two roofs of different height meet, the higher one must own a wall
    from shapely.geometry import LineString
    for b in d["blocks"]:
        for e in b.edges:
            if e.L < .5: continue
            q = e.data if e.nb != "high" else None; mid = ((e.a[0]+e.b[0])/2, (e.a[1]+e.b[1])/2)
            if e.nb != "high":
                if not any(LineString([w.a, w.b]).distance(Point((q[0][0]+q[1][0])/2, (q[0][1]+q[1][1])/2)) < .12 for w in b.walls): out.append(("hole", m["id"], f"{m['use']} {m['slug'] or m['addr']} own wall missing block {b.i} L {e.L:.1f} nb {e.nb}"))
            elif e.other is not None:
                t = d["blocks"][e.other]; cw = [w for w in t.walls if LineString([w.a, w.b]).distance(Point(mid)) < 1.0 and abs(w.n[0]*e.n[0]+w.n[1]*e.n[1]) > .8]
                if not cw: out.append(("hole", m["id"], f"{m['use']} {m['slug'] or m['addr']} block {b.i} (eave {b.eave-z0:.1f}) thinks {t.i} ({t.eave-z0:.1f}) is higher, dz {e.dz:.1f}, L {e.L:.1f}: no wall there"))
    if m["use"] in ("house", "hall", "dorm", "apartments", "mixed", "fraternity", "office", "church") and c["door"]+c["shop"] == 0: out.append(("nodoor", m["id"], f"{m['use']} {m['slug'] or m['addr']}"))
    if m["use"] == "house" and c["window"] < 4 and m["area"] > 60: out.append(("fewwindows", m["id"], f"{m['addr']} {c['window']}"))
    if m["use"] == "house": out.append(("house", "", "")); c["porch"] and out.append(("porch", "", ""))
    return out
if __name__ == "__main__":
    M = dress.load(); R = []
    with cf.ProcessPoolExecutor(12) as ex: [R.extend(r) for r in ex.map(one, M, chunksize=10)]
    k = collections.Counter(r[0] for r in R); b = {}; [b.setdefault(r[0], set()).add(r[1]) for r in R]; print({q: (n, len(b[q])) for q, n in k.items()}, "(cases, buildings)"); w = sys.argv[sys.argv.index("--list")+1] if "--list" in sys.argv else None
    for q in ([w] if w else [q for q in k if q not in ("house", "porch")]): L = [r for r in R if r[0] == q]; print(q); [print("   ", r[1], r[2]) for r in L[::max(1, len(L)//(40 if w else 7))][:40 if w else 7]]
