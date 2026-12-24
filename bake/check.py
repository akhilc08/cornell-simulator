"""Compares every kernel with an unoptimised debug build on small blocks. Must print small numbers only. See build() in fa.py for why this exists."""
import numpy as np, cupy as cp, time; from fa import *
f = Fa(); good = f.m; ref = build(HERE+"/fa.cu", "-G"); S = [sun_dir(-11.9, h) for h in (-60, 0, 45)]
g = f.camera([62, 245.5, -262], [100, 246, -300], 60, 320, 180)
x, z = np.meshgrid(np.arange(-60, 140, 4)+2., np.arange(-330, -130, 4)+2.); r = cp.asnumpy(f.refs(-60, -330, 4., 50, 50)); pos = np.concatenate([np.stack([x.ravel(), r.ravel()+h, z.ravel(), np.full(x.size, .4)], 1) for h in (.5, 3, 8)])
T = dict(camera=lambda: cp.asnumpy(f.camera([62, 245.5, -262], [100, 246, -300], 60, 320, 180))[:, :3], sky=lambda: f.sky((-60, -330, 1., 128, 128, 8), 256, 8), ground=lambda: f.ground(-60, -330, .5, 512, 512, 128), bounce=lambda: f.bounce(pos, 2, S, 1, 64, 3), bounce_snow=lambda: f.bounce(pos, 2, S, 3, 64, 3), irr=lambda: cp.asnumpy(f.irr(g, S[:1], 1, 64, 5)))
for n, fn in T.items():
    f.m = good; fn(); t = time.time(); a = np.asarray(fn(), np.float64); t = time.time()-t; f.m = ref; b = np.asarray(fn(), np.float64); d = np.abs(np.clip(a, -9, 1e4)-np.clip(b, -9, 1e4)); print(f"{n:12s} max diff {d.max():.4f}  mean diff {d.mean():.2e}  mean value {np.abs(np.clip(b, -9, 1e4)).mean():.4f}  off by > 0.01: {(d > .01).mean():.2e}  nan {np.isnan(a).sum()}  {t:.2f} s", flush=True)
