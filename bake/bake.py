"""Bakes the light of the whole core from the traced world. Run on the forge, in ~/opt/light/venv:
    python bake.py sky ground bounce [--fast] [--out DIR]     then: python pack.py
Everything raw lands in ~/scratch/light/bake/*.npy, pack.py turns it into gen/light/*.

Two kinds of light are kept apart:
  sky     how much of the sky each place sees, on the five faces +x -x +y +z -z of a small cube, once with leaves and once bare
  bounce  irradiance on all six faces from everything that is not the sky itself, per unit of sunlight, for hour angles along the day of each season,
          and once per season for the light of a uniform sky that bounces off things
Cells inside solids get, for every face, the value of the first free cell in the direction that this face looks. Only surfaces on that side of the solid
ever read it, so nothing leaks through a wall."""
import os, sys, time, json, numpy as np, cupy as cp
from cupyx.scipy import ndimage as cnd
from fa import *
OUT = os.path.expanduser("~/scratch/light/bake/"); os.makedirs(OUT, exist_ok=True)
FACE = dict(px=(0, 0, 1), nx=(0, 0, -1), py=(1, 0, 0), ny=(-1, 0, 0), pz=(0, 1, 0), nz=(0, -1, 0))   # step in (layer, z, x)


def fill(v, ok, step, far=24):
    """v [layer][z][x][...] with free cells ok. Walks from each blocked cell along the direction its face looks until it meets a free cell.
    Cells that find none within `far` steps take the nearest free cell in the same layer, then above."""
    v = cp.asarray(v, cp.float32).copy(); ok = cp.asarray(ok).copy(); ax = [i for i in range(3) if step[i]][0]; sg = step[ax]
    def shift(a):                                      # a[i] <- a[i + step]
        b = cp.zeros_like(a); s = [slice(None)]*a.ndim; d = [slice(None)]*a.ndim
        if sg > 0: s[ax], d[ax] = slice(1, None), slice(None, -1)
        else: s[ax], d[ax] = slice(None, -1), slice(1, None)
        b[tuple(d)] = a[tuple(s)]; return b
    for _ in range(far):
        o2 = shift(ok); take = ~ok & o2
        if not bool(take.any()): break
        v2 = shift(v); v = cp.where(take.reshape(take.shape+(1,)*(v.ndim-3)), v2, v); ok = ok | take
    rest = ~ok
    if bool(rest.any()):
        for l in range(v.shape[0]):
            if bool(rest[l].any()) and bool(ok[l].any()):
                i = cnd.distance_transform_edt(~ok[l], return_distances=False, return_indices=True); v[l] = v[l][i[0], i[1]]; ok[l] = True
    return v


def blur(v, k=(1, 2, 1), axes=(1, 2)):
    """Small binomial blur over z and x (and layers if asked), edges repeated. Applied after filling, so walls do not mix their two sides."""
    k = cp.asarray(k, cp.float32); k = k/k.sum(); r = len(k)//2
    for a in axes:
        n = v.shape[a]; idx = cp.arange(n); v = sum(k[i+r]*cp.take(v, cp.clip(idx+i, 0, n-1), a) for i in range(-r, r+1))
    return v


def do_sky(f, nd):
    for n, box in enumerate(SKY):
        t = time.time(); o = f.sky(box, nd, 16 if nd >= 1024 else 8); ok = o[..., 11] > 0.02
        out = np.empty(o.shape[:3]+(10,), np.float16)
        for k, face in enumerate(("px", "nx", "py", "pz", "nz")): out[..., [k, k+5]] = cp.asnumpy(fill(o[..., [k, k+5]].astype(np.float32), ok, FACE[face]))
        np.save(OUT+f"sky{n}.npy", out); np.save(OUT+f"sky{n}_ok.npy", ok)
        print(f"sky level {n}: {o.shape[:3]} free {ok.mean():.3f}  {time.time()-t:.1f} s", "mean up leaf by layer", out[..., 2].astype(np.float32).mean((1, 2)).round(2).tolist(), flush=True)


def do_ground(f, nd):
    t = time.time(); x0, z0, cs, nx, nz = GND; g = f.ground(x0, z0, cs, nx, nz, nd).astype(np.float32); bad = g[..., 0] < 0
    i = cp.asnumpy(cnd.distance_transform_edt(cp.asarray(bad), return_distances=False, return_indices=True)); g = g[i[0], i[1]]
    np.save(OUT+"ground.npy", g.astype(np.float16)); np.save(OUT+"ground_bad.npy", bad)
    print(f"ground {g.shape} blocked {bad.mean():.3f}  {time.time()-t:.1f} s  mean leaf/bare/solid", g.mean((0, 1)).round(3).tolist(), flush=True)


def cells(f, box):
    x0, z0, cs, nx, nz, nl = box; r = cp.asnumpy(f.refs(x0, z0, cs, nx, nz)); h = heights(dict(BNC_H, n=nl)); x, z = np.meshgrid(x0+(np.arange(nx)+.5)*cs, z0+(np.arange(nz)+.5)*cs)
    gap = np.diff(np.append(h, h[-1]*1.5)); return np.stack([np.stack([x, r+h[l], z, np.full_like(x, min(gap[l]*.35, cs*.5))], -1) for l in range(nl)]).reshape(-1, 4).astype(np.float32)


def do_bounce(f, paths):
    for s, (state, dec, hours) in SETS.items():
        sun = np.stack([sun_dir(dec, h) for h in hours]) if hours else np.zeros((0, 3), np.float32)
        for n, box in enumerate(BNC):
            t = time.time(); x0, z0, cs, nx, nz, nl = box; pos = cells(f, box); P = paths if n < 2 else paths//2; rounds = max(1, P//256); acc = None
            for r in range(rounds):
                q = f.bounce(pos, cs*.5, sun, state, min(P, 256), 3, seed=11+r*977, chunk=50000)
                bad = q[:, 0, 0, 0] < 0; q = np.where(bad[:, None, None, None], 0, q).astype(np.float32)
                acc = (q, ~bad*1.) if acc is None else (acc[0]+q, acc[1]+~bad)
            ok = (acc[1] > rounds*.3).reshape(nl, nz, nx); q = (acc[0]/np.maximum(acc[1], 1)[:, None, None, None]).reshape(nl, nz, nx, len(sun)+1, 6, 3)
            out = np.empty_like(q, np.float16)
            for a, face in enumerate(("px", "nx", "py", "ny", "pz", "nz")):
                for k in range(len(sun)+1): out[..., k, a, :] = cp.asnumpy(blur(fill(q[..., k, a, :], ok, FACE[face], 8)))
            np.save(OUT+f"bounce_{s}_{n}.npy", out); print(f"bounce {s} level {n}: {q.shape[:3]} x {len(sun)} suns, free {ok.mean():.3f}, {time.time()-t:.1f} s, mean down face at noon {out[..., len(sun)//2, 3, :].astype(np.float32).mean((0, 1, 2)).round(3).tolist()}", flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]; fast = "--fast" in a; t = time.time(); f = Fa(); print(f"world on the GPU in {time.time()-t:.1f} s", flush=True)
    only = [q for q in a if q in SETS]
    if only: SETS = {k: SETS[k] for k in only}
    if "sky" in a: do_sky(f, 512 if fast else 4096)
    if "ground" in a: do_ground(f, 256 if fast else 1024)
    if "bounce" in a: do_bounce(f, 256 if fast else 1024)
