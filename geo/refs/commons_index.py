"""List every Commons image under the campus categories, with url, size, author, licence and categories.
Runs on the Mac (light): python3 geo/refs/commons_index.py <out.json> 'deepcat:"Cornell University buildings"' ... """
import json, sys, time, urllib.parse, urllib.request, urllib.error, os
API = "https://commons.wikimedia.org/w/api.php"; UA = {"User-Agent": "campus-world-builder/1.0"}
def api(**kw):
    kw.update(format="json", formatversion="2")
    for i in range(12):
        try:
            d = json.loads(urllib.request.urlopen(urllib.request.Request(API + "?" + urllib.parse.urlencode(kw), headers=UA), timeout=60).read())
            if "error" in d: print("api error", d["error"], flush=True); return {}
            time.sleep(1.2); return d
        except urllib.error.HTTPError as e:
            w = int(e.headers.get("retry-after") or 10) + 1; print("http", e.code, "wait", w, flush=True); time.sleep(min(w, 70))
        except Exception as e: print("retry", str(e)[:90], flush=True); time.sleep(5)
    return {}
def strip(s):
    import re, html
    return html.unescape(re.sub(r"<[^>]+>", " ", s or "")).replace("\n", " ").strip()
out = sys.argv[1]; F = json.load(open(out)) if os.path.exists(out) else {}
for q in sys.argv[2:]:
    cont, n = {}, 0
    while True:
        d = api(action="query", generator="search", gsrsearch=q, gsrnamespace="6", gsrlimit="50", prop="imageinfo|categories", cllimit="500", clshow="!hidden",
                iiprop="url|size|mime|extmetadata|user", iiurlwidth="1600", iiextmetadatafilter="Artist|LicenseShortName|LicenseUrl|ImageDescription|DateTimeOriginal|GPSLatitude|GPSLongitude|Credit", **cont)
        for p in d.get("query", {}).get("pages", []):
            ii = (p.get("imageinfo") or [{}])[0]; m = ii.get("extmetadata", {}); g = lambda k: strip(str(m.get(k, {}).get("value", "")))
            if not ii.get("mime", "").startswith("image/"): continue
            r = F.setdefault(p["title"], {"q": []}); n += 1
            if q not in r["q"]: r["q"].append(q)
            r.update(url=ii.get("url"), thumb=ii.get("thumburl"), w=ii.get("width"), h=ii.get("height"), mime=ii.get("mime"), page=ii.get("descriptionurl"), author=g("Artist")[:120] or ii.get("user"),
                     licence=g("LicenseShortName"), date=g("DateTimeOriginal")[:20], desc=g("ImageDescription")[:300], lat=g("GPSLatitude"), lon=g("GPSLongitude"))
            r["cats"] = sorted(set(r.get("cats", []) + [c["title"][9:] for c in p.get("categories", [])]))
        json.dump(F, open(out, "w"), ensure_ascii=False, indent=0)
        if "continue" not in d: break
        cont = d["continue"]
    print(q, n, "total", len(F), flush=True)
