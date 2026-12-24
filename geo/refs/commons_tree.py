"""Walk the Wikimedia Commons category tree under Cornell University and list every image file. Output: ~/scratch/refs/commons_tree.json"""
import json, os, sys, time, urllib.parse, urllib.request, collections
OUT = os.environ.get("OUT", os.path.expanduser("~/scratch/refs")); os.makedirs(OUT, exist_ok=True)
API = "https://commons.wikimedia.org/w/api.php"; UA = {"User-Agent": "campus-world-builder/1.0"}
def api(**kw):
    kw.update(format="json", formatversion="2", maxlag="5")
    for i in range(8):
        try:
            r = urllib.request.Request(API + "?" + urllib.parse.urlencode(kw), headers=UA)
            d = json.loads(urllib.request.urlopen(r, timeout=40).read())
            if "error" in d: raise RuntimeError(d["error"].get("code"))
            time.sleep(0.15); return d
        except Exception as e:
            print("retry", i, str(e)[:100], flush=True); time.sleep(3 * (i + 1))
    return {}
def members(cat):
    sub, files, cont = [], [], {}
    while True:
        d = api(action="query", list="categorymembers", cmtitle=cat, cmlimit="500", cmtype="subcat|file", **cont)
        for m in d.get("query", {}).get("categorymembers", []): (sub if m["ns"] == 14 else files).append(m["title"])
        if "continue" not in d: return sub, files
        cont = {"cmcontinue": d["continue"]["cmcontinue"]}
roots = sys.argv[1:] or ["Category:Cornell University"]
SKIP = ("people", "alumni", "faculty", "logos", "Alumni", "Faculty", "People", "Presidents", "videos", "Ornithology", "Books", "coaches", "players", "athletes", "theses", "Audio", "publications", "New York City", "Cornell Tech", "Weill Cornell", "Qatar", "Roosevelt Island")
tree, q = {}, collections.deque((r, 0) for r in roots)
while q:
    c, dep = q.popleft()
    if c in tree or dep > 5: continue
    s, f = members(c); tree[c] = {"sub": s, "files": f, "depth": dep}
    print("  " * dep + c[9:], len(f), "files", len(s), "sub", flush=True)
    for x in s:
        if not any(k in x for k in SKIP): q.append((x, dep + 1))
json.dump(tree, open(OUT + "/commons_tree.json", "w"), ensure_ascii=False, indent=0)
print("cats", len(tree), "files", len({f for t in tree.values() for f in t["files"]}))
