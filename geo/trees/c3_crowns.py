"""Census step 3: separate crowns and measure them.
Canopy surface -> peaks that stand out from their neighbours by enough (persistence) -> basins. Where the inventories know the
trunks, crowns are shared out between trunks by distance over expected crown radius, so a wide oak stays one tree and a
clump of pines becomes several. Every crown is then measured from its own returns. Output per tile: list of dicts (npz)."""
import numpy as np, rasterio, sys, time, pickle, concurrent.futures as cf
from numba import njit
from rasterio.windows import from_bounds
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from cfg import *
import inv
R = 0.5; ax0, ay0, ax1, ay1 = AREA; PAD = 40; CP = f"{OUT}/crown"; os.makedirs(CP, exist_ok=True)

def allo(a):
    """Expected crown radius in metres from species and trunk inches; measured spread wins."""
    d = a["dbh"]*2.54; b = (a["bot"]+" "+a["com"]).lower()
    if d > 200: d = 30.
    if any(k in b for k in ("pinus", "pine")): r = .6+.075*d
    elif any(k in b for k in ("picea", "abies", "spruce", "tsuga", "pseudotsuga", "hemlock", "larix", "metaseq", "taxodium")): r = .7+.062*d
    elif any(k in b for k in ("thuja", "juniper", "chamaecy", "taxus", "yew", "ilex")): r = .5+.055*d
    elif any(k in b for k in ("malus", "crab", "cornus", "cercis", "amelan", "magnol", "prunus", "cherry", "crataeg", "syringa", "hawthorn", "serviceb", "redbud", "dogwood")): r = .8+.115*d
    else: r = .8+.107*d
    r = min(r, 12.5)
    if a["spread"] > 1.5: r = .35*r+.65*min(a["spread"]/2*1.08, 13)
    return max(r, .7)

@njit(cache=True)
def basins(z, minh):
    """Label every cell above minh with the peak reached by steepest ascent."""
    H, W = z.shape; nxt = np.full(H*W, -1, np.int64)
    for j in range(H):
        for i in range(W):
            if z[j, i] < minh: continue
            b = z[j, i]; bk = j*W+i; best = 0.0
            for dj in range(-1, 2):
                for di in range(-1, 2):
                    a, c = j+dj, i+di
                    if (dj == 0 and di == 0) or a < 0 or c < 0 or a >= H or c >= W: continue
                    s = (z[a, c]-b)/(1.41421356 if dj and di else 1.0)
                    if s > best or (s == best and s == 0 and z[a, c] == b and a*W+c > bk and best == 0.0 and False): best = s; bk = a*W+c
            nxt[j*W+i] = bk
    lab = np.full(H*W, -1, np.int64); st = np.zeros(H*W, np.int64)
    for k in range(H*W):
        if nxt[k] < 0 or lab[k] >= 0: continue
        n = 0; q = k
        while lab[q] < 0 and nxt[q] != q: st[n] = q; n += 1; q = nxt[q]
        r = lab[q] if lab[q] >= 0 else q
        lab[q] = r
        for m in range(n): lab[st[m]] = r
    return lab.reshape(H, W)

@njit(cache=True)
def merge(z, lab, ev, tb, te, kd):
    """Merge basins whose peak does not stand out. Processes saddles from high to low."""
    H, W = z.shape; n = 0; E1, E2, ES = [], [], []
    for j in range(H):
        for i in range(W):
            a = lab[j, i]
            if a < 0: continue
            for dj, di in ((0, 1), (1, 0), (1, 1), (1, -1)):
                c, d = j+dj, i+di
                if c < 0 or d < 0 or c >= H or d >= W: continue
                b = lab[c, d]
                if b >= 0 and b != a: E1.append(a); E2.append(b); ES.append(min(z[j, i], z[c, d]))
    m = len(E1); es = np.array(ES) if m else np.zeros(0); o = np.argsort(-es); par = np.arange(H*W); zf = z.ravel()
    def find(p, x):
        while p[x] != x: p[x] = p[p[x]]; x = p[x]
        return x
    for q in o:
        a, b = find(par, E1[q]), find(par, E2[q])
        if a == b: continue
        if zf[a] < zf[b]: a, b = b, a                              # b is the lower peak
        pb = zf[b]; per = pb-es[q]; e = ev.ravel()[b]; d = R_*np.hypot(a//W-b//W, a % W-b % W)
        lim = te*pb+.35 if e else tb*pb+.7
        if per < lim and d < (.6+.16*pb if e else 1.5+.36*pb): par[b] = a; continue
        if d < (.5+.07*pb)*kd: par[b] = a
    for j in range(H):
        for i in range(W):
            if lab[j, i] >= 0: lab[j, i] = find(par, lab[j, i])
    return lab
R_ = R

def read(name, b, bands=None, res=R):
    with rasterio.open(name) as s: return s.read(bands, window=from_bounds(*b, s.transform), boundless=True, fill_value=0, out_shape=None if bands is None or isinstance(bands, int) else None)

def job(t):
    ix, iy = t; x0, y0 = ix*TILE-PAD, iy*TILE-PAD; x1, y1 = x0+TILE+2*PAD, y0+TILE+2*PAD; W = H = int((TILE+2*PAD)/R); P = []
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            f = f"{OUT}/veg/{ix+a}_{iy+b}.npy"
            if os.path.exists(f): q = np.load(f); P.append(q[(q[:, 0] >= x0) & (q[:, 0] < x1) & (q[:, 1] >= y0) & (q[:, 1] < y1)])
    P = np.concatenate(P) if P else np.zeros((0, 11), "f4")
    if len(P) < 30: return t, []
    ci, cj = ((P[:, 0]-x0)/R).astype(int).clip(0, W-1), ((y1-P[:, 1])/R).astype(int).clip(0, H-1); hag = P[:, 3].astype(float); veg = P[:, 4] > 0
    # roofs: solid returns above 2.2 m. Plant points hugging a roof edge at roof height are gutters, not trees
    roof = np.zeros((H, W)); s = ~veg & (hag > 2.2); np.maximum.at(roof, (cj[s], ci[s]), hag[s]); solid = ndi.binary_opening(ndi.binary_closing(roof > 0, np.ones((3, 3))), np.ones((3, 3)))
    near = ndi.maximum_filter(np.where(solid, roof, 0), 5); bad = veg & (near[cj, ci] > 0) & (hag < near[cj, ci]+.9) & (hag > near[cj, ci]-9)
    infoot = P[:, 8] > 0; bad |= veg & infoot & (hag < near[cj, ci]+1.4); dist_solid = ndi.distance_transform_edt(~solid)*R
    # keep plant points beside a wall when there are plenty of them away from the edge line too
    veg &= ~bad; lin = P[:, 5]; veg &= ~((lin > .93) & (P[:, 6] < .12)); V = P[veg]; vh = hag[veg]; vi, vj = ci[veg], cj[veg]
    if len(V) < 30: return t, []
    chm = np.zeros((H, W)); hi = vh > 1.3; np.maximum.at(chm, (vj[hi], vi[hi]), vh[hi]); cnt = np.zeros((H, W)); np.add.at(cnt, (vj[hi], vi[hi]), 1)
    # lone returns in the air (birds, wires) go; then close the gaps between bare branches
    sup = ndi.uniform_filter(cnt, 5)*25; chm[(sup < 3)] = 0
    full = ndi.grey_closing(ndi.maximum_filter(chm, footprint=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])), 5); full = np.where(ndi.binary_closing(chm > 0, np.ones((5, 5))) | (chm > 0), full, 0)
    b = (x0, y0, x1, y1); cir = read(f"{ORT}/2023_cir.tif", b).astype(float); f2 = lambda a: a.reshape(H, 2, W, 2).mean((1, 3)); nir, red = f2(cir[0]), f2(cir[1]); ndvi = (nir-red)/np.maximum(nir+red, 1)
    dtm = read(f"{OUT}/dtm.tif", b, 1)
    # evergreen crowns stay bright in infrared in early spring, but so does lawn seen through bare branches: use crown darkness in red too
    evs = ndi.gaussian_filter(ndvi, 1.5); redS = ndi.gaussian_filter(red, 1.5); ev = (evs > .13) & (redS < 125)
    g = lambda a, s: ndi.gaussian_filter(np.where(full > 0, a, 0), s)/np.maximum(ndi.gaussian_filter((full > 0).astype(float), s), 1e-3)
    zs = np.where(full > 0, np.where(ev, g(full, 1.1), g(full, 2.2)), 0) + np.random.RandomState(1).rand(H, W)*1e-6
    lab = merge(zs, basins(zs, 1.4), ev, .085, .04, 1.0)
    # inventory trunks in this window
    I = [a for a in INV if x0+2 < a["x"] < x1-2 and y0+2 < a["y"] < y1-2]; T = []
    pk = np.unique(lab[lab >= 0]); pz = zs.ravel()[pk]; pxy = np.stack([x0+(pk % W+.5)*R, y1-(pk//W+.5)*R], 1); owner = {int(k): -1 for k in pk}
    if I:
        ip = np.array([[a["x"], a["y"]] for a in I]); ir = np.array([allo(a) for a in I]); it = cKDTree(ip); vt = cKDTree(V[:, :2])
        # does the lidar see this tree at all?
        seen = np.array([np.sum(vh[vt.query_ball_point(ip[k], max(1.2, .7*ir[k]))] > 1.6) for k in range(len(I))]) >= 5
        cell = np.array([lab[int((y1-p[1])/R), int((p[0]-x0)/R)] for p in ip])
        for n, k in enumerate(pk):                                        # each peak goes to the trunk it fits best, or stays its own tree
            c = [q for q in it.query_ball_point(pxy[n], 13) if seen[q]]
            if not c: continue
            d = np.hypot(*(ip[c]-pxy[n]).T)/ir[c]; q = int(np.argmin(d))
            if d[q] < .85 or (cell[c[q]] == k and d[q] < 1.6): owner[int(k)] = c[q]
        # share the cells of owned crowns between trunks
        jj, ii = np.nonzero(lab >= 0); L = lab[jj, ii]; uo = np.array([owner[int(k)] for k in pk]); pos = np.searchsorted(pk, L); own = uo[pos]; lab2 = L.copy()
        k = own >= 0; cx, cy = x0+(ii[k]+.5)*R, y1-(jj[k]+.5)*R; s = np.nonzero(seen)[0]
        if k.any() and len(s):
            st = cKDTree(ip[s]); dd, nn = st.query(np.stack([cx, cy], 1), k=min(10, len(s))); dd, nn = np.atleast_2d(dd.reshape(len(cx), -1)), nn.reshape(len(cx), -1); w = dd/ir[s][nn.clip(0, len(s)-1)]; w[~np.isfinite(dd)] = 1e9
            m = w.argmin(1); q = w[np.arange(len(m)), m]; lab2[k] = np.where(q < 1.75, -2-s[nn[np.arange(len(m)), m]], -1)
        lab = np.full((H, W), -1, np.int64); lab[jj, ii] = lab2
    else: seen = np.zeros(0, bool)
    # lonely slivers cut off by the sharing join nothing: keep the biggest connected part per label
    uniq = [int(u) for u in np.unique(lab) if u != -1]; sl = ndi.find_objects((np.searchsorted(np.array(sorted(uniq)), lab)+1)*(lab != -1)) if uniq else []
    pl = lab[vj, vi]; order = np.argsort(pl, kind="stable"); pls = pl[order]; out = []
    A = read(f"{ORT}/2023.tif", b).astype(float); rgb = np.stack([f2(A[c]) for c in range(3)]); CIR = np.stack([nir, red, f2(cir[2])]); GC = read(f"{OUT}/gcnt.tif", b, 1); PV = read(f"{OUT}/paved.tif", b, 1); NA = {}
    for nm in ("naip_201909", "naip_202110", "naip_202210", "naip_202410"): NA[nm] = read(f"{ORT}/{nm}.tif", b).astype(float)
    for n, u in enumerate(sorted(uniq)):
        s = sl[n]
        if s is None: continue
        m = lab[s] == u; a = m.sum()*R*R; lo, hi_ = np.searchsorted(pls, u, "left"), np.searchsorted(pls, u, "right"); q = order[lo:hi_]
        if len(q) < 5: continue
        X, Y, Z = V[q, 0].astype(float), V[q, 1].astype(float), vh[q]; tall = Z > 1.3
        if tall.sum() < 5: continue
        isinv = u <= -2; top = np.percentile(Z, 99.3) if len(q) > 60 else Z.max()
        cx, cy = X[tall].mean(), Y[tall].mean()
        if isinv: a_ = I[-2-u]; tx, ty = a_["x"], a_["y"]
        else:
            low = tall & (Z < .55*top); w = (lambda k: (X[k].mean(), Y[k].mean())); tx, ty = (w(low) if low.sum() >= 6 else (cx, cy)); tx, ty = .5*tx+.5*cx, .5*ty+.5*cy
            pj, pi = np.unravel_index(np.argmax(np.where(m, zs[s], -1)), m.shape); px, py = x0+(s[1].start+pi+.5)*R, y1-(s[0].start+pj+.5)*R; e_ = ev[s][m].mean()
            if e_ > .4: tx, ty = px, py                                  # conifers: trunk is under the tip
        if not (ix*TILE <= tx < (ix+1)*TILE and iy*TILE <= ty < (iy+1)*TILE): continue
        # crown radius: how far foliage reaches in eight directions, and the area it covers
        ang = np.arctan2(Y-cy, X-cx); rr = np.hypot(X-cx, Y-cy); sec = ((ang+np.pi)/(2*np.pi)*8).astype(int) % 8; rs = [np.percentile(rr[(sec == k) & tall], 93) if ((sec == k) & tall).sum() > 2 else np.nan for k in range(8)]
        rsec = np.nanmean(rs) if np.isfinite(rs).sum() >= 4 else np.sqrt(a/np.pi); rad = .5*rsec+.5*np.sqrt(a/np.pi)
        ev2 = np.cov(np.stack([X[tall], Y[tall]])) if tall.sum() > 5 else np.eye(2); ew = np.sqrt(np.maximum(np.linalg.eigvalsh(ev2), 1e-6)); elong = ew[1]/ew[0]
        zz = Z[tall]; hist = np.histogram(zz, bins=np.arange(1.3, top+1, max(.5, top/24)))[0].astype(float); cs = np.cumsum(hist)/max(hist.sum(), 1); base = float(np.percentile(zz, 6))
        # widest height and how pointed the top is: radius of the returns in the upper quarter against the middle
        up, mid = zz > .8*top, (zz > .35*top) & (zz < .7*top); rt = np.percentile(rr[tall][up], 85) if up.sum() > 4 else np.nan; rm = np.percentile(rr[tall][mid], 85) if mid.sum() > 4 else np.nan
        cells = m & (full[s] > .45*top); cells = cells if cells.sum() > 3 else m; js, is_ = np.nonzero(cells); js, is_ = js+s[0].start, is_+s[1].start
        # colours of the crown: sunlit half of its pixels
        def col(B):
            v = B[:, js, is_]; l = v[:3].sum(0); k = l >= np.percentile(l, 45); return v[:, k].mean(1).round(1).tolist() if (l > 0).mean() > .8 else None
        rec = dict(x=tx, y=ty, z=float(dtm[int((y1-ty)/R), int((tx-x0)/R)]), h=float(top), r=float(rad), a=float(a), cx=cx, cy=cy, base=base, elong=float(elong), n=int(len(q)), taper=float(rt/rm) if np.isfinite(rt) and np.isfinite(rm) and rm > .1 else 1.,
                   ndvi=float(np.mean(ndvi[js, is_])), ndvi_hi=float(np.percentile(ndvi[js, is_], 75)), evf=float(ev[js, is_].mean()), pen=float(np.mean(V[q, 7])), gfr=float(GC[s][m].sum()/(GC[s][m].sum()+len(q))), q25=float(np.percentile(zz, 25)/top), q50=float(np.percentile(zz, 50)/top), q75=float(np.percentile(zz, 75)/top), inten=float(np.mean(V[q, 9])), paved=int(PV[int((y1-ty)/R), int((tx-x0)/R)]), pavedf=float((PV[s][m] > 0).mean()), fill=float(m.sum()*R*R/(np.pi*max(rad, .3)**2)), wall=float(dist_solid[int((y1-cy)/R), int((cx-x0)/R)]), foot=float(V[q, 8].mean()),
                   s23=col(rgb), cir=col(CIR), **{k[5:]: col(v) for k, v in NA.items()}, inv=(I[-2-u] if isinv else None), rexp=float(allo(I[-2-u])) if isinv else 0.)
        out.append(rec)
    # inventory trees the lidar did not see: planted since, or too thin, or gone
    for k, a in enumerate(I):
        if ix*TILE <= a["x"] < (ix+1)*TILE and iy*TILE <= a["y"] < (iy+1)*TILE and not any(o["inv"] is a for o in out):
            out.append(dict(x=a["x"], y=a["y"], z=float(dtm[int((y1-a["y"])/R), int((a["x"]-x0)/R)]), h=0., r=0., inv=a, unseen=True, seen=bool(seen[k])))
    return t, out
INV = inv.load()
if __name__ == "__main__":
    T = [tuple(map(int, a.split(","))) for a in sys.argv[1:]] or tiles(); t0 = time.time(); N = M = U = 0
    with cf.ProcessPoolExecutor(12) as ex:
        for t, o in ex.map(job, T):
            pickle.dump(o, open(f"{CP}/{t[0]}_{t[1]}.pkl", "wb")); u = sum(1 for a in o if a.get("unseen")); N += len(o)-u; U += u; M += sum(1 for a in o if a.get("inv") and not a.get("unseen")); print(t, len(o)-u, "crowns", u, "unseen", round(time.time()-t0), "s", flush=True)
    print("C3_DONE crowns", N, "with inventory", M, "inventory unseen", U)
