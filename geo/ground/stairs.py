"""Every mapped staircase, measured.  $GP geo/ground/stairs.py -> ~/scratch/ground2/stairs.json (one entry per straight run)
Axis from OpenStreetMap, moved and given its width by the surface network's paved evidence, flights and landings from the lidar profile, riser count from the rise.
HAND holds what was read off the 6 inch aerial by eye (risers can be counted there): s is metres along the axis from the lower mapped end, t metres to the left of it.
entry: dict(id, a, b (foot and head of the axis, campus metres), t0, t1 (right and left edge), z0, fl=[(s0, s1, n, z_low, z_high)...], mat, cheek, rail, kind)"""
import os, sys, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from osm import *; from scipy import ndimage as ndi
O = os.path.expanduser("~/scratch/ground2"); R = .25
# id: overrides. fl = (s0, s1, steps); t = (right edge, left edge); shift = move along the axis; ends = new axis ends in campus metres
HAND = {
 1119664507: dict(t=(-1.9, .05), fl=[(.55, 8.35, 14)], mat="concrete", cheek=0, rail="right"),       # Libe Slope, top of the path behind McGraw
 404099030: dict(t=(-1.55, .95), fl=[(1.2, 9.9, 17)], mat="concrete", cheek=1, rail="both"),             # Ho Plaza up to the store lawn
}
SKIP = {802039133, 1340184350, 1340184352, 1340184347, 404098996, 1134944828, 1381302075, 1381302077, 1134944830, 1134944831, 199584325, 1133976826, 404099034, 1528919764}  # inside or part of buildings, or not steps on the ground
def at(z, x, y): i = np.clip((np.asarray(x)+1500)/R-.5, 0, z.shape[1]-1.01); j = np.clip((1500-np.asarray(y))/R-.5, 0, z.shape[0]-1.01); return ndi.map_coordinates(z, [j, i], order=1, mode="nearest")
def crop(z, x, y, m=4):
    i0, i1, j0, j1 = int((x.min()+1500)/R)-m, int((x.max()+1500)/R)+m+1, int((1500-y.max())/R)-m, int((1500-y.min())/R)+m+1; i0, j0 = max(i0, 0), max(j0, 0); q = np.asarray(z[..., j0:j1, i0:i1]).astype(np.float32); return lambda b, X, Y: ndi.map_coordinates(q if b is None else q[b], [(1500-Y)/R-.5-j0, (X+1500)/R-.5-i0], order=1, mode="nearest")
def edges(P, a, u, n, L, w0):
    """the paved strip under the stair: best (centre, width) for the whole run"""
    from seg_labels import NI; s = np.arange(0, L+.01, .5); t = np.arange(-5, 5.01, .125); X = a[0]+u[0]*s[:, None]+n[0]*t[None]; Y = a[1]+u[1]*s[:, None]+n[1]*t[None]; f = crop(P, X, Y); e = sum(f(NI[c], X, Y) for c in ("asphalt", "concrete", "brick", "gravel"))/255; e = np.median(np.clip(np.log((e+.03)/(1.03-e)), -3, 3), 0); c = np.r_[0, np.cumsum(e)]*.125
    best = (-1e9, 0, w0)
    for i in range(0, len(t), 1):
        for j in range(i+8, min(i+66, len(t))):
            w = t[j]-t[i]; m = (c[j]-c[i])/w; o = [(c[i]-c[max(i-6, 0)])/max((i-max(i-6, 0))*.125, .1), (c[min(j+6, len(t))]-c[j])/max((min(j+6, len(t))-j)*.125, .1)]; q = 2*min(m, 2)-min(max(o), 2)-.5*min(min(o), 2)-((w-w0)/(.6*w0))**2*.6-((t[i]+t[j])/2/1.5)**2*.6
            if q > best[0]: best = (q, t[i], t[j])
    return best
def flights(s, z):
    """runs steeper than 10 degrees; landings between them stay"""
    g = np.gradient(ndi.gaussian_filter1d(z, .3/(s[1]-s[0])), s); up = g > .17; d = s[1]-s[0]; up = ndi.binary_closing(np.pad(up, 20), iterations=int(.35/d))[20:-20] if len(up) > 3 else up; l, k = ndi.label(up); F = []
    for q in range(1, k+1):
        i = np.nonzero(l == q)[0]; a, b = i[0], i[-1]
        if s[b]-s[a] > .5 and z[b]-z[a] > .22: F.append([s[a], s[b], z[a], z[b]])
    return F
def main():
    W, _ = load(); P = np.load(O+"/prob.npy", mmap_mode="r"); Z = np.load(O+"/z0.npy", mmap_mode="r"); B = box(-1500, -1500, 2000, 1500); out = []; cnt = 0; bld = np.load(O+"/bmask.npy", mmap_mode="r")
    for w in W:
        if w.get("highway") != "steps" or not w.line.intersects(B) or w.id in SKIP: continue
        c = np.array(w.line.coords)[:, :2]; z = at(Z, c[[0, -1], 0], c[[0, -1], 1]); c = c if z[1] >= z[0] else c[::-1]; h = HAND.get(w.id, {}); cnt += 1
        # straight runs: cut the line where it turns by more than 20 degrees
        d = np.diff(c, axis=0); an = np.degrees(np.arctan2(d[:, 1], d[:, 0])); cut = [0]+[i for i in range(1, len(d)) if abs((an[i]-an[i-1]+180) % 360-180) > 20]+[len(c)-1]; runs = [(c[i], c[j]) for i, j in zip(cut[:-1], cut[1:]) if np.linalg.norm(c[j]-c[i]) > 1.2]; tot = float(w.get("step_count", 0) or 0); tmp = []
        for ri, (a, b) in enumerate(runs):
            L = np.linalg.norm(b-a); u = (b-a)/L; n = np.array([-u[1], u[0]]); sf = w.get("surface"); wood = sf == "wood"; wild = "Gorge" in w.get("name", "") or sf in ("dirt", "unpaved", "ground", "gravel"); w0 = 1.6 if wood or wild else 2.4
            q, t0, t1 = edges(P, a, u, n, L, w0)
            if q < 1.0: t0, t1 = -w0/2, w0/2
            if "t" in h: t0, t1 = h["t"]
            tm = (t0+t1)/2; s = np.arange(-1.5, L+1.51, .1); X = [a[0]+u[0]*s+n[0]*(tm+k*(t1-t0)) for k in (-.3, 0, .3)]; Y = [a[1]+u[1]*s+n[1]*(tm+k*(t1-t0)) for k in (-.3, 0, .3)]; f = crop(Z, np.concatenate(X), np.concatenate(Y)); zz = np.mean([f(None, x, y) for x, y in zip(X, Y)], 0)
            F = [[s0, s1, float(np.interp(s0, s, zz)), float(np.interp(s1, s, zz)), k] for s0, s1, k in h["fl"]] if "fl" in h else [v+[0] for v in flights(s, zz)]
            for v in F: tmp.append((ri, a, u, n, L, t0, t1, v, wood, wild, q))
        rise = sum(v[7][3]-v[7][2] for v in tmp); r0 = rise/tot if tot and .11 < rise/tot < .21 else .16
        for ri, a, u, n, L, t0, t1, (s0, s1, z0, z1, k), wood, wild, q in tmp:
            k = k or max(1, int(round((z1-z0)/r0))); lim = .27
            if (s1-s0)/k < lim and not wild:  # too steep for the length seen: the lidar rounds both ends, so stretch the flight
                e = (lim*k-(s1-s0))/2; s0, s1 = s0-e, s1+e
            x, y = a+u*s0, a+u*s1; m = "wood" if wood else "stone" if wild or w.get("surface") in ("paving_stones", "sett") else "concrete"; i, j = int(((x[0]+y[0])/2+1500)/R), int((1500-(x[1]+y[1])/2)/R)
            out.append(dict(id=w.id, run=ri, a=[round(float(v), 3) for v in x], b=[round(float(v), 3) for v in y], t0=round(float(t0), 2), t1=round(float(t1), 2), z0=round(float(z0), 3), z1=round(float(z1), 3), n=int(k), mat=h.get("mat", m), cheek=h.get("cheek", 1 if (m == "concrete" and t1-t0 > 1.5) else 0), rail=h.get("rail", "both" if w.get("handrail") == "yes" else "none" if w.get("handrail") == "no" or wild else "one"), ev=round(float(q), 2), inb=bool(bld[j, i]), hand=bool(h), name=w.get("name", "")))
    json.dump(out, open(O+"/stairs.json", "w"), indent=0); r = np.array([(o["z1"]-o["z0"])/o["n"] for o in out]); t = np.array([np.hypot(o["b"][0]-o["a"][0], o["b"][1]-o["a"][1])/o["n"] for o in out]); wd = np.array([o["t1"]-o["t0"] for o in out])
    print(cnt, "staircases,", len(out), "flights,", sum(o["n"] for o in out), "steps; riser median %.3f (%.3f..%.3f) tread median %.2f (%.2f..%.2f) width median %.1f; in buildings %d; weak evidence %d" % (np.median(r), *np.percentile(r, [5, 95]), np.median(t), *np.percentile(t, [5, 95]), np.median(wd), sum(o["inb"] for o in out), sum(o["ev"] < 1 for o in out)))
if __name__ == "__main__": main()
