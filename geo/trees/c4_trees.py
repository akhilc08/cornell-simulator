"""Census step 4: throw out what is not a tree, choose species, measure autumn colour, write gen/trees/trees.{json,bin}.
Record layout (24 bytes, little endian) is written into trees.json under `fields`."""
import json, pickle, glob, sys, numpy as np, rasterio, collections
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from rasterio.features import rasterize
from rasterio.transform import from_origin
from pyproj import Transformer
from shapely.geometry import Polygon
from cfg import *
from species import key, EVER, KEYS
from october import leaf_colour
from c4a_learn_feats import feats
import inv as INVM
rng = np.random.RandomState(7); ax0, ay0, ax1, ay1 = AREA
C = [r for f in sorted(glob.glob(f"{OUT}/crown/*.pkl")) for r in pickle.load(open(f, "rb"))]
R = [r for r in C if not r.get("unseen")]; U = [r for r in C if r.get("unseen")]
g = lambda k: np.array([r[k] for r in R], float)
x, y, z, h, r, a, n, base, foot, wall, pav, el, taper = map(g, ("x", "y", "z", "h", "r", "a", "n", "base", "foot", "wall", "paved", "elong", "taper")); isinv = np.array([q["inv"] is not None for q in R])
nd19 = np.array([(q["c_201909"][3]-q["c_201909"][0])/(q["c_201909"][3]+q["c_201909"][0]+1) if q["c_201909"] else np.nan for q in R]); nd19 = np.where(np.isnan(nd19), .2, nd19)
X = np.array([feats(q) for q in R], "f4"); M = pickle.load(open(f"{OUT}/models.pkl", "rb")); pe = M["ce"].predict_proba(X)[:, 1]; pk = M["ck"].predict_proba(X); cls = list(M["ck"].classes_)
# ---- the ground track's surface map, where it exists: 0.25 m classes
HARD = {9, 10, 11, 12, 13, 14, 15, 17, 18, 22, 23, 24, 25, 27, 16}
try:
    with rasterio.open(f"{WORLD}/ground/surface.tif") as s: SF = s.read(1); st = s.transform
    sr = st.a; si = lambda X_, Y_: (((st.f-Y_)/sr).astype(int), ((X_-st.c)/sr).astype(int))
    def surf(X_, Y_): j, i = si(np.asarray(X_), np.asarray(Y_)); ok = (j >= 0) & (i >= 0) & (j < SF.shape[0]) & (i < SF.shape[1]); return np.where(ok, SF[j.clip(0, SF.shape[0]-1), i.clip(0, SF.shape[1]-1)], 0)
except Exception as e: print("no surface map yet", e); surf = lambda X_, Y_: np.zeros(len(X_), int)
sf = surf(x, y)
# ---- woods: where tall crowns close
cell = 10; W, H = (ax1-ax0)//cell, (ay1-ay0)//cell; cov = np.zeros((H, W)); t = h > 9; np.add.at(cov, (((ay1-y[t])/cell).astype(int).clip(0, H-1), ((x[t]-ax0)/cell).astype(int).clip(0, W-1)), np.minimum(a[t], 120)); cov = ndi.gaussian_filter(cov/cell**2, 2.2); at = lambda A, X_, Y_: A[((ay1-Y_)/cell).astype(int).clip(0, H-1), ((X_-ax0)/cell).astype(int).clip(0, W-1)]
woods = at(cov, x, y) > .5; print('woods share', woods.mean().round(2), 'cover pct', np.percentile(at(cov, x, y), [5, 25, 50, 75, 95]).round(2))
# ---- not trees
# The model learned on campus, where one tree in six is evergreen. In the gorges it is one in two, and evergreens stand together. So each crown's
# chance is corrected by the share of evergreens around it, found by turning the crank a few times (label shift by expectation maximisation, but local).
lab = [key(q["inv"]["bot"], q["inv"]["com"]) if q["inv"] else None for q in R]; known = np.array([np.nan if l is None else float(l[0] in EVER and l[1] != "ginkgo_c") for l in lab]); P0 = np.nanmean(known[h > 2.5])
kt0 = cKDTree(np.stack([x, y], 1)); D0, N0 = kt0.query(np.stack([x, y], 1), k=25, workers=8); W0 = np.exp(-(D0/22)**2)*np.minimum(a[N0], 80); W0[:, 0] = 0; pe0 = pe.copy(); post = pe.copy(); loc = np.full(len(R), P0)
for _ in range(25):
    q_ = np.where(np.isnan(known), post, known); loc = .5*loc+.5*((W0*q_[N0]).sum(1)+90*np.average(q_, weights=np.minimum(a, 80))*.5+90*P0*.5)/(W0.sum(1)+90); loc = np.clip(loc, .04, .9); o1, o0 = pe0*loc/P0, (1-pe0)*(1-loc)/(1-P0); post = o1/(o1+o0)
# A crown that was clearly yellow, orange or red in October is no evergreen, whatever stands around it (known evergreens stay below 1.0 red over green nine times in ten)
oc = [leaf_colour(q) for q in R]; rg_ = np.array([c[0][0]/max(c[0][1], 1e-3) for c in oc]); tr_ = np.array([c[1] for c in oc]); lo_ = np.log(np.clip(post, 1e-4, 1-1e-4)/np.clip(1-post, 1e-4, 1)); lo_ -= np.clip((rg_-1.02)/.25, 0, 1)*np.clip((tr_-.25)/.3, 0, 1)*3.2; post = 1/(1+np.exp(-lo_))
print("evergreen share by crown area: campus model alone %.3f, with the neighbourhood %.3f" % (np.average(pe0 > .5, weights=a), np.average(post > .5, weights=a))); pe = post
ev = np.where(isinv, False, pe > .5); rexp = g("rexp"); thin = isinv & (r < .55*rexp) & (n/np.maximum(a, 1) < 5) & (h > 6); r = np.where(thin, .72*rexp, r); print("crowns too thin for the lidar, widened to their trunk", thin.sum()); drop = np.zeros(len(R), "U12")
def rej(m, why): drop[(drop == "") & m & ~isinv] = why
rej((foot > .5) & (r < 3), "roof"); rej((foot > .3) & (r < 1.8), "roof"); rej((sf == 23) & (r < 2.6), "roof"); rej((wall < 1.0) & (r < 1.3) & ~ev, "wall")
rej(((pav == 1) | (pav == 2) | (sf == 11) | (sf == 12)) & (h < 4.4) & (r < 1.9), "vehicle"); rej((h < 5) & (nd19 < -.06), "not green"); rej(nd19 < -.17, "not green"); rej((r < 1.15) & (h > 6) & (nd19 < .1), "pole")
rej((r < .045*h) | ((r < .10*h) & (h > 11) & ~ev) | ((r < .062*h) & (h > 11)), "sliver"); rej((el > 4.2) & (r < 2.2), "line"); rej(((sf == 22) | (sf == 16) | (sf == 17) | (sf == 18)) & (r < 2.2), "surface"); rej(n/np.maximum(a, 1) < 1.1, "thin")
rej(h < 2.6, "low")
gs = [(q.get("g_202210"), q.get("g_202410")) for q in R]; gscore = np.array([.5*np.log(max(a_[0], .05))+.5*np.log(max(b_[0], .05)) if a_ and b_ and a_[1] > .4 and b_[1] > .4 else 0. for a_, b_ in gs]); rej((gscore < -.95) & (h > 5) & (r > 1.5), "gone")
for gx, gy in ((5.8, 194.6),): drop[np.hypot(np.array([q["cx"] for q in R])-gx, np.array([q["cy"] for q in R])-gy) < 1.5] = "gone"      # Arts Quad, felled by 2024, seen in the aerial
print("rejected", collections.Counter(drop[drop != ""]))
low = [R[i] for i in np.nonzero(drop == "low")[0]]
# ---- species
BIAS = {k: 1.0 for k in cls}
def prior(d): return np.log(np.array([d.get(c, .004) for c in cls]))
P_TOWN = prior(dict(norway_maple=.24, sugar_maple=.12, red_maple=.12, honeylocust=.06, red_oak=.08, norway_spruce=.11, white_pine=.05, hemlock=.05, crabapple=.10, cherry=.05, ash_walnut=.13, elm=.05, linden=.04, birch=.03, austrian_pine=.03, arborvitae=.05, beech=.02, pin_oak=.02, magnolia=.01, london_plane=.01, ginkgo=.005))
P_WOOD = prior(dict(red_oak=.20, sugar_maple=.18, red_maple=.12, ash_walnut=.17, beech=.08, hemlock=.14, white_pine=.07, linden=.06, birch=.03, norway_maple=.05, elm=.02, honeylocust=.05, norway_spruce=.03, austrian_pine=.01))
P_CAMP = prior(dict(red_oak=.12, crabapple=.18, norway_spruce=.09, white_pine=.04, austrian_pine=.06, red_maple=.08, sugar_maple=.05, norway_maple=.05, honeylocust=.08, london_plane=.03, hemlock=.03, arborvitae=.05, elm=.05, linden=.05, pin_oak=.03, cherry=.05, birch=.02, ginkgo=.01, ash_walnut=.06, beech=.02, magnolia=.02))
inds = cKDTree(np.array([[r_["x"], r_["y"]] for r_ in R if r_["inv"] and r_["inv"]["src"] == "cornell"])); camp = inds.query(np.stack([x, y], 1))[0] < 45
L = .75*np.log(pk+1e-4); evc = np.array([c in EVER for c in cls]); L += np.where(evc[None, :] == (pe > .5)[:, None], 0, -9)
# a white pine is a wide ragged crown, a hemlock or spruce a cone; a spruce of 20 m is not a crabapple
for i, c in enumerate(cls):
    if c in ("crabapple", "magnolia"): L[:, i] -= np.clip((h-8)/1.5, 0, 9)
    if c == "cherry": L[:, i] -= np.clip((h-11)/2, 0, 9)
    if c == "arborvitae": L[:, i] -= np.clip((h-9)/1.5, 0, 9)+np.clip((r-2.2)/.4, 0, 9)
    if c in ("red_oak", "sugar_maple", "ash_walnut", "elm", "linden", "london_plane", "honeylocust", "norway_maple", "red_maple", "pin_oak", "beech"): L[:, i] -= np.clip((4.2-h)/.8, 0, 5)
# class totals per kind of place are matched to what grows there; the pictures and the shape decide which tree is which
zone = np.where(woods, 0, np.where(camp, 1, 2))
for zi, P in enumerate((P_WOOD, P_CAMP, P_TOWN)):
    for e in (False, True):
        q = np.nonzero((zone == zi) & ((pe > .5) == e) & ~isinv & (drop == ""))[0]; c = np.nonzero(evc == e)[0]
        if len(q) < 50: continue
        t_ = np.exp(P[c]); t_ /= t_.sum(); b = np.zeros(len(c)); l = L[np.ix_(q, c)]
        for _ in range(80): m = l+b; m -= m.max(1, keepdims=True); p_ = np.exp(m); p_ /= p_.sum(1, keepdims=True); b += .7*(np.log(t_)-np.log(p_.mean(0)+1e-6))
        L[np.ix_(np.nonzero(zone == zi)[0], c)] += b
G = -np.log(-np.log(rng.rand(*L.shape)*.9998+.0001)); pick = np.argmax(L+.55*G, 1)            # drawn from the posterior, a little sharpened, so woods stay mixed
sp = []; grp = []
for i, q in enumerate(R):
    if q["inv"]: k, e = key(q["inv"]["bot"], q["inv"]["com"])
    else: k = e = cls[pick[i]]; k = "norway_spruce" if k == "ginkgo_c" else k
    sp.append(k); grp.append(e)
sp = np.array(sp); grp = np.array(grp)
# ---- trunk off the pavement (tree pits of planted trees stay where the inventory puts them)
def nudge(X_, Y_, lim=3.5):
    s = surf(X_, Y_); bad = np.isin(s, list(HARD)); d = np.array([(b*np.cos(t), b*np.sin(t)) for b in np.arange(.4, lim, .4) for t in np.arange(0, 6.28, .52)]); nx, ny = X_.copy(), Y_.copy(); left = bad.copy()
    for dx, dy in d:
        q = np.nonzero(left)[0]
        if not len(q): break
        ok = ~np.isin(surf(X_[q]+dx, Y_[q]+dy), list(HARD)); nx[q[ok]] = X_[q[ok]]+dx; ny[q[ok]] = Y_[q[ok]]+dy; left[q[ok]] = False
    return nx, ny, bad, left
nx, ny, bad, left = nudge(x, y); keep = drop == ""
inwall = left & (sf == 23); keep &= ~(inwall & ~isinv & (r < 4)); mv = bad & ~left & ~(isinv & (sf != 23)); x = np.where(mv, nx, x); y = np.where(mv, ny, y); print("trunks moved off hard ground", mv.sum(), "still in buildings", (inwall & keep).sum())
# ---- inventory trees the lidar did not see: planted since, or too thin in May. Young ones are believed; for large ones the October pictures must show a crown
kt = cKDTree(np.stack([x[keep], y[keep]], 1)); add = []; back = 0
def crown_there(u):
    g_, c_ = u.get("g_202410"), u.get("c_202410"); g2 = u.get("g_202210")
    if not g_ or not c_ or not g2: return False
    return g_[1] > .3 and np.log(max(g_[0], .05))+np.log(max(g2[0], .05)) > -.5 and (c_[3]-c_[0])/(c_[3]+c_[0]+1) > .12
for u in U:
    q = u["inv"]; k, e = key(q["bot"], q["com"]); d = q["dbh"]; yr = max([int(v) for v in __import__("re").findall(r"20\d\d", f"{q['yr']} {q['planted']}")] or [0]); young = d <= 4.5 or (yr >= 2021 and d <= 9)
    if "dead" in q["note"].lower() or "removed" in q["note"].lower(): continue
    hh, rr, bb_ = INVM.size(q, k, k in EVER); near_ = kt.query([q["x"], q["y"]])[0]
    if not young:
        if not crown_there(u) or near_ < max(1.5, .45*rr): continue
        back += 1
    elif near_ < 1.0: continue
    add.append(dict(x=q["x"], y=q["y"], z=u["z"], h=hh*rng.uniform(.9, 1.1), r=rr*rng.uniform(.9, 1.1), base=bb_, sp=k, grp=e, inv=q, rec=u if not young or d > 3 else None))
print("grown inventory trees the lidar missed but October shows", back)
print("young trees from the inventory", len(add), "of", len(U), "unseen")
# ---- autumn colour, measured crown by crown (october.py). leafy = how much of the crown still carried leaves that day
F = [leaf_colour(q) for q in R]; fall = np.array([f[0] for f in F]); trust = np.array([f[1] for f in F]); leafy = np.array([f[2] for f in F]); evs = np.array([k in EVER for k in sp]); trust = np.where(evs, 0, trust)
np.savez_compressed(f"{OUT}/fall_raw.npz", fall=fall, trust=trust, leafy=leafy, sp=sp, keep=keep, h=h, r=r, isinv=isinv)
# ---- write
N = keep.sum()+len(add); D = np.zeros(N, dtype=[("x", "<u2"), ("y", "<u2"), ("z", "<u2"), ("h", "u1"), ("r", "u1"), ("base", "u1"), ("sp", "u1"), ("fr", "u1"), ("fg", "u1"), ("fb", "u1"), ("fk", "u1"), ("flags", "u1"), ("time", "i1"), ("cover", "i1"), ("ldir", "u1"), ("lean", "u1"), ("seed", "u1"), ("dbh", "u1"), ("pad", "u1"), ("cx", "i1"), ("cy", "i1")])
i = np.nonzero(keep)[0]; AF = [leaf_colour(q["rec"]) if q["rec"] is not None and q["sp"] not in EVER else (np.zeros(3), 0., .8) for q in add]; col = np.vstack([fall[i], np.array([f_[0] for f_ in AF]).reshape(-1, 3)]); fk = np.concatenate([trust[i], [f_[1] for f_ in AF]]); lf = np.concatenate([leafy[i], [f_[2] for f_ in AF]])
AX, AY = np.concatenate([x[i], [q["x"] for q in add]]), np.concatenate([y[i], [q["y"] for q in add]]); AZ = np.concatenate([z[i], [q["z"] for q in add]])
hh = np.concatenate([h[i]+np.where(h[i] < 8, .7, .4), [q["h"] for q in add]]); rr = np.concatenate([r[i]*1.03+.1, [q["r"] for q in add]]); bb = np.concatenate([np.minimum(base[i], .6*h[i]), [q["base"] for q in add]])
SP = np.concatenate([sp[i], [q["sp"] for q in add]]); GR = np.concatenate([grp[i], [q["grp"] for q in add]]); wd = np.concatenate([woods[i], np.zeros(len(add), bool)]); iv = np.concatenate([isinv[i], np.ones(len(add), bool)])
with rasterio.open(f"{OUT}/dtm.tif") as s: DT = s.read(1)
AZ = DT[((ay1-AY)/.5).astype(int).clip(0, DT.shape[0]-1), ((AX-ax0)/.5).astype(int).clip(0, DT.shape[1]-1)]
dbh = np.array([ (R[k]["inv"]["dbh"]*.0254 if R[k]["inv"] and 1 < R[k]["inv"]["dbh"] < 90 else 0) for k in i]+[max(q["inv"]["dbh"], 2)*.0254 for q in add]); dbh = np.where(dbh > 0, dbh, .012*hh+.018*rr*2+.0011*hh*rr)
cxo = np.concatenate([[R[k]["cx"]-x[k] for k in i], np.zeros(len(add))]); cyo = np.concatenate([[R[k]["cy"]-y[k] for k in i], np.zeros(len(add))])
D["x"] = np.round((AX-ax0)*10); D["y"] = np.round((AY-ay0)*10); D["z"] = np.round((AZ-100)*100); D["h"] = np.clip(np.round(hh/.2), 1, 255); D["r"] = np.clip(np.round(rr/.06), 1, 255); D["base"] = np.clip(np.round(bb/.1), 0, 255); D["sp"] = [KEYS.index(k) for k in SP]
en = lambda c: np.round(np.sqrt(np.clip(c, 0, 1))*255); D["fr"], D["fg"], D["fb"], D["fk"] = en(col[:, 0]), en(col[:, 1]), en(col[:, 2]), np.round(fk*255)
isev = np.array([k in EVER for k in SP]); conifer_dec = GR == "ginkgo_c"; pink = np.concatenate([[(lambda s: s is not None and s[0] > 128 and s[0]-s[1] > 14 and s[2] > s[1]-6)(R[k]["s23"]) for k in i], np.zeros(len(add), bool)]); white = np.concatenate([[(lambda s: s is not None and min(s) > 168)(R[k]["s23"]) for k in i], np.zeros(len(add), bool)]) & np.isin(SP, ["cherry", "crabapple", "magnolia"])
D["flags"] = iv*1+isev*2+pink*4+wd*8+conifer_dec*16+white*32+(GR == "willow")*64
# timing: how far this tree had turned on 21 Oct against others of its species (red over green)
rg = col[:, 0]/np.maximum(col[:, 1], 1e-3); tm = np.zeros(N)
for k in KEYS:
    q = (SP == k) & (fk > .5)
    if q.sum() > 20: o = np.argsort(np.argsort(rg[q])); tm[q] = (o/(q.sum()-1)-.5)*2*.8
D["time"] = np.round(tm*127); D["seed"] = rng.randint(0, 256, N); D["ldir"] = rng.randint(0, 256, N); ln = np.clip(np.abs(rng.normal(0, 1.3, N))+np.where(wd, .6, 0), 0, 6); D["lean"] = np.round(ln*10); D["dbh"] = np.clip(np.round(dbh*100), 1, 255); D["cx"] = np.clip(np.round(cxo*20), -127, 127); D["cy"] = np.clip(np.round(cyo*20), -127, 127)
# leaves left on 21 October against others of the species: below zero = barer than usual, above = still full. Only where the picture is good
cv = rng.normal(0, .12, N)
for k in KEYS:
    q = (SP == k) & (fk > .4)
    if q.sum() > 20 and k not in EVER: m = np.median(lf[q]); cv[q] = np.where(lf[q] < m, (lf[q]-m)/max(m, .2), (lf[q]-m)/max(1-m, .2)*.6)
D["cover"] = np.round(np.clip(np.where(isev, 0, cv), -.9, 1)*127)
# order by 64 m cells so that the browser gets ranges
CS = 64; ci, cj = ((AX-ax0)//CS).astype(int), ((AY-ay0)//CS).astype(int); NW, NH = -(-(ax1-ax0)//CS), -(-(ay1-ay0)//CS); c = cj*NW+ci; o = np.lexsort((-hh, c)); D = D[o]; cnt = np.bincount(c, minlength=NW*NH); start = np.concatenate([[0], np.cumsum(cnt)])
os.makedirs(f"{GEN}/trees", exist_ok=True); D.tofile(f"{GEN}/trees/trees.bin")
json.dump(dict(version=1, count=int(N), stride=D.dtype.itemsize, origin=[ax0, ay0], extent=list(AREA), cell=CS, nx=int(NW), ny=int(NH), start=start.tolist(), species=KEYS,
    fields={k: [str(D.dtype[k]), D.dtype.fields[k][1]] for k in D.dtype.names}, units=dict(x="0.1 m from origin", y="0.1 m from origin", z="0.01 m above 100 m", h="0.2 m", r="0.06 m mean crown radius", base="0.1 m lowest foliage", sp="index in species", frgb="sqrt(leaf albedo)*255, measured on 21 October 2022 (or 18 October 2024 where that picture is better)", fk="confidence*255", flags="1 inventory, 2 evergreen, 4 pink in April, 8 in woods, 16 deciduous conifer, 32 white in April, 64 willow", time="autumn timing -127..127, + early", cover="leaves left in late October against others of its species, -127 bare..127 full", ldir="lean direction /256 turn", lean="0.1 degree", dbh="cm", cxcy="crown centre from trunk, 0.05 m"),
    credit="USGS 3DEP lidar 2020, USDA NAIP 2022, NYS orthos 2023, Cornell Grounds and City of Ithaca tree inventories"), open(f"{GEN}/trees/trees.json", "w"))
core = (AX > -1500) & (AX < 2000) & (AY > -1500) & (AY < 1500); print("TREES", N, "in core", core.sum(), "bytes", D.nbytes); print(collections.Counter(SP).most_common()); print("evergreen share", isev.mean().round(3), "woods", wd.mean().round(2), "pink", pink.sum(), "white", white.sum(), "inventory", iv.sum())
np.savez_compressed(f"{OUT}/trees.npz", x=AX[o], y=AY[o], z=AZ[o], h=hh[o], r=rr[o], base=bb[o], sp=SP[o], ev=isev[o], woods=wd[o], inv=iv[o], fall=col[o], fk=fk[o], dbh=dbh[o], time=tm[o]); pickle.dump(low, open(f"{OUT}/low.pkl", "wb")); print("C4_DONE")
