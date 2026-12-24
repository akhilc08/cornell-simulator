"""Mulch rings round young trees, drawn into the finished surface tiles (gen/ground/surf/<level>/<ix>_<iy>.png and .webp), so that not the whole map has to be made again.
Tile: 500 cells and 6 of border on every side; red = class here, green = class across the nearest edge, blue = distance to that edge in cm. Run twice it changes nothing more. surfaces.py has the same list (MULCH).
usage: rings.py [web/public/gen/ground/surf]"""
import numpy as np, os, sys, shutil
from PIL import Image
D = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/far-above/web/public/gen/ground/surf'); BED, LAWN = 28, 1      # 28: 'ring' in ground-material.ts, mulch that does not take its colour from the aerial
RINGS = [(100.3, 178.4, .78), (100.2, 186.8, .72), (99.4, 196.0, .8), (100.2, 203.6, .75), (99.3, 217.6, .78)]      # the elms along Goldwin Smith's front walk, photograph of March 2022
n = 0; start = {}      # always from the untouched tile, several rings of a tile one after the other
for L, cell in ((0, .25), (1, .5), (2, 1.)):
    size = 500 * cell
    for x, y, r in RINGS:
        for ix in {int((x - 3 + 1500) // size), int((x + 3 + 1500) // size)}:
            for iy in {int((y - 3 + 1500) // size), int((y + 3 + 1500) // size)}:
                f = f'{D}/{L}/{ix}_{iy}'
                if not os.path.exists(f + '.png'): continue
                for e in ('.png', '.webp'):
                    if os.path.exists(f + e) and not os.path.exists(f + e + '.before-rings'): shutil.copy(f + e, f + e + '.before-rings')
                im = start.setdefault(f, None) or Image.open(f + '.png.before-rings'); a = np.asarray(im).copy(); X = -1500 + ix * size + (np.arange(512) - 6 + .5) * cell; Y = -1500 + (iy + 1) * size - (np.arange(512) - 6 + .5) * cell; dx, dy = np.meshgrid(X - x, Y - y); th = np.arctan2(dy, dx); d = np.hypot(dx, dy) - r * (1 + .07 * np.sin(3 * th + x) + .05 * np.sin(5 * th + y))
                grass = np.isin(a[..., 0], (LAWN, 2, 5, BED, 6)); inside = (d < 0) & grass; near = (d >= 0) & (d * 100 < a[..., 2]) & ((a[..., 0] == LAWN)); c = np.clip(np.abs(d) * 100, 0, 254).round().astype(np.uint8)
                a[inside, 0] = BED; a[inside, 1] = LAWN; a[inside, 2] = c[inside]; a[near, 1] = BED; a[near, 2] = c[near]; start[f] = Image.fromarray(a, im.mode); start[f].save(f + '.png')
                if os.path.exists(f + '.webp'): Image.fromarray(a, im.mode).save(f + '.webp', 'WEBP', lossless=True, quality=60, method=4, exact=True)
                n += 1; print(f'{L}/{ix}_{iy}', 'ring cells', int(inside.sum()))
print(n, 'tiles written')
