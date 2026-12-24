"""Half-size WebP copies: the valley's canopy pictures for small machines, and the fallen leaves of the ground look for the very first picture. Run before halve.mjs."""
import os
from PIL import Image
G = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../web/public/gen'); Image.MAX_IMAGE_PIXELS = None
for f, o in [('valley/c1.webp', dict(quality=92, method=4)), ('valley/c2.webp', dict(quality=92, method=4))] + [(f'terrain-look/leaves_{k}.webp', dict(lossless=True, quality=60, method=4, exact=True)) for k in ('0c', '0n', '1c', '1n')]:
    im = Image.open(os.path.join(G, f)); p = os.path.join(G, 'half', f); os.makedirs(os.path.dirname(p), exist_ok=True)
    im.resize((im.width // 2, im.height // 2), Image.BOX).save(p, 'WEBP', **o); print(f, im.mode, im.size, round(os.path.getsize(os.path.join(G, f)) / 1e6, 1), '->', round(os.path.getsize(p) / 1e6, 1), 'MB')
