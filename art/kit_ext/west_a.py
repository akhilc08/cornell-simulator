"""Shared parts of the west-a group: Collegiate Gothic of the West Campus (Day and Klauder, 1914 to 1931).
Leaded casements in toothed limestone, two-storey windows with carved panels, gablets, pierced parapets, open tracery, slate roofs with big slates.
    from kit import *
    from kit_ext import west_a as wa"""
import math
import numpy as np
import shapely
from shapely.geometry import LineString, MultiPolygon, Polygon, box as sbox
from kit import *
from kit.core import WORLD, seg, MATID
from kit import profiles as pf, openings as op_

LIME = ('limestone_smooth', (.86, .80, .66))
WALL = ('llenroc_ashlar', (.98, .95, .84))
STEEL = ('metal_dark', (1.3, 1.45, 1.25))
LEADC = (.045, .045, .046)
UP = op_.UP


def style(b, **k):
    b.style(**dict(dict(wall=WALL, trim=LIME, roof='slate_mixed', frame=STEEL, metal='lead', iron='iron_black', door=('wood_door', (1.25, 1.0, .72)), gutter=('copper_brown', (.75, .8, .8))), **k))
    b.extras.append(lambda: rescale(b)); return b


def rescale(b, wall=(1.12, 1.55), slate=(.66, .66)):
    """Finer beds for the wall stone (5 to 14 cm here) and bigger slates than the shared textures have by themselves."""
    K = {MATID['llenroc_ashlar']: arr(wall), MATID['slate_mixed']: arr(slate), MATID['slate_grey']: arr(slate)}
    for i, c in enumerate(b.g.op):
        k = K.get(int(c[4][0])) if len(c[4]) else None
        if k is not None: b.g.op[i] = (c[0], c[1], c[2] * k, c[3], c[4], c[5])


# ------------------------------------------------------------------ small helpers
def ux(w, x, y=0.0): return float((arr((x, y)) - w.p0) @ w.d)
def walls(m, side): return m.facing(side)


def bez(*P, n=6):
    """Bezier curve through 3 or 4 control points."""
    P = arr(P); t = np.linspace(0, 1, n + 1)[:, None]
    if len(P) == 3: return (1 - t) ** 2 * P[0] + 2 * t * (1 - t) * P[1] + t * t * P[2]
    return (1 - t) ** 3 * P[0] + 3 * t * (1 - t) ** 2 * P[1] + 3 * t * t * (1 - t) * P[2] + t ** 3 * P[3]


def bar(P, w): return LineString(arr(P)).buffer(w / 2, cap_style=2, join_style=1, quad_segs=2)
def holes_of(region, bars, r=.012, tol=.004, amin=.0015):
    """What stays open between bars: rounded a little, as cut stone is."""
    q = region.difference(shapely.unary_union(bars)); q = q.buffer(-r, quad_segs=2).buffer(r * .9, quad_segs=2) if r else q
    return [Polygon(p[0]).simplify(tol) for p in polys(q) if abs(area(p[0])) > amin]


def shield(cx, cy, w, h):
    a = w / 2; return arr([(cx - a, cy + h * .5), (cx - a, cy + h * .05), (cx - a * .82, cy - h * .2), (cx - a * .45, cy - h * .38), (cx, cy - h * .5), (cx + a * .45, cy - h * .38), (cx + a * .82, cy - h * .2), (cx + a, cy + h * .05), (cx + a, cy + h * .5)])


def quad(g, P, mat, n=None, F=None, tint=None, w=None, uv=None): g.face(arr(P), mat, uv=uv, tint=tint, w=w, F=F, n=n)


# ------------------------------------------------------------------ windows
def head_hole(cx, w, y0, y1, head):
    """One light: rectangle, or with a round, four-centred or cusped head inside its height."""
    if head in ('flat', None): return Polygon(rect(cx - w / 2, y0, cx + w / 2, y1))
    if head == 'round': return Polygon(np.concatenate([[(cx - w / 2, y0), (cx + w / 2, y0)], arch(w, y1 - w * .5, 'round', w * .5, 4) + [cx, 0]]))
    if head == 'tudor': return Polygon(np.concatenate([[(cx - w / 2, y0), (cx + w / 2, y0)], arch(w, y1 - w * .42, 'pointed', w * .42, 3) + [cx, 0]]))
    q = op_.light(cx, w, y0, y1 - w * .86, 'pointed', True); return Polygon(q.exterior).simplify(.008)


class Goth(op_.Opening):
    """Mullioned casement window in a toothed limestone frame. tiers from the bottom up: ('light', height, head) or ('panel', height, motif).
    head: flat round tudor cusp perp. motif: plain shield pendant. Place it with put(): z is the foot of the limestone."""

    def __init__(s, n=3, lw=.42, tiers=(('light', 1.17, 'flat'),), mull=.12, rail=.13, rv=.075, sw=.17, tooth=.13, top=.19, sill=.2, recess=.17, open_=.0, hood=False, leads=(.112, .165), lit=None, widths=None, seed=0, frames=True, step=.29):
        s.__dict__.update({k: v for k, v in locals().items() if k != 's'}); s.W = arr(widths if widths is not None else [lw] * n); s.n = len(s.W); s.iw = float(s.W.sum() + (s.n - 1) * mull); s.ih = sum(t[1] for t in tiers) + rail * (len(tiers) - 1)
        s.w, s.h = s.iw + 2 * rv, s.ih + 2 * rv; s.margin = sw; s.vary = open_ > 0; s.ow, s.oh = s.w + 2 * sw, s.h + top + sill; s.X = np.concatenate([[0], np.cumsum(s.W + mull)[:-1]]) - s.iw / 2 + s.W / 2

    def cuts(s, lod): return [Cut(rect(-s.w / 2, 0, s.w / 2, s.h), s.recess, s.rv * .7, LIME)] if lod < 2 else []
    def drips(s): e = s.ow / 2; return [(-e, .07, -s.sill, .75, 1.2), (e, .07, -s.sill, .75, 1.0), (0, s.ow * .4, -s.sill, .52, .7)]
    def block(s, v, lo, hi): return (None, None) if hi <= v - s.sill + .02 or lo >= v + s.h + s.top - .02 else (-s.w / 2 - s.sw, s.w / 2 + s.sw)

    def frame_ring(s, lod):
        """Outline of the limestone: long and short stones up the jambs, one band over the head, one under the sill."""
        a, lo, hi = s.w / 2 + s.sw, -s.sill, s.h + s.top
        if lod or not s.tooth: return rect(-a, lo, a, hi)
        r = np.random.default_rng(s.seed + int(1000 * (s.w + 7 * s.h))); R = [(-a, lo), (a, lo)]
        for sg in (1, -1):
            y, k, P = lo + s.sill * .9, 0, []
            while y < hi - s.top - .12:
                h = s.step * r.uniform(.75, 1.25); h = min(h, hi - s.top - y); x = a + (s.tooth * r.uniform(.8, 1.2) if k % 2 else 0); P += [(sg * x, y), (sg * x, y + h)]; y += h; k += 1
            P += [(sg * (a + (s.tooth * .6 if sg > 0 else 0)), hi - s.top), (sg * (a + (s.tooth * .6 if sg > 0 else 0)), hi)] if len(P) else [(sg * a, hi)]
            R += P if sg > 0 else P[::-1]
        return tidy(R, 1e-3)

    def draw(s, g, lod):
        a = s.w / 2; T = LIME
        if lod == 2:
            g.plate(rect(-s.ow / 2, -s.sill, s.ow / 2, s.h + s.top), 0, .012, T, sides=False)
            y = s.rv
            for kind, h, _ in s.tiers:
                if kind == 'light': g.glass(rect(-a, y, a, y + h), .024, (s.w, h), org=(-a, y), lights=(s.n, 1), bar=s.mull, frame=.05, color=LIMEC, lit=s.lit)
                y += h + s.rail
            return
        R = s.frame_ring(lod); g.plate(Polygon(R, [rect(-a, 0, a, s.h)]), -.03 if lod == 0 else 0, .014, T, bevel=0, sides=lod == 0, tint=op_.tone(g, .04), w=.42)
        # sloping sill stone in the reveal
        g.quads(*[arr([[(-a, p[1], p[0]), (a, p[1], p[0])]]) for p in ((-s.recess - .01, .07), (.03, -.035))], (0, .9, .4), (0, .9, .4), arr([[(0, 0), (s.w, 0)]]), arr([[(0, .2), (s.w, .2)]]), T, None, .55) if lod == 0 else None
        z = -s.recess; y = s.rv; H, blind, gl = [], [], []; e = s.rv * .3
        for kind, h, m in s.tiers:
            if kind == 'light':
                if lod == 0:
                    for x, w in zip(s.X, s.W):
                        if m == 'perp':   # light with a cusped head and little upright lights over it
                            y1 = y + h; q = y1 - w * 1.32; H += [head_hole(x, w, y, q, 'cusp')] + [head_hole(x + sg * w * .27, w * .36, q + w * .12 - (.0 if True else 0), y1, 'tudor') for sg in (-1, 1)]
                        else: H.append(head_hole(x, w, y, y + h, m))
                gl.append((y, h))
            else:
                if lod == 0: H += [Polygon(rect(x - w / 2, y, x + w / 2, y + h)) for x, w in zip(s.X, s.W)]
                blind.append((y, h, m))
            y += h + s.rail
        if lod: G = [rect(-a + e, y, a - e, y + h) for y, h in gl]; B = [rect(-a, y - s.rail, a, y + h + s.rail) for y, h, _ in blind]
        if lod:
            for (y, h), q in zip(gl, G): g.glass(q, z + .01, (s.w, h), org=(-a, y), lights=(s.n, 1), bar=s.mull, frame=.06, color=LIMEC, lit=s.lit)
            for q in B: g.plate(q, z - .02, z + .02, T, sides=False)
            return
        c = .032; g.plate(Polygon(rect(-a + e, -.01, a - e, s.h + .01)).difference(shapely.unary_union(H)), z - .15, z, T, chamfer=(c, c * 1.2), w=.38)
        k = int(g.rng.integers(s.n)) if s.open_ and g.rng.random() < s.open_ else -1
        for y, h in gl:
            nl = (max(1, round(s.iw / s.leads[0])), max(1, round(h / s.leads[1]))); g.panes += 1; room = g.panes
            for i, (x, w) in enumerate(zip(s.X, s.W)):
                q = rect(x - w / 2, y, x + w / 2, y + h)
                if i == k and (y, h) == gl[-1]: s.open_leaf(g, x, w, y, h, z, room, nl); continue
                g.glass(q, z - .1, (s.iw, h), org=(-s.iw / 2, y), lights=nl, room=room, bar=.008, color=LEADC, lit=s.lit)
                if s.frames: g.plate(Polygon(offset(q, -.012), [offset(q, -.04)]), z - .1, z - .075, g.sty['frame'], bevel=0, sides=False)
        for y, h, m in blind:
            g.plate(rect(-a, y, a, y + h), z - .12, z - .085, T, sides=False, bevel=0, tint=arr([.93] * 3))
            for x, w in zip(s.X, s.W): motif(g, m, x, y, w, h, z)
        if s.hood: op_.hood(g, s.w + 2 * s.sw - .06, s.h + s.top - .1, 'flat', None, T, d=.09, out=.08, drop=.22)

    def open_leaf(s, g, x, w, y, h, z, room, nl):
        """A casement somebody left open."""
        g.plate(rect(x - w / 2, y, x + w / 2, y + h), z - .3, z - .26, ('metal_dark', (.25, .24, .22)), sides=False); sg = 1 if g.rng.random() < .5 else -1; F = Frame((x - sg * w / 2, 0, z - .06), (sg, 0, 0), (0, 1, 0), (0, 0, 1)); t = math.radians(g.rng.uniform(50, 85)); X = arr([sg * math.cos(t), 0, math.sin(t)]); F = Frame((x - sg * w / 2, 0, z - .06), X, (0, 1, 0)); q = rect(.0, y, w, y + h); g.plate(Polygon(q, [offset(q, -.035)]), -.012, .012, g.sty['frame'], F=F, bevel=0, back=True)
        for f in (F, Frame(F.p((w, 0, 0)), -F.A[0], (0, 1, 0))): g.glass(rect(.03, y + .03, w - .03, y + h - .03), 0, (w, h), F=f, org=(0, y), lights=(max(1, round(w / s.leads[0])), nl[1]), room=room, bar=.008, color=LEADC)


LIMEC = tuple(arr((.475, .435, .36)) * arr(LIME[1]))


def motif(g, m, x, y, w, h, z):
    if m == 'plain' or not m: return
    if m == 'shield':
        g.plate(shield(x, y + h * .74, w * .56, min(h * .34, w * .72)), z - .09, z - .035, LIME, bevel=.008); g.plate(Polygon(rect(x - w / 2, y + h - .1, x + w / 2, y + h)).difference(head_hole(x, w * .86, y - .5, y + h - .005, 'tudor')), z - .1, z - .05, LIME, bevel=0)
    elif m == 'pendant':   # hanging cusps over a bare panel
        q = Polygon(rect(x - w / 2, y + h * .42, x + w / 2, y + h)); H = [head_hole(x + sg * w * .25, w * .34, y + h * .5, y + h * .97, 'cusp') for sg in (-1, 1)] + [head_hole(x + d * w * .5, w * .4, y - .5, y + h * .56, 'tudor') for d in (-.5, .5)]; g.plate(q.difference(shapely.unary_union(H)).buffer(0), z - .1, z - .03, LIME, bevel=0)


def put(w, win, us, zs):
    """Place a Goth by the foot of its limestone frame, us = metres along the wall, zs = height."""
    for u in np.atleast_1d(us):
        for z in np.atleast_1d(zs): w.put(win, float(u), float(z) + win.sill)
    return w


def two_storey(n=2, lw=.44, low=1.1, mid=1.55, high=1.42, motif='shield', head='round', **k): return Goth(n, lw, (('light', low, 'flat'), ('panel', mid, motif), ('light', high, head)), **k)


# ------------------------------------------------------------------ buttress caps
def gablet(b, F, w, h, d, mat=None, legs=True, tip=.09):
    """Steep limestone gable on a buttress. F: wall frame at the middle of its foot, on the face of the lower stage; d = how far it runs back."""
    m = mat or LIME; a = w / 2
    if b.lod == 2: return
    if b.lod: b.g.plate([(-a, 0), (a, 0), (tip / 2, h), (-tip / 2, h)], -d, .02, m, F=F, bevel=0); return
    q = [(-a - .02, 0), (-a * .5, 0), (-a * .5, h * .2), (-a * .24, h * .2), (-a * .24, h * .42), (a * .24, h * .42), (a * .24, h * .2), (a * .5, h * .2), (a * .5, 0), (a + .02, 0), (tip / 2, h), (-tip / 2, h)] if legs else [(-a - .02, 0), (a + .02, 0), (tip / 2, h), (-tip / 2, h)]
    if legs: b.g.plate(rect(-a * .52, 0, a * .52, h * .43), -d, .006, b.sty['wall'], F=F, bevel=0, sides=False)
    b.g.plate(q, -d, .03, m, F=F, bevel=.01, w=.5)


def weathering(b, F, w, h, d, mat=None, drip=.07, t=.1):
    """Sloping limestone top of a buttress stage: F wall frame at the middle of its foot on the lower face, going back d while it rises h."""
    S = Frame(F.o, F.A[2], F.A[1]); m = mat or LIME; a = w / 2
    if b.lod == 2: b.g.plate([(-d, 0), (0, 0), (-d, h)], -a, a, m, F=S, sides=True, front=False); return
    b.g.plate(arr([(-d - .02, -.0), (drip, -.0), (drip, t), (-d, h), (-d - .02, h)]), -a - .02, a + .02, m, F=S, back=True, bevel=.012, w=.55)


# ------------------------------------------------------------------ pierced parapet
def pier_panel(kind, w, h):
    """Openings of one parapet panel, centred on x, standing on y = 0. kinds A and X alternate, N is the narrow one."""
    B = sbox(-w / 2 + .035, .03, w / 2 - .035, h - .03)
    if kind == 'N': bars = [bar([(-w, h * .36), (w, h * .36)], .05), bar([(-w, h * .7), (w, h * .7)], .05)]
    elif kind == 'A': bars = [bar(bez((-w * .52, h * .06), (-w * .1, h * .3), (0, h * .62)), .05), bar(bez((w * .52, h * .06), (w * .1, h * .3), (0, h * .62)), .05), bar([(0, h * .6), (0, h * 1.05)], .055), bar(bez((-w * .5, h * .62), (-w * .3, h * .8), (-w * .06, h * .74)), .035), bar(bez((w * .5, h * .62), (w * .3, h * .8), (w * .06, h * .74)), .035)]
    else: bars = [bar(bez((-w * .5, h * .02), (-w * .02, h * .3), (-w * .02, h * .5), (-w * .5, h * .98), n=8), .045), bar(bez((w * .5, h * .02), (w * .02, h * .3), (w * .02, h * .5), (w * .5, h * .98), n=8), .045), bar([(-w * .12, h * .5), (w * .12, h * .5)], .07)]
    return holes_of(B, bars, .014, .007, .003)


def parapet(b, R, z, h, piers, t=.15, wide=.6, narrow=.27, closed=True, blind=()):
    """Limestone parapet along ring R (outer face): base rail, pierced panels, coping. piers: set of edge numbers drawn as solid-edged piers with one wide panel."""
    g = b.g; m = LIME; R = arr(R); base, cope = .12, .15; ph = h - base - cope
    if b.lod == 2: g.sweep(R, [(0, 0), (0, h), (-t * 2, h), (-t * 2, 0)], m, z=z, closed=closed); return
    g.sweep(R, [(0, 0), (.03, 0), (.03, base * .6), (0, base), (-t, base), (-t - .03, base * .6), (-t - .03, 0)] if b.lod == 0 else [(0, 0), (0, base), (-t, base), (-t, 0)], m, z=z, closed=closed, w=.5)
    g.sweep(R, [(-.01, 0), (.05, .02), (.05, .07), (-t / 2, cope), (-t - .05, .07), (-t - .05, .02), (-t + .01, 0)] if b.lod == 0 else [(0, 0), (.04, 0), (.04, cope), (-t - .04, cope), (-t - .04, 0)], m, z=z + h - cope, closed=closed, w=.62)
    if b.lod: g.sweep(R, [(-.02, 0), (-.02, ph), (-t + .02, ph), (-t + .02, 0)], m, z=z + base, closed=closed, tint=arr([.62] * 3)); return
    for i, (a, c) in enumerate(seg(R, closed)):
        L = np.linalg.norm(c - a)
        if L < .12: continue
        F = Frame.wall(a, c, z + base); ks = []
        if i in piers or L < .75: ks = [('A' if i % 2 else 'X', L)] if L > .42 else [('S', L)]
        else:
            n = max(1, int(round((L - narrow) / (wide + narrow)))); s = L / (n * wide + (n + 1) * narrow); ks = [('N', narrow * s)]
            for q in range(n): ks += [('AX'[q % 2], wide * s), ('N', narrow * s)]
        x = 0; H = []
        for k, w in ks:
            if k != 'S': H += [shapely.affinity.translate(q, x + w / 2, 0) for q in b_cache(b, ('pp', k, round(w, 3), round(ph, 3)), lambda k=k, w=w: pier_panel(k, w, ph))]
            x += w
        S = sbox(0, 0, L, ph)
        if i in blind: g.plate(rect(0, 0, L, ph), -t, -.05, m, F=F, bevel=0, back=True, tint=arr([.9] * 3))
        g.plate(S.difference(shapely.unary_union(H)) if H else S, -t + .02, -.02, m, F=F, bevel=0, back=i not in blind, chamfer=(.012, .02) if H else None, w=.45)


def b_cache(b, key, fn):
    if key not in b.parts_: b.parts_[key] = fn()
    return b.parts_[key]


# ------------------------------------------------------------------ lantern on a bracket
def lantern(b, F, s=1.0, arm=.42, mat=('iron_black', (1.2, 1.5, 1.3)), power=1):
    """Wrought lantern hanging from a wall bracket. F: wall frame at the bracket's plate."""
    if b.lod: return
    def make(p):
        p.box(-.05, .05, -.12, .12, 0, .02, mat, bevel=.004); p.tube([(0, 0, .02), (0, .0, arm)], .012, mat, n=5); p.tube([(0, .1, .02), (0, .16, arm * .35), (0, .08, arm * .7), (0, 0, arm * .8)], .009, mat, n=5); c = Frame((0, 0, arm), (1, 0, 0), (0, 0, -1)); w, h = .13, .34
        p.prism(ngon(0, 0, w * 1.18, 6), -.1, -.05, mat, F=c, bottom=True, bevel=0); p.prism(ngon(0, 0, w * .5, 6), -.05, .02, mat, F=c, bevel=0); p.prism(ngon(0, 0, w * 1.05, 6), -.12 - h, -.09 - h, mat, F=c, bottom=True, bevel=0)
        R0 = ngon(0, 0, w, 6)
        for a, e in seg(R0): f = c * Frame.wall(a, e, 0); L = np.linalg.norm(e - a); p.glass(rect(.01, -.1 - h, L - .01, -.1), -.005, (L, h), F=f, org=(0, -.1 - h), lights=(1, 1), lit=1, frost=1, blind=0); p.box(-.009, .009, -.1 - h, -.1, -.01, .012, mat, F=f, bevel=0, skip='ud')
    b.g.merge(b.cached(('lantern', s, arm), make), F); q = F.p((0, -.28, arm)); b.lamp(*q, power)


# ------------------------------------------------------------------ slate roofs and dormers
def roof(m, pitch, gables, over=.24, **k):
    return m.roof('gable', pitch, gables=gables, **dict(dict(overhang=over, verge=.04, eave='gutter', soffit=('wood_weathered', (.35, .3, .26))), **k))


def lead_dormer(r, side, at, n=2, up=.75, w=None, h=1.18, lw=.36, copper=('copper_patina', (.55, .62, .55)), pitch=52, kind='hip'):
    """Small casement dormer with green copper frame and a lead cap."""
    win = casement(n * (lw + .06) + .02, h - .22, cols=n, lights=(3, 5), recess=.03, sill=None, frame=STEEL, fw=.03, bar=.012); w = w or win.w + .16
    return r.dormers(side, win, at=at, w=w, h=h, up=up, kind=kind, pitch=pitch, wall=copper, mat='lead', overhang=.07, eave='thin')


def rake(b, w, a, c, z1, z2, t=.34, h=.12, kneel=True):
    """Coping stones on a gable that is part of wall w: shoulders at u = a and c, height z1, apex z2."""
    if b.lod == 2: return
    g = b.g; F = w.F; pr = [(-.24, -t), (0, -t - .04), (h * .8, -t - .04), (h, -t / 2), (h * .8, .06), (0, .06), (0, 0)] if b.lod == 0 else [(-.2, -t), (h, -t), (h, .05), (0, .05)]
    g.sweep([(c, z1), ((a + c) / 2, z2), (a, z1)], pr, LIME, F=F, turn=5, w=.6)
    if kneel and b.lod == 0: [g.box(x - .14, x + .14, z1 - .24, z1 + .15, -t - .03, .072, LIME, F=F, bevel=.012, w=.55) for x in (a, c)]


def top_line(w, items):
    """Let a wall rise above its eave: items = [(u0, u1, z_shoulder, z_apex or None)] from left to right."""
    z = w.z1; T = [(0., z)]
    for a, c, s, p in sorted(items): T += [(a, z), (a, s)] + ([((a + c) / 2, p)] if p else []) + [(c, s), (c, z)]
    T += [(w.L, z)]; w.top = [T[0]] + [q for p, q in zip(T[:-1], T[1:]) if abs(p[0] - q[0]) + abs(p[1] - q[1]) > 1e-6]; return w


class Place:
    """Lyon and McFaddin are twins: the halls are written once, for Lyon, and turned over the axis of the gate for McFaddin (flip)."""
    def __init__(s, flip=False, o=(0, 0)): s.k, s.o = -1 if flip else 1, arr(o)
    def p(s, x, y): return (x - s.o[0], s.k * y - s.o[1])
    def ring(s, R): return ccw(arr([s.p(*q) for q in R]))
    def rect(s, x0, y0, x1, y1): return s.ring(rect(x0, y0, x1, y1))
    def side(s, c): return c if s.k > 0 else c.replace('N', '#').replace('S', 'N').replace('#', 'S')
    def u(s, w, x=0., y=0.): return ux(w, *s.p(x, y))


def wall_dormer(b, r, side, w, x0, x1, z1, z2=None, over=.24, mat=None, cope=.12):
    """Roof and cheeks behind a piece of wall that rises above the eave (see top_line): gabled when z2 is given, else nearly flat under lead.
    x0, x1: distances along wall w. r: the main roof."""
    f = r.face(side); u0, u1 = sorted(float((arr(w.xy(x)) - f.p0) @ unit(f.p1 - f.p0)) for x in (x0, x1)); W = u1 - u0; drop = .16 if z2 else 0.; dummy = op_.Opening(); dummy.w, dummy.h = .1, .1
    m = r.dormers(side, dummy, at=[(u0 + u1) / 2], w=W, h=z1 - w.z1 - drop, front=over, kind='gable' if z2 else 'flat', pitch=math.degrees(math.atan2(z2 - z1, W / 2)) if z2 else 45, wall=b.sty['wall'], overhang=.0 if z2 else .02, verge=-.02, eave=None, mat=(mat or b.sty['roof']) if z2 else 'lead')[0]
    m.walls[0].ops.clear(); m.walls[0].off(); return m


# ------------------------------------------------------------------ the twin halls
X0, X1, Y0, Y1, YR, EAVE, RIDGE = -16.0, 8.85, 25.65, 35.45, 30.58, 11.08, 17.85
PITCH = math.degrees(math.atan((RIDGE - EAVE) / (YR - Y0)))


def tier3(h=1.06, n=3, lw=.45, **k): return Goth(n, lw, (('light', h, 'flat'),), **k)


def hall(b, pl, lyon=True):
    """Four storeys under a steep slate roof, written for Lyon: west gable down the slope, court to the south, tower at the south-east corner."""
    g, lod = b.g, b.lod; S, N = pl.side('S'), pl.side('N'); m = b.mass(pl.rect(X0, Y0, X1, Y1), top=EAVE, name='hall'); s, n, w, e = m[S], m[N], m['W'], m['E']; op = .22
    w3 = tier3(open_=op, seed=1); w2 = tier3(n=2, open_=op, seed=2); w1 = tier3(n=1, lw=.5, seed=3); att = tier3(1.1, seed=4); att2 = tier3(1.2, n=2, lw=.47, open_=.3, seed=5)
    tall3 = Goth(3, .45, (('light', 1.12, 'flat'), ('panel', 1.55, 'shield'), ('light', 1.42, 'round')), seed=6); tall2 = Goth(2, .47, (('light', 1.12, 'flat'), ('panel', 1.55, 'pendant'), ('light', 1.42, 'round')), seed=7, open_=.3); tall2s = Goth(2, .44, (('light', 1.12, 'flat'), ('panel', 1.5, 'shield'), ('light', 1.4, 'round')), seed=8)
    # court side: a two-storey window in each of three bays, attic windows that break the eave, gable over the first
    A, B, C = -12.88, -8.75, -5.05; u = lambda x: pl.u(s, x, Y0)
    put(s, tall2, u(A), 4.0); put(s, tall3, [u(B), u(C)], 4.0); put(s, w3, [u(B), u(C)], 1.1); put(s, att2, u(A), 10.05); put(s, att, [u(B), u(C)], 10.1)
    gab = lambda x, h, z1, z2: (*sorted((u(x - h), u(x + h))), z1, z2); top_line(s, [gab(A, 1.42, 12.72, 14.85), gab(B, 1.16, 11.93, None), gab(C, 1.16, 11.93, None)])
    # far side: two big gabled dormers, attic windows between
    v = lambda x: pl.u(n, x, Y1); D1, D2, F1, F2 = -6.1, 1.72, -13.0, -9.85; put(n, w3, [v(F1), v(F2)], [1.1, 4.05, 7.1]); put(n, w3, [v(D1), v(D2)], [4.05, 7.1, 10.1]); put(n, att, [v(F1), v(F2)], 10.1); put(n, w2, [v(D1), v(D2)], 12.75); put(n, w1, v(-2.2), [4.05, 7.1]); put(n, w3, v(5.9), [4.05, 7.1]); put(n, w1, v(D2), 1.75)
    gbn = lambda x, h, z1, z2: (*sorted((v(x - h), v(x + h))), z1, z2); top_line(n, [gbn(D1, 1.55, 13.75, 16.1), gbn(D2, 1.55, 13.75, 16.1), gbn(F1, 1.16, 11.93, None), gbn(F2, 1.16, 11.93, None)])
    # west gable, one storey more below
    y = lambda q: pl.u(w, X0, q); put(w, tier3(1.02, seed=9), y(YR + .05), 13.1); put(w, w2, y(28.75), 10.2); put(w, w1, y(32.5), 10.25); put(w, tall2s, y(28.75), 4.5); put(w, tier3(1.02, seed=10), y(28.7), 1.5); put(w, tier3(1.3, n=2, seed=11), y(28.75), -2.0)
    # east gable to the road
    y = lambda q: pl.u(e, X1, q); put(e, w3, y(YR), 13.05); put(e, w3, [y(28.85), y(32.15)], [10.0, 6.98]); cross(b, e, y(YR), 15.75); cross(b, w, pl.u(w, X0, YR), 15.95, False)
    # roof
    r = roof(m, PITCH, ['W', 'E']); wall_dormer(b, r, S, s, u(A - 1.42), u(A + 1.42), 12.72, 14.85); [wall_dormer(b, r, S, s, u(q - 1.16), u(q + 1.16), 11.93) for q in (B, C)]; [wall_dormer(b, r, N, n, v(q - 1.55), v(q + 1.55), 13.75, 16.1) for q in (D1, D2)]; [wall_dormer(b, r, N, n, v(q - 1.16), v(q + 1.16), 11.93) for q in (F1, F2)]
    rake(b, s, *sorted((u(A - 1.42), u(A + 1.42))), 12.72, 14.85); [rake(b, n, *sorted((v(q - 1.55), v(q + 1.55))), 13.75, 16.1) for q in (D1, D2)]
    for wl, us in ((s, [u(B), u(C)]), (n, [v(F1), v(F2)])):
        for q in us: attic_head(b, wl, q, 1.2, 11.93)
    f = r.face(S); lead_dormer(r, S, [float((arr(pl.p(q, Y0)) - f.p0) @ unit(f.p1 - f.p0)) for q in (-8.5, -5.0)], up=2.45)
    east_parapet(b, pl, e)
    # the tall bay in the corner by the tower
    d = b.mass(pl.rect(-2.27, 24.9, 1.6, 28.6), top=15.0, name='bay'); [d[q].off() for q in (N, 'E')]; ds, dw = d[S], d['W']; q = lambda x: pl.u(ds, x, 24.9); up2 = Goth(2, .47, (('light', 1.18, 'flat'), ('panel', 1.2, 'shield'), ('light', 1.55, 'round')), seed=12)
    put(ds, tall2, q(-.85), 3.65); put(ds, up2, q(-.72), 10.0); gg = sorted((q(-2.27), q(1.05))); top_line(ds, [(gg[0], gg[1], 15.0, 17.35)]); rake(b, ds, gg[0], gg[1], 15.0, 17.35)
    ds.put(Oak(1.0, 2.1), q(-.75), .12)
    low_roof(b, pl)
    # base courses, corner buttresses, rainwater
    m.band('watertable', .95, h=.22, out=.09); m.band('plinth', .3, h=1.6, out=.12); d.band('watertable', .95, h=.22, out=.09); d.band('plinth', .3, h=1.6, out=.12)
    for wl, x in ((s, u(X0 + .42)), (n, v(X0 + .42)), (n, v(X1 - .42))): corner_buttress(b, wl, x)
    for x in (-14.95, -10.72, -2.85): s.downpipe(u(x), 10.4, mat=PIPE)
    for x in (-15.0, -11.4, -3.9, 4.0): n.downpipe(v(x), 10.4, mat=PIPE)
    return m, r


PIPE = ('copper_brown', (.6, .75, .7))


def attic_head(b, w, u, a, z):
    """Limestone cornice and lead over an attic window that breaks the eave."""
    if b.lod == 2: return
    b.g.sweep([w.xy(u - a), w.xy(u + a)], pf.cavetto(.16, .16) if b.lod == 0 else pf.flat(.14, .14), LIME, z=z - .15); b.g.box(-a, a, 0, .05, -.3, .19, 'lead', F=w.F.at(u, z, 0), bevel=.01, skip='')


def cross(b, w, u, z, arms=True):
    """Cross-shaped or plain slit near the top of a gable."""
    if b.lod: return
    F = w.F.at(u, z, 0); d = ('metal_dark', (.3, .3, .3)); b.g.box(-.045, .045, 0, 1.0, -.02, .006, d, F=F, bevel=0, skip='d'); b.g.box(-.14, .14, -.14, 0, -.02, .02, LIME, F=F, skip='d')
    if arms: b.g.box(-.16, .16, .56, .65, -.02, .006, d, F=F, bevel=0, skip='d')


def east_parapet(b, pl, e, h=.42, t=.34):
    """The gable towards the road stands above the slates, under a thin coping."""
    a, c = 0, e.L; tan = (RIDGE - EAVE) / (YR - Y0); F = e.F; T = arr([(0, EAVE), (c / 2, RIDGE), (c, EAVE)]); g = b.g; U = T + [0, h]; g.plate(ccw(np.concatenate([T - [0, .05], U[::-1]])), -t, -.002 if b.lod == 0 else 0, b.sty['wall'], F=F, back=True, bevel=0, wrap=True)
    if b.lod < 2: g.sweep(U[::-1], [(0, -t - .05), (.09, -t - .05), (.12, -t / 2), (.09, .05), (0, .05), (0, 0)] if b.lod == 0 else [(0, -t), (.1, -t), (.1, .04), (0, .04)], LIME, F=F, turn=5, w=.6)
    if b.lod == 0: [g.box(x - .2, x + .2, EAVE - .28, EAVE + h + .12, -t - .03, .07, LIME, F=F, bevel=.012) for x in (.2, c - .2)]


def low_roof(b, pl):
    """Between the ridge and the tower the slates give way to a nearly flat roof, 13 degrees by lidar, with a steep slate cheek to the west."""
    g = b.g; P = lambda x, y, z: (*pl.p(x, y), z); z = lambda y: 17.27 - (30.18 - y) * .235; n = lambda v: arr([v[0], pl.k * v[1], v[2]])
    quad(g, [P(-1.35, 25.0, z(25.0)), P(X1 - .2, 25.0, z(25.0)), P(X1 - .2, 30.18, 17.27), P(-1.35, 30.18, 17.27)], ('lead', (1.1, 1.12, 1.15)), n=n((0, -.23, 1)), w=.4)
    quad(g, [P(-2.27, 25.1, 15.0), P(-1.35, 25.1, z(25.1)), P(-1.35, 30.18, 17.27), P(-2.27, 28.52, 15.0)], b.sty['roof'], n=n((-.8, 0, .6)), w=.42)


def corner_buttress(b, w, u, z=((5.35, .92), (8.75, .5))):
    """Two-stage buttress at a hall corner, limestone slope and gablet."""
    w.buttress(u, .78, z[:1], cap=.9, trim=LIME); m = Mass_box(b, w, u, .78, z[1][1], z[0][0] - .1, z[1][0]); gablet(b, w.F.at(u, z[1][0] - .15, z[1][1]), .8, 1.25, z[1][1], legs=False)


def Mass_box(b, w, u, wd, out, z0, z1, mat=None):
    """Plain pier of wall stone against a wall."""
    m = Mass(b, [w.xy(u - wd / 2, out), w.xy(u + wd / 2, out), w.xy(u + wd / 2, -.05), w.xy(u - wd / 2, -.05)], z1, z0, wall=mat or w.mat, tint=w.m.tint, name='pier'); m.walls[2].off(); m.v0 = w.m.v0; m.is_part = True
    if b.lod: b.g.prism(m.R, z1 - .02, z1, LIME, sides=False)
    return m


class Oak(op_.Door):
    """Plank door with iron straps in a square or pointed limestone frame."""
    def __init__(s, w, h, head='flat', **k): super().__init__(w, h, head, **dict(dict(style='plank', leaves=1, surround=('stone',), sw=.22, trim=LIME, frame=LIME, recess=.3, splay=.09, fw=.05), **k))
