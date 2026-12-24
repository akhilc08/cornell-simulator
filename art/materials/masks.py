"""Ground look pictures as lossless WebP next to the PNGs (a quarter smaller). Run again when gen/terrain-look/*.png change."""
import os, sys, numpy as np
from PIL import Image
D = os.path.join(os.path.dirname(__file__), '../../web/public/gen/terrain-look')
for f in sorted(os.listdir(D)):
    if not f.endswith('.png'): continue
    im = Image.open(os.path.join(D, f)); o = os.path.join(D, f[:-4] + '.webp'); im.save(o, 'WEBP', lossless=True, quality=60, method=4, exact=True)
    same = np.array_equal(np.asarray(im), np.asarray(Image.open(o).convert(im.mode))); print(f, 'identical' if same else 'DIFFERENT', round(os.path.getsize(o) / 1e6, 1), 'MB'); assert same
