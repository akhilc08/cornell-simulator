"""One building: read its model, decide what it is, dress it."""
import json, math, os, numpy as np
from shapely.geometry import Polygon
import shell, houses, masonry
from parts import Dress
try: import known
except ImportError: known = None
DATA = os.path.expanduser("~/data/buildings")
def load():
    return [json.loads(l) for l in open(f"{DATA}/core.jsonl")]
def setup(M): pass
def half(g, a, b, c):
    """part of a polygon where a u + b v + c > 0"""
    n = math.hypot(a, b)
    if n < 1e-9: return g if c > 0 else Polygon()
    R = 500.; nx, ny = a/n, b/n; px, py = -nx*c/n, -ny*c/n; return g.intersection(Polygon([(px-ny*R, py+nx*R), (px+ny*R, py-nx*R), (px+ny*R+nx*R, py-nx*R+ny*R), (px-ny*R+nx*R, py+nx*R+ny*R)]))
_PX = None
def extra_porch(m):
    global _PX
    if _PX is None:
        try: _PX = json.load(open(os.path.expanduser("~/data/facades/porches.json")))
        except Exception: _PX = {}
    return _PX.get(m["id"])
def add_porch(m, F, faces, z, rng):
    """a porch the roof model had swallowed: take its strip out of the main roof and give it a roof of its own (lean-to or hipped)"""
    p = extra_porch(m)
    if not p or p["d1"]-p["d0"] < 1.1: return F, faces
    n = p["n"]; t = (-n[1], n[0]); d0, d1 = p["d0"], min(p["d1"], p["d0"]+3.3); s0, s1 = p["s0"], p["s1"]; q = np.array(m["outline"]); S = q[:, 0]*t[0]+q[:, 1]*t[1]; a, b = S.min(), S.max(); s0 = a if s0-a < 1.3 else s0; s1 = b if b-s1 < 1.3 else s1; P = lambda s, d: (t[0]*s+n[0]*d, t[1]*s+n[1]*d)
    if p["inside"] < .45: m.setdefault("porches", []); r = [P(s0+.2, p["front"]), P(s1-.2, d1)]; m["porches"] = [*m["porches"], dict(rect=[min(r[0][0], r[1][0]), max(r[0][0], r[1][0]), min(r[0][1], r[1][1]), max(r[0][1], r[1][1])], out=[n[0], n[1]], high=max(p["zw"], p["zo"]+.15), low=p["zo"], roof="hip" if rng.random() < .6 else "shed", sure=1)]; return F, faces
    cut = Polygon([P(s0-(.6 if s0 == a else 0), d0), P(s1+(.6 if s1 == b else 0), d0), P(s1+(.6 if s1 == b else 0), d0+9), P(s0-(.6 if s0 == a else 0), d0+9)]); rect = Polygon([P(s0, d0), P(s1, d0), P(s1, d1), P(s0, d1)]); rect = rect if rect.exterior.is_ccw else Polygon(list(rect.exterior.coords)[::-1]); F2 = F.difference(cut)
    if F2.is_empty or F2.area < .55*F.area or len(shell.polys(F2)) != 1: return F, faces
    k = float(np.clip((p["zw"]-p["zo"])/(d1-d0), .1, .5)); zo = min(max(p["zo"], 2.55), 4.2); L = s1-s0; hip = L > 4 and rng.random() < .62; G = [(-n[0]*k, -n[1]*k, z+zo+k*d1)]+([(t[0]*k, t[1]*k, z+zo-k*s0), (-t[0]*k, -t[1]*k, z+zo+k*s1)] if hip else []); out = []
    for g, pl, bi in faces:
        for h in shell.polys(g.difference(cut)):
            if h.area > .03: out.append((h, pl, bi))
    for i, a_ in enumerate(G):
        g = rect
        for j, b_ in enumerate(G):
            if i != j: g = half(g, b_[0]-a_[0], b_[1]-a_[1], b_[2]-a_[2])
        for h in shell.polys(g):
            if h.area > .05: out.append((h, a_, 99))
    U = F2.union(rect).buffer(0); return (U, out) if U.geom_type == "Polygon" else (F, faces)
def row(m, rng):
    """the measured roof, repaired: gables and hips are the lowest of their planes, so a strip that was given the wrong slope goes to the right one"""
    x, y, z = m["origin"]; G = {}; out = []
    for r in m["roof"]: G.setdefault(r["block"], []).append((Polygon(r["poly"], r["holes"]).buffer(0), tuple(r["plane"])))
    for k, L in G.items():
        P = []; [P.append(p) for _, p in L if not any(max(abs(a-b) for a, b in zip(p[:2], q[:2])) < .02 and abs(p[2]-q[2]) < .1 for q in P)]; kind = m["blocks"][k]["roof"] if k < len(m["blocks"]) else "?"
        if kind in ("gable", "hip", "halfhip", "deck", "gambrel") and 1 < len(P) < 9:
            for g, p in L:
                for q in P:
                    if q is p or g.is_empty: continue
                    d = (p[0]-q[0], p[1]-q[1], p[2]-q[2]-.03); bad = half(g, *d)
                    if .004 < bad.area < .3*g.area+.5: out += [(h, (q[0], q[1], q[2]+z), k) for h in shell.polys(bad)]; g = g.difference(bad)
                out += [(h, (p[0], p[1], p[2]+z), k) for h in shell.polys(g) if h.area > .005]
        else: out += [(h, (p[0], p[1], p[2]+z), k) for g, p in L for h in shell.polys(g)]
    F = Polygon(m["outline"], m["holes"]).buffer(0); F = max(shell.polys(F), key=lambda q: q.area); F, out = add_porch(m, F, out, z, rng); rings = lambda h: [list(h.exterior.coords)[:-1], *[list(i.coords)[:-1] for i in h.interiors]]
    return dict(f=[x, y, m["rot"]], F=rings(F), faces=[[rings(h), list(p), k] for h, p, k in out])
OVER = {"house": (.38, .28), "garage": (.22, .15), "shed": (.18, .12), "fraternity": (.42, .3), "hall": (.4, .3), "church": (.3, .2), "greenhouse": (.05, .05)}
def building(m, ground):
    if not m["roof"]: return None
    rng = np.random.default_rng(int(m["id"][1:].split(".")[0]) % (1 << 31)); use = m["use"]; o = OVER.get(use, (.35, .25)); k = known.find(m) if known else None
    ital = use in ("house", "apartments", "mixed", "office") and m["area"] < 330 and (m["style"] in ("Old style", "Mansion") or (m["year"] or 1990) < 1930)      # flat roofs of old wooden houses have a cornice
    over = lambda b, e, sl: (.42 if ital and b.eave-m["origin"][2] > 4.6 else 0.) if e.kind == "flat" else o[0] if e.kind == "eave" else o[1] if e.kind == "rake" else .22
    m = dict(m); B = shell.blocks(row(m, rng), over, ground)
    if not B or not any(b.walls for b in B): return None
    D = Dress(m, B, rng); main = houses.biggest(B); wood = (not main.flat or ital) and m["area"] < 430
    if k and k.get("as"): getattr(houses if k["as"] in ("house", "garage") else masonry, k["as"])(D, ground, {a: b for a, b in k.items() if a != "as"})
    elif use in ("garage", "shed", "canopy", "tank", "ruin"): houses.garage(D, ground)
    elif use == "greenhouse": masonry.greenhouse(D, ground)
    elif use == "parking": masonry.parking(D, ground)
    elif use == "church": masonry.church(D, ground)
    elif masonry.shopnames(m) and use not in ("hall", "civic"): masonry.block(D, ground)
    elif use == "house" and not (main.flat and (m["storeys"] >= 4 or main.eave-main.g > 11.5)) or wood and use in ("apartments", "mixed", "office", "shop", "hotel", "dorm") and m["area"] < 330 and main.eave-main.g < 9.5: houses.house(D, ground)
    elif use in ("house", "apartments", "mixed", "shop", "hotel", "office"): masonry.block(D, ground)
    else: masonry.hall(D, ground, k)
    for b, q in zip(B, D.roles): q.setdefault("roof", 14 if b.flat else 5)
    x, y, z = m["origin"]; r = D.out(); r.update(id=m["id"], wx=x, wy=y, rot=m["rot"], z=z, h=max(b.ridge for b in B)-z, flags=0); return r
