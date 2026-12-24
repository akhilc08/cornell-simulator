"""Brick, stone, concrete and panel buildings: Collegetown blocks, halls, laboratories, slabs, offices, churches, garages for cars."""
import math, os, json, numpy as np
import shell, houses, wallcol
from parts import *
from houses import street_side, chimneys, dormers, pipes, vents, finish_porch

def guess_year(D, main):
    """no tax record: tall and flat is recent, small and low is old, the measured wall colour breaks ties"""
    h = main.eave-main.g; a = main.area; c = wallcol.get(D.m); brick = c is not None and c[0][0] > 1.5*c[0][2] and c[0][0] < .32; p = [.5, .35, .15] if h < 13 and brick else [.12, .33, .55] if h > 13 else [.28, .42, .3]; return int(D.rng.choice([1912, 1968, 2006], p=p))

def levels(D, b, g0, gfh, h, minh=2.5):
    """floor heights of a block from its eaves: list of floor levels, ground floor first"""
    he = b.eave-g0
    if he < gfh*1.35: return [g0], he
    n = 1+max(0, int(round((he-gfh)/h))); hs = (he-gfh)/max(1, n-1) if n > 1 else he
    if n > 1 and hs < minh: n -= 1; hs = (he-gfh)/max(1, n-1) if n > 1 else he
    return [g0]+[g0+gfh+k*hs for k in range(n-1)], hs

def fronts(D):
    """walls by how much they look at the street: front (list), sides, back"""
    W = [w for b in D.B for w in b.walls if b.tag != "open"]; F = [w for w in W if street_side(D.m, w) > .72 and w.L > 2.5 and w.on is None]; return F, [w for w in W if w not in F]

def plant_(D, extra=True):
    """measured roof plant, plus the small stuff no survey sees"""
    from shapely.geometry import Point, box
    m, rng = D.m, D.rng; n = 0
    for p in m["plant"][:14]:
        u0, u1, v0, v1 = p["rect"]; h = p["top"]-p["base"]
        if h < .5 or (u1-u0) < .5 or (v1-v0) < .5 or not any(b.flat and b.poly.buffer(-.2).contains(box(u0, v0, u1, v1)) and abs(b.eave-D.z-p["base"]) < 1.2 for b in D.B): continue
        k = 1 if h > 2.1 and (u1-u0)*(v1-v0) > 7 else 0; D.add("plant", C(u0), C(u1), C(v0), C(v1), C(p["base"]-.05), C(p["top"]), k); n += 1
    for b in D.B:
        if not b.flat or b.area < 45 or not extra: continue
        z = b.eave; k = min(26, int(b.area/55*rng.uniform(.6, 1.3))); x0, y0, x1, y1 = b.bb; R = b.poly.buffer(-1.1); occ = [box(p["rect"][0]-.5, p["rect"][2]-.5, p["rect"][1]+.5, p["rect"][3]+.5) for p in m["plant"]]
        for _ in range(k*5):
            if k <= 0: break
            u, v = rng.uniform(x0, x1), rng.uniform(y0, y1); q = Point(u, v)
            if not R.contains(q) or any(o.contains(q) for o in occ): continue
            r = rng.random()
            if r < .16 and b.area > 160:
                w, d, h = rng.uniform(1.1, 2.4), rng.uniform(.9, 1.6), rng.uniform(.8, 1.5)
                if not b.poly.buffer(-.5).contains(box(u-w/2, v-d/2, u+w/2, v+d/2)): continue
                D.add("plant", C(u-w/2), C(u+w/2), C(v-d/2), C(v+d/2), C(z-D.z), C(z+h-D.z), 0); occ.append(box(u-w, v-d, u+w, v+d))
            else: D.add("vent", C(u), C(v), C(z-D.z), 0 if r < .55 else 2 if r < .85 else 3)
            k -= 1

def roofing(D, pitched=None, w=.3):
    roof = D.m["roofing"]; rt = pitched or (roof["pitched"] if roof["pitched"] in MAT else "asphalt_shingle"); g = roof["src"] == "guess"; tn = MAT[rt]["tint"]
    if tn: D.paint("roof", rt, roof["tint"] if not g else "#55534f", w)
    else: D.mat("roof", rt, (1, 1, 1), w)
    D.mats[RO["roof2"]] = D.mats[RO["roof"]]; r = D.rng.random(); D.paint("flat", "roof_membrane", roof["flat_tint"] if not g else "#5a5b5d" if r < .45 else "#8f8f8b" if r < .75 else "#c9c8c2", .45)
    for b, q in zip(D.B, D.roles): q["roof"] = RO["flat"] if b.flat else RO["roof"]

BRICK = {"red": "brick_red_new", "old": "brick_red_old", "buff": "brick_buff", "brown": "brick_brown", "orange": "brick_orange", "painted": "brick_painted"}

def rows(D, w, fl, hs, spec, skip=0, z_top=None):
    """regular windows on a wall: spec = dict(st, bay, W, H, sill, m) with sill above each floor"""
    n = max(1, int((w.L-2*spec.get("m", .5))/spec["bay"]+.35)); xs = D.bays(w.L, n, spec.get("m", .5)); k = 0
    for i, z in enumerate(fl):
        if i < skip: continue
        H = min(spec["H"], hs-spec["sill"]-.35) if i else min(spec.get("H0", spec["H"]), (fl[1]-fl[0] if len(fl) > 1 else hs)-spec["sill"]-.35)
        if H < .5: continue
        for x in xs: k += D.window(w, spec["st"] if i or "st0" not in spec else spec["st0"], x, z+spec["sill"], min(spec["W"], w.L/n-.25), H, m=.05, drop=.12)
    return xs, k

def entrance(D, w, z, st, W, H, solid=True, canopy=False):
    for q in (.5, .36, .64, .25, .75, .12, .88):
        x = w.L*q
        if D.door(w, st, x, z, W, H, m=.15, drop=.1):
            g = w.gz(x)
            if z-g > .12: D.add("stoop", w.gi, C(x), C(W+1.0), C(1.5), C(z-.02-D.z), C(g-D.z), 3 if z-g > .5 else 0, 1)
            if canopy: D.add("panel", w.gi, C(x-W/2-.5), C(x+W/2+.5), C(z+H+.12-D.z), C(z+H+.4-D.z), 1500, RO["metal"])
            return x
    return None

def way_in(D, W, z, st, w_, h_, canopy=False):
    """the entrance on the first wall that has room for it, smaller where it must be"""
    for k in (1., .8, .62):
        for w in W:
            if w.L > w_*k+.5 and w.on is None and D.B[w.block].tag != "open" and w.gz(w.L/2) < z+.6 and entrance(D, w, z, st, w_*k, min(h_, h_*k+.5), canopy=canopy) is not None: return w
    for w in W:                                                            # nothing at floor level: a door at the ground
        if w.on is None and w.L > 1.6 and D.B[w.block].tag != "open":
            g = max(w.g)+.05
            for q in (.5, .3, .7, .15, .85):
                if D.door(w, D.st(*dr(kind=3 if D.period in ("shed", "mid", "brutal") else 1, cas=0, depth=90, lit=20)), w.L*q, g, 1.0, 2.1, m=.1, drop=.1): return w

def shops(D, w, z, h, awn=.5, names=()):
    """a run of shopfronts along a street wall, one shop every 6 to 9 m, or as many as there are names. names: [(s along the wall, name)]"""
    rng = D.rng; L = w.L-.6; n = max(1, int(round(L/7.2)), min(len(names), int(L/3.4))); u = L/n; who = {}
    for s, q in sorted(names):
        k = min((k for k in range(n) if k not in who), key=lambda k: abs(.3+u*(k+.5)-s), default=None)
        if k is not None: who[k] = q
    for i in range(n):
        a = .3+u*i+.18; e = a+u-.36; g = max(w.gz(a), w.gz(e)) if w.on is None else z; b = max(z, min(g+.03, z+.9)) if g > z else z            # a sloping pavement
        if e-a < 1.6 or not w.clear(a, e, g+.2, z+h-1.0, .02) or any(a < q[1]+.1 and e > q[0]-.1 and z < q[3] and z+h-1 > q[2] for q in w.op): continue
        q = who.get(i); nb = max(1, int(round((e-a)/1.65))); d = int(rng.integers(nb)); zt = z+h-1.05
        if zt-b < 2.1: continue
        w.op.append((a, e, b, zt, "s")); lit = 97 if q else int(rng.choice([35, 80, 97])); D.add("shop", w.gi, C(a), C(e), C(b+.02-D.z), C(zt-D.z), int(rng.choice([0, 35, 50, 60])), nb, d, int(rng.choice([0, 0, 90, 120])) if zt-b > 2.5 else 0, int(rng.choice([0, 55, 70])) if zt-b > 2.7 else 0, lit)
        col = lin(["#20262b", "#5c1f1b", "#23402f", "#d9d4c6", "#2c3f5e", "#8b2a20", "#3a332c", "#c9a13b"][rng.integers(8)]); S = signtable(); t = S["names"].get(q) if q else None; D.add("panel", w.gi, C(a), C(e), C(zt+.12-D.z), C(z+h-.24-D.z), 60, RO["accent"] if rng.random() < .5 else RO["metal"])
        if t:
            H_ = min(.62, (e-a-.3)/t[1]); W_ = H_*t[1]; c = (a+e)/2; y = zt+.12+(h-1.05+.0-(h-1.05))+((z+h-.24)-(zt+.12)-H_)/2; D.add("sign", w.gi, C(c-W_/2), C(c+W_/2), C(y-D.z), C(y+H_-D.z), 110, t[0], 0); col = t[2]
            if rng.random() < .4: D.add("sign", w.gi, C(a+.2), C(a+.2+min(1.5, .42*t[1])), C(zt+.75-D.z), C(zt+.75+.42-D.z), 60, t[0], 1)
        if rng.random() < awn: k = [round(255*min(1, c)) for c in col]; D.add("awning", w.gi, C(a+.05), C(e-.05), C(zt+.1-D.z), 75, 110, *k, 22)
_S = None
def signtable():
    global _S
    if _S is None:
        try: _S = json.load(open(os.path.expanduser("~/data/facades/signs.json")))
        except Exception: _S = dict(names={}, rects=[])
    return _S
_N = None
def shopnames(m):
    global _N
    if _N is None:
        try: _N = json.load(open(os.path.expanduser("~/data/facades/shops.json")))
        except Exception: _N = {}
    return _N.get(m["id"], [])
def name_walls(D):
    """each known shop goes to the street wall nearest to its mark on the map: {wall: [(s, name)]}"""
    out = {}; f = [*D.m["origin"][:2], D.m["rot"]]
    for q in shopnames(D.m):
        u, v = shell.to_local(q["x"], q["y"], f); best = None
        for w in D.walls:
            if w.on is not None or w.L < 3 or D.B[w.block].tag == "open": continue
            t = ((w.b[0]-w.a[0])/w.L, (w.b[1]-w.a[1])/w.L); s = (u-w.a[0])*t[0]+(v-w.a[1])*t[1]; d = abs((u-w.a[0])*w.n[0]+(v-w.a[1])*w.n[1])+max(0, -s, s-w.L)*1.5-3.5*max(0, street_side(D.m, w))-min(w.L, 12)*.1
            if best is None or d < best[0]: best = (d, w, min(max(s, 1), w.L-1))
        if best: out.setdefault(best[1].gi, []).append((best[2], q["name"]))
    return out

def block(D, ground, k=None):
    """town blocks: flats, shops below flats, hotels, offices"""
    m, rng, B = D.m, D.rng, D.B; D.kind = "block"; use = m["use"]; F, S = fronts(D); main = houses.biggest(B); k_ = dict(k or {}); yr = k_.get("year") or m["year"] or guess_year(D, main); old = yr < 1942; new = yr > 1992; shop = k_.get("shop", use in ("mixed", "shop") or (use == "hotel" and rng.random() < .5))
    NW = name_walls(D); shop = shop or bool(NW); F = F+[w for w in D.walls if w.gi in NW and w not in F]; S = [w for w in S if w not in F]; wood = not main.flat and m["area"] < 450 and m["storeys"] <= 3
    F = F or [max((w for w in main.walls), key=lambda w: street_side(m, w)*3+w.L/30)] if main.walls else []
    g0 = float(np.median([w.gz(w.L/2) for w in F if w.on is None])) if any(w.on is None for w in F) else main.g; gfh = (3.5 if wood else 4.1) if shop else 3.35 if not old else 3.5; z = g0+(.05 if shop else .25 if new else .6); D.zf = z
    # what it is built of
    r = rng.random(); acc = None
    if old: wall = ("brick_red_old", (1, 1, 1)) if r < .62 else ("brick_buff", (1, 1, 1)) if r < .76 else ("brick_painted", ["#cfc6b2", "#a8a59b", "#e2ded2", "#7d8a86"][rng.integers(4)]) if r < .9 else ("stucco", "#cdc4ae")
    elif new: wall = ("brick_red_new", (.95, .97, 1)) if r < .42 else ("brick_orange", (.85, .9, .95)) if r < .56 else ("brick_brown", (1, 1, 1)) if r < .66 else ("stucco", ["#d8cfba", "#c5b79a", "#b9bbb8", "#a9886a"][rng.integers(4)]) if r < .86 else ("metal_panel_grey", (1, 1, 1)); acc = ("stucco", ["#d9d2c1", "#b8a988", "#8e9ba0", "#e3ded0", "#a25a40"][rng.integers(5)]) if r < .66 and rng.random() < .7 else ("metal_panel_grey", (.95, .97, 1)) if rng.random() < .5 else ("enamel_panel", ["#5b6b72", "#a8a394", "#3e4a50"][rng.integers(3)])
    else: wall = ("brick_red_new", (1, .97, .95)) if r < .5 else ("brick_brown", (1.1, 1.05, 1)) if r < .68 else ("brick_buff", (1, 1, 1)) if r < .84 else ("concrete_block", "#c9c4b4"); acc = ("enamel_panel", ["#6f7f82", "#8c8370", "#52616b", "#c9c2ad"][rng.integers(4)]) if rng.random() < .45 else None
    c = wallcol.wall(m, "old" if old else "new" if new else "mid"); wall = k_.get("wall") or c or wall; acc = k_.get("accent", acc)
    if wood and not k_: b_, t_, d_ = houses.pick_paint(D); wall = ("clapboard", b_); old = True; acc = None
    D.mat("wall", *wall, .35 if old else .15); D.mats[RO["gable"]] = D.mats[RO["wall"]]; acc and D.mat("accent", *acc, .15)
    if not acc: D.mat("accent", "metal_dark", "#2b2c2c", .1)
    D.mat("base", "limestone_smooth" if new and rng.random() < .4 else "concrete_smooth" if not old else "llenroc_rubble", (1, 1, 1), .4); D.mat("stone", "limestone_smooth" if rng.random() < .6 else "concrete_precast", (1, 1, 1), .4); D.paint("trim", "paint_smooth", "#e4dfd0" if rng.random() < .5 else "#4b4a43" if old else "#d7d5cc", .3)
    dark = rng.random() < (.55 if new else .3); D.paint("sash", "paint_smooth" if old or not dark else "metal_dark", "#2c2f2f" if dark else "#e6e4dc", .15); D.mat("metal", "metal_dark" if dark else "aluminium", "#2a2b2b" if dark else (1, 1, 1), .2); D.paint("door", "paint_smooth", ["#2b332f", "#3b2a22", "#5a2520", "#24303c"][rng.integers(4)], .15); D.paint("soffit", "paint_smooth", "#cfccc2", .2); D.paint("deck", "wood_weathered", "#77716a", .4); D.paint("rail", "paint_smooth", "#e0ddd3", .2); D.mat("chimney", wall[0], wall[1] if not isinstance(wall[1], str) else "#9a9a90", .5); roofing(D)
    flat = main.flat; edge = 2 if old and flat and rng.random() < .55 else 1; D.look(edge=edge if flat else 0, parapet=.75 if old else .55+.4*rng.random(), base=z-.03 if not shop else 0, coping="metal" if not old else "stone", fascia=.22, gutter=0 if flat else 1, corner=.12 if wood else 0, frieze=.16 if wood else 0)
    # windows
    sty = k_.get("style")
    if sty == "pair": st = grid(2, 1, depth=100, frame=45, bar=45, sill=3 if "brick" in wall[0] else 4, lit=44, blind=45, kind=2); sp = dict(st=D.st(*st), bay=3.5, W=2.0, H=1.45, sill=.85, m=.6)
    elif sty == "big": st = grid(3, 1, depth=70, frame=45, bar=50, sill=4, lit=46, blind=35, kind=1, tr=.28); sp = dict(st=D.st(*st), bay=3.9, W=2.9, H=1.95, sill=.55, m=.5)
    elif wood: st = sash(cas=110, head=1, lit=42); sp = dict(st=D.st(*st), bay=2.6, W=.86, H=1.5, sill=.75, m=.4)
    elif old: st = sash(depth=110, frame=45, cas=0, head=int(rng.choice([4, 5, 6])), sill=2, shape=0, lit=42, blind=45, **(dict(ux=2, lx=2) if rng.random() < .3 else {})); st = (*st[:13], 1 if st[10] == 6 else 0, *st[14:]); sp = dict(st=D.st(*st), bay=2.7+.6*rng.random(), W=1.02, H=1.75, sill=.75, m=.5)
    elif new: k = rng.random(); st = grid(2, 1, depth=90, frame=50, bar=55, sill=4, lit=45, blind=40, kind=3 if k < .3 else 2 if k < .5 else 1, tr=0 if k < .5 else .3); sp = dict(st=D.st(*st), bay=3.1+.7*rng.random(), W=1.75, H=1.75, sill=.7, m=.6)
    else: st = grid(2, 1, depth=70, frame=45, bar=45, sill=3 if "brick" in wall[0] else 4, lit=42, blind=45, kind=2); sp = dict(st=D.st(*st), bay=3.3+.6*rng.random(), W=1.7, H=1.3, sill=.95, m=.6)
    ent = D.st(*dr(kind=2, leaves=1, tr=45 if gfh > 3.3 else 0, side=45, cas=0, depth=140, sur=0, lit=95)); s1 = D.st(*sash(depth=70, cas=0, head=5 if "brick" in wall[0] else 0, sill=2, lit=30))
    for w in F:
        b = B[w.block]; fl, hs = levels(D, b, z, gfh, 3.0)
        if not shop or w.L < 3: entrance(D, w, z, ent, 1.9, 2.75 if gfh > 3.3 else 2.3, canopy=new and rng.random() < .6) if w.L > 3.4 or len(F) == 1 else None
        else:
            if w.L > 12 and len(NW.get(w.gi, ())) < 3: D.door(w, ent, w.L*(.5 if rng.random() < .4 else .08+.02*rng.random()) if w.L > 20 else 1.3, z, 1.7, 2.7, m=.1)
            shops(D, w, z, gfh, names=NW.get(w.gi, ())); D.add("band", b.i, C(z+gfh-.2-D.z), 22, 60, 1, RO["stone"])
        up = fl[1:] if shop and w.L >= 3 else fl
        if new and len(fl) > 2 and w.L > 9 and rng.random() < .75:                       # stacks of bays or panels in a second material
            n = max(2, int((w.L-1.2)/sp["bay"]+.3)); xs = D.bays(w.L, n, .6); u = (w.L-1.2)/n; k0 = int(rng.integers(2)); proj = rng.random() < .5; z0 = fl[1]-.25; z1 = b.eave+(0 if proj else .3)
            for i, x in enumerate(xs):
                if i % 2 == k0 and w.clear(x-u*.45, x+u*.45, z0, z1-.4) and not any(x-u*.45 < q[1] and x+u*.45 > q[0] and q[3] > z0 for q in w.op):
                    if proj and z1 < min(w.ztop(x-u*.45), w.ztop(x+u*.45))+.05: zz = [v for q in fl[1:] for v in (C(q+.65-D.z), C(min(1.85, hs-1.05)))]; w.op.append((x-u*.45, x+u*.45, z0, z1, "b")); D.add("bay", w.gi, C(x-u*.44), C(x+u*.44), 75, C(z0-D.z), C(z1-.15-D.z), 0, 6, sp["st"], sp["st"], 1 if u < 3.1 else 2, RO["accent"], len(fl)-1, *zz); continue
                    D.add("panel", w.gi, C(x-u*.45), C(x+u*.45), C(z0-D.z), C(min(z1-.35, w.ztop(x-u*.45)-.05, w.ztop(x+u*.45)-.05)-D.z), 0, RO["accent"])
            for q in up: [D.window(w, sp["st"], x, q+sp["sill"], min(sp["W"], u-.5), min(sp["H"], hs-1.0), m=.05, drop=.1) for x in xs]
        else:
            xs, _ = rows(D, w, up, hs, sp)
            if not old and len(fl) > 2 and rng.random() < .4:
                for i, x in enumerate(xs[1:-1] if len(xs) > 3 else []):
                    if i % 3 == 1:
                        for q in fl[1:]: D.add("balcony", w.gi, C(x-1.35), C(x+1.35), C(q-.02-D.z), 135, 3 if rng.random() < .8 else 4, 0)
    for w in S:
        b = B[w.block]
        if b.tag == "open" or w.L < 1.4: continue
        fl, hs = levels(D, b, z, gfh, 3.0); q = dict(sp, bay=sp["bay"]*1.15); g = w.gz(w.L/2)
        xs, _ = rows(D, w, [f for f in fl if f > g-1.2], hs, q)
        if new and len(xs) > 2 and rng.random() < .35 and w.on is None and acc:      # a second material, one or two whole window columns wide
            i0 = int(rng.integers(0, len(xs)-1)); i1 = min(len(xs)-1, i0+int(rng.integers(0, 2))); u = xs[1]-xs[0]; D.add("panel", w.gi, C(xs[i0]-u/2), C(xs[i1]+u/2), C(fl[1]-.2-D.z if len(fl) > 1 else z-D.z), C(min(b.eave, w.zlow())-.1-D.z), 0, RO["accent"])
        if w.on is None and w.L > 5 and old and len(fl) > 2 and rng.random() < .3: zs = [C(f-D.z) for f in fl[:0:-1]]; x = w.L*(.3+.4*rng.random()); D.add("escape", w.gi, C(max(.3, x-2.1)), C(min(w.L-.3, x+2.1)), 125, len(zs), *zs, C(g-D.z))
        elif w.on is None and rng.random() < .4: D.door(w, D.st(*dr(kind=3, cas=0, depth=90, lit=0)), w.L*(.2+.6*rng.random()), max(z, g+.05), 1.0, 2.1)
    if not any(t in (2, 3) for t, _ in D.el): D.period = "block"; way_in(D, sorted(F+S, key=lambda w: -w.L), z, ent, 1.7, 2.6)
    # basement windows where the ground falls away
    for w in F+S:
        if w.on is None and w.L > 4 and B[w.block].tag != "open":
            g = w.gz(w.L/2); k = 0
            while z-3.0*(k+1) > g-.6 and k < 3: k += 1; rows(D, w, [z-3.0*k], 3.0, dict(sp, H=1.4))
    if old: D.add("band", main.i, C(main.eave-.9-D.z), 14, 40, 1, RO["stone"]) if edge != 2 else None
    plant_(D); chimneys(D, 1 if not flat else 2)
    if not flat: dormers(D, s1); pipes(D, 1, main.walls)

# --------------------------------------------------------------------------------------------------- halls and houses of the university
PERIOD = {"gothic": dict(wall=("llenroc_ashlar", (1, 1, 1)), trim="limestone_smooth", roof="slate_grey", gfh=3.6, h=3.2, bay=3.0), "georgian": dict(wall=("brick_red_new", (1, 1, 1)), trim="limestone_smooth", roof="slate_grey", gfh=3.7, h=3.4, bay=3.0), "early": dict(wall=("brick_buff", (1, 1, 1)), trim="limestone_smooth", roof=None, gfh=4.0, h=3.9, bay=3.5), "mid": dict(wall=("brick_red_new", (1, 1, 1)), trim="concrete_precast", roof=None, gfh=3.8, h=3.7, bay=3.2), "brutal": dict(wall=("concrete_precast", (1, 1, 1)), trim="concrete_smooth", roof=None, gfh=4.0, h=3.8, bay=3.4), "new": dict(wall=("brick_red_new", (.95, .97, 1)), trim="limestone_smooth", roof=None, gfh=4.4, h=4.0, bay=3.6), "tudor": dict(wall=("stucco", "#d3c9b2"), trim="sandstone_buff_smooth", roof="slate_mixed", gfh=3.2, h=2.9, bay=2.9), "shed": dict(wall=("metal_panel_light", "#cfccc0"), trim="metal_dark", roof="standing_seam", gfh=4.5, h=4.0, bay=6.)}

def hall(D, ground, k=None):
    """k: period and overrides from known.py"""
    m, rng, B = D.m, D.rng, D.B; D.kind = "hall"; k = dict(k or {}); main = houses.biggest(B); yr = m["year"] or 0
    p = k.get("period") or ("shed" if m["use"] in ("industrial", "barn", "tank") else ("tudor" if main.slope > .5 and rng.random() < .5 else "georgian") if m["use"] == "fraternity" else "georgian" if not main.flat and main.slope > .35 else "early" if yr and yr < 1935 else "new" if yr > 1990 else "mid"); q = dict(PERIOD[p]); q.update({a: b for a, b in k.items() if a != "period"}); D.period = p
    if "wall" not in k: q["wall"] = (m.get("walling") or {}).get("mat") and ((m["walling"]["mat"]), (1, 1, 1)) or wallcol.wall(m, {"gothic": "stone", "georgian": "old", "early": "old", "tudor": "tudor", "mid": "mid", "brutal": "mid", "new": "new", "shed": "shed"}[p]) or q["wall"]
    W = [w for b in B for w in b.walls if w.on is None]; g0 = float(np.median([w.gz(w.L/2) for w in W for _ in range(max(1, int(w.L/3)))])) if W else main.g; F, S = fronts(D); fr = max(F or main.walls, key=lambda w: w.L+(8 if w.block == main.i else 0)) if (F or main.walls) else None; gf = fr.gz(fr.L/2) if fr is not None and fr.on is None else g0; z = max(gf+q.get("rise", {"gothic": .5, "georgian": .8, "early": .9, "tudor": .45}.get(p, .15)), min(g0+.15, gf+1.6)); D.zf = z; brick = "brick" in q["wall"][0]; stone = p == "gothic"
    D.mat("wall", *q["wall"], {"gothic": .4, "georgian": .3, "early": .35, "tudor": .35}.get(p, .18)); D.mats[RO["gable"]] = D.mats[RO["wall"]]; D.mat("stone", q["trim"] if MAT[q["trim"]]["kind"] == "wall" else "limestone_smooth", (1, 1, 1), .4); D.mat("base", q.get("base", "llenroc_rockface" if p in ("gothic", "tudor") else q["trim"] if p in ("georgian", "early") else "concrete_smooth"), (1, 1, 1), .45); D.paint("trim", "paint_smooth", q.get("paint", "#e6e2d6" if p in ("georgian", "early") else "#4a3c30" if p == "tudor" else "#c9c7be"), .3); dark = q.get("dark", p in ("gothic", "tudor", "brutal", "new") or rng.random() < .3); D.paint("sash", "metal_dark" if dark and p in ("new", "brutal", "gothic") else "paint_smooth", q.get("sash", "#2b2d2c" if dark else "#e8e5dc"), .2); D.mat("metal", "metal_dark" if dark else "aluminium", "#2b2c2b" if dark else (1, 1, 1), .2); D.paint("door", "wood_door" if p in ("gothic", "tudor", "georgian") else "paint_smooth", "#5a3218" if p in ("gothic", "tudor") else q.get("door", "#26332d"), .2); D.paint("accent", "enamel_panel" if p == "mid" else "spandrel_glass" if p == "new" else "paint_smooth", q.get("panel", ["#6f8387", "#87806c", "#4f626e", "#a9a796"][rng.integers(4)] if p != "new" else "#3c474c"), .15); D.paint("soffit", "paint_smooth", "#d5d1c5", .2); D.mat("chimney", q["wall"][0], q["wall"][1], .5); D.paint("deck", "wood_weathered", "#7d766c", .4); D.paint("rail", "paint_smooth", "#e4e0d4", .2)
    roofing(D, q["roof"] if m["roofing"]["src"] == "guess" or k.get("roof") else None); flat = main.flat; D.look(edge=k.get("edge", 2 if p == "early" and flat else 1), parapet=q.get("parapet", .9 if p in ("early", "gothic") else .45), base=z-.02, coping="stone" if p in ("gothic", "georgian", "early", "brutal", "tudor") else "metal", fascia=.22, gutter=2 if p in ("gothic", "georgian", "tudor") else 1, boxed=1 if p == "georgian" else 0)
    # window recipes
    H, W_, sill = q.get("H"), q.get("W"), q.get("sill", .85)
    if p == "gothic": st = grid(q.get("nx", 3), 1, depth=150, frame=35, bar=90, sill=2, head=4, kind=3, tr=.68, lit=40, blind=30); H, W_ = H or 1.75, W_ or 1.75
    elif p == "georgian": st = sash(3, 2, 3, 2, depth=110, frame=45, cas=0, head=q.get("head", 8 if rng.random() < .4 else 5), sill=2, lit=42, blind=35); H, W_ = H or 1.85, W_ or 1.08
    elif p == "early": st = sash(q.get("nx", 2), 1, q.get("nx", 2), 1, depth=140, frame=50, cas=0, head=q.get("head", 5), sill=2, lit=45, blind=30, group=q.get("group", 2), mul=140); H, W_ = H or 2.2, W_ or 2.3
    elif p == "tudor": st = grid(q.get("nx", 3), 1, depth=70, frame=40, bar=60, cas=90, proj=25, head=1, sill=1, kind=3, tr=0, lit=45, blind=30); H, W_ = H or 1.4, W_ or 1.8
    elif p == "mid": st = grid(2, 1, depth=90, frame=45, bar=50, sill=4, kind=4, tr=.34, lit=45, blind=45); H, W_ = H or 1.95, W_ or q["bay"]-.5
    elif p == "brutal": st = grid(2, 1, depth=260, frame=50, bar=60, sill=0, kind=1, lit=45, blind=35); H, W_ = H or 1.9, W_ or 1.5
    elif p == "new": st = grid(2, 1, depth=110, frame=50, bar=50, sill=4, kind=1, tr=.32, lit=50, blind=25); H, W_ = H or 2.35, W_ or 2.0
    else: st = grid(4, 1, depth=70, frame=45, bar=45, sill=4, kind=1, lit=25, blind=10); H, W_, sill = H or 1.1, W_ or 3.2, 2.6
    sp = dict(st=D.st(*st), bay=q["bay"], W=W_, H=H, sill=sill, m=q.get("m", .55)); ent = D.st(*dr(kind=2 if p in ("mid", "new", "brutal", "shed") else 0 if p != "early" else 1, leaves=2, tr=70 if p != "tudor" else 0, side=0 if p in ("gothic", "tudor", "georgian") else 60, cas=0 if p != "georgian" else 90, depth=180, sur={"georgian": int(rng.choice([1, 2])), "gothic": 3, "early": 3}.get(p, 0), lit=90))
    if fr is not None: way_in(D, [fr]+[w for w in sorted(F+S, key=lambda w: -w.L-(9 if w in F else 0)) if w is not fr], z, ent, 1.9 if p in ("gothic", "tudor", "georgian") else 3.0, 2.9 if p != "tudor" else 2.2, canopy=p in ("mid", "new"))
    ribbon = p == "mid" and q.get("ribbon", rng.random() < .5)
    for b in B:
        if b.tag == "open": continue
        fl, hs = levels(D, b, z, q["gfh"], q["h"])
        for w in b.walls:
            if w.L < 1.6: continue
            g = w.gz(w.L/2) if w.on is None else -1e9; blank = p in ("mid", "brutal", "shed") and w.L < 14 and w.kind != "eave" and rng.random() < .3
            if blank and w is not fr:                                      # an end wall: stairs behind a tall strip of glass, a louvre, a way out
                h = min(w.top[0][1], w.top[-1][1])-z
                if h > 4 and w.L > 5: x = w.L*rng.choice([.22, .5, .78]); [D.window(w, sp["st"], x, z+q_*hs+(2.6 if q_ == 0 else .5), 1.5, hs-.7 if q_ else max(.8, hs-3.1), m=.05, drop=.15) for q_ in range(int(h/hs))]
                if w.on is None and g > z-1.5: D.door(w, D.st(*dr(kind=3, cas=0, depth=90, lit=10)), w.L*rng.choice([.22, .5, .78]), max(z, g+.05), 1.05, 2.15, m=.1)
                if h > 3.5: D.add("louvre", w.gi, 0, C(w.L*.9-.5), C(b.eave-1.3-D.z), C(.9), C(.7)) if w.L > 6 and rng.random() < .5 and D.fits(w, w.L*.9-.5, w.L*.9+.4, b.eave-1.3, b.eave-.6) else None
                continue
            s2 = sp
            if p in ("gothic", "tudor", "georgian") and w.L < 3.4: s2 = dict(sp, W=min(sp["W"], w.L-1.1), bay=9)
            xs, n = rows(D, w, fl, hs, s2)
            if w.on is None and z-g > 2.4: rows(D, w, [z-3.2*(i+1) for i in range(3) if z-3.2*(i+1) > g-.9], 3.2, dict(s2, H=min(H, 1.7)))
            if ribbon and n and w.L > 8 and len(fl) > 1:
                u = (w.L-1.1)/len(xs)
                for i, f in enumerate(fl[1:]):
                    for x in xs:
                        if D.fits(w, x-W_/2, x+W_/2, f-.55, f+sill-.06, .0, .1): D.add("panel", w.gi, C(x-W_/2), C(x+W_/2), C(f-.5-D.z), C(f+sill-.05-D.z), 0, RO["accent"])
            # attic gable windows
            pk = max(w.top, key=lambda q: q[1]); gh = pk[1]-min(w.top[0][1], w.top[-1][1])
            if w.kind == "rake" and gh > 2.8 and p in ("gothic", "georgian", "tudor"): D.window(w, sp["st"], pk[0], b.eave+.5, min(W_, 1.3), min(1.5, gh*.38), drop=.35)
        if p == "tudor" and len(fl) > 1: D.add("bands", b.i, C(fl[1]-.25-D.z), RO["wall"]) 
    if p in ("georgian", "early", "gothic"):
        for b in B:
            if b.tag != "open" and b.area > 60: D.add("band", b.i, C(z-.06-D.z), 16, 45, 1, RO["stone"]); (b.eave-z > 6.5) and p != "gothic" and D.add("band", b.i, C(z+q["gfh"]-.15-D.z), 18, 35, 1, RO["stone"])
        if p == "georgian": [D.add("band", b.i, C(b.eave-.62-D.z), 40, 130, 2, RO["trim"]) for b in B if not b.flat and b.tag != "open" and b.area > 60]
    if p == "tudor": D.mat("wall", *q.get("ground", ("llenroc_ashlar", (1, 1, 1))) if rng.random() < .5 else q["wall"], .35)
    plant_(D, flat); chimneys(D, 4 if p in ("gothic", "tudor", "georgian") else 1)
    if not flat: dormers(D, D.st(*(grid(2, 1, depth=50, cas=70, proj=18, frame=40, bar=45, head=1, sill=1, kind=3) if p in ("gothic", "tudor") else sash(3, 2, 3, 2, cas=80))), limit=14, front="gable" if p in ("tudor", "gothic") else "trim", cheek="roof"); pipes(D, 1, [w for b in B for w in b.walls])

def church(D, ground, k=None):
    k = dict(k or {}); D.rng.random(); hall(D, ground, dict(dict(period="gothic", wall=k.get("wall", ("llenroc_ashlar", (1, 1, 1)) if D.rng.random() < .4 else ("brick_red_old", (1, 1, 1))), nx=2, W=1.3, H=3.0, sill=1.2, gfh=9., h=6., bay=3.4), **{a: b for a, b in k.items() if a != "wall"})); D.kind = "church"

def parking(D, ground, k=None):
    m, rng, B = D.m, D.rng, D.B; D.kind = "parking"; D.mat("wall", "concrete_precast", (1, 1, 1), .35); D.mats[RO["gable"]] = D.mats[RO["wall"]]; D.mat("base", "concrete_smooth", (.9, .9, .9), .4); D.mat("stone", "concrete_precast", (1, 1, 1), .4); D.mat("metal", "aluminium", (.8, .8, .8), .3); D.mat("sash", "concrete_smooth", (.75, .75, .75), .4); D.mat("trim", "concrete_precast", (1, 1, 1), .35); D.mat("flat", "concrete_smooth", (.8, .8, .8), .5); roofing(D); D.mat("flat", "concrete_smooth", (.8, .8, .8), .5); D.look(edge=1, parapet=1.0, base=0, coping="stone")
    st = D.st(*grid(1, 1, depth=400, frame=30, bar=0, sill=0, lit=96, blind=0))
    for b in B:
        n = max(1, int(round((b.eave-b.g)/3.1))); hs = (b.eave-b.g)/n
        for w in b.walls:
            if w.L < 3: continue
            nb = max(1, int(round(w.L/7.5))); u = w.L/nb
            for i in range(n):
                for x in D.bays(w.L, nb): D.window(w, st, x, b.g+i*hs+(1.05 if i else .1), u-.7, hs-1.55 if i else hs-.6, m=.05, drop=.05)

def greenhouse(D, ground, k=None):
    m, rng, B = D.m, D.rng, D.B; D.kind = "greenhouse"; D.mat("wall", "spandrel_glass", "#8fa3a0", .1); D.mats[RO["gable"]] = D.mats[RO["wall"]]; D.mat("base", "concrete_block", (.95, .95, .92), .4); D.mat("trim", "aluminium", (1, 1, 1), .2); D.mat("sash", "aluminium", (1, 1, 1), .2); D.mat("metal", "aluminium", (1, 1, 1), .2); D.mat("soffit", "aluminium", (1, 1, 1), .2); D.paint("roof", "enamel_panel", "#b9c4c2", .1); D.mats[RO["roof2"]] = D.mats[RO["flat"]] = D.mats[RO["roof"]]; D.look(fascia=.1, gutter=1, base=min(w.g[0] for b in B for w in b.walls)+.8 if any(b.walls for b in B) else 0); D.zf = m["origin"][2]
    st = D.st(*grid(2, 2, depth=30, frame=35, bar=35, sill=0, lit=55, blind=0))
    for b in B:
        for w in b.walls:
            z = max(w.g)+.85; H = b.eave-z-.25
            if H > .6 and w.L > 1: n = max(1, int(round(w.L/2.0))); u = w.L/n; [D.window(w, st, x, z, u-.06, H, m=.0, drop=.05) for x in D.bays(w.L, n)]
