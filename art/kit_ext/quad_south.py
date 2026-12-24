"""Shared by olin-library, day-hall and sage-chapel. `import kit_ext.quad_south as qs`

  streaked(g, F, u0, u1, v0, v1, z, k, mat)   one stone face with rain streaks from its top edge, as vertex colour (no texture)
  slab(g, F, u0, u1, v0, v1, ...)             one stone of a smooth wall: open joint, soft edge, its own tone and a hair of depth
  copings(g, F, u0, u1, v, ...)               a coping, sill or string course laid in single lengths
  stoop(b, w, u, v, width, n, ...)            steps laid in single stones, solid down into the ground
  fitted(b, F, text, h, width, mat)           a line of letters exactly this wide
  ringtext(g, F, text, r, h, a0, mat)         raised letters round a circle, a0 = angle of the middle of the text in degrees
  sheet(poly)                                 shapely polygon -> list of (vertices, triangles)"""
import math
import numpy as np
from kit import *
from kit.core import *
from kit.parts import glyphs


def streaked(g, F, u0, u1, v0, v1, z, k=.6, mat='limestone_smooth', tone=1., n=8, m=5, top=.28, floor=.16, ends=None, w0=.2):
    """k: how dark. ends: list of u positions where water collects (sill ends, joints); None = anywhere. top: even darkening right under the edge."""
    r = g.rng; u = np.linspace(u0, u1, n + 1); v = np.linspace(v1, v0, m + 1)
    if ends is None: a = np.clip(r.normal(.45, .42, n + 1), 0, 1)
    else: a = np.max([np.exp(-((u - e) / .09) ** 2) for e in ends], 0) * r.uniform(.6, 1., n + 1) + r.uniform(0, .16, n + 1)
    ln = r.uniform(.35, 1.35, n + 1); a[[0, -1]] *= .55 if ends is None else 1; U, V = np.meshgrid(u, v); t = np.linspace(0, 1, m + 1)[:, None]
    s = k * a[None] * np.clip(1 - t / ln[None], 0, 1) ** .7 + k * top * np.clip(1 - t * 4, 0, 1); c = np.clip(1 - s, floor, 1)[..., None] * tone * (1 - s[..., None] * [.02, .0, -.05])
    q = np.arange((n + 1) * (m + 1)).reshape(m + 1, n + 1); A, B, C, D = q[1:, :-1].ravel(), q[1:, 1:].ravel(), q[:-1, 1:].ravel(), q[:-1, :-1].ravel(); T = np.c_[U.ravel(), V.ravel()] + g.uvo(mat)
    g.add(np.c_[U.ravel(), V.ravel(), np.full(U.size, z)], (0, 0, 1), T, np.r_[np.c_[A, B, C], np.c_[A, C, D]], mat, np.clip(c, 0, 1).reshape(-1, 3), np.clip(w0 + s, 0, 1).ravel(), F)


def slab(g, F, u0, u1, v0, v1, out=.03, back=0., mat='limestone_smooth', tone=None, stain=0, joint=.0025, ends=None, top=.28, w=.3):
    if u1 - u0 < .02 or v1 - v0 < .02: return
    r = g.rng; z = out + r.uniform(-.0012, .0012); t = 1 - .09 * r.random() if tone is None else tone; j = joint; R = rect(u0 + j, v0 + j, u1 - j, v1 - j)
    if g.lod or not stain: g.plate(R, back, z, mat, F=F, bevel=.004, tint=t, w=w); return
    g.plate(R, back, z - .0045, mat, F=F, bevel=0, front=False, tint=t, w=w); c = .0045; a = rect(u0 + j + c, v0 + j + c, u1 - j - c, v1 - j - c)
    for p, q in zip(range(4), (1, 2, 3, 0)):   # the soft edge
        P = [(*R[p], z - c), (*R[q], z - c), (*a[q], z), (*a[p], z)]; g.face(P, mat, F=F, tint=t, w=w)
    streaked(g, F, u0 + j + c, u1 - j - c, v0 + j + c, v1 - j - c, z, stain, mat, t, n=max(4, min(14, round((u1 - u0) / .16))), m=max(3, min(7, round((v1 - v0) / .3))), ends=ends, top=top)


def copings(g, F, u0, u1, v, h=.12, back=-.4, out=.05, mat='limestone_smooth', length=1.5, bevel=.008, tint=1., w=.55, slope=0.):
    """Laid in lengths with open joints. slope: how much the top falls to the front."""
    n = max(1, round((u1 - u0) / length)) if g.lod == 0 else 1; r = g.rng
    for i in range(n):
        a, c = u0 + (u1 - u0) * i / n + (.0025 if i else 0), u0 + (u1 - u0) * (i + 1) / n - (.0025 if i < n - 1 else 0); dz, dv = r.uniform(-.002, .002), r.uniform(-.0015, .0015)
        if slope and g.lod < 2: g.plate([(-back, v + dv), (-back, v + h + dv), (-out - dz, v + h - slope + dv), (-out - dz, v + dv)][::-1], a, c, mat, F=F * Frame((0, 0, 0), (0, 0, -1), (0, 1, 0), (1, 0, 0)), back=True, bevel=0, tint=tint * (1 - .1 * r.random()), w=w)
        else: g.box(a, c, v + dv, v + h + dv, back, out + dz, mat, F=F, bevel=bevel, tint=tint * (1 - .1 * r.random()), w=w)


def ringtext(g, F, text, r, h, a0=90, mat='bronze_patina', depth=.012, inward=False, font='sans', spread=1.):
    """Letters stand on the circle and read clockwise over the top; inward=True reads along the bottom, left to right."""
    P = [glyphs(c, h, font)[0] if c != ' ' else [] for c in text]; W = [glyphs(c, h, font)[1] if c != ' ' else h * .4 for c in text]; W = [w * spread + h * .12 for w in W]; L = sum(W); x = -L / 2
    import shapely.affinity as A
    for G, w in zip(P, W):
        t = (x + w / 2) / r; x += w; a = math.radians(a0) - t if not inward else math.radians(a0) + t; rot = math.degrees(a) - 90 if not inward else math.degrees(a) + 90
        for q in G: g.plate(A.translate(A.rotate(q, rot, origin=(0, 0)), r * math.cos(a), r * math.sin(a)), 0, depth, mat, F=F, bevel=0)


def stoop(b, w, u, v, width, n, rise=.15, run=.34, landing=1.2, mat='granite_grey', wrap=0, base=None):
    """Steps in front of wall w, laid in single stones and solid down into the ground. wrap: how much each lower step is wider on both sides."""
    g = b.g; F = w.F.at(u, v, 0); r = g.rng; zb = min(b.ground(*w.xy(u + s * width / 2, landing + run * n)) for s in (-1, 0, 1)) - v - .5 if base is None else base
    for i in range(n):
        x = width / 2 + wrap * i; o = landing + run * i; top = -rise * i; k = max(1, round(2 * x / 1.7)) if b.lod == 0 else 1; bot = -rise * (i + 1) - .02 if i < n - 1 else zb
        for j in range(k):
            a, c = -x + 2 * x * j / k + (.002 if j else 0), -x + 2 * x * (j + 1) / k - (.002 if j < k - 1 else 0); d = r.uniform(-.0015, .0015); back = o - run - .06 if i else -.02
            if i == 0 and landing > .8 and b.lod == 0: g.box(a, c, bot, top + d, landing - .42, o + d, mat, F=F, bevel=.012, skip='d', tint=1 - .1 * r.random(), w=.45); g.box(a + .3 * (j > 0), c + (.3 if j < k - 1 else 0), bot, top + r.uniform(-.0015, .0015), -.02, landing - .424, mat, F=F, bevel=.006, skip='d', tint=1 - .1 * r.random(), w=.4)
            else: g.box(a, c, bot, top + d, back, o + d, mat, F=F, bevel=.012, skip='d', tint=1 - .1 * r.random(), w=.45)
    x = width / 2 + wrap * (n - 1); g.box(-x + .01, x - .01, zb, -rise * n + .01, 0, landing + run * (n - 1) - .02, mat, F=F, bevel=0, skip='d'); g.box(-width / 2 + .012, width / 2 - .012, -rise * n, -rise, 0, landing - .03, mat, F=F, bevel=0, skip='db')
    b.walk([w.xy(u - width / 2, 0), w.xy(u - width / 2, landing), w.xy(u + width / 2, landing), w.xy(u + width / 2, 0)], v)
    if n > 1: L = run * (n - 1); k = rise * (n - 1) / L; q = arr(w.xy(u, landing)) @ w.n; b.walk([w.xy(u - width / 2, landing), w.xy(u - width / 2, landing + L), w.xy(u + width / 2, landing + L), w.xy(u + width / 2, landing)], [float(-k * w.n[0]), float(-k * w.n[1]), float(v + k * q)])


def fitted(b, F, text, h, width, mat, raised=.004, font='serif', squeeze=.72, **k):
    """A line of lettering exactly this wide: the spacing closes up first, then the letters narrow a little."""
    if b.lod: return
    import shapely.affinity as A
    w0, w1 = glyphs(text, h, font, 0.)[1], glyphs(text, h, font, .1)[1]; t = .1 * (width - w0) / max(w1 - w0, 1e-6); s = 1.
    if t < .03: s = max(squeeze, width / glyphs(text, h, font, .03)[1]); t = .1 * (width / s - w0) / max(w1 - w0, 1e-6)
    for q in glyphs(text, h, font, t)[0]: b.g.plate(A.scale(q, s, 1, origin=(0, 0)), 0, raised, mat, F=F, bevel=.0015 if raised > .01 else 0, **k)


def sheet(p): return [tri2d(q) for q in polys(p)]


# ------------------------------------------------------------------ figures: draped, simple, good from about 3 m
def _drape(prof, n=40, folds=9, deep=.09, seed=0, front=.72):
    """Rings of a robe. prof: (height, half width, fold strength)."""
    r = np.random.default_rng(seed); th = np.arange(n) * TAU / n; ph = r.uniform(0, TAU, 3); R = []
    for z, w, f in prof: q = w * (1 + f * deep * (np.cos(folds * th + ph[0] + z * 1.3) * .6 + np.cos((folds + 4) * th + ph[1] - z * 2) * .4)); R.append(np.stack([q * np.cos(th), q * front * np.sin(th), np.full(n, z)], 1))
    return R


def head_(g, F, r, mat, beard=True, w=.3):
    """Head with hair, brow, nose and beard. F: centre of the head, x right, y towards the back, z up; the face looks to -y."""
    t = np.linspace(-math.pi / 2, math.pi / 2, 11); th = np.arange(20) * TAU / 20; R = []
    for a in t: k = math.cos(a); wd = r * k * (1 - .16 * max(0, -math.sin(a))); R.append(np.stack([wd * .82 * np.cos(th), wd * np.sin(th) * (1 - .06 * (np.sin(th) < 0)), np.full(20, r * 1.22 * math.sin(a))], 1))
    g.skin(R, mat, F, smooth=70, w=w); g.tube([(0, -r * .93, r * .28), (0, -r * 1.12, -r * .06), (0, -r * .97, -r * .12)], r * .1, mat, F, n=6, w=w); g.tube([(-r * .42, -r * .86, r * .3), (0, -r * .97, r * .34), (r * .42, -r * .86, r * .3)], r * .09, mat, F, n=6, w=w); g.tube([(-r * .24, -r * .93, -r * .36), (r * .24, -r * .93, -r * .36)], r * .055, mat, F, n=6, w=.6)
    for sg in (-1, 1):
        g.ball((sg * r * .3, -r * .84, r * .14), r * .1, mat, F, n=6, w=.5); g.tube([(0, -r * .5, r * 1.2), (sg * r * .7, -r * .42, r * .85), (sg * r * .98, -r * .1, r * .2), (sg * r * 1.02, -r * .05, -r * .5), (sg * r * .92, -r * .2, -r * 1.35)], r * .26, mat, F, n=8, w=w)
        g.tube([(0, r * .2, r * 1.2), (sg * r * .75, r * .35, r * .6), (sg * r * .8, r * .45, -r * .4), (sg * r * .6, r * .35, -r * 1.3)], r * .34, mat, F, n=8, w=w)
    if beard: g.skin([[(x * q, -r * .55 - y * .5, z) for x, y in ((math.cos(a), math.sin(a)) for a in np.linspace(0, math.pi, 9)) for q in (1,)] for z, q in ((-r * .45, r * .62), (-r * .8, r * .6), (-r * 1.15, r * .42), (-r * 1.5, r * .16))], mat, F, closed=False, smooth=70, w=w) if False else [g.tube([(k * r * .28, -r * .82, -r * .5), (k * r * .24, -r * .98, -r * .95), (k * r * .12, -r * .9, -r * 1.45)], r * .2, mat, F, n=7, w=w) for k in (-1, 0, 1)]


def saint(b, F, h=1.8, mat=('paint_smooth', '#dfddd4'), book=True, seed=1):
    """Standing robed figure holding a book. F: plan frame at its feet, the figure looks to -y."""
    g = b.g; s = h / 1.8
    if b.lod == 2: g.box(-.26 * s, .26 * s, -.18 * s, .18 * s, 0, h, mat, F=F, bevel=0, skip='d'); return
    if b.lod: g.lathe([(.3 * s, 0), (.22 * s, .7 * s), (.24 * s, 1.35 * s), (.08 * s, 1.5 * s), (.12 * s, 1.65 * s), (0, h)], mat, F, seg_=7, bevel=0, smooth=60); return
    p = [(0, .33, 1), (.06, .32, 1), (.3, .275, 1), (.6, .25, .9), (.85, .245, .7), (1.0, .235, .6), (1.18, .255, .5), (1.34, .275, .35), (1.42, .24, .2), (1.47, .15, .1), (1.5, .085, 0), (1.56, .075, 0)]
    g.skin([q * s for q in _drape(p, seed=seed)], mat, F, smooth=60, w=.35); head_(g, F.at(0, -.03 * s, 1.67 * s), .105 * s, mat)
    for sg in (-1, 1):
        e = [(sg * .25, 0, 1.36), (sg * .33, -.05, 1.08), (sg * .17, -.26, 1.0), (sg * .05, -.3, 1.06)] if book else [(sg * .25, 0, 1.36), (sg * .34, -.02, 1.08), (sg * .33, -.2, .92)]; g.tube([arr(q) * s for q in e], .075 * s, mat, F, n=9, w=.35); g.ball(arr(e[-1]) * s, .05 * s, mat, F, n=8)
        g.tube([(sg * .2 * s, -.12 * s, 1.0 * s), (sg * .16 * s, -.22 * s, .6 * s), (sg * .2 * s, -.2 * s, .1 * s)], .035 * s, mat, F, n=6, w=.4)
    if book: g.box(-.11 * s, .11 * s, -.37 * s, -.31 * s, .98 * s, 1.26 * s, mat, F=F, bevel=.008)
    g.box(-.36 * s, .36 * s, -.28 * s, .28 * s, -.12 * s, .015, mat, F=F, bevel=.02)


def half_figure(b, F, h=1.1, mat=('paint_smooth', '#d8d5cc')):
    """Relief of a blessing half figure with an open book. F: wall frame, bottom centre, z out."""
    g = b.g; s = h / 1.1
    if b.lod: g.plate(arr([(-.36, 0), (.36, 0), (.3, .55), (.13, .7), (.12, 1.0), (-.12, 1.0), (-.13, .7), (-.3, .55)]) * s, 0, .08, mat, F=F, bevel=0); return
    G = F * Frame((0, 0, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)); p = [(0, .39, 1), (.15, .37, 1), (.35, .33, .8), (.52, .3, .5), (.62, .24, .3), (.68, .14, .1), (.71, .085, 0), (.77, .08, 0)]
    g.skin([q * s * [1, .62, 1] for q in _drape(p, folds=8, deep=.13, seed=4)], mat, G, smooth=60, w=.35); head_(g, G.at(0, -.05 * s, .89 * s), .105 * s, mat)
    g.tube([arr(q) * s for q in [(-.29, -.05, .54), (-.36, -.12, .3), (-.27, -.22, .42), (-.25, -.24, .58)]], .06 * s, mat, G, n=9, w=.35); g.ball(arr((-.25, -.25, .62)) * s, .042 * s, mat, G, n=8); [g.tube([arr((-.25 + d, -.25, .63)) * s, arr((-.25 + d * 1.3, -.26, .73)) * s], .013 * s, mat, G, n=5) for d in (-.02, .008)]
    g.tube([arr(q) * s for q in [(.29, -.05, .54), (.35, -.12, .26), (.16, -.24, .2)]], .06 * s, mat, G, n=9, w=.35); g.box(-.02 * s, .28 * s, -.27 * s, -.22 * s, .2 * s, .46 * s, ('paint_smooth', '#e6e1d2'), F=G, bevel=.006)
    for i in range(5): g.box(.01 * s, .25 * s, -.272 * s, -.269 * s, (.405 - .042 * i) * s, (.418 - .042 * i) * s, ('paint_smooth', '#5b4a33'), F=G, bevel=0)
