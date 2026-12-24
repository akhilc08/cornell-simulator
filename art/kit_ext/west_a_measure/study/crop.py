"""crop.py file x0 y0 x1 y1 scale out [step] : enlarge part of a photograph, with pixel rulers of the ORIGINAL picture"""
import sys
from PIL import Image, ImageDraw
f, x0, y0, x1, y1, k, out = sys.argv[1], *map(int, sys.argv[2:6]), float(sys.argv[6]), sys.argv[7]; st = int(sys.argv[8]) if len(sys.argv) > 8 else 20
im = Image.open(f).convert('RGB').crop((x0, y0, x1, y1)).resize((int((x1 - x0) * k), int((y1 - y0) * k)), Image.LANCZOS); d = ImageDraw.Draw(im)
for g in range(-(-x0 // st) * st, x1, st): X = (g - x0) * k; d.line([(X, 0), (X, im.height)], fill=(255, 255, 0) if g % (5 * st) == 0 else (120, 120, 60), width=1) if g % (5 * st) == 0 else d.line([(X, 0), (X, 7)], fill=(255, 255, 0)); d.text((X + 2, 0), str(g), fill=(255, 60, 60))
for g in range(-(-y0 // st) * st, y1, st): Y = (g - y0) * k; d.line([(0, Y), (im.width, Y)], fill=(255, 255, 0), width=1) if g % (5 * st) == 0 else d.line([(0, Y), (7, Y)], fill=(255, 255, 0)); d.text((9, Y - 5), str(g), fill=(255, 60, 60))
im.save(out, quality=90)
