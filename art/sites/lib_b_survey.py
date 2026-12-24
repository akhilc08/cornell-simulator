"""Look at the ground from above with a metre grid. Runs on a forge.
  lib_b_survey.py <out.jpg> x0 y0 x1 y1 [--px 12] [--year 2012|2007|2018|2023|naip_2022] [--grid 5] [--osm] [--h]   one picture per call
--osm draws the mapped lines, --h adds the lidar height above the drawn ground beside it, --int the lidar intensity."""
import sys, os, argparse, numpy as np, rasterio, cv2
from rasterio.windows import from_bounds
from rasterio.enums import Resampling
H = os.path.expanduser('~')
p = argparse.ArgumentParser(); p.add_argument('out'); [p.add_argument(k, type=float) for k in ('x0', 'y0', 'x1', 'y1')]
p.add_argument('--px', type=float, default=12); p.add_argument('--year', default='2012'); p.add_argument('--grid', type=float, default=5); p.add_argument('--osm', action='store_true'); p.add_argument('--h', action='store_true'); p.add_argument('--int', action='store_true'); p.add_argument('--gain', type=float, default=1); p.add_argument('--sharp', type=float, default=.6)
v = sys.argv[1:]; a = p.parse_args(v)
W, Hh = int((a.x1 - a.x0) * a.px), int((a.y1 - a.y0) * a.px)
def rd(path, bands=None, rs=Resampling.cubic):
    with rasterio.open(path) as d: b = bands or list(range(1, min(3, d.count) + 1)); return d.read(b, window=from_bounds(a.x0, a.y0, a.x1, a.y1, d.transform), out_shape=(len(b), Hh, W), boundless=True, fill_value=0, resampling=rs).astype('f4')
def px(x, y): return int(round((x - a.x0) * a.px)), int(round((a.y1 - y) * a.px))
def grid(im):
    for g in np.arange(np.ceil(a.x0 / a.grid) * a.grid, a.x1, a.grid): u = px(g, a.y0)[0]; cv2.line(im, (u, 0), (u, Hh), (255, 255, 255), 1, cv2.LINE_AA) if False else None; im[:, max(0, min(W - 1, u))] = (im[:, max(0, min(W - 1, u))] * .65 + 255 * .35); cv2.putText(im, f'{g:g}', (u + 2, 11), 0, .38, (0, 0, 0), 3, cv2.LINE_AA); cv2.putText(im, f'{g:g}', (u + 2, 11), 0, .38, (0, 255, 255), 1, cv2.LINE_AA)
    for g in np.arange(np.ceil(a.y0 / a.grid) * a.grid, a.y1, a.grid): w = px(a.x0, g)[1]; im[max(0, min(Hh - 1, w))] = (im[max(0, min(Hh - 1, w))] * .65 + 255 * .35); cv2.putText(im, f'{g:g}', (2, w - 2), 0, .38, (0, 0, 0), 3, cv2.LINE_AA); cv2.putText(im, f'{g:g}', (2, w - 2), 0, .38, (0, 255, 255), 1, cv2.LINE_AA)
    return im
im = rd(f'{H}/data/ortho/{a.year}.tif', [1, 2, 3]).transpose(1, 2, 0)[..., ::-1] * a.gain
if a.sharp: im = im + a.sharp * (im - cv2.GaussianBlur(im, (0, 0), a.px * .15))
im = np.clip(im, 0, 255).astype('u1').copy()
if a.osm:
    sys.path.insert(0, f'{H}/far-above/geo/ground'); from osm import load; from shapely.geometry import box
    Wd, N = load(f'{H}/far-above/data/raw/osm_core.json'); B = box(a.x0, a.y0, a.x1, a.y1)
    for w in Wd:
        if not w.line.intersects(B): continue
        k = w.get('highway') or w.get('barrier') or ('building' if w.get('building') else None) or w.get('natural') or w.get('leisure') or w.get('amenity') or w.get('man_made') or '?'; col = (0, 0, 255) if k == 'building' else (255, 200, 0) if w.get('highway') == 'steps' else (0, 255, 0) if w.get('highway') else (255, 0, 255)
        cv2.polylines(im, [np.array([px(*q) for q in w.line.coords])], False, col, 1, cv2.LINE_AA); q = w.line.interpolate(.5, normalized=True)
        if B.contains(q): t = f"{k}{':' + w.get('surface') if w.get('surface') else ''}"; cv2.putText(im, t, px(q.x, q.y), 0, .33, (0, 0, 0), 2, cv2.LINE_AA); cv2.putText(im, t, px(q.x, q.y), 0, .33, col, 1, cv2.LINE_AA)
    for i, (x, y, t) in N.items():
        if t and a.x0 < x < a.x1 and a.y0 < y < a.y1: s = next((f'{k}={t[k]}' for k in ('amenity', 'highway', 'barrier', 'man_made', 'natural', 'tourism', 'historic', 'emergency', 'information', 'power', 'leisure', 'entrance', 'public_transport') if k in t), None); (cv2.circle(im, px(x, y), 3, (0, 128, 255), -1), cv2.putText(im, s, px(x, y), 0, .33, (0, 0, 0), 2, cv2.LINE_AA), cv2.putText(im, s, px(x, y), 0, .33, (0, 200, 255), 1, cv2.LINE_AA)) if s and s != 'natural=tree' else cv2.circle(im, px(x, y), 2, (0, 255, 0), 1)
out = [grid(im)]
if a.h:
    t = rd(f'{H}/data/world/ground/terrain.tif' if os.path.exists(f'{H}/data/world/ground/terrain.tif') else f'{H}/data/world/dtm.tif', [1], Resampling.bilinear)[0]; s = rd(f'{H}/data/world/dsm.tif', [1], Resampling.nearest)[0]; h = np.clip((s - t) / 3, 0, 1); z = cv2.applyColorMap((h * 255).astype('u1'), cv2.COLORMAP_TURBO); z[h < .03] = (40, 40, 40)
    for lv in np.arange(np.floor(np.nanmin(t)), np.nanmax(t), .5): z[(np.abs(t - lv) < .012 * max(1, 1))] = (200, 200, 200)
    out += [np.full((Hh, 6, 3), 255, 'u1'), grid(z.copy())]
if a.int: q = rd(f'{H}/data/world/inten.tif', [1], Resampling.nearest)[0]; lo, hi = np.percentile(q, [2, 98]); q = np.repeat((np.clip((q - lo) / (hi - lo + 1e-6), 0, 1) * 255).astype('u1')[..., None], 3, 2); out += [np.full((Hh, 6, 3), 255, 'u1'), grid(q.copy())]
cv2.imwrite(a.out, np.hstack(out), [cv2.IMWRITE_JPEG_QUALITY, 90]); print(a.out, np.hstack(out).shape)
