"""The fleet: which donor model becomes which car, at what real size, and what every material on it is.
load(id) -> dict(parts=[...], wheels={FL: (centre, [parts]) ...}, spec). Frame: x forward, y left, z up, metres, tyres on z = 0, origin midway between the axles on the ground."""
import os, re, glob, json, numpy as np, meshlib as M
W = os.path.expanduser("~/scratch/vehicles/"); C9 = W + "carla/out916/CarlaUE4/Content/Carla/Static/"; C = "Car/4Wheeled/"; G = W + "objv/glb/"
# surface classes, shared with web/src/world/vehicles/material.ts
CLS = dict(paint=0, gloss=1, plastic=2, chrome=3, alloy=4, tyre=5, cabin=6, tex=7, reflector=8, red=9, amber=10, plate=11, disc=12, under=13, glass=14, lens=15, tail=16, mirror=17, bulb=18, livery=19)
# what glows: 1 low beam, 2 daytime / position light, 3 tail, 4 brake, 5 turn left, 6 turn right, 7 reverse, 8 fog
# ---------------------------------------------------------------- material tables of the donors: name pattern -> class, colour (linear), light
RAZ = [("varnish", "paint", None), ("black_plastic", "plastic", (.026, .026, .027)), ("wheel_rubber", "tyre", (.02, .02, .02)), ("metal_dark", "disc", (.3, .3, .3)), ("brakes", "plastic", (.05, .05, .052)), ("chrome", "chrome", (.72, .72, .73)), ("metal", "alloy", (.5, .5, .51)),
       ("brakelights_red", "red", (.32, .006, .005), 3), ("back_blinkers", "amber", (.5, .16, .01), 5), ("blinker_lamps", "amber", (.55, .2, .015), 5), ("front_lamps", "bulb", (.75, .75, .75), 1), ("rearlights_white", "bulb", (.7, .7, .7), 7), ("mirror", "mirror", (.8, .8, .8)),
       ("sits_leather", "cabin", (.035, .034, .033)), ("panel", "cabin", (.022, .022, .022)), ("interior", "cabin", (.16, .155, .145)), ("glass", "glass", None)]
MAL = [("malibupaint", "paint", None), ("malibuchrome", "chrome", (.7, .7, .71)), ("blackmetal", "plastic", (.02, .02, .021)), ("malibured", "red", (.32, .006, .005), 3), ("malibu_rim", "alloy", (.5, .5, .5)), ("orange", "amber", (.55, .2, .015), 5), ("tled", "red", (.4, .008, .006), 3), ("leather", "cabin", (.032, .031, .03)), ("glass", "glass", None), ("white", "alloy", (.52, .52, .53)), ("tyre", "tyre", (.02, .02, .02)), ("material", "bulb", (.75, .75, .75), 1)]
QUE = [("questTLED", "red", (.4, .008, .006), 3), ("questTL", "red", (.32, .006, .005), 3), ("questLEDR", "red", (.35, .006, .005), 4), ("questLED", "bulb", (.75, .75, .75), 1), ("questtex", "tex", None), ("blackmetal", "plastic", (.02, .02, .021)), ("chrome", "chrome", (.7, .7, .71)), ("glass", "glass", None), ("leather", "cabin", (.09, .083, .072)), ("tire", "tyre", (.02, .02, .02)), ("quest", "paint", None)]
MZ3 = [("Clearcoat", "paint", None), ("Metallic_Black", "gloss", (.012, .012, .013)), ("Specularless", "under", (.012, .012, .012)), ("Black_Diffuse", "plastic", (.02, .02, .02)), ("Windows", "glass", None), ("Side_Mirrors", "mirror", (.8, .8, .8)), ("Alloy", "alloy", (.5, .5, .51)), ("Chrome_Red", "red", (.32, .006, .005), 3), ("Grill", "plastic", (.014, .014, .014)), ("Chrome", "chrome", (.72, .72, .73)), ("Tires", "tyre", (.02, .02, .02))]
CAR = [("licen", "plate", None), ("glass", "glass", None), ("light", "light", None), ("bodyw|carexterior|paint", "paint", None), ("worldgrid", "light", None), ("", "tex", None)]
FLEET = {
    # id: files, length (and wheelbase when the donor's is off), texture layers by donor material
    "tucson": dict(kind="crossover", glb=G + "7674a3bd.glb", unit=.01, mats=RAZ, L=4.475, seats=.14),
    "q7": dict(kind="suv", glb=G + "65917c52.glb", unit=.01, mats=RAZ, L=5.05),
    "countryman": dict(kind="crossover", glb=G + "8d5fd459.glb", unit=.01, mats=RAZ, L=4.30),
    "ducato": dict(kind="van", glb=G + "8a651ad1.glb", unit=.01, mats=RAZ, L=4.97),
    "malibu": dict(kind="sedan", glb=G + "55aa8011.glb", unit=.902, mats=MAL, L=4.93, drop=r"wheel\.001"),
    "quest": dict(kind="minivan", glb=G + "6423cdbd.glb", unit=1.289, stretch=1.04, mats=QUE, L=5.05),
    "mazda3": dict(kind="compact", glb=G + "87208c27.glb", unit=1.0, mats=MZ3, L=4.65),
    "mkz": dict(kind="sedan", carla=dict(sk=C + "LincolnMKZ2020/SK_Lincoln_MKZ2020.glb", doors=C + "LincolnMKZ2020/SM_LincolnDoor_*.glb", glass=C + "LincolnMKZ2020/Glass/*Ext1.glb", lights=C + "LincolnMKZ2020/SM_Lincolnv1_lights.glb"), L=4.90, tex=[("", "mkz", "M_Interior_Lincoln")]),
    "charger": dict(kind="fullsize", carla=dict(sk=C + "DodgeCharger2020/SK_Charger2020.glb", doors=C + "DodgeCharger2020/Charger2020_door/*.glb", glass=C + "DodgeCharger2020/Charger2020_Glass/*Ext1*.glb", glass2=C + "DodgeCharger2020/Charger2020_Glass/SM_Charger2020_Glass1.glb", lights=C + "DodgeCharger2020/SM_Lights_Charger2020.glb"), L=5.03, tex=[("", "charger", "T_Interior__DodgeCharger")]),
    "patrol": dict(kind="fullsuv", carla=dict(sk=C + "NissanPatrol2021/SM_NissanPatrol2021.glb", doors=C + "NissanPatrol2021/SM_Door??_*.glb", glass=C + "NissanPatrol2021/Glasses/*Ext1*.glb", lights=C + "NissanPatrol2021/Lights/SM_lights_Patrol2021.glb"), scale=.945, L=5.26, tex=[("", "patrol", "T_Interior_NissanPatrol2021")]),
    "crown": dict(kind="oldsedan", carla=dict(sk=C + "Ford_Crown/SK_Ford_Crown.glb", doors=C + "Ford_Crown/SM_Ford_CrownDoor*.glb", glass=C + "Ford_Crown/Glasses/*xt1.glb", lights=C + "Ford_Crown/SM_Lights_Ford_Crown.glb"), L=5.37, tex=[("", "crown", "T_Details_FordCrown")]),
    "sprinter": dict(kind="van", carla=dict(sk="Truck/Sprinter/SK_Sprinter.glb", doors="Truck/Sprinter/SM_Sprinter_Door?.glb", glass="Truck/Sprinter/*Ext1*.glb", lights="Truck/Sprinter/SM_Sprinter_Lights.glb"), L=5.91, tex=[("Details2", "sprinter2", "T_Details2_Sprinter"), ("", "sprinter1", "T_Details_Sprinter")]),
}
ROT = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.]])                                                   # Sketchfab donors look along -y
def classify(p, table):
    n = p["mat"]
    for row in table:
        if re.search(row[0], n, re.I): return row[1], row[2], (row[3] if len(row) > 3 else 0)
    raise SystemExit("no class for " + n)
def dress(p, cls, col, light, layer=255):
    k = len(p["pos"]); p["cls"] = np.full(k, CLS[cls], np.uint8); p["col"] = np.tile(np.asarray(col if col is not None else (1, 1, 1), float), (k, 1)); p["light"] = np.full(k, light, np.uint8); p["layer"] = np.full(k, layer, np.uint8); p.pop("joint", None); return p
def sides(p):
    """turn signals know their side; low glass is a lamp cover, not a window"""
    return p
def door_bone(name, bones, pos):
    f = os.path.splitext(os.path.basename(name))[0].lower()
    if abs(pos[:, 1].mean()) > .45: return np.zeros(3)
    left = bool(re.search(r"door_?(f|r|front_|back_|rear_)?l(?![a-z])|_l(_|$)|_(fl|rl|lf|lr)(_|$)|doorl", f)); rear = bool(re.search(r"rear|back|door_?r[lr](_|$)|_(rl|rr|lr|rr)(_|$)", f))
    c = [n for n in bones if "door" in n.lower() and (("left" in n.lower()) or n.lower().endswith("l")) == left]; c = [n for n in c if (("rear" in n.lower()) or n.lower().endswith(("rl", "rr"))) == rear] or c
    return bones[c[0]]
LAYERS = []
def layer(spec, mat):
    for pat, name, tex in spec.get("tex", []):
        if re.search(pat, mat, re.I):
            if name not in [l[0] for l in LAYERS]: LAYERS.append((name, tex))
            return [l[0] for l in LAYERS].index(name)
    return 255
def load(cid):
    s = FLEET[cid]; body, wheels = [], {}
    if "carla" in s:
        c = s["carla"]; ps, bones, _ = M.read_glb(C9 + c["sk"])
        for p in ps:
            j = p.pop("joint"); w = np.array(["wheel" in str(x).lower() for x in j]); tw = w[p["tri"]].all(1)
            for wn in sorted(set(j[w])):
                q = M.sub(dict(p), (j[p["tri"]] == wn).all(1)); n = wn.lower(); k = ("F" if "front" in n else "R") + ("L" if "left" in n else "R"); wheels.setdefault(k, [bones[wn].copy(), []])[1].append(q)
            if (~tw).any(): body.append(M.sub(p, ~tw))
        for f in sorted(glob.glob(C9 + c["doors"])):
            if re.search(r"glass|_ext|_int|light", os.path.basename(f).lower()): continue
            for p in M.read_glb(f)[0]: body.append(M.shift(p, door_bone(f, bones, p["pos"])))
        for g in [c.get("glass"), c.get("glass2")]:
            for f in sorted(glob.glob(C9 + g)) if g else []:
                for p in M.read_glb(f)[0]: body.append(M.shift(p, door_bone(f, bones, p["pos"])))
        if c.get("lights"):
            for p in M.read_glb(C9 + c["lights"])[0]: p["mat"] = "light"; body.append(p)
        table = CAR; sc = s.get("scale", 1.0); A = np.diag([sc] * 3)
        for p in body + [q for _, l in wheels.values() for q in l]: p["pos"] = p["pos"] @ A.T; dress(p, *classify(p, table), layer=layer(s, p["mat"]) if classify(p, table)[0] == "tex" else 255)
        for v in wheels.values(): v[0] = v[0] * sc
    else:
        ps, _, _ = M.read_glb(s["glb"]); u = s["unit"]; st = s.get("stretch", 1.0)
        for p in ps:
            if s.get("drop") and re.search(s["drop"], p["node"]): continue
            p["pos"] = p["pos"] @ ROT.T * u; p["nrm"] = p["nrm"] @ ROT.T; m = re.search(r"(front|rear)[ _](left|right)[ _]wheel|_(F|B|R)(L|R)_wheel|Whl\.(\d+)", p["node"]); dress(p, *classify(p, s["mats"]))
            if m:
                c = (p["pos"].min(0) + p["pos"].max(0)) / 2; k = ("F" if c[0] > 0 else "R") + ("L" if c[1] > 0 else "R"); wheels.setdefault(k, [None, []])[1].append(p)
            else: body.append(p)
        for v in wheels.values(): lo, hi = M.bounds([p for p in v[1] if (p["cls"] == CLS["tyre"]).all()] or v[1]); v[0] = (lo + hi) / 2
        if st != 1:
            for p in body: p["pos"] = p["pos"] * [st, 1, 1]
            for v in wheels.values():
                n = v[0] * [st, 1, 1]
                for p in v[1]: p["pos"] = p["pos"] - v[0] + n
                v[0] = n
    # stand it on the ground, origin midway between the axles
    ty = min(p["pos"][:, 2].min() for v in wheels.values() for p in v[1]); mid = (np.mean([wheels[k][0][0] for k in ("FL", "FR")]) + np.mean([wheels[k][0][0] for k in ("RL", "RR")])) / 2; my = np.mean([v[0][1] for v in wheels.values()]); o = np.array([mid, my, ty])
    for p in body + [q for v in wheels.values() for q in v[1]]: p["pos"] = p["pos"] - o
    for v in wheels.values(): v[0] = v[0] - o
    for p in body + [q for v in wheels.values() for q in v[1]]:                                         # blinkers: left or right
        t = p["light"] == 5; p["light"][t & (p["pos"][:, 1] < 0)] = 6
    return dict(id=cid, parts=body, wheels=wheels, spec=s)
if __name__ == "__main__":
    import sys
    for cid in sys.argv[1:] or FLEET:
        v = load(cid); lo, hi = M.bounds(v["parts"]); wb = v["wheels"]["FL"][0][0] - v["wheels"]["RL"][0][0]; r = (M.bounds(v["wheels"]["FL"][1])[1] - M.bounds(v["wheels"]["FL"][1])[0])
        print("%-11s L %.2f W %.2f H %.2f wb %.2f track %.2f tyre d %.2f w %.2f body %d wheel %d" % (cid, hi[0] - lo[0], hi[1] - lo[1], hi[2], wb, v["wheels"]["FL"][0][1] - v["wheels"]["FR"][0][1], r[2], r[1], sum(len(p["tri"]) for p in v["parts"]), sum(len(p["tri"]) for p in v["wheels"]["FL"][1])), "zmin %.2f" % lo[2])
