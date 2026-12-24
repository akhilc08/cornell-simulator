"""Loads the traced world onto the GPU and runs the kernels in fa.cu. Shared by bake.py, proof.py and anything else that needs true light."""
import os, subprocess, numpy as np, cupy as cp
WD = os.path.expanduser("~/scratch/light/world/"); HERE = os.path.dirname(os.path.abspath(__file__)); L = lambda n: np.load(WD+n+".npy", mmap_mode="r")
CELL = np.dtype([("T", "f4"), ("B", "f4"), ("A", "f2"), ("gx", "f2"), ("gz", "f2"), ("ct", "f2")])
WORLD = np.dtype([(k, "u8") for k in ("c", "top", "crown", "alb", "ever", "bid", "wall", "roof")]+[(k, "f4") for k in ("x0", "z0", "gmax")]+[(k, "i4") for k in ("W", "H", "W1", "H1", "NL", "BW", "WA", "HA")], align=True)
# Heights of the layers above the reference ground, and the inverse used at run time: w = log(1 + (h - h0) / a) / log(r)
SKY_H = dict(h0=.35, a=.85/.3, r=1.3, n=12); BNC_H = dict(h0=.5, a=2., r=1.5, n=8); heights = lambda q: q["h0"]+q["a"]*(q["r"]**np.arange(q["n"])-1)
# Nested boxes in scene axes: x0, z0, cell, nx, nz, layers. Tiles are 768 x 896 (sky, the last one a quarter of that) and 192 x 224 (bounce), see pack.py.
SKY = [(-352, -544, 1., 768, 896, 8), (-480, -1024, 2., 768, 896, 12), (-1500, -1500, 9.2, 384, 328, 12)]
BNC = [(-352, -544, 4., 192, 224, 6), (-480, -1024, 8., 192, 224, 7), (-1500, -1500, 18.4, 192, 164, 5)]
GND = (-480, -1024, .5, 3072, 3584)
# Bounce light is baked along the real day of each season (core/time.ts): world state, sun declination, hour angles in degrees, 15 = one hour, afternoon positive.
_h = lambda m, n: [round(float(v), 2) for v in np.linspace(-m, m, n)]
SETS = dict(spring=(0, 14.9, _h(101, 14)), summer=(0, 23.3, _h(110, 15)), autumn=(1, -11.9, _h(77, 11)), bare=(2, -20.1, _h(68.5, 10)), snow=(3, -20.1, _h(68.5, 10)))
R2 = lambda n, k=2: np.stack([(.5+np.arange(n)*v) % 1 for v in ((.7548776662466927, .5698402909980532) if k == 2 else (.8191725133961645, .6710436067037893, .5497004779019703))], 1)
def hemi(n, cos=False): q = R2(n); y = np.sqrt(1-q[:, 0]) if cos else 1-q[:, 0]; r = np.sqrt(1-y*y); a = 2*np.pi*q[:, 1]; return np.stack([r*np.cos(a), y, r*np.sin(a)], 1).astype(np.float32)
def build(cu=HERE+"/fa.cu", *flags):
    """CUDA 13.5 turns this file into code that corrupts registers: results a little off, sometimes a hang or an illegal address (22 Dec 2026). Leaving out the front-end
    optimiser cures it at no cost in speed. check.py compares every kernel with an unoptimised build; run it after changing fa.cu or the compiler."""
    flags = flags or ("-Xcicc", "-O0"); out = os.path.expanduser("~/scratch/light/%s%s.cubin" % (os.path.basename(cu), "".join(flags).replace("-", "_")))
    if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(cu):
        r = subprocess.run(["/usr/local/cuda/bin/nvcc", "-std=c++17", "-w", "-arch=sm_89", "-cubin", "-x", "cu", cu, *flags, "-o", out+".tmp%d" % os.getpid()], capture_output=True, text=True)
        if r.returncode: raise SystemExit(r.stderr)
        os.replace(out+".tmp%d" % os.getpid(), out)
    return cp.RawModule(path=out)
class Fa:
    def __init__(s, tag=""):
        src = ["T", "B", "A", "bid", "crown"]; n_ = lambda n: n+(tag if os.path.exists(WD+n+tag+".npy") else ""); cache = WD+"gpu"+tag; fresh = os.path.exists(cache+"_c.npy") and os.path.exists(cache+"_top.npy") and all(os.path.getmtime(cache+"_top.npy") >= os.path.getmtime(WD+n_(n)+".npy") for n in src)
        cr = L(n_("crown")); NL, H1, W1, _ = cr.shape
        if not fresh:      # columns and the block maximum that lets rays skip empty air; kept on disk because it takes a while
            T, B, A = [np.asarray(L(n_(n))) for n in ("T", "B", "A")]; cr = np.asarray(cr); H, W = T.shape; gz, gx = np.gradient(T, .5)
            c = np.zeros((H, W), CELL); c["T"], c["B"], c["gx"], c["gz"] = T, B, gx, gz; c["A"] = np.clip(A-T, -60, 6e4); any_ = cr[..., 0] > 0; ct = (NL-np.argmax(any_[::-1], 0))*any_.any(0); c["ct"] = np.repeat(np.repeat(ct, 2, 0), 2, 1)[:H, :W]
            t = np.maximum(np.maximum(T+.5*(np.abs(gx)+np.abs(gz)), B), T+c["ct"]); BH, BW = -(-H//16), -(-W//16); q = np.full((BH*16, BW*16), -1e4, np.float32); q[:H, :W] = t; top = q.reshape(BH, 16, BW, 16).max((1, 3))+.01
            np.save(cache+"_c.npy", c.view("f4").reshape(H, W, 4)); np.save(cache+"_top.npy", top.astype(np.float32))
        c, top = np.load(cache+"_c.npy", mmap_mode="r"), np.load(cache+"_top.npy"); H, W = c.shape[:2]; BH, BW = top.shape
        s.a = dict(c=cp.asarray(c), top=cp.asarray(top), crown=cp.asarray(cr), alb=cp.asarray(L("alb")), ever=cp.asarray((np.asarray(L("ever"))*255).astype(np.uint8)), bid=cp.asarray(np.asarray(L(n_("bid"))).astype(np.int32)), wall=cp.asarray(L(n_("wall"))), roof=cp.asarray(L(n_("roof"))))
        w = np.zeros((), WORLD); [w.__setitem__(k, v.data.ptr) for k, v in s.a.items()]; w["x0"], w["z0"], w["gmax"] = -1500, -1500, top.max(); w["W"], w["H"], w["W1"], w["H1"], w["NL"], w["BW"] = W, H, W1, H1, NL, BW; w["HA"], w["WA"] = s.a["alb"].shape[1:3]; s.w = w
        s.m = build(); s.ref_ = cp.asarray(L("ref"))
    def run(s, name, n, *a, bs=128): s.m.get_function(name)((-(-n//bs),), (bs,), (s.w,)+a)
    def refs(s, x0, z0, cs, nx, nz):      # reference ground at cell centres, the same bilinear read the shader does
        x = (x0+(cp.arange(nx)+.5)*cs+1500)/2-.5; z = (z0+(cp.arange(nz)+.5)*cs+1500)/2-.5; r = s.ref_; H, W = r.shape; x = cp.clip(x, 0, W-1.001); z = cp.clip(z, 0, H-1.001); i, j = x.astype(int), z.astype(int); u, v = (x-i)[None], (z-j)[:, None]
        g = lambda a, b: r[cp.minimum(j+a, H-1)[:, None], cp.minimum(i+b, W-1)[None]]; return ((g(0, 0)*(1-u)+g(0, 1)*u)*(1-v)+(g(1, 0)*(1-u)+g(1, 1)*u)*v).astype(cp.float32)
    def sky(s, box, nd=512, nj=8, chunk=1 << 20):
        x0, z0, cs, nx, nz, nl = box; ref = s.refs(x0, z0, cs, nx, nz); lay = cp.asarray(heights(SKY_H), cp.float32); d = hemi(nd); d = cp.asarray(d[np.argsort(np.arange(nd) % nj, kind="stable")]); jit = cp.asarray(R2(nj, 3)-.5, cp.float32); N = nx*nz*nl; out = np.empty((N, 12), np.float16)
        for q in range(0, N, chunk): n = min(chunk, N-q); o = cp.empty((n, 12), cp.float32); s.run("sky", n, ref, lay, *map(np.float32, (x0, z0, cs)), *map(np.int32, (nx, nz, nl, q)), d, np.int32(nd), jit, np.int32(nj), cp.zeros(1, cp.float32), o); out[q:q+n] = cp.asnumpy(o)
        return out.reshape(nl, nz, nx, 12)
    def ground(s, x0, z0, cs, nx, nz, nd=256, chunk=1 << 21):
        d = cp.asarray(hemi(nd, True)); N = nx*nz; out = np.empty((N, 3), np.float16)
        for q in range(0, N, chunk): n = min(chunk, N-q); o = cp.empty((n, 3), cp.float32); s.run("ground", n, *map(np.float32, (x0, z0, cs)), *map(np.int32, (nx, n, q)), d, np.int32(nd), o); out[q:q+n] = cp.asnumpy(o)
        return out.reshape(nz, nx, 3)
    def bounce(s, pos, half, sun, state, paths=256, bounces=3, seed=1, chunk=30000):
        sun = np.asarray(sun, np.float32).reshape(-1, 3); ns = len(sun); out = np.empty((len(pos), ns+1, 6, 3), np.float16); sg = cp.asarray(sun if ns else np.zeros((1, 3), np.float32))
        for q in range(0, len(pos), chunk): p = cp.asarray(pos[q:q+chunk], cp.float32); n = len(p); o = cp.empty((n, ns+1, 6, 3), cp.float32); s.run("bounce", n, p, np.int32(n), np.float32(half), sg, np.int32(ns), np.int32(state), np.int32(paths), np.int32(bounces), np.uint32(seed+q), o, bs=64); out[q:q+n] = cp.asnumpy(o)
        return out
    def camera(s, eye, look, fov, W, H, leaf=True):
        e, l = np.array(eye, float), np.array(look, float); f = l-e; f /= np.linalg.norm(f); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f); t = np.tan(np.radians(fov)/2); o = cp.empty((H*W, 8), cp.float32)
        s.run("camera", W*H, cp.asarray(np.concatenate([e, f, r*t*W/H, u*t]), cp.float32), np.int32(W), np.int32(H), np.int32(0 if leaf else 1), o); return o
    def irr(s, pn, sun, state, paths=256, bounces=4, seed=5, rounds=1):
        sg = cp.asarray(np.asarray(sun, np.float32).reshape(-1, 3)); ns = len(sg); n = len(pn); acc = 0
        for r in range(rounds): o = cp.empty((n, ns+4, 3), cp.float32); s.run("irr", n, pn, np.int32(n), sg, np.int32(ns), np.int32(state), np.int32(paths), np.int32(bounces), np.uint32(seed+r*101), o, bs=64); acc = acc+o
        return acc/rounds
def sun_dir(dec, ha, lat=42.4476):        # degrees; hour angle positive in the afternoon. Scene axes.
    d, h, p = np.radians([dec, ha, lat]); return np.array([-np.cos(d)*np.sin(h), np.sin(p)*np.sin(d)+np.cos(p)*np.cos(d)*np.cos(h), -(np.cos(p)*np.sin(d)-np.sin(p)*np.cos(d)*np.cos(h))])
