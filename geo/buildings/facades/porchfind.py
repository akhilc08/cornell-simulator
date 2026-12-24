"""Front porches the roof models missed. Looks at the survey points in a band along the street front of every house, inside and outside the outline.
  $GEO geo/buildings/facades/porchfind.py   -> ~/data/facades/porches.json {id: {n: [nu, nv], s0, s1, d0, d1, zw, zo, inside}}   (local metres, heights above origin). Main forge only: needs the point store."""
import os, sys, json, math, numpy as np, concurrent.futures as cf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "../..")]
import dress, shell
from shapely.geometry import Polygon, Point, LineString
from shapely import contains_xy
_P = {}
def pts(x0, y0, x1, y1):
    if not _P:
        from points import Points, OUT
        _P["P"] = Points(); _P["h"] = np.load(f"{OUT}/hag.npy", mmap_mode="r"); _P["r"] = np.load(f"{OUT}/rough.npy", mmap_mode="r")
    from points import X0, Y0, W, H
    P = _P["P"]; i0, i1 = max(0, int(x0-X0)), min(W-1, int(x1-X0)); j0, j1 = max(0, int(y0-Y0)), min(H-1, int(y1-Y0))
    if i1 < i0 or j1 < j0: return np.zeros((0, 3)), np.zeros(0), np.zeros(0)
    ix = np.concatenate([np.arange(P.start[j*W+i0], P.start[j*W+i1+1]) for j in range(j0, j1+1)]); return np.asarray(P.xyz[ix], "f8"), np.asarray(_P["h"][ix]), np.asarray(_P["r"][ix])
def one(m):
    if m["use"] not in ("house", "apartments", "mixed", "office", "fraternity") or m["area"] > 420 or not m.get("street") or (m["style"] or "Old style") not in ("Old style", "Colonial", "Bungalow", "Cottage", "Mansion", "Cape cod"): return None
    f = [*m["origin"][:2], m["rot"]]; z0 = m["origin"][2]; F = Polygon(m["outline"]).buffer(0); su, sv = shell.to_local(*m["street"][:2], f); b = F.bounds; cu, cv = (b[0]+b[2])/2, (b[1]+b[3])/2
    d = np.array([su-cu, sv-cv]); n = (float(np.sign(d[0])), 0.) if abs(d[0])/(b[2]-b[0]+8) > abs(d[1])/(b[3]-b[1]+8) else (0., float(np.sign(d[1]))); t = (-n[1], n[0]); S = lambda u, v: u*t[0]+v*t[1]; D = lambda u, v: u*n[0]+v*n[1]
    q = np.array(m["outline"]); s0, s1 = S(q[:, 0], q[:, 1]).min(), S(q[:, 0], q[:, 1]).max(); dm = D(q[:, 0], q[:, 1]).max()
    if any(D(*p["at"]) > dm-3 for p in []) or any(p["out"] == [n[0], n[1]] or (p["out"][0] == n[0] and p["out"][1] == n[1]) for p in m["porches"]): return ("has", m["id"])
    r = max(b[2]-b[0], b[3]-b[1])/2+6; c = shell.to_world([[cu, cv]], f)[0]; X, hag, rough = pts(c[0]-r*1.45, c[1]-r*1.45, c[0]+r*1.45, c[1]+r*1.45)
    if len(X) < 50: return ("thin", m["id"])
    u, v = shell.to_local(X[:, 0], X[:, 1], f); s, dd, z = S(u, v), D(u, v), X[:, 2]-z0; k = (s > s0-.2) & (s < s1+.2) & (dd > dm-4.2) & (dd < dm+3.4); s, dd, z, h, ro = s[k], dd[k], z[k], hag[k], rough[k]; low = (h > 2.0) & (h < 4.35) & (ro < 22); up = h > 4.6
    # is this low roof already a block of its own?
    for bl in m["blocks"]:
        R = bl["rect"]; e = [D(x, y) for x in R[:2] for y in R[2:]]
        if bl["eave"] < 4.2 and max(e) > dm-1 and max(e)-min(e) < 4.2: return ("block", m["id"])
    best = None; W = int(math.ceil(s1-s0))
    for w0 in np.arange(-1.6, 2.7, .3):                                   # back line of the band, metres outside the outline (negative: inside)
        a = dm+w0-.0; bnd = (dd > a) & (dd < a+2.6); c = (s[bnd]-s0).astype(int).clip(0, W-1) if bnd.any() else np.zeros(0, int); L = np.bincount(c, low[bnd], minlength=W); A = np.bincount(c, up[bnd] & (dd[bnd] > a+.4), minlength=W); G = np.bincount(c, (h[bnd] < 1.2), minlength=W); on = (L >= 2) & (L > 1.5*A) & (L > .45*G); sc = on.sum()-1.1*(A > L).sum()
        if best is None or sc > best[0]: best = (sc, w0, on)
    sc, w0, on = best
    if on.sum() < max(2, .33*W): return ("none", m["id"])
    i = np.flatnonzero(on); g = [[i[0], i[0]]]
    for j in i[1:]:
        if j-g[-1][1] <= 2: g[-1][1] = j
        else: g.append([j, j])
    g = max(g, key=lambda g: g[1]-g[0]); a, e = s0+g[0], s0+g[1]+1; k = low & (s > a) & (s < e) & (dd > dm+w0-.6) & (dd < dm+w0+3.1)
    if k.sum() < 8 or e-a < 1.8: return ("weak", m["id"])
    d0, d1 = np.percentile(dd[k], [4, 96]); P = np.polyfit(dd[k], z[k], 1); res = np.abs(np.polyval(P, dd[k])-z[k]); keep = res < np.percentile(res, 75)+.05; P = np.polyfit(dd[k][keep], z[k][keep], 1) if keep.sum() > 6 else P
    if np.median(np.abs(np.polyval(P, dd[k])-z[k])) > .28 or d1-d0 < .8: return ("rough", m["id"])
    # a low house: its own roof explains these points
    pu, pv = s[k]*t[0]+dd[k]*n[0], s[k]*t[1]+dd[k]*n[1]; zr = np.full(k.sum(), np.nan)
    for r_ in m["roof"]: q_ = contains_xy(Polygon(r_["poly"]).buffer(.05), pu, pv); zr[q_] = r_["plane"][0]*pu[q_]+r_["plane"][1]*pv[q_]+r_["plane"][2]
    if np.isfinite(zr).sum() > 5 and np.nanmedian(np.abs(zr-z[k])) < .55: return ("roof", m["id"])
    zw, zo = float(np.polyval(P, d0)), float(np.polyval(P, d1)); return ("found", m["id"], dict(n=n, s0=round(float(max(a, s0)), 2), s1=round(float(min(e, s1)), 2), d0=round(float(d0), 2), d1=round(float(d1+.1), 2), zw=round(zw, 2), zo=round(zo, 2), inside=round(float(dm-d0), 2), front=round(float(dm), 2), N=int(k.sum())))
if __name__ == "__main__":
    import collections
    M = dress.load()
    with cf.ProcessPoolExecutor(6) as ex: R = [r for r in ex.map(one, M, chunksize=20) if r]
    print(collections.Counter(r[0] for r in R)); json.dump({r[1]: r[0] for r in R}, open(os.path.expanduser("~/data/facades/porch_class.json"), "w")); F = {r[1]: r[2] for r in R if r[0] == "found"}; os.makedirs(os.path.expanduser("~/data/facades"), exist_ok=True); json.dump(F, open(os.path.expanduser("~/data/facades/porches.json"), "w")); q = list(F.values()); print("inside the outline by (m)", np.percentile([p["inside"] for p in q], [10, 25, 50, 75, 90]).round(2), "depth", np.percentile([p["d1"]-p["d0"] for p in q], [10, 50, 90]).round(2), "width", np.percentile([p["s1"]-p["s0"] for p in q], [10, 50, 90]).round(2), "edge height", np.percentile([p["zo"] for p in q], [10, 50, 90]).round(2)); print(list(F.items())[:3])
