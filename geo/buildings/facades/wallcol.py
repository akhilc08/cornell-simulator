"""The colours read by colour.py, turned into something one can paint or build with."""
import json, os, numpy as np
from parts import MAT, lin
_W = None
def table():
    global _W
    if _W is None:
        try: _W = json.load(open(os.path.expanduser("~/scratch/facades/walls.json")))
        except Exception: _W = {}
    return _W
def get(m, conf=.3):
    """(linear rgb, confidence) or None"""
    r = table().get(m["id"]); return (np.array(r["rgb"]), r["conf"]) if r and r["conf"] >= conf and r["spread"] < .45 else None
SRGB = lambda c: np.clip(np.asarray(c, float), 0, 1)**(1/2.2)
def dist(a, b): a, b = np.log(np.asarray(a)+.02), np.log(np.asarray(b)+.02); d = a-b; g = d.mean(); return abs(g)*.8+1.6*np.abs(d-g).max()          # hue counts for more than brightness: shade is uncertain
def paint(c, rng):
    """measured colour, pulled a little towards real paint, never garish"""
    from houses import PAINT
    rgb = np.clip(c[0], .02, .78); P = [np.array(lin(p[0])) for p in PAINT]; q = P[int(np.argmin([dist(rgb, p) for p in P]))]; m = np.exp(.62*np.log(rgb)+.38*np.log(q)); g = m.mean(); sat = (m.max()-m.min())/max(.02, m.max()); lim = .55 if g > .25 else .72; m = g+(m-g)*min(1, lim/max(sat, .01)); return tuple(float(x) for x in np.clip(m, .025, .76))
def brick(c): r, g, b = c; return r > 1.55*g and r > 1.9*b and .05 < (r+g+b)/3 < .24
BR = {"old": ("brick_red_old", "brick_brown", "brick_orange", "brick_buff"), "new": ("brick_red_new", "brick_brown", "brick_orange", "brick_buff")}
def fit(name, rgb, lo=.78, hi=1.2):
    a = np.array(MAT[name]["albedo"]); t = np.clip(np.asarray(rgb)/a, lo, hi); return (name, tuple(float(x) for x in t))
def nearest_brick(c, old): q = BR["old" if old else "new"]; n = min(q, key=lambda n: dist(c, MAT[n]["albedo"])); return fit(n, c, .85, 1.15)
CAND = {"old": [("brick_red_old", 0), ("brick_buff", .05), ("brick_brown", .15), ("brick_orange", .15), ("brick_painted", .3), ("stucco", .35)], "mid": [("brick_red_new", 0), ("brick_buff", 0), ("brick_brown", .05), ("brick_orange", .1), ("concrete_precast", .1), ("limestone_panel", .15), ("concrete_block", .3), ("stucco", .4)], "new": [("brick_red_new", 0), ("brick_brown", .05), ("brick_buff", .05), ("brick_orange", .05), ("stucco", .12), ("metal_panel_grey", .2), ("concrete_precast", .2)],
        "stone": [("llenroc_ashlar", 0), ("llenroc_rockface", .05), ("limestone_ashlar", .1), ("brick_red_old", .2), ("sandstone_buff_ashlar", .2)], "tudor": [("stucco", 0), ("brick_red_old", .1), ("llenroc_ashlar", .15)], "shed": [("metal_panel_light", 0), ("concrete_block", .1), ("brick_red_new", .2)]}
def wall(m, era):
    """best material for a measured wall, or None"""
    c = get(m, .35)
    if c is None: return None
    rgb = c[0]; best = None
    for n, pen in CAND[era]:
        t = MAT[n]["tint"]; a = np.array(MAT[n]["albedo"]); k = np.clip(rgb/a, 0, 1) if t else np.clip(rgb/a, .8, 1.2); d = dist(rgb, a*k)+pen
        if best is None or d < best[0]: best = (d, n, tuple(float(x) for x in k))
    return (best[1], best[2]) if best[0] < 1.6 else None
