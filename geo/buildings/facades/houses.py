"""Wood-frame houses: Ithaca's gable fronts and foursquares, colonials, capes, ranches, bungalows, and the garages behind them."""
import math, numpy as np
from shapely.geometry import Point, Polygon
import shell, wallcol
from parts import *

# body, trim, door, weight: paint as one sees it on Ithaca's streets
PAINT = [("#e4e2da", "#eceae2", "#5b2a22", 26), ("#ddd3b6", "#eeebe0", "#3c4a3c", 11), ("#dbc88f", "#efece2", "#2f3d52", 8), ("#bfae90", "#ebe6d8", "#5a2b22", 8), ("#b4ac9c", "#eceae2", "#2f3b34", 8), ("#b3b6b5", "#edece6", "#6b2320", 10), ("#868c8d", "#eceae3", "#7a2a22", 8), ("#7b909e", "#ecebe4", "#dcd8cc", 9), ("#586f82", "#e9e7df", "#a33b2a", 5), ("#8a9a80", "#ebe8dc", "#4b2f24", 6), ("#6f7350", "#e2dcc6", "#6d2b22", 3), ("#3f5a48", "#e5e1d2", "#caa24a", 3), ("#752e26", "#e6e1d3", "#2b2f2e", 4), ("#66503d", "#ddd3bd", "#324238", 4), ("#494c4e", "#e6e4dc", "#b5532f", 3), ("#36455b", "#e9e7e0", "#b43a2c", 2), ("#4f7879", "#ebe8dd", "#7e2f3a", 2), ("#968dab", "#efece8", "#4b3a63", 1.5), ("#c29a45", "#ece5d0", "#3d5147", 2), ("#c4988a", "#efe9e0", "#4d5b52", 1)]

def biggest(B): return max((b for b in B if b.walls), key=lambda b: b.area*max(1, b.eave-b.g)*(1 if any(w.on is None and w.L > 2.4 for w in b.walls) else .2))

def street_side(m, w):
    """how much a wall looks at its street, -1..1"""
    if not m.get("street"): return 0.
    f = [*m["origin"][:2], m["rot"]]; u, v = shell.to_local(*m["street"][:2], f); p = w.at(w.L/2); d = (u-p[0], v-p[1]); l = max(.1, math.hypot(*d)); return (d[0]*w.n[0]+d[1]*w.n[1])/l

def roof_at(b, u, v):
    q = Point(u, v); c = [(P[0]*u+P[1]*v+P[2], P) for g, P in b.faces if g.contains(q)]; return max(c, key=lambda c: c[0]) if c else (None, None)

def chain_of(b):
    """outer walls of a small block from the house wall round and back"""
    W = b.walls; n = len(W)
    if not n: return []
    st = [i for i in range(n) if math.dist(W[i-1].b, W[i].a) > .05]
    if not st: return []
    best = []
    for i in st:
        c = [W[i]]
        while len(c) < n and math.dist(c[-1].b, W[(i+len(c)) % n].a) < .05: c.append(W[(i+len(c)) % n])
        if sum(w.L for w in c) > sum(w.L for w in best): best = c
    return best

def make_open(D, b, ground, bh=.26, t=.18):
    """a low roof on posts. Returns the line of the posts and the height under the beam"""
    c = chain_of(b); f = [*D.m["origin"][:2], D.m["rot"]]
    if not c: return None
    path = [w.a for w in c]+[c[-1].b]; top = min(w.zlow() for w in c)-t; b.tag = "open"
    for w in b.walls: w.on = b.i; w.g = [top-.02]*2
    for w in D.walls:
        hit = False
        for k, q in enumerate(w.cover):
            if q[3] == b.i: w.cover[k] = (*q[:4], top-bh*.2-.1); hit = True
        if hit and w.on == b.i or hit and w.on is not None and all(len(q) > 4 for q in w.cover):
            p = shell.to_world([w.at(.1, .5), w.at(w.L-.1, .5)], f); w.on = None; w.g = [float(x) for x in ground(p[:, 0], p[:, 1])]
    return path, top-bh, bh

def porch_el(D, path, zf, zb, bh, ck, cw, sp, rk, edge, ss, sw, zg, rf=9, zw=0, zo=0, ov=.3, skirt=1, solid=0):
    z = D.z; D.add("porch", len(path), *[C(x) for p in path for x in p], C(zf-z), C(zb-z), C(bh), ck, C(cw), C(sp), rk, edge, C(ss), C(sw), C(zg-z), rf, C(zw-z), C(zo-z), C(ov), skirt, solid, 0)

def open_low(D, main, ground):
    """low blocks along the street are porches: open them before anything else is decided, so that the wall behind them counts as a front"""
    m, rng = D.m, D.rng; out = []
    for b in D.B:
        if b is main or not 2.15 < b.eave-b.g < 4.6 or b.area > 60: continue
        c = chain_of(b)
        if not c or not any(e.nb == "high" for e in b.edges): continue
        lead = max(c, key=lambda w: w.L); dep = b.area/max(.5, max(w.L for w in c)); s = max(street_side(m, w) for w in c if w.L > 1.2) if any(w.L > 1.2 for w in c) else 0
        if dep > 3.9 or dep < .9: continue
        if rng.random() > (.93 if s > .72 else .42): continue                      # the rest are closed: sun rooms, pantries, back halls
        q = make_open(D, b, ground)
        if q: out.append(dict(path=q[0], zb=q[1], bh=q[2], rf=9, front=s > .72, zw=0, zo=0))
    return out

def porches(D, main, front, zf, ground, taste, out):
    """and the low roofs that the map left out"""
    m, rng = D.m, D.rng
    for p in m["porches"]:
        u0, u1, v0, v1 = p["rect"]; n = p["out"]; t = (-n[1], n[0]); q = [(u, v) for u in (u0, u1) for v in (v0, v1)]; S = [x[0]*t[0]+x[1]*t[1] for x in q]; E = [x[0]*n[0]+x[1]*n[1] for x in q]; s0, s1, d0, d1 = min(S), max(S), min(E), max(E); best = None
        for w in D.walls:
            if w.n[0]*n[0]+w.n[1]*n[1] < .98 or w.on is not None: continue
            d = w.a[0]*n[0]+w.a[1]*n[1]; a, e = w.a[0]*t[0]+w.a[1]*t[1], w.b[0]*t[0]+w.b[1]*t[1]; ov = min(e, s1)-max(a, s0)
            if ov > .6*(s1-s0) and abs(d-d0) < 1.2 and (best is None or ov > best[0]): best = (ov, w, d, a, e)
        if not best: continue
        _, w, d, a, e = best; s0, s1 = max(s0+.2, a+.02), min(s1-.2, e-.02); dep = d1-.3-d; zo, zw = D.z+p["low"], D.z+p["high"]
        if dep < .95 or s1-s0 < 1.3: continue
        zo = min(max(zo, zf+2.35), zf+3.2); zw = min(max(zw, zo+.16*dep), zo+.55*dep+.1); P = lambda s, r: (t[0]*s+n[0]*r, t[1]*s+n[1]*r); path = [P(s0, d), P(s0, d+dep), P(s1, d+dep), P(s1, d)]; w.cover.append((s0-a-.3, s1-a+.3, zw, -1, zo-.32))
        out.append(dict(path=path, zb=zo-.42, bh=.26, rf={"hip": 1, "gable": 3, "flat": 2 if rng.random() < .6 else 4, "shed": 0}.get(p.get("roof"), 1 if s1-s0 > 3.2 and rng.random() < .6 else 0), front=street_side(m, w) > .72, zw=zw, zo=zo, wall=w, s=(s0-a, s1-a)))
    return out

def finish_porch(D, p, zf, door, taste, ground, solid=False):
    """where the steps go, and the element itself. door = (wall, s) or None"""
    ck, cw, rk, sp = taste; f = [*D.m["origin"][:2], D.m["rot"]]; P = p["path"]; best = None
    for i in range(len(P)-1):
        a, b = P[i], P[i+1]; L = math.dist(a, b)
        if L < 1.25: continue
        t = ((b[0]-a[0])/L, (b[1]-a[1])/L); n = (t[1], -t[0]); q = ((a[0]+b[0])/2, (a[1]+b[1])/2); u, v = shell.to_local(*D.m["street"][:2], f) if D.m.get("street") else (q[0]+n[0], q[1]+n[1]); l = max(.1, math.hypot(u-q[0], v-q[1])); s = ((u-q[0])*n[0]+(v-q[1])*n[1])/l
        ss = L/2
        if door: d = door[0].at(door[1]); ss = (d[0]-a[0])*t[0]+(d[1]-a[1])*t[1]; s += .3*(door[0].n[0]*n[0]+door[0].n[1]*n[1])
        if best is None or s > best[0]: best = (s, i, min(max(ss, .75), L-.75), L, a, t, n)
    if not best: return porch_el(D, P, zf, p["zb"], p["bh"], ck, cw, sp, rk, -1, 0, 0, zf-.5, p["rf"], p["zw"], p["zo"])
    _, i, ss, L, a, t, n = best; q = shell.to_world([[a[0]+t[0]*ss+n[0]*.8, a[1]+t[1]*ss+n[1]*.8]], f); zg = float(ground(q[:, 0], q[:, 1])[0]); sw = min(1.35, L-.3)
    porch_el(D, P, zf, p["zb"], p["bh"], ck, cw, sp, rk, i, ss, sw, min(zg, zf-.12), p["rf"], p["zw"], p["zo"], .3, 1, 1 if solid else 0)

def chimneys(D, limit=2, brick=True):
    m, rng = D.m, D.rng; got = []
    for c in sorted(m["chimneys"], key=lambda c: -c.get("n", 5)):
        if len(got) >= limit or c.get("n", 5) < 2 or c["top"]-c["base"] < .5: continue
        u, v = c["at"]; b = next((b for b in D.B if b.poly.contains(Point(u, v))), None)
        if not b or any(math.dist((u, v), g) < 3 for g in got): continue
        z, P = roof_at(b, u, v)
        if z is None: continue
        w = .5+.32*rng.random() if brick else .8; d = .5+.12*rng.random(); top = min(max(D.z+c["top"], min(z+1.0, b.ridge+.55)), b.ridge+1.5)
        if b.poly.exterior.distance(Point(u, v)) < .55: continue
        got.append((u, v)); D.add("chimney", C(u), C(v), C(w), C(d), C(z-.6*math.hypot(P[0], P[1])-.25-D.z), C(top-D.z), 0, 1 if w < .66 else 2)
    return got

def dormers(D, st, zbase=None, limit=6, front="wall", cheek="wall"):
    """measured dormers, their roofs carried back exactly to where they meet the big one"""
    m = D.m; got = []
    for d in sorted(m["dormers"], key=lambda d: -d.get("n", 9)*d["w"]):
        if len(got) >= limit or d.get("n", 9) < 5 or d["w"] < 1.1: continue
        u, v = d["at"]; n = d["out"]; b = next((b for b in D.B if b.poly.contains(Point(u-n[0]*.3, v-n[1]*.3))), None)
        if not b or b.tag == "open": continue
        z, P = roof_at(b, u-n[0]*.3, v-n[1]*.3)
        if z is None: continue
        s = -(P[0]*n[0]+P[1]*n[1])
        if s < .25 or any(abs((u-g[0])*n[1]-(v-g[1])*n[0]) < (d["w"]+g[2])/2+.2 and n == g[3] for g in got): continue
        w = min(d["w"], 9.); base = z-.3*s; H = [(r, roof_at(b, u-n[0]*r, v-n[1]*r)[0]) for r in np.arange(.1, 12, .15)]; H = [(r, h) for r, h in H if h is not None]; peak = max((h for _, h in H), default=0)-.04
        kind = 0 if d["kind"] == "gable" and w < 4.4 else 1; eave = max(D.z+d["eave"], base+1.2); top = max(D.z+d["top"], eave+(w*.26 if kind == 0 else .12)); top = min(top, peak)
        if kind == 0: eave = min(eave, top-w*.22)
        else: eave = min(eave, top-.08)
        if eave-base < 1.05:                                               # too low for a window: bring the front forward, down the slope
            k = min((1.05-(eave-base))/s, 1.6); u, v = u+n[0]*k, v+n[1]*k; base -= k*s
        if not b.poly.contains(Point(u+n[0]*.12, v+n[1]*.12)) or eave-base < .85: continue
        H = [(r, roof_at(b, u-n[0]*r, v-n[1]*r)[0]) for r in np.arange(.05, 14, .1)]; H = [(r, h) for r, h in H if h is not None]; back = lambda z: next((r for r, h in H if h >= z-.01), None); DE, DR = back(eave), back(top)
        if DE is None or DR is None or DR < DE: continue
        nw = max(1, int(round(w/1.75))) if w > 2.2 else 1; ww = min(.8, (w-.35)/nw-.12); wh = min(1.3, eave-base-.4)
        if ww < .4 or wh < .45: continue
        got.append((u, v, w, n)); D.add("dormer", C(u), C(v), round(math.atan2(n[1], n[0])*1000), C(w), C(base-D.z), C(eave-D.z), C(top-D.z), C(DE), C(DR), kind, st, nw, C(eave-base-.18-wh), C(ww), C(wh), C(.18), RO[front], RO[cheek])
    return got

def pipes(D, gutter, walls):
    """downpipes at the corners of eave walls"""
    if not gutter: return
    for w in walls:
        if w.kind != "eave" or w.on is not None or w.L < 3 or w.edge.o < .05: continue
        ends = [.16, w.L-.16] if w.L > 9 else [.16 if D.rng.random() < .5 else w.L-.16]
        for s in ends:
            if any(q[0]-.1 < s < q[1]+.1 for q in w.op) or any(c[0]-.1 < s < c[1]+.1 for c in w.cover): continue
            z = min(w.edge.za, w.edge.zb); D.add("downpipe", w.gi, C(s), C(z-.13-D.z), C(w.gz(s)-D.z), C(w.edge.o), 0)

def vents(D, n):
    rng = D.rng
    for _ in range(n):
        b = max(D.B, key=lambda b: b.area*rng.random()); g, P = b.faces[rng.integers(len(b.faces))]
        if g.area < 6: continue
        x0, y0, x1, y1 = g.bounds
        for _ in range(8):
            u, v = rng.uniform(x0, x1), rng.uniform(y0, y1)
            if g.buffer(-.7).contains(Point(u, v)): D.add("vent", C(u), C(v), C(P[0]*u+P[1]*v+P[2]-D.z), 0 if rng.random() < .75 else 1); break

def guess_style(D):
    """no tax record: steep and tall is old, low and flat-pitched is a ranch"""
    main = biggest(D.B); h = main.eave-main.g; return "Old style" if main.slope > .62 or h > 5.6 else "Ranch" if h < 3.4 and main.slope < .5 else "Cape cod" if h < 3.8 else "Colonial"

def pick_paint(D, col=None):
    rng = D.rng
    if col is None: q = np.array([p[3] for p in PAINT]); return PAINT[int(rng.choice(len(PAINT), p=q/q.sum()))][:3]
    c = np.array(lin(col)); d = [np.abs(np.log(np.array(lin(p[0]))+.02)-np.log(c+.02)).sum() for p in PAINT]; return (tuple(col), *PAINT[int(np.argmin(d))][1:3])

def house(D, ground, k=None):
    k_ = dict(k or {}); c = wallcol.get(D.m); colour = lin(k_["body"]) if "body" in k_ else wallcol.paint(c, D.rng) if c is not None else None
    m, rng, B = D.m, D.rng, D.B; D.kind = "house"; sty = k_.get("style") or m["style"] or guess_style(D); yr = k_.get("year") or m["year"] or (1905 if sty == "Old style" else 1955); old = sty in ("Old style", "Mansion", "Cottage", "Bungalow") and yr < 1935
    main = biggest(B); low = open_low(D, main, ground); W = [w for w in main.walls if w.on is None and w.L > 2.4] or main.walls
    front = max(W, key=lambda w: street_side(m, w)+min(w.L, 14)/45-(.6 if w.cover and w.cover[0][1]-w.cover[0][0] > .8*w.L and w.cover[0][2]-main.g > 3.6 else 0))
    gf = (front.gz(0)+front.gz(front.L))/2; hi = max(max(w.g) for w in W); rise = {"Ranch": .3, "Cape cod": .38, "Colonial": .42, "Contemporary": .3}.get(sty, .62+.25*rng.random() if old else .45)
    zf = max(gf+rise, min(hi+.12, gf+2.3), max(front.g)+.18); zf = min(zf, main.eave-2.35)
    for p in low:                                                           # a measured porch roof says how high the floor can be
        if p["front"]: zf = max(min(zf, p["zb"]+p["bh"]*.8-.1-2.12), gf+.17)
    for p in m["porches"]:
        if p["low"] > 1.9: zf = max(min(zf, D.z+p["low"]-.18-2.2), gf+.17)
    he = main.eave-zf; n = max(1, int(round((he-.1)/2.75))); hs = float(np.clip((he-.05)/n, 2.45, 3.15)); fl = [zf+k*hs for k in range(n)]; D.zf = zf
    # materials
    body, trim, door = pick_paint(D, colour); wd = {"Contemporary": .5}.get(sty, 0); weather = .12+.35*rng.random() if old else .1+.15*rng.random(); sid = "wood_weathered" if rng.random() < wd else "shingle_siding" if old and rng.random() < .09 else "stucco" if old and rng.random() < .035 else "clapboard"
    brickish = colour is not None and "body" not in k_ and wallcol.brick(colour)
    if brickish and rng.random() < (.45 if sty != "Old style" else .3): sid = "brick"; D.mat("wall", *wallcol.nearest_brick(colour, old), .35 if old else .2)
    elif sid == "wood_weathered": D.paint("wall", sid, "#7d6a55", .4)
    else: D.paint("wall", sid, body, weather)
    fancy = old and rng.random() < .34; 
    if fancy: D.paint("gable", "shingle_siding", body if rng.random() < .5 else tuple(min(.8, c*(.7+.7*rng.random())) for c in lin(body)), weather)
    else: D.mats[RO["gable"]] = D.mats[RO["wall"]]
    D.paint("trim", "paint_smooth", trim, weather*.8); dark = rng.random() < .13; D.paint("sash", "paint_smooth", "#2d302e" if dark else trim if old else "#eceae4", .15); D.paint("soffit", "paint_smooth", trim, .2); D.paint("rail", "paint_smooth", trim, weather); D.paint("door", "paint_smooth", door, .1); D.paint("accent", "paint_smooth", ["#20302a", "#27303f", "#3a1f1b", "#1f2123"][rng.integers(4)], .2)
    if old: D.mat("base", "llenroc_rubble" if rng.random() < .55 else "concrete_block", (.95, .95, .95), .5)
    else: D.mat("base", "concrete_block" if rng.random() < .6 else "concrete_smooth", (.9, .9, .88), .4)
    D.mat("chimney", "brick_red_old", (.95, 1, 1), .45); D.paint("metal", "aluminium" if rng.random() < .0 else "paint_smooth", trim if rng.random() < .75 else "#4b3c30", .25); D.paint("deck", "wood_weathered", "#8d8579" if rng.random() < .5 else "#6f7474", .4); D.mat("stone", "concrete_smooth", (.95, .95, .93), .35)
    roof = m["roofing"]; rt = "asphalt_shingle" if roof["pitched"] not in MAT else roof["pitched"]; D.paint("roof", rt, roof["tint"] if roof["src"] != "guess" else [("#5b5b5a", "#4a4541", "#6a645b", "#3d4043", "#5f4a3c", "#46524a")[int(rng.choice(6, p=[.3, .2, .16, .18, .1, .06]))]][0], .25); D.mats[RO["roof2"]] = D.mats[RO["roof"]]; D.paint("flat", "roof_membrane", roof["flat_tint"] if roof["src"] != "guess" else "#5c5d5d", .4)
    # windows
    k = rng.random(); lights = dict(ux=1, uy=1, lx=1, ly=1) if not old and sty != "Colonial" and sty != "Cape cod" else dict(ux=2, uy=1, lx=2, ly=1) if old and k < .22 else dict(ux=3, uy=2, lx=1, ly=1) if old and k < .34 else dict(ux=3, uy=2, lx=3, ly=2) if not old and k < .62 else dict(ux=1, uy=1, lx=1, ly=1)
    shut = (1 if rng.random() < .7 else 2) if (sty in ("Colonial", "Cape cod") and rng.random() < .6) or (old and rng.random() < .1) else 0; cas = 115 if old else 85; hd = (2 if rng.random() < .3 else 1) if old else 1
    s1 = D.st(*sash(**lights, cas=cas, head=hd, shut=0)); sf = D.st(*sash(**lights, cas=cas, head=hd, shut=shut)); s2 = D.st(*sash(**lights, cas=cas, head=hd, group=2, mul=120)); ss = D.st(*sash(cas=cas, head=1, lit=30, blind=60)); pic = D.st(*grid(1, 1, depth=50, cas=90, proj=20, frame=60, head=1, sill=1, lit=60, kind=1)); ww = .81+.09*rng.random() if old else .86; H1 = min(1.62 if old else 1.38, hs-1.05); H2 = min(1.5 if old else 1.3, hs-1.1); hh = min(2.2, hs-.32)
    taste = ((1 if sty == "Colonial" else int(rng.choice([0, 1, 2, 3], p=[.42, .22, .26, .10]))) if old or sty == "Colonial" else 5, .16+.06*rng.random(), 1 if rng.random() < .82 else 2, 2.5); taste = (taste[0], {0: .16, 1: .24, 2: .13, 3: .3, 5: .14}[taste[0]], taste[2], taste[3])
    por = porches(D, main, front, zf, ground, taste, low); fp = next((p for p in por if p["front"]), None)
    # the entrance: under the front porch when there is one
    L = front.L; c = None; dst = D.st(*dr(kind=1 if rng.random() < .7 else 0, side=0, cas=120, lit=60)); hooded = D.st(*dr(kind=1 if rng.random() < .6 else 0, cas=120, hood=0 if por and fp else int(rng.choice([1, 3, 0], p=[.45, .3, .25])), lit=60)); side_hall = L < 8.6 and front.kind == "rake" or L < 7.2; colonial = L >= 8.6 and front.kind == "eave"
    if fp:
        P = fp["path"]; t = ((front.b[0]-front.a[0])/L, (front.b[1]-front.a[1])/L); S = [(p[0]-front.a[0])*t[0]+(p[1]-front.a[1])*t[1] for p in P]; lo, hi_ = max(0, min(S)), min(L, max(S))
        if hi_-lo > 1.4: c = lo+(hi_-lo)*(rng.choice([.2, .8]) if hi_-lo > 4 else .5)
    if c is None: c = L*(.5 if colonial else rng.choice([.2, .8]) if side_hall else rng.choice([.3, .5, .7]))
    c = min(max(c, .85), L-.85); ok = any(D.door(front, dst if fp else hooded, c, zf, .95, h) for h in (2.08, 1.98, 1.9))
    if not ok:
        for q in np.linspace(.12, .88, 9)*L:
            if any(D.door(front, dst if fp else hooded, q, zf, .92, h) for h in (2.05, 1.92)): c = q; ok = True; break
    if not ok:                                                             # the front is taken by something: the next best wall
        for w in sorted([w for b in B if b.tag != "open" for w in b.walls if w is not front and w.on is None and w.L > 1.5], key=lambda w: -street_side(m, w)-w.L/40):
            for q in (.5, .25, .75):
                g = w.gz(w.L*q)
                if D.door(w, hooded, w.L*q, max(zf, g+.12), .9, 2.04, m=.08): D.add("stoop", w.gi, C(w.L*q), C(1.6), C(1.1), C(max(zf, g+.12)-.03-D.z), C(g-D.z), 0, 1); ok = True; break
            if ok: break
        fp = fp or True
    if ok and not fp and not any(q[0] < c < q[1] for q in front.cover): g = front.gz(c); D.add("stoop", front.gi, C(c), C(1.7), C(1.15), C(zf-.03-D.z), C(min(g, zf-.1)-D.z), 1 if zf-g > .5 else 0, 0 if old and rng.random() < .6 else 1)
    # front windows
    def put(w, st, x, z, W_, H): return D.window(w, st, x, z, W_, H) or D.window(w, st, x, z, W_, H-.2) or D.window(w, st, x, z-.12, W_, H-.32)
    def rowf(w, z, H, xs, st, W_=ww): return sum(put(w, st, x, z, W_, H) for x in xs)
    bays = 5 if L > 11.5 else 4 if L > 10 else 3 if L > 7.6 else 2
    for k, z in enumerate(fl):
        H, y = (H1 if k == 0 else H2), z+hh-(H1 if k == 0 else H2); st = sf if front.cover == [] or k else s1
        if k == 0:
            free = [x for x in (D.bays(L, bays, .3) if colonial else [L-c] if side_hall and L < 6.2 else [c+(L-2*c)*.62 if c < L/2 else c-(2*c-L)*.62, L-c] if side_hall else D.bays(L, bays, .3)) if abs(x-c) > 1.1]
            if side_hall and L > 5.4 and rng.random() < .45: D.window(front, s2, (c+L-.3)/2+.25 if c < L/2 else (c+.3)/2-.25, y, ww*2+.12, H) or rowf(front, y, H, free, st)
            elif sty == "Ranch" or (not old and rng.random() < .4): x = c+(L-c)*.55 if c < L/2 else c*.45; D.window(front, pic, x, z+.7, min(2.3, L*.3), 1.45); rowf(front, y, H, free, st)
            else: rowf(front, y, H, free, st)
        else: nb = 2 if side_hall and L < 7.4 else bays if colonial or L > 9 else 3 if rng.random() < .4 and L > 6.6 else 2; rowf(front, y, H, D.bays(L, nb, .35), st)
    # a bay window
    if old and rng.random() < .3 and L > 6.4 and not fp:
        pass
    # the other walls
    back = min(W, key=lambda w: street_side(m, w)); did = False
    for b in B:
        if b.tag == "open": continue
        extra = b is not main
        for w in b.walls:
            lim = min(w.top[0][1], w.top[-1][1]) if w.kind == "rake" else w.zlow(); zz = [zf+q*hs for q in range(9) if zf+q*hs+hh+.12 < lim] or ([lim-2.25] if lim-max(b.g, zf-.4) > 1.9 else [])
            if w is front:                                                    # a front that stands taller than its block
                for q in zz[len(fl):]: rowf(front, q+hh-H2, H2, D.bays(L, max(2, bays), .35), sf)
                continue
            if w.L < 1.15: continue
            near_street = street_side(m, w) > .75; nb = max(1, int(round(w.L/(2.7 if near_street else 3.1)))); xs = D.bays(w.L, nb, .25)
            if w is back or (extra and w.on is None and not did and street_side(m, w) < -.3 and rng.random() < .5):
                if not did and w.on is None and w.L > 2.4:
                    x = float(rng.choice(xs))
                    for x in [x, *xs]:
                        g = w.gz(x)
                        if zf-g < 3.2 and D.door(w, D.st(*dr(kind=1, cas=100, lit=40)), x, max(zf, g+.12) if zf > g else zf, .88, 2.02): did = True; D.add("stoop", w.gi, C(x), C(1.5), C(1.2), C(zf-.03-D.z), C(min(g, zf-.1)-D.z), 1, 0); break
            for k, z in enumerate(zz):
                for x in xs:
                    r = rng.random(); drop = .12 if near_street else .3 if k == 0 else .24
                    if r < drop: continue
                    jit = 0 if near_street else (rng.random()-.5)*.35
                    if r > .93 and not near_street: D.window(w, ss, x+jit, z+hh-.85, .6, .85)
                    elif r > .84 and w.L > 4 and k == 0: D.window(w, s2, x, z+hh-H1, ww*2+.12, H1) or D.window(w, s1, x, z+hh-H1, ww, H1)
                    else: H = H1 if k == 0 else H2; put(w, sf if near_street and not w.cover else s1, x+jit, z+hh-H, ww, H)
    # gables: attic windows or a vent
    for b in B:
        if b.tag == "open": continue
        for w in b.walls:
            pk = max(w.top, key=lambda p: p[1]); gh = pk[1]-min(w.top[0][1], w.top[-1][1])
            if w.kind != "rake" or gh < 1.5: continue
            if gh > 3.4 and w.L > 6.5:                                       # rooms in the roof: a storey of windows inside the gable
                q = zf+hs*max(1, int(round((max(w.top[0][1], w.top[-1][1])-.35-zf)/hs))); xs = [pk[0]-1.35, pk[0]+1.35] if rng.random() < .7 else [pk[0]]
                if sum(D.window(w, s1, x, q+hh-H2, ww, H2, drop=.32) for x in xs):
                    if pk[1]-(q+hs) > 2.0: D.window(w, ss, pk[0], q+hs+.45, .55, .8, drop=.25)
                    continue
            zz = max(b.eave-.25, fl[-1]+hs if b is main else b.eave-.2); H = min(1.35, gh*.42); z = zz+.55; s_ = pk[0]; big = gh > 2.6
            if big and rng.random() < .82:
                if gh > 3.3 and rng.random() < .4: D.window(w, s2, s_, z, 1.55, H, drop=.35) or D.window(w, s1, s_, z, .74, H, drop=.3)
                else: D.window(w, s1, s_, z, .78, H, drop=.3) or D.window(w, ss, s_, z, .55, H*.8, drop=.25)
            elif gh > 1.7 and D.fits(w, s_-.25, s_+.25, pk[1]-1.15, pk[1]-.65, .05, .2): D.add("louvre", w.gi, 0, C(s_-.22), C(pk[1]-1.2-D.z), C(.44), C(.56))
        if fancy and not b.flat and b.ridge-b.eave > 1.5: D.add("bands", b.i, C(b.eave-.05-D.z), RO["gable"])
    # cellar windows where the ground falls away
    sc = D.st(*grid(2, 1, depth=60, frame=40, bar=25, cas=0, sill=0, lit=12, blind=20))
    for w in main.walls:
        if w.on is None and w.L > 3:
            for x in D.bays(w.L, max(1, int(w.L/3.6)), .4):
                g = w.gz(x); ex = zf-.25-g
                if ex > 1.9 and rng.random() < .6: D.window(w, s1, x, zf-.35-1.25-.3, ww, 1.2)
                elif ex > .55: D.window(w, sc, x, zf-.25-.42, .78, .34, drop=.2)
    for p in por: finish_porch(D, p, zf, (front, c) if p["front"] and ok else None, taste, ground)
    chimneys(D, 2 if old else 1); dormers(D, D.st(*sash(**lights, cas=80, head=1)), front="gable" if fancy else "wall"); vents(D, int(rng.integers(1, 3)))
    gut = 0 if rng.random() < .22 else 1; pipes(D, gut, [w for b in B if b.tag != "open" for w in b.walls]); D.look(corner=.13 if sid not in ("stucco", "brick") else 0, frieze=.2 if old else .12, fascia=.2 if old else .17, gutter=gut, edge=3 if main.flat and old else 0, base=zf-.24, boxed=0 if old and rng.random() < .6 else 1, table=1 if old else 0)

def garage(D, ground, k=None):
    c = wallcol.get(D.m); colour = wallcol.paint(c, D.rng) if c is not None else None
    m, rng, B = D.m, D.rng, D.B; D.kind = "garage"; main = max((b for b in B if b.walls), key=lambda b: b.area); body, trim, _ = pick_paint(D, colour); D.paint("wall", "clapboard" if rng.random() < .85 else "concrete_block", body, .4); D.mats[RO["gable"]] = D.mats[RO["wall"]]; D.paint("trim", "paint_smooth", trim, .35); D.paint("sash", "paint_smooth", trim, .3); D.paint("soffit", "paint_smooth", trim, .3); D.paint("door", "paint_smooth", trim if rng.random() < .7 else "#6b5a4a", .3); D.mat("base", "concrete_smooth", (.9, .9, .9), .5); D.paint("metal", "paint_smooth", trim, .3)
    roof = m["roofing"]; D.paint("roof", "asphalt_shingle", roof["tint"] if roof["src"] != "guess" else ["#5b5b5a", "#4a4541", "#6a645b"][rng.integers(3)], .35); D.mats[RO["roof2"]] = D.mats[RO["roof"]]; D.paint("flat", "roof_membrane", "#55565a", .5)
    W = [w for w in main.walls if w.on is None and w.L > 2.6] or main.walls
    if not W: return
    big = main.area > 16; fr = max(W, key=lambda w: street_side(m, w)+(.25 if w.kind == "rake" else 0)+min(w.L, 7)/30); z = max(fr.g)+.02; H = min(2.15, fr.zlow()-z-.35); D.zf = z
    if H > 1.7 and big and fr.L > 2.9:
        n = 2 if fr.L > 5.4 and rng.random() < .75 else 1; st = D.st(*dr(kind=4 if rng.random() < .75 else 5, cas=90, depth=70, lit=5))
        if fr.L > 5.4 and n == 1: D.door(fr, st, fr.L/2, z, min(4.88, fr.L-.7), H, force=True)
        else: [D.door(fr, st, x, z, 2.5, H, force=True) for x in D.bays(fr.L, n, .1)]
    elif H > 1.6: D.door(fr, D.st(*dr(kind=3, cas=80, depth=40)), fr.L/2, z, .9, min(2.0, H), force=True)
    s1 = D.st(*sash(cas=80, head=1, lit=6))
    for w in main.walls:
        if w is not fr and w.L > 3 and rng.random() < .55: D.window(w, s1, w.L*(.35+.3*rng.random()), z+.95, .75, min(1.0, H-1.05))
    D.look(corner=.1, frieze=0, fascia=.14, gutter=0, base=max(z-.05, 0), boxed=0)
