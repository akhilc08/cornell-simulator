"""Standalone parts: columns, entablatures, pediments, steps, balustrades, buttresses, battlements, chimneys, finials, clocks, lettering, vaults, bays, roof plant.
Most are methods: b.column(...), wall.buttress(...). Frames in a wall: x right, y up, z out. Plan frames: x right, y into the wall, z up."""
import math, os
import numpy as np
import shapely
from shapely.geometry import MultiPolygon, Polygon, box as sbox
from .core import *
from .core import seg, seg_normals
from .building import Building, Mass, Wall, spread
from . import profiles as pf
from .openings import rock, tone, voussoirs


def plan(w, u=0, v=0, out=0):
    """Frame on a wall with z up: x right, y into the wall. Coursed materials keep level beds in it."""
    p = w.xy(u, out); return Frame((*p, v), (*w.d, 0), (*(-w.n), 0))
Wall.plan = plan


def block(g, shape, w, h, d, mat, tint=None):
    side = Frame((0, 0, 0), (0, 0, 1), (0, 1, 0))
    if shape == 'box': g.box(-w / 2, w / 2, 0, h, -.03, d, mat, skip='d', tint=tint, bevel=.006)
    elif shape == 'modillion': g.plate(arr([(0, h * .1), (d * .3, 0), (d * .55, h * .28), (d * .8, h * .45), (d, h * .5), (d, h), (0, h)]), -w / 2, w / 2, mat, F=side, back=True, smooth=50, tint=tint, bevel=.008)
    elif shape == 'bracket': g.plate(np.concatenate([[(0, 0), (d * .16, 0), (d * .24, h * .1)], pf.curve((d * .24, h * .12), (d * .8, h * .62), -.42, 6), pf.curve((d * .86, h * .64), (d, h * .84), .4, 4), [(d, h), (0, h)]]), -w / 2, w / 2, mat, F=side, back=True, smooth=45, tint=tint, bevel=.01)
    elif shape == 'corbel': g.plate(np.concatenate([[(0, 0), (d * .2, 0)], pf.curve((d * .2, 0), (d, h * .62), .35, 5)[1:], [(d, h), (0, h)]]), -w / 2, w / 2, mat, F=side, back=True, smooth=45, tint=tint, bevel=.008)
    else: raise KeyError(shape)


# ------------------------------------------------------------------ columns
def shaft(g, r0, r1, z0, z1, mat, F, flutes=0, fillet=.22, n=None, tint=None, entasis=.025):
    """Tapering shaft, a little swollen a third of the way up."""
    if g.lod: g.lathe([(r0, z0), (r1, z1)], mat, F, seg_=[0, 12, 6][g.lod], bevel=0, tint=tint); return
    T = np.linspace(0, 1, 9); per = 5; k = flutes * per if flutes else n or int(clamp(16 + r0 * 40, 14, 40)); th = np.arange(k) * TAU / k; q = np.ones(k)
    if flutes: s = np.arange(k) % per / per; a = np.clip((s - fillet / 2) / (1 - fillet), 0, 1); q = 1 - .085 * np.sin(math.pi * a) ** .7 * (s > 0)
    R = [np.stack([(r0 + (r1 - r0) * t ** 1.35 + entasis * r0 * math.sin(math.pi * min(1, t * 1.25))) * (q if .02 < t < .98 or not flutes else np.maximum(q, .97)) * np.cos(th), (r0 + (r1 - r0) * t ** 1.35 + entasis * r0 * math.sin(math.pi * min(1, t * 1.25))) * (q if .02 < t < .98 or not flutes else np.maximum(q, .97)) * np.sin(th), np.full(k, z0 + (z1 - z0) * t)], 1) for t in T]; g.skin(R, mat, F, tint=tint)


def leaf_(g, F, w, h, curl, mat, tint=None, n=5):
    """Acanthus-like leaf standing against a bell: x across, y up, z out."""
    m = 7; T = np.linspace(0, 1, m); X = np.linspace(-1, 1, n); P = []
    for t in T:
        lob = 1 + .12 * math.sin(t * math.pi * 5); wd = w / 2 * (math.sin(math.pi * min(1, .28 + t * .72)) ** .6) * lob * (1 - .25 * t); y = h * (t if t < .82 else .82 + (t - .82) * .15); z = .02 + curl * (t ** 3) + (.0 if t < .82 else curl * .25)
        P.append([(x * wd, y - abs(x) * h * .05, z + (1 - x * x) * w * .10 - (abs(x) > .9) * .004) for x in X])
    P = arr(P); B = P - [0, 0, .014]; q = np.concatenate([P, B[:, ::-1]], 1); g.skin(q, mat, F, tint=tint)


def volute(g, F, r, d, mat, tint=None):
    """Scroll seen from z+: a coiled roll on a drum of depth d."""
    t = np.linspace(0, TAU * 2.25, 34); rr = r * np.exp(-t * .155); P = np.stack([rr * np.sin(t), rr * np.cos(t), np.full(len(t), d)], 1); g.lathe([(0, 0), (r * .98, 0), (r * .98, d - .004), (0, d - .004)], mat, F, seg_=20, bevel=.004, tint=tint); g.tube(P, r * .1, mat, F, n=5, tint=tint); g.ball((0, 0, d), r * .17, mat, F, n=8, tint=tint)


def capital(g, order, r, z, mat, F, tint=None):
    """Capital on a shaft of radius r at height z. Returns its height."""
    d = 2 * r; f = F.at(0, 0, z); hs = {'tuscan': .5, 'doric': .5, 'ionic': .5, 'corinthian': 1.2, 'romanesque': .85, 'cushion': .8}[order] * d
    if g.lod: W = {'corinthian': 1.35, 'romanesque': 1.5, 'cushion': 1.45}.get(order, 1.3) * r; g.lathe([(r, 0), (W * .9, hs * .8)], mat, f, seg_=8, bevel=0, tint=tint); g.box(-W, W, -W, W, hs * .78, hs, mat, F=f, skip='', tint=tint); return hs
    if order in ('tuscan', 'doric'):
        g.lathe(np.concatenate([[(r * .98, 0), (r * 1.06, hs * .02), (r * 1.06, hs * .08), (r, hs * .1), (r, hs * .34), (r * 1.08, hs * .36), (r * 1.08, hs * .4)], pf.curve((r * 1.1, hs * .42), (r * 1.38, hs * .66), .3, 6)]), mat, f, bevel=.004, tint=tint); W = r * 1.45; g.box(-W, W, -W, W, hs * .66, hs, mat, F=f, tint=tint); return hs
    if order == 'ionic':
        g.lathe(np.concatenate([[(r, 0), (r * 1.05, hs * .04), (r * 1.05, hs * .12)], pf.curve((r * 1.05, hs * .14), (r * 1.32, hs * .5), .32, 6), [(r * .9, hs * .55)]]), mat, f, bevel=.003, tint=tint); q = .56 * d * .92; v = hs * .5
        for sg in (-1, 1): G = f * (Frame((0, -r * 1.06, hs * .52), (1, 0, 0), (0, 0, 1)) if sg < 0 else Frame((0, r * 1.06, hs * .52), (-1, 0, 0), (0, 0, 1))); [volute(g, G.at(k * q, 0, 0), v, .05, mat, tint) for k in (-1, 1)]; g.box(-q, q, v * .28, v * .98, -.06, .035, mat, F=G, bevel=.008, tint=tint)
        for k in (-1, 1): g.tube([(k * q, -r * 1.05, hs * .52), (k * q, -r * .3, hs * .5), (k * q, r * .3, hs * .5), (k * q, r * 1.05, hs * .52)], v * .78, mat, f, n=12, tint=tint)
        W = r * 1.36; g.box(-W, W, -W, W, hs * .88, hs, mat, F=f, tint=tint); return hs
    if order == 'corinthian':
        g.lathe(np.concatenate([[(r, 0), (r * 1.08, hs * .01), (r * 1.08, hs * .05), (r * .98, hs * .06)], pf.curve((r * .98, hs * .08), (r * 1.3, hs * .86), -.12, 6)]), mat, f, bevel=.003, tint=tint)
        for tier, (y, H, c, off) in enumerate(((.05, .42, .34, 0), (.1, .68, .42, .5))):
            for i in range(8): a = 360 * (i + off) / 8; leaf_(g, f.turn(a) * Frame((r * 1.0, 0, hs * y), (0, 1, 0), (0, 0, 1)), r * .82, hs * H, r * c, mat, tint)
        for i in range(4): a = 45 + 90 * i; f2 = f.turn(a); g.tube([(r * 1.02, 0, hs * .5), (r * 1.2, 0, hs * .72), (r * 1.55, 0, hs * .86), (r * 1.66, 0, hs * .8), (r * 1.6, 0, hs * .73), (r * 1.52, 0, hs * .77)], r * .09, mat, f2, n=6, tint=tint)
        W = r * 1.5; A = np.concatenate([[q @ arr([[math.cos(k), math.sin(k)], [-math.sin(k), math.cos(k)]]) for q in pf.curve((W, -W * .92), (W, W * .92), -.11, 6)] for k in np.arange(4) * math.pi / 2]); g.prism(A, hs * .88, hs, mat, F=f, bottom=True, tint=tint, smooth=30); return hs
    # romanesque: round to square, a wreath of thick leaves, heavy abacus
    k = 24; th = np.arange(k) * TAU / k; R = []
    for t in np.linspace(0, 1, 7): p = 2 + 6 * t ** 1.5; q = r * (1 + .42 * t ** (1.4 if order == 'romanesque' else .6)); s_ = (abs(np.cos(th)) ** p + abs(np.sin(th)) ** p) ** (-1 / p); R.append(np.stack([q * s_ * np.cos(th), q * s_ * np.sin(th), np.full(k, hs * (.08 + .66 * t))], 1))
    g.lathe([(r, 0), (r * 1.13, hs * .015), (r * 1.13, hs * .075), (r, hs * .09)], mat, f, bevel=.004, tint=tint); g.skin(R, mat, f, tint=tint)
    if order == 'romanesque':
        for i in range(8): leaf_(g, f.turn(45 * i) * Frame((r * 1.0, 0, hs * .08), (0, 1, 0), (0, 0, 1)), r * .8, hs * .62, r * (.5 if i % 2 else .32), mat, tint)
    W = r * 1.52; g.box(-W, W, -W, W, hs * .74, hs, mat, F=f, bevel=.012, tint=tint); return hs


def base_(g, order, r, z, mat, F, plinth=True, tint=None):
    f = F.at(0, 0, z); d = 2 * r; h = .5 * d if order != 'doric' else 0
    if not h: return 0
    p = h * .32 if plinth else 0; W = r * 1.4
    if g.lod: g.box(-W, W, -W, W, 0, h, mat, F=f, skip='d', tint=tint); return h
    if plinth: g.box(-W, W, -W, W, 0, p, mat, F=f, skip='d', tint=tint)
    a = h - p; g.lathe(np.concatenate([[(r * 1.3, p)], pf.curve((r * 1.3, p), (r * 1.3, p + a * .36), 1.0, 7), [(r * 1.2, p + a * .4)], pf.curve((r * 1.18, p + a * .42), (r * 1.1, p + a * .64), -.5, 5), [(r * 1.14, p + a * .66)], pf.curve((r * 1.14, p + a * .67), (r * 1.14, p + a * .92), .95, 6), [(r * 1.03, p + a * .95), (r * 1.02, h)]]), mat, f, bevel=.003, tint=tint); return h


def column(b, x=0, y=0, z=0, h=5, d=.6, order='tuscan', flutes=None, mat=None, F=None, base=True, tint=None, g=None, top=.84, plinth=True):
    """Column with entasis, standing at (x, y, z). h includes base and capital. flutes: None = by order (doric 20, ionic and corinthian 24)."""
    host = g or b.g; m = mat or b.sty['trim']; fl = {'doric': 20, 'ionic': 24, 'corinthian': 24}.get(order, 0) if flutes is None else flutes
    def make(p): r = d / 2; q = base_(p, order, r, 0, m, WORLD, plinth, tint) if base else 0; H = {'tuscan': .5, 'doric': .5, 'ionic': .5, 'corinthian': 1.2, 'romanesque': .85, 'cushion': .8}[order] * d * top; shaft(p, r, r * top, q, h - H, m, WORLD, fl, .0 if order == 'doric' else .22, tint=tint); capital(p, order, r * top, h - H, m, WORLD, tint)
    host.merge(b.cached(('col', h, d, order, fl, str(m), base, top, plinth), make), (F or WORLD).at(x, y, z)); return b


def entablature(b, path, z, h=1.2, order='tuscan', closed=False, mat=None, out=.0, d=None, text=None):
    """Architrave, frieze and cornice along a line (seen from its right-hand side)."""
    m = mat or b.sty['trim']; a, f, c = h * .3, h * .32, h * .38; g = b.g; o = out
    if b.lod: g.sweep(path, [(o, 0), (o, a + f), (o + c * 1.1, a + f + c * .3), (o + c * 1.1, h), (o - .3, h)], m, z=z, closed=closed); return b
    g.sweep(path, [(o - .02, 0), (o, 0), (o, a * .3), (o + .015, a * .31), (o + .015, a * .62), (o + .03, a * .63), (o + .03, a * .84), *pf.curve((o + .035, a * .86), (o + .07, a * .97), .3, 3), (o + .07, a), (o + .005, a + .004), (o + .005, a + f)], m, z=z, closed=closed)
    P, bl, H = pf.cornice({'corinthian': 'modillion', 'ionic': 'dentil', 'doric': 'dentil'}.get(order, 'classical'), h=c, out=c * 1.05); g.sweep(path, P + [o + .005, 0], m, z=z + a + f, closed=closed); g.sweep(path, [(P[-1, 0] + o, h + .01), (P[-1, 0] + o - .5, h + .06)], 'lead', z=z, closed=closed, bevel=0)
    if bl: bl = dict(bl, out=bl['out'] + o); b.blocks_along(path, closed, z + a + f, m, None, **bl)
    if order == 'doric':
        for p, q in seg(arr(path), closed):
            L = np.linalg.norm(q - p); n = max(1, round(L / (h * .75))); W = Frame.wall(p, q, z + a)
            for u in np.linspace(h * .15, L - h * .15, n + 1): [g.box(u + k * h * .09 - h * .032, u + k * h * .09 + h * .032, .005, f * .9, o, o + .035, m, F=W, skip='d', bevel=.006) for k in (-1, 0, 1)]; g.box(u - h * .15, u + h * .15, f * .9, f, o, o + .045, m, F=W, skip='d', bevel=.004)
    return b


def pediment(b, F, w, h=None, pitch=20, prof=None, mat=None, tympanum=None, recess=.12, thick=.3, solid=True, rake=.45, rake_h=.34):
    """Triangular gable over an entablature. F: wall frame at the middle of its foot, x right, y up, z out. Raking cornice sits on the slopes."""
    h = h or w / 2 * math.tan(rad(pitch)); m = mat or b.sty['trim']; g = b.g; T = arr([(-w / 2, 0), (w / 2, 0), (0, h)]); g.plate(T, -thick, -recess, tympanum or m, F=F, sides=False, back=solid, bevel=0); P = arr([(0, -recess - .02), (0, rake * .15), *pf.curve((rake_h * .1, rake * .2), (rake_h * .3, rake * .7), -.2, 3), (rake_h * .55, rake * .74), (rake_h * .6, rake * .9), (rake_h * .95, rake), (rake_h, rake), (rake_h * 1.05, -thick)])[::-1] if prof is None and b.lod == 0 else arr([(rake_h, -thick), (rake_h, rake), (0, rake * .3), (0, -recess)]) if prof is None else arr(prof)
    g.sweep([(w / 2 + rake * .9, -rake * .9 * h / (w / 2)), (0, h), (-w / 2 - rake * .9, -rake * .9 * h / (w / 2))], P, m, F=F); return b


def pilaster(w, u, width=.6, v0=0, v1=6, out=.12, order='tuscan', mat=None, flutes=0):
    """Flat column against the wall, with base and capital."""
    b = w.b; m = mat or b.sty['trim']; F = w.F.at(u, 0, 0); g = b.g; a, c = width / 2, width * .42; hb, hc = (width * .5, width * (1.1 if order == 'corinthian' else .5)); g.plate(rect(-a, v0 + hb, a, v1 - hc), -.05, out, m, F=F)
    if g.lod == 0 and flutes:
        for x in spread(flutes, width, .06, .06) - a: g.plate(rect(x - .018, v0 + hb + .15, x + .018, v1 - hc - .15), out, out + .012, m, F=F, bevel=.005)
    fr = plan(w, u); P = arr([(0, 0)]); run = [(-a, .05), (-a, -out), (a, -out), (a, .05)]
    for z, pr in ((v0, [(0, 0), (width * .16, 0), (width * .16, hb * .35), *pf.curve((width * .13, hb * .38), (width * .1, hb * .72), .7, 4), (width * .05, hb * .76), (0, hb)]), (v1 - hc, [(0, 0), (.02, 0), (.02, hc * .08), (0, hc * .1), (0, hc * .4), *pf.curve((width * .02, hc * .44), (width * .16, hc * .7), .3, 4), (width * .2, hc * .72), (width * .2, hc), (0, hc)])): g.sweep(run, pr if g.lod == 0 else [(0, 0), (width * .14, 0), (width * .14, hb), (0, hb)], m, F=fr, z=z)
    g.box(-a - width * .2, a + width * .2, -out - width * .2, .02, v1 - .01, v1, m, F=fr, bevel=0) if g.lod == 0 else None; return w
Wall.pilaster = pilaster


# ------------------------------------------------------------------ steps, balustrades, railings
def steps(b, F, width, n, rise=.16, run=.32, mat='granite_grey', cheek=0, cheek_mat=None, landing=0, round_=False, open_=False, cheek_h=.12, walk=True):
    """Flight going down away from a wall. F: plan frame (x right seen from outside, y inwards, z up) with its origin at the top edge of the flight."""
    g = b.g
    if landing: g.box(-width / 2, width / 2, 0, landing, -rise * n - .4, 0, mat, F=F, skip='db')
    if b.lod == 2: g.box(-width / 2, width / 2, -run * n * .5, landing or .3, -rise * n - .3, 0, mat, F=F, skip='db')
    for i in range(n if b.lod < 2 else 0):
        if round_: r = width / 2 + run * i; C = np.concatenate([[(-r, .02)], (circle(0, 0, r, [24, 8, 4][b.lod], 180, 360)), [(r, .02)]]); g.prism(C, -rise * (i + 1) - .03, -rise * i, mat, F=F, smooth=20)
        else: e = .003 * (i % 2); g.box(-width / 2 + e, width / 2 - e, -run * (i + 1) - .02, -run * i + (.03 if i or not landing else 0), -rise * (i + 1) - .06, -rise * i, mat, F=F, skip='db', bevel=.012, tint=tone(g, .05))
    if cheek and b.lod < 2:
        L = run * n; H = rise * n; S = Frame((0, 0, 0), (0, -1, 0), (0, 0, 1))
        for sg in (-1, 1): x = sg * (width / 2 + cheek / 2); Fk = F * Frame((x, 0, 0), (0, -1, 0), (0, 0, 1)); g.plate(arr([(-landing, cheek_h), (0, cheek_h), (L, cheek_h - H), (L + .3, cheek_h - H), (L + .3, -H - .5), (-landing, -H - .5)]), -cheek / 2, cheek / 2, cheek_mat or mat, F=Fk, back=True, bevel=.012)
    if walk:
        P = lambda x, y: tuple(F.p((x, y, 0))[:2])
        if landing: b.walk([P(-width / 2, 0), P(width / 2, 0), P(width / 2, landing), P(-width / 2, landing)], float(F.o[2]))
        if n: ex, ey = F.A[0][:2], F.A[1][:2]; k = rise / run; o = F.o; b.walk([P(-width / 2, -run * n), P(width / 2, -run * n), P(width / 2, 0), P(-width / 2, 0)], [float(ey[0] * k), float(ey[1] * k), float(o[2] - k * (ey @ o[:2]))])
    return b


def wall_steps(w, u, v, width, rise=.16, run=.32, landing=0, **k):
    """Steps from a door sill at height v down to the ground in front of this wall."""
    n = 1
    for _ in range(4): n = max(1, int(round((v - w.b.ground(*w.xy(u, landing + run * n + .2))) / rise)))
    drop = v - w.b.ground(*w.xy(u, landing + run * n + .2)); steps(w.b, plan(w, u, v, landing), width, n, clamp(drop / n, .1, .19), run, landing=landing, **k); return w
Wall.steps = wall_steps


BALUSTER = [(.05, 0), (.075, .02), (.075, .08), (.045, .11), (.04, .15), (.07, .26), (.085, .36), (.075, .46), (.045, .6), (.035, .68), (.05, .72), (.05, .74), (.07, .78), (.07, .86)]
def balustrade(b, path, z, h=.95, closed=False, mat=None, step=.27, pier=.42, every=3.0, F=None):
    """Stone balustrade along a plan line: plinth, turned balusters, moulded rail, piers at ends and corners."""
    m = mat or b.sty['trim']; g = b.g; P = arr(path); k = h / .95; g.sweep(P, [(-.14, 0), (.14, 0), (.14, .1 * k), (.1, .13 * k), (-.1, .13 * k), (-.14, .1 * k), (-.14, 0)], m, z=z, closed=closed, F=F); g.sweep(P, [(-.09, .8 * k), (.09, .8 * k), (.15, .85 * k), (.15, .92 * k), (.1, .95 * k), (-.1, .95 * k), (-.15, .92 * k), (-.15, .85 * k), (-.09, .8 * k)], m, z=z, closed=closed, F=F); f = F or WORLD
    if b.lod == 2: return b
    q = b.cached(('bal', k, str(m)), lambda p: p.lathe([(r, (y * .78 + .1) * k) for r, y in BALUSTER], m, seg_=10, bevel=0, smooth=60) if p.lod == 0 else p.box(-.05, .05, -.05, .05, .1 * k, .82 * k, m, skip='ud')); pr = b.cached(('balp', k, pier, str(m)), lambda p: (p.box(-pier / 2, pier / 2, -pier / 2, pier / 2, -.02, .93 * k, m, skip='d'), p.box(-pier / 2 - .05, pier / 2 + .05, -pier / 2 - .05, pier / 2 + .05, .93 * k, 1.05 * k, m)))
    for a, c in seg(P, closed):
        L = np.linalg.norm(c - a); d = (c - a) / L; n = max(1, round(L / every)); t = math.degrees(math.atan2(d[1], d[0]))
        for i in range(n):
            u0, u1 = L * i / n, L * (i + 1) / n; g.merge(pr, f * Frame((*(a + d * u0), z)).turn(t)); m_ = max(1, int((u1 - u0 - pier) / (step if b.lod == 0 else step * 3)))
            for u in spread(m_, u1 - u0, pier / 2, pier / 2) + u0: g.merge(q, f * Frame((*(a + d * u), z)))
    if not closed: d = unit(P[-1] - P[-2]); g.merge(pr, f * Frame((*P[-1], z)).turn(math.degrees(math.atan2(d[1], d[0]))))
    return b


def railing(b, path, h=.95, step=.13, post=1.6, r=.022, mat=None, rails=(.12,), closed=False, picket=.008, wall=False):
    """Iron railing along a 3-D line given at foot level. step=0: rails only. wall=True: a handrail on brackets."""
    P = arr(path); m = mat or b.sty['iron']; g = b.g; up = arr([0, 0, h])
    if b.lod == 2: return b
    g.tube(P + up, r, m, closed=closed, n=8 if b.lod == 0 else 4)
    for q in rails if not wall else (): g.tube(P + [0, 0, q], r * .7, m, closed=closed, n=6 if b.lod == 0 else 4)
    for a, c in seg(P, closed):
        L = np.linalg.norm((c - a)); n = max(1, round(L / post)); t = np.linspace(0, 1, n + 1)
        for q in t: p = a + (c - a) * q; g.tube([p - [0, 0, .05], p + up * .99], r * .9, m, square=not wall, n=6)
        if step and b.lod == 0 and not wall:
            k = max(1, int(L / step)); lo = rails[0] if rails else 0
            for q in (np.arange(k) + .5) / k: p = a + (c - a) * q; g.tube([p + [0, 0, lo], p + up], picket, m, square=True, caps=False)
    return b


# ------------------------------------------------------------------ gothic
def buttress(w, u, width=.7, stages=((3.0, .9), (6.0, .6)), cap=.5, mat=None, trim=None, v0=None):
    """Stepped buttress. stages: (top height, depth) from the ground up; every step has a weathered stone slope, the last one runs back to the wall over `cap`."""
    b = w.b; lo = v0; m = trim or b.sty['trim']; tan = 1.5
    for i, (t, d) in enumerate(stages):
        nx = stages[i + 1][1] if i + 1 < len(stages) else 0; p0, p1, q1, q0 = w.xy(u - width / 2, d), w.xy(u + width / 2, d), w.xy(u + width / 2, 0), w.xy(u - width / 2, 0); M = Mass(b, [p0, p1, q1, q0], t, lo, wall=mat or w.mat, tint=w.m.tint, name='buttress', rough=w.m.rough); M.walls[2].off(); M.v0 = w.m.v0; M.is_part = True; rise = (d - nx) * tan if nx else max(cap, d * tan)
        S = Frame((*w.xy(u, 0), t), (*w.n, 0), (0, 0, 1)); o = .05; h = .1
        if b.lod < 2 or i == len(stages) - 1: b.g.plate(arr([(nx - .03, -.0), (d + o, -.0), (d + o, h), (nx, h + rise), (nx - .03, h + rise)]), -width / 2 - o, width / 2 + o, m, F=S, back=True, bevel=.012, w=.55)
        lo = t
    return w
Wall.buttress = buttress


def battlements(b, path, z, h=.45, merlon=.95, gap=.7, mh=.65, t=.36, closed=True, mat=None, trim=None, inset=0):
    """Crenellated parapet: solid course, merlons, sloped copings."""
    m = mat or b.sty['wall']; tr = trim or b.sty['trim']; g = b.g; P = offset(arr(path), -inset, closed) if inset else arr(path); g.sweep(P, [(0, 0), (0, h), (-t, h), (-t, 0)], m, z=z, closed=closed, bevel=0)
    for a, c in seg(P, closed):
        L = np.linalg.norm(c - a); n = max(1, round((L - merlon) / (merlon + gap))); W = Frame.wall(a, c, z); k = L / (n * (merlon + gap) + merlon); mw, gp = merlon * k, gap * k; d = unit(c - a); nn = arr([d[1], -d[0]])
        if b.lod == 2: continue
        for i in range(n + 1):
            u0 = i * (mw + gp); u1 = u0 + mw; F = Frame((*a, z + h), (*d, 0), (*(-nn), 0)); g.box(u0, u1, 0, t, 0, mh, m, F=F, skip='du', bevel=.012); cope2(g, W, u0 - .04, u1 + .04, h + mh, t, tr)
            if i < n: cope2(g, W, u1, u1 + gp, h, t, tr)
    return b


def cope2(g, W, u0, u1, v, t, mat):
    """Two-sloped coping stone on a wall frame."""
    F = Frame(W.p((0, v, 0)), W.A[2], W.A[1]); sg = 1 if F.A[2] @ W.A[0] > 0 else -1; a, c = sorted((u0 * sg, u1 * sg)); g.plate(arr([(-t - .05, 0), (.05, 0), (.05, .06), (-t / 2, .15), (-t - .05, .06)]), a, c, mat, F=F, back=True, bevel=.01, w=.6)


def pinnacle(b, x, y, z, w=.4, h=2.2, mat=None, crockets=True, turn=0):
    """Square shaft, gablets, crocketed spirelet and finial."""
    m = mat or b.sty['trim']
    def make(p):
        a = w / 2; s = h * .4; p.box(-a, a, -a, a, 0, s, m, skip='d'); p.sweep(rect(-a, -a, a, a), [(0, 0), (.04, .03), (.04, .07), (0, .1)], m, z=s - .1, closed=True)
        for i in range(4): F = Frame().turn(90 * i) * Frame((0, -a, s), (1, 0, 0), (0, 0, 1)); p.plate([(-a - .03, 0), (a + .03, 0), (0, w * .9)], -.05, .04, m, F=F)
        p.sweep(rect(-a * .82, -a * .82, a * .82, a * .82), [(0, 0), (-a * .74, h * .5)], m, z=s, closed=True, bevel=0); p.ball((0, 0, h * .92), w * .16, m); p.lathe([(w * .07, h * .88), (w * .07, h * .95), (w * .02, h)], m, seg_=6)
        if crockets and p.lod == 0:
            for i in range(4):
                for k in range(4): t = (k + .5) / 4.5; r = a * .82 * (1 - .9 * t) * 1.414; q = math.radians(45 + 90 * i); p.ball((math.cos(q) * r, math.sin(q) * r, s + h * .5 * t), w * .085, m, n=6)
    if b.lod < 2: b.g.merge(b.cached(('pin', w, h, str(m)), make), Frame((x, y, z)).turn(turn))
    return b


def finial(b, kind, F, mat=None):
    """cross, ball, spike, fleur, urn, block. F: plan frame at its foot."""
    m = mat or b.sty['trim']; g = b.g
    if b.lod == 2: return
    if kind == 'ball': g.lathe([(.16, 0), (.16, .08), (.07, .14), (.07, .22)], m, F, seg_=12); g.ball((0, 0, .38), .19, m, F)
    elif kind == 'spike': g.lathe([(.09, 0), (.1, .06), (.05, .16), (.09, .28), (.03, .4), (.018, 1.0), (.0, 1.5)], m, F, seg_=8, smooth=50)
    elif kind == 'urn': g.lathe([(.2, 0), (.2, .08), (.08, .16), (.1, .24), (.26, .5), (.28, .66), (.22, .72), (.22, .78), (.1, .88), (.05, .98), (0, 1.04)], m, F, seg_=14, smooth=50)
    elif kind == 'cross': g.box(-.2, .2, -.13, .13, 0, .18, m, F=F); g.box(-.065, .065, -.07, .07, .18, 1.0, m, F=F); g.box(-.3, .3, -.068, .068, .56, .69, m, F=F); g.lathe([(.15, -.05), (.21, -.05), (.21, .05), (.15, .05)], m, F * Frame((0, 0, .625), (1, 0, 0), (0, 0, 1)), seg_=16, bevel=.006)
    elif kind == 'fleur': g.lathe([(.12, 0), (.14, .08), (.06, .16), (.06, .34)], m, F, seg_=10); [leaf_(g, F.turn(90 * i) * Frame((.03, 0, .3), (0, 1, 0), (0, 0, 1)), .2, .34, .16, m) for i in range(4)] if b.lod == 0 else None; g.ball((0, 0, .66), .08, m, F)
    elif kind == 'block': g.box(-.2, .2, -.2, .2, 0, .3, m, F=F, bevel=.02)
    else: raise KeyError(f"finial '{kind}'")


# ------------------------------------------------------------------ roofscape
def chimney(b, x, y, w=1.0, d=.7, top=16, on=None, z=None, mat=None, cap='stone', trim=None, flues=2, turn=0, tint=None, band=True):
    """Stack through the roof. on: a roof (its foot follows the slope) or z. top: height above the datum. cap: stone, corbel, pots, flat."""
    c, s = math.cos(rad(turn)), math.sin(rad(turn)); R = arr([(x + a * c - e * s, y + a * s + e * c) for a, e in rect(-w / 2, -d / 2, w / 2, d / 2)]); lo = (min(on.z(*p) for p in R) if on is not None else z or 0) - .4; M = Mass(b, R, top, lo, wall=mat or b.sty['wall'], tint=tint, name='chimney', rough=None if w > .8 else False); M.is_part = True; m = trim or b.sty['trim']
    for q in M.walls: q.weather = lambda U, V, q=q: np.clip(b.g.base + .1 + .4 * np.clip(1 - (top - V) / 1.3, 0, 1), 0, 1)
    if b.lod == 2: M.cap(mat=m); return M
    E = lambda o: offset(M.R, o)
    if cap == 'stone': b.g.prism(E(.08), top, top + .14, m, bottom=True); b.g.prism(E(-.1), top + .14, top + .2, m)
    elif cap == 'corbel': [b.g.prism(E(.05 * (i + 1)), top - .32 + .1 * i, top - .22 + .1 * i, mat or b.sty['wall'], bottom=True) for i in range(3)]; b.g.prism(E(.06), top, top + .08, m)
    else: M.cap(mat=m)
    if band and b.lod == 0 and cap == 'stone': b.g.sweep(M.R, pf.string(.12, .05), m, z=top - .5, closed=True)
    F = Frame((x, y, top + (.2 if cap == 'stone' else .08))).turn(turn)
    for u in spread(flues, w) - w / 2:
        if cap in ('pots', 'stone', 'corbel') and b.lod == 0: b.g.lathe([(.11, 0), (.12, .03), (.09, .08), (.085, .3), (.105, .33), (.105, .38), (.075, .38), (.07, .05)] if cap == 'pots' else [(.12, -.02), (.12, .1), (.085, .1), (.08, -.1)], 'terracotta' if cap == 'pots' else 'lead', F.at(u, 0, 0), seg_=12)
    return M


def downpipe(w, u, v1, v0=None, out=.1, r=.05, mat=None, hopper=True):
    b = w.b; m = mat or b.sty['gutter']; v0 = b.ground(*w.xy(u, .3)) - .05 if v0 is None else v0
    if b.lod == 2: return w
    p = lambda v, o=out: (*w.xy(u, o), v); b.g.tube([p(v1 + .25, out + .05), p(v1), p(v0 + .25), p(v0, out + .16)] if b.lod == 0 else [p(v1), p(v0)], r, m, n=8 if b.lod == 0 else 4)
    if b.lod == 0:
        if hopper: b.g.plate([(-.11, .24), (-.07, 0), (.07, 0), (.11, .24)], .02, .2, m, F=w.F.at(u, v1 - .1, 0), back=True)
        for v in np.arange(v0 + 1.2, v1 - .3, 2.2): b.g.box(-r * 1.6, r * 1.6, -.03, .03, -.02, out + r * 1.1, m, F=w.F.at(u, v, 0), skip='d', bevel=.004)
    return w
Wall.downpipe = downpipe


def flagpole(b, x, y, z, h=9, mat=('paint_smooth', '#d8d8d4')):
    if b.lod < 2: b.g.lathe([(.16, 0), (.16, .12), (.07, .2), (.055, h * .5), (.03, h)], mat, Frame((x, y, z)), seg_=10); b.g.ball((x, y, z + h + .07), .08, 'gold_leaf')
    return b


def plant(b, x, y, w=2.4, d=1.6, h=1.4, z=None, kind='ahu', turn=0, on=None):
    """Roof machinery: ahu, fan, duct, hatch, vent, box."""
    F = Frame((x, y, z if z is not None else on.z(x, y))).turn(turn); g = b.g; m = ('metal_panel_grey', '#b5b8b8')
    if kind in ('fan', 'vent'):
        g.lathe([(w * .3, 0), (w * .3, h * .5), (w * .5, h * .55), (w * .5, h * .8), (w * .3, h)], ('aluminium', '#a9acad'), F, seg_=14 if b.lod == 0 else 6); return b
    if b.lod: g.box(-w / 2, w / 2, -d / 2, d / 2, 0, h, m, F=F, skip='d'); return b
    g.box(-w / 2, w / 2, -d / 2, d / 2, .12, h, m, F=F, bevel=.02); [g.box(sx * w * .4 - .06, sx * w * .4 + .06, -d / 2, d / 2, 0, .13, 'metal_dark', F=F, skip='d') for sx in (-1, 1)]
    if kind == 'ahu':
        for i in range(max(1, int(w / 1.1))): u = -w / 2 + .55 + i * 1.1; [g.box(u - .4, u + .4, -d / 2 - .015, -d / 2 + .01, .3 + k * .1, .36 + k * .1, 'metal_dark', F=F, bevel=0) for k in range(int((h - .5) / .1))]
        g.lathe([(d * .3, h - .02), (d * .3, h + .12), (d * .26, h + .12), (d * .26, h + .02)], 'metal_dark', F, seg_=16)
    if kind == 'duct': g.tube([(w / 2, 0, h * .5), (w / 2 + 1.2, 0, h * .5), (w / 2 + 1.2, 0, -.1)], h * .3, ('aluminium', '#a9acad'), F, square=True)
    return b


# ------------------------------------------------------------------ bays, arcades, vaults
def bay(w, u, width, depth=1.0, top=None, bottom=None, cant=45, kind='canted', corbel=0, wall=None, name='bay', **k):
    """Bay window or oriel. Returns a Mass: put windows on its walls (m[1] or m[0] is the front when square, m[1] when canted), then give it a roof. corbel > 0: it hangs, on a moulded foot that high."""
    b = w.b; a = width / 2
    if kind == 'canted': c = depth / math.tan(rad(cant)); P = [(u - a, 0), (u - a + c, depth), (u + a - c, depth), (u + a, 0)]
    elif kind == 'bow': n = 7; r = (a * a + depth * depth) / (2 * depth); h = math.asin(min(1, a / r)); P = [(u + r * math.sin(t), depth - r + r * math.cos(t)) for t in np.linspace(-h, h, n + 1)]
    else: P = [(u - a, 0), (u - a, depth), (u + a, depth), (u + a, 0)]
    M = Mass(b, [w.xy(x, o) for x, o in P], w.z1 if top is None else top, bottom, wall=wall or w.mat, tint=w.m.tint, name=name, smooth=kind == 'bow', v0=w.m.v0, **k)
    for q in M.walls:
        if q.n @ w.n < -.9: q.off()
    if corbel: b.extras.append(lambda: b.g.sweep([w.xy(x, o) for x, o in P], np.concatenate([[(-depth * .9, -corbel)], pf.curve((-depth * .8, -corbel), (-.05, -.16), .28, 6), [(.03, -.14), (.06, -.08), (.06, 0), (0, .02)]]) if b.lod == 0 else [(-depth * .9, -corbel), (0, 0)], b.sty['trim'], z=M.z0, turn=50))
    return M
Wall.bay = bay


def arcade(w, us, span, spring, v0=0, rise=None, head='round', depth=.6, column_=None, cap=True, trim=None, arch_d=.3, rough=0, order='romanesque'):
    """Open arches through a wall. us: centres. column_: diameter of round columns standing between neighbouring arches (else plain piers)."""
    b = w.b; g = b.g; us = np.atleast_1d(us)
    for u in us:
        h = spring - v0 + (rise if rise is not None else {'round': span / 2, 'pointed': span * .866, 'segmental': span * .14, 'tudor': span * .28}[head]); w.hole(opening_ring(span, h, head, rise, [10, 4, 2][b.lod]), depth, None, u, v0)
        if b.lod < 2 and arch_d: q = b.cached(('arc', span, h, head, rise, arch_d, rough, str(trim)), lambda p: voussoirs(p, span, h, head, rise, arch_d, None, trim, rough=rough), 3 if rough else 1); g.merge(q, w.F.at(u, v0))
    if column_:
        for a, c in zip(us[:-1], us[1:]): m = w.xy((a + c) / 2, -depth / 2); column(b, *m, v0, spring - v0, column_, order, F=None, mat=trim)
    return w
Wall.arcade = arcade


def vault(b, x0, y0, x1, y1, z, rise=None, nx=1, ny=1, kind='groin', mat=None, rib=None, ribs=True, head='round'):
    """Ceiling seen from below. kind: barrel (axis along x), groin (cross vault per cell) with optional ribs."""
    g = b.g; m = mat or b.sty['wall']; k = [10, 5, 2][b.lod]; dx, dy = (x1 - x0) / nx, (y1 - y0) / ny; rise = rise or dy / 2; f = lambda t: np.sqrt(np.maximum(0, 1 - (2 * t - 1) ** 2)) if head == 'round' else np.minimum(1, 1 - np.abs(2 * t - 1) ** 1.6)
    for i in range(nx):
        for j in range(ny):
            u, v = np.meshgrid(np.linspace(0, 1, 2 * k + 1), np.linspace(0, 1, 2 * k + 1)); hh = np.maximum(f(u), f(v)) if kind == 'groin' else f(v); P = np.stack([x0 + dx * (i + u), y0 + dy * (j + v), z + rise * hh], 2); g.skin(P[:, ::-1], m, closed=False, w=.3)
            if ribs and kind == 'groin' and b.lod < 2:
                r = rib or b.sty['trim']; t = np.linspace(0, 1, 2 * k + 1); L = [[(x0 + dx * (i + a), y0 + dy * (j + c), z + rise * f(a) - .03) for a, c in zip(t, tt)] for tt in (t, 1 - t)]; [g.tube(q, .07, r, n=6) for q in L]
    return b


# ------------------------------------------------------------------ clock and letters
def roman(n): return ('I II III IIII V VI VII VIII IX X XI XII').split()[n - 1]


def clock(b, F, r=1.0, face=('paint_smooth', '#e9e7df'), mat='metal_dark', numerals='roman', ring=True, hands=True, hand_mat='metal_dark', glow=True):
    """Clock on a wall frame, facing z. The hands are drawn by the runtime at the visitor's hour; the build only marks the place."""
    g = b.g; g.lathe([(r, -.02), (r, 0), (0, 0)], face, F, seg_=[64, 20, 8][b.lod], bevel=0, w=.05)
    b.clocks.append(dict(p=F.o.tolist(), n=F.A[2].tolist(), up=F.A[1].tolist(), r=r, hands=hands, glow=glow))
    if b.lod == 2: return b
    q = lambda a, c, z0=.004, z1=.02: g.lathe([(a, z0), (a, z1), (c, z1), (c, z0)][::-1], mat, F, seg_=[72, 20][b.lod], bevel=0)
    if ring: q(r * .97, r * 1.0); q(r * .66, r * .685)
    for i in range(60 if b.lod == 0 else 12):
        a = TAU * i / (60 if b.lod == 0 else 12); big = i % 5 == 0 or b.lod; w = r * (.014 if big else .007); G = F.turn(-math.degrees(a)); g.box(-w, w, r * .905, r * .97, .004, .018, mat, F=G, bevel=0, skip='d')
    if numerals and b.lod == 0:
        for h in range(1, 13):
            G = F.turn(-30 * h).at(0, r * .8, 0)
            for P in glyphs(roman(h) if numerals == 'roman' else str(h), r * .17, 'serif')[0]: g.plate(shapely.affinity.scale(P, .95, 1.25, origin=(0, 0)), .004, .02, mat, F=G, bevel=0)
    return b


_fonts = {}
FONT = {'serif': 'Cinzel-VF.ttf', 'bold': 'Cinzel-VF.ttf', 'sans': 'Jost-VF.ttf', 'grotesk': 'LibreFranklin-VF.ttf', 'text': 'EBGaramond-VF.ttf', 'uncial': 'GrenzeGotisch-VF.ttf', 'gothic': 'UnifrakturCook-Bold.ttf'}
WEIGHT = {'serif': 500, 'bold': 760, 'sans': 500, 'grotesk': 560, 'text': 600, 'uncial': 520}
def glyphs(text, h, font='serif', track=.04):
    """Outlines of a line of text, cap height h, centred on x, baseline shifted so the caps are centred on y = 0. -> polygons, width"""
    from fontTools.ttLib import TTFont
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    p = os.path.join(HERE, 'fonts', FONT.get(font, font))
    if p not in _fonts:
        if not os.path.exists(p): raise FileNotFoundError(f"no font '{font}'. Have: {', '.join(FONT)}, or a full path to a .ttf")
        _fonts[p] = TTFont(p)
    T = _fonts[p]; S = T.getGlyphSet(location={'wght': WEIGHT[font]}) if font in WEIGHT and 'fvar' in T else T.getGlyphSet(); C = T.getBestCmap(); os2 = T['OS/2']; cap = getattr(os2, 'sCapHeight', 0) or .7 * T['head'].unitsPerEm; k = h / cap; x = 0; out = []
    for ch in text:
        n = C.get(ord(ch))
        if n is None: x += .35 * h; continue
        pen = DecomposingRecordingPen(S); S[n].draw(pen); R = []; cur = []
        for op, a in pen.value:
            if op == 'moveTo': cur = [arr(a[0])]
            elif op == 'lineTo': cur.append(arr(a[0]))
            elif op == 'qCurveTo':
                pts = [arr(q) for q in a]; on = []
                for i in range(len(pts) - 1): c = pts[i]; e = pts[-1] if i == len(pts) - 2 else (pts[i] + pts[i + 1]) / 2; s0 = cur[-1]; cur += [(1 - t) ** 2 * s0 + 2 * t * (1 - t) * c + t * t * e for t in (.34, .67, 1)]
            elif op == 'curveTo': c1, c2, e = [arr(q) for q in a]; s0 = cur[-1]; cur += [(1 - t) ** 3 * s0 + 3 * t * (1 - t) ** 2 * c1 + 3 * t * t * (1 - t) * c2 + t ** 3 * e for t in (.25, .5, .75, 1)]
            elif op in ('closePath', 'endPath') and len(cur) > 2: R.append(arr(cur)); cur = []
        g = Polygon()
        turn = area(max(R, key=lambda r: abs(area(r)))) if R else 1      # a hole runs the other way round. Lying inside is not enough: Cinzel draws the lower arm of E and L as an outline that overlaps the stem
        for r in sorted(R, key=lambda r: -abs(area(r))): q = Polygon(r).buffer(0); g = g.difference(q) if area(r) * turn < 0 else g.union(q)
        if not g.is_empty: out.append(shapely.affinity.translate(shapely.affinity.scale(g, k, k, origin=(0, 0)), x, 0))
        x += S[n].width * k + track * h
    x -= track * h; return [shapely.affinity.translate(q, -x / 2, -h / 2) for g in out for q in (g.geoms if hasattr(g, 'geoms') else [g])], x


def letters(b, F, text, h=.3, mat=None, raised=.015, font='serif', track=.06, cut=False, panel=None):
    """Lettering on a wall frame, centred. raised metal or stone letters, or cut=True: carved into a panel of `panel` material."""
    if b.lod: return b
    P, w = glyphs(text, h, font, track); g = b.g; m = mat or b.sty['trim']
    if g.mid: P = [q.simplify(h * .015) for q in P]      # middle level: no more corners than the eye can see from 75 m
    if cut:
        R = Polygon(rect(-w / 2 - h * .5, -h * .95, w / 2 + h * .5, h * .95)); S = R.difference(shapely.unary_union(P)); g.plate(S, 0, .02, panel or m, F=F, bevel=0, w=.3); [g.plate(q, 0, .006, panel or m, F=F, sides=False, bevel=0, tint=arr([.45] * 3), w=.7) for q in P]
    else: [g.plate(q, 0, raised, m, F=F, bevel=.0015) for q in P]
    return b
def text(w, s, u, v, h=.3, **k): letters(w.b, w.F.at(u, v, k.pop('out', 0)), s, h, **k); return w
Wall.text = text


for f in (column, entablature, pediment, steps, balustrade, railing, battlements, pinnacle, chimney, flagpole, plant, vault, clock, letters): setattr(Building, f.__name__, f)
Building.finial = finial
