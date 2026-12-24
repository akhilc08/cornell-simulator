"""Clean valley models -> the runtime file of the town.   $GEO geo/buildings/town_pack.py
Reads ~/data/buildings/valley.jsonl, writes web/public/gen/town/{town.json, town.bin} (deflate, a stream of int16; the reader is web/src/world/town/build.ts, keep both in step).
Building: x y (5 cm from the tile's corner) z (5 cm) rot (1e-4 rad) use storeys seed skin windows wallRGB trimRGB roofRGB flatRGB (rgb555, sRGB) lit(%) nf nw nb nd np
face: flat nv nt, nv x (u v h cm), nt x 3 | wall: a.u a.v b.u b.v kind base0 base1 eave n, n x (s h) | box: u0 u1 v0 v1 z0 z1 kind | dormer: u v dir w depth base eave top kind | porch: u0 u1 v0 v1 dir high low"""
import os, sys, json, math, zlib, collections, numpy as np, bmodel as bm
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../web/public/gen/town"); T = 1000
USE = ["house", "garage", "shed", "apartments", "mixed", "shop", "office", "hotel", "fraternity", "dorm", "hall", "school", "church", "civic", "industrial", "parking", "barn", "greenhouse", "canopy", "tank", "ruin"]
# skins: 0 clapboard 1 brick 2 stucco, precast 3 metal sheet 4 boards 5 stone 6 glasshouse
# windows: 0 none 1 house sashes 2 flats 3 office bands 4 shopfront below, sashes above 5 workshop 6 garage doors 7 church 8 mobile home
HOUSE = [("e6e3da", 26), ("e2d9c2", 11), ("cbbb9b", 9), ("c3c6c5", 11), ("9b9fa0", 8), ("8c9da9", 6), ("a2a98f", 5), ("e2d3a0", 6), ("d6bd78", 2), ("79614f", 5), ("594738", 3), ("853a2f", 3), ("47586a", 2), ("4d5c4b", 2), ("b7c7cf", 3), ("c3ccb6", 2), ("6d7276", 3), ("b08d6d", 2)]
BRICK = [("8c5140", 6), ("9c6049", 4), ("7a4638", 3), ("a9795a", 2), ("b89c7c", 2), ("6a4a40", 1)]
PALE = [("cfc6b4", 5), ("bdb6a8", 4), ("d9d4c8", 4), ("a9a59c", 3), ("b7a58a", 3), ("8f8b84", 2)]
SHEET = [("d8d8d2", 5), ("b9bcb8", 4), ("c9bfa6", 3), ("8d9aa3", 2), ("6f7a72", 1), ("a7a39a", 2)]
def pick(L, r):
    t = r*sum(w for _, w in L)
    for c, w in L:
        t -= w
        if t <= 0: return c
    return L[-1][0]
def h01(s, k=0):
    import hashlib
    return int(hashlib.md5(f"{s}:{k}".encode()).hexdigest()[:8], 16)/2**32
def hexrgb(h): return [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
def srgb(c): return [12.92*x if x <= .0031308 else 1.055*x**(1/2.4)-.055 for x in c]
def r555(c): return int(round(min(1, max(0, c[0]))*31))*1024+int(round(min(1, max(0, c[1]))*31))*32+int(round(min(1, max(0, c[2]))*31))
def roofcol(m, flat):
    r = m["roofing"]; c = r["flat_tint"] if flat else r["tint"]; k = h01(m["id"], 7)
    if r["src"] != "aerial" or c in ([.5, .5, .5], [.45, .45, .45]): c = [.42, .42, .41] if flat and k > .5 else [.08, .08, .08] if flat else [[.075, .075, .078], [.11, .1, .09], [.13, .125, .12], [.09, .065, .05], [.17, .165, .155]][int(k*5)]
    return srgb(c)
def dress(m):
    """skin, window kind, colours and how many windows are lit in the evening"""
    u, a, i, y = m["use"], m["area"], m["id"], m["year"] or 0; r = lambda k: h01(i, k); wobble = lambda c: [min(1, max(0, x*(.94+.12*r(20)))) for x in c]; trim = "ebe9e2" if r(3) < .8 else "4a443e" if r(3) < .9 else "b9b4a6"
    if u in ("house", "fraternity", "dorm"):
        if m["style"] == "Manufd housing" or m.get("mobile"): return 0, 8, wobble(hexrgb(pick([("e3e0d6", 5), ("d8cdb6", 3), ("bfc6c4", 2), ("b9a98c", 2)], r(1)))), hexrgb("e8e6df"), 34
        if y > 1900 and r(2) < .1 or u == "fraternity" and r(2) < .5: return 1, 1, wobble(hexrgb(pick(BRICK, r(1)))), hexrgb(trim), 38
        return 0, 1, wobble(hexrgb(pick(HOUSE, r(1)))), hexrgb(trim), 38
    if u in ("garage", "shed"): return 0, 6 if u == "garage" else 0, wobble(hexrgb(pick(HOUSE, r(1)))), hexrgb(trim), 4
    if u in ("apartments", "hotel"): return (0 if r(2) < .45 and m["storeys"] < 4 else 1 if r(2) < .75 else 2), 2, wobble(hexrgb(pick(BRICK if r(2) >= .45 and r(2) < .75 else PALE if r(2) >= .75 else HOUSE, r(1)))), hexrgb(trim), 48
    if u == "mixed": return 1 if r(2) < .7 else 2, 4, wobble(hexrgb(pick(BRICK if r(2) < .7 else PALE, r(1)))), hexrgb("cfc8b8"), 45
    if u == "shop": return (2 if r(2) < .5 else 1 if r(2) < .8 else 0), 4, wobble(hexrgb(pick(PALE if r(2) < .5 else BRICK if r(2) < .8 else HOUSE, r(1)))), hexrgb("d8d4ca"), 60
    if u in ("office", "civic", "hall", "school"): return (1 if r(2) < .6 else 2), 3, wobble(hexrgb(pick(BRICK if r(2) < .6 else PALE, r(1)))), hexrgb("d4d0c6"), 30
    if u == "church": return (0 if r(2) < .5 else 1), 7, wobble(hexrgb("e9e6de" if r(2) < .5 else pick(BRICK, r(1)))), hexrgb("e9e6de"), 12
    if u == "barn": return 4, 0, wobble(hexrgb(pick([("7d3128", 5), ("d9d6cc", 3), ("8c7f70", 3), ("5e5348", 2)], r(1)))), hexrgb("e2e0d8"), 2
    if u == "industrial": return 3 if r(2) < .7 else 1, 5, wobble(hexrgb(pick(SHEET if r(2) < .7 else BRICK, r(1)))), hexrgb("c8c8c2"), 14
    if u == "parking": return 2, 0, wobble(hexrgb("a8a398")), hexrgb("a8a398"), 0
    if u == "greenhouse": return 6, 0, hexrgb("cfd8d4"), hexrgb("d8dcd8"), 6
    return 3, 0, wobble(hexrgb(pick(SHEET, r(1)))), hexrgb("c8c8c2"), 0
def evening(m, lit):
    """share of windows lit: a third of the homes are dark, some have every lamp on"""
    r = h01(m["id"], 31); return int(min(90, lit*(.05 if r < .3 else .55+1.1*(r-.3)))) if m["use"] in ("house", "fraternity", "garage", "shed", "church", "industrial") else int(min(90, lit*(.5+.9*r)))
def cm(x): return int(np.clip(round(float(x)*100), -32767, 32767))
D4 = {(1, 0): 0, (0, 1): 1, (-1, 0): 2, (0, -1): 3}
def d4(o): return D4[(int(round(o[0])), int(round(o[1])))]
def pack(m, ix, iy):
    o = m["origin"]; skin, win, wc, tc, lit = dress(m); a = [int(round((o[0]-ix*T)*20)), int(round((o[1]-iy*T)*20)), int(round(o[2]*20)), int(round((m["rot"]+math.pi) % (2*math.pi)*1e4-math.pi*1e4)), USE.index(m["use"]), int(min(40, max(1, round(m["storeys"])))), int(h01(m["id"], 9)*32000), skin, win, r555(wc), r555(tc), r555(roofcol(m, False)), r555(roofcol(m, True)), evening(m, lit)]
    F = []; tri = 0
    for f in m["roof"]:
        A, t = bm.tri2d([f["poly"], *(f.get("holes") or [])])
        if not len(t) or len(A) > 4000: continue
        h = A@f["plane"][:2]+f["plane"][2]; F += [int(f["flat"]), len(A), len(t)]+[cm(x) for p, z in zip(A, h) for x in (*p, z)]+[int(x) for x in t.ravel()]; tri += len(t); a_ = 1
    nf = sum(1 for f in m["roof"] if len(bm.tri2d([f["poly"], *(f.get("holes") or [])])[1])); W = []; nw = 0
    for w in m["walls"]:
        P = w["poly"]; nb = w["nb"]; bot, top = P[:nb], P[nb:][::-1]
        if w["len"] < .25 or len(top) < 2 or w["top"]-w["low"] < .25: continue
        W += [cm(x) for x in (*w["a"], *w["b"])]+[0 if w["kind"] == "outer" else 1, cm(bot[0][1]), cm(bot[-1][1]), cm(w["eave"]), len(top)]+[cm(x) for p in top for x in p]; nw += 1; tri += 2*(len(top)-1)
    X = []; nb = 0
    for c in m["chimneys"]: u, v = c["at"]; X += [cm(x) for x in (u-c["w"]/2, u+c["w"]/2, v-c["d"]/2, v+c["d"]/2, c["base"]-.7, c["top"])]+[0]; nb += 1
    for p in m["plant"]: X += [cm(x) for x in (*p["rect"], p["base"], p["top"])]+[1]; nb += 1
    Dm = []
    for d in m["dormers"]: Dm += [cm(d["at"][0]), cm(d["at"][1]), d4(d["out"])]+[cm(x) for x in (d["w"], d["depth"], d["base"], d["eave"], d["top"])]+[0 if d["kind"] == "shed" else 1]
    Po = []
    for p in m["porches"]: Po += [cm(x) for x in p["rect"]]+[d4(p["out"]), cm(p["high"]), cm(p["low"])]
    return a+[nf, nw, nb, len(m["dormers"]), len(m["porches"])]+F+W+X+Dm+Po, tri+nb*10+len(m["dormers"])*6+len(m["porches"])*10
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); G = collections.defaultdict(list); n = 0; mobile = {b["id"] for b in json.load(open(os.path.expanduser("~/scratch/buildings/footprints.json"))) if b["tags"].get("building") == "static_caravan"}
    for l in open(f"{bm.ROOT}/valley.jsonl"):
        m = json.loads(l); m["mobile"] = m["id"] in mobile
        if m["roof"] and m["walls"]: G[(math.floor(m["origin"][0]/T), math.floor(m["origin"][1]/T))].append(m); n += 1
    S = []; tiles = []; tris = 0; uses = collections.Counter()
    for (ix, iy), L in sorted(G.items()):
        s = len(S); t = 0; zs = [m["origin"][2] for m in L]
        for m in L: a, k = pack(m, ix, iy); S += a; t += k; uses[m["use"]] += 1
        tiles.append(dict(x=ix*T, y=iy*T, n=len(L), at=s, len=len(S)-s, tri=t, z0=round(min(zs), 1), z1=round(max(z+m["top"] for z, m in zip(zs, L)), 1))); tris += t
    b = np.array(S, "<i2").tobytes(); z = zlib.compress(b, 9); open(f"{OUT}/town.bin.tmp", "wb").write(z); os.replace(f"{OUT}/town.bin.tmp", f"{OUT}/town.bin"); json.dump(dict(version=1, tile=T, count=n, triangles=tris, tiles=tiles), open(f"{OUT}/town.json", "w"), separators=(",", ":")); print(n, "buildings", len(tiles), "tiles", tris, "triangles", round(len(b)/1e6, 2), "MB raw", round(len(z)/1e6, 2), "MB packed", uses.most_common(8))
