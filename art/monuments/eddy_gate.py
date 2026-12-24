"""Eddy Street gate (W. H. Miller, 1896, given by A. D. White): two banded stone piers with ball finials and a wrought-iron overthrow, ramped side walls,
small piers and openings for walkers. Proportions from a 1905 postcard (public domain), position and heights from the lidar (pier balls at 218.2).
Local axes: x east along the gate, y north (campus side), z above 211.10. The road passes at x = 0."""
import math
import numpy as np
from kit import *
from helpers import *
from shapely.geometry import Polygon as Pg, LineString
INFO = dict(name='Eddy Street Gate', id='eddy-gate', origin=(-201.2, -573.8, 211.10), rotation=.001, year=1896, old=True, near=32, mid=130, reach=1200)
BUFF, RED_ = ('sandstone_buff_rock', (.98, .97, .93)), ('sandstone_red', (.62, .66, .66))       # "Andy White's chocolate layer cake"
TAB, TABY, TABZ = (1.18, .98), .895, 1.62                       # inscribed tablets: size, face (south of the centre line), bottom
TRIM = ('sandstone_buff_smooth', (.95, .93, .88)); IRON = 'iron_black'; PX = 3.55


def course_pier(b, x, y, half, z0, z1, n, first=0, sides='lrfb', bulge=.07):
    """Alternating courses of broken-faced stone, pale and red, each course of one or two blocks."""
    zs = np.linspace(z0, z1, n + 1); r = b.g.rng
    for i in range(n):
        m = (BUFF, RED_)[(i + first) % 2]; j = .005; h = half + (.0 if i % 2 else .012)
        if half > .6 and b.lod == 0:
            c = x + r.uniform(-.25, .25); rough_block(b, x - h, c - j, y - h, y + h, zs[i] + j, zs[i + 1] - j, m, bulge, sides=sides.replace('r', '')); rough_block(b, c + j, x + h, y - h, y + h, zs[i] + j, zs[i + 1] - j, m, bulge, sides=sides.replace('l', ''))
        else: rough_block(b, x - h, x + h, y - h, y + h, zs[i] + j, zs[i + 1] - j, m, bulge, sides=sides)
    b.box(x - half + .03, x + half - .03, y - half + .03, y + half - .03, z0, z1, TRIM, bevel=0, tint=arr([.5] * 3), w=.7, skip='du')         # mortar behind the joints


def ball_cap(b, x, y, half, z, r, out=.13, h=.42, roof=.22):
    """Moulded cap, low pyramid, necking and ball."""
    R = rect(x - half, y - half, x + half, y + half); k = h
    P = np.concatenate([[(-.02, 0), (.02, 0), (.02, k * .14)], curve((.025, k * .15), (.07, k * .34), .5, 4), [(.075, k * .36), (.075, k * .42)], curve((.08, k * .43), (out, k * .66), -.45, 5), [(out, k * .68), (out, k * .95), (out - .012, k), (-.06, k)]])
    b.sweep(R, P, TRIM, closed=True, z=z, bevel=.004, w=.75); b.box(x - half, x + half, y - half, y + half, z, z + k - .01, TRIM, bevel=0, skip='d'); o = half + out - .02
    base = z + k - .004; q = [arr([x + a * o, y + c * o, base]) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; t = r * .62; p = [arr([x + a * t, y + c * t, base + roof]) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4): j = (i + 1) % 4; b.g.face([q[i], q[j], p[j], p[i]], TRIM, w=.85)
    zt = base + roof - .005; b.lathe([(r * .80, 0), (r * .82, r * .12), (r * .62, r * .2), (r * .42, r * .42), (r * .40, r * .5), (r * .5, r * .56), (r * .5, r * .62)], TRIM, F=Frame((x, y, zt)), seg_=[28, 12, 6][b.lod], w=.6)
    b.ball((x, y, zt + r * .56 + r * .97), r, TRIM, n=[36, 14, 8][b.lod], w=.7); return zt + r * 2.5


def main_pier(b, s):
    x = s * PX; h = .80
    R = rect(x - h, -h, x + h, h)
    b.box(x - h - .24, x + h + .24, -h - .24, h + .24, -1.1, .22, BUFF, bevel=.02, w=.75); b.box(x - h - .17, x + h + .17, -h - .17, h + .17, .22, .50, TRIM, bevel=.015, w=.75)
    P = np.concatenate([[(.17, 0)], curve((.17, .01), (.12, .10), .8, 5), [(.11, .11), (.11, .14)], curve((.105, .145), (.02, .30), -.45, 6), [(.015, .31), (.0, .33)]]); b.sweep(R, P, TRIM, closed=True, z=.50, bevel=.004, w=.65); b.box(x - h, x + h, -h, h, .5, .83, TRIM, bevel=.004, skip='du')
    course_pier(b, x, 0, h, .83, 5.52, 9, first=1); ball_cap(b, x, 0, h - .02, 5.52, .325, out=.22, h=.62, roof=.27)
    b.box(x - h - .02, x + h + .02, -h - .02, h + .02, 5.52, 5.60, TRIM, bevel=.006, w=.7)
    b.solid(rect(x - h - .2, -h - .2, x + h + .2, h + .2), -1, 7)
    b.box(x - TAB[0] / 2 - .05, x + TAB[0] / 2 + .05, -TABY + .012, -h + .02, TABZ - .05, TABZ + TAB[1] + .05, TRIM, bevel=.012, w=.5); b.box(x - TAB[0] / 2, x + TAB[0] / 2, -TABY, -TABY + .02, TABZ, TABZ + TAB[1], TRIM, bevel=.004, w=.45, tint=arr([1.06, 1.06, 1.05]))
    # stone bollards that kept the wheels off
    X = x - s * 1.34; b.lathe([(.24, -.4), (.24, .30), (.225, .40), (.17, .49), (.08, .535), (0, .545)], BUFF, F=Frame((X, -.86, 0)), seg_=[20, 10, 6][b.lod], w=.7)


def ramp_wall(b, s):
    """Wall from the main pier to the small pier, its coping sweeping down in a hollow curve."""
    x0, x1 = PX + .80, PX + 2.02; t = .23; low, hi = 2.88, 3.72; g = b.g; F = Frame((0, t, 0), (1, 0, 0), (0, 0, 1)) if s > 0 else Frame((0, -t, 0), (-1, 0, 0), (0, 0, 1))
    q = np.linspace(0, 1, 14 if b.lod == 0 else 5); C = np.stack([x0 + (x1 - x0) * .72 * (1 - np.cos(q * math.pi / 2)), low + (hi - low) * (1 - np.sin(q * math.pi / 2))], 1); C = np.concatenate([C, [(x1, low)]])
    zs = np.linspace(.35, low, 6); pr = Pg(np.concatenate([[(x0, -1), (x1, -1)], C[::-1]]))
    b.box(*sorted((s * x0, s * (x1 - .02))), -t - .1, t + .1, -1.1, .35, TRIM, bevel=.02, w=.7)
    for i in range(5):
        m = (RED_, BUFF)[i % 2]; j = .005; a, c = sorted((s * x0, s * x1)); rough_block(b, a, c, -t, t, zs[i] + j, zs[i + 1] - j, m, .05, sides='fb')
    top = pr.intersection(Pg(rect(x0, low, x1, 9))); g.plate(top, 0, 2 * t, RED_, F=F, back=True, bevel=.01, w=.6)
    cop = LineString(C).buffer(.07, cap_style=2, join_style=2).union(LineString(C + [0, .06]).buffer(.07, cap_style=2, join_style=2)); g.plate(cop, -.06, 2 * t + .06, TRIM, F=F, back=True, bevel=.01, w=.85)


def small_pier(b, x, y, half=.40, z0=-.9, base=.2, top=2.92, n=6, first=0, r=.215):
    b.box(x - half - .09, x + half + .09, y - half - .09, y + half + .09, z0, base, TRIM, bevel=.015, w=.7); course_pier(b, x, y, half, base, top, n, first, bulge=.05); z = ball_cap(b, x, y, half - .01, top, r, out=.12, h=.34, roof=.16); b.solid(rect(x - half - .1, y - half - .1, x + half + .1, y + half + .1), z0, z)


def opening(b, x0, y0, x1, y1, z=2.24, h=.62):
    """Flat stone lintel with a coping between two piers."""
    d = unit([x1 - x0, y1 - y0]); L = math.dist((x0, y0), (x1, y1)); F = Frame((x0, y0, 0), (d[0], d[1], 0), (-d[1], d[0], 0)); b.box(-.05, L + .05, -.22, .22, z, z + h - .12, BUFF, F=F, bevel=.014, w=.6); b.box(-.05, L + .05, -.29, .29, z + h - .12, z + h, TRIM, F=F, bevel=.014, w=.85)
    if b.lod == 0:
        for u in (0, ): rockface(b.g, F.at(0, -.22, z) * Frame((0, 0, 0), (1, 0, 0), (0, 0, 1)), L, h - .13, BUFF, .045, .03, None, .6)


def overthrow(b):
    """Wrought iron between the piers: a lattice band with circles and scrolls, corner brackets, and the crest with its medallion."""
    g = b.g; F = Frame((0, 0, 0), (1, 0, 0), (0, 0, 1)); x = PX - .80; z0, z1 = 4.50, 5.24; W = .05; bar = lambda P, w=W, d=.014, z=0, taper=None: flatbar(g, P, w, d, IRON, F, z, taper)
    for z, h in ((z0, .055), (z1, .055), (z0 + .13, .022), (z1 - .13, .022)): b.box(-x - .06, x + .06, -.032, .032, z - h / 2, z + h / 2, IRON, bevel=.003)
    if b.lod > 1: b.box(-x, x, -.004, .004, z0, z1, 'metal_perforated', bevel=0); return
    n = 26 if b.lod == 0 else 12; zc = (z0 + z1) / 2; hb = (z1 - z0) / 2 - .13
    for k in range(9):
        u = -x + (k + .5) * 2 * x / 9; w = x / 9
        if k % 2 == 0:
            for r in (hb * .92, hb * .55): bar(circle(u, zc, r, 36 if b.lod == 0 else 14)[list(range(36 if b.lod == 0 else 14)) + [0]])
            for s in (-1, 1): bar([(u + s * hb * .92, zc), (u + s * w, zc)])
        else:
            for sx in (-1, 1):
                for sz in (-1, 1): bar(scroll(u + sx * w * .52, zc + sz * hb * .50, hb * .46, hb * .10, 90 if sz < 0 else 270, 1.35, n, sx * sz), taper=np.linspace(1, .6, n))
            bar([(u, z0 + .13), (u, z1 - .13)]); bar([(u - w, zc), (u + w, zc)], d=.01)
        for s in (-1, 1): bar([(u + s * w, z0), (u + s * w, z1)], d=.018)
    for i in range(44 if b.lod == 0 else 0):                                                                                        # row of small rings in the border strips
        u = -x + (i + .5) * 2 * x / 44; [bar(np.concatenate([circle(u, z, .042, 10), circle(u, z, .042, 10)[:1]]), w=.02, d=.007) for z in (z0 + .066, z1 - .066)]
    for s in (-1, 1):                                                                                                                # brackets in the corners
        q = np.linspace(0, 1, 18); A = np.stack([s * (x - .02 - .78 * q), z0 - .02 - .92 * (1 - q) ** 1.7], 1); bar(A, d=.018); bar([(s * (x - .005), z0), (s * (x - .005), z0 - 1.0)], d=.018)
        for c, r, a, t, k in (((x - .22, z0 - .26), .20, 200, 1.5, 1), ((x - .50, z0 - .14), .12, 20, 1.4, -1), ((x - .12, z0 - .60), .105, 90, 1.4, -1)): bar(scroll(s * c[0], c[1], r, .02, a if s > 0 else 180 - a, t, n, k * s), taper=np.linspace(1, .55, n))
    zb = z1 + .03; M = Frame((0, 0, zb + .50), (1, 0, 0), (0, 0, 1))                                                                   # crest
    b.lathe([(.36, -.02), (.37, 0), (.36, .02), (.31, .026), (.30, .014), (0, .012)], 'bronze_patina', F=M, seg_=[48, 16, 8][b.lod]); b.lathe([(.36, .02), (.0, .02)], 'bronze_patina', F=M.turn(180, 'y'), seg_=[48, 16, 8][b.lod])
    if b.lod == 0: relief_head(g, M)
    bar([(0, zb + .86), (0, zb + 1.72)], w=.022, d=.022); b.ball((0, 0, zb + 1.50), .035, IRON); spear(g, F, 0, zb + 1.60)
    for s in (-1, 1):
        q = np.linspace(0, 1, 26); bar(np.stack([s * (.10 + 1.15 * q ** 1.1), zb + .14 + 1.02 * np.sin(q * 1.35) ** 1.5 * (.55 + .45 * q)], 1), d=.02, taper=np.linspace(1.1, .6, 26))   # laurel sprays
        for i in range(11 if b.lod == 0 else 5):
            t = .12 + .85 * i / (10 if b.lod == 0 else 4); c = arr([s * (.10 + 1.15 * t ** 1.1), zb + .14 + 1.02 * math.sin(t * 1.35) ** 1.5 * (.55 + .45 * t)]); a = 62 - 20 * t
            for e in (-1, 1): leaf(g, F, c, (a + e * 42) if s > 0 else 180 - (a + e * 42), .20 * (1 - .25 * t))
        for c, r, a, t, k in (((.62, .20), .19, 180, 1.6, -1), ((1.03, .16), .15, 180, 1.6, 1), ((1.42, .13), .12, 180, 1.6, -1), ((1.72, .09), .08, 180, 1.4, 1), ((.36, 1.02), .13, 270, 1.5, 1)): bar(scroll(s * c[0], zb + c[1], r, .02, a if s > 0 else 180 - a, t, n, k * s), taper=np.linspace(1, .55, n))
    b.solid(rect(-x, -.1, x, .1), 4.4, 7)


def leaf(g, F, c, a, L):
    t = np.linspace(0, 1, 7); w = L * .16 * np.sin(np.pi * t ** .8); P = np.concatenate([np.stack([t * L, w], 1), np.stack([t * L, -w], 1)[-2:0:-1]]); g.plate(P, -.004, .004, IRON, F=F.at(c[0], c[1]).turn(a), back=True, bevel=.0015)


def spear(g, F, x, z):
    """Fleur-de-lis."""
    m = arr([(0, 0), (.035, .05), (.05, .11), (.03, .19), (0, .27), (-.03, .19), (-.05, .11), (-.035, .05)]); g.plate(m, -.008, .008, IRON, F=F.at(x, z), back=True, bevel=.003)
    for s in (-1, 1): q = arr([(.0, .02), (.05, .05), (.10, .12), (.105, .17), (.075, .185), (.085, .14), (.05, .09), (.01, .06)]) * [s, 1]; g.plate(q, -.007, .007, IRON, F=F.at(x, z), back=True, bevel=.003)
    g.plate(rect(-.07, .005, .07, .03), -.01, .01, IRON, F=F.at(x, z), back=True, bevel=.003)


def relief_head(g, M):
    """Bearded head in profile, low relief, as on a coin."""
    P = arr([(-.09, -.19), (-.02, -.20), (.03, -.17), (.055, -.12), (.10, -.105), (.115, -.06), (.095, -.03), (.108, -.01), (.10, .012), (.128, .035), (.108, .075), (.112, .10), (.085, .155), (.03, .19), (-.04, .195), (-.10, .165), (-.13, .10), (-.128, .02), (-.10, -.05), (-.10, -.12)])
    g.plate(P, .012, .030, 'bronze_patina', F=M, bevel=.010, corner=.01); g.plate(arr([(-.12, .02), (-.06, .06), (.02, .10), (.07, .15), (.02, .19), (-.05, .192), (-.11, .155), (-.135, .09)]), .028, .037, 'bronze_patina', F=M, bevel=.007); g.plate(arr([(-.03, -.03), (.09, -.045), (.10, -.09), (.05, -.12), (.03, -.165), (-.02, -.15), (-.05, -.09)]), .028, .036, 'bronze_patina', F=M, bevel=.007); g.ball((-.035, .005, .03), .02, 'bronze_patina', F=M, squash=1.3)


def build(b):
    b.style(wall='sandstone_buff_rock', trim='sandstone_buff_smooth')
    for s in (-1, 1): main_pier(b, s); ramp_wall(b, s)
    a = PX + 2.40; small_pier(b, a, 0, first=0); small_pier(b, -a, 0, first=0)
    # both ends come forward, towards the street: an opening for walkers, then the last pier
    e = (a + 2.05, -1.35); small_pier(b, *e, half=.46, top=3.05, first=1, r=.24); opening(b, a + .40, -.22, e[0] - .40, e[1] + .30)
    w = (-a - 2.42, 0.); small_pier(b, *w, first=1); opening(b, -a - .40, 0, w[0] + .40, 0)
    v = (w[0] - 1.25, -2.05); small_pier(b, *v, half=.50, top=3.05, first=1, r=.24); d = unit(arr(v) - w); p, q = arr(w) + d * .40, arr(v) - d * .5; F = Frame((*p, 0), (d[0], d[1], 0), (-d[1], d[0], 0)); L = math.dist(p, q); zs = np.linspace(-.6, 2.86, 6)
    for i in range(5):
        m = (BUFF, RED_)[i % 2]; t = tone(b.g, .08); b.box(0, L, -.24, .24, zs[i] + .005, zs[i + 1] - .005, m, F=F, bevel=.012, tint=t)
        if b.lod == 0: rockface(b.g, F.at(0, -.24, zs[i] + .005) * Frame((0, 0, 0), (1, 0, 0), (0, 0, 1)), L, zs[1] - zs[0] - .01, m, .05, .03, t, None)
    b.box(-.05, L + .05, -.31, .31, 2.86, 3.02, TRIM, F=F, bevel=.014, w=.85); overthrow(b)
