"""Pictures for a dossier: measure.jpg (overview), plan.jpg (large roof plan), aerial.jpg (three flight years), lidar.ply (local frame)."""
import os, math, numpy as np, rasterio, shapely, shapely.geometry as sg, shapely.affinity as sa
from rasterio.windows import from_bounds
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.patheffects as pe
from matplotlib.collections import PolyCollection
from PIL import Image
COMP = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]
comp = lambda az: COMP[int((az % 360) / 22.5 + 0.5) % 16]
OR = os.path.expanduser("~/data/ortho"); HALO = [pe.withStroke(linewidth=2.4, foreground="white")]
def ortho(y, bb):
    f = f"{OR}/{y}.tif"
    if not os.path.exists(f): return None
    with rasterio.open(f) as r: return np.moveaxis(r.read([1, 2, 3], window=from_bounds(*bb, transform=r.transform), boundless=True, fill_value=0), 0, 2)
def outline(ax, G, **k):
    for g in shapely.get_parts(G):
        for r in [g.exterior, *g.interiors]: ax.plot(*np.array(r.coords).T, **k)
def grid(ax, x0, x1, y0, y1, big=10, small=None):
    if small:
        for v in np.arange(math.ceil(x0 / small) * small, x1, small): ax.axvline(v, color="#000", lw=0.25, alpha=0.18, zorder=0)
        for v in np.arange(math.ceil(y0 / small) * small, y1, small): ax.axhline(v, color="#000", lw=0.25, alpha=0.18, zorder=0)
    for v in np.arange(math.ceil(x0 / big) * big, x1, big): ax.axvline(v, color="#000", lw=0.6, alpha=0.3, zorder=0)
    for v in np.arange(math.ceil(y0 / big) * big, y1, big): ax.axhline(v, color="#000", lw=0.6, alpha=0.3, zorder=0)
def plan(ax, M, X, labels=True, ms=3, fs=8):
    F, S, R, g0 = X["F"], X["S"], X["R"], X["g0"]; x0, y0, x1, y1 = F.buffer(6).bounds
    h = R[:, 2] - g0; o = np.argsort(h); vmax = np.percentile(h, 99.5) if len(h) else 10
    sc = ax.scatter(R[o, 0], R[o, 1], c=h[o], s=ms, cmap="turbo", vmin=0, vmax=vmax, lw=0, zorder=2); outline(ax, X["osmF"], color="#c33", lw=0.8, ls="--", zorder=3); outline(ax, F, color="k", lw=1.6, zorder=4)
    for _, n, q in X["others"]: outline(ax, q, color="#888", lw=0.8, zorder=1)
    for s in S:
        if s["area"] < (8 if labels else 25): continue
        outline(ax, s["_g"].simplify(0.45), color="#333", lw=0.6, zorder=3); c = s["_g"].representative_point()
        if labels: ax.text(c.x, c.y, f"{s['id']}\n+{s['z_mid']-g0:.1f}" if s["kind"] == "flat" else f"{s['id']} {s['slope']:.0f}°{s['faces']}\n{s['low']:.1f}>{s['high']:.1f}", fontsize=fs, ha="center", va="center", path_effects=HALO, zorder=6)
        if s["kind"] == "pitched":
            a = math.radians(s["azimuth"]); ax.annotate("", (c.x + 2.2 * math.sin(a), c.y + 2.2 * math.cos(a)), (c.x, c.y), arrowprops=dict(arrowstyle="->", lw=0.8, color="k"), zorder=5)
    if labels:
        for p in M["peaks"][:14]: ax.plot(p["x"], p["y"], "x", color="m", ms=5, zorder=7); ax.text(p["x"], p["y"], f" {p['above_ground']:.1f}", fontsize=fs - 1.5, color="m", path_effects=HALO, zorder=7)
        k = 0
        for e in M["edges"]:
            if e["len"] > 2.5: ax.text((e["a"][0] + e["b"][0]) / 2 + 1.9 * math.sin(math.radians(e["azimuth"])), (e["a"][1] + e["b"][1]) / 2 + 1.9 * math.cos(math.radians(e["azimuth"])), f"{e['len']:.1f}", fontsize=fs - 1.5, color="#005", ha="center", va="center", rotation=((90 - e["azimuth"]) + 90 + 90) % 180 - 90, zorder=6)
    grid(ax, x0, x1, y0, y1, 10, 5 if max(x1 - x0, y1 - y0) < 150 else None); ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect("equal"); ax.tick_params(labelsize=7); return sc
def elevation(ax, M, X, az, ms=2.2):
    """What you see standing outside the wall that faces azimuth az, looking at it. Metres above median ground."""
    F, S, g0, pts, dtm = X["F"], X["S"], X["g0"], X["pts"], X["dtm"]; a = math.radians(az); n = np.array([math.sin(a), math.cos(a)]); r = np.array([-n[1], n[0]])
    c = np.array(M["origin"][:2]); f = lambda xy: ((np.asarray(xy) - c) @ r, (np.asarray(xy) - c) @ n)
    V = np.concatenate([np.array(g.exterior.coords) for g in shapely.get_parts(F)]); u, d = f(V); u0, u1 = u.min() - 5, u.max() + 5
    m = shapely.contains_xy(F.buffer(0.9), pts[:, 0], pts[:, 1]) & (pts[:, 2] > g0 - 12); P = pts[m]; pu, pd = f(P[:, :2]); o = np.argsort(pd)
    polys = []
    for s in S:
        if s["area"] < 3: continue
        q = np.array(s["_g"].simplify(0.45).exterior.coords) if s["_g"].geom_type == "Polygon" else np.array(max(s["_g"].geoms, key=lambda t: t.area).simplify(0.45).exterior.coords); w = s["plane"]; z = (w[3] - w[0] * q[:, 0] - w[1] * q[:, 1]) / w[2]; qu, qd = f(q); polys.append((qd.mean(), np.c_[qu, z - g0]))
    polys.sort(key=lambda t: t[0])
    for _, q in polys: ax.add_patch(plt.Polygon(q, closed=True, fc="#cfd6dd", ec="#5a6570", lw=0.7, alpha=0.45, zorder=1))
    rng = max(d.max() - d.min(), 1); ax.scatter(pu[o], P[o, 2] - g0, c=(pd[o] - d.min()) / rng, cmap="viridis", s=ms, lw=0, zorder=2, vmin=-0.1, vmax=1.05)
    # ground line just outside this side
    t = np.linspace(u.min(), u.max(), 160); front = []
    for v in t:
        L = sg.LineString([c + v * r + (d.min() - 1) * n, c + v * r + (d.max() + 1) * n]).intersection(F); front.append(np.nan if L.is_empty else max(f(np.array(q.coords))[1].max() for q in shapely.get_parts(L) if q.geom_type == "LineString") if any(q.geom_type == "LineString" for q in shapely.get_parts(L)) else np.nan)
    front = np.array(front); XY = c + t[:, None] * r + (front[:, None] + 1.5) * n; gz = np.where(np.isnan(front), np.nan, dtm(np.nan_to_num(XY[:, 0]), np.nan_to_num(XY[:, 1]))) - g0; ax.plot(t, gz, color="#8a5a2b", lw=2, zorder=3)
    top = (M["top_above_ground"] or 10) + 2; lo = min(np.nanmin(gz) if np.isfinite(gz).any() else 0, 0) - 1; grid(ax, u0, u1, lo, top, 5, 1); ax.set_xlim(u0, u1); ax.set_ylim(lo, top); ax.set_aspect("equal"); ax.tick_params(labelsize=7)
    ax.set_title(f"side facing {comp(az)} ({az % 360:.0f}°)", fontsize=9, loc="left", pad=2)
def sides(M): th = M["rotation"]; return sorted([(90 - th + k * 90) % 360 for k in range(4)], key=lambda a: (round(a / 90) % 4))
def draw(M, X, out):
    F = X["F"]; bb = F.buffer(9).bounds; w, h = bb[2] - bb[0], bb[3] - bb[1]
    # overview
    fig = plt.figure(figsize=(16, 21), dpi=100); G = fig.add_gridspec(4, 2, height_ratios=[8.4, 4.2, 4.2, 0.01], hspace=0.12, wspace=0.08, left=0.035, right=0.985, top=0.942, bottom=0.02)
    fig.text(0.035, 0.975, f"{M['name']}   {M['slug']}", fontsize=17, weight="bold"); fig.text(0.035, 0.961, f"origin {M['origin']}  rotation {M['rotation']}°  {M['size'][0]} x {M['size'][1]} m  area {M['area']} m²  ground {M['ground']['min']}..{M['ground']['max']}  top +{M['top_above_ground']} m  OSM shift {M['osm_shift']}  lidar 2020", fontsize=10)
    ax = fig.add_subplot(G[0, 0]); sc = plan(ax, M, X, ms=max(1.2, min(9, 2600 / max(w, h) ** 1.35)), fs=7.5); ax.set_title("roof points, metres above median ground; wall lengths blue; peaks magenta; dashed red OSM", fontsize=9, loc="left", pad=2); fig.colorbar(sc, ax=ax, fraction=0.03, pad=0.01).ax.tick_params(labelsize=7)
    ax = fig.add_subplot(G[0, 1]); im = ortho(2023, bb); im = im if im is not None else np.zeros((8, 8, 3), "uint8"); ax.imshow(im, extent=(bb[0], bb[2], bb[1], bb[3]), interpolation="lanczos"); outline(ax, F, color="#ffd400", lw=1); ax.set_title("aerial, spring 2023, north up", fontsize=9, loc="left", pad=2); ax.tick_params(labelsize=7); grid(ax, *[bb[i] for i in (0, 2, 1, 3)])
    for k, az in enumerate(sides(M)): elevation(fig.add_subplot(G[1 + k // 2, k % 2]), M, X, az)
    fig.savefig(out + "/measure.jpg", pil_kwargs=dict(quality=86)); plt.close(fig)
    # large plan
    s = 15 / max(w, h); fig, ax = plt.subplots(figsize=(max(6, w * s) + 1, max(6, h * s) + 0.6), dpi=100); plan(ax, M, X, ms=max(2, min(16, 5200 / max(w, h) ** 1.35)), fs=9); fig.tight_layout(); fig.savefig(out + "/plan.jpg", pil_kwargs=dict(quality=86)); plt.close(fig)
    # flight years side by side: they lean different ways, so each shows different walls
    ims = []
    for y in (2007, 2012, 2018, 2023):
        a = ortho(y, bb)
        if a is not None and a.size: im = Image.fromarray(a[..., :3]); ims.append(im.resize((int(780 * min(1, w / h)), int(780 * min(1, w / h) * h / w)), Image.LANCZOS))
    if ims:
        W, H = ims[0].size; C = Image.new("RGB", (W * 2 + 6, H * ((len(ims) + 1) // 2) + 6), "white")
        for i, im in enumerate(ims): C.paste(im, ((i % 2) * (W + 6), (i // 2) * (H + 6)))
        C.save(out + "/aerial.jpg", quality=88)
    # points for Blender, local to the origin
    P = X["pts"]; m = shapely.contains_xy(F.buffer(4), P[:, 0], P[:, 1]); q = (P[m, :3] - M["origin"]).astype("<f4"); c = (plt.get_cmap("turbo")(np.clip(q[:, 2] / max(M["top_above_ground"] or 10, 1), 0, 1))[:, :3] * 255).astype("u1")
    v = np.empty(len(q), dtype=[("x", "<f4"), ("y", "<f4"), ("z", "<f4"), ("red", "u1"), ("green", "u1"), ("blue", "u1")])
    for i, k in enumerate("xyz"): v[k] = q[:, i]
    for i, k in enumerate(("red", "green", "blue")): v[k] = c[:, i]
    with open(out + "/lidar.ply", "wb") as o: o.write(("ply\nformat binary_little_endian 1.0\nelement vertex %d\nproperty float x\nproperty float y\nproperty float z\nproperty uchar red\nproperty uchar green\nproperty uchar blue\nend_header\n" % len(v)).encode()); o.write(v.tobytes())
