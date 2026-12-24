"""Kerbs measured from the lidar.  $GP geo/ground/kerb.py [x0 y0 x1 y1]     needs surf/*.pkl, z_true.npy (shape.py), pts.npz
Road and land are smoothed apart, each only from its own points, so the ground really steps at the road edge.
-> zr.npy (road level, valid on and just beside roads), z.npy (land), gx/gy.npy again, kerbs.pkl: list of dict(p (n,2) road edge with the land on the left, zr, zl, h (n), kind)
A stretch counts as kerbed where the land stands 5 cm or more above the road over at least 6 m. Elsewhere both levels are made equal."""
import os, sys, pickle, time, numpy as np, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from heights import sep, gauss1, solve, planefit, bin_mean, log, R, W, H, X0, Y1
from scipy import ndimage as ndi
import torch.nn.functional as TF, shapely
from shapely.geometry import Polygon, box, LineString
from shapely.ops import unary_union, linemerge
from fit import resample
O = os.path.expanduser("~/scratch/ground2"); BS = 250; RL = (11, 12); dev = "cuda"
def polys(g): return [g] if g.geom_type == "Polygon" else [p for q in getattr(g, "geoms", []) for p in polys(q)]
def main(q):
    A = np.load(O+"/pts.npz"); g = A["g"]; bm = np.load(O+"/bmask.npy", mmap_mode="r"); C = np.load(O+"/cls.npy", mmap_mode="r"); full = q == [-1500, -1500, 2000, 1500]; z = np.load(O+"/z_mesh.npy"); zt = np.load(O+"/z_true.npy", mmap_mode="r"); f = O+"/zr.npy"; ZR = np.load(f) if os.path.exists(f) else z.copy(); f = O+"/z.npy"; ZL = np.load(f) if os.path.exists(f) and not full else z.copy(); zz = zt-z  # what the drawing takes away: rock, buildings
    kf = O+"/kerbs.pkl"; K = {} if full or not os.path.exists(kf) else pickle.load(open(kf, "rb")); o = np.argsort(((1500-g[:, 1])//BS)*14+((g[:, 0]+1500)//BS), kind="stable"); stat = []
    for iy in range(12):
        for ix in range(14):
            x0, y0 = -1500+ix*BS, -1500+iy*BS
            if x0+BS <= q[0] or x0 >= q[2] or y0+BS <= q[1] or y0 >= q[3]: continue
            m = 12; i0, i1, j0, j1 = max(int((x0-m-X0)/R), 0), min(int((x0+BS+m-X0)/R), W), max(int((Y1-y0-BS-m)/R), 0), min(int((Y1-y0+m)/R), H); w, h = i1-i0, j1-j0; cl = np.asarray(C[j0:j1, i0:i1]); road = np.isin(cl, RL)
            if not road.any(): K[(ix, iy)] = []; continue
            k = (g[:, 0] > X0+i0*R) & (g[:, 0] < X0+i1*R) & (g[:, 1] > Y1-j1*R) & (g[:, 1] < Y1-j0*R); p = g[k]; px, py = np.clip(((p[:, 0]-X0)/R).astype(int)-i0, 0, w-1), np.clip(((Y1-p[:, 1])/R).astype(int)-j0, 0, h-1); ok = ~np.asarray(bm[j0:j1, i0:i1])[py, px]; ref = np.asarray(zt[j0:j1, i0:i1]); ok &= np.abs(p[:, 2]-ref[py, px]) < .45; p, px, py = p[ok], px[ok], py[ok]
            gy, gx = np.gradient(ndi.gaussian_filter(ref, 3), R); dz = gx[py, px]*(p[:, 0]-(X0+(i0+px+.5)*R))-gy[py, px]*(p[:, 1]-(Y1-(j0+py+.5)*R)); P = torch.tensor(p[:, 2]-dz, device=dev).float(); X, Y = torch.tensor(px, device=dev), torch.tensor(py, device=dev); edge = ndi.distance_transform_edt(road)-ndi.distance_transform_edt(~road); e = edge[py, px]*R; F = []
            for s in (1, -1):  # road points, then land points; half a hand's width at the very edge belongs to neither
                a = torch.tensor(s*e > .12, device=dev); n, zc = bin_mean(X[a], Y[a], P[a], W=w, H=h); v, sup = solve(n, zc, sig=(.55, 1.0, 1.7, 2.8) if s > 0 else (.5, .85, 1.4, 2.4)); F.append((v.cpu().numpy(), sup.cpu().numpy()))
            (fr, sr), (fl, sl) = F; fr = np.where(sr, fr, ref); fl = np.where(sl, fl, ref); D = pickle.load(open(f"{O}/surf/{ix}_{iy}.pkl", "rb")); me = box(x0, y0, x0+BS, y0+BS); U = unary_union([p_ for p_, c in D["hard"] if c in RL]).buffer(.01).buffer(-.01); bl = D["bld"].buffer(.35); L = []
            step = np.zeros((h, w), np.float32); num = np.zeros((h, w), np.float32); smp = lambda a, x, y: ndi.map_coordinates(a, [(Y1-y)/R-.5-j0, (x-X0)/R-.5-i0], order=1, mode="nearest")
            for u in polys(U):
                for r in [u.exterior]+list(u.interiors):
                    c = np.array(r.coords)[:, :2]
                    if Polygon(c).exterior.is_ccw: c = c[::-1]  # land on the left: outer ring clockwise ...
                    if r is not u.exterior: c = c[::-1]         # ... holes counter-clockwise
                    ln = LineString(c).difference(me.boundary.buffer(.05)).difference(bl)
                    for t in (list(ln.geoms) if hasattr(ln, "geoms") else [ln]):
                        if t.is_empty or t.length < 1.0: continue
                        v, s_ = resample(np.array(t.coords), 1.0); d = np.gradient(v, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]+1e-9; nl = np.stack([-d[:, 1], d[:, 0]], 1); a, b = v-nl*.1, v+nl*.1; zr, zl = smp(fr, *(v-nl*.05).T), smp(fl, *(v+nl*.05).T); hh = zl-zr; hh = ndi.median_filter(hh, 5, mode="nearest") if len(hh) > 4 else hh; hh = ndi.gaussian_filter1d(hh, 1.6, mode="nearest"); L.append(dict(p=v, zr=ndi.gaussian_filter1d(zr, 1.2, mode="nearest"), h=hh, s=s_))
            out = []
            for l in L:
                on = l["h"] > .05; on = ndi.binary_opening(ndi.binary_closing(np.pad(on, 4, mode="edge"), iterations=2), iterations=2)[4:-4] if len(on) > 5 else on & (np.mean(on) > .6); l["on"] = on; l["h"] = np.where(on, np.clip(l["h"], .03, .24), 0.); hs = ndi.gaussian_filter1d(l["h"], .8, mode="nearest"); l["h"] = np.minimum(np.where(on, np.maximum(l["h"], hs), hs), .24); l["zl"] = l["zr"]+l["h"]; out.append(l); stat += list(l["h"][on])
            K[(ix, iy)] = out
            # write both levels: within 2.5 m of the edge each side follows its own points, further away the common surface
            pts = np.concatenate([l["p"] for l in out]) if out else np.zeros((0, 2)); hv = np.concatenate([l["h"] for l in out]) if out else np.zeros(0)
            if len(pts): s1 = np.zeros((h, w)); s0 = np.zeros((h, w)); jj, ii = np.clip(((Y1-pts[:, 1])/R).astype(int)-j0, 0, h-1), np.clip(((pts[:, 0]-X0)/R).astype(int)-i0, 0, w-1); np.add.at(s0, (jj, ii), 1); np.add.at(s1, (jj, ii), hv); s1, s0 = (ndi.gaussian_filter(t, 4) for t in (s1, s0)); hm = s1/(s0+1e-9); hm[s0 < 1e-6] = 0
            else: hm = np.zeros((h, w))
            d = np.abs(edge)*R; wn = np.clip((2.6-d)/1.0, 0, 1); kd = np.clip(hm/.04, 0, 1); mid = (fr+fl)/2; a = np.where(road, fr, fl); common = ref; nr = np.where(d < 2.6, common+(fr-common)*wn*kd, common); nl_ = np.where(d < 2.6, common+(fl-common)*wn*kd, common); sj, si = slice(int((Y1-y0-BS)/R)-j0, int((Y1-y0)/R)-j0), slice(int((x0-X0)/R)-i0, int((x0+BS-X0)/R)-i0); t = np.s_[int((Y1-y0-BS)/R):int((Y1-y0)/R), int((x0-X0)/R):int((x0+BS-X0)/R)]
            zd = zz[t]; ZR[t] = nr[sj, si]-zd; ZL[t] = np.where(road, nr, nl_)[sj, si]-zd; 
            # the land level is also needed just inside the road edge, for corners of land triangles
            rim = road & (edge*R < .8); ZL[t] = np.where(rim[sj, si], nl_[sj, si]-zd, ZL[t])
    np.save(O+"/zr.npy", ZR); np.save(O+"/z.npy", ZL); pickle.dump(K, open(kf, "wb")); n = sum(l["on"].sum() for v in K.values() for l in v); tot = sum(len(l["on"]) for v in K.values() for l in v); log("kerbs %.1f km of %.1f km road edge, height median %.3f, 10-90%% %.3f..%.3f" % (n/1e3, tot/1e3, *np.percentile(stat, [50, 10, 90])) if len(stat) else "none")
if __name__ == "__main__": main([float(v) for v in sys.argv[1:5]] if len(sys.argv) > 4 else [-1500, -1500, 2000, 1500])
