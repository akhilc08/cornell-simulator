"""Model against lidar: height under every point, footprint, eaves and ridge. Returns numbers and draws the difference."""
import glob, json, math, os
import numpy as np
import shapely
from .core import *

CACHE = os.path.expanduser('~/scratch/hero/_lidar')


def points(slug, origin, half=75):
    f = f'{CACHE}/{slug}_{origin[0]:.0f}_{origin[1]:.0f}.npy'
    if os.path.exists(f): return np.load(f)
    import laspy
    out = []
    for t in glob.glob(os.path.expanduser('~/data/lidar/t_*.laz')):
        h = laspy.open(t).header
        if h.maxs[0] < origin[0] - half or h.mins[0] > origin[0] + half or h.maxs[1] < origin[1] - half or h.mins[1] > origin[1] + half: continue
        p = laspy.read(t); x, y, z = np.asarray(p.x), np.asarray(p.y), np.asarray(p.z); c = np.asarray(p.classification); k = (abs(x - origin[0]) < half) & (abs(y - origin[1]) < half) & (c != 7) & (c != 18); out.append(np.stack([x[k], y[k], z[k], c[k]], 1))
    P = np.concatenate(out); os.makedirs(CACHE, exist_ok=True); np.save(f + f'.{os.getpid()}.npy', P); os.replace(f + f'.{os.getpid()}.npy', f); return P


def compare(b, B, png):
    import trimesh
    from trimesh.ray.ray_pyembree import RayMeshIntersector
    from .export import ground_z
    V = np.concatenate([B['P'], B['gP']]); F = np.concatenate([B['I'], B['gI'] + len(B['P'])]); E = RayMeshIntersector(trimesh.Trimesh(V, F, process=False)); o = b.origin
    L = points(b.slug, o); L = L[(L[:, 0] > V[:, 0].min() + o[0] - 4) & (L[:, 0] < V[:, 0].max() + o[0] + 4) & (L[:, 1] > V[:, 1].min() + o[1] - 4) & (L[:, 1] < V[:, 1].max() + o[1] + 4)]
    def top(XY):
        O = np.c_[XY, np.full(len(XY), 200.)]; D = np.tile([0, 0, -1.], (len(XY), 1)); loc, ray, _ = E.intersects_location(O, D, multiple_hits=False); z = np.full(len(XY), np.nan); z[ray] = loc[:, 2]; return z
    XY = L[:, :2] - o[:2]; zl = L[:, 2] - o[2]; zm = top(XY); gz = ground_z(b, b.local(L[:, :2])); up = zl > gz + 2.2; c_ = np.floor(XY / .6).astype(int); _, iv = np.unique(c_, axis=0, return_inverse=True); iv = iv.ravel(); mx = np.full(iv.max() + 1, -99.); np.maximum.at(mx, iv, zl); up &= zl > mx[iv] - .7   # only the upper surface: returns from walls say nothing about roofs
    on = ~np.isnan(zm) & (zm > gz + 2.2)
    d = (zl - zm)[on & up]; nw = d[abs(d) < 3]; low = on & up & (zl < zm - 1.0); foot = [shapely.Polygon(r) for r in b.measure.get('footprint', [])[:1]]; r = .25
    X, Y = np.meshgrid(np.arange(V[:, 0].min() - 3, V[:, 0].max() + 3, r), np.arange(V[:, 1].min() - 3, V[:, 1].max() + 3, r)); G = np.stack([X.ravel(), Y.ravel()], 1); sil = top(G); gg = ground_z(b, b.local(G + o[:2])); S = (~np.isnan(sil) & (sil > gg + 2.2)); out = {}
    if foot: R = shapely.contains_xy(foot[0], G[:, 0] + o[0], G[:, 1] + o[1]); out['iou'] = round(float((S & R).sum() / max(1, (S | R).sum())), 3)
    out.update(median=round(float(np.median(nw)), 2), abs_median=round(float(np.median(abs(nw))), 2), within_30cm=round(float((abs(d) < .3).mean()), 3), within_1m=round(float((abs(d) < 1).mean()), 3), top_model=round(float(np.nanmax(sil)), 2), top_lidar=round(float(zl[on & up].max()), 2) if (on & up).any() else None, lidar_through_model=round(float(low.sum() / max(1, (on & up).sum())), 3))
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(15, 7.2), dpi=100); q = b.local(L[:, :2]); g = b.local(G + o[:2]).reshape(X.shape + (2,)); ax[0].pcolormesh(g[..., 0], g[..., 1], np.where(S, sil, np.nan).reshape(X.shape), cmap='bone', shading='auto'); s = ax[0].scatter(q[on & up, 0], q[on & up, 1], c=(zl - zm)[on & up], cmap='RdBu_r', vmin=-1, vmax=1, s=3); miss = up & ~on
    near = shapely.distance(foot[0], shapely.points(L[:, :2])) < 1.5 if foot else np.ones(len(L), bool); ax[0].scatter(q[miss & near, 0], q[miss & near, 1], c='lime', s=3); plt.colorbar(s, ax=ax[0], label='lidar minus model, m'); ax[0].set_title('red: lidar higher, blue: lower, green: nothing modelled there. Local metres', fontsize=9)
    if foot: f = b.local(arr(foot[0].exterior.coords)); ax[0].plot(f[:, 0], f[:, 1], 'y-', lw=.8)
    ax[0].set_aspect('equal'); ax[0].grid(alpha=.3); k = on | (up & near); ax[1].scatter(q[k, 0], zl[k], s=2, c='tab:red', label='lidar', alpha=.6); ok = S; w = b.local(G[ok] + o[:2]); ax[1].scatter(w[::3, 0], sil[ok][::3], s=1, c='k', alpha=.12, label='model'); ax[1].set_title('seen from the south: height over local x', fontsize=9); ax[1].grid(alpha=.3); ax[1].set_aspect('equal'); ax[1].legend(loc='upper right', fontsize=8); fig.tight_layout(); fig.savefig(png); plt.close(fig)
    ev = []
    for e in b.measure.get('edges', []):
        if e.get('eave_above_ground') is None or e['len'] < 4: continue
        a, c = arr(e['a']), arr(e['b']); m = (a + c) / 2; n = unit(arr([c[1] - a[1], a[0] - c[0]])); z = top(np.stack([m - n * k - o[:2] for k in (.8, -.8)])); z = z[~np.isnan(z)]
        if len(z): ev.append((e['faces'], round(float(e['eave'] - o[2]), 1), round(float(min(z, key=lambda v: abs(v - (e['eave'] - o[2])))), 1)))
    out['eaves'] = [v for v in ev if abs(v[1] - v[2]) > .5]; return out
