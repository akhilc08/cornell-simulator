"""What the bounce light bounces off: ground colour per season (2 m), wall and roof colour per building. All linear reflectance.
Lawn or not comes from the near infrared of the leaf-off aerial (safe in shadow), pavement brightness from its visible bands, leaf litter from the canopy above."""
import os, sys, json, numpy as np, cv2, rasterio
W = os.path.expanduser("~/scratch/light/world/"); L = lambda n: np.load(W+n+".npy", mmap_mode="r")
nd = np.asarray(L("ndvi")); rgb = np.asarray(L("rgbs")).astype(np.float32).transpose(1, 2, 0)/255; lin = np.where(rgb < .04045, rgb/12.92, ((rgb+.055)/1.055)**2.4); H1, W1 = nd.shape
at = lambda a, x, y: a[int(1500-y)-2:int(1500-y)+3, int(x+1500)-2:int(x+1500)+3].mean((0, 1))
if "-v" in sys.argv:
    for n, x, y in (("quad lawn", 60, 160), ("slope lawn", -160, 40), ("east ave road", 203, 60), ("ho plaza", 4, -120), ("gorge floor S rim", -60, 520), ("forest east", 1500, 300), ("schoellkopf turf", 560, -420), ("beebe", 700, 560), ("goldwin roof", 165, 175)): print(n, "ndvi %.2f" % at(nd, x, y), "lin", np.round(at(lin, x, y), 3))
    print("ndvi pct", np.round(np.percentile(nd[::7, ::7], [2, 10, 25, 50, 75, 90, 98]), 2), "lum pct", np.round(np.percentile(lin[::7, ::7].mean(-1), [2, 10, 25, 50, 75, 90, 98]), 3)); sys.exit()
veg = np.clip((nd-.26)/.18, 0, 1)[..., None]; cr = L("crown"); cover = np.clip(np.asarray(cr[..., 0]).astype(np.float32).sum(0)/200/1.6, 0, 1); cover = cv2.GaussianBlur(cover, (0, 0), 2)[..., None]; lum = lin.mean(-1, keepdims=True)
sys.path.insert(0, os.path.expanduser("~/far-above/geo")); from frame import PROJ; from pyproj import Transformer; tr = Transformer.from_crs("EPSG:4326", PROJ, always_xy=True); wet = np.zeros((H1, W1), np.uint8)
for e in json.load(open(os.path.expanduser("~/far-above/data/raw/osm_core.json")))["elements"]:      # lake and creek
    t = e.get("tags", {})
    if t.get("natural") != "water" and t.get("waterway") != "riverbank": continue
    for g in ([e] if "geometry" in e else [m for m in e.get("members", []) if m.get("role") == "outer" and m.get("geometry")]):
        a = np.array([(p["lon"], p["lat"]) for p in g["geometry"]]); x, y = tr.transform(a[:, 0], a[:, 1]); cv2.fillPoly(wet, [np.stack([x+1500, 1500-y], 1).round().astype(np.int32)], 1)
wet = wet[..., None]
pave = np.clip(lum*.62, .075, .42)*(.55+.45*lin/np.maximum(lum, .02)); C = lambda *v: np.array(v, np.float32)
wood = (cover > .55)&(veg < .75)
def state(grass, floor, litter): g = pave*(1-veg)+C(*grass)*veg; g = np.where(wood, C(*floor), g); k = cover*np.where(veg > .3, litter, litter*.35); g = g*(1-k)+C(.21, .115, .04)*k; return np.where(wet > 0, C(.035, .045, .045), g)
S = [state((.055, .105, .028), (.06, .055, .03), 0), state((.075, .105, .032), (.17, .105, .045), .5), state((.12, .115, .06), (.13, .1, .065), .06)]
snow = S[2]*.12+C(.78, .81, .85)*.88; road = (veg < .3)&(cover < .5)&(lum < .22); S.append(np.where(wet > 0, C(.55, .58, .62), np.where(road, S[2]*.45+C(.62, .64, .67)*.55, snow)))
out = np.stack([np.sqrt(np.clip(cv2.resize(s.astype(np.float32), (W1//2, H1//2), interpolation=cv2.INTER_AREA), 0, 1))*255 for s in S]).astype(np.uint8); np.save(W+"alb.npy", out)
# walls: mean of masonry and its windows. Named campus buildings by what they are really made of.
LL, SS, BR, LS, CO, GL, WD = C(.27, .25, .215), C(.40, .34, .25), C(.23, .115, .08), C(.45, .42, .36), C(.38, .37, .345), C(.20, .23, .25), C(.42, .40, .37)
KEY = {"McGraw Hall": LL, "Morrill": LL, "White Hall": LL, "McGraw Tower": LL, "Uris Library": LL, "Goldwin Smith": SS, "Stimson": SS, "Lincoln": C(.30, .19, .13), "Sibley": C(.33, .28, .21), "Tjaden": C(.33, .27, .2), "Rand": C(.4, .33, .22), "Milstein": GL, "Olin Library": C(.38, .37, .33), "Kroch": CO, "Sage Hall": BR, "Sage Chapel": BR, "Barnes": BR, "Bailey": C(.47, .43, .35), "Willard Straight": LL, "Statler": C(.42, .39, .32), "Uris Hall": C(.13, .07, .05), "Ives": C(.36, .3, .22), "Day Hall": C(.33, .3, .24), "Klarman": GL, "Baker": SS, "Rockefeller": BR, "Physical Sciences": C(.36, .35, .3), "Clark": C(.4, .38, .33), "Johnson Museum": C(.42, .39, .34), "Myron Taylor": LL, "Hughes": LL, "Duffield": C(.3, .31, .31), "Upson": C(.33, .29, .25), "Gates": GL, "Barton": LL, "Teagle": LL, "Statue": CO, "Balch": LL, "Risley": BR, "Clara Dickson": BR, "Baker Tower": LL, "Lyon": LL, "McFaddin": LL, "Mennen": LL, "Founders": LL, "Boldt": LL, "Mann": C(.4, .36, .3), "Roberts": BR, "Kennedy": BR, "Warren": C(.35, .24, .16), "Plant Science": C(.34, .22, .15), "Bradfield": C(.22, .11, .08), "Caldwell": BR, "Fernow": BR, "Comstock": BR, "Martha Van": C(.33, .2, .14), "Malott": C(.38, .34, .27), "Space Sciences": BR, "Schoellkopf": CO, "Lynah": BR, "Caf": CO}
B = json.load(open(W+"buildings.json")); bid = np.asarray(L("bid"))[1::2, 1::2]; n = len(B); cnt = np.bincount(np.maximum(bid.ravel(), 0), minlength=n)
roof = np.stack([np.bincount(np.maximum(bid.ravel(), 0), lin[..., k].ravel(), n)/np.maximum(cnt, 1) for k in range(3)], 1)*.62; roof = np.clip(np.where(cnt[:, None] > 0, roof, .15), .05, .5)
wall = np.zeros((n, 3), np.float32); rs = np.random.default_rng(3); named = 0
for i, b in enumerate(B):
    if b is None: wall[i] = CO; continue
    k = next((v for q, v in KEY.items() if b["name"] and q.lower() in b["name"].lower()), None); named += k is not None
    if k is None: x, y = b["c"]; k = (C(.3, .24, .18) if b["area"] > 700 else WD*rs.uniform(.6, 1.15)) if not (-420 < x < 1200 and -620 < y < 520) else (C(.33, .27, .2) if b["area"] > 300 else WD*.85)
    wall[i] = k*.8+C(.045, .05, .055)*.2
np.save(W+"wall.npy", wall); np.save(W+"roof.npy", roof.astype(np.float32)); m = out.reshape(4, -1, 3).astype(np.float32)/255
print("named", named, "mean ground albedo per state", np.round((m**2).mean(1), 3).tolist())
cv2.imwrite(W+"../alb.jpg", cv2.resize(np.concatenate([np.concatenate([out[0], out[1]], 1), np.concatenate([out[2], out[3]], 1)], 0)[..., ::-1], None, fx=.45, fy=.45, interpolation=cv2.INTER_AREA), [1, 85])
