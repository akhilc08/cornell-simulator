"""Built ground as real geometry, in the architecture vertex format.  $GP geo/ground/built.py [stairs walls kerbs paint iron]   (default: all that has input)
Reads stairs.json, walls.pkl, kerbs.pkl, paint.pkl, z.npy. Writes gen/ground/built/<L>/<ix>_<iy>.glb (L 0: 125 m tiles, everything; L 1: 250 m tiles, plain steps and walls), gen/ground/built.json"""
import os, sys, json, pickle, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mb import MB; import glb
O = os.path.expanduser("~/scratch/ground2"); OUT = os.path.expanduser("~/far-above/web/public/gen/ground"); R = .25; T0 = time.time()
rng = np.random.default_rng(7)
class Tiles:
    def __init__(s): s.t = {}
    def at(s, L, x, y, name="opaque"): S = (125, 250)[L]; k = (L, int((x+1500)//S), int((y+1500)//S)); return s.t.setdefault(k, {}).setdefault(name, MB())
    def write(s):
        import shutil; I = {}; d = OUT+"/built.new"; shutil.rmtree(d, ignore_errors=True); st = {}
        for (L, ix, iy), ms in sorted(s.t.items()):
            S = (125, 250)[L]; M = [m.mesh(n) for n, m in ms.items() if m.k]
            if not M: continue
            os.makedirs(f"{d}/{L}", exist_ok=True); z = np.concatenate([m["pos"][:, 2] for m in M]); by = glb.write(f"{d}/{L}/{ix}_{iy}.glb", M, (-1500+(ix+.5)*S, -1500+(iy+.5)*S, round(float((z.min()+z.max())/2))), unit=glb.U/2 if L == 0 else glb.U); n = sum(len(m["idx"]) for m in M); I[f"{L}/{ix}_{iy}"] = [round(float(z.min()), 2), round(float(z.max()), 2), n, by]; q = st.setdefault(L, [0, 0, 0]); q[0] += 1; q[1] += n; q[2] += by
        shutil.rmtree(OUT+"/built", ignore_errors=True); os.rename(d, OUT+"/built"); print({k: "%d tiles %.0fk triangles %.1f MB" % (v[0], v[1]/1e3, v[2]/1e6) for k, v in st.items()}, "%.0fs" % (time.time()-T0)); return I
def at(z, x, y): from scipy import ndimage as ndi; x, y = np.atleast_1d(x), np.atleast_1d(y); return ndi.map_coordinates(z, [np.clip((1500-y)/R-.5, 0, z.shape[0]-1.01), np.clip((x+1500)/R-.5, 0, z.shape[1]-1.01)], order=1, mode="nearest")
STONE = {"concrete": ("concrete_precast", (.86, .85, .82), .4), "stone": ("bluestone_smooth", (.95, .95, .95), .45), "granite": ("granite_grey", (.95, .95, .95), .35), "wood": ("wood_weathered", (.8, .8, .8), .5), "llenroc": ("bluestone_smooth", (.92, .93, .9), .5)}
def stair(T, S):
    a, b = np.array(S["a"]), np.array(S["b"]); L = np.linalg.norm(b-a); u = (b-a)/L; nl = np.array([-u[1], u[0]]); n = S["n"]; t0, t1 = S["t0"], S["t1"]; z0, z1 = S["z0"], S["z1"]; h = (z1-z0)/n; d = L/max(n-1, 1) if n > 1 else L; mat, col, wth = STONE[S["mat"]]; c = (a+b)/2; m, f = T.at(0, *c), T.at(1, *c); P = lambda s, t, z: np.array([*(a+u*s+nl*t), z]); r = np.random.default_rng(S["id"] % 100000+S["run"]); wood = S["mat"] == "wood"
    # how the steps are made: one pour, or single stones of 1.2 to 1.9 m, or timbers
    W = t1-t0; k = max(1, int(round(W/(1.5 if S["mat"] in ("stone", "granite", "llenroc") else 40)))); cut = np.linspace(t0, t1, k+1); un = np.array([*u, 0]); up = np.array([0, 0, 1.]); left = np.array([*nl, 0]); bev = .022 if not wood else .008; nose = .022 if S["mat"] != "wood" else .03
    for i in range(n):
        s = i*d if n > 1 else 0; zt = z0+(i+1)*h; dep = d+(.05 if i < n-1 else .32); cc = cut.copy()
        if k > 1: cc[1:-1] += r.uniform(-.25, .25, k-1)
        for q in range(k):
            tl, th = cc[q]+(.003 if q else 0), cc[q+1]-(.003 if q < k-1 else 0); dz, tw = (r.normal(0, .0015), r.normal(0, .0012)) if k > 1 else (r.normal(0, .0006), 0); cl = tuple(np.array(col)*(1+r.normal(0, .035 if k > 1 else .012))); zz = zt+dz; uo = r.uniform(0, 3), r.uniform(0, 3); wear = -.004 if S["mat"] != "wood" else 0.
            # tread in three parts across, a little worn in the middle; rounded nose; riser set back under it
            ts = np.linspace(tl, th, 4 if k == 1 and W > 1.4 else 3); w3 = np.interp(ts, [t0, t0+.3*W, t1-.3*W, t1], [0, wear, wear, 0]); f0 = s-nose; v = lambda ss, z: np.array([P(ss, t, z+dw+tw*(t-tl)) for t, dw in zip(ts, w3)]); A, B, C, D = v(f0+bev, zz), v(s+dep, zz), v(f0, zz-bev), v(f0, zz-.05-bev*.2); j = len(ts); ii = np.arange(j-1); Q = np.concatenate([np.stack([ii, ii+j, ii+j+1], 1), np.stack([ii, ii+j+1, ii+1], 1)]); uv = lambda y0, y1: np.vstack([np.column_stack([ts+uo[0], np.full(j, y0+uo[1])]), np.column_stack([ts+uo[0], np.full(j, y1+uo[1])])]); nn = lambda a_, b_: np.vstack([np.tile(a_, (j, 1)), np.tile(b_, (j, 1))]); al = np.r_[np.full(j, wth+.12), np.full(j, wth+.28)]
            n1 = (up*.92-un*.38); n2 = (up*.38-un*.92); Qr = Q[:, ::-1]
            m.add(np.vstack([A, B]), up, uv(0, dep), mat, Qr if np.cross(np.vstack([A, B])[Q[0, 1]]-np.vstack([A, B])[Q[0, 0]], np.vstack([A, B])[Q[0, 2]]-np.vstack([A, B])[Q[0, 0]])[2] < 0 else Q, cl, al[:, None][:, 0])
            for lo, hi, na, nb, y0, y1, aa in ((C, A, n2, n1, -.03, 0, wth), (D, C, -un, n2, -.08, -.03, wth)):
                p = np.vstack([lo, hi]); w = np.cross(p[Q[0, 1]]-p[Q[0, 0]], p[Q[0, 2]]-p[Q[0, 0]]); m.add(p, nn(na, nb), uv(y0, y1), mat, Q if w@(na+nb) > 0 else Qr, cl, aa)
            rs = f0+(.02 if not wood else .035); E, F = v(rs, zz-.05-bev*.2), v(rs, zt-h-.02 if i else z0-.45)
            if not wood or i == 0 or True:
                for lo, hi, na, y0, y1, a0, a1 in ((E, D, -up, -.02, 0, wth, wth), (F, E, -un, -h, -.05, min(wth+.35, 1), wth+.05)):
                    p = np.vstack([lo, hi]); w = np.cross(p[Q[0, 1]]-p[Q[0, 0]], p[Q[0, 2]]-p[Q[0, 0]]); m.add(p, na, uv(y0, y1), mat, Q if w@na > 0 else Qr, tuple(np.array(cl)*.97), np.r_[np.full(j, a0), np.full(j, a1)])
        for e, sg in ((t0, -1), (t1, 1)):  # ends of the step, down into the ground
            if not S["cheek"]: q = [P(s-nose+.02, e, zt), P(s+dep, e, zt), P(s+dep, e, zt-h-.5), P(s-nose+.02, e, zt-h-.5)]; q = q if sg < 0 else q[::-1]; w = np.cross(q[1]-q[0], q[2]-q[0]); q = q if w@(left*sg) > 0 else q[::-1]; m.quad(*q, mat, n=left*sg, col=col, al=wth+.2)
        # far version
        for g in (f,): g.quad(P(s, t1, zt), P(s, t0, zt), P(s+dep, t0, zt), P(s+dep, t1, zt), mat, n=up, col=col, al=wth+.1); g.quad(P(s, t1, zt-h-.02), P(s, t0, zt-h-.02), P(s, t0, zt), P(s, t1, zt), mat, n=-un, col=tuple(np.array(col)*.9), al=wth+.2)
    sl = h/d if n > 1 else 0
    if S["cheek"]:
        cw = .24 if W < 3 else .3; hh = .10 if S["cheek"] == 1 else .45
        for e, sg in ((t0-cw, -1), (t1, 1)):
            q = np.array([[-.35, z0+hh*.6], [-.05, z0+h+hh*.8], [L+.02, z1+hh], [L+.42, z1+hh]]); s_ = q[:, 0]; pth = np.array([P(x, e+cw/2, z) for x, z in q]); bl, br, B_ = .5*cw, -.5*cw, .018
            m.sweep(pth, [(br, -1.0), (br, -B_), (br+B_, 0), (bl-B_, 0), (bl, -B_), (bl, -1.0)][::-1], mat, col=col, al=[.75, wth, wth+.1, wth+.1, wth, .75], smooth=False); f.sweep(pth, [(bl, -1.0), (bl, 0), (br, 0), (br, -1.0)], mat, col=col, al=wth)
            for k_, sd in ((0, -1), (3, 1)): x, z = q[k_]; pp = [P(x, e, z-1), P(x, e+cw, z-1), P(x, e+cw, z-B_), P(x, e, z-B_)]; w = np.cross(pp[1]-pp[0], pp[2]-pp[0]); m.quad(*(pp if w@(un*sd) > 0 else pp[::-1]), mat, n=un*sd, col=col, al=wth+.2)
    rails = {"both": [t0, t1], "left": [t1], "right": [t0], "one": [t0 if S["id"] % 2 else t1], "none": []}[S["rail"]]
    if W > 4.2 and S["rail"] == "both": rails = [t0, (t0+t1)/2, t1]
    if S["rail"] == "centre": rails = [(t0+t1)/2]
    for t in rails:
        o = -.12 if t == t1 and S["cheek"] else .12 if t == t0 and S["cheek"] else (.07 if t == t0 else -.07 if t == t1 else 0); q = t+(cwc(S, W)*(-1 if t == t0 else 1) if S["cheek"] and t in (t0, t1) else o); g = "iron_black" if not wood else "wood_weathered"; rr = .021 if not wood else .04; line = lambda s: z0+h+sl*np.clip(s, 0, L)
        if L < .8 and n < 4: continue
        for hr in ((.9, .5) if S["mat"] != "stone" else (.9,)):
            e0, e1 = -.32, L+.32; m.tube([P(e0, q, line(e0)+hr-h*.5), P(-.02, q, line(0)+hr), P(L, q, line(L)+hr), P(e1, q, line(L)+hr)], rr if hr > .6 else rr*.8, g, 8 if hr > .6 else 6)
        k = max(2, int(np.ceil((L+.4)/1.7))+1); xs = np.linspace(-.22, L+.22, k)
        for x in xs: zb = z0 if x < 0 else z0+h*np.floor(x/d+1) if x < L else z1; m.tube([P(x, q, zb-.05), P(x, q, line(x)+.9-(h*.35 if x < 0 else 0))], rr*.95, g, 6, cap=False); m.box(P(x, q, zb-.005), un*.05, left*.05, .012, g, bev=.003)
def cwc(S, W): return (.24 if W < 3 else .3)/2
def main(what):
    T = Tiles(); info = {}
    if "stairs" in what:
        S = json.load(open(O+"/stairs.json")); [stair(T, s) for s in S if not s["inb"]]; info["stairs"] = [[*s["a"], *s["b"], s["t0"], s["t1"], s["z0"], s["z1"], s["n"]] for s in S if not s["inb"]]; print(len(info["stairs"]), "flights")
    for n in ("walls", "kerbs", "paint", "iron"):
        if n in what and os.path.exists(f"{O}/{n}.pkl"): mod = __import__("built_"+n); mod.build(T, pickle.load(open(f"{O}/{n}.pkl", "rb")), info)
    info.update(version=1, origin=[-1500, -1500], levels=[dict(id=0, size=125), dict(id=1, size=250)], tiles=T.write()); json.dump(info, open(OUT+"/built.json", "w"), separators=(",", ":"))
if __name__ == "__main__": main(sys.argv[1:] or ["stairs", "walls", "kerbs", "paint", "iron"])
