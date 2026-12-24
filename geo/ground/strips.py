"""Fit both edges of every mapped road and path to the surface network's evidence.  $GP geo/ground/strips.py
For each OpenStreetMap line: cross-sections every metre, then the smoothest pair of edges (left, right) that runs along the strongest paved/unpaved contrast (dynamic programming over both offsets).
-> ~/scratch/ground2/strips.pkl: list of dict(id, cls, kind, name, mid (n,2), left (n,2), right (n,2), s (n), w (median width), ev (share of the length with real evidence), tags)"""
import os, sys, pickle, numpy as np, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from osm import *; from classes import ID; from seg_labels import N, NI; import numba as nb
from scipy import ndimage as ndi
O = os.path.expanduser("~/scratch/ground2"); R = .25; STEP = 1.0; DT = .125
SU = {"asphalt": "asphaltpath", "concrete": "concrete", "concrete:plates": "concrete", "concrete:lanes": "concrete", "paving_stones": "paver", "bricks": "brick", "gravel": "gravel", "fine_gravel": "gravel", "pebblestone": "gravel", "compacted": "gravel", "dirt": "dirt", "ground": "dirt", "earth": "dirt", "unpaved": "gravel", "wood": "deck", "metal": "deck", "metal_grid": "deck", "sett": "bluestone", "woodchips": "bed", "grass": "rough", "grass_paver": "rough", "sand": "sand"}
# default width, least, most
RW = {"motorway": (11, 8, 14), "trunk": (11, 7, 15), "primary": (10, 6, 15), "secondary": (9, 6, 14), "tertiary": (8.5, 5, 13.5), "unclassified": (7, 4.5, 12), "residential": (7.5, 4.5, 11), "tertiary_link": (5, 3.5, 9), "motorway_link": (5, 4, 9), "track": (2.8, 2, 4.5)}
SW = {"parking_aisle": (6, 3.5, 9), "driveway": (3.2, 2.2, 8), "alley": (3.5, 2.5, 6), None: (4.6, 2.6, 10)}
P = None
def init():
    global P
    P = np.load(O+"/prob.npy", mmap_mode="r")
def lo(p): p = np.clip(p, .01, .99); return np.log(p/(1-p))
def smooth_line(c, step=STEP, sg=1.6):
    """resampled every metre and rounded a little; ends stay"""
    l = LineString(c); n = max(2, int(round(l.length/step))+1); s = np.linspace(0, l.length, n); p = np.array([l.interpolate(t).coords[0] for t in s]); k = 6
    if n > 4: a = np.concatenate([2*p[0]-p[k:0:-1] if n > k else np.repeat(p[:1], k, 0), p, 2*p[-1]-p[-2:-2-k:-1] if n > k else np.repeat(p[-1:], k, 0)]); q = ndi.gaussian_filter1d(a, sg/step, axis=0)[k:-k]; w = np.clip(np.minimum(s, s[-1]-s)/3, 0, 1)[:, None]; p = q*w+p*(1-w)
    return p, s
def normals(p): d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]+1e-9; return np.stack([-d[:, 1], d[:, 0]], 1)
def sample(ch, x, y):
    i0, i1, j0, j1 = int((x.min()+1500)/R)-2, int((x.max()+1500)/R)+3, int((1500-y.max())/R)-2, int((1500-y.min())/R)+3; i0, j0 = max(i0, 0), max(j0, 0); q = sum(np.asarray(P[c, j0:j1, i0:i1]).astype(np.float32) for c in ch)/255
    if q.size == 0: return np.zeros_like(x)
    return ndi.map_coordinates(q, [(1500-y)/R-.5-j0, (x+1500)/R-.5-i0], order=1, mode="nearest")
@nb.njit(cache=True)
def solve(DL, DR, MI, L, Rr, w0, sw, c0, sc, a, b, wmin, wmax, fit):
    """states (l, r); DL, DR edge contrast, MI(l, r) inside mean through its running sum"""
    n = DL.shape[0]; nl, nr = len(L), len(Rr); C = np.full((n, nl, nr), 1e9); B = np.zeros((n, nl, nr), np.int8)
    for s in range(n):
        for i in range(nl):
            for j in range(nr):
                w = Rr[j]-L[i]
                if w < wmin or w > wmax: continue
                m = (MI[s, j+fit]-MI[s, i])/max(w, .1); d = -(DL[s, i]+DR[s, j])-.35*m+((w-w0)/sw)**2+(((L[i]+Rr[j])/2-c0)/sc)**2; best = 1e9; k = 0
                if s == 0: best = 0.
                else:
                    for di in range(-1, 2):
                        for dj in range(-1, 2):
                            p, q = i+di, j+dj
                            if p < 0 or q < 0 or p >= nl or q >= nr: continue
                            v = C[s-1, p, q]+a*(abs(di)+abs(dj))+b*abs(di-dj)
                            if v < best: best = v; k = (di+1)*3+dj+1
                C[s, i, j] = best+d; B[s, i, j] = k
    k = np.argmin(C[n-1]); i, j = k//nr, k % nr; ol = np.zeros(n); orr = np.zeros(n)
    for s in range(n-1, -1, -1):
        ol[s] = L[i]; orr[s] = Rr[j]; k = B[s, i, j]; i, j = i+k//3-1, j+k % 3-1
    return ol, orr
def fit(a):
    id_, c, kind, cls, (w0, wmin, wmax), T, chans, tags = a; p, s = smooth_line(c); n = normals(p); t = np.arange(-T, T+1e-6, DT); X = p[:, None]+n[:, None]*t[None, :, None]
    e = np.clip(lo(sample(chans, X[..., 0], X[..., 1])), -3, 3); e = ndi.gaussian_filter1d(e, 1.0/STEP, axis=0, mode="nearest"); cs = np.concatenate([np.zeros((len(e), 1)), np.cumsum(e, 1)*DT], 1); m = int(.6/DT); nt = len(t)
    # contrast across a possible edge at t: paved side minus unpaved side, over 60 cm each
    bi = np.arange(nt); hi = np.clip(bi+m, 0, nt); lw = np.clip(bi-m, 0, nt); right_of = (cs[:, hi]-cs[:, bi])/np.maximum((hi-bi)*DT, DT); left_of = (cs[:, bi]-cs[:, lw])/np.maximum((bi-lw)*DT, DT); D = np.clip(right_of-left_of, -4, 4)
    half = nt//2; q = int(round(T/DT)); li = np.arange(0, half+int(.4/DT)); ri = np.arange(half-int(.4/DT), nt); L, Rr = t[li], t[ri]; DL, DR = D[:, li], -D[:, ri]; f0 = half-int(.4/DT)
    # one pair for the whole line first, then let it move
    g = np.full((len(L), len(Rr)), 1e9)
    for i in range(0, len(L), 2):
        w = Rr-L[i]; ok = (w >= wmin) & (w <= wmax); g[i, ok] = -(DL[:, i].mean()+DR[:, ok].mean(0))-.35*((cs[:, ri[ok]]-cs[:, li[i]][:, None])/w[ok]).mean(0)+((w[ok]-w0)/(.5*w0))**2+(((L[i]+Rr[ok])/2)/(1.6 if kind != "road" else 2.2))**2
    k = np.unravel_index(g.argmin(), g.shape); w1, c1 = Rr[k[1]]-L[k[0]], (Rr[k[1]]+L[k[0]])/2
    l, r = solve(DL, DR, cs, L, Rr, w1, .28*w1+.25, c1, 1.0 if kind != "road" else 1.4, .55, .25, wmin, wmax, f0); ii = np.arange(len(s)); jl = np.rint((l+T)/DT).astype(int); jr = np.rint((r+T)/DT).astype(int); good = (D[ii, jl] > 1.0)*.5+(-D[ii, jr] > 1.0)*.5
    sm = lambda v: ndi.gaussian_filter1d(v, 1.8/STEP, mode="nearest") if len(v) > 3 else v
    l, r = sm(l), sm(r); return dict(id=id_, cls=cls, kind=kind, mid=p+n*((l+r)/2)[:, None], left=p+n*r[:, None], right=p+n*l[:, None], s=s, w=float(np.median(r-l)), ev=float(good.mean()), good=good, tags=tags)
def jobs():
    W, _ = load(); J = []; B = box(-1500, -1500, 2000, 1500)
    for w in W:
        h = w.get("highway")
        if h is None or w.poly is not None or not w.line.intersects(B) or w.get("tunnel") in ("yes", "building_passage", "culvert") or w.get("covered") == "yes" or h in ("proposed", "construction", "corridor", "elevator", "platform", "bus_stop"): continue
        l = w.line.intersection(B.buffer(-1)); l = max(l.geoms, key=lambda q: q.length) if hasattr(l, "geoms") else l
        if l.is_empty or l.length < 1.5 or l.geom_type != "LineString": continue
        s = w.get("surface"); c = np.array(l.coords)[:, :2]
        if h in RW or h == "service":
            u = RW.get(h) or SW.get(w.get("service"), SW[None]); cls = "road" if s in (None, "asphalt", "paved", "concrete", "concrete:plates") else SU.get(s, "road"); ch = [NI["asphalt"], NI["concrete"]] if s and s.startswith("concrete") else [NI["asphalt"]]
            if cls in ("gravel", "dirt"): ch = [NI["gravel"], NI["asphalt"], NI["concrete"]]
            J.append((w.id, c, "road" if h != "service" else "service", ID[cls], u, 8. if h != "service" else 6., ch, dict(w.tags)))
        elif h in ("footway", "path", "cycleway", "pedestrian"):
            x = w.get("footway") == "crossing"; cls = SU.get(s, "concrete" if w.get("footway") == "sidewalk" or s == "paved" else "asphaltpath"); u = (4.8, 2.5, 9) if h == "pedestrian" else (1.6, 1.1, 3.4) if w.get("footway") == "sidewalk" else (2.2, 1.1, 4.4)
            if cls in ("dirt", "gravel") or (h == "path" and s is None): u = (1.4, .8, 2.6)
            ch = [NI["asphalt"], NI["concrete"], NI["brick"]]
            if cls == "concrete" and w.get("footway") == "sidewalk": ch = [NI["concrete"], NI["brick"]]
            if cls in ("gravel", "dirt") or (h == "path" and s is None): ch = [NI["gravel"], NI["asphalt"], NI["concrete"]]
            if h == "path" and s is None: cls = "dirt"
            J.append((w.id, c, "crossing" if x else "path", ID[cls], u, 5. if h == "pedestrian" else 3.2, ch, dict(w.tags)))
    return J
if __name__ == "__main__":
    J = jobs(); init()
    with cf.ProcessPoolExecutor(12, initializer=init) as ex: S = list(ex.map(fit, J, chunksize=16))
    pickle.dump(S, open(O+"/strips.pkl", "wb"))
    for k in ("road", "service", "path", "crossing"): q = [s for s in S if s["kind"] == k]; print(k, len(q), "length %.1f km" % (sum(s["s"][-1] for s in q)/1e3), "width median %.2f" % np.median([s["w"] for s in q]), "with evidence %.2f" % np.average([s["ev"] for s in q], weights=[s["s"][-1] for s in q]))
