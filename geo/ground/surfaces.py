"""The surface map as clean outlines, block by block (250 m).  $GP geo/ground/surfaces.py [x0 y0 x1 y1]   (after seg_net.py and strips.py; default: all of CORE)
Roads and paths = fitted strips (strips.py) + rounded junctions + every other paved area the network sees (plazas, lots, aprons), outlines straightened. Natural ground from the network.
-> surf/<ix>_<iy>.pkl: hard = [(polygon, class)] in priority order, clipped to the block; cls.npy, road.npy (1 = at road level), surface.tif"""
import os, sys, pickle, time, numpy as np, cv2, contourpy, shapely, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from osm import *; from classes import ID; from seg_labels import N, NI; from fit import seglines, rounded, resample; from burn import burn   # laid walks win over the drawn ground
from rasterio.features import rasterize
from rasterio.transform import from_origin
from scipy import ndimage as ndi
from shapely import STRtree
from shapely.affinity import translate
O = os.path.expanduser("~/scratch/ground2"); R = .25; H, W = 12000, 14000; BS = 250; M = 24; T0 = time.time(); CB = box(-1500, -1500, 2000, 1500)
RL = {ID["road"], ID["parking"]}
# The Arts Quad between its two long walks. Known from photographs: lawn everywhere, right up to the trunks (what the network calls beds there is branch shade), every cross walk worn asphalt.
QUAD = Polygon([(-9, 312), (102, 312), (109, 64), (-5, 64)])
MULCH = [(87.8, 223.1, 1.3), (100.3, 178.4, .78), (100.2, 186.8, .72), (99.4, 196.0, .8), (100.2, 203.6, .75), (99.3, 217.6, .78)]   # rings that photographs show: the first in 2019 and 2021, the young elms along Goldwin Smith's front walk in March 2022 (rings.py draws them into finished tiles)
def quad_strips(S):
    """measured widths of the quad's walks (quad_width.py: five aerials, the outline fit alone came out a third too narrow)"""
    f = O+"/quad_width.json"; Wd = __import__("json").load(open(f)) if os.path.exists(f) else {}
    for k, s in enumerate(S):
        m = s["mid"]; ins = shapely.contains_xy(QUAD, m[:, 0], m[:, 1])
        if str(k) not in Wd or ins.mean() < .5: continue
        d = np.gradient(m, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]+1e-9; n = np.stack([-d[:, 1], d[:, 0]], 1); w = np.linalg.norm(s["left"]-s["right"], axis=1); add = np.maximum(Wd[str(k)]-w, 0)[:, None]/2*np.where(ins, 1., .5)[:, None]
        add = ndi.gaussian_filter1d(add, 3, axis=0, mode="nearest"); s["left"] = s["left"]+n*add; s["right"] = s["right"]-n*add; s["w"] = float(np.median(np.linalg.norm(s["left"]-s["right"], axis=1)))
        if s["cls"] == ID["concrete"] and s["s"][-1] < 200: s["cls"] = ID["asphaltpath"]
def log(*a): print("%5.1fs" % (time.time()-T0), *a, flush=True)
only = lambda g: MultiPolygon([p for p in polys(g) if p.area > 1e-4]) if g is not None and not g.is_empty else Polygon()
class Block:
    """a window of the campus rasters with its own origin"""
    def __init__(s, x0, y0, x1, y1, m=M):
        s.i0, s.i1 = max(int((x0-m+1500)/R), 0), min(int((x1+m+1500)/R), W); s.j0, s.j1 = max(int((1500-y1-m)/R), 0), min(int((1500-y0+m)/R), H); s.x = -1500+s.i0*R; s.y = 1500-s.j0*R; s.shape = (s.j1-s.j0, s.i1-s.i0); s.T = from_origin(s.x, s.y, R, R); s.box = box(s.x, s.y-s.shape[0]*R, s.x+s.shape[1]*R, s.y)
    def cut(s, a): return np.asarray(a[..., s.j0:s.j1, s.i0:s.i1])
    def ras(s, gs, v=1, out=None, dt="uint8"):
        out = np.zeros(s.shape, dt) if out is None else out; gs = [g for g in gs if g is not None and not g.is_empty]; return rasterize([(g, v) for g in gs], out=out, transform=s.T) if gs else out
    def contours(s, f, lv=0., mina=3.):
        """polygons where the field is above lv, edges at sub-cell accuracy"""
        o, n = contourpy.contour_generator(z=f, fill_type=contourpy.FillType.OuterOffset).filled(lv, 1e9); P = []
        for p, k in zip(o, n):
            r = [np.stack([s.x+(p[a:b, 0]+.5)*R, s.y-(p[a:b, 1]+.5)*R], 1) for a, b in zip(k[:-1], k[1:])]; q = Polygon(r[0], [h for h in r[1:] if len(h) > 3])
            if q.area >= mina: P.append(q if q.is_valid else q.buffer(0))
        return P
def tidy(g, sig=.10, lam=5., mina=2., hole=1.5):
    """straight pieces, true corners, round bends for every ring of a polygon"""
    out = []
    for p in polys(g):
        if p.area < mina: continue
        def ring(c): c, _ = resample(np.array(c)[:, :2], .3); return rounded(seglines(c, True, sig, lam), True)
        e = ring(p.exterior.coords); h = [ring(i.coords) for i in p.interiors if Polygon(i).area > hole]
        if len(e) < 4: continue
        q = Polygon(e, [k for k in h if len(k) > 3]); q = q if q.is_valid else make_valid(q); out += [k for k in polys(q) if k.area > mina]
    return unary_union(out) if out else Polygon()
def strip_poly(s, ext=.4):
    l, r = s["left"].copy(), s["right"].copy()
    for a in (l, r): a[0] += (a[0]-a[1])/(np.linalg.norm(a[0]-a[1])+1e-9)*ext; a[-1] += (a[-1]-a[-2])/(np.linalg.norm(a[-1]-a[-2])+1e-9)*ext
    p = Polygon(np.vstack([l, r[::-1]])); return p if p.is_valid else unary_union([q for q in polys(make_valid(p)) if q.area > .2])
def shared():
    """everything that is the same for all blocks, once"""
    from heights import footprints, heroes, GROUND_ROOFS
    S = pickle.load(open(O+"/strips.pkl", "rb")); ways, _ = load(); fp = footprints(); hp = heroes(); osm_h = set()
    B = [p for f, p in fp if f["id"] not in GROUND_ROOFS and f["tags"].get("location") != "underground" and f["tags"].get("layer") != "-1"]; H_ = unary_union([p.buffer(1.5) for _, p in hp])
    # lidar outlines replace the mapped ones where a landmark was measured: the mapped outline can be metres off
    B = [p for p in B if p.intersection(H_).area < .5*p.area]+[p for _, p in hp]
    f = O+"/strip_ref.npy"; ref = np.load(f) if os.path.exists(f) and len(np.load(f)) == len(S) else None; ch = 0
    quad_strips(S)
    for k, s in enumerate(S):
        s["poly"] = strip_poly(s)
        if ref is not None and s["kind"] in ("path", "crossing") and s["cls"] in (ID["concrete"], ID["asphaltpath"]) and np.isfinite(ref[k]) and not s["poly"].representative_point().within(QUAD):
            c = ID["asphaltpath"] if ref[k] < .160 else ID["concrete"] if ref[k] > .188 else s["cls"]; ch += c != s["cls"]; s["cls"] = c
    log("walks whose material the aerials corrected:", ch); cc = {}; hw = {w.id: w for w in ways if w.get("highway") and w.poly is None}
    for s in S:
        if s["kind"] in ("road", "service") and s["id"] in hw:
            c = list(hw[s["id"]].line.coords)
            for k, (n, p) in enumerate(zip(hw[s["id"]].nodes, c)): a = cc.setdefault(n, [0, p, 0]); a[0] += 1 if k in (0, len(c)-1) else 2; a[2] = max(a[2], s["w"])
    J = [(Point(*p), 6+.8*min(w, 9)) for c, p, w in cc.values() if c >= 3 and CB.contains(Point(*p))]; A = [w for w in ways if w.poly is not None and w.poly.intersects(CB)]
    pickle.dump(dict(S=S, B=B, J=J, A=[(w.id, w.tags, w.poly) for w in A]), open(O+"/shared.pkl", "wb")); log("shared:", len(S), "strips", len(B), "buildings", len(J), "junctions")
G_ = {}
def init(): G_.update(pickle.load(open(O+"/shared.pkl", "rb"))); G_["P"] = np.load(O+"/prob.npy", mmap_mode="r"); G_["BM"] = np.load(O+"/bmask.npy", mmap_mode="r"); G_["ts"] = STRtree([s["poly"] for s in G_["S"]]); G_["tb"] = STRtree(G_["B"]); G_["tj"] = STRtree([j for j, _ in G_["J"]]); G_["ta"] = STRtree([a[2] for a in G_["A"]])
def edits():
    """hand corrections: geo/ground/edits.py lists polygons that win over everything measured"""
    try: import edits as e; return e.EDITS
    except ImportError: return []
def clean(h, bld):
    """fill holes under 3 m2 and gaps under 30 cm between paved pieces with the neighbour that touches them longest; drop loose scraps"""
    pv = [i for i, (p, c) in enumerate(h) if c != ID["water"]]
    if not pv: return h
    U = unary_union([h[i][0] for i in pv]+[bld]); cl = U.buffer(.16, join_style="mitre", mitre_limit=2).buffer(-.16, join_style="mitre", mitre_limit=2); gaps = [g for g in polys(cl.difference(U)) if g.area > .002]
    for p in polys(cl): gaps += [Polygon(r).difference(U) for r in p.interiors if Polygon(r).area < 3.]
    t = STRtree([h[i][0] for i in pv]); add = {}
    for g in gaps:
        if g.is_empty: continue
        k = t.query(g.buffer(.02), "intersects"); b = max(((h[pv[i]][0].intersection(g.buffer(.02)).area, pv[i]) for i in k), default=(0, None))
        if b[1] is not None: add.setdefault(b[1], []).append(g.buffer(.004, join_style="mitre"))
    out = []
    for i, (p, c) in enumerate(h):
        q = unary_union([p]+add.get(i, [])) if i in add else p
        for a in polys(q):
            if a.area < 7 and c in (ID["asphaltpath"], ID["concrete"], ID["parking"]) and a.boundary.intersection(U.difference(p).buffer(.05)).length < .25*a.length: continue
            out.append((a, c))
    # the pieces that grew may overlap a neighbour by a hair: earlier ones win
    done = Polygon(); res = []; tr = STRtree([p for p, _ in out]); grown = set(id(x) for x in add)
    if add:
        for i, (p, c) in enumerate(out):
            for j in tr.query(p, "intersects"):
                if j < i and out[j][0].intersection(p).area > 1e-5: p = p.difference(out[j][0])
            res += [(shapely.set_precision(a, 1/256), c) for a in polys(p) if a.area > .05]
        out = [(a, c) for p, c in res for a in polys(p)]
    return out
def block(b):
    try: return _block(b)
    except Exception: import traceback; return ("ERR", b, traceback.format_exc()[-900:])
def _block(b):
    ix, iy = b; x0, y0 = -1500+ix*BS, -1500+iy*BS; K = Block(x0, y0, x0+BS, y0+BS); me = box(x0, y0, x0+BS, y0+BS); P = K.cut(G_["P"]); pr = lambda *k: sum(P[NI[c]].astype(np.float32) for c in k)/255; sm = lambda a, s=.8: cv2.GaussianBlur(a, (0, 0), s)
    asp, con, brk = pr("asphalt"), pr("concrete"), pr("brick")*0; bm = K.cut(G_["BM"]); S = [G_["S"][i] for i in G_["ts"].query(K.box, "intersects")]; bld = unary_union([G_["B"][i] for i in G_["tb"].query(K.box, "intersects")]).intersection(K.box); ar = [G_["A"][i] for i in G_["ta"].query(K.box, "intersects")]
    A = lambda f: unary_union([p for i, t, p in ar if f(t)]).intersection(K.box); mask = K.ras([bld.buffer(.1)])*1.+bm*1.
    br = [s for s in S if s["tags"].get("bridge") == "yes"]; rd = [s for s in S if s["kind"] in ("road", "service") and s["cls"] == ID["road"]]; road = unary_union([s["poly"] for s in rd])
    ea = K.contours(sm(asp)-.5-mask, 0, 4.); jn = [G_["J"][i] for i in G_["tj"].query(K.box, "intersects")]
    if jn and ea: jz = unary_union([j.buffer(r) for j, r in jn]); jun = unary_union(ea).intersection(jz).buffer(-.6).buffer(.6); road = unary_union([road, jun.intersection(road.buffer(5))])
    road = only(unary_union([road.buffer(1.2).buffer(-1.2), road]).buffer(-.3).buffer(.3))
    pk = A(lambda t: t.get("amenity") == "parking" and t.get("parking") not in ("multi-storey", "underground")); pk = unary_union([pk.buffer(-1.), unary_union(ea).intersection(pk.buffer(4)).buffer(-.5).buffer(.5)]).buffer(1.).buffer(-1.) if not pk.is_empty else pk
    names = {}
    for s in S:
        if s["tags"].get("bridge") == "yes": continue
        if s["kind"] in ("path", "crossing") or s["cls"] != ID["road"]: names.setdefault(s["cls"], []).append(s["poly"])
    path = {c: unary_union(g) for c, g in names.items()}; strips = unary_union(list(path.values())+[road, pk]); hard = asp+con+brk; st = K.ras([strips.buffer(.03)]); f = np.where(st > 0, -.5, sm(hard)-.5-mask); rs = [q for p in K.contours(f, 0, 4.) for q in polys(p.buffer(-.38).buffer(.38)) if q.area > 5]
    ex = {ID["asphaltpath"]: [], ID["concrete"]: [], ID["brick"]: [], ID["parking"]: []}; dif = sm(asp, 2.)-sm(con, 2.)
    if rs:
        lab = np.zeros(K.shape, np.int32); rasterize([(p, i+1) for i, p in enumerate(rs)], out=lab, transform=K.T); ii = np.arange(1, len(rs)+1); m = np.nan_to_num(np.stack([ndi.mean(a, lab, ii) for a in (asp, con)], 1)); ca = unary_union(K.contours(dif, 0, 4.))
        for p, a in zip(rs, m):
            if p.area > 60 and .15 < a[0] < .85:
                u = unary_union([t for t in polys(ca.intersection(p).buffer(-.4).buffer(.4)) if t.area > 6]); ex[ID["asphaltpath"]].append(u); ex[ID["concrete"]].append(unary_union([t for t in polys(p.difference(u).buffer(-.4).buffer(.4)) if t.area > 6]))
            else: ex[ID["asphaltpath"] if a[0] >= a[1] else ID["concrete"]].append(p)
    veh = unary_union([road, pk]).buffer(.8); av, aw = [], []
    for p in ex[ID["asphaltpath"]]:
        for q in polys(p): (av if q.intersects(veh) and q.buffer(-1.6).area > 8 else aw).append(q)
    ex[ID["parking"]] = av; ex[ID["asphaltpath"]] = aw; G = {}
    # the wavy outlines of what the network found are straightened, the fitted strips are smooth already
    for c in set(path) | set(ex): e = tidy(unary_union(ex.get(c, [Polygon()])), mina=4.); G[c] = only(unary_union([path.get(c, Polygon()), e]).buffer(.15, join_style="mitre", mitre_limit=2).buffer(-.15, join_style="mitre", mitre_limit=2))
    G[ID["parking"]] = only(unary_union([G[ID["parking"]], pk])); G[ID["road"]] = road; su = lambda t: t.get("surface")
    G[ID["court"]] = A(lambda t: t.get("leisure") == "pitch" and t.get("sport") in ("tennis", "basketball", "pickleball")); G[ID["turf"]] = A(lambda t: t.get("leisure") == "pitch" and su(t) == "artificial_turf"); G[ID["track"]] = A(lambda t: t.get("leisure") == "track"); G[ID["sand"]] = A(lambda t: t.get("natural") == "sand"); G[ID["green"]] = A(lambda t: t.get("golf") in ("green", "tee")); G[ID["water"]] = A(lambda t: t.get("natural") == "water")
    add = lambda c, g: G.__setitem__(c, only(unary_union([G.get(c, Polygon()), g]))); add(ID["bluestone"], A(lambda t: t.get("highway") and su(t) == "sett")); add(ID["paver"], A(lambda t: t.get("highway") and su(t) == "paving_stones")); add(ID["concrete"], A(lambda t: t.get("highway") and su(t) in ("concrete", "concrete:plates") and t.get("bridge") != "yes"))
    if QUAD.intersects(K.box):   # where walks meet, feet and mowers have rounded the corners off
        u = unary_union([g for g in G.values() if g is not None and not g.is_empty]).intersection(QUAD.buffer(8)); add(ID["asphaltpath"], unary_union([t for t in polys(u.buffer(.9).buffer(-.9).difference(u.buffer(.02)).intersection(QUAD)) if t.area > .1]).buffer(.05))
    order = ["water", "road", "parking", "brick", "bluestone", "paver", "concrete", "asphaltpath", "deck", "gravel", "track", "court", "turf", "sand", "green", "dirt"]; hardp = []; taken = bld
    for g, n in edits():
        g = Polygon(g).buffer(0)
        if not g.intersects(K.box): continue
        g = only(g.difference(bld)); taken = taken.union(g)
        if n: hardp += [(p, ID[n]) for p in polys(g)]
    for n in order:
        g = G.get(ID[n])
        if g is None or g.is_empty: continue
        g = only(shapely.set_precision(only(g.intersection(K.box)).difference(taken), 1/256)); taken = only(shapely.set_precision(taken.union(g), 1/256))
        for p in polys(g):
            if p.area > {"water": 3, "dirt": 1}.get(n, 1.2) and p.buffer(-.18).area > .3: hardp.append((p, ID[n]))
    hardp = clean(hardp, bld); out = [(q, c) for p, c in hardp for q in polys(p.intersection(me)) if q.area > .02]; out = burn(out, me); pickle.dump(dict(hard=out, wide=[(p, c) for p, c in hardp], bld=only(bld.intersection(me)), wood=A(lambda t: t.get("natural") == "wood" or t.get("landuse") == "forest"), meadow=A(lambda t: t.get("landuse") == "meadow"), crop=A(lambda t: t.get("landuse") in ("farmland", "orchard"))), open(f"{O}/surf/{ix}_{iy}.pkl", "wb")); return (b, len(out))
json_ = lambda p: __import__("json").load(open(os.path.expanduser("~/far-above/web/public/gen/"+p)))
def trees(n, K):
    """ground at the foot of single trees in grass: a ring of mulch round young ones, bare earth with roots round big old ones"""
    if "tr" not in G_:
        J = __import__("json").load(open(os.path.expanduser("~/far-above/web/public/gen/trees/trees.json"))); b = np.fromfile(os.path.expanduser("~/far-above/web/public/gen/trees/trees.bin"), np.uint8).reshape(-1, J["stride"]); u16 = lambda o: b[:, o].astype(int)+256*b[:, o+1].astype(int); G_["tr"] = np.column_stack([J["origin"][0]+u16(0)*.1, J["origin"][1]+u16(2)*.1, b[:, 6]*.2, b[:, 7]*.06, b[:, 8]*.1, b[:, 14], b[:, 20], b[:, 19]])
        q = [(t["foot"][0], t["foot"][1], t["h"], t["r"], t["base"], 0, t["dbh"]*100, int(t["seed"]*999)) for t in json_("trees/quad/index.json")["trees"]]; q = np.array([v for v in q if QUAD.contains(Point(v[0], v[1]))]); a = G_["tr"]; G_["tr"] = np.vstack([a[~shapely.contains_xy(QUAD, a[:, 0], a[:, 1])], q])   # the quad has its own surveyed list
    t = G_["tr"]; x0, y1 = K.x, K.y; t = t[(t[:, 0] > x0) & (t[:, 0] < x0+K.shape[1]*R) & (t[:, 1] < y1) & (t[:, 1] > y1-K.shape[0]*R)]; grass = np.isin(n, (ID["lawn"], ID["rough"]))
    for x, y, h, r, base, fl, dbh, seed in t:
        fl = int(fl); young = h < 12 and dbh < 26
        if fl & 8 or (fl & 2 and base < 1.2): continue
        ring = next((m[2] for m in MULCH if abs(m[0]-x) < 2 and abs(m[1]-y) < 2), 0)
        if ring: young = True
        elif QUAD.contains(Point(x, y)): young = False
        # turf runs up to the bark of a grown tree: only a hand's breadth is bare. About every third young one has no ring any more
        if young and not ring and int(seed+x*7) % 3 == 0: continue
        rad = ring or (.6+.55*min(h/9, 1)) if young else dbh/200+.10; g = np.random.default_rng(abs(int(seed)+int(x*10))); i, j, k = (x-x0)/R, (y1-y)/R, int(2.2/R); a, c = int(j)-k, int(i)-k
        if a < 0 or c < 0 or a+2*k+1 > n.shape[0] or c+2*k+1 > n.shape[1]: continue
        yy, xx = np.mgrid[a:a+2*k+1, c:c+2*k+1]; dy, dx = (yy+.5-j)*R, (xx+.5-i)*R; th = np.arctan2(dy, dx); w = np.zeros_like(th) if young else .28*np.sin(2*th+g.uniform(0, 6))+.2*np.sin(3*th+g.uniform(0, 6))+.12*np.sin(5*th+g.uniform(0, 6)); m = np.hypot(dx, dy) < rad*(1+w); s = np.s_[a:a+2*k+1, c:c+2*k+1]; n[s][m & grass[s]] = ID["bed"] if young else ID["dirt"]
def natural(a):
    """class raster of one block: natural ground from the network, paving and buildings from the outlines"""
    ix, iy = a; x0, y0 = -1500+ix*BS, -1500+iy*BS; K = Block(x0, y0, x0+BS, y0+BS); D = pickle.load(open(f"{O}/surf/{ix}_{iy}.pkl", "rb")); P = K.cut(G_["P"]); q = np.stack([cv2.GaussianBlur(P[NI[k]].astype(np.float32), (0, 0), 1.4) for k in ("grass", "litter", "bed", "gravel", "rock", "brick")]); q[1] += q[5]+q[2]; c = q[[0, 1, 3, 4]].argmax(0)
    nd = K.cut(np.load(O+"/ndsm.npy", mmap_mode="r")); g = lambda n: cv2.GaussianBlur(K.cut(np.load(O+n, mmap_mode="r")), (0, 0), 6); sl = np.hypot(g("/gx.npy"), g("/gy.npy")); can = cv2.boxFilter((nd > 4).astype(np.float32), -1, (61, 61)); wood = K.ras([D["wood"]]) > 0; n = np.full(K.shape, ID["lawn"], np.uint8); lit = c == 1; big = cv2.boxFilter(lit.astype(np.float32), -1, (49, 49)); n[lit] = ID["bed"]; n[lit & (wood | ((can > .55) & (big > .6)))] = ID["woodland"]
    # brown under single lawn trees is branch shade and thin grass, not a bed; beds lie against buildings or walls. Small worn corners at paving are bare earth
    bd = K.ras([D["bld"]]) > 0; db = ndi.distance_transform_edt(~bd)*R if bd.any() else np.full(K.shape, 99.); pav = K.ras([p for p, k in D["wide"] if k != ID["water"]]) > 0; cr = cv2.boxFilter((nd > 2.5).astype(np.float32), -1, (25, 25))
    l, k = ndi.label(n == ID["woodland"]); ar_ = np.bincount(l.ravel(), minlength=k+1)*R*R; ed = np.unique(np.r_[l[0], l[-1], l[:, 0], l[:, -1]]); ar_[ed] += 600; small = ar_ < 700; small[0] = False; n[small[l] & ~wood] = ID["bed"]
    n[(n == ID["bed"]) & (db > 5.5) & (cr > .3)] = ID["lawn"]; bed = ndi.binary_opening(n == ID["bed"], iterations=2); n[(n == ID["bed"]) & ~ndi.binary_dilation(bed, iterations=2)] = ID["lawn"]; l, k = ndi.label(n == ID["bed"])
    if k: ix_ = np.arange(1, k+1); hb = ndi.mean(ndi.binary_dilation(pav, iterations=3), l, ix_); nb = ndi.minimum(db, l, ix_); ar_ = np.bincount(l.ravel(), minlength=k+1)[1:]*R*R; worn = np.r_[False, (nb > 4) & (ar_ < 16) & (hb > .3)]; gone = np.r_[False, (nb > 4) & (ar_ < 40) & ~((ar_ < 16) & (hb > .3))]; n[worn[l]] = ID["dirt"]; n[gone[l]] = ID["lawn"]
    for v, mn in ((ID["bed"], 3.), (ID["woodland"], 12.)): l, k = ndi.label(n == v); s = np.bincount(l.ravel(), minlength=k+1)*R*R; sm_ = s < mn; sm_[0] = False; n[sm_[l]] = ID["lawn"]
    n[c == 2] = ID["dirt"]; n[c == 3] = ID["rock"]; n[(c == 0) & ((sl > .42) | (wood & (can > .5)))] = ID["rough"]; n[(K.ras([D["meadow"]]) > 0) & (c == 0)] = ID["meadow"]; n[(K.ras([D["crop"]]) > 0) & (n == ID["lawn"])] = ID["crop"]; n[K.ras([QUAD]) > 0] = ID["lawn"]; trees(n, K); w = [(p, k) for p, k in D["wide"] if not p.is_empty]; o = n.copy(); rasterize(w, out=o, transform=K.T) if w else None; K.ras([D["bld"]], ID["building"], o)
    j, i = int((1500-y0-BS)/R)-K.j0, int((x0+1500)/R)-K.i0; k = int(BS/R); return a, o[j:j+k, i:i+k], n[j:j+k, i:i+k]
if __name__ == "__main__":
    q = [float(v) for v in sys.argv[1:5]] if len(sys.argv) > 4 else [-1500, -1500, 2000, 1500]; os.makedirs(O+"/surf", exist_ok=True); shared() if not os.path.exists(O+"/shared.pkl") or os.path.getmtime(O+"/shared.pkl") < os.path.getmtime(O+"/strips.pkl") else None
    J = [(i, j) for j in range(12) for i in range(14) if -1500+(i+1)*BS > q[0] and -1500+i*BS < q[2] and -1500+(j+1)*BS > q[1] and -1500+j*BS < q[3]]
    with cf.ProcessPoolExecutor(12, initializer=init) as ex:
        r = list(ex.map(block, J)); bad = [v for v in r if v[0] == "ERR"]; print(len(bad), "failed", *bad[:2]) if bad else None; log("outlines", len(J)-len(bad), "blocks,", sum(v[1] for v in r if v[0] != "ERR"), "pieces")
        full = len(J) == 168; f = O+"/cls.npy"; C = np.load(f) if os.path.exists(f) and not full else np.zeros((H, W), np.uint8); NN = np.load(O+"/natural.npy") if os.path.exists(O+"/natural.npy") and not full else np.zeros((H, W), np.uint8)
        for (ix, iy), o, n in ex.map(natural, [v[0] for v in r if v[0] != "ERR"]): j, i = int((3000-(iy+1)*BS)/R), int(ix*BS/R); C[j:j+1000, i:i+1000] = o; NN[j:j+1000, i:i+1000] = n
    np.save(f, C); np.save(O+"/natural.npy", NN); np.save(O+"/road.npy", np.isin(C, list(RL)).astype(np.uint8)); import rasterio
    with rasterio.open(os.path.expanduser("~/data/world/ground/surface.tif"), "w", driver="GTiff", width=W, height=H, count=1, dtype="uint8", crs=PROJ, transform=from_origin(-1500, 1500, R, R), compress="deflate", tiled=True) as o: o.write(C, 1)
    log("raster", {k: round(float((C == i).mean())*100, 1) for k, i in ID.items() if (C == i).any()})
