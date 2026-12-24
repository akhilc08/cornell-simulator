"""Shop signs drawn as plain lettering (names only, no logos), one picture for all.  $GEO geo/buildings/facades/signs.py
-> gen/buildings/signs.ktx2, ~/data/facades/signs.json {name: [index, aspect, background rgb linear]}, rects go into index.json by make.py. Fonts: SIL Open Font Licence, fetched to ~/data/facades/fonts."""
import os, sys, json, hashlib, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.expanduser("~/data/facades"); OUT = os.path.join(HERE, "../../../web/public/gen/buildings"); W, H, R = 4096, 2048, 88
STY = {"cafe": ["Pacifico-Regular", "PlayfairDisplay", "Righteous-Regular", "Lobster-Regular"], "bar": ["AlfaSlabOne-Regular", "Cinzel", "Anton-Regular"], "bank": ["Oswald", "ArchivoBlack-Regular"], "restaurant": ["PlayfairDisplay", "Righteous-Regular", "Lobster-Regular", "Oswald", "AbrilFatface-Regular", "BebasNeue-Regular", "Fredoka"], "fast_food": ["Anton-Regular", "ArchivoBlack-Regular", "Fredoka", "BebasNeue-Regular"], "": ["Oswald", "BebasNeue-Regular", "ArchivoBlack-Regular", "AbrilFatface-Regular", "Cinzel", "PlayfairDisplay"]}
COL = [("#f3efe4", "#1f2a35"), ("#1d2320", "#f1ead8"), ("#7c1d1a", "#f6efdf"), ("#f2ead6", "#7a1f1c"), ("#173a2c", "#efe6cb"), ("#f7f4ec", "#20603f"), ("#1c2f55", "#f4f1e8"), ("#e7b23c", "#2a1c14"), ("#2b2a29", "#e9b64a"), ("#f4f0e6", "#c0392b"), ("#5a2a45", "#f3e7ea"), ("#0f4c5c", "#f5efe0")]
KNOWN = {"Collegetown Bagels": ("#f6f1e4", "#8a1f1b", "AlfaSlabOne-Regular"), "7-Eleven": ("#f4f4ef", "#156b43", "ArchivoBlack-Regular"), "GreenStar Natural Foods Market": ("#f3f1e6", "#2f6b34", "Fredoka"), "Insomnia Cookies": ("#4a2a6b", "#f4eefa", "Fredoka"), "Kung Fu Tea": ("#a3201f", "#f7f1e6", "Righteous-Regular"), "Koko": ("#23201e", "#e9d9b4", "PlayfairDisplay")}
def main():
    S = json.load(open(f"{D}/shops.json")); names = []; kinds = {}
    for q in S.values():
        for s in q:
            if s["name"] not in kinds: names.append(s["name"]); kinds[s["name"]] = s["kind"]
    im = Image.new("RGB", (W, H), "#24272a"); d = ImageDraw.Draw(im); x = y = 0; out = {}; rects = []
    for n in names:
        h = int(hashlib.md5(n.encode()).hexdigest(), 16); k = kinds[n]; fam = STY.get(k, STY[""]); bg, fg = COL[h % len(COL)]; f = fam[(h >> 8) % len(fam)]
        if n in KNOWN: bg, fg, f = KNOWN[n]
        t = {"WINE & SPIRITS": "Wine & Spirits"}.get(n, n); t = t.upper() if f in ("BebasNeue-Regular", "Cinzel", "Anton-Regular", "ArchivoBlack-Regular", "Oswald") and len(t) < 26 and t != "Koko" else t; font = ImageFont.truetype(f"{D}/fonts/{f}.ttf", int(R*.5))
        try: font.set_variation_by_axes([700] if f != "Fredoka" else [100, 600])
        except Exception: pass
        b = d.textbbox((0, 0), t, font=font); tw, th = b[2]-b[0], b[3]-b[1]; w = int(min(tw+R*.7, W))
        if x+w > W: x = 0; y += R
        if y+R > H: print("full at", n); break
        d.rectangle([x, y, x+w-1, y+R-1], fill=bg)
        if h % 3 == 0: d.rectangle([x+4, y+4, x+w-5, y+R-5], outline=fg, width=2)
        d.text((x+w/2-tw/2-b[0], y+R/2-th/2-b[1]), t, font=font, fill=fg); lin = [round((int(bg[i:i+2], 16)/255)**2.2, 3) for i in (1, 3, 5)]; out[n] = [len(rects), round(w/R, 3), lin]; rects.append([round((x+1.5)/W, 5), round((y+1.5)/H, 5), round((x+w-1.5)/W, 5), round((y+R-1.5)/H, 5)]); x += w
    a = np.asarray(im).astype(float); g = np.random.default_rng(1).normal(0, 1, (H//8, W//8)); g = np.asarray(Image.fromarray(((g-g.min())/np.ptp(g)*255).astype("u1")).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(5))).astype(float)/255; a *= (.93+.09*g)[..., None]; Image.fromarray(a.clip(0, 255).astype("u1")).save(f"{D}/signs.png"); json.dump(dict(names=out, rects=rects), open(f"{D}/signs.json", "w")); os.makedirs(OUT, exist_ok=True)
    k = os.path.expanduser("~/opt/ktx/bin/ktx"); r = subprocess.run([k, "create", "--format", "R8G8B8_SRGB", "--generate-mipmap", "--encode", "basis-lz", "--clevel", "3", "--qlevel", "160", f"{D}/signs.png", f"{OUT}/signs.ktx2"], capture_output=True, text=True); print(len(rects), "signs, down to row", y+R, r.stderr[-300:], os.path.getsize(f"{OUT}/signs.ktx2")//1024 if r.returncode == 0 else "failed", "KB")
main()
