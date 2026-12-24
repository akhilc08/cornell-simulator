"""Ground colour as reflectance: no sun shadow, cars, people, crowns or leaning walls.  $GP geo/ground/albedo.py [x0 y0 x1 y1]
Five aerials, each turned into reflectance (cal.json: gamma, gain, haze per band, fitted to Sentinel-2 surface reflectance), each relit where the lidar says the sun was blocked, each levelled to the
others inside every surface class, then a weighted middle value: what only one flight shows (a car, a person, a shadow edge) drops out. Crowns that hide the ground all year and building lean are filled from the same surface around them.
-> albedo.npy (uint8, 0.25 m, sRGB-encoded)"""
import os, sys, json, time, numpy as np, torch, rasterio
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import torch.nn.functional as TF
from heights import O, D, R, W, H, X0, Y1, log, gauss1
from classes import ID, ALB, C as CL
from sun import cast
dev = "cuda"; FL = [("2023", 2.2), ("2018", 1.5), ("2015", 1.1), ("2012", .9), ("2007", .5)]
HARDC = [ID[n] for n in ("gravel", "concrete", "asphaltpath", "road", "parking", "brick", "bluestone", "slab", "track", "court", "paver", "steps", "deck")]
def gs(a, s, r=R):
    """gaussian on (n, h, w); wide ones on a reduced grid"""
    k = 1
    while s/(r*k) > 6: k *= 2
    x = a[:, None]; h, w = a.shape[-2:]
    if k > 1: x = TF.avg_pool2d(x, k, ceil_mode=True, count_include_pad=False)
    g = gauss1(s, r=r*k); g = g/g.sum(); p = len(g)//2; x = TF.conv2d(TF.pad(x, (0, 0, p, p), mode="replicate"), g.view(1, 1, -1, 1)); x = TF.conv2d(TF.pad(x, (p, p, 0, 0), mode="replicate"), g.view(1, 1, 1, -1))
    return (TF.interpolate(x, size=(h, w), mode="bilinear", align_corners=False) if k > 1 else x)[:, 0]
def lum(a): return .3*a[0]+.59*a[1]+.11*a[2]
def tile(x0, y0, S, m, cal, sun, dsm, z0, cls, nd, ndl, bm):
    n = int((S+2*m)/R); i0, j0 = int((x0-m-X0)/R), int((Y1-y0-S-m)/R); ii = np.clip(np.arange(i0, i0+n), 0, W-1); jj = np.clip(np.arange(j0, j0+n), 0, H-1); s = np.s_[jj[0]:jj[-1]+1, ii[0]:ii[-1]+1]; pj, pi = jj-jj[0], ii-ii[0]; get = lambda a: np.asarray(a[(...,)+s])[..., pj, :][..., pi]
    c = torch.tensor(get(cls), device=dev); ds = torch.tensor(np.repeat(np.repeat(dsm[s[0].start//2:(s[0].stop+1)//2+1, s[1].start//2:(s[1].stop+1)//2+1], 2, 0), 2, 1)[s[0].start % 2:, s[1].start % 2:][:jj[-1]-jj[0]+1, :ii[-1]-ii[0]+1][pj][:, pi], device=dev); zz = torch.tensor(get(z0), device=dev); h = torch.tensor(get(nd), device=dev).float(); B = torch.tensor(get(bm), device=dev) | (c == ID["building"]); nlo = torch.tensor(get(ndl), device=dev).float(); G = gauss1
    groups = {}  # surfaces that share a colour level
    for k in torch.unique(c).tolist(): groups.setdefault({ID["parking"]: ID["road"], ID["steps"]: ID["concrete"], ID["slab"]: ID["concrete"]}.get(k, k), []).append(k)
    ever = (h > 2.5) & (nlo > .22); ever = TF.max_pool2d(ever.float()[None, None], 5, 1, 2)[0, 0] > 0; crown = TF.avg_pool2d((h > 3.).float()[None, None], 9, 1, 4)[0, 0] > .3; obs, wts = [], []; near_b = TF.max_pool2d(B.float()[None, None], 2*int(5/R)+1, 1, int(5/R))[0, 0] > 0
    for y, pref in FL:
        a = torch.tensor(get(np.load(f"{O}/{y}.npy", mmap_mode="r")[:3]), device=dev).float()/255; k = torch.tensor(cal[y], device=dev).float(); a = (k[:, 0, None, None]*a**k[:, 1, None, None]+k[:, 2, None, None]).clamp(.006, .95)
        sh = cast(ds, zz, sun[y][0], sun[y][1], R, reach=75., soft=.5); sh = TF.avg_pool2d(sh[None, None], 3, 1, 1)[0, 0]; edge = (TF.max_pool2d(sh[None, None], 9, 1, 4)-(-TF.max_pool2d(-sh[None, None], 9, 1, 4)))[0, 0]
        # how dark shade is in this flight, per band: same surface, both sides of shadow edges
        rat = []
        for q in range(3):
            v = []
            for g in groups.values():
                mm = sum((c == t) for t in g) > 0; mm = mm & (h < .8) & ~B; li, um = mm & (sh < .02), mm & (sh > .98)
                if li.sum() > 4000 and um.sum() > 1500: v.append((float(torch.median(a[q][um])/torch.median(a[q][li])), float(um.sum())))
            rat.append(np.average([t[0] for t in v], weights=[t[1] for t in v]) if v else (.36, .4, .47)[q])
        rat = torch.tensor(np.clip(rat, [.2, .22, .26], [.75, .78, .85]), device=dev).float(); lit = a/(1-sh[None]*(1-rat[:, None, None])); w = pref*torch.where(sh < .03, 1., .22)*(1-.85*edge.clamp(0, 1)); w = torch.where(crown, w*.55, w); w = torch.where(near_b & (edge > .3), w*.4, w); obs.append(lit); wts.append(w)
    X = torch.stack(obs); Wt = torch.stack(wts); valid = (~B & ~ever).float(); L = torch.stack([lum(x) for x in X])
    # level the flights to the newest two inside each surface
    lev = torch.ones_like(X); base = torch.zeros((3,)+c.shape, device=dev); cov = torch.zeros(c.shape, device=dev)
    for g in groups.values():
        m_ = (sum((c == t) for t in g) > 0); mm = m_.float()*valid; hard = g[0] in HARDC; s_ = 9. if hard else 16.; den = []; mean = []
        for f in range(len(FL)):
            w = mm*Wt[f]*((Wt[f]/FL[f][1]) > .3).float()+mm*Wt[f]*.03; mu = gs(torch.cat([X[f]*w, w[None]]), s_); q = mu[:3]/(mu[3:]+1e-6); r = (L[f]/(lum(q)+1e-6)).log().abs(); w = w*torch.exp(-.5*(r/.35)**2)+w*.01; mu = gs(torch.cat([X[f]*w, w[None]]), s_); mean.append(mu[:3]/(mu[3:]+1e-6)); den.append(mu[3])
        den = torch.stack(den); mean = torch.stack(mean); pw = torch.tensor([p for _, p in FL], device=dev)[:, None, None]*(den/(den+.02)); ref = (mean*pw[:, None]).sum(0)/(pw.sum(0)+1e-6)
        k = (ref[None]/(mean+1e-6)).clamp(.4, 2.5); lev = torch.where(m_[None, None], k, lev); base = torch.where(m_[None], ref, base); cov = torch.where(m_, pw.sum(0), cov)
    X = X*lev; L = torch.stack([lum(x) for x in X]); Lb = lum(base)
    # agreement with the surface's own level: a car or a wall that leans in is far off it
    off = (L/(Lb[None]+1e-6)).clamp(.02, 50).log(); Wt = Wt*(1/(1+(off.abs()/.45)**4)).clamp(min=.02); o = L.argsort(0); Ls, Ws = L.gather(0, o), Wt.gather(0, o); cw = Ws.cumsum(0); qn = torch.where(crown, .62, .5)*cw[-1]; k = (cw < qn[None]).sum(0).clamp(max=len(FL)-1); mid = Ls.gather(0, k[None])[0]
    ag = Wt*torch.exp(-.5*((L/(mid[None]+1e-6)).log()/.12)**2)+1e-5; A = (X*ag[:, None]).sum(0)/ag.sum(0)[None]; conf = ((ag.sum(0)/1.2).clamp(0, 1))*valid
    # smooth inside a surface where branches or guesswork remain, keep real texture elsewhere
    out = torch.zeros_like(A)
    for g in groups.values():
        m_ = (sum((c == t) for t in g) > 0); mm = m_.float()*conf
        if not m_.any(): continue
        fine = gs(torch.cat([A*mm, mm[None]]), .35); fv = fine[:3]/(fine[3:]+1e-5); mid_ = gs(torch.cat([A*mm, mm[None]]), 1.1); mv = mid_[:3]/(mid_[3:]+1e-5); wide = gs(torch.cat([A*mm, mm[None]]), 5.); wv = wide[:3]/(wide[3:]+1e-5); far = gs(torch.cat([A*mm, mm[None]]), 30.); fr = far[:3]/(far[3:]+1e-6); fr = torch.where(far[3:] > 1e-4, fr, torch.tensor(ALB.get(g[0], (.1, .1, .1)), device=dev).float()[:, None, None].expand_as(fr))
        t = lambda d, k: (d/k).clamp(0, 1); v = fr+(wv-fr)*t(wide[3:], .04); v = v+(mv-v)*t(mid_[3:], .15); soft = crown.float()*.85; v = v+(fv-v)*(t(fine[3:], .4)*(1-soft)); v = v+(A-v)*(conf*(1-soft)*.7)[None]; dev_ = (lum(v)/(lum(fr)+1e-6)).log(); lim = .45 if g[0] in HARDC else .55; v = v*torch.exp(dev_.clamp(-lim, lim)-dev_)[None]; out = torch.where(m_[None], v, out)
    q = int(m/R); e = q+int(S/R); return out[:, q:e, q:e], base[:, q:e, q:e], c[q:e, q:e]
def season(v, base, c):
    """spring picture -> high summer: vegetation takes its summer level and keeps the pattern"""
    out = v.clone(); amp = {ID["lawn"]: .75, ID["rough"]: .7, ID["meadow"]: .7, ID["green"]: .6, ID["woodland"]: .7, ID["bed"]: .8, ID["crop"]: .8, ID["turf"]: 1., ID["dirt"]: .8, ID["rock"]: .8}
    for k, a in amp.items():
        m = c == k
        if m.any(): t = torch.tensor(ALB[k], device=dev).float()[:, None]; g = GLOB[k][:, None]; r = (v[:, m]/g).clamp(.2, 4); l = lum(r); out[:, m] = t*(l[None]**(a-.35)*r**.35).clamp(.35, 2.6)
    return out
GLOB = {}
if __name__ == "__main__":
    q = [float(v) for v in sys.argv[1:5]] if len(sys.argv) > 4 else [-1500, -1500, 2000, 1500]; cal = json.load(open(O+"/cal.json")); sun = json.load(open(O+"/sun.json")); dsm = rasterio.open(D+"/world/dsm.tif").read(1); mm = lambda n: np.load(f"{O}/{n}.npy", mmap_mode="r"); z0, cls, nd, ndl, bm = mm("z0"), mm("cls"), mm("ndsm"), mm("ndvi_lo"), mm("bmask"); f = O+"/albedo_lin.npy"
    A = np.lib.format.open_memmap(f, mode="r+" if os.path.exists(f) else "w+", dtype=np.float16, shape=(3, H, W)); S = 250
    J = [(i, j) for j in range(12) for i in range(14) if X0+(i+1)*S > q[0] and X0+i*S < q[2] and -1500+(j+1)*S > q[1] and -1500+j*S < q[3]]
    for i, j in J:
        v, b, c = tile(X0+i*S, -1500+j*S, S, 50, cal, sun, dsm, z0, cls, nd, ndl, bm); y, x = int((3000-(j+1)*S)/R), int(i*S/R); k = int(S/R); A[:, y:y+k, x:x+k] = v.half().cpu().numpy(); torch.cuda.empty_cache()
    A.flush(); log("composite", len(J), "blocks"); gf = O+"/albedo_glob.json"
    if len(J) == 168 or not os.path.exists(gf):
        g = {}
        for k in ALB:
            m = np.asarray(cls[::8, ::8]) == k
            if m.sum() > 200: t = np.asarray(A[:, ::8, ::8]).astype(np.float32)[:, m]; t = t[:, t[1] > 0]; g[k] = np.median(t, 1).tolist() if t.shape[1] else list(ALB[k])
        json.dump(g, open(gf, "w"))
    GLOB.update({int(k): torch.tensor(v, device=dev).float().clamp(min=.01) for k, v in json.load(open(gf)).items()}); print({[n for n, i in ID.items() if i == k][0]: [round(float(t), 3) for t in v] for k, v in GLOB.items()})
    f = O+"/albedo.npy"; U = np.load(f, mmap_mode="r+")
    for i, j in J:
        y, x = int((3000-(j+1)*S)/R), int(i*S/R); k = int(S/R); v = torch.tensor(np.asarray(A[:, y:y+k, x:x+k]).astype(np.float32), device=dev); c = torch.tensor(np.asarray(cls[y:y+k, x:x+k]), device=dev); v = season(v, None, c).clamp(.004, .9); e = torch.where(v <= .0031308, 12.92*v, 1.055*v**(1/2.4)-.055); U[y:y+k, x:x+k] = (e*255).round().byte().permute(1, 2, 0).cpu().numpy()
    U.flush(); log("done")
