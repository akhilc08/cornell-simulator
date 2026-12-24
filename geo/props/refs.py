"""Reference photographs from Wikimedia Commons for looking at (never shipped). refs.py <slug> <query> [n]"""
import json, sys, os, urllib.parse, urllib.request, re, time
UA = {"User-Agent": "campus-world-builder/1.0"}
def api(**k):
    k.update(format="json"); u = "https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(k)
    for i in range(7):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read())
        except Exception as e: time.sleep(8+10*i)
    print("api failed"); return {}
def get(u):
    for i in range(6):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
        except Exception as e:
            if i == 5: raise
            time.sleep(8+10*i)
slug, q = sys.argv[1], sys.argv[2]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 12
O = os.path.expanduser(f"~/scratch/props/refs/{slug}"); os.makedirs(O, exist_ok=True)
if q.startswith("Category:"): r = api(action="query", generator="categorymembers", gcmtitle=q, gcmtype="file", gcmlimit=n, prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=1400)
else: r = api(action="query", generator="search", gsrsearch=q+" filetype:bitmap", gsrnamespace=6, gsrlimit=n, prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=1400)
for p in (r.get("query", {}).get("pages", {}) or {}).values():
    ii = p["imageinfo"][0]; m = ii.get("extmetadata", {}); t = re.sub(r"[^A-Za-z0-9._-]+", "_", p["title"][5:])[:80]
    f = f"{O}/{t}"; f = f if f.lower().endswith((".jpg", ".jpeg", ".png")) else f+".jpg"
    if not os.path.exists(f):
        try: open(f, "wb").write(get(ii.get("thumburl") or ii["url"])); time.sleep(1.5)
        except Exception as e: print("fail", t, str(e)[:60]); continue
    print(os.path.basename(f), f'{ii["width"]}x{ii["height"]}', m.get("LicenseShortName", {}).get("value", "?"), "|", re.sub("<[^>]+>", "", m.get("Artist", {}).get("value", "?"))[:40].strip(), "|", re.sub("<[^>]+>|\n", " ", m.get("ImageDescription", {}).get("value", ""))[:110])
