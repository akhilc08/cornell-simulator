"""Close-up sheets for the detail standard (docs/notes/detail.md): data/refs/<slug>/details.jpg from geo/refs/details.json. Light, runs on the Mac:
python3 geo/refs/details.py [slug ...]
details.json: {slug: {"quad": "<folder in data/refs/_quad>", "crops": [[source, [x0, y0, x1, y1], caption], ...]}}; source "05" is photos/05_*, "q012" is _quad/<quad>/012_*, "other-slug/05" and "other-quad:012" also work; the box is in fractions of the picture."""
import glob, json, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "../../data/refs"); W, P = 1600, 8
FONT = next(f for f in ("/System/Library/Fonts/Helvetica.ttc", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf") if os.path.exists(f))
def find(slug, quad, s):
    if ":" in s: q, n = s.split(":"); return glob.glob(f"{R}/_quad/{q}/{n}_*")[0]
    if s.startswith("q"): return glob.glob(f"{R}/_quad/{quad}/{s[1:]}_*")[0]
    if "/" in s: slug, s = s.split("/")
    return sorted(glob.glob(f"{R}/{slug}/photos/{s}_*"))[0]
def sheet(slug, D):
    f, fb = ImageFont.truetype(FONT, 15), ImageFont.truetype(FONT, 20); T = 430; rows, row, s = [], [], 0
    for src, (a, b, c, d), cap in D["crops"]:
        im = ImageOps.exif_transpose(Image.open(find(slug, D.get("quad"), src))).convert("RGB"); w, h = im.size; im = im.crop((int(a * w), int(b * h), int(c * w), int(d * h))); row.append((im, src, cap)); s += im.width / im.height
        if s * T + P * (len(row) + 1) >= W: rows.append((row, s)); row, s = [], 0
    if row: rows.append((row, s))
    out, y = [], 34
    for r, s in rows:
        h = int(min((W - P * (len(r) + 1)) / s, T * 1.2)); x, k = P, 1
        for im, src, cap in r:
            w = int(im.width / im.height * h); q = im.resize((w, h), Image.LANCZOS); words, line, L = cap.split(), "", []; dr = ImageDraw.Draw(q)
            for v in words:
                if line and dr.textlength(line + " " + v, font=f) > w - (dr.textlength(src, font=f) + 16 if not L else 2): L.append(line); line = v
                else: line = (line + " " + v).strip()
            L.append(line); k = max(k, len(L)); out.append((q, x, y, h, src, L)); x += w + P
        y += h + 14 + 17 * k
    C = Image.new("RGB", (W, y), (250, 249, 246)); d = ImageDraw.Draw(C); d.text((P, 7), f"{slug}: close-ups for the 8 m and 2 m standard, for looking only", font=fb, fill=(20, 20, 20))
    for q, x, y, h, src, L in out:
        C.paste(q, (x, y)); t = d.textlength(src, font=f); d.rectangle((x, y + h + 3, x + t + 8, y + h + 22), fill=(20, 20, 20)); d.text((x + 4, y + h + 4), src, font=f, fill=(255, 255, 255))
        for i, l in enumerate(L): d.text((x + (t + 14 if i == 0 else 0), y + h + 4 + 17 * i), l, font=f, fill=(20, 20, 20))
    C.save(f"{R}/{slug}/details.jpg", quality=88); print(slug, C.size, len(D["crops"]), "crops")
if __name__ == "__main__":
    J = json.load(open(H + "/details.json"))
    for s in sys.argv[1:] or list(J): sheet(s, J[s])
