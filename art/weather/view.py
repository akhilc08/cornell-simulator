"""Pictures of the raw channels and of what the simulation found, before any shader. Local metres (x east, y north, z up). Used by bake.py --look."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bake, sim
from sim import wp, DEV


def cast(b, S, at, w, h):
    q = [float(v) for v in at.split(',')]; p, t = np.array(q[:3]), np.array(q[3:6]); f = np.radians(q[6] if len(q) > 6 else 50); z = (t - p) / np.linalg.norm(t - p); x = np.cross(z, [0, 0, 1.]); x /= np.linalg.norm(x); y = np.cross(x, z); X, Y = np.meshgrid((np.arange(w) + .5) / w * 2 - 1, 1 - (np.arange(h) + .5) / h * 2); k = np.tan(f / 2); d = z + X[..., None] * k * w / h * x + Y[..., None] * k * y; d /= np.linalg.norm(d, axis=2, keepdims=True); n = w * h
    F, U, T = wp.zeros(n, dtype=int, device=DEV), wp.zeros(n, dtype=wp.vec2, device=DEV), wp.zeros(n, dtype=float, device=DEV); wp.launch(sim.bary_test, n, [S, bake.v3(np.tile(p, (n, 1))), bake.v3(d.reshape(-1, 3)), F, U, T], device=DEV); return F.numpy().reshape(h, w), U.numpy().reshape(h, w, 2), T.numpy().reshape(h, w), d


def sheet(b, ats, show, out, size=(800, 520)):
    """One row per camera, one column per channel. show: ao dark b a, or any field of the simulation, `flow:.3` for x / (x + .3)."""
    from PIL import Image, ImageDraw
    w, h = size; uv, W, H = b.a.uv, b.a.W, b.a.H; V = dict(b.D, **dict(zip(('ao', 'dark', 'b', 'a'), b.look().T))); J = Image.new('RGB', (w * len(show), h * len(ats))); fn = b.a.fn
    for r, at in enumerate(ats):
        F, U, T, d = cast(b, b.S, at, w, h); hit = (F >= 0) & (F < b.nop); f = F[hit]; u = U[hit]; q = uv[f, 0] * u[:, :1] + uv[f, 1] * u[:, 1:] + uv[f, 2] * (1 - u.sum(1, keepdims=True)); i = np.clip(q[:, 1].astype(int), 0, H - 1) * W + np.clip(q[:, 0].astype(int), 0, W - 1); k = b.slot[np.maximum(b.src[i], 0)]; lit = .6 + .4 * np.clip(fn[f] @ np.array([.45, -.7, .55]), 0, 1)
        for c, s in enumerate(show):
            im = np.zeros((h, w, 3)); im[F >= b.nbl] = (.25, .3, .2); im[F < 0] = (.6, .7, .85); im[(F >= b.nop) & (F < b.nbl)] = (.1, .12, .16); name, _, g = s.partition(':'); x = V[name][k] * (k >= 0); x = x / (x + float(g)) if g else np.clip(x, 0, 1); t = lit[:, None]
            if name == 'ao': col = np.stack([x] * 3, 1) * t
            elif name == 'b': m, g_ = np.clip((.34 - x) / .34, 0, 1), np.clip((x - .36) / .64, 0, 1); col = (np.array([.85, .85, .85]) * (1 - m - g_)[:, None] + np.array([.7, .25, .05]) * m[:, None] + np.array([.1, .55, .1]) * g_[:, None]) * t
            elif name == 'a': m, g_ = np.clip((.5 - x) * 2, 0, 1), np.clip((x - .5) * 2, 0, 1); col = (np.array([.5, .5, .5]) * (1 - m - g_)[:, None] + np.array([.75, .45, .15]) * m[:, None] + np.array([.75, .9, 1.]) * g_[:, None]) * t
            else: col = np.stack([1 - .85 * x, 1 - .87 * x, 1 - .9 * x], 1) * t
            im[hit] = col; P = Image.fromarray((np.clip(im, 0, 1) ** .8 * 255).astype('u1')); ImageDraw.Draw(P).text((8, 6), s, fill='yellow'); J.paste(P, (w * c, h * r))
    J.save(out, quality=88)
