"""Collegiate Gothic parts of the gothic group (Willard Straight, Myron Taylor, Anabel Taylor). Rubble walls, dressed limestone round everything.
    from kit import *
    from kit_ext import gothic as go

  Great(w, h, ...)      big window in a deep moulded arch: grouped lights, tiers of arched heads, net or panel tracery, sloping sill, toothed surround
  Bay(w, h, parts=...)  tall arched recess between buttresses with several windows one above the other
  mull(w, h, n, ...)    square mullioned window with a toothed surround (long and short blocks) and a label if wanted
  coped(b, wall, pts)   coping, back face and finial block of a free gable or parapet; slope(...) gives the outline
  oriel(b, wall, u, ..) canted bay on a moulded foot, dressed stone, mullioned lights, parapet
  stack(b, ...)         clustered chimney; lantern(b, F), post(b, x, y, z): iron lanterns; shield, rosette, beast, arms: carving
  crenels(b, wall, ...) parapet with wide merlons and iron rails in the gaps; steps3(...) steps that wrap three sides"""
import math
import numpy as np
import shapely
from shapely.geometry import LineString, Polygon, box as sbox
from kit import *
from kit.core import Geo, TAU, WORLD, seg
from kit import openings as op, profiles as pf
from kit.openings import UP, around, light, tone

RISE = {'flat': 0, 'tudor': .28, 'pointed': .8, 'round': .5}
LEAD = (.05, .05, .052)


def sub(g, make, F):
    """Draw something in its own part and put it at F."""
    p = Geo(g.lod, int(g.rng.integers(1 << 30)), g.base, g.bevel); p.default, p.sty, p.wallmat = g.default, g.sty, getattr(g, 'wallmat', None); make(p); g.merge(p, F)


# ------------------------------------------------------------------ lights and tracery
def spans(W, groups, thin, thick):
    """Groups of lights between thick mullions -> [(x0, x1, n)]"""
    n = sum(groups); lw = (W - thin * (n - len(groups)) - thick * (len(groups) - 1)) / n; x = -W / 2; G = []
    for k in groups: w = k * lw + (k - 1) * thin; G.append((x, x + w, k)); x += w + thick
    return G


def lights(G, tiers, thin):
    """tiers: [(y0, y1, head, counts or None)] -> one polygon per light"""
    H = []
    for y0, y1, head, *c in tiers:
        for i, (a, b, n) in enumerate(G):
            k = c[0][i] if c and c[0] else n
            if not k: continue
            w = (b - a - (k - 1) * thin) / k; H += [light(a + w / 2 + j * (w + thin), w, y0, y1 - RISE[head] * w, head, False) for j in range(k)]
    return H


def net(G, y0, dy, bar, per=2, rows=8):
    """Net tracery: rows of ogee cells, each row shifted by half a cell. per: cells to a light."""
    C = []; t = np.linspace(-1, 1, 13); f = lambda s: (1 + np.cos(math.pi * abs(s))) / 2
    for a, b, n in G:
        q = (b - a + bar) / (n * per); box = sbox(a, y0 - dy, b, y0 + 99)
        for r in range(rows):
            for i in range(-1, n * per + 1):
                x = a - bar / 2 + (i + .5 + .5 * (r % 2)) * q; R = np.concatenate([np.stack([x + q / 2 * f(t), y0 + r * dy + t * dy], 1), np.stack([x - q / 2 * f(t[::-1]), y0 + r * dy + t[::-1] * dy], 1)[1:-1]]); c = Polygon(R).buffer(-bar / 2, join_style='mitre', mitre_limit=2).intersection(box)
                if not c.is_empty: C.append(c)
    return C


def panels(G, y0, bar, per=2):
    """Upright panels above the lights, up to the arch."""
    return [sbox(a + j * ((b - a + bar) / (n * per)), y0, a + (j + 1) * ((b - a + bar) / (n * per)) - bar, y0 + 99) for a, b, n in G for j in range(n * per)]


def foils(region, H, bar, n=1, r0=.0):
    """Quatrefoil (n of them, largest first) in what the lights leave free, then the odd corners as daggers."""
    free = region.difference(shapely.unary_union(H).buffer(bar, join_style='mitre')); out = []
    for _ in range(n):
        if free.is_empty: break
        c = shapely.maximum_inscribed_circle(free, .008); p = arr(c.coords)[0]; r = c.length
        if r < .07: break
        out.append(op.foil(*p, r * .97, 4, 90)); free = free.difference(Polygon(circle(*p, r + bar * .8, 28)))
    return out + [Polygon(q[0]).simplify(.004) for q in polys(free.buffer(-bar * .32).buffer(bar * .16)) if abs(area(q[0])) > .006]


def pierce(region, H, fill, bar):
    """Lights first, then what is left of the head between bars."""
    H = [h.intersection(region) for h in H]; used = shapely.unary_union(H).buffer(bar, join_style='mitre') if H else Polygon(); out = [q for h in H for q in polys(h)]
    for c in fill:
        for q in polys(c.intersection(region).difference(used)):
            if abs(area(q[0])) > .009 and Polygon(q[0]).buffer(-.022).area > 0: out.append(q)
    return [Polygon(q[0]).simplify(.003) for q in out]


# ------------------------------------------------------------------ stone round an opening
def toothed(g, w, y0, y1, bw=.2, tooth=.16, course=.42, mat=None, out=.012, head=None, rise=None, h=None, arch_n=None):
    """Long and short blocks up both jambs, voussoirs over the head. Every stone apart, joints 5 mm."""
    m = mat or g.sty['trim']
    if g.lod:
        for sg in (-1, 1): a, c = sorted((sg * w / 2, sg * (w / 2 + bw + tooth / 2))); g.plate(rect(a, y0, c, y1), -.04, out, m, bevel=0)
    else:
        n = max(1, int(round((y1 - y0) / course))); c = (y1 - y0) / n
        for sg in (-1, 1):
            k = int(g.rng.integers(2))
            for i in range(n):
                q = bw + (tooth * g.rng.uniform(.75, 1.1) if (i + k) % 2 == 0 else .0); a, e = sorted((sg * w / 2, sg * (w / 2 + q))); g.plate(rect(a, y0 + i * c + .0025, e, y0 + (i + 1) * c - .0025), -.05, out + g.rng.uniform(-.002, .003), m, bevel=.006, tint=tone(g, .05))
    if head and head != 'flat': op.voussoirs(g, w, h, head, rise, bw, arch_n, m, out=out, joint=.005)


def moulded(splay, depth, orders=3):
    """Profile of a deep jamb from the wall face in to the glass: fillet, hollow, fillet, again and again."""
    P = [(0., 0.)]; a, d = splay / orders, depth / orders
    for k in range(orders): p, q = (-a * (k + .26), -d * k), (-a * (k + 1), -d * (k + .74)); P += [p, *pf.curve(p, q, -.42 if k % 2 == 0 else .38, 5)[1:], (-a * (k + 1), -d * (k + 1))]
    return arr(P)


class Great(Opening):
    """Window in a deep moulded arch. w, h: opening at the wall face, from the foot of the sloping sill to the crown. splay, depth: how far the glass stands in and back.
    groups: lights between thick mullions, tiers: see lights(), y measured from the opening's foot. top: 'net' | 'panels' | None above y_top."""
    def __init__(s, w, h, head='pointed', rise=None, splay=.45, depth=.55, groups=(4,), tiers=(), top='net', y_top=None, dy=.4, per=2, thin=.1, thick=.24, slope=.35, bw=.2, tooth=.16, course=.42, hood=True, orders=3, proud=.1, plate_=.16, leads=(.155, .21), trim=None, lit=None, foot=.0, surround=True):
        s.__dict__.update({k: v for k, v in locals().items() if k != 's'}); s.margin = bw if surround else .02; s.H = None
        s.rs = op.rise_of(head, w, rise); s.spring = h - s.rs
    def path(s, lod, d=0):
        P = around(s.w, s.h, s.head, s.rise, (12, 4, 2)[lod]); P = offset(P, -d, closed=False) if d else P; P[0, 1] = P[-1, 1] = s.slope if d else 0; return P
    def cuts(s, lod):
        R = ccw(s.path(lod)); return [Cut(R, .01 if lod == 0 else s.depth, 0 if lod == 0 else min(s.splay, .3), s.trim or 'trim', bottom=False)]
    def drips(s): e = s.w / 2; return [(-e, .06, -.05, .75, 1.6), (e, .06, -.05, .75, 1.4), (0, s.w * .42, -.05, .6, .9)]
    def region(s, lod): return Polygon(s.path(lod, s.splay))
    def holes(s):
        if s.H is None:
            R = s.region(0); I = R.buffer(-.045, join_style='mitre'); G = spans(s.w - 2 * s.splay - .09, s.groups, s.thin, s.thick); H = lights(G, s.tiers, s.thin); y = s.y_top if s.y_top is not None else max(t[1] for t in s.tiers) + s.thin * .6; F = net(G, y + s.dy * .45, s.dy, s.thin * .72, s.per) if s.top == 'net' else panels(G, y, s.thin * .72, s.per) if s.top == 'panels' else []; s.H = pierce(I, H, F, s.thin * .75) if s.top != 'foil' else [h.intersection(I) for h in H] + foils(I.intersection(sbox(-99, s.tiers[-1][1] - G[0][1] * .5, 99, 99)), H, s.thin * .6, s.per); s.G = G
        return s.H
    def draw(s, g, lod):
        t = s.trim or g.sty['trim']; Q = s.region(lod); size = (s.w, s.h); org = (-s.w / 2, 0); g.panes += 1; room = g.panes; n = (max(1, round(s.w / s.leads[0])), max(1, round(s.h / s.leads[1]))); k = sum(s.groups); nt = len(s.tiers) + (s.top is not None)
        if lod == 2:
            g.plate(Polygon(ccw(s.path(2))).difference(Q), -.02, 0, t, sides=False, bevel=0); g.glass(Q, 0, size, org=org, lights=(k, nt), room=room, bar=s.thin, frame=s.thin, color=MATBY[t if isinstance(t, str) else t[0]]['albedo'], lit=s.lit); return
        if lod: g.glass(ccw(offset(ccw(s.path(1)), -min(s.splay, .3))), -s.depth, size, org=org, lights=(k, nt), room=room, bar=s.thin, frame=max(s.thin, s.splay - .3 + .05), color=MATBY[t if isinstance(t, str) else t[0]]['albedo'], lit=s.lit)
        else:
            P = s.path(0); g.sweep(P, moulded(s.splay, s.depth, s.orders) - [0, .0], t, turn=40, caps=False, bevel=0, tint=tone(g, .03)); H = s.holes(); c = min(.032, s.thin * .33); zd = -s.depth
            g.plate(Q.buffer(.012, join_style='mitre').difference(shapely.unary_union(H)), zd - s.plate_, zd, t, chamfer=(c, c * 1.4), w=.4)
            for q in H: g.glass(q.buffer(.01, join_style='mitre'), zd - s.plate_ * .72, size, org=org, lights=n, room=room, bar=.009, color=LEAD, lit=s.lit)
            for (a, b, _), (c0, d, _) in zip(s.G[:-1], s.G[1:]):   # the thick mullions stand forward
                for q in polys(sbox(b + .02, s.slope - .1, c0 - .02, 99).intersection(Q.buffer(.02))): g.plate(q, zd - .02, zd + s.proud, t, chamfer=(min(.07, (c0 - b) * .3), s.proud * .8), w=.42)
        # sloping sill
        S = Frame((s.w / 2, 0, 0), (0, 0, 1), (0, 1, 0)); z1 = -s.depth - .1; g.plate(ccw([(0, -.16), (.035, -.13), (.035, -.02), (0, .012), (-s.depth, s.slope), (z1, s.slope), (z1, -.16)]), 0, s.w, t, F=S, back=True, bevel=.008, w=.62) if lod == 0 else g.face([(-s.w / 2, 0, 0), (s.w / 2, 0, 0), (s.w / 2 - .3, s.slope, -s.depth), (-s.w / 2 + .3, s.slope, -s.depth)], t, n=(0, s.depth, s.slope))
        if s.surround: toothed(g, s.w, s.foot, s.spring, s.bw, s.tooth, s.course, t, .012, s.head, s.rise, s.h)
        if s.hood and lod == 0: op.hood(g, s.w, s.h, s.head, s.rise, t, off=s.bw - .05, d=.11, out=.1)


class Bay(Opening):
    """Tall recess with dressed jambs and arch; back wall of rubble with windows in it. parts: [(opening, y)] from the bottom up, y above the foot of the recess."""
    def __init__(s, w, h, head='pointed', rise=1.4, depth=.22, parts=(), jamb=.3, trim=None, hood=True, bw=.0, wall=None): s.__dict__.update({k: v for k, v in locals().items() if k != 's'}); s.margin = .02; s.spring = h - op.rise_of(head, w, rise)
    def ring(s, lod): return opening_ring(s.w, s.h, s.head, s.rise, (12, 4, 2)[lod])
    def cuts(s, lod):
        if lod == 2: return [Cut(c.ring + [0, y], .1) for q, y in s.parts for c in q.cuts(2)]
        return [Cut(s.ring(lod), s.depth, .0, s.trim or 'trim', bottom=False)]
    def draw(s, g, lod):
        t = s.trim or g.sty['trim']; w = s.wall or g.wallmat; z = -s.depth if lod < 2 else 0
        for q, y in s.parts: sub(g, lambda p, q=q: q.draw(p, lod), Frame((0, y, z)))
        if lod == 2:
            for sg in (-1, 1): a, c = sorted((sg * s.w / 2, sg * (s.w / 2 - s.jamb))); g.plate(rect(a, 0, c, s.spring), 0, .03, t, sides=False, bevel=0)
            return
        R = Polygon(s.ring(lod)); C = [(c, y) for q, y in s.parts for c in q.cuts(lod)]; O = shapely.unary_union([Polygon(c.ring + [0, y]) for c, y in C]) if C else Polygon(); g.plate(R.buffer(.01, join_style='mitre').difference(O), z - .03, z, w, sides=False, bevel=0)
        for c, y in C: g.sweep(c.ring + [0, y], [(0, 0), (-c.splay, -c.depth)], t if c.mat in (None, 'trim') else c.mat, F=Frame((0, 0, z)), closed=True, bevel=0, smooth=30)
        if s.jamb:   # dressed stone up the sides of the recess and round its arch
            P = around(s.w, s.h, s.head, s.rise, (12, 4)[lod]); I = offset(P, -s.jamb, closed=False); pr = moulded(s.jamb, .0, 1)
            J = Polygon(np.concatenate([P, I[::-1]])).difference(O)
            if lod: g.plate(J, z, z + .05, t, bevel=0)
            else:
                for sg in (-1, 1):   # jambs stone by stone
                    n = max(1, int(round(s.spring / .46))); c = s.spring / n
                    for i in range(n): a, e = sorted((sg * (s.w / 2 + .01), sg * (s.w / 2 - s.jamb))); q = sbox(a, i * c + .0025, e, (i + 1) * c - .0025).difference(O); [g.plate(r, z - .02, z + .06, t, chamfer=(.05, .05), tint=tone(g, .05)) for r in polys(q)]
                H = J.intersection(sbox(-9, s.spring, 9, 99)); [g.plate(r, z - .02, z + .06, t, chamfer=(.05, .05), tint=tone(g, .03)) for r in polys(H)]
        if s.hood and lod == 0: op.hood(g, s.w, s.h, s.head, s.rise, t, off=-.02, d=.12, out=.1, stops=False)
        if s.hood and lod == 1: op.hood(g, s.w, s.h, s.head, s.rise, t, off=-.02, d=.16, out=.06, stops=False)


def mull(w, h, n=2, transom=(), head='flat', light_head='tudor', label=False, tooth=(.27, .15, .38), sill=True, **k):
    """Mullioned window, dressed blocks long and short up the sides, a lintel, a label if wanted."""
    k = dict(dict(recess=.2, splay=.06, mull=.1, surround=('quoins', 'lintel') + (('hood',) if label else ()), quoin=tooth, sill=sill, sill_h=.16, sill_out=.05), **k); return mullioned(w, h, n, transom, head=head, light_head=light_head, **k)


# ------------------------------------------------------------------ gables, chimneys
def coped(b, w, pts, t=.46, drop=1.1, h=.16, out=.07, block=None, kneel=(0, 0), ends=True, trim=None):
    """Free top of a wall (gable, parapet): coping along pts [(u, z)] from left to right, the back face t behind it and drop deep, the two ends. Set w.top yourself.
    block: (width, height) of the stone on the highest point. kneel: how far the first and last stones reach past the ends."""
    tr = trim or b.sty['trim']; T = arr(pts)
    def draw():
        g = b.g; lod = b.lod; pr = [(0, -t - out), (h * .7, -t - out), (h, -t * .5), (h * .7, out), (h * .16, out), (0, out - .035), (0, 0)] if lod == 0 else [(0, -t - out), (h, -t - out), (h, out), (0, out)]; Q = T.copy(); Q[0, 0] -= kneel[0]; Q[-1, 0] += kneel[1]
        g.sweep(Q[::-1], pr, tr, F=w.F, turn=5, w=.6); B = np.concatenate([T, (T - [0, drop])[::-1]])
        for R in polys(poly(B)): V, I = core.tri2d(R); g.add(np.c_[V, np.full(len(V), -t)], (0, 0, -1), V + [w.u0, -w.m.v0], I, w.mat, w.m.tint, .5, w.F)
        if ends:
            for (u, v), sg in ((T[0], -1), (T[-1], 1)): g.face([(u, v - drop, -t), (u, v - drop, 0), (u, v, 0), (u, v, -t)], w.mat, uv=arr([(0, v - drop), (t, v - drop), (t, v), (0, v)]) - [0, w.m.v0], tint=w.m.tint, F=w.F, n=(sg, 0, 0))
        for k, (a, c) in enumerate(((T[0], T[1]), (T[-2], T[-1]))):   # shoulder stones
            if len(T) > 2 and abs(a[1] - c[1]) < .02 and lod < 2 and kneel[k]: g.box(a[0] - (kneel[0] if k == 0 else 0) - .02, c[0] + (kneel[1] if k else 0) + .02, a[1] - .34, a[1] + h * .8, -t - out, out, tr, F=w.F, bevel=.014, w=.55)
        if block and lod < 2:
            ap = T[np.argmax(T[:, 1])]; bw, bh = block; f = lambda x, z0, z1, e, mt, d=0: g.box(ap[0] - x - e, ap[0] + x + e, z0, z1, -t * .5 - bw * .42 - e, -t * .5 + bw * .42 + e + d, mt, F=w.F, bevel=.012, w=.5); f(bw / 2, ap[1] - .5, ap[1] + bh * .84, 0, tr); f(bw / 2, ap[1] + bh * .82, ap[1] + bh, .05, tr)
            if lod == 0: g.box(ap[0] - bw * .24, ap[0] + bw * .24, ap[1] - .3, ap[1] + bh * .76, -t * .5 + bw * .42 - .01, -t * .5 + bw * .42 + .012, w.mat, F=w.F, bevel=.004, skip='b')
    b.extras.append(draw); return w


def slope(L, c, za, zs, tan, z0=None):
    """Outline of a gable with shoulders at zs, tip at (c, za): [(u, z)] over a wall of length L."""
    r = (za - zs) / tan; return [(0, zs), (c - r, zs), (c, za), (c + r, zs), (L, zs)]


def stack(b, x0, x1, y0, y1, z0, z1, n=3, groove=.1, side='x', cap=.34, flues=None, trim=None, wall=None, pots=False, name='stack'):
    """Clustered chimney: n shafts side by side with grooves between them, moulded cap. side: the axis along which the shafts stand."""
    t = trim or b.sty['trim']; L, W = (x1 - x0, y1 - y0) if side == 'x' else (y1 - y0, x1 - x0); gw = groove * 1.1; s = (L - gw * (n - 1)) / n; R = []
    if b.lod == 0 and n > 1:
        for i in range(n):
            a = i * (s + gw); R += [(a, 0), (a + s, 0)] + ([(a + s, groove), (a + s + gw, groove)] if i < n - 1 else [])
        R += [(L - u, W - v) for u, v in R]
    else: R = [(0, 0), (L, 0), (L, W), (0, W)]
    R = arr(R); R = R + [x0, y0] if side == 'x' else R[:, ::-1] * [1, 1] + [x0, y0]; m = b.mass(R, z1 - cap, z0, name=name, wall=wall); m.is_part = True; bx = rect(x0, y0, x1, y1); g = b.g
    for q in m.walls: q.weather = lambda U, V, q=q: np.clip(b.g.base + .1 + .42 * np.clip(1 - (z1 - V) / 1.5, 0, 1), 0, 1)
    if b.lod: m.cap(mat=t); g.prism(offset(bx, .08), z1 - cap, z1, t, bottom=True); return m
    g.sweep(bx, [(0, 0), (.04, .01), (.05, .06), (.03, .09), (.03, cap * .45), *pf.curve((.04, cap * .48), (.13, cap * .74), -.3, 4), (.14, cap * .8), (.14, cap * .94), (.1, cap), (-.12, cap + .015)], t, z=z1 - cap, closed=True, w=.55); g.prism(offset(bx, -.1), z1 - .12, z1 - .06, ('lead', (.6, .6, .6)))
    k = flues or n; c = spread(k, L); y = W / 2
    for u in c:
        p = (x0 + u, y0 + y) if side == 'x' else (x0 + y, y0 + u); r = min(s, W) * .28
        if pots: g.lathe([(r, 0), (r, .34), (r * 1.12, .36), (r * 1.12, .44), (r * .84, .44), (r * .8, .1)], 'terracotta', Frame((*p, z1 - .06)), seg_=14, w=.6)
        else: g.lathe([(r * 1.1, 0), (r * 1.1, .12), (r * .8, .12), (r * .78, -.3)], ('terracotta', (.8, .75, .7)), Frame((*p, z1 - .05)), seg_=12, w=.7)
    return m


def clip(r, box):
    """Cut the slopes of a roof back to a region, after all roofs have cut each other: a gable roof that must not stand in front of its wall."""
    old = r.build
    def run():
        for f in r.faces: f.poly = f.poly.intersection(box)
        old()
    r.build = run; return r


def hat(b, mass, ring, pitch, z, gables=(0, 2), box=None, **k):
    """Roof on a ring of its own that leaves the outlines of the mass's walls alone. gables: edges of the ring left upright. box: cut back to this region at the end."""
    r = roofs.make(b, mass, 'gable', pitch, ring=ring, z=z, gables=list(gables), **dict(dict(overhang=0, verge=0, eave=None), **k)); r.gables = set(); return clip(r, box) if box is not None else r


# ------------------------------------------------------------------ oriel
def oriel(b, w, u, width, depth, z0, z1, front, side, foot=1.1, cant=60, para=.9, trim=None, sill=.0, roof='lead', panel=None):
    """Canted bay hanging on a moulded foot. z0: under the apron, z1: top of the parapet. front, side: openings; put at height `sill`. para: parapet above the cornice. panel: rubble in the parapet."""
    t = trim or b.sty['trim']; m = w.bay(u, width, depth, top=z1, bottom=z0, cant=cant, wall=t); m.v0 = z0; F = [q for q in m.walls if q.on]; mid = max(F, key=lambda q: q.n @ w.n)
    for q in F: q.put(front if q is mid else side, q.L / 2, sill)
    path = [w.xy(u - width / 2, 0)] + [p for q in F for p in (q.p1,)][:-1] + [w.xy(u + width / 2, 0)]; g = b.g; zc = z1 - para
    def trims():
        if b.lod == 0:
            g.sweep(path, [(0, 0), (.03, 0), (.05, .05), *pf.curve((.05, .05), (.12, .14), -.35, 4), (.13, .15), (.13, .2), (.02, .27)], t, z=zc - .12, turn=5, w=.5); g.sweep(path, [(-.28, 0), (-.28, .02), (.0, .0), (.05, .02), (.05, .09), (-.14, .17), (-.33, .09), (-.33, -.3)], t, z=z1, turn=5, w=.6)
            g.sweep(path, [(0, 0), (.035, .01), (.035, .07), (0, .12)], t, z=sill - .2, turn=5)
            for k in range(3): r = 1 - .27 * k; g.sweep(path, [(-depth * .97, -.02), (-depth * (1 - r) * 1.0 - .02, -.02), *pf.curve((-depth * (1 - r) - .02, 0), (-depth * (1 - r) * .6 + .03, foot / 3 * .7), .3 if k % 2 else -.3, 4), (-depth * (1 - r) * .55 + .05, foot / 3 * .78), (-depth * (1 - r) * .55 + .05, foot / 3)], t, z=z0 - foot / 3 * (k + 1), turn=5, w=.45)
        else: g.sweep(path, [(0, 0), (.1, 0), (.1, .2), (0, .2)], t, z=zc - .1, turn=5); g.sweep(path, [(-depth * .9, -foot), (0, 0)], t, z=z0, turn=5)
        P = arr(path); g.prism(np.concatenate([P, [w.xy(u + width / 2, -.05), w.xy(u - width / 2, -.05)]]) if 0 else P, z1 - .16, z1 - .1, roof, sides=False, bevel=0, corner=0)
    b.extras.append(trims); return m


# ------------------------------------------------------------------ parapets, steps
def crenels(b, w, z, us, gap=1.5, h=.5, mh=.65, t=.4, u0=0, u1=None, rail=True, trim=None):
    """Parapet on a wall: solid course h, merlons mh above it, gaps centred at us with an iron rail in each."""
    g = b.g; tr = trim or b.sty['trim']; u1 = w.L if u1 is None else u1; E = [u0] + [v for u in sorted(us) for v in (u - gap / 2, u + gap / 2)] + [u1]; m = Mass_strip(b, w, u0, u1, z, z + h, t); f = plan(w, 0, z + h); rl = []
    for a, c in zip(E[::2], E[1::2]):
        if c - a < .15: continue
        M = Mass_strip(b, w, a, c, z + h, z + h + mh, t); g.box(a - .05, c + .05, -.05, t + .05, mh, mh + .07, tr, F=f, bevel=.012, w=.6) if b.lod == 0 else g.box(a, c, -.03, t + .03, mh, mh + .07, tr, F=f, skip='d')
    for a, c in zip(E[1::2], E[2::2]):
        g.box(a, c, -.05, t + .05, -.0, .07, tr, F=f, bevel=.012, w=.62)
        if rail and b.lod == 0: P = lambda u, v: (*w.xy(u, -t * .5), z + h + v); [g.tube([P(a, v), P(c, v)], .014, 'iron_black', n=6) for v in (.2, .62)]; [g.tube([P(q, .07), P(q, .62)], .008, 'iron_black', square=True, caps=False) for q in np.arange(a + .1, c, .13)]
    return m


def Mass_strip(b, w, a, c, z0, z1, t):
    m = b.mass([w.xy(a), w.xy(c), w.xy(c, -t), w.xy(a, -t)], z1, z0, name='parapet', wall=w.mat, tint=w.m.tint, v0=w.m.v0); m.is_part = True; m.walls[0].u0 = w.u0 + a; return m


def steps3(b, x0, x1, y0, y1, z, n, rise, run=.36, side='E', mat='bluestone_smooth', walk=True):
    """Landing with n steps wrapping its three free sides. side: the way it faces; the opposite edge stands against the wall."""
    g = b.g; gr = {'E': (0, 1, 1, 1), 'W': (1, 0, 1, 1), 'N': (1, 1, 0, 1), 'S': (1, 1, 1, 0)}[side]
    for i in range(n):
        e = run * i; R = (x0 - e * gr[0], x1 + e * gr[1], y0 - e * gr[2], y1 + e * gr[3]); t = z - rise * i
        if b.lod == 0:   # treads in lengths with joints, nosing proud of the riser
            g.box(*R, t - rise - .05, t - .055, mat, skip='du', tint=(.86, .86, .86)); flags(g, R, t, .055, mat, run if i else None, gr)
        else: g.box(*R, t - rise - .05, t, mat, skip='d')
    if walk: b.walk(rect(x0, y0, x1, y1), z)
    return b


def flags(g, R, z, t, mat, run, gr, nose=.03):
    """Slabs of a landing (run None) or a ring of treads."""
    x0, x1, y0, y1 = R; x0, x1, y0, y1 = x0 - nose * gr[0], x1 + nose * gr[1], y0 - nose * gr[2], y1 + nose * gr[3]; r = g.rng
    def lay(a0, a1, c0, c1, along):
        L = (a1 - a0) if along == 'x' else (c1 - c0); u = 0
        while u < L - .05:
            d = min(L - u, r.uniform(.9, 1.7)); d = L - u if L - u - d < .4 else d; q = (a0 + u + .003, a0 + u + d - .003, c0, c1) if along == 'x' else (a0, a1, c0 + u + .003, c0 + u + d - .003); g.box(*q, z - t, z + r.uniform(-.002, .002), mat, skip='d', bevel=.008, tint=tone(g, .09)); u += d
    if run is None:
        n = max(1, round((x1 - x0) / .75)); e = np.linspace(x0, x1, n + 1); [lay(e[i] + .003, e[i + 1] - .003, y0, y1, 'y') for i in range(n)]; return
    k = run + .12
    if gr[1]: lay(x1 - k, x1, y0, y1, 'y')
    if gr[0]: lay(x0, x0 + k, y0, y1, 'y')
    if gr[2]: lay(x0 + (k if gr[0] else 0), x1 - (k if gr[1] else 0), y0, y0 + k, 'x')
    if gr[3]: lay(x0 + (k if gr[0] else 0), x1 - (k if gr[1] else 0), y1 - k, y1, 'x')


# ------------------------------------------------------------------ iron and carving
def cage(g, F, r0, r1, h, n=6, iron='iron_black'):
    """Glass body of a lantern: r0 at the foot, r1 at the shoulder, n sides, crown and roof. F: plan frame at its foot."""
    a = np.arange(n) * TAU / n; P = lambda r, z, i: arr([r * math.cos(a[i % n]), r * math.sin(a[i % n]), z])
    if g.lod: g.lathe([(r0, 0), (r1, h), (r1 * .3, h * 1.5)], iron, F, seg_=n, bevel=0); return
    for i in range(n):
        g.tube([P(r0, 0, i), P(r1, h, i)], .011, iron, F, n=5); A, B, C, D = P(r0, 0, i), P(r0, 0, i + 1), P(r1, h, i + 1), P(r1, h, i); x = unit(B - A); m = (A + B) / 2; up = unit((C + D) / 2 - m); L = np.linalg.norm((C + D) / 2 - m); G = F * Frame(m, x, up); w0, w1 = np.linalg.norm(B - A) / 2, np.linalg.norm(C - D) / 2; g.glass(ccw([(-w0, 0), (w0, 0), (w1, L), (-w1, L)]), -.004, (2 * w1, L), F=G, org=(-w1, 0), lights=(1, 1), lit=1., blind=0, frost=.75); g.tube([m, (C + D) / 2], .006, iron, F, n=4)
        g.plate(ccw([(-w1, L), (w1, L), (w1 * .62, L + .09), (0, L + .15), (-w1 * .62, L + .09)]), -.01, .006, iron, F=G, bevel=0)
    g.lathe([(r0 * .5, -.09), (r0 * 1.12, -.03), (r0 * 1.12, .01), (r0 * .8, .02)], iron, F, seg_=n); g.lathe([(r1 * 1.1, h - .015), (r1 * 1.1, h + .015), (r1 * .8, h + .06), (r1 * .5, h + .17), (r1 * .28, h + .22), (r1 * .3, h + .26), (r1 * .1, h + .33), (0, h + .46)], iron, F, seg_=n * 2, bevel=0, smooth=40)


def lantern(b, F, h=.62, arm=.42):
    """Wall lantern on a scrolled bracket. F: wall frame at the bracket."""
    g = b.g; o = F.at(0, 0, arm); G = Frame(o.o, F.A[0], F.A[2] * -1); cage(g, G.at(0, 0, .02), .09, .19, h)
    if g.lod == 0: g.tube([(0, -.34, 0), (0, -.3, arm * .55), (0, -.12, arm * .95), (0, -.05, arm)], .014, 'iron_black', F, n=6); g.tube([(0, .02, 0), (0, -.02, arm * .5), (0, -.05, arm)], .012, 'iron_black', F, n=6); g.box(-.05, .05, -.42, .1, 0, .02, 'iron_black', F=F, bevel=.004); [g.tube([(math.sin(k) * .07 * (1 - k / 9), -.2 + math.cos(k) * .07 * (1 - k / 9), arm * .42) for k in np.linspace(0, 7, 14)], .007, 'iron_black', F.turn(90, 'y') if 0 else F, n=5)]
    b.lamp(*G.p((0, 0, h * .5)), 1); return b


def post(b, x, y, z, h=2.75, r=.24, lamp=True, base='tower'):
    """Lamp standard with a flared iron foot and a six-sided lantern, as beside the Straight's steps."""
    g = b.g; F = Frame((x, y, z)); hb = h - 1.12
    if g.lod: g.lathe([(.2, 0), (.05, .6), (.045, hb)], 'iron_black', F, seg_=6, bevel=0)
    else: g.lathe([(.27, 0), (.27, .05), (.24, .07), (.22, .3), (.13, .55), (.12, .62), (.075, .66), (.06, .8), (.05, hb - .1), (.075, hb - .07), (.075, hb - .03), (.04, hb)], 'iron_black', F, seg_=8, smooth=25)
    cage(g, F.at(0, 0, hb + .08), r * .5, r, .62); b.lamp(x, y, z + hb + .4, 1) if lamp else None; return b


def shield(g, F, w, h, mat=None, out=.05, charge=None):
    """Shield on a panel, F: wall frame at its middle. charge: chevron, fess, pale, book, tower, tree, bend, star or None for a random one."""
    m = mat or g.sty['trim']; t = np.linspace(0, 1, 6)[1:-1]; a = w / 2; S = np.concatenate([[(-a, h * .5), (-a, -h * .02)], [(-a + a * q ** 1.7, -h * .02 - h * .48 * q ** .75) for q in t], [(0, -h * .5)], [(a - a * q ** 1.7, -h * .02 - h * .48 * q ** .75) for q in t[::-1]], [(a, -h * .02), (a, h * .5)]]); S = ccw(S)
    g.plate(S, 0, out, m, F=F, bevel=.008, w=.4)
    if g.lod: return
    k = charge or ['chevron', 'fess', 'pale', 'book', 'tower', 'tree', 'bend', 'star'][int(g.rng.integers(8))]; q = []; I = Polygon(S).buffer(-.02)
    if k == 'chevron': q = [Polygon([(-a, -h * .12), (0, h * .14), (a, -h * .12), (a, -h * .28), (0, -h * .02), (-a, -h * .28)])] + [Polygon(circle(x, y, w * .1, 8)) for x, y in ((-a * .5, h * .28), (a * .5, h * .28), (0, -h * .3))]
    elif k == 'fess': q = [sbox(-a, -.02, a, h * .16)] + [Polygon(circle(x, h * .33, w * .09, 8)) for x in (-a * .55, 0, a * .55)]
    elif k == 'pale': q = [sbox(-a * .35, -h, a * .35, h)]
    elif k == 'book': q = [sbox(-a * .7, -h * .08, -.006, h * .24), sbox(.006, -h * .08, a * .7, h * .24)]
    elif k == 'tower': q = [sbox(-a * .3, -h * .3, a * .3, h * .2), sbox(-a * .4, h * .2, a * .4, h * .28)] + [sbox(x - .015, h * .28, x + .015, h * .36) for x in (-a * .32, 0, a * .32)]
    elif k == 'tree': q = [Polygon(circle(0, h * .12, w * .27, 9)), sbox(-a * .1, -h * .34, a * .1, h * .05)]
    elif k == 'bend': q = [Polygon([(-a, h * .5), (-a * .55, h * .5), (a, -h * .3), (a, -h * .5)])]
    elif k == 'star': q = [Polygon([(math.cos(i * math.pi / 5 + math.pi / 2) * w * (.3 if i % 2 == 0 else .13), math.sin(i * math.pi / 5 + math.pi / 2) * w * (.3 if i % 2 == 0 else .13)) for i in range(10)])]
    for z in q: g.plate(z.intersection(I), out - .004, out + .018, m, F=F, bevel=.005, w=.4)


def rosette(g, F, r, mat=None, n=5):
    m = mat or g.sty['trim']
    if g.lod: return
    g.ball((0, 0, r * .3), r * .34, m, F, n=8); [g.ball((math.cos(a) * r * .62, math.sin(a) * r * .62, r * .12), r * .42, m, F, n=7, squash=.8) for a in np.arange(n) * TAU / n]


def beast(g, F, h=.85, mat=None):
    """Heraldic bear or lion sitting up with a shield, seen as a small carving. F: plan frame at its foot, front towards -y."""
    m = mat or g.sty['trim']; k = h
    if g.lod: g.box(-.14 * k, .14 * k, -.12 * k, .12 * k, 0, k * .9, m, F=F); return
    el = lambda c, r: g.lathe(np.stack([r[0] * np.cos(np.linspace(-1.5, 1.5, 9)), r[2] * np.sin(np.linspace(-1.5, 1.5, 9))], 1), m, F.at(*c), seg_=11, bevel=0, smooth=80)
    g.box(-.17 * k, .17 * k, -.15 * k, .15 * k, 0, .06 * k, m, F=F, bevel=.01); el((0, .02 * k, .2 * k), (.15 * k, 0, .17 * k)); el((0, 0, .46 * k), (.125 * k, 0, .2 * k)); el((0, -.02 * k, .75 * k), (.095 * k, 0, .11 * k)); el((0, -.1 * k, .73 * k), (.05 * k, 0, .045 * k))
    for sg in (-1, 1): el((sg * .07 * k, .02 * k, .86 * k), (.026 * k, 0, .035 * k)); g.tube([(sg * .12 * k, 0, .58 * k), (sg * .15 * k, -.08 * k, .46 * k), (sg * .07 * k, -.15 * k, .4 * k)], .036 * k, m, F, n=7); g.tube([(sg * .1 * k, 0, .2 * k), (sg * .14 * k, -.12 * k, .2 * k), (sg * .12 * k, -.14 * k, .06 * k)], .045 * k, m, F, n=7)
    shield(g, F * Frame((0, -.16 * k, .3 * k), (1, 0, 0), (0, 0, 1)), .17 * k, .24 * k, m, .02, 'pale')


def arms(g, F, w, h, mat=None):
    """Large coat of arms in deep relief: shield, helm, mantling that curls down both sides, ribbon. F: wall frame at the middle."""
    m = mat or g.sty['trim']; shield(g, F.at(0, -h * .1), w * .46, h * .5, m, .09, 'chevron')
    if g.lod: return
    g.ball((0, h * .24, .05), w * .13, m, F, n=10); g.plate(ccw([(-w * .16, h * .32), (w * .16, h * .32), (w * .2, h * .44), (w * .09, h * .38), (0, h * .48), (-w * .09, h * .38), (-w * .2, h * .44)]), 0, .08, m, F=F, bevel=.008)
    for sg in (-1, 1):
        for j, (x0, y0, s_) in enumerate(((.14, .22, 1.), (.28, .05, .85), (.28, -.16, .8), (.2, -.33, .7))): t = np.linspace(0, 5.2, 13); g.tube([(sg * w * (x0 + .1 * s_ * (1 - q / 6.5) * math.cos(q - .6)), h * (y0 + .085 * s_ * (1 - q / 6.5) * math.sin(q - .6)), .035 + .02 * math.sin(q)) for q in t], w * .028 * s_, m, F, n=6)
    t = np.linspace(-1, 1, 9); g.plate(ccw(np.concatenate([np.stack([t * w * .42, -h * .41 + .03 * np.cos(t * 6)], 1), np.stack([t[::-1] * w * .42, -h * .5 + .03 * np.cos(t[::-1] * 6)], 1)])), 0, .05, m, F=F, bevel=.006)


# ------------------------------------------------------------------ towers, courts
class Deep(Opening):
    """Moulded arch into the dark: belfry openings, archways. back: 'dark' plate, a tracery grille (n lights), or None for a real passage."""
    def __init__(s, w, h, head='basket', rise=None, splay=.3, depth=1.1, orders=2, back='dark', n=2, bw=.12, tooth=.0, course=.45, trim=None, hood=False, foot=0, surround=True, slope=.0): s.__dict__.update({k: v for k, v in locals().items() if k != 's'}); s.margin = bw + .02; s.spring = h - op.rise_of(head, w, rise)
    def path(s, lod, d=0): P = around(s.w, s.h, s.head, s.rise, (12, 4, 2)[lod]); P = offset(P, -d, closed=False) if d else P; P[0, 1] = P[-1, 1] = 0; return P
    def cuts(s, lod): return [Cut(ccw(s.path(lod)), .01 if lod == 0 else s.depth, 0 if lod == 0 else s.splay, s.trim or 'trim', bottom=False)]
    def draw(s, g, lod):
        t = s.trim or g.sty['trim']; Q = Polygon(s.path(lod, s.splay)); z = -s.depth if lod < 2 else 0; fr = min(.45, s.depth * .5)
        if s.back == 'dark': g.plate(Q.buffer(.02), z - .02, z, ('metal_dark', (.35, .33, .3)), sides=False, bevel=0, w=.1)
        elif s.back == 'grille' and lod < 2:
            b_ = Q.bounds; G = spans(b_[2] - b_[0] - .06, (s.n,), .07, .2); H = pierce(Q.buffer(-.03), lights(G, [(.0, s.spring - .1, 'tudor')], .07), net(G, s.spring + .12, .3, .05), .05) if lod == 0 else []; zz = -fr - .04
            g.plate(Q.buffer(.02).difference(shapely.unary_union(H)) if H else Q, zz - .1, zz, t, bevel=.008 if lod == 0 else 0, tint=None if lod == 0 else arr([.55] * 3)); g.plate(Q.buffer(.02), zz - .6, zz - .58, ('metal_dark', (.35, .33, .3)), sides=False, bevel=0) if lod == 0 else None
        elif s.back == 'grille': g.plate(Q, -.02, 0, t, sides=False, bevel=0, tint=arr([.5] * 3))
        if lod == 2: g.plate(Polygon(ccw(s.path(2))).difference(Q), -.02, 0, t, sides=False, bevel=0); return
        if lod == 0: g.sweep(s.path(0), np.concatenate([moulded(s.splay, fr, s.orders), [(-s.splay, -s.depth)]]), t, turn=40, caps=False, bevel=0)
        if s.surround: toothed(g, s.w, s.foot, s.spring, s.bw, s.tooth, s.course, t, .014, s.head, s.rise, s.h)
        if s.hood and lod == 0: op.hood(g, s.w, s.h, s.head, s.rise, t, off=s.bw - .03, d=.1, out=.1)


def small(w=.47, h=1.45, stone=('bluestone_smooth', (1.15, 1.0, .82)), **k):
    """Narrow steel window under a flat arch of rubble on edge, thin stone sill."""
    return casement(w, h, 1, lights=(2, max(2, round(h / .32))), recess=.2, bar=.012, fw=.03, frame=('paint_smooth', '#3b3a36'), surround='jack', trim=stone, arch_d=.24, sill=('limestone_smooth', (.93, .87, .77)), sill_h=.09, sill_out=.03, **k)


def balcony(b, w, u, z, width=2.0, h=1.2, depth=.62, mat=None):
    """Bowed stone balcony with a pierced and carved front on one heavy bracket."""
    g = b.g; m = mat or b.sty['trim']; F = plan_(w, u, z); a = width / 2; t = np.linspace(-1, 1, (13, 5, 3)[b.lod]); P = np.stack([t * a, -depth * (1 - abs(t) ** 2.6)], 1)
    g.prism(np.concatenate([P, [(a, .0), (-a, .0)]]), 0, .14, m, F=F, bottom=True); g.sweep(P[::1], [(0, 0), (.05, 0), (.06, .05), (.02, .1), (.02, .14), (0, .14)], m, F=F, z=0, turn=30)
    if b.lod: g.sweep(P, [(0, .1), (0, h), (-.14, h), (-.14, .1)], m, F=F, turn=40, tint=arr([.8] * 3)); return
    g.sweep(P, [(-.02, h - .14), (.05, h - .13), (.06, h - .03), (.0, h), (-.14, h), (-.16, h - .1), (-.02, h - .14)], m, F=F, turn=30); g.sweep(P, [(-.06, .14), (-.06, h - .12)], m, F=F, turn=30, tint=arr([.42] * 3), bevel=0)
    r = g.rng; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); at = lambda s: arr([np.interp(s, L, P[:, 0]), np.interp(s, L, P[:, 1])])
    mid = L[-1] / 2   # an eagle or a sunrise, wings of ribs either side of a shield
    for s in np.linspace(.06, L[-1] - .06, 21):
        q = (s - mid) / mid; e = clamp(s + q * .16, .02, L[-1] - .02); p0, p1 = at(s), at(e); y1 = h - .16 - .1 * abs(math.sin(q * 5)); g.tube([(*p0, .16), (*((p0 + p1) / 2 + [0, -.025]), .5), (*p1, y1)], .026, m, F, n=5)
    for y in (.36, .66): g.tube([(*(p + [0, -.02]), y + .12 * abs((i / 12) - .5) * 2) for i, p in enumerate(P)], .022, m, F, n=5)
    shield(g, F * Frame((0, -depth - .03, h * .5), (1, 0, 0), (0, 0, 1)), .34, .52, m, .06, 'pale')
    B = [(0, 0), (0, -.55), (.12, -.55), (.2, -.42), (.36, -.34), (.42, -.12), (.52, 0)]; g.plate(ccw([(x, y) for x, y in B]), -.2, .2, m, F=F * Frame((0, 0, 0), (0, -1, 0), (0, 0, 1)), back=True, bevel=.02); g.plate(ccw([(0, 0), (0, -.2), (.5, -.03), (.52, 0)]), -a * .8, a * .8, m, F=F * Frame((0, 0, 0), (0, -1, 0), (0, 0, 1)), back=True, bevel=.02)


def plan_(w, u=0, v=0, out=0):
    p = w.xy(u, out); return Frame((*p, v), (*w.d, 0), (*(-w.n), 0))


def relief(g, F, w, h, mat=None, frame=.06):
    """Square panel with a carved figure at work: head, body, limbs, a tool. Every one different."""
    m = mat or g.sty['trim']; r = g.rng; g.plate(sbox(-w / 2, -h / 2, w / 2, h / 2).difference(sbox(-w / 2 + frame, -h / 2 + frame, w / 2 - frame, h / 2 - frame)), -.02, .05, m, F=F, chamfer=(.015, .02)) if g.lod == 0 else None; g.plate(rect(-w / 2, -h / 2, w / 2, h / 2), -.04, .004 if g.lod == 0 else .03, m, F=F, bevel=0, tint=arr([.74] * 3) if g.lod == 0 else arr([.9] * 3))
    if g.lod: return
    k = h * .8; lean = r.uniform(-.12, .12); hip = arr([r.uniform(-.1, .1) * w, -k * .12]); neck = hip + [lean * k, k * .36]; hd = neck + [lean * k * .3, k * .13]; T = lambda P, q: g.tube([(*p, .035) for p in P], q, m, F, n=6)
    g.ball((*hd, .04), k * .075, m, F, n=8); T([hip, (hip + neck) / 2 + [.01, 0], neck], k * .085)
    for sg in (-1, 1): kn = hip + [sg * r.uniform(.12, .26) * k, -k * r.uniform(.1, .2)]; ft = arr([kn[0] + sg * r.uniform(-.08, .1) * k, -k * .5]); T([hip, kn, ft], k * .048); el = neck + [sg * r.uniform(.12, .24) * k, -k * r.uniform(.02, .16)]; ha = el + [sg * r.uniform(-.05, .2) * k, r.uniform(-.16, .22) * k]; T([neck, el, ha], k * .036)
    q = hd + [r.choice([-1, 1]) * .3 * k, -.1 * k]; g.box(q[0] - .05 * k, q[0] + .05 * k, max(-h / 2 + frame, q[1] - .32 * k), min(h / 2 - frame, q[1] + .16 * k), 0, .04, m, F=F, bevel=.008); g.plate(circle(-q[0] * .9, -.28 * k, .1 * k, 10), 0, .045, m, F=F, bevel=.01)


def tympanum(g, w, h, y, rise, mat=None, z=-.12):
    """Carved head of a round-topped window: lattice of ribs with quatrefoils, two rosettes, a device and three lines of raised letters."""
    m = mat or g.sty['trim']; A = Polygon(np.concatenate([[(-w / 2, y), (w / 2, y)], arch(w, h - rise, 'round', rise, 10)])); g.plate(A, z - .1, z, m, bevel=0, tint=arr([.8] * 3) if g.lod == 0 else arr([.9] * 3))
    if g.lod: return
    X = np.linspace(-w / 2, w / 2, 5); Y = [y + .02, y + (h - y) * .36, y + (h - y) * .7]; bars = [sbox(x - .025, y, x + .025, h) for x in X[1:-1]] + [sbox(-w, q - .022, w, q + .022) for q in Y] + [A.difference(A.buffer(-.045))]
    for q in polys(shapely.unary_union(bars).intersection(A)): g.plate(q, z, z + .07, m, bevel=.01)
    for i in range(4):
        for j in range(3):
            c = ((X[i] + X[i + 1]) / 2, (Y[j] + (Y[j + 1] if j < 2 else h)) / 2); R = (X[1] - X[0]) * .3
            if not A.contains(shapely.Point(c).buffer(R * .8)): continue
            if j == 0 and i in (1, 2): g.plate(shapely.affinity.rotate(sbox(-R, -R, R, R), 45).intersection(sbox(-9, -9, 9, 9)), z, z + .05, m, F=Frame((*c, 0)), bevel=.008); rosette(g, Frame((*c, z + .05)), R * .5, m)
            elif j == 1 and i == 2: [g.box(c[0] - R * r_, c[0] + R * r_, c[1] + (k - 1) * R * .75 - .03, c[1] + (k - 1) * R * .75 + .03, z, z + .03, m, bevel=.004) for k, r_ in enumerate(g.rng.uniform(.8, 1.2, 3))]
            else: S = sbox(c[0] - R * 1.3, c[1] - R * 1.3, c[0] + R * 1.3, c[1] + R * 1.3).difference(op.foil(*c, R * 1.15, 4, 45)); [g.plate(q, z, z + .04, m, bevel=.006) for q in polys(S)]


class RoundHead(Opening):
    """Round-topped window of two lights with a carved head, as in the reading rooms of the Law School."""
    def __init__(s, w, h, tall=.62, rows=2, recess=.24, bw=.26, trim=None, lit=None): s.w, s.h, s.r, s.rows, s.recess, s.bw, s.trim, s.lit = w, h, w / 2, rows, recess, bw, trim, lit; s.margin = bw; s.yt = h - w / 2 - tall * w * .36
    def ring(s, lod): return opening_ring(s.w, s.h, 'round', s.r, (12, 4, 2)[lod])
    def cuts(s, lod): return [Cut(s.ring(lod), s.recess, .05 if lod < 2 else 0, s.trim or 'trim', bottom=False)]
    def drips(s): e = s.w / 2; return [(-e, .05, -.08, .8, 1.2), (e, .05, -.08, .8, 1.1)]
    def draw(s, g, lod):
        t = s.trim or g.sty['trim']; z = -s.recess if lod < 2 else 0; w = s.w - (.1 if lod < 2 else 0); y1 = s.yt; g.panes += 1; rm = g.panes; H = [rect(-w / 2 + (w / 2 + .06) * i, .1 + (y1 - .06) / s.rows * j, -w / 2 + (w / 2 + .06) * i + w / 2 - .06, .1 + (y1 - .06) / s.rows * (j + 1) - .1) for i in range(2) for j in range(s.rows)]
        if lod: g.glass(rect(-w / 2, 0, w / 2, y1), z, (s.w, s.h), lights=(2, s.rows), room=rm, bar=.1, frame=.06, color=MATBY['limestone_smooth']['albedo'], lit=s.lit); g.plate(Polygon(s.ring(lod)).intersection(sbox(-9, y1, 9, 99)).buffer(-.04 if lod < 2 else 0), z - .02, z, t, sides=False, bevel=0, tint=arr([.88] * 3))
        else:
            g.plate(sbox(-w / 2 - .02, 0, w / 2 + .02, y1).difference(shapely.unary_union([Polygon(q) for q in H])), z - .16, z, t, chamfer=(.03, .04)); [op.glazed(g, q, z - .06, 'fixed', (3, 4), .035, .012, ('paint_smooth', '#2b2b2a'), size=(s.w, s.h), org=(-s.w / 2, 0), room=rm, lit=s.lit) for q in H]; tympanum(g, w + .02, s.h - .05, y1, s.r - .05, t, z + .06)
        if lod < 2: toothed(g, s.w, 0, s.h - s.r, s.bw, .08, .5, t, .014, 'round', None, s.h); op.sill(g, s.w, s.recess, t, .16, .06)


def obelisk(b, x, y, z, h=1.45, w=.62, mat=None):
    """Stone finial on four balls, on the piers of the Law School's garden walls."""
    m = mat or b.sty['trim']; g = b.g; F = Frame((x, y, z)); a = w / 2
    if b.lod == 2: return b
    g.box(-a, a, -a, a, 0, .1, m, F=F, bevel=.015, skip='d'); g.box(-a * .8, a * .8, -a * .8, a * .8, .1, .16, m, F=F, skip='d')
    if b.lod == 0: [g.lathe([(0, .14), (a * .36, .17), (a * .5, .27), (a * .36, .37), (0, .4)], m, F.at(sx * a * .52, sy * a * .52, 0), seg_=12, smooth=70, bevel=0) for sx in (-1, 1) for sy in (-1, 1)]
    g.box(-a * .7, a * .7, -a * .7, a * .7, .3, .46, m, F=F, bevel=.03); R = lambda q: arr([(-q, -q * .45), (-q * .45, -q), (q * .45, -q), (q, -q * .45), (q, q * .45), (q * .45, q), (-q * .45, q), (-q, q * .45)])
    P = [np.c_[R(q), np.full(8, v)] for q, v in ((a * .84, .46), (a * .62, h - .12), (a * .5, h - .04), (.02, h))]
    for A, B in zip(P[:-1], P[1:]):
        for i in range(8): j = (i + 1) % 8; g.face([A[i], A[j], B[j], B[i]], m, F=F, n=F.A[0] * 0 + arr([(A[i] + A[j])[0], (A[i] + A[j])[1], .1 if B[0][2] < h else 1.2]), w=.5)
    return b


def garden_wall(b, p0, p1, z0, z1, t=.5, groups=(), cap=.16, n=5, name='court wall', mat=None):
    """Rubble wall with a rounded stone coping; groups: distances along it where n small round arches pierce it."""
    p0, p1 = arr(p0), arr(p1); d = unit(p1 - p0); nn = arr([d[1], -d[0]]); m = b.mass([p0 + nn * t / 2, p1 + nn * t / 2, p1 - nn * t / 2, p0 - nn * t / 2], z1 - cap, z0, name=name, wall=mat); g = b.g; tr = b.sty['trim']; w0, w1 = m.walls[0], m.walls[2]; L = w0.L; aw, ah, ap = .46, 1.02, .8
    e = [(-t / 2 - .07, 0), (-t / 2 - .07, cap * .55), (-t / 2 + .06, cap), (t / 2 - .06, cap), (t / 2 + .07, cap * .55), (t / 2 + .07, 0), (-t / 2 - .07, 0)][::-1]; g.sweep([p0 - d * .04, p1 + d * .04], e, tr, z=z1 - cap, smooth=50, w=.6)
    if b.lod == 0:
        for u in groups:
            y = z1 - cap - ah - .32
            for k in range(n):
                x = u + (k - (n - 1) / 2) * ap; w0.hole(opening_ring(aw, ah, 'round', None, 7), t / 2 - .001, 'limestone_smooth', x, y); w1.hole(opening_ring(aw, ah, 'round', None, 7), t / 2 - .001, 'limestone_smooth', L - x, y)
            W = n * ap + .16
            for w, c in ((w0, u), (w1, L - u)):
                S = sbox(c - W / 2, y - .22, c + W / 2, y + ah + .2); S = S.difference(shapely.unary_union([Polygon(opening_ring(aw, ah, 'round', None, 7) + [c + (k - (n - 1) / 2) * ap, y]) for k in range(n)])); S = S.difference(sbox(c - W / 2, y - .0, c + W / 2, y + ah * .62).difference(shapely.unary_union([sbox(c + (k - n / 2) * ap - .1, y - .3, c + (k - n / 2) * ap + .1, y + ah) for k in range(n + 1)]))) if 0 else S; g.plate(S, -.03, .02, tr, F=w.F, bevel=.008, w=.5)
    return m


def flight(b, F, width, n, rise, run, mat='bluestone_smooth', cheek=.0, nose=.02, walk=True):
    """Straight flight going down from F's origin (plan frame, down towards -y), every tread a slab with joints."""
    g = b.g
    for i in range(n):
        y0, y1 = -run * (i + 1), -run * i; z = -rise * (i + 1)
        if b.lod: g.box(-width / 2, width / 2, y0, y1, z - .25, z + rise, mat, F=F, skip='db') if b.lod == 1 else None; continue
        g.box(-width / 2, width / 2, y0 + .02, y1 + .02, z - .1, z + rise - .05, mat, F=F, skip='dub', tint=arr([.84] * 3), bevel=0); u = -width / 2; r = g.rng
        while u < width / 2 - .02: q = min(width / 2, u + r.uniform(1.1, 1.8)); q = width / 2 if width / 2 - q < .5 else q; g.box(u + .003, q - .003, y0 + .02 - nose, y1 + .02, z + rise - .05, z + rise + r.uniform(-.002, .002), mat, F=F, skip='d', bevel=.007, tint=tone(g, .07)); u = q
    if b.lod == 2: g.face([(-width / 2, 0, 0), (width / 2, 0, 0), (width / 2, -run * n, -rise * n), (-width / 2, -run * n, -rise * n)], mat, F=F, n=(0, -.5, 1))
    if walk: P = lambda x, y: tuple(F.p((x, y, 0))[:2]); e = F.A[1][:2]; k = rise / run; o = F.o; b.walk([P(-width / 2, -run * n), P(width / 2, -run * n), P(width / 2, 0), P(-width / 2, 0)], [float(e[0] * k), float(e[1] * k), float(o[2] - k * (e @ o[:2]))])
    return b


def gabled(b, w, u, width, stages, rise=None, v0=None, inlay=True):
    """Buttress that ends in a little stone gable with rubble in it. stages as in wall.buttress; the gable sits on the last one."""
    g = b.g; low = stages[:-1]; zt, d = stages[-1]; a = width / 2; rise = rise or width * .95; lo = v0
    for i, (t, dd) in enumerate(stages):
        nx = stages[i + 1][1] if i + 1 < len(stages) else dd; M = b.mass([w.xy(u - a, dd), w.xy(u + a, dd), w.xy(u + a, 0), w.xy(u - a, 0)], t, lo, name='buttress', wall=w.mat, tint=w.m.tint, v0=w.m.v0); M.walls[2].off(); M.is_part = True; lo = t
        if nx < dd - .01: r = (dd - nx) * 1.3; g.plate(arr([(nx - .03, 0), (dd + .05, 0), (dd + .05, .1), (nx, .1 + r), (nx - .03, .1 + r)]), -a - .05, a + .05, None, F=Frame((*w.xy(u, 0), t), (*w.n, 0), (0, 0, 1)), back=True, bevel=.012, w=.55)
    F = w.F.at(u, zt, 0); T = arr([(-a - .08, -.1), (a + .08, -.1), (a + .08, .06), (0, rise + .12), (-a - .08, .06)])
    if b.lod: g.plate(T, 0, d + .05, None, F=F, bevel=0); return
    g.plate(T, 0, d - .02, None, F=F, bevel=.012, w=.55); I = Polygon([(-a * .42, -.1), (a * .42, -.1), (a * .42, rise * .34), (0, rise * .34 + a * .1), (-a * .42, rise * .34)]); g.plate(Polygon(T).difference(I), d - .03, d + .05, None, F=F, bevel=.014, w=.55); g.plate(I, d - .04, d - .01, w.mat, F=F, bevel=0, tint=w.m.tint, sides=False)
    for s in (-1, 1): g.plate(ccw(arr([(s * (a + .1), .0), (s * (a + .1), .1), (0, rise + .2), (0, rise + .08)])), -.02, d + .09, None, F=F, bevel=.01, back=True, w=.6)


class OakDoor(Opening):
    """Pair of oak doors in a pointed arch: boards between studded ribs, iron straps, ring handles; fixed boarded head. Fills what it is given, cuts nothing."""
    margin = .02
    def __init__(s, w, h, rise, y=2.15, oak=('wood_door', (1.25, .95, .6))): s.w, s.h, s.rise, s.y, s.oak = w, h, rise, y, oak
    def draw(s, g, lod):
        O = Polygon(opening_ring(s.w, s.h, 'pointed', s.rise, (12, 4, 2)[lod])); m = s.oak; dk = (m[0], tuple(v * .62 for v in m[1]))
        if lod: g.plate(O, -.05, 0, m, sides=False, bevel=0); return
        g.plate(O.buffer(.01), -.12, -.1, dk, sides=False, bevel=0); I = O.buffer(-.1); g.plate(O.difference(I), -.1, .04, dk, chamfer=(.03, .03)); g.box(-.085, .085, 0, s.h - .1, -.1, .07, dk, bevel=.02); g.box(-s.w / 2 + .05, s.w / 2 - .05, s.y, s.y + .12, -.1, .06, dk, bevel=.02)
        for sg in (-1, 1):
            a, c = sorted((sg * .1, sg * (s.w / 2 - .1))); W = c - a; X = np.linspace(a + .06, c - .06, 4)
            for lo, hi in ((.02, s.y - .02), (s.y + .13, 9)):
                L = I.intersection(sbox(a, lo, c, hi))
                for i in range(3):
                    for q in polys(L.intersection(sbox(X[i] + .03, -9, X[i + 1] - .03, 99))): g.plate(q, -.1, -.03 + g.rng.uniform(-.003, .003), m, bevel=.006, tint=tone(g, .1), uv=g.rng.uniform(0, 1.5, 2))
                for x in X:
                    for q in polys(L.intersection(sbox(x - .032, -9, x + .032, 99))):
                        y0, y1 = bbox(q[0])[1], bbox(q[0])[3]; g.plate(q, -.09, .0, dk, bevel=.01); [g.ball((x, y, .0), .012, 'iron_black', n=5) for y in np.arange(y0 + .08, y1 - .04, .17)]
                g.sweep(np.concatenate([ccw(polys(L)[0][0]), ccw(polys(L)[0][0])[:1]]), [(0, -.06), (0, .015), (-.045, .005), (-.05, -.06)], dk, turn=20, bevel=0) if not L.is_empty else None
            for y in (.34, s.y - .2):   # straps: three plates with split ends
                for i in range(3): c0 = (X[i] + X[i + 1]) / 2; h_ = (X[i + 1] - X[i]) / 2 - .02; g.plate(shapely.unary_union([sbox(c0 - h_, y - .035, c0 + h_, y + .035), Polygon(circle(c0 - sg * .02, y + .055, .035, 10)), Polygon(circle(c0 - sg * .02, y - .055, .035, 10)), Polygon([(c0 - sg * h_, y - .05), (c0 - sg * (h_ + .03), y), (c0 - sg * h_, y + .05), (c0 - sg * (h_ - .06), y)]).buffer(0)]), -.035, .012, 'iron_black', bevel=.004)
            xh = sg * .1 + sg * .16; g.plate([(xh - .06, 1.06), (xh, .98), (xh + .06, 1.06), (xh, 1.14)] if 0 else ccw([(xh - .065, 1.06), (xh, .985), (xh + .065, 1.06), (xh, 1.135)]), -.03, .02, 'iron_black', bevel=.006); g.lathe([(.058, -.009), (.074, 0), (.058, .009), (.05, 0), (.058, -.009)], 'iron_black', Frame((xh, .95, .03)), seg_=16)
            xm = (X[1] + X[2]) / 2; [g.plate(ccw([(xm - .045, y), (xm, y - .06), (xm + .045, y), (xm, y + .06)]), -.03, .012, 'iron_black', bevel=.004) for y in (1.36, 1.46, 1.56, 1.66)]


class Portal2(Opening):
    """Deep pointed doorway: many mouldings, plain inner ring, oak doors at the back. A: outer width, height, rise; B: door."""
    margin = .05
    def __init__(s, A, B, D=1.35, plain=.35, head='pointed', trim=None, door=None): s.A, s.B, s.D, s.plain, s.head, s.trim, s.door = A, B, D, plain, head, trim, door; s.w, s.h = A[0], A[1]
    def P(s, q, lod): return around(q[0], q[1], s.head, q[2], (14, 5, 2)[lod])
    def cuts(s, lod): return [Cut(ccw(s.P(s.A if lod < 2 else s.B, lod)), .02 if lod == 0 else s.D if lod == 1 else .1, 0 if lod != 1 else min(.6, (s.A[0] - s.B[0]) / 2 - .02), s.trim or 'trim', bottom=False)]
    def draw(s, g, lod):
        t = s.trim or g.sty['trim']; A, B = s.P(s.A, lod), s.P(s.B, lod); D = s.D
        if lod == 0:
            n = 5; pr = [(0., 0.)]; e = 1 - s.plain
            for k in range(n): a, d = e / n, D * .62 / n; pr += [(a * (k + .18), -d * k), *[(q[0], q[1]) for q in pf.curve((a * (k + .22), -d * (k + .04)), (a * (k + .86), -d * (k + .8)), .45 if k % 2 else -.5, 5)], (a * (k + 1), -d * (k + 1))]
            pr += [(e + .02, -D * .66), (1, -D * .7), (1, -D)]
            for (a0, d0), (a1, d1) in zip(pr[:-1], pr[1:]):
                if abs(a0 - a1) + abs(d0 - d1) < 1e-5: continue
                P0, P1 = lerp(A, B, a0), lerp(A, B, a1); f = lambda P, z: seg(np.c_[P, np.full(len(P), z)], False); S0, S1 = f(P0, d0), f(P1, d1); N = unit(np.cross(S0[:, 1] - S0[:, 0], S1[:, 0] - S0[:, 0])); c = np.c_[-S0.mean(1)[:, :2] + [0, s.h * .4], np.full(len(N), .5)]; N = np.where((N * c).sum(1, keepdims=True) < 0, -N, N); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P0, axis=0), axis=1))]); uv = lambda v: np.stack([np.stack([L[:-1], L[1:]], 1), np.full((len(L) - 1, 2), v)], 2); g.quads(S0, S1, N[:, None], N[:, None], uv(a0 - d0), uv(a1 - d1), t)
            op.hood(g, s.A[0], s.A[1], s.head, s.A[2], t, off=-.02, d=.14, out=.13, stops=False)
        if s.door: sub(g, lambda p: s.door.draw(p, lod), Frame((0, 0, -D + (.1 if lod == 0 else .0) if lod < 2 else -.02)))
