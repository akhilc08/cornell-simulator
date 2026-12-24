"""Downloads the picked photographs, one at a time, and lays out a contact sheet per building. Runs on the forge.
in:  geo/refs/picks.json  {slug: [[source, key, note], ...]}   source 'commons': key is the file title; 'url': key is a dict with url, title, author, licence, page
     ~/scratch/refs/commons.json (from commons_index.py)
out: data/refs/<slug>/photos/NN_<name>.jpg (long edge up to 1600 px), sheet.jpg, sources.json
Gentle: a single stream, a pause between requests, honours Retry-After. picks.json is read again after every building, so it can grow while this runs."""
import io, json, os, re, sys, time, urllib.request, urllib.error, urllib.parse, unicodedata
from PIL import Image, ImageDraw, ImageFont, ImageOps
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "../../data/refs"); S = os.path.expanduser("~/scratch/refs"); UA = {"User-Agent": "campus-world-builder/1.0"}
Image.MAX_IMAGE_PIXELS = None; GAP = float(os.environ.get("GAP", "2.5")); LONG = 1600
FONT = next((f for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/System/Library/Fonts/Helvetica.ttc") if os.path.exists(f)), None)
def say(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
def safe(t): return re.sub(r"[^A-Za-z0-9]+", "-", unicodedata.normalize("NFKD", os.path.splitext(t)[0]).encode("ascii", "ignore").decode())[:60].strip("-") or "photo"
def thumb(r, px=1280):
    u = r["url"].split("?")[0]
    if (r.get("w") or 0) <= px and not u.lower().endswith((".tif", ".tiff")): return u
    n = u.rsplit("/", 1)[1]; b = u.replace("https://upload.wikimedia.org/wikipedia/commons/", "https://thumb.wikimedia.org/wikipedia/commons/thumb/")
    px = min(px, r.get("w") or px); t = f"lossy-page1-{px}px-{n}.jpg" if n.lower().endswith((".tif", ".tiff")) else f"{px}px-{n}"
    return f"{b}/{t}"
def fetch(urls):
    for u in urls:
        for i in range(6):
            try:
                b = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read(); time.sleep(GAP); return b
            except urllib.error.HTTPError as e:
                if e.code in (429, 503): w = min(int(e.headers.get("retry-after") or 30), 900) + 2; say("asked to wait", w); time.sleep(w)
                else: say("http", e.code, u[-90:]); time.sleep(GAP); break
            except Exception as e: say("retry", str(e)[:80]); time.sleep(6)
    return None
def sheet(slug, items):
    """Even rows, numbered, with the note under each picture."""
    items = [i for i in items if i.get("file") and os.path.exists(f"{R}/{slug}/{i['file']}")]
    if not items: return
    W, P, T = 1600, 8, 300 if len(items) > 6 else 380; f = ImageFont.truetype(FONT, 15); fb = ImageFont.truetype(FONT, 20); ims, rows, row, s = [], [], [], 0
    for i in items: im = ImageOps.exif_transpose(Image.open(f"{R}/{slug}/{i['file']}")).convert("RGB"); ims.append((im, i, max(im.width / im.height, .62)))
    for t in ims:
        row.append(t); s += t[2]
        if s * T + P * (len(row) + 1) >= W: rows.append((row, s)); row, s = [], 0
    if row: rows.append((row, s))
    pics, y = [], P + 30
    for r, s in rows:
        h = int(min((W - P * (len(r) + 1)) / s, T * 1.3)); x = P; k = 1
        for im, i, a in r:
            w = int(a * h); q = im.copy(); q.thumbnail((w, h), Image.LANCZOS); t = i.get("shows") or i["title"]; line, lines = "", []
            for v in (t + (f" ({i['year']})" if i.get("year") and i["year"] not in t else "")).split():
                if line and ImageDraw.Draw(q).textlength(line + " " + v, font=f) > w - (38 if not lines else 2): lines.append(line); line = v
                else: line = (line + " " + v).strip()
            lines = (lines + [line])[:4]; k = max(k, len(lines)); pics.append((q, x, y, y + h, i, lines)); x += w + P
        y += h + 12 + 17 * k
    S_ = Image.new("RGB", (W, y + P), (250, 249, 246)); d = ImageDraw.Draw(S_); d.text((P, 6), f"{slug}: {len(items)} photographs, for looking only", font=fb, fill=(20, 20, 20))
    for im, x, yy, yb, i, lines in pics:
        S_.paste(im, (x, yy)); d.rectangle((x, yb + 3, x + 30, yb + 23), fill=(20, 20, 20)); d.text((x + 4, yb + 4), f"{i['n']:02d}", font=f, fill=(255, 255, 255))
        for k, l in enumerate(lines): d.text((x + (36 if k == 0 else 0), yb + 4 + 17 * k), l, font=f, fill=(20, 20, 20))
    S_.save(f"{R}/{slug}/sheet.jpg", quality=86)
def year(r): m = re.findall(r"(1[89]\d\d|20\d\d)", (r.get("date") or "")); return m[0] if m else None
def build(slug, picks, F, get=True):
    d = f"{R}/{slug}/photos"; os.makedirs(d, exist_ok=True); out, new, used = [], 0, set()
    for n, p in enumerate(picks, 1):
        src, key, note = (list(p) + [None])[:3]
        if src == "commons":
            r = F.get("File:" + key)
            if not r: say("not in the index:", key); continue
            m = dict(title=key, author=r["author"], licence=r["licence"], page=r["page"], image=r["url"].split("?")[0], size=[r["w"], r["h"]], year=year(r), about=re.sub(r"\s+", " ", r.get("desc") or "")[:240]); urls = [thumb(r), r["url"].split("?")[0]]
        else: m = {k: v for k, v in key.items() if k != "url"}; m.setdefault("image", key["url"]); urls = [key["url"]]; key = key["title"]
        nm = safe(key)
        while nm in used: nm += "-b"   # two titles can clean up to the same name
        used.add(nm); have = [x for x in os.listdir(d) if x[3:] == nm + ".jpg"]; f = f"{n:02d}_{nm}.jpg"
        if have and have[0] != f: os.replace(f"{d}/{have[0]}", f"{d}/{f}")
        if not os.path.exists(f"{d}/{f}"):
            if not get: continue
            b = fetch(urls)
            if not b: say("failed", slug, key); continue
            try: im = ImageOps.exif_transpose(Image.open(io.BytesIO(b))).convert("RGB")
            except Exception as e: say("unreadable", key, e); continue
            im.thumbnail((LONG, LONG), Image.LANCZOS); im.save(f"{d}/{f}.tmp", "JPEG", quality=84); os.replace(f"{d}/{f}.tmp", f"{d}/{f}"); new += 1
        out.append(dict(n=n, file="photos/" + f, **m, **({"shows": note} if note else {})))
    keep = {os.path.basename(o["file"]) for o in out}
    for x in os.listdir(d):
        if x not in keep: os.remove(f"{d}/{x}")
    sheet(slug, out); json.dump(out, open(f"{R}/{slug}/sources.json", "w"), ensure_ascii=False, indent=1); say("done", slug, len(out), "photos,", new, "new"); return len(out)
if __name__ == "__main__":
    F = json.load(open(S + "/commons.json")); only = [a for a in sys.argv[1:] if not a.startswith("-")]; done = {}
    while True:
        P = json.load(open(H + "/picks.json")); F = json.load(open(S + "/commons.json")); todo = [s for s in P if (not only or s in only) and done.get(s) != json.dumps(P[s])]
        if not todo: break
        s = todo[0]
        try: build(s, P[s], F, "--sheets" not in sys.argv)
        except Exception as e: say("ERROR", s, repr(e)[:200])   # one bad building must not stop the rest
        done[s] = json.dumps(P[s])
    say("FETCH_DONE", len(done))
