"""Joseph N. Pew Jr. sundial on the Engineering Quad (R. Sagan's hour ring, D. Bitter's gears, stone base): from the college's own photographs.
A thick stainless C on the meridian carries the shadow cable along the earth's axis; a V-shaped hour ring lies in the plane of the equator.
Local axes: x east, y north. The pillar's south face has the inscription, its east face the date dial."""
import math
import numpy as np
from kit import *
from helpers import *
INFO = dict(name='Joseph N. Pew Jr. Sundial', id='pew-sundial', origin=(118.1, -298.9, 240.06), rotation=0, old=False, near=26, mid=90, reach=600)
STEEL, DARK_ = 'aluminium', 'metal_dark'; LAT = rad(42.445); H = 1.20; T0, T1 = .22, .47
AX = arr([0, math.cos(LAT), math.sin(LAT)]); UP = arr([0, -math.sin(LAT), math.cos(LAT)]); EA = arr([1., 0, 0])
RI, RO = .705, .925; C = arr([0, 0, H + RO - .035])


def ground(x, y): return .055 * x + .05 * y


def pillar(b):
    g = b.g; G = ('granite_grey', (.62, .62, .64)); q = lambda h, z: arr([(-h, -h, z), (h, -h, z), (h, h, z), (-h, h, z)]); lo, hi = q(T1 + .02, -.2), q(T0, H)
    c = .012
    for i in range(4):
        a, e = lo[i], lo[(i + 1) % 4]; p, o = hi[i], hi[(i + 1) % 4]; d = unit(e - a); n = unit(np.cross(d, p - a)); g.face([a + d * c, e - d * c, o - d * c, p + d * c], G, w=.3)
        j = (i + 1) % 4; d2 = unit(lo[(j + 1) % 4] - lo[j]); n2 = unit(np.cross(d2, hi[j] - lo[j])); A = arr([e - d * c, e + d2 * c, o + d2 * c, o - d * c]); g.add(A, [n, n2, n2, n], [(0, 0), (c, 0), (c, 1.3), (0, 1.3)], [(0, 1, 2), (0, 2, 3)], G, w=.3)
    g.face(hi, G, w=.5)
    if b.lod: return
    # steel saddle under the meridian, let into the top
    b.box(-.085, .085, -.19, .24, H - .01, H + .022, STEEL, bevel=.004)
    for x, y in ((-.062, -.16), (.062, -.16), (-.062, .21), (.062, .21)): b.lathe([(0, .012), (.013, .012), (.015, .009), (.015, 0)], STEEL, F=Frame((x, y, H + .022)), seg_=12, bevel=0)
    # date dial on the east face: a disc cut into months, a knurled setting knob, a small plate
    s = (T1 + .02 - T0) / (H + .2); F = Frame((T0 + s * (H - .30), 0, .0 + H - .30), (0, 1, 0), (-s, 0, 1)); R = .105; g.lathe([(R + .008, 0), (R + .008, .006), (R, .009), (0, .009)], STEEL, F=F, seg_=48, bevel=.0008)
    for k in range(12): a = math.tau * k / 12; b.box(-.0008, .0008, .022, R - .004, .009, .0096, DARK_, F=F.turn(math.degrees(a)), bevel=0, skip='d')
    for k in range(73): a = 360 * k / 73; b.box(-.0004, .0004, R - .012, R - .003, .009, .0095, DARK_, F=F.turn(a), bevel=0, skip='d')
    for k, m in enumerate('JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split()): lettering(g, F.turn(-30 * k - 15).at(0, R - .024, .0091), m, .009, DARK_)
    g.lathe([(.02, .009), (.02, .016), (.0, .016)], STEEL, F=F, seg_=24, bevel=.001); K = F.at(.115, -.115, 0); g.lathe([(.05, 0), (.05, .008), (0, .008)], STEEL, F=K, seg_=36, bevel=.001); g.lathe([(.014, .008), (.014, .03), (.032, .032), (.032, .052), (.026, .056), (0, .056)], STEEL, F=K, seg_=36, bevel=.0012)
    for k in range(36): b.box(-.0012, .0012, .031, .0335, .034, .051, STEEL, F=K.turn(10 * k), bevel=0, skip='d')
    b.box(-.12, -.02, -.20, -.165, 0, .003, STEEL, F=F, bevel=.0006); lettering(g, F.at(-.07, -.1825, .0031), 'SET DATE', .011, DARK_)


def meridian(b):
    g = b.g; t = .05; S = [(RI, -t), (RO, -t), (RO, t), (RI, t)]; arcbar(g, C, AX, -UP, EA, -4, 184, S, STEEL, bevel=.0025)
    if b.lod > 1: return
    a, e = C + AX * (RI + .02), C - AX * (RI + .02); g.tube([e, a], .0032, STEEL, n=6)                                            # the cable whose shadow tells the time
    if b.lod: return
    for p, s in ((C + AX * RI, -1), (C - AX * RI, 1)): F = Frame(p, EA, UP if s < 0 else -UP); F = Frame(p, EA, None, AX * s) if False else Frame(p, EA, np.cross(AX * s, EA)); g.lathe([(.016, -.01), (.016, .012), (.009, .02), (.0045, .034), (0, .034)], STEEL, F=F, seg_=18, bevel=.0008)
    for a_ in (20, 55, 125, 160):
        for s in (-1, 1):
            P = C + (AX * math.cos(rad(a_)) - UP * math.sin(rad(a_))) * (RI + RO) / 2 + EA * s * t; socket(g, Frame(P, AX * math.cos(rad(a_)) - UP * math.sin(rad(a_)), np.cross(EA * s, AX * math.cos(rad(a_)) - UP * math.sin(rad(a_)))), .013)


def socket(g, F, r):
    """Flush hex-socket screw."""
    from shapely.geometry import Polygon as Pg
    hexa = ngon(0, 0, r * .42, 6); g.plate(Pg(circle(0, 0, r, 24)).difference(Pg(hexa)), -.004, .0008, STEEL, F=F, bevel=.0005); g.plate(hexa, -.005, -.0035, DARK_, F=F, sides=False, bevel=0); g.plate(Pg(circle(0, 0, r * 1.12, 24)).difference(Pg(circle(0, 0, r * 1.02, 24))), 0, .0003, DARK_, F=F, sides=False, bevel=0)


def hour_ring(b):
    g = b.g; hv, L, th = rad(52), .25, .02; rv = .872; d = arr([-math.cos(hv), math.sin(hv)]); n = arr([d[1], -d[0]]) * [1, 1]                 # one leg from the fold, in (r, along the axis)
    inn = lambda s, k: arr([rv + d[0] * s, k * d[1] * s]); no = arr([math.sin(hv), math.cos(hv)])
    S = [inn(L, 1), inn(0, 1), inn(L, -1), inn(L, -1) + [no[0] * th, -no[1] * th], [rv + th / math.sin(hv), 0], inn(L, 1) + [no[0] * th, no[1] * th]]; a0, a1 = -3, 183; arcbar(g, C, EA, -UP, AX, a0, a1, S, STEEL, bevel=.0018, n=[144, 40, 14][b.lod])
    if b.lod > 1: return
    # Scale on both inner faces. 90 degrees is noon, 15 degrees an hour, morning on the west side.
    def at(tm, s, k): t = rad(180 - (tm - 6) * 15); D = EA * math.cos(t) - UP * math.sin(t); q = inn(s, k); return C + D * q[0] + AX * q[1], D
    def patch(tm, s, k):
        P, D = at(tm, s, k); up = unit(D * d[0] + AX * k * d[1]); al = unit(np.cross(D, AX)) ; nn = unit(-D * no[0] - AX * k * no[1]); al = unit(np.cross(up, nn)); return Frame(P + nn * .0004, al, up)
    for k in (-1, 1):
        Q, N, I = [], [], []
        for m in range(0, 721):
            tm = 6 + m / 60; ln = .19 if m % 60 == 0 else .105 if m % 30 == 0 else .062 if m % 10 == 0 else .044 if m % 5 == 0 else .024
            if b.lod and m % 10: continue
            F = patch(tm, L * .5, k); w = .0011 if m % 60 == 0 else .0008 if m % 10 == 0 else .0006; j = len(Q) * 4; Q.append(F.p([(-w, -ln / 2, 0), (w, -ln / 2, 0), (w, ln / 2, 0), (-w, ln / 2, 0)])); N.append(np.repeat(F.A[2][None], 4, 0)); I += [(j, j + 1, j + 2), (j, j + 2, j + 3)]
        g.add(np.concatenate(Q), np.concatenate(N), np.zeros((len(Q) * 4, 2)), I, DARK_)
        if b.lod: continue
        r0 = patch(6, 0, k)
        for m in range(0, 25):
            tm = 6 + m / 2; hr = int(tm); mm = '00' if m % 2 == 0 else '30'; h = .021 if m % 2 == 0 else .015; f = lambda q: str((q - 1) % 12 + 1)
            for s, lab in ((L * .5 + (.107 if m % 2 == 0 else .066), f(hr)), (L * .5 - (.107 if m % 2 == 0 else .066), f(hr + 1))):
                F = patch(tm, s, k); w = glyphs(lab, h, 'sans', .05)[1]; v = glyphs(mm, h * .8, 'sans', .05)[1]; lettering(g, F.at(-w / 2 - .005, 0, 0), lab, h, DARK_); lettering(g, F.at(v / 2 + .005, 0, 0), mm, h * .8, DARK_)
        for tm in np.arange(6.25, 18, 1.5):
            for s in (L * .5 - .022, L * .5 + .022): socket(g, patch(tm + .1, s, k), .0085)


def plaza(b):
    """Broken-edged terrace of big pale slabs laid on the skew, held up by rough blocks where the path runs lower."""
    from shapely.geometry import Polygon as Pg, Point
    o = arr([(-4.7, -2.6), (-3.1, -5.5), (-.8, -4.4), (2.0, -3.3), (3.2, -1.8), (3.8, -.5), (3.4, 1.0), (2.9, 2.4), (1.4, 3.4), (-.1, 3.3), (-1.8, 4.0), (-3.0, 2.9), (-3.8, 1.9), (-3.5, .4), (-3.9, -.6), (-3.9, -1.6)]); P = Pg(o); F = Frame((0, 0, 0)).turn(-33); r = b.g.rng; S = ('limestone_smooth', (.98, .97, .93)); W = ('limestone_rockface', (.95, .94, .9))
    if b.lod > 1: b.g.face(np.c_[o, [ground(*p) + .02 for p in o]], S, n=(-.055, -.05, 1), w=.4); return
    y = -7.5; row = 0
    while y < 7.5:
        h = r.uniform(.72, 1.15); x = -7.5 + r.uniform(0, 1)
        while x < 7.5:
            l = r.uniform(.8, 1.9); q = F.p([(x + l / 2, y + h / 2, 0)])[0]
            if P.contains(Point(q[:2])):
                z = ground(q[0], q[1]); edge = P.exterior.distance(Point(q[:2])) < .75; G = Frame(F.p([(x + l / 2, y + h / 2, 0)])[0] * [1, 1, 0] + [0, 0, z], F.A[0], F.A[1]); G = Frame(G.o, unit(G.A[0] + arr([0, 0, .055 * G.A[0][0] + .05 * G.A[0][1]])), G.A[1]).turn(r.uniform(-.5, .5)); t = tone(b.g, .06); a = l / 2 - .009; c = h / 2 - .009
                if b.lod: b.box(-a, a, -c, c, -.5, .02, S, F=G, w=.45, skip='d')
                else:
                    b.box(-a, a, -c, c, -.12, .02 + r.uniform(-.004, .004), S, F=G, bevel=.012, tint=t, w=.45, skip='d')
                    if edge: b.box(-a - .02, a + .02, -c - .02, c + .02, -.62, -.11, W, F=G, bevel=.02, tint=t, w=.6, skip='du')
            x += l
        y += h; row += 1
    b.walk(o, .02, 'stone')


def build(b):
    b.style(wall='granite_grey', trim=STEEL); pillar(b); meridian(b); hour_ring(b); plaza(b); b.solid(rect(-.5, -.5, .5, .5), -.2, 2.8)
