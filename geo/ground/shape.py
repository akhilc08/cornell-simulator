"""Second half of the height model.  $GP geo/ground/shape.py    z0.npy (heights.py) -> z_true.npy, z.npy (as drawn), gx/gy.npy (slopes for normals), terrain.tif, water_level.tif
1 bridges that are modelled (gen/bridges) leave the gorge open: its profile is carried across under the deck. All other bridges become ground at deck level.
2 (kerb.py afterwards) roads and the land beside them are smoothed apart, so that the kerb is a step and not a ramp
3 lakes and ponds get a bed; the gorge job's sink.tif lowers the ground under its rock and creeks
4 the drawn ground dips inside buildings"""
import os, sys, json, numpy as np, torch, rasterio
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from heights import sep, gauss1, membrane, planefit, solve, bin_mean, O, D, R, W, H, X0, Y1, log
from osm import *; import torch.nn.functional as TF
from rasterio.features import rasterize
from rasterio.transform import from_origin
from scipy import ndimage as ndi
G = D+"/world/ground"; dev = "cuda"
def save(n, a, r, dt, nodata=None, **k):
    with rasterio.open(f"{G}/{n}.tif", "w", driver="GTiff", width=a.shape[1], height=a.shape[0], count=1, dtype=dt, crs=PROJ, transform=from_origin(X0, Y1, r, r), compress="deflate", tiled=True, nodata=nodata, **k) as o: o.write(a.astype(dt), 1)
def at(z, x, y): i = np.clip((x-X0)/R-.5, 0, W-1.01); j = np.clip((Y1-y)/R-.5, 0, H-1.01); return ndi.map_coordinates(z, [j, i], order=1, mode="nearest")
def ras(gs, t=False): gs = [g for g in gs if g is not None and not g.is_empty]; return rasterize([(g, 1) for g in gs], out_shape=(H, W), transform=from_origin(X0, Y1, R, R), dtype="uint8", all_touched=t).astype(bool) if gs else np.zeros((H, W), bool)
def bridges():
    """modelled decks as (rectangle, origin, unit, length range, centre, half width)"""
    M = json.load(open(os.path.expanduser("~/far-above/web/public/gen/bridges/bridges.json")))["bridges"]; out = []
    for m in M:
        a, u, s, c, h = np.array(m["a"]), np.array(m["u"]), m["s"], m["tc"], m["hw"]; n = np.array([-u[1], u[0]]); P = lambda s, t: tuple(a+u*s+n*t); e = h+.9; s0, s1 = 0.3, m["L"]-.3
        out.append((m["slug"], Polygon([P(s0, c-e), P(s1, c-e), P(s1, c+e), P(s0, c+e)]), a, u, (s0, s1), c, e))
    return out
def open_bridges(z):
    for name, poly, a, u, (s0, s1), c, e in bridges():
        x0, y0, x1, y1 = poly.bounds; i0, i1, j0, j1 = int((x0-X0)/R)-2, int((x1-X0)/R)+3, int((Y1-y1)/R)-2, int((Y1-y0)/R)+3; jj, ii = np.mgrid[j0:j1, i0:i1]; x = X0+(ii+.5)*R-a[0]; y = Y1-(jj+.5)*R-a[1]; s = x*u[0]+y*u[1]; t = -x*u[1]+y*u[0]-c
        m = (np.abs(t) < e) & (s > s0) & (s < s1)
        if name == "sackett": m &= (s > s0+1) & (s < s1-1)
        q = np.arange(s0-1, s1+1.01, R); n = np.array([-u[1], u[0]]); L, Rr = (np.min([at(z, a[0]+u[0]*q+n[0]*(c+g*(e+k)), a[1]+u[1]*q+n[1]*(c+g*(e+k))) for k in (.4, 1.2, 2.)], 0) for g in (-1, 1)); f = np.clip((t+e)/(2*e), 0, 1); v = np.interp(s, q, L)*(1-f)+np.interp(s, q, Rr)*f
        w = np.clip(np.minimum(s-s0, s1-s)/1.0, 0, 1); old = z[j0:j1, i0:i1]; z[j0:j1, i0:i1] = np.where(m, np.minimum(old, old*(1-w)+v*w), old)
        print("  open", name, "lowest %.1f" % z[j0:j1, i0:i1][m].min(), flush=True)
def fill_bridges(z, ways):
    b = np.load(O+"/pts.npz")["b"]; mod = unary_union([p[1].buffer(4) for p in bridges()]); k = ~np.array([mod.contains(Point(*q)) for q in b[:, :2]]); b = b[k]; M = np.zeros((H, W), bool)
    cx, cy = ((b[:, 0]-X0)/16).astype(int), ((b[:, 1]+1500)/16).astype(int); g = np.zeros((200, 230), bool); g[cy.clip(0, 199), cx.clip(0, 229)] = True; lab, n = ndi.label(g, np.ones((3, 3))); lab = lab[cy.clip(0, 199), cx.clip(0, 229)]
    for q in range(1, n+1):
        p = torch.tensor(b[lab == q], device=dev)
        if len(p) < 30: continue
        i0, i1 = max(int((p[:, 0].min()-X0)/R)-12, 0), min(int((p[:, 0].max()-X0)/R)+12, W); j0, j1 = max(int((Y1-p[:, 1].max())/R)-12, 0), min(int((Y1-p[:, 1].min())/R)+12, H); w, h = i1-i0, j1-j0
        n_, zc = bin_mean((((p[:, 0]-X0)/R).long()-i0).clamp(0, w-1), (((Y1-p[:, 1])/R).long()-j0).clamp(0, h-1), p[:, 2], W=w, H=h); v, *_, S = planefit(n_, zc, 1.2); dk = TF.max_pool2d((n_ > 0).float()[None, None], 9, 1, 4)[0, 0]; dk = -TF.max_pool2d(-dk[None, None], 7, 1, 3)[0, 0] > 0
        m = (dk & (S > 2)).cpu().numpy(); v = v.cpu().numpy(); t = z[j0:j1, i0:i1]; t[m] = np.maximum(t[m], v[m]); M[j0:j1, i0:i1] |= m
    print("  decks kept as ground, m2", M.sum()*R*R); return M
if __name__ == "__main__":
    z = np.maximum(np.load(O+"/z0.npy"), 116.1); bm = np.load(O+"/bmask.npy"); ways, _ = load(); open_bridges(z); deck = fill_bridges(z, ways); np.save(O+"/deck.npy", deck); log("bridges")
    # still water: level = low part of the lidar inside, bed falls away from the shore
    lvl = np.full((H, W), np.nan, np.float32); bed = np.zeros((H, W), np.float32); CREEK = {300405641, 15031230, 14706533, 19255950, 1112773967, 1121469178, 1123211190, 15353925, 1121469179, 1121469177}
    for w in ways:
        if w.poly is None or w.get("natural") != "water": continue
        p = w.poly; x0, y0, x1, y1 = p.bounds
        if x1 < -1500 or x0 > 2000 or y1 < -1500 or y0 > 1500: continue
        i0, i1, j0, j1 = max(int((x0-X0)/R)-1, 0), min(int((x1-X0)/R)+2, W), max(int((Y1-y1)/R)-1, 0), min(int((Y1-y0)/R)+2, H); m = rasterize([(p, 1)], out_shape=(j1-j0, i1-i0), transform=from_origin(X0+i0*R, Y1-j0*R, R, R), dtype="uint8") > 0
        if m.sum() < 8: continue
        zz = z[j0:j1, i0:i1]; dist = ndi.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1]*R; creek = abs(w.id) in CREEK
        if creek: l = zz.copy(); d = np.clip(dist*.35, 0, .35)
        else: l = np.full_like(zz, np.percentile(zz[m], 12)); d = np.clip(dist*.22, 0, 1.6)
        print("  water", w.id, w.get("name"), "m2 %.0f level %.2f creek %s" % (m.sum()*R*R, float(np.median(l[m])), creek)); lvl[j0:j1, i0:i1][m] = l[m]; bed[j0:j1, i0:i1][m] = np.maximum(bed[j0:j1, i0:i1][m], d[m])
    wet = ~np.isnan(lvl); still = wet.copy(); z = np.where(wet, np.minimum(z, lvl)-bed, z).astype(np.float32); log("water")
    np.save(O+"/z_true.npy", z); save("terrain", z.reshape(H//2, 2, W//2, 2).mean((1, 3)), .5, "float32", predictor=3); save("water_level", np.where(wet, lvl, np.nan)[::2, ::2], .5, "float32", nodata=np.nan)
    t = torch.tensor(z, device=dev); f = D+"/world/gorge/sink.tif"
    if os.path.exists(f): s = torch.tensor(rasterio.open(f).read(1), device=dev); t = t-TF.interpolate(s[None, None], size=(H, W), mode="bilinear", align_corners=False)[0, 0]; log("sunk under the gorge rock")
    di = torch.tensor(ndi.distance_transform_edt(bm).astype(np.float32)*R, device=dev); t = t-((di-.8)/.5).clamp(0, 1)*.8; np.save(O+"/z_mesh.npy", t.cpu().numpy()); np.save(O+"/z.npy", t.cpu().numpy())
    g = gauss1(.45); zz = torch.tensor(z, device=dev); s = sep(zz, g, g)/g.sum()**2; gx = torch.zeros_like(s); gy = torch.zeros_like(s); gx[:, 1:-1] = (s[:, 2:]-s[:, :-2])/(2*R); gy[1:-1] = (s[:-2]-s[2:])/(2*R); np.save(O+"/gx.npy", gx.cpu().numpy()); np.save(O+"/gy.npy", gy.cpu().numpy()); log("done")
