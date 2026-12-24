"""John M. Olin Library, 1961 (Warner, Burns, Toan & Lunde). A limestone box of tall slots on a recessed glass storey, over a Llenroc podium.

STUDY. Local metres on the true wall direction (2.19 degrees). z 0 = lawn and ground floor. L = lidar, P = my own straightened photographs of March 2010
(cameras solved to half a pixel, corners from two photographs agree to 1 to 3 cm), C = Commons 2009-2026, A = aerials, G = the client's views 2019 and 2021.
Grid (P, L): columns 6.604 m apart west-east (10 bays, x -32.10 .. 33.94), 7.62 m north-south (3 bays, y -21.42 .. 1.44). Everything hangs on it.
Box (L): north and south faces y 4.46 / -24.44, x -32.43 .. 34.27; west and east faces x -34.25 / 36.10, y -21.86 .. 1.89; notched corners with a
  dark steel column in each, paired joints at every floor (C 08). Stone from 6.62 to 18.42, four storeys 2.83 high. Panels stand 3 cm proud of the floor bands.
Slots, per storey:  NORTH 51 and SOUTH 51 (P, C: the same), pitch 1.3208 (4 ft 4 in). Every fifth, on the column line, is deeper, glazed to the
  floor and stands between two thin ribs: 11 of those, 40 with a near-black panel in the lowest 0.77.   EAST 16, pitch 1.524, deep ones 1, 6, 11, 16.
  WEST 15 wide windows (panel 0.85) and 16 narrow ones, one after the other, between projecting fins, white blinds in many.
  Returns: one slot in the north and south slabs' ends, a metal strip in the joint of the others (C 08).
Stains (P, G): the top storey under the coping is black at the top edge in fingers 0.5 to 2 m long, the lower storeys nearly clean. Rust on the west front, 3rd floor (C 01).
Top storey: set back 2.2, two panes a bay (N, S), three (E, W), light railing in lengths of two modules. Metal roof edge (L section): skirt, 62 degree
  slope with lapped sheets between ribs, 6 to a bay on N and S, 7 on E and W, then cap pieces leaning OUT with gaps between them. White membrane hip
  roof at 20.5 degrees, deck 24.87.
Podium: roof +4.0, limestone fascia 3.53 .. 4.05 in stones of 1.10 m, six to a bay, dark in the middle and pale along the joints (P 1905). Llenroc piers
  0.6 x 1.2 on every column line: NORTH 10, SOUTH 10, WEST 5 and a corner block; three panes a bay over a blue-grey base 0.22 .. 0.68. One round vent, pier x -12.3.
North door (G 2021): grey steel double door, notices on both leaves, dark panel over it, middle pane of the bay x -18.9 .. -12.3. (A bronze door of 2022 in C 02.)
West entrance (E = entrance photograph before 2020): four gold-anodised leaves 0.99 apart with two lights each, dark pulls, sidelights with a middle rail, slabs of 1.3 m sloping
  down to a drain and the asphalt, a bowl planter 1.5 across before each pier. West piers 0.9 wide (E, scaled on the 7.62 m bay).
Inside (I = three interiors of 2025, seen from inside only): white columns, hanging strip lights, a wood lattice over the middle, long oak tables with blue chairs and lamp bars, orange lounge
  chairs at the glass, low bookcases, wood back wall with washed panels and shelves. Plan positions are guessed. North hall and west lobby are real geometry without a pane.
Evening (N = three dusk and night photographs): ground floor and top storey glow as two unbroken bands, the westernmost top bay stays dark, hardly one slot in thirty is lit.
Behind the glass (P, G): rows of strip lights, a pale wooden reading counter along the glass, white curtains in the two east bays.
Terrace (A 2023, N; rails also in G 2021): +4.77, six pale benches 4.2 long, galvanised rails with uprights round it and along the walk, lamps with one arm. (Until about 2019: twelve concrete benches.)
North-west (P): stair 13 and 7 risers, y 16.5 .. 20.25, between Llenroc walls y 14.05 .. 14.9 and 21.9 .. 22.85, west ends x -42.3, top 4.6. Landing +0.7 on a
  water-stained concrete lip 0.48 .. 0.72, cafe under the stair.
Not in any photograph: the south wall of the podium east of x 0 and its doors; taken from the north side and three oblique views (C 05, 06, 07)."""
from kit import *
from kit.core import *
from kit.openings import tone
from kit_ext import quarry, pane as see
INFO = dict(slug='olin-library', name='John M. Olin Library', osm=[155290561], year=1961, old=False, landmark=True, rotation=2.19, corner='sw')

XC, YC, MX, MY = .92, -9.99, 1.3208, 1.524
X = [XC + (k - 5) * 5 * MX for k in range(11)]; Y = [YC + (j - 1.5) * 5 * MY for j in range(4)]
N_, S_, W_, E_ = 4.46, -24.44, -34.25, 36.10; X0, X1, Y0, Y1 = -32.43, 34.27, -21.86, 1.89
TOP, BASE, STOREY, SLOT, PANEL, PANELW = 18.42, 6.62, 2.83, 2.385, .77, .85
LS = 'limestone_smooth'; STONE = MATBY[LS]['albedo']; ALU = ('aluminium', '#b4b7b8'); DARKP = ('spandrel_glass', '#8c8f92'); STEEL = ('paint_smooth', '#5d6870'); BRONZE = ('metal_dark', '#2a2d30'); MET = ('copper_leaded', (1., .93, .9))
ROWS = [(17.88 - STOREY * k - SLOT, 17.88 - STOREY * k) for k in range(4)]
GX0, GX1, GY0, GY1 = -32.9, 34.75, -22.25, 2.25      # glass line of the two open storeys
FAS0, FAS1, ROOF = 3.53, 4.05, 3.98


# ------------------------------------------------------------------ rooms behind the glass
def pane(g, R, z, size, kind=5, blind=.008, **k):
    """Glass with a stated room (5 library, 7 lobby, 6 cafe). The kit has no word for it yet, so it travels in the unused frame width and is written as _ROOM below."""
    g.glass(R, z, size, blind=blind, frame=-kind, **k)


STRIP, WARM, SOFT = 'strip', 'warm', 'soft'


def glow(g, F, R, z=0., what=WARM, i=0):
    """A lit surface indoors: a strip light, a wall washed with light, or a pale thing that only receives it. g is see.room(b)."""
    g.plate(R, z - .01, z, ('paint_smooth', dict(strip='#fff6e4', warm=('#d8bd8c', '#cfae78', '#dcc79c')[i % 3], soft='#d9d2c4')[what]), F=F, sides=False, bevel=0, w=dict(strip=1., warm=(.16, .1, .22)[i % 3], soft=0.)[what])


# ------------------------------------------------------------------ the box
def slots_ns(L):
    P = []; u = 0; m = (L - 50 * MX) / 2
    for i in range(51):
        c = m + i * MX; full = i % 5 == 0; w, r = (.18, .07) if full else (.215, 0)
        P.append(('panel', u, c - w - r));
        if r: P.append(('rib', c - w - r, c - w))
        P.append(('full' if full else 'slot', c - w, c + w));
        if r: P.append(('rib', c + w, c + w + r))
        u = c + w + r
    return P + [('panel', u, L)]


def slots_e(L):
    P = []; u = 0; m = (L - 15 * MY) / 2
    for i in range(16):
        c = m + i * MY; full = i % 5 == 0; w, r = (.18, .07) if full else (.215, 0)
        P.append(('panel', u, c - w - r)); r and P.append(('rib', c - w - r, c - w)); P.append(('full' if full else 'slot', c - w, c + w)); r and P.append(('rib', c + w, c + w + r)); u = c + w + r
    return P + [('panel', u, L)]


def slots_w(L):
    P = []; m = (L - 15 * MY) / 2; f = .14; P.append(('panel', 0, m - .18 - .0))
    for i in range(16):
        c = m + i * MY; P.append(('narrow', c - .18, c + .18))
        if i < 15: a, e = c + .18, c + MY - .18; P += [('rib', a, a + f), ('wide', a + f, e - f), ('rib', e - f, e)]
    return P + [('panel', m + 15 * MY + .18, L)]


def fingers(r, n, wet):
    """How dark and how long the runs are in n columns: broad patches with sharp fingers in them, never even."""
    x = np.arange(n) / 9.; f = np.interp(x, np.arange(0, 12, .55), r.random(22)); q = np.interp(x, np.arange(0, 12, .19), r.random(64)); a = np.clip(wet * (.25 + 1.05 * f) + .55 * (q - .5), 0, 1); return a, .12 + 1.05 * np.clip(f * .8 + (q - .35) * .7, 0, 1.2)


def stained(g, F, u0, u1, v0, v1, z, k, tone_, n=8, m=5, wet=.62):
    """A stone panel with the black runs that hang down from the coping. k: how strong."""
    r = g.rng; u = np.linspace(u0, u1, n + 1); t = np.linspace(0, 1, m + 1) ** 1.25; v = v1 - (v1 - v0) * t; a, ln = fingers(r, n + 1, wet); a[[0, -1]] *= .7; U, V = np.meshgrid(u, v)
    s = k * a[None] * np.clip(1.12 - t[:, None] / ln[None], 0, 1) ** .8; s = np.clip(1.4 * s + k * .4 * np.clip(1 - t[:, None] * 5, 0, 1) + r.uniform(0, .05, s.shape), 0, .86)
    if g.mid: j, i = np.unique(np.linspace(0, m, max(2, m // 2) + 1).round().astype(int)), np.unique(np.linspace(0, n, max(2, n // 2) + 1).round().astype(int)); U, V, s, n, m = U[np.ix_(j, i)], V[np.ix_(j, i)], s[np.ix_(j, i)], len(i) - 1, len(j) - 1
    c = (1 - s)[..., None] ** arr([1.0, 1.04, 1.0]) * tone_; q = np.arange((n + 1) * (m + 1)).reshape(m + 1, n + 1); A, B, C, D = q[1:, :-1].ravel(), q[1:, 1:].ravel(), q[:-1, 1:].ravel(), q[:-1, :-1].ravel(); o = g.uvo(LS)
    g.add(np.c_[U.ravel(), V.ravel(), np.full(U.size, z)], (0, 0, 1), np.c_[U.ravel(), V.ravel()] + o, np.r_[np.c_[A, B, C], np.c_[A, C, D]], LS, np.clip(c, .05, 1).reshape(-1, 3), np.clip(.2 + s * .5, 0, 1).ravel(), F)


def rect_front(g, F, u0, u1, v0, v1, z, mat, tint=None, w=None): g.face([(u0, v0, z), (u1, v0, z), (u1, v1, z), (u0, v1, z)], mat, F=F, tint=tint, w=w)


def light(g, F, u0, u1, z0, z1, d, full, room, pan=PANEL):
    """Glass, near-black panel and the thin aluminium frame of one slot, d behind the stone. About one in seven has its white blind down some way."""
    r = z0 + pan; w = u1 - u0; q = g.rng.random(); b = .008 if q < (.55 if w > .5 else .86) else g.rng.choice([.2, .45, .97], p=[.3, .4, .3])
    pane(g, rect(u0, r, u1, z1), -d, (w, z1 - r), blind=b, lit=.035, F=F, org=(u0, r), lights=(1, 1), color='#b4b7b8', room=room)
    if full: pane(g, rect(u0, z0, u1, r), -d, (w, pan), lit=.035, F=F, org=(u0, z0), lights=(1, 1), color='#b4b7b8', room=room)
    else: rect_front(g, F, u0, u1, z0, r, -d + .012, DARKP, tint=1 - .3 * g.rng.random())
    f, z = .028, -d + .03
    for a, c in ((u0, u0 + f), (u1 - f, u1)): rect_front(g, F, a, c, z0, z1, z, ALU)
    g.box(u0 + f, u1 - f, r - .022, r + .022, -d, z + .012, ALU, F=F, bevel=0, skip='lrd'); rect_front(g, F, u0 + f, u1 - f, z1 - f, z1, z, ALU); g.box(u0 + f, u1 - f, z0, z0 + .035, -d, z, ALU, F=F, bevel=0, skip='lrdf')


def face(b, p0, p1, P, out=0., bay=5, stain=.6):
    """One side of the box: P lists panels, ribs and lights from the left, seen from outside."""
    g = b.g; F = Frame.wall(p0, p1).at(0, 0, out); L = float(np.hypot(*(arr(p1) - p0))); band = -.028; edges = [BASE] + [z for r in ROWS[::-1] for z in r] + [TOP]
    cut = sorted({0., L} | {round((a + c) / 2, 4) for kind, a, c in P if kind == 'panel' and .5 < c - a} | {round((a + c) / 2, 4) for kind, a, c in P if kind == 'wide'})
    for z0, z1 in zip(edges[0::2], edges[1::2]):
        for a, c in zip(cut[:-1], cut[1:]): g.box(a, c, z0, z1, -.4, band + g.rng.uniform(-.0025, .0025), LS, F=F, bevel=.006, skip='d' if a == 0 or c == L else 'lrd', tint=1 - .07 * g.rng.random(), w=.45 if z1 == TOP else .25)
    quarry.backing(b, lambda: [rect_front(g, F, .3, L - .3, z0 - .06, z1 + .06, -.42, ('metal_dark', (.7, .7, .7))) for z0, z1 in zip(edges[0::2], edges[1::2])])
    base = g.panes + 1; g.panes += 4 * (len(P) // (2 * bay) + 2)
    for k, (z0, z1) in enumerate(ROWS):
        n = 0
        for kind, a, c in P:
            if c - a < .004: continue
            if kind == 'panel':
                t = 1 - .07 * g.rng.random()
                if b.lod == 0 and c - a > .3 and (k == 0 or g.rng.random() < .5):
                    g.plate(rect(a, z0, c, z1), -.36, 0, LS, F=F, bevel=0, front=False, tint=t); stained(g, F, a, c, z0, z1, 0, (1. if k == 0 else .22 / k ** .5) * stain, t, 14 if k == 0 else 6, 9 if k == 0 else 4)
                else: g.plate(rect(a, z0, c, z1), -.36, 0, LS, F=F, bevel=.01, tint=t, w=.25)
            elif kind == 'rib': g.box(a, c, z0, z1, -.4, .055, LS, F=F, bevel=.008, skip='d', tint=1 - .06 * g.rng.random(), w=.3)
            else:
                n += 1; light(g, F, a, c, z0, z1, dict(slot=.10, full=.33, wide=.17, narrow=.2)[kind], kind in ('full', 'narrow'), base + 4 * ((n - 1) // bay) + k, PANELW if kind == 'wide' else PANEL)


def ends(b):
    """The eight returns at the notched corners: x sign, y sign."""
    g = b.g; e = .004; edges = [BASE] + [z for r in ROWS[::-1] for z in r] + [TOP]
    def side(p0, p1, items):
        F = Frame.wall(p0, p1).at(0, 0, -e); L = float(np.hypot(*(arr(p1) - p0)))
        for z0, z1 in zip(edges[0::2], edges[1::2]): g.box(.004, L - .004, z0, z1, -.4, -.034, LS, F=F, bevel=.006, skip='lrd', w=.35)
        for k, (z0, z1) in enumerate(ROWS):
            for kind, a, c in items:
                if kind == 'panel':
                    g.plate(rect(a, z0, c, z1), -.36, -.001, LS, F=F, bevel=.008, front=b.lod > 0, w=.3)
                    if b.lod == 0: stained(g, F, a, c, z0, z1, -.0005, .8 if k == 0 else .25, .97, 8, 5)
                elif kind == 'slot': g.panes += 1; light(g, F, a, c, z0, z1, .12, False, g.panes)
                elif kind == 'steel': g.box(a, c, z0, z1, -.1, -.02, ('metal_panel_light', '#a8adae'), F=F, bevel=0, skip='d')
    for ys, yf in ((1, N_), (-1, S_)):
        yi = Y1 if ys > 0 else Y0
        for xs, xi in ((-1, X0), (1, X1)):
            a, c = (xi, yf), (xi, yi); L = abs(yf - yi); it = [('panel', .013, L - .97), ('slot', L - .90, L - .47)]; fl = lambda I, L=L: [(k, L - q, L - p) for k, p, q in I][::-1]
            west = (xs < 0) == (ys > 0)      # the outside looks along the return with the outer corner on its left
            side(a, c, it) if west else side(c, a, fl(it))
            xo = W_ if xs < 0 else E_; L2 = abs(xo - xi); a, c = (xi, yi), (xo, yi); it = [('panel', .5, L2 - .27), ('steel', L2 - .265, L2 - .175), ('panel', L2 - .17, L2 - .013)]
            side(a, c, it) if west else side(c, a, [(k, L2 - q, L2 - p) for k, p, q in it][::-1])


def tower(b):
    g = b.g
    if b.lod == 0:
        face(b, (X1, N_), (X0, N_), slots_ns(X1 - X0), stain=1.05); face(b, (X0, S_), (X1, S_), slots_ns(X1 - X0), stain=.8); face(b, (E_, Y0), (E_, Y1), slots_e(Y1 - Y0)); face(b, (W_, Y1), (W_, Y0), slots_w(Y1 - Y0), bay=6); ends(b)
    else:
        for p0, p1, k in (((X1, N_), (X0, N_), 'n'), ((X0, S_), (X1, S_), 'n'), ((E_, Y0), (E_, Y1), 'e'), ((W_, Y1), (W_, Y0), 'w')): far_face(b, p0, p1, k)
        for xs, xi, xo in ((-1, X0, W_), (1, X1, E_)):
            for ys, yi, yo in ((1, Y1, N_), (-1, Y0, S_)):
                w = (xs < 0) == (ys > 0)
                for p, q in (((xi, yo), (xi, yi)), ((xi, yi), (xo, yi))): p, q = (p, q) if w else (q, p); L = float(np.hypot(*(arr(q) - p))); rect_front(g, Frame.wall(p, q), 0, L, BASE, TOP, 0, LS, tint=.93)
    R = cross(0); In = Polygon(rect(GX0, GY0, GX1, GY1))
    for q in polys(Polygon(R).difference(In)): V, I = tri2d(q); g.add(np.c_[V, np.full(len(V), TOP - .02)], (0, 0, 1), V, I, 'roof_gravel'); g.add(np.c_[V, np.full(len(V), 6.42)], (0, 0, -1), V, I, ('stucco', '#b3a58f'), w=.2)
    if b.lod < 2:
        g.sweep(cross(-.09), [(-.05, 6.36), (0, 6.36), (0, BASE + .02), (-.05, BASE + .02)], BRONZE, closed=True, bevel=0)
        g.sweep(cross(0), [(-.11, TOP - .03), (.012, TOP - .03), (.012, TOP + .075), (-.035, TOP + .075), (-.035, TOP - .02)], ('metal_dark', '#4c4d4b'), closed=True, bevel=0, tint=.9)
    b.solid(R, BASE - .1, TOP); b.solid(rect(GX0, GY0, GX1, GY1), ROOF, 24)
    # the dark column in every notch
    for sx, xi in ((-1, X0), (1, X1)):
        for sy, yi in ((1, Y1), (-1, Y0)):
            f = ccw(arr([(xi + sx * p, yi + sy * q) for p, q in ((-.32, -.32), (.5, -.32), (.5, 0), (0, 0), (0, .44), (-.32, .44))][::1 if sx * sy > 0 else -1]))
            g.prism(f, ROOF, 20.3, STEEL, top=False, bevel=0, corner=.008)
            if b.lod == 0:      # a pair of joints at every floor, and a cap under the brim
                for z in [r[1] + d for r in ROWS for d in (.03, .4)] + [5.2, 19.4]: g.sweep(f, [(-.004, 0), (.0015, 0), (.0015, .012), (-.004, .012)], ('metal_dark', (.6, .6, .6)), z=z, closed=True, bevel=0)
                g.prism(offset(f, .05), 20.12, 20.3, STEEL, top=False, bottom=True, bevel=.004, tint=.8)


def far_face(b, p0, p1, k):
    """Distance version. LOD1 keeps every slot as a real recess with its near-black foot, because this is what the quad sees. LOD2: dark strips on a pale wall."""
    g = b.g; F = Frame.wall(p0, p1); L = float(np.hypot(*(arr(p1) - p0))); edges = [BASE] + [z for r in ROWS[::-1] for z in r] + [TOP]; P = dict(n=slots_ns, e=slots_e, w=slots_w)[k](L)
    if b.lod == 2:
        for z0, z1, t in ((BASE, 11.8, .95), (11.8, ROWS[0][0] + .6, .93), (ROWS[0][0] + .6, TOP - .5, .62), (TOP - .5, TOP, .9)): rect_front(g, F, 0, L, z0, z1, -.05, LS, tint=t)
        for j, (z0, z1) in enumerate(ROWS):
            for kind, a, c in P:
                if kind in ('slot', 'full', 'wide'): rect_front(g, F, a, c, z0, z1, .0, ('metal_dark', (1.1, 1.2, 1.45)))
        return
    for z0, z1 in zip(edges[0::2], edges[1::2]): g.box(0, L, z0, z1, -.33, -.028, LS, F=F, skip='d', tint=.97)
    for j, (z0, z1) in enumerate(ROWS):
        n = 0
        for kind, a, c in P:
            if c - a < .02: continue
            if kind == 'panel':
                if j == 0: stained(g, F, a, c, z0, z1, 0, 1. if k == 'n' else .7, .95, 3, 3)
                else: rect_front(g, F, a, c, z0, z1, 0, LS, tint=.97 - .07 * g.rng.random())
            elif kind == 'rib': g.box(a, c, z0, z1, -.3, .055, LS, F=F, skip='dfb', tint=.94)
            else:
                n += 1; d = dict(slot=.10, full=.33, wide=.17, narrow=.2)[kind]; full = kind in ('full', 'narrow'); r = z0 + (0 if full else PANELW if kind == 'wide' else PANEL); g.panes += n % 5 == 1
                pane(g, rect(a, r, c, z1), -d, (c - a, z1 - r), F=F, org=(a, r), lights=(1, 1), room=g.panes, lit=.035, blind=.97 if kind == 'wide' and g.rng.random() < .3 else .008)
                if not full: rect_front(g, F, a, c, z0, r, -d, DARKP)
                if kind in ('slot', 'full'):
                    for x in (a, c): g.face([F.p((x, z0, -d)), F.p((x, z0, 0)), F.p((x, z1, 0)), F.p((x, z1, -d))], LS, tint=.85, n=F.v((1 if x == a else -1, 0, 0)))


def cross(o):
    """Outline of the box with its notched corners, o further out."""
    w, e, n, s = W_ - o, E_ + o, N_ + o, S_ - o; x0, x1, y0, y1 = X0 - o, X1 + o, Y0 - o, Y1 + o
    return arr([(w, y0), (x0, y0), (x0, s), (x1, s), (x1, y0), (e, y0), (e, y1), (x1, y1), (x1, n), (x0, n), (x0, y1), (w, y1)])


# ------------------------------------------------------------------ the two glass storeys
def open_storey(b, z0, z1, kind):
    """Glass between dark columns: 2 panes a bay on the long sides, 3 on the short ones."""
    g = b.g; h = z1 - z0; col = '#8f9496' if kind == 'top' else '#33373a'; m = ('aluminium', '#9b9fa0') if kind == 'top' else BRONZE; cm = ('paint_smooth', '#55534e') if kind == 'top' else ('paint_smooth', '#3d4246'); hd = .16
    for p0, p1, cs, n in (((X1 - .3, GY1), (X0 + .3, GY1), [X1 - .3 - x for x in X[::-1]], 2), ((X0 + .3, GY0), (X1 - .3, GY0), [x - X0 - .3 for x in X], 2), ((GX1, Y0 + .3), (GX1, Y1 - .3), [y - Y0 - .3 for y in Y], 3), ((GX0, Y1 - .3), (GX0, Y0 + .3), [Y1 - .3 - y for y in Y[::-1]], 3)):
        F = Frame.wall(p0, p1); L = float(np.hypot(*(arr(p1) - p0))); cs = [0 if i == 0 else L if i == len(cs) - 1 else c for i, c in enumerate(cs)]
        if b.lod == 2: g.glass(rect(0, z0, L, z1), 0, (L, h), F=F, org=(0, z0), lights=((len(cs) - 1) * n, 1), bar=.12, frame=.1, color=col); continue
        g.box(0, L, z1 - hd, z1 + .06, -.08, .03, m, F=F, bevel=0, skip='lrdb'); g.box(0, L, z0 - .1, z0 + .1, -.08, .04, m, F=F, bevel=0, skip='lrdf')
        for a, c in zip(cs[:-1], cs[1:]):
            u0, u1 = a + .33 * (a > 0), c - .33 * (c < L); w = (u1 - u0) / n; g.panes += 1
            dark = kind == 'top' and p0[1] > 0 and p0[0] > 0 and c == cs[-1]
            if dark or kind == 'low' and g.rng.random() < .3: g.glass(rect(u0, z0 + .1, u1, z1 - hd), -.03, (u1 - u0, h - hd - .1), F=F, org=(u0, z0 + .1), lights=(n, 1), bar=0 if b.lod == 0 else .1, color=col, room=g.panes, blind=.97, lit=0. if dark else .3)
            else: see.clear(b, F, [rect(u0 + w * k, z0 + .1, u0 + w * (k + 1), z1 - hd) for k in range(n)], -.03)
            if b.lod == 0:
                for i in range(1, n): u = u0 + w * i; g.box(u - .055, u + .055, z0 + .1, z1 - hd, -.05, .07, m, F=F, bevel=.004, skip='dfb'); g.box(u - .012, u + .012, z0 + .1, z1 - hd, .07, .082, ALU, F=F, bevel=0, skip='dfb')
        for c in cs[1:-1]: g.box(c - .33, c + .33, z0, z1, -.06, .09, cm, F=F, bevel=.008, skip='dfb', tint=1 - .1 * g.rng.random())
    if b.lod < 2: ring(b, z0 - .02, z1 - .01, kind)


def ring(b, z0, z1, kind):
    """What stands behind the glass of the two open storeys: a core 5.5 m in, washed walls and shelves on it, strip lights and tables on the way there."""
    g = see.room(b); d = 5.5; x0, x1, y0, y1 = GX0, GX1, GY0, GY1; O = Polygon(rect(x0 + .1, y0 + .1, x1 - .1, y1 - .1)).difference(Polygon(rect(x0 + d, y0 + d, x1 - d, y1 - d))); r = np.random.default_rng(3 + len(kind))
    g.plate(O, z0 - .02, z0, ('stucco', '#6a6660'), sides=False, bevel=0); V, I = tri2d(polys(O)[0]); g.add(np.c_[V, np.full(len(V), z1)], (0, 0, -1), V, I, ('stucco', '#d6d2c6'))
    for p0, p1 in (((x1 - d, y1 - d), (x0 + d, y1 - d)), ((x0 + d, y0 + d), (x1 - d, y0 + d)), ((x1 - d, y0 + d), (x1 - d, y1 - d)), ((x0 + d, y1 - d), (x0 + d, y0 + d))):
        F = Frame.wall(p0, p1); L = float(np.hypot(*(arr(p1) - p0))); n = round(L / 2.2)
        for i in range(n):
            a, c = L * i / n, L * (i + 1) / n
            if i % 4 < 2: shelf(b, F, a + .04, c - .04, z0, z0 + 1.5, 4, i)
            else: glow(g, F, rect(a + .05, z0 + .7, c - .05, z1), 0, WARM, i); rect_front(g, F, a, c, z0, z0 + .7, .01, OAK)
            if i % 4 < 2: glow(g, F, rect(a, z0 + 1.5, c, z1), 0, WARM, 2)
        for q in (1.4, 3.6):
            for i in range(round(L / 3.3)): u = 3.3 * i + .4; glow(g, F, rect(u, z1 - .17, u + 2.6, z1 - .11), q, STRIP); g.box(u, u + 2.6, z1 - .17, z1 - .1, q - .07, q - .005, ('paint_smooth', '#e8e8e4'), F=F, bevel=0)
        if b.lod == 0:
            for i in range(int(L / 4.4)):
                u = 4.4 * i + 1.2 + r.uniform(-.3, .3); g.box(u, u + 1.8, z0 + .7, z0 + .74, 3.3, 4.2, OAK, F=F, bevel=0); g.box(u + .2, u + .24, z0, z0 + .7, 3.4, 4.1, OAK, F=F, bevel=0); g.box(u + 1.56, u + 1.6, z0, z0 + .7, 3.4, 4.1, OAK, F=F, bevel=0)
                if r.random() < .4: q = F.p((u + .9, z0, 3.0)); put(g, kid(b, ('sit', 20 + i % 3), lambda p, i=i: sitter(p, r, ('stucco', ('#9c3a34', '#38506e', '#c9c4b6')[i % 3]), ('stucco', '#3a2a1e'))), *q, math.degrees(math.atan2(F.A[2][1], F.A[2][0])) - 90)


def rail(b):
    """Light railing on the edge of the box, in lengths of two modules with a gap between them."""
    if b.lod: return
    g = b.g; z = TOP + .02; h = .66; m = ('paint_smooth', '#dcdedd')
    for p0, p1, md in (((X1, N_), (X0, N_), MX), ((X0, S_), (X1, S_), MX), ((E_, Y0), (E_, Y1), MY), ((W_, Y1), (W_, Y0), MY)):
        F = Frame.wall(p0, p1); L = float(np.hypot(*(arr(p1) - p0))); n = round(L / (2 * md)); s = L / n
        for i in range(n):
            u0, u1 = s * i + .06, s * (i + 1) - .06; f = lambda u, v: F.p((u, v, -.14)); g.tube([f(u0, z + h), f(u1, z + h)], .021, m, square=True, caps=True)
            for u in (u0 + .02, (u0 + u1) / 2, u1 - .02): g.tube([f(u, z), f(u, z + h - .02)], .018, m, square=True, caps=False)
        for u, s_ in ((0.08, 1), (L - .08, -1)):   # short returns into the notch
            q = lambda a, v: F.p((u, v, -.14 - a)); D = 2.3 if md == MX else 1.6; g.tube([q(0, z + h), q(D, z + h)], .021, m, square=True); g.tube([q(D, z), q(D, z + h)], .018, m, square=True, caps=False); g.tube([q(D / 2, z), q(D / 2, z + h - .02)], .018, m, square=True, caps=False)


# ------------------------------------------------------------------ metal roof edge and roof
HX, HY = 34.8, 13.38
SIDES = (((0, 1), (-1, 0), HX, HY, 6 * 10, X), ((0, -1), (1, 0), HX, HY, 6 * 10, X), ((1, 0), (0, 1), HY, HX, 7 * 3, Y), ((-1, 0), (0, -1), HY, HX, 7 * 3, Y))      # outward, right, half length, distance, panels between the outer columns
C0 = (XC + .005, YC); IS = .34      # IS: width of the shallow skirt below the slope


def crown(b):
    g = b.g
    for n, r, H, D, np_, G in SIDES:
        n3, r3 = arr([*n, 0]), arr([*r, 0]); pt = lambda u, i, z: arr([*C0, 0]) + n3 * (D - i) + r3 * u + arr([0, 0, z]); Q = lambda i0, z0, i1, z1: [pt(-(H - i0), i0, z0), pt(H - i0, i0, z0), pt(H - i1, i1, z1), pt(-(H - i1), i1, z1)]
        ss = ('paint_smooth', '#3a3733'); g.face([pt(-(H - 2.6), 2.6, 20.2), pt(-(H - .06), .06, 20.36), pt(H - .06, .06, 20.36), pt(H - 2.6, 2.6, 20.2)], ('stucco', '#6f6759'), w=.3, n=(0, 0, -1))
        # membrane roof
        mem = ('roof_membrane', '#dcdcd6')
        if b.lod < 2: g.face(Q(.75, 22.58, 1.5, 22.33), mem); g.face(Q(1.5, 22.33, 1.9, 22.33), mem)
        g.face(Q(1.9 if b.lod < 2 else .75, 22.33 if b.lod < 2 else 22.55, 8.7, 24.87), mem, w=.25)
        s = math.hypot(.72, 1.38); Fs = Frame(pt(0, IS, 20.64), r3, unit(-n3 * .72 + arr([0, 0, 1.38]))); lim = lambda y: H - IS - .72 * y / s
        sc = math.hypot(.13, .58); Fc = Frame(pt(0, IS + .72, 22.0), r3, unit(n3 * .13 + arr([0, 0, .58]))); lc = lambda y: H - IS - .72 + .13 * y / sc - .004
        if b.lod:
            seam = ('standing_seam', '#81888c'); g.face(Q(0, 20.5, IS, 20.64), MET); g.face(Q(IS, 20.64, IS + .72, 22.02), seam if b.lod == 1 else MET, tint=None if b.lod == 1 else .85); g.face([Fc.p((-lc(0), 0, 0)), Fc.p((lc(0), 0, 0)), Fc.p((lc(sc), sc, 0)), Fc.p((-lc(sc), sc, 0))], MET, tint=.8); g.face(Q(0, 20.36, 0, 20.5), MET, tint=.7); continue
        gap = 5 * (MX if H > 20 else MY) / (6 if H > 20 else 7); k = int(lim(0) / gap) + 1; E = [i * gap for i in range(-k, k + 1)]; q0 = -0.0
        # drip edge: short pieces, none quite in line
        for i in range(len(E) - 1):
            a, c = max(E[i], -H), min(E[i + 1], H)
            if c - a < .05: continue
            j = g.rng.uniform(-.018, .018); t = .72 + .3 * g.rng.random(); f = lambda u, p, z: pt(u, p, z + j)
            g.face([f(a + .006, -.0, 20.38), f(c - .006, 0, 20.38), f(c - .006, 0, 20.52), f(a + .006, 0, 20.52)], MET, tint=t, w=.7); h = lambda u: math.copysign(min(abs(u), H - IS), u); g.face([f(a + .006, 0, 20.52), f(c - .006, 0, 20.52), f(h(c), IS, 20.66), f(h(a), IS, 20.66)], MET, tint=t * .95, w=.5)
        # lapped sheets between ribs
        P, N, T, C, I = [], [], [], [], []; m = 9
        def quad(p, nn, tn):
            i = len(P); P.extend(p); N.extend([nn] * 4); T.extend([(a[0], a[1]) for a in p]); C.extend([tn] * 4); I.extend([(i, i + 1, i + 2), (i, i + 2, i + 3)])
        hip = Polygon([(-lim(0), 0), (lim(0), 0), (lim(s), s), (-lim(s), s)])
        for i in range(len(E) - 1):
            a, c = E[i], E[i + 1]; plain = max(abs(a), abs(c)) > lim(s) - .02; rows = 1 if plain else m; tb = .84 + .16 * g.rng.random()
            if plain:      # smooth pieces at the hips, cut to the line
                for q in polys(hip.intersection(Polygon(rect(a, 0, c, s)))): g.face(np.c_[q[0], np.full(len(q[0]), .01)], MET, F=Fs, tint=tb, w=.3)
                continue
            for y in range(rows):
                y0, y1 = s * y / rows, s * (y + 1) / rows; a0, c0, a1, c1 = max(a, -lim(y0)), min(c, lim(y0)), max(a, -lim(y1)), min(c, lim(y1))
                if c0 - a0 < .01: continue
                if c1 < a1:      # the hip line cuts this panel to a triangle
                    y1 = (H - IS - min(abs(a), abs(c))) * s / .72; a1 = c1 = a if abs(a) < abs(c) else c
                e0, e1 = g.rng.uniform(.02, .05, 2) if not plain else (.01, .01); t = clamp(tb * g.rng.uniform(.6, 1.1), 0, 1); quad([(a0, y0, e0), (c0, y0, e1), (c1, y1, .003), (a1, y1, .003)], (0, .02, 1), (t, t, t))
                if not plain: quad([(a0, y0 - .001, 0), (c0, y0 - .001, 0), (c0, y0, e1), (a0, y0, e0)], (0, -1, 0), (t * .5,) * 3)
        g.add(P, N, T, I, MET, C, .2, Fs)
        for u in E:
            if abs(u) < lim(0) - .05:
                y1 = s if abs(u) < lim(s) else (H - IS - abs(u)) * s / .72; g.box(u - .028, u + .028, 0, y1, 0, .085, MET, F=Fs, bevel=.006, skip='d', tint=.7, w=.3)
        for sg in (-1, 1): p, q = Fs.p((sg * (lim(0)), 0, .02)), Fs.p((sg * lim(s), s, .02)); g.tube([p, q], .035, MET, n=6, tint=.8, caps=False)
        # cap pieces, leaning out, with gaps
        for i in range(len(E) - 1):
            a, c = E[i] + .034, E[i + 1] - .034; a0, c0, a1, c1 = max(a, -lc(0)), min(c, lc(0)), max(a, -lc(sc)), min(c, lc(sc))
            if c0 - a0 < .12: continue
            if abs(E[i]) > lc(0) - gap * 1.02 or abs(E[i + 1]) > lc(0) - gap * 1.02: a1, c1 = (-lc(sc) if a0 <= -lc(0) + gap * .7 else a1), (lc(sc) if c0 >= lc(0) - gap * .7 else c1)
            j = g.rng.uniform(-.012, .012, 2); g.plate([(a0, -.02), (c0, -.02), (c1, sc + j[0]), (a1, sc + j[1])], -.07 - .003 * (H > 20), 0, MET, F=Fc, bevel=.012, back=True, tint=.28 + .62 * g.rng.random() ** 1.5, w=.5)
        g.face(Q(IS + .75 + .004 * (H > 20), 21.98, IS + .77 + .004 * (H > 20), 22.36), MET, tint=.5)
    dx, dy = HX - 8.7, HY - 8.7; g.face([(C0[0] - dx, YC - dy, 24.87), (C0[0] + dx, YC - dy, 24.87), (C0[0] + dx, YC + dy, 24.87), (C0[0] - dx, YC + dy, 24.87)], ('roof_membrane', '#dcdcd6'), w=.3)
    if b.lod < 2:
        g.lathe([(.2, 24.8), (.2, 26.15), (.24, 26.2), (.62, 26.62), (.62, 26.75), (.0, 26.8)], ('metal_panel_light', '#b9bdbd'), F=WORLD.at(20.2, -7.7, 0), seg_=14 if b.lod == 0 else 8, bevel=0); g.lathe([(.14, 24.8), (.14, 26.05), (.22, 26.1), (.3, 26.4), (.3, 26.46), (0, 26.5)], ('metal_panel_light', '#b9bdbd'), F=WORLD.at(21.9, -7.6, 0), seg_=12 if b.lod == 0 else 6, bevel=0)
        g.box(-3.5, -2.1, -11.7, -10.5, 24.87, 25.35, ('metal_panel_light', '#c6c8c5'), skip='d')
    if b.lod == 0:
        g.box(3.1, 3.35, YC - dy, YC + dy, 24.86, 24.98, ('roof_membrane', '#a9aaa6'), bevel=.02, skip='d')
        for x, y in ((-16, -5.6), (-20, -13.6), (18.6, -5.7), (-15.6, -13.8), (9, -9)): g.lathe([(.055, 24.8), (.055, 25.25), (.0, 25.25)], 'zinc', F=WORLD.at(x, y, 0), seg_=8, bevel=0)


# ------------------------------------------------------------------ podium
def podium_ring(): return arr([(-41, -26.2), (-32.3, -26.2), (-32.3, -27.7), (27.6, -27.7), (27.6, -26.0), (41, -26.0), (41, 22.9), (27.6, 22.9), (27.6, 28.5), (-32.4, 28.5), (-32.4, 14.9), (-41, 14.9)])
LL = ('sandstone_buff_rockface', (1., 1., .97))      # the podium's Llenroc is even grey-tan, without the orange stones of the older halls


def slab_stain(g, F, u0, u1, k):
    """Face of one fascia stone: weathered grey in the middle, washed pale along the joints and the lower edge, drips."""
    if u1 - u0 < .1: return
    n, m = 13, 5; r = g.rng; x, y = np.r_[0, .05, np.linspace(.1, .9, 9), .95, 1], np.array([0, .13, .4, .85, 1]); U, V = np.meshgrid(u0 + (u1 - u0) * x, FAS0 + .007 + (FAS1 - FAS0 - .014) * y); ed = np.clip(np.minimum(x, 1 - x) * 14 + .1, 0, 1)[None] * np.array([.2, .9, 1, 1, .8])[:, None]
    s = np.clip(k * ed * (.7 + .5 * r.random((1, n)) + .25 * r.random((m, n))), 0, .7)
    if g.mid: k_ = np.ix_([0, 4], [0, 2, 6, 10, 12]); s = s.mean(0, keepdims=True).repeat(5, 0); U, V, s, n, m = U[k_], V[k_], s[k_], 5, 2
    q = np.arange(n * m).reshape(m, n); A, B, C, D = q[:-1, :-1].ravel(), q[:-1, 1:].ravel(), q[1:, 1:].ravel(), q[1:, :-1].ravel(); c = (1 - s)[..., None] * arr([.93, .94, .97]) * (.97 - .06 * r.random())
    g.add(np.c_[U.ravel(), V.ravel(), np.zeros(U.size)], (0, 0, 1), np.c_[U.ravel(), V.ravel()] + g.uvo(LS), np.r_[np.c_[A, B, C], np.c_[A, C, D]], LS, c.reshape(-1, 3), .4, F)


def split(b, m):
    """Split stone (E): the kit's rock-faced courses, and every stone with a broken face of its own that stands proud by its own measure. LOD0 only.
    Not modelled blocks with soft normals: in full sun those were smooth pillows with dark hollows."""
    if b.lod == 0: [quarry.proud(b, w, out=.024, spread=.021, tilt=.012, tint=.10) for w in m.walls]
    return m


def pier(b, x0, y0, x1, y1, z0=None, rough=True):
    """Split stone in courses; every stone has its own face, some stand well proud."""
    m = b.mass(rect(x0, y0, x1, y1), FAS0 + .02, z0, wall=LL)
    split(b, m)
    return m


def shop(b, p0, p1, z0, z1, n=3, base=.70, low=None, kind=5, blind=.008, counter=False, holes=(), open_=False):
    """Podium glazing between two piers: n panes over a blue-grey base, every pane and panel in a pale stop, dark blind box along the top. counter: the reading counter behind the glass."""
    g = b.g; F = Frame.wall(p0, p1); L = float(np.hypot(*(arr(p1) - p0))); g.panes += 1; w = L / n; BLUE = ('paint_smooth', '#565b5e')
    if b.lod == 2: g.glass(rect(0, z0 + base, L, z1), 0, (L, z1 - z0 - base), F=F, org=(0, z0 + base), lights=(n, 1), bar=.1, frame=.08, color='#2a2d30'); rect_front(g, F, 0, L, z0 - .3, z0 + base, 0, DARKP); return
    top = z1 - .09; go = [i for i in range(n) if i not in holes]
    drawn = blind > .9 and not open_
    if open_ or drawn: see.clear(b, F, [rect(w * i, z0 + base, w * (i + 1), top) for i in go], -.04)
    if drawn:                                                                    # white curtains with the lamps on behind them
        r = see.room(b); k = max(2, int(L / (.16 if b.lod == 0 or g.mid else 9.)))
        for i in range(k): a = i % 2; r.plate(rect(L * i / k, z0 + base - .1, L * (i + 1) / k, top + .02), -.31 + .05 * a, -.30 + .05 * a, ('paint_smooth', '#d8cdb4' if a else '#c3b79c'), F=F, sides=False, bevel=0, w=.13 if a else .095)
    for i in go if not (open_ or drawn) else []: pane(g, rect(w * i, z0 + base, w * (i + 1), top), -.04, (L, min(2.69, top - z0 - base)), kind=kind, blind=blind, F=F, org=(0, z0 + base), lights=(n, 1), bar=0 if b.lod == 0 else .1, color='#2a2d30', room=g.panes, lit=1.)
    g.box(0, L, top, z1 + .02, -.1, .03, BRONZE, F=F, bevel=0, skip='lrdb')
    for i in go: g.box(w * i, w * (i + 1), z0 + base - .06, z0 + base, -.1, .035, BRONZE, F=F, bevel=0, skip='lrd'); rect_front(g, F, w * i, w * (i + 1), z0 + .15, z0 + base - .06, -.02, BLUE, tint=1 - .12 * g.rng.random()); g.box(w * i, w * (i + 1), top - .16, top, -.14, -.03, ('metal_dark', (.9, 1., 1.05)), F=F, bevel=0, skip='lr')
    g.box(0, L, z0 - .5, z0 + .1, -.1, .07, ('concrete_smooth', '#77756f'), F=F, bevel=.008, skip='lrd', tint=.7, w=.6); g.box(0, L, z0 + .1, z0 + .16, -.1, .04, BRONZE, F=F, bevel=0, skip='lrd')
    if b.lod: return
    for i in range(n + 1):
        if (i in holes) or (i - 1 in holes): continue
        u = clamp(w * i, .035, L - .035); g.box(u - .035, u + .035, z0 + .1, top, -.08, .05, BRONZE, F=F, bevel=.004, skip='dfb')
    for i in go:
        a, c = w * i + (.035 if i else .07), w * (i + 1) - (.035 if i < n - 1 else .07); s = .016
        for y0, y1, q in ((z0 + base, top, -.012), (z0 + .16, z0 + base - .06, -.006)):
            for r in (rect(a, y0, a + s, y1), rect(c - s, y0, c, y1), rect(a + s, y0, c - s, y0 + s), rect(a + s, y1 - s, c - s, y1)): g.plate(r, -.04, q, ALU, F=F, bevel=0)


def podium(b):
    g = b.g; R = podium_ring(); P = Polygon(R); q = polys(P)[0]; V, I = tri2d(q); g.add(np.c_[V, np.full(len(V), ROOF)], (0, 0, 1), V, I, 'roof_gravel', tint=.68, w=.4)
    inner = Polygon([(-39.6, -26.0), (-32.6, -26.0), (-32.6, -26.3), (27.3, -26.3), (27.3, -25.6), (41, -25.6), (41, 21.5), (27.3, 21.5), (27.3, 27.05), (-31.2, 27.05), (-31.2, 14.4), (-39.6, 14.4)])
    for r in polys(P.difference(inner)): V, I = tri2d(r); g.add(np.c_[V, np.full(len(V), FAS0 + .03)], (0, 0, -1), V, I, ('stucco', '#d8d4ca'), w=.2)
    # stone fascia in lengths, metal gravel stop on top
    runs = [[(-32.4, 23.2), (-32.4, 28.5)][::-1], [(27.6, 28.5), (-32.4, 28.5)], [(27.6, 22.9), (27.6, 28.5)], [(41, 22.9), (27.6, 22.9)], [(-41, 14.35), (-41, -26.2)], [(-41, -26.2), (-32.3, -26.2)], [(-32.3, -26.2), (-32.3, -27.7)], [(-32.3, -27.7), (27.6, -27.7)], [(27.6, -27.7), (27.6, -26.0)], [(27.6, -26.0), (41, -26.0)]]
    for p0, p1 in runs:
        F = Frame.wall(p0, p1); L = float(np.hypot(*(arr(p1) - p0))); n = max(1, round(L / 1.1007)) if b.lod == 0 else 1
        letters_ = b.lod == 0 and p0 == (-41, 14.35); d = arr(p1) - p0; before = [arr(q[1]) - q[0] for q in runs if q[1] == p0]; s0 = .181 if before and before[0][0] * d[1] - before[0][1] * d[0] > 0 else 0
        for i in range(n):
            u0, u1 = max(s0, L * i / n), L * (i + 1) / n
            g.box(u0 + 0, u1, FAS0, FAS1, -.18, -.0 if b.lod else -.004, LS, F=F, bevel=.007, skip='' if b.lod == 0 else 'd', tint=(.8 if p0[1] > 20 or p1[1] > 20 else .94) - .06 * g.rng.random(), w=.5)
            if b.lod == 0: slab_stain(g, F, u0 + .004, u1 - .004, .4 if p0[1] > 20 or p1[1] > 20 else .24)
        if b.lod == 0: g.box(s0 * 1.18, L + .012, FAS1, FAS1 + .035, -.2, .015, ('metal_panel_light', '#d6d8d6'), F=F, bevel=0, skip='')
        if letters_: b.letters(F.at(14.35 - 5.75, 3.8, .001), 'JOHN M OLIN LIBRARY', .27, ('paint_smooth', '#4e4a42'), raised=.004, font='serif', track=.2)
    if b.lod == 0: g.box(-40.6, -39.95, 11.2, 11.75, FAS0 - .16, FAS0 + .03, BRONZE, bevel=.006, skip='u')      # the one light box under the west soffit (P 3340)
    # north piers and glass
    lod = b.lod; e = .3
    for i, x in enumerate(X[:10]): pier(b, x - e, 27.1, x + e, 28.32)
    for i in range(9):
        if i == 2 and lod < 2: north_door(b, (X[i + 1] - e, 27.08), (X[i] + e, 27.08)); continue
        shop(b, (X[i + 1] - e, 27.08), (X[i] + e, 27.08), 0., FAS0, blind=.97 if i > 6 else .008, open_=i < 7)
    if lod == 0:
        q = Frame((X[3], 28.36, .54), (-1, 0, 0), (0, 0, 1)); g.lathe([(.135, -.05), (.135, .012), (.125, .02), (.108, .02), (.104, .004), (0, .004)], ('metal_dark', '#3a3d40'), q, seg_=24, bevel=0)      # the round vent, bars across it
        for k in range(-3, 4): h = math.sqrt(.104 ** 2 - (k * .028) ** 2); g.box(k * .028 - .005, k * .028 + .005, -h, h, .004, .014, ('metal_dark', '#55585b'), F=q, bevel=0, skip='d'); g.box(-h, h, k * .028 - .005, k * .028 + .005, .004, .012, ('metal_dark', '#55585b'), F=q, bevel=0, skip='d')
        for i in range(9):      # strip of dark gravel at the foot of the glass
            x0, x1 = X[i] + e, X[i + 1] - e; h = lambda x, y: min(.12, max(b.ground(x, y), -.25) + .03)
            g.face([(x0, 27.1, h(x0, 27.6)), (x1, 27.1, h(x1, 27.6)), (x1, 28.5, h(x1, 28.4) - .06), (x0, 28.5, h(x0, 28.4) - .06)], 'roof_gravel', tint=.5, w=.5, n=(0, 0, 1))
    shop(b, (-32.05, 27.1), (-32.05, 23.2), 0., FAS0, 2, open_=True)
    b.mass(rect(27.34 - .3, 21.4, 41, 22.6), FAS0 + .02, wall=LL)      # wall of the set-back east part, half in the bank
    shop(b, (29.6, 22.7), (27.7, 22.7), 0., FAS0, 1)
    # south piers and glass
    for i, x in enumerate(X[:10]): pier(b, x - e, -27.5, x + e, -26.28 if i else -25.6)
    for i in range(9): shop(b, (X[i] + e, -26.26), (X[i + 1] - e, -26.26), 0., FAS0, blind=[.97, .008, .008, .5, .008, .97, .008, .008, .97][i])
    b.mass(rect(-40.8, -26.0, -32.41, -24.9), FAS0 + .02, wall=LL); b.mass(rect(27.64, -25.8, 41, -24.7), FAS0 + .02, wall=LL)
    # west piers and glass; the bay behind the first two is the entrance
    wy = [Y[3] + 5 * MY] + Y[::-1]
    ew = .45
    for y in wy: pier(b, -40.8, y - ew, -39.6, y + ew)
    for i in range(1, 4): shop(b, (-39.62, wy[i] - ew), (-39.62, wy[i + 1] + ew), .08, FAS0, blind=.97, open_=i < 3)
    shop(b, (-39.62, wy[4] - ew), (-39.62, -24.9), .08, FAS0, 2)
    entrance(b, wy[1] + ew, wy[0] - ew)
    b.solid(rect(-31.3, -26.2, 40.9, 21.4), -1, ROOF); b.solid(rect(-39.5, -25.8, -31.3, 1.4), -1, ROOF); b.solid(rect(-31.3, 21.4, 27.3, 27), -1, ROOF)
    b.walk(R, ROOF)
    # low stone kerb the west front stands on, faced with bluestone
    if lod < 2:
        g.box(-41.35, -39.3, -26.35, 1.15, -.9, .06, 'bluestone_paver', bevel=.012, skip='d'); b.walk(rect(-41.35, -26.35, -39.6, 1.2), .06)


GOLD = ('paint_smooth', '#a39871')


def entrance(b, y0, y1):
    """West doors (E): four leaves in gold-anodised frames between two sidelights, under the brass light beam; slabs that run down to the asphalt."""
    g = b.g; x = -37.4; F = Frame.wall((x, 14.0), (x, 1.15)); L = 12.85; c = 14.0 - (y0 + y1) / 2; T = 3.05; DK = ('metal_dark', (1.2, 1.1, 1.))
    if b.lod == 2: g.glass(rect(0, 0, L, FAS0), 0, (L, FAS0), F=F, org=(0, 0), lights=(6, 1), bar=.1, frame=.1, color='#8a7a50', lit=1.); return
    g.box(-39.75, -39.35, y0, y1, 2.72, 3.08, GOLD, bevel=.01, skip='d'); glow(see.room(b), Frame((-39.55, (y0 + y1) / 2, 2.725), (0, 1, 0), (1, 0, 0), (0, 0, -1)), rect(-(y1 - y0) / 2, -.18, (y1 - y0) / 2, .18), 0, STRIP)
    g.face([(-40.85, .9, FAS0 + .025), (x - .1, .9, FAS0 + .025), (x - .1, 14.5, FAS0 + .025), (-40.85, 14.5, FAS0 + .025)], ('stucco', '#cfc8b8'), n=(0, 0, -1)); g.box(0, L, T, FAS0 + .05, -.1, .03, DK, F=F, bevel=0, skip='lr')
    P = .99; a, d = c - 2 * P, c + 2 * P; B0 = lambda u0, u1, v0, v1, z0=-.05, z1=.05, m=GOLD, bv=.004: g.box(u0, u1, v0, v1, z0, z1, m, F=F, bevel=bv)
    B0(c - 3.55, c + 3.55, 2.24, 2.36); B0(c - 3.55, c + 3.55, T - .07, T)
    for u in (c - 3.55, a, d, c + 3.55): B0(u - .045, u + .045, 0, T)
    for u0, u1 in ((c - 3.505, a - .045), (d + .045, c + 3.505)):      # sidelights
        for v0, v1 in ((.02, .2), (.98, 1.2)): B0(u0, u1, v0, v1, -.04, .035)
    see.clear(b, F, [rect(c - 3.505, .2, a - .045, .98), rect(c - 3.505, 1.2, a - .045, 2.24), rect(d + .045, .2, c + 3.505, .98), rect(d + .045, 1.2, c + 3.505, 2.24), rect(c - 3.505, 2.36, a - .045, T - .07), rect(a + .045, 2.36, d - .045, T - .07), rect(d + .045, 2.36, c + 3.505, T - .07), rect(.1, .1, (c - 3.6) / 2, 1.), rect(.1, 1.08, (c - 3.6) / 2, T - .1), rect((c - 3.6) / 2 + .1, .1, c - 3.7, 1.), rect((c - 3.6) / 2 + .1, 1.08, c - 3.7, T - .1)])
    for i in range(4):      # leaves, hinged in pairs, pulls towards the meeting stiles
        u0, u1 = a + P * i + .045 * (i == 0) + .004, a + P * (i + 1) - .045 * (i == 3) - .004; s = .105; B0(u0, u0 + s, .02, 2.235, -.03, .03); B0(u1 - s, u1, .02, 2.235, -.03, .03)
        for v0, v1 in ((.02, .26), (.96, 1.19), (2.11, 2.235)): B0(u0 + s, u1 - s, v0, v1, -.03, .03)
        see.clear(b, F, [rect(u0 + s, .26, u1 - s, .96), rect(u0 + s, 1.19, u1 - s, 2.11)])
        if b.lod: continue
        hx = u1 - s / 2 if i < 3 and i % 2 == 0 or i == 1 else u0 + s / 2; hx = u1 - s / 2 if i != 3 else u1 - s / 2
        g.tube([F.p((hx, .9, .03)), F.p((hx, .9, .085)), F.p((hx, 1.24, .085)), F.p((hx, 1.24, .03))], .015, ('metal_dark', (.7, .7, .7)), n=7)
        for v in (.2, 1.1, 2.05): g.box(u0 - .012, u0 + .012, v - .06, v + .06, .028, .042, ('metal_dark', (.8, .8, .8)), F=F, bevel=0, skip='d')
        g.box(u0 + s, u1 - s, .03, .2, .03, .032, ALU, F=F, bevel=0, skip='d', tint=.7); g.box(u0 + .2, u1 - .2, 2.14, 2.2, .03, .075, ('metal_dark', (1, 1, 1)), F=F, bevel=.004)
        if i in (0, 3): g.lathe([(.022, 0), (.022, .008), (0, .01)], ALU, F.at(u1 - s / 2, 1.33, .03), seg_=10, bevel=0)
    if b.lod == 0:
        for u, v, w, h, m in ((a - .35, 1.32, .3, .42, '#d8d6cf'), (d + .7, 1.3, .42, .27, '#eceae2'), (d + .7, 1.42, .3, .02, '#56606a'), (d + .7, 1.36, .34, .02, '#56606a'), (a - .35, 1.4, .26, .2, '#5b7a50'), (d - .42, 1.5, .15, .15, '#e2c81e')): g.plate(rect(u - w / 2, v, u + w / 2, v + h), .006, .0075 + (h < .25) * .0012, ('paint_smooth', m), F=F, bevel=0)
        g.plate(rect(a - 1.2, 1.05, a - .85, 1.13), .034, .038, ('aluminium', '#b8b0a0'), F=F, bevel=0)
    # the bay beside the stair: brown frames, a low light under a middle rail
    for u in (.05, .05 + (c - 3.6) / 2, c - 3.65): B0(u - .05, u + .05, 0, T, -.06, .05, BRONZE)
    for v in (0.02, 1.0, T - .1): B0(0, c - 3.6, v, v + .08, -.06, .045, BRONZE)
    B0(c + 3.6, L, 0, T, -.06, .02, BRONZE)
    # slabs: level under the soffit, then a slope of 1.3 m stones down to the drain
    e = -42.3; Z = -.25;      # the app's ground, 0.3 lower here than the bare survey
    S = ('concrete_precast', (.635, .63, .615)); ys = np.linspace(y0 - .1, y1 + .1, 6); xs = [x, -38.6, -39.8, -41.05, e]; h = lambda q: .03 if q >= -38.6 else .03 + (Z - .03) * (-38.6 - q) / (-38.6 - e)
    for xa, xb in zip(xs[:-1], xs[1:]):
        for ya, yb in zip(ys[:-1], ys[1:]):
            q = .004; g.face([(xb + q, ya + q, h(xb)), (xa - q, ya + q, h(xa)), (xa - q, yb - q, h(xa)), (xb + q, yb - q, h(xb))], S, n=(0, 0, 1), tint=1 - .17 * g.rng.random(), w=.5)
    [g.face([(p, ys[0], h(p) - .015), (q, ys[0], h(q) - .015), (q, ys[-1], h(q) - .015), (p, ys[-1], h(p) - .015)], ('metal_dark', (1.5, 1.5, 1.5)), n=(0, 0, 1)) for p, q in ((e, -38.6), (-38.6, x))]
    g.box(e - .32, e, ys[0] - .9, ys[-1] + .9, Z - .4, Z, ('concrete_precast', (1.25, 1.25, 1.25)), bevel=.008, skip='d'); g.box(e - .2, e - .1, ys[0], ys[-1], Z - .01, Z + .004, ('metal_dark', (1.4, 1.4, 1.4)), bevel=0, skip='d')
    for x0, x1, a, c in ((e - .32, e - 1.9, Z - .01, -.47), (e - 1.9, e - 3.3, -.47, -.545)): g.face([(x0, ys[0] - .9, a), (x0, ys[-1] + .9, a), (x1, ys[-1] + .9, c), (x1, ys[0] - .9, c)], ('asphalt_path', (1.42, 1.27, 1.22)), n=(0, 0, 1))      # the newer strip of asphalt along the drain (E), run out over the bare earth to the app's path
    if b.lod == 0:
        for y in np.arange(ys[0], ys[-1], .06): g.box(e - .195, e - .105, y, y + .022, Z + .004, Z + .008, ('aluminium', '#8a8b88'), bevel=0, skip='d')
    for ya, yb in ((1.15, ys[0]), (ys[-1], 9.95)): g.box(-41.9, x, ya, yb, -.9, .045, ('concrete_precast', (.8, .8, .82)), bevel=.012, skip='d')
    g.box(-41.35, x, 9.95, 14.05, -.9, .03, ('concrete_precast', (.78, .78, .8)), bevel=.01, skip='d')
    k = (.03 - Z) / (-38.6 - e); b.walk(rect(-38.6, ys[0], x, ys[-1]), .03); b.walk(rect(e, ys[0], -38.6, ys[-1]), [k, 0, .03 + 38.6 * k]); b.walk(rect(-41.35, 9.95, x, 14.05), .03); b.solid(rect(x - .05, 1.15, x + .3, 14.0), -1, FAS0)
    for y in (y0 - .45, y1 + .45): planter(b, -41.75, y + .0, h(-41.75) + .0)
    lobby(b, x)


def planter(b, x, y, z):
    """Cast stone bowl, 1.5 m across, full of summer flowers."""
    g = b.g; F = WORLD.at(x, y, z); m = ('concrete_precast', (.98, .95, .86)); R = [(.3, 0), (.36, .03), (.55, .16), (.67, .32), (.71, .42), (.71, .46), (.745, .47), (.765, .51), (.745, .55), (.69, .555), (.66, .5), (0, .49)]
    g.lathe(R, m, F, seg_=36 if b.lod == 0 else 10, bevel=0, smooth=40); b.solid(circle(x, y, .72, 8), z, z + .6)
    if b.lod: g.lathe([(.6, .5), (.4, .72), (0, .8)], ('paint_smooth', '#4c5a30'), F, seg_=8, bevel=0); return
    r = g.rng
    for i in range(24): u = r.uniform(0, TAU); q = .7 * math.sqrt((i + .5) / 24) * .75; g.tube([F.p((math.cos(u) * q, math.sin(u) * q, .715)), F.p((math.cos(u) * q * 1.0 + .001, math.sin(u) * q, .728))], .012, ('stucco', '#d9d0b4'), n=5) if 0 else None
    for i in range(460):
        u = r.uniform(0, TAU); q = .7 * math.sqrt(r.random()); h = .53 + .2 * (1 - (q / .75) ** 2) + r.uniform(-.03, .1); p = arr([math.cos(u) * q, math.sin(u) * q, h]); a = r.uniform(0, TAU); d = arr([math.cos(a), math.sin(a), r.uniform(-.2, .5)]) * r.uniform(.05, .13); w = np.cross(d, (0, 0, 1)) * .5
        g.face([p - d, p + w, p + d, p - w], ('paint_smooth', ['#3f5a28', '#55702f', '#2f4a26'][r.integers(3)]), F=F, tint=r.uniform(.5, .9), n=(0, 0, 1))
    for i in range(110):
        u = r.uniform(0, TAU); q = .68 * math.sqrt(r.random()); h = .62 + .18 * (1 - (q / .75) ** 2) + r.uniform(0, .07); side = int(((u + .6) % TAU) / TAU * 4); g.lathe([(.0, 0), (.032, .008), (.03, .02), (0, .026)], ('paint_smooth', ['#d9662a', '#b83226', '#7a52a0', '#e3bd22'][side if r.random() < .7 else r.integers(4)]), F.at(math.cos(u) * q, math.sin(u) * q, h), seg_=6, bevel=0, tint=.8)


# ------------------------------------------------------------------ indoors
OAK, CLOTH = ('paint_smooth', '#a8763f'), ('stucco', '#5a5b5e')
N_F = lambda y: Frame((0, y, 0), (-1, 0, 0), (0, 0, 1))      # a surface that looks north: u = -x, v = z
W_F = lambda x: Frame((x, 0, 0), (0, -1, 0), (0, 0, 1))      # one that looks west: u = -y
BOOKS = ['#6d2f2a', '#2f4760', '#c3b48e', '#3c5140', '#8a5a2c', '#c9c6ba', '#2b2c30', '#7d3f52']


def kid(b, key, fn):
    """A piece of furniture, drawn once."""
    k = ('kid', key)
    if k not in b.kept: p = b.part(); p.base = 0; fn(p); b.kept[k] = p
    return b.kept[k]


def put(g, p, x, y, z, turn=0): g.merge(p, Frame((x, y, z)).turn(turn))


def shelf(b, F, u0, u1, z0, z1, rows, i=0):
    """Bookcase seen from the front: a washed back, boards, and books that stand in front of it. In the evening they are shapes against the light."""
    g = see.room(b); r = g.rng; glow(g, F, rect(u0, z0, u1, z1), 0, WARM, i); h = (z1 - z0) / rows
    if b.lod and not g.mid: rect_front(g, F, u0, u1, z0, z1, .02, ('paint_smooth', '#6d5138')); return
    for k in range(rows + 1): g.box(u0, u1, z0 + h * k - .015, z0 + h * k + .015, 0, .27, OAK, F=F, bevel=0, skip='lr', tint=.8)
    for u in np.linspace(u0, u1, max(2, round((u1 - u0) / 1.0) + 1)): g.box(u - .02, u + .02, z0, z1, 0, .28, OAK, F=F, bevel=0, skip='ud', tint=.8)
    if b.lod and not g.mid: return
    for k in range(rows):
        u = u0 + .04
        while u < u1 - .15:
            w = r.uniform(.05, .32) * (2 if g.mid else 1)
            if r.random() < .94: rect_front(g, F, u, min(u + w, u1 - .03), z0 + h * k + .015, z0 + h * k + h * r.uniform(.62, .9), .22, ('paint_smooth', BOOKS[r.integers(8)]), tint=r.uniform(.45, .9))
            u += w + .006


def sitter(p, r, top, hair):
    """Somebody who reads: enough of a shape at five metres and more."""
    p.lathe([(.16, .42), (.19, .5), (.17, .7), (.2, .92), (.13, 1.0), (.055, 1.03), (.05, 1.1)], top, seg_=8, bevel=0, smooth=60); p.ball((0, .02, 1.2), .105, ('paint_smooth', '#a87a5e'), n=8, squash=1.2); p.ball((0, -.02, 1.24), .115, hair, n=8, squash=1.05)
    for s in (-1, 1): p.tube([(s * .19, 0, .92), (s * .25, .12, .74), (s * .12, .36, .77)], .045, top, n=5); p.tube([(s * .09, .02, .47), (s * .1, .42, .47), (s * .1, .44, .05)], .065, ('paint_smooth', '#2c3440'), n=5)


def chair(p, col):
    p.box(-.22, .22, -.2, .22, .43, .48, col, bevel=.01); p.box(-.21, .21, -.24, -.2, .48, .88, col, bevel=.01)
    for x in (-.19, .19):
        for y in (-.2, .19): p.box(x - .015, x + .015, y - .015, y + .015, 0, .43, OAK, bevel=0, skip='ud')


def hall(b):
    """The north reading room behind the first seven bays: 46 m wide, 17 m deep, one space."""
    g = see.room(b); lod = b.lod
    if lod == 2: return
    x0, x1, y0, y1, H = -31.75, X[7] - .3, 9.6, 26.95, 3.44; r = np.random.default_rng(12)
    g.face([(x0, y0, .012), (x1, y0, .012), (x1, y1, .012), (x0, y1, .012)], CLOTH, n=(0, 0, 1)); g.face([(x0, y0, H), (x1, y0, H), (x1, y1, H), (x0, y1, H)], ('stucco', '#c9c6bc'), n=(0, 0, -1))
    g.box(x0, x1, 26.9, 26.98, .1, .72, ('stucco', '#a9a294'), bevel=0, skip='lr'); g.face([(x1, y0, 0), (x1, y1, 0), (x1, y1, H), (x1, y0, H)], ('stucco', '#b9ab90'), n=(-1, 0, 0)); g.face([(x0, y0, 0), (x0, 23.1, 0), (x0, 23.1, H), (x0, y0, H)], ('stucco', '#b9ab90'), n=(1, 0, 0))
    F = N_F(y0); n = 21; w = (x1 - x0) / n      # back wall: shelves, then washed panels between oak posts, oak frieze over all
    for i in range(n):
        u0 = -x1 + w * i
        if i % 7 in (0, 1, 2): shelf(b, F, u0 + .03, u0 + w - .03, .1, 2.2, 6, i)
        else: glow(g, F, rect(u0 + .05, .9, u0 + w - .05, 2.4), 0, WARM, i * 5 % 3); rect_front(g, F, u0, u0 + w, 0, .9, .01, OAK)
        g.box(u0 - .05, u0 + .05, 0, 2.5, 0, .05, OAK, F=F, bevel=0, skip='ud')
    glow(g, F, rect(-x1, 2.4, -x0, H), .0, WARM, 1)
    for x in np.arange(x0 + 1, x1, .9): rect_front(g, F, -x - .05, -x + .05, 2.5, H, .015, OAK, tint=.8)
    for y in (21.1, 14.6):      # white columns on the grid of the building
        for x in X[1:7]:
            g.box(x - .37, x + .37, y - .3, y + .37, 0, .12, ('metal_dark', (1, 1, 1)), bevel=0, skip='d')
            for G, q in ((N_F(y + .36), -x), (W_F(x - .36), -y), (Frame((x + .36, 0, 0), (0, 1, 0), (0, 0, 1)), y)): glow(g, G, rect(q - .36, 0, q + .36, H), 0, SOFT)
    for X_, G, u0, u1 in ((x0, Frame((x0 + .02, 0, 0), (0, 1, 0), (0, 0, 1)), y0, 23.0), (x1, W_F(x1 - .02), -y1, -y0)):      # the two end walls: washed cloth panels over an oak dado
        m = 7
        for i in range(m): a, c = u0 + (u1 - u0) * i / m, u0 + (u1 - u0) * (i + 1) / m; glow(g, G, rect(a + .05, .9, c - .05, H), 0, WARM, i); rect_front(g, G, a, c, 0, .9, .01, OAK, tint=.7); rect_front(g, G, a - .05, a + .05, .9, H, .01, OAK, tint=.8)
    for y in (23.2, 16.1, 11.0): glow(g, N_F(y), rect(-x1, 3.08, -x0, 3.42), 0, SOFT); g.box(x0, x1, y - .3, y - .01, 3.08, 3.42, ('stucco', '#c4c1b7'), bevel=0, skip='lr')      # beams
    lat = (-19.4, 1.5)      # lattice of oak boards in the middle, strip lights everywhere else
    for y in np.arange(12.4, 20.2, 1.3 if lod == 0 else 2.6): glow(g, N_F(y), rect(-lat[1], 3.02, -lat[0], 3.4), 0, WARM, int(y) % 3); g.box(lat[0], lat[1], y - .05, y - .01, 3.02, 3.4, OAK, bevel=0, skip='lr')
    for k, y in enumerate((25.6, 24.0, 22.3, 19.2, 17.0, 14.0, 11.6)):
        for x in np.arange(x0 + 1.2 + .9 * (k % 2), x1 - 2.6, 3.3):
            z = 2.86 + .05 * (k % 3)
            if lat[0] - 2.4 < x < lat[1] and 12 < y < 20.4: 
                if (k + int(x)) % 2: continue
                x += .8; ln = .9
            else: ln = 2.5
            glow(g, N_F(y + .04), rect(-x - ln, z, -x, z + .055), 0, STRIP); g.box(x, x + ln, y - .04, y + .035, z + .004, z + .075, ('paint_smooth', '#e8e8e4'), bevel=0)
            if lod == 0: [g.box(x + q * ln - .004, x + q * ln + .004, y - .004, y + .004, z + .07, H, ALU, bevel=0, skip='ud') for q in (.15, .85)]
    if lod == 0:      # pipes and a duct under the ceiling
        for y, q in ((25.0, .035), (22.9, .16), (20.6, .04), (11.0, .15)): g.tube([(x0 + .2, y, 3.28 - q * .3), (x1 - .2, y, 3.28 - q * .3)], q, ('paint_smooth', '#8f8f8b'), n=10, caps=False)
    # the reading counter along the glass (G 2021), tables, low shelves, lounge chairs
    for i in (0, 1, 3, 4, 5):
        a, c = X[i] + .45, X[i + 1] - .45; g.box(a, c, 26.42, 26.86, .98, 1.02, ('paint_smooth', '#cdb887'), bevel=.004 if lod == 0 else 0)
        for x in np.linspace(a + .05, c - .05, 4): g.box(x - .035, x + .035, 26.78, 26.85, .02, .98, ('paint_smooth', '#cdb887'), bevel=0, skip='ud')
        if lod == 0:
            for _ in range(4): x = r.uniform(a + .2, c - .5); h = r.uniform(.08, .25); g.box(x, x + r.uniform(.07, .33), 26.5, 26.72, 1.02, 1.02 + h, ('paint_smooth', BOOKS[r.integers(8)]), bevel=0, skip='d', tint=.8)
    if lod: return
    BL = ('stucco', '#5f82a3'); OR = ('stucco', '#c05a32'); ch = kid(b, 'chair', lambda p: chair(p, BL)); st = kid(b, 'stool', lambda p: chair(p, ('paint_smooth', '#3a3c40')))
    tops = [('stucco', c) for c in ('#9c3a34', '#38506e', '#c9c4b6', '#3d5a44', '#55565c')]; hair = [('stucco', c) for c in ('#2a1e18', '#5a3d24', '#17161a')]; who = [kid(b, ('sit', i), lambda p, i=i: sitter(p, r, tops[i], hair[i % 3])) for i in range(5)]
    for x in (-17.6, -12.0, -6.4, -.8):      # long oak tables, two rows, with their lamp bars
        for y in (18.6, 13.2):
            g.box(x - 2.1, x + 2.1, y - .65, y + .65, .71, .75, OAK, bevel=.006); [g.box(x + sx - .035, x + sx + .035, y + sy - .035, y + sy + .035, 0, .71, OAK, bevel=0, skip='ud') for sx in (-1.95, 0, 1.95) for sy in (-.5, .5)]
            glow(g, N_F(y + .04), rect(-x - 1.6, 1.24, -x + 1.6, 1.275), 0, STRIP); g.box(x - 1.6, x + 1.6, y - .04, y + .035, 1.244, 1.3, ('paint_smooth', '#dcdcd8'), bevel=0)
            for s in (-1.5, 1.5): g.box(x + s - .02, x + s + .02, y - .02, y + .02, .75, 1.26, ('paint_smooth', '#dcdcd8'), bevel=0, skip='ud')
            for k in range(4):
                for s in (-1, 1):
                    q = x - 1.5 + k + r.uniform(-.08, .08); d = .82 + r.uniform(0, .22); put(g, ch, q, y - s * d, .012, 0 if s > 0 else 180)
                    if r.random() < .3: put(g, who[r.integers(5)], q, y - s * (d + .02), .012, 0 if s > 0 else 180)
                    if r.random() < .5: z_ = y - s * .38; g.box(q - .15, q + .15, z_ - .1, z_ + .1, .75, .75 + r.uniform(.012, .05), ('paint_smooth', BOOKS[r.integers(8)]), bevel=0, skip='d')
    for x in (-28.5, 6.2, 10.4):      # low bookcases at both ends, books towards the quad
        for y in (18.2, 15.2): g.box(x - 1.6, x + 1.6, y - .6, y - .02, 0, 1.12, OAK, bevel=.004, skip='d'); shelf(b, N_F(y), -x - 1.55, -x + 1.55, .1, 1.06, 3, int(x + y))
    for i, x in enumerate(np.arange(x0 + 1.6, x1 - 1, 1.75)):      # window seats
        if i % 4 == 3 or -19.4 < x < -11.9: continue
        if i % 4 == 1: g.lathe([(.2, 0), (.2, .02), (.03, .03), (.03, .68), (.34, .69), (.34, .72), (0, .72)], ('paint_smooth', '#e4e4e0'), WORLD.at(x, 24.7, .012), seg_=16, bevel=0); continue
        a = r.uniform(-30, 30); q = WORLD.at(x, 24.7 + r.uniform(-.3, .3), .012).turn(a + (180 if i % 2 else 0)); g.skin([[(math.cos(u) * w_, math.sin(u) * w_ * .95 + o_, z_) for u in np.linspace(0, TAU, 11)[:-1]] for w_, o_, z_ in ((.3, 0, .04), (.4, 0, .2), (.4, 0, .42), (.3, .03, .44))], OR, F=q, smooth=60, tint=r.uniform(.75, 1.)); g.skin([[(math.cos(u) * w_, -abs(math.sin(u)) * w_ - o_, z_) for u in np.linspace(0, math.pi, 9)] for w_, o_, z_ in ((.38, 0, .36), (.4, .03, .62), (.33, .1, .84))], OR, F=q, closed=False, smooth=60, tint=.9)
        g.skin([[(math.cos(u) * w_, -abs(math.sin(u)) * w_ - o_, z_) for u in np.linspace(math.pi, 0, 9)] for w_, o_, z_ in ((.33, 0, .36), (.35, .0, .62), (.3, .07, .84))], OR, F=q, closed=False, smooth=60, tint=.8)
        if i % 5 == 2: put(g, who[r.integers(5)], *q.o[:2], .0, a + (180 if i % 2 else 0))
    for x in (-24.2, 3.6): 
        for k in range(3): put(g, st, x + k * .8 - .8, 25.85, .012, 0); k == 1 and put(g, who[(k + int(abs(x))) % 5], x, 25.8, .1, 0)


def lobby(b, x):
    """What one sees through the west doors: pale floor, oak ceiling boards with round lights, a curved desk, stone-clad columns; and the shelves behind the two bays south of them."""
    g = see.room(b); x1 = -29.6; lod = b.lod; F = W_F(x1)
    g.face([(x - .02, -5.7, .014), (x1, -5.7, .014), (x1, 14.0, .014), (x - .02, 14.0, .014)], ('stucco', '#7d786e'), n=(0, 0, 1)); g.face([(x - .02, -5.7, 3.0), (x1, -5.7, 3.0), (x1, 14.0, 3.0), (x - .02, 14.0, 3.0)], OAK, n=(0, 0, -1), tint=.8)
    g.face([(-39.55, -13.6, .1), (x, -13.6, .1), (x, 1.2, .1), (-39.55, 1.2, .1)], CLOTH, n=(0, 0, 1)); g.face([(-39.55, -13.6, 3.45), (-36.3, -13.6, 3.45), (-36.3, 1.2, 3.45), (-39.55, 1.2, 3.45)], ('stucco', '#d4d3cd'), n=(0, 0, -1))
    for i in range(8): u = -14.0 + 1.9 * i; glow(g, F, rect(u + .05, .0 if i % 3 else .9, u + 1.85, 2.9), 0, WARM, i); g.box(u - .05, u + .05, 0, 3.0, 0, .06, OAK, F=F, bevel=0, skip='ud'); rect_front(g, F, u, u + 1.9, 2.9, 3.0, .01, OAK, tint=.8)
    G = Frame((0, 14.0, 0), (-1, 0, 0), (0, 0, 1)); g.face([(x, 14.0, 0), (x1, 14.0, 0), (x1, 14.0, 3), (x, 14.0, 3)], ('stucco', '#b9ab90'), n=(0, -1, 0)); g.face([(x + .1, 1.15, 0), (x1, 1.15, 0), (x1, 1.15, 3), (x + .1, 1.15, 3)], ('stucco', '#b9ab90'), n=(0, 1, 0))
    for y in np.arange(1.6, 14, 1.55 if lod == 0 else 3.1): glow(g, W_F(-34.8 + .3 * math.sin(y)), rect(-y - 1.1, 2.72, -y, 2.78), 0, STRIP)
    for y in (2.6, 8.4): rect_front(g, W_F(-33.4), -y - .45, -y + .45, 0, 3, 0, LS, tint=.6); g.box(-33.39, -32.5, y - .45, y + .45, 0, 3, ('limestone_smooth', None)[0], bevel=0, skip='ud')
    g.box(-32.2, -31.4, 3.6, 7.8, .02, 1.0, OAK, bevel=0, skip='d'); g.box(-32.3, -31.3, 3.5, 7.9, 1.0, 1.07, ('stucco', '#dcdad2'), bevel=0); glow(g, W_F(-32.31), rect(-7.9, .94, -3.5, .985), 0, STRIP)
    S = W_F(-36.4)      # south of the doors: shelves close behind the glass
    for k, u in enumerate(np.arange(-1.0, 13.0, 1.75)): shelf(b, S, u, u + 1.7, .15, 3.0, 8, k)
    if lod == 0: q = kid(b, ('sit', 9), lambda p: sitter(p, g.rng, ('stucco', '#38404c'), ('stucco', '#3a2718'))); put(g, q, -30.9, 5.4, .25, 90)


def north_door(b, p0, p1):
    """The door of 2019 and 2021 in the client's pictures: grey steel leaves with small lights, notices, lever handles, a dark panel above."""
    g = b.g; F = Frame.wall(p0, p1); L = float(np.hypot(*(arr(p1) - p0))); shop(b, p0, p1, 0., FAS0, holes=(1,), open_=True); a, d = L / 3, 2 * L / 3; h = 2.18; GR = ('paint_smooth', '#8c8f88'); DK = ('metal_dark', (1.3, 1.05, .95)); ST = ('aluminium', '#b9bcbb')
    for r in (rect(a - .035, .1, a + .06, FAS0 - .09), rect(d - .06, .1, d + .035, FAS0 - .09)): g.plate(r, -.1, .06, BRONZE, F=F, bevel=.004)
    g.plate(rect(a + .06, h + .07, d - .06, FAS0 - .07), -.06, .01, DK, F=F, bevel=.004); g.box(a, d, -.3, .035, -.12, .16, 'concrete_smooth', F=F, bevel=.008)
    fr = Polygon(rect(a + .06, .03, d - .06, h + .07)).difference(Polygon(rect(a + .12, 0, d - .12, h))); g.plate(fr, -.08, .055, GR, F=F, bevel=.004); w = (d - a - .24) / 2
    for s in (0, 1):
        x0 = a + .12 + s * w + .003; x1 = x0 + w - .006; q = rect(x0 + .16, 1.42, x1 - .16, 1.96); g.plate(Polygon(rect(x0, .045, x1, h - .004)).difference(Polygon(q)), -.04, .02, GR, F=F, bevel=.004, tint=.97 - .05 * s); see.clear(b, F, q, .0)
        if b.lod: continue
        f = arr(q); g.plate(Polygon([(x - .02 if i in (0, 3) else x + .02, y - .02 if i < 2 else y + .02) for i, (x, y) in enumerate(f)]).difference(Polygon(q)), .018, .028, GR, F=F, bevel=.003)
        hx = x1 - .08 if s == 0 else x0 + .08; dx = -.12 if s == 0 else .12; g.box(hx - .03, hx + .03, .95, 1.2, .02, .028, ST, F=F, bevel=.002); g.tube([F.p((hx, 1.09, .025)), F.p((hx, 1.09, .075)), F.p((hx + dx, 1.09, .075))], .011, ST, n=7); g.lathe([(.02, 0), (.02, .012), (0, .014)], ST, F.at(hx, 1.25, .02), seg_=12, bevel=0)
        for y in (.25, 1.1, 1.95): e = x0 if s == 0 else x1; g.tube([F.p((e, y - .055, .024)), F.p((e, y + .055, .024))], .01, ST, n=6)
        g.box(x0 + .03, x1 - .03, .07, .27, .02, .0225, ST, F=F, bevel=0, skip='d', tint=.8); g.box(x0 + .1, x1 - .1, h - .13, h - .07, .02, .07, ST, F=F, bevel=.005)
        nx = (x0 + x1) / 2 + (.03 if s else -.04); g.plate(rect(nx - .108, 1.34, nx + .108, 1.62), .03, .0325, ('paint_smooth', '#efeee8'), F=F, bevel=0); g.plate(rect(nx - .07, 1.5, nx + .07, 1.59), .0325, .0335, ('paint_smooth', '#2a3a55' if s else '#8a2420'), F=F, bevel=0)
        for k in range(5): g.plate(rect(nx - .08, 1.365 + k * .023, nx + .08 - .05 * g.rng.random(), 1.373 + k * .023), .0325, .0333, ('paint_smooth', '#55565a'), F=F, bevel=0)
    if b.lod == 0: g.box(L - .75, L - .63, 1.12, 1.27, .0, .05, ('paint_smooth', '#26282a'), F=F, bevel=.005); rect_front(g, F, L - .71, L - .67, 1.22, 1.235, .0505, ('paint_smooth', '#c23a30'))


# ------------------------------------------------------------------ north-west stair, terrace, garden walls
def stair(b):
    g = b.g; LC = ('concrete_precast', None) if 0 else 'concrete_precast'; w0, w1 = 16.5, 20.25; F = lambda x, z: Frame((x, (w0 + w1) / 2, z), (0, 1, 0), (1, 0, 0), (0, 0, 1))
    for y0, y1, top in ((21.9, 22.85, 4.5), (14.05, 14.9, 4.5)):
        m = b.mass(rect(-42.3, y0, -31.7, y1), top, wall=LL)
        split(b, m)
        for sd in 'NS':
            w = m[sd]; w.drips += [(u if sd == 'N' else w.L - u, hw, top, k, ln) for u, hw, k, ln in ((9.6, .55, .97, 5.2), (8.7, .3, .9, 2.6), (7.3, .5, .85, 1.7), (5.9, .5, .8, .9), (4.5, .3, .8, .8), (2.4, .7, .8, 1.1), (10.3, .2, .9, 3.6))]
        m['W'].drips += [(.5, .5, top, .9, 2.8)]
        n = 8 if b.lod == 0 else 1
        for i in range(n): L = 10.7 / n; g.box(-42.35 + L * i + (.004 if i else 0), -42.35 + L * (i + 1) - .004, y0 - .05, y1 + .05, top + g.rng.uniform(0, .004), top + .1 + g.rng.uniform(-.003, .003), 'bluestone_smooth', bevel=.008, tint=1 - .15 * g.rng.random(), w=.6)
    if b.lod == 0: head(b, Frame((-37.1, 22.87, 3.2), (-1, 0, 0), (0, 0, 1)), .7, 1); head(b, Frame((-36.4, 22.87, 2.55), (-1, 0, 0), (0, 0, 1)), .6, 2); head(b, Frame((-34.9, 22.87, 3.55), (-1, 0, 0), (0, 0, 1)), .55, 3)
    # cafe roof below the stair, and the glass under it
    g.box(-39.7, -31.9, 14.9, 21.9, 2.6, 2.95, 'concrete_smooth', bevel=.01, skip=''); V = rect(-39.6, 14.9, -32.5, 21.9); g.face(np.c_[V, np.full(4, 2.962)], 'roof_gravel', w=.4)
    shop(b, (-39.3, 21.9), (-39.3, 14.9), -.1, 2.6, 4, base=.7, kind=6)
    g.box(-32.6, -32.4, 14.9, 23.1, 2.9, ROOF + .02, 'concrete_smooth', bevel=0, skip='d')
    # landing by the walk, on a dark recessed base
    L0 = .70; lip = arr([(-48.85, 15.6), (-48.2, 14.75), (-44.3, 14.75), (-44.3, 21.75), (-48.3, 21.75), (-48.85, 21.1)]); e_ = [(lip[(i + 5) % 6], lip[i]) for i in range(6)]
    g.prism(ccw(lip), L0 - .22, L0 - .02, ('concrete_smooth', (.72, .76, .82)), bottom=True, tint=.8, bevel=.012); g.prism(ccw(lip + (arr([-46.5, 18.2]) - lip) * .3), -1.6, L0 - .2, ('concrete_smooth', '#8a867e'), top=False, tint=.6); b.walk(lip, L0); b.solid(lip, -2, L0)
    g.box(-48.1, -44.3, 15.0, 21.3, L0 - .03, L0, 'concrete_smooth', bevel=.01, skip='d')
    if b.lod == 0:
        r_ = g.rng
        for p, q in e_:      # lime runs and gravel on the lip
            F_ = Frame.wall(p, q) if area(lip) > 0 else Frame.wall(q, p); L_ = float(np.hypot(*(arr(q) - p)))
            for _ in range(int(L_ * 3)): u = r_.uniform(.05, L_ - .2); w_ = r_.uniform(.02, .12); rect_front(g, F_, u, u + w_, L0 - .2, L0 - .04, .0022 + .001 * r_.random(), ('stucco', '#b9bdc0'), tint=r_.uniform(.45, .95))
        for k in range(16):      # bare creeper on the lip
            i = r_.integers(4); p, q = [(lip[0], lip[1]), (lip[5], lip[0]), (lip[1], lip[2]), (lip[4], lip[5])][i]; F_ = Frame.wall(p, q); L_ = float(np.hypot(*(arr(q) - p))); u = r_.uniform(.1, L_ - .1); P_ = [F_.p((u, L0 - .02, .01))]; v = L0 - .02
            for _ in range(7): u += r_.normal(0, .12); v -= r_.uniform(.0, .06); P_.append(F_.p((clamp(u, .02, L_ - .02), v, .012 + .02 * r_.random())))
            g.tube(P_, .005, ('paint_smooth', '#4a3b30'), n=4, caps=False)
        for x, y in r_.uniform((-48.7, 14.9), (-44.4, 21.6), (900, 2)):
            if (x < -48.15 or y > 21.35) and shapely.contains_xy(Polygon(lip), x, y): g.ball((x, y, L0 - .01), r_.uniform(.018, .034), 'roof_gravel', n=5, squash=.7, tint=r_.uniform(.45, 1.))
    # two open flights with a landing between: treads on two beams
    r = (ROOF + .03 - L0) / 20; t = .305; zm = L0 + 13 * r; xa = -45.0; xb = xa + 12 * t; xc = xb + 4.4; xd = xc + 6 * t
    if b.lod < 2:
        for x0, z0, n in ((xa, L0, 12), (xc, zm, 6)):
            for i in range(n if b.lod == 0 else 0):      # each tread is three stones, a dark gap under it
                c = [w0, *(w0 + (w1 - w0) * (np.array([.36, .68]) + g.rng.uniform(-.06, .06, 2))), w1]
                for y0, y1 in zip(c[:-1], c[1:]): g.box(x0 + t * i - .03, x0 + t * (i + 1) + .02, y0 + .003, y1 - .003, z0 + r * (i + 1) - .125, z0 + r * (i + 1) + g.rng.uniform(-.002, .002), 'granite_grey', bevel=.01, tint=.62 - .16 * g.rng.random(), w=.5)
                g.box(x0 + t * i + .16, x0 + t * i + .2, w0 + .1, w1 - .1, z0 + r * i - .02, z0 + r * (i + 1) - .12, ('metal_dark', (.8, .8, .8)), bevel=0, skip='udlr'[:2])
            if b.lod == 1: g.face([(x0, w0, z0 + r), (x0 + t * n, w0, z0 + r * (n + 1)), (x0 + t * n, w1, z0 + r * (n + 1)), (x0, w1, z0 + r)], LC)
            for y in (w0 + .16, w1 - .16): Fk = Frame((x0, y, z0), (1, 0, 0), (0, 0, 1)); g.plate([(-.0, -.02), (.25, -.02), (t * n + .3, r * n - .1), (t * n + .3, r * (n + 1) - .1), (t * n, r * (n + 1) - .1), (0, r - .1)], -.14, .14, LC, F=Fk, back=True, bevel=.008)
        g.box(xb - .02, xc + .02, w0, w1, zm - .24, zm, LC, bevel=.012); b.walk(rect(xb, w0, xc, w1), zm)
        g.box(xd - .02, -31.5, w0, w1, ROOF - .2, ROOF + .05, LC, bevel=.01, skip='')
        k = r / t
        for x0, z0, n in ((xa, L0, 12), (xc, zm, 6)): b.walk(rect(x0, w0, x0 + t * n, w1), [k, 0, z0 + r - k * x0])
        iron = ('paint_smooth', '#8b9391')
        for y in (w0 + .08, w1 - .08): P = [(xa, y, L0), (xb, y, zm), (xc, y, zm), (xd, y, ROOF + .04), (xd + 1.2, y, ROOF + .04)]; posts(b, P, .98, .28, iron)
        for P in ([(-45.02, 21.45, L0), (-48.14, 21.3, L0), (-48.14, 15.1, L0)], [(-45.02, 20.17, L0), (-45.02, 21.45, L0)], [(-45.0, 14.95, L0), (-45.0, w0 + .08, L0)]): posts(b, P, .98, .28, iron)
        # steps from the landing down towards the doors
        n = 6; b.steps(Frame((-46.8, 14.95, L0), (1, 0, 0), (0, 1, 0)), 3.6, n, rise=.17, run=.36, mat=LC)
        for x in (-48.5, -45.1): posts(b, [(x, 14.9, L0), (x, 14.9 - n * .36, L0 - n * .17)], .98, .28, iron)


def head(b, F, h, seed):
    """A carved head on its block, saved from Boardman Hall."""
    g = b.g; m = ('sandstone_buff_smooth', '#cfccc6'); r = np.random.default_rng(seed); k = h / .7; q = F * Frame((0, 0, 0)); w = .45
    g.plate(rect(-.24 * k, -.36 * k, .24 * k, .36 * k), -.05, .035, m, F=q, bevel=.02, w=w)
    t = np.linspace(-math.pi / 2, math.pi / 2, 9); g.skin([[(math.cos(a) * .125 * k * math.cos(u) * (1 - .12 * math.sin(a)), .06 * k + .175 * k * math.sin(a), .03 + .14 * k * math.cos(a) * max(0, math.sin(u))) for u in np.linspace(0, math.pi, 11)] for a in t], m, F=q, closed=False, smooth=70, w=w)
    g.tube([(0, .1 * k, .165 * k), (0, .045 * k, .195 * k), (0, .03 * k, .17 * k)], .02 * k, m, F=q, n=6, w=w); [g.ball((sg * .05 * k, .1 * k, .145 * k), .02 * k, m, F=q, n=6, w=.95) for sg in (-1, 1)]; g.tube([(-.045 * k, -.02 * k, .145 * k), (.045 * k, -.02 * k, .145 * k)], .013 * k, m, F=q, n=6, w=w)
    g.plate(rect(-.07 * k, -.34 * k, .07 * k, -.08 * k), .0, .1 * k, m, F=q, bevel=.03, w=w)
    for sg in (-1, 1):
        for i in range(4): x = sg * (.1 + .028 * i) * k; j = r.uniform(-.012, .012, 4); g.tube([(x * .45, (.235 - .02 * i) * k, .1 * k), (x, .14 * k, .1 * k), (x * 1.12 + j[0], -.02 * k, .085 * k), (x * 1.05 + j[1], (-.17 - .04 * i) * k, .075 * k + j[2]), (x * .95 + j[3], (-.3 - .015 * i) * k, .05)], (.026 - .002 * i) * k, m, F=q, n=6, w=w)


def posts(b, P, h, step, mat, rust=True):
    """Railing of flat steel uprights under a flat rail, no bottom rail; rust at the feet."""
    if b.lod == 2: return
    g = b.g; P = arr(P); g.tube(P + [0, 0, h], .024, mat, square=True)
    for a, c in seg(P, False):
        L = np.linalg.norm((c - a)[:2]); n = max(1, round(L / (step if b.lod == 0 else 1.1))); hw = .03 if rust else .011; d = unit(arr([*(c - a)[:2], 0]))
        for i in range(n + (b.lod == 0)):
            p = a + (c - a) * i / n; F = Frame(p, d, (-d[1], d[0], 0)); g.box(-hw, hw, -.008, .008, -.02, h - .01, mat, F=F, bevel=.002, skip='ud', tint=1 - .12 * g.rng.random())
            if b.lod == 0: g.box(-.032, .032, -.01, .01, -.01, .05 + .05 * g.rng.random(), ('stucco', '#5a4436'), F=F, bevel=0, skip='ud', tint=.8) if rust and g.rng.random() < .5 else None


def terrace(b):
    g = b.g; z = 4.77; pv = 'precast_paver'; sd = 'concrete_precast'
    g.box(-13.6, 9.7, 14.1, 24.1, ROOF, z, sd, bevel=.015, skip='du' if b.lod == 0 else 'd');
    if b.lod == 0: g.box(-13.62, 9.72, 14.08, 24.12, z - .06, z + .02, pv, bevel=.012, skip='d')
    b.walk(rect(-13.6, 14.1, 9.7, 24.1), z)
    if b.lod == 2: return
    g.box(-31.5, -18.7, 17.4, 20.6, ROOF, ROOF + .06, pv, bevel=.01, skip='d'); g.box(-17.3, -13.6, 17.4, 20.6, ROOF, z - .01, pv, bevel=.01, skip='d'); b.steps(Frame((-17.3, 19.0, z - .01), (0, -1, 0), (1, 0, 0)), 3.2, 4, rise=.165, run=.35, mat=sd)
    g.plate(arr([(9.7, ROOF + .005), (21, ROOF + .005), (21, ROOF + .06), (9.7, z)]), -1.6, 1.6, pv, F=Frame((0, 19.0, 0), (1, 0, 0), (0, 0, 1)), back=True, bevel=0); b.walk(rect(9.7, 17.4, 21, 20.6), [-(z - ROOF - .06) / 11.3, 0, z + (z - ROOF - .06) / 11.3 * 9.7])
    g.box(21, 41, 17.4, 20.6, ROOF, ROOF + .06, pv, bevel=.01, skip='d'); g.box(36.6, 40.2, -25, 17.4, ROOF, ROOF + .055, pv, bevel=.01, skip='d'); g.box(-21, -19, 2.4, 17.4, ROOF, ROOF + .05, pv, bevel=.01, skip='d')
    for y in (15.9, 21.7):      # six long pale benches (A 2023)
        for x in (-8.7, -2.1, 4.5): g.box(x - 2.1, x + 2.1, y - .4, y + .4, z + .3, z + .46, ('stucco', '#cbc8be'), bevel=.015 if b.lod == 0 else 0); g.box(x - 1.95, x + 1.95, y - .28, y + .28, z, z + .3, BRONZE, bevel=0, skip='ud'); b.solid(rect(x - 2.1, y - .4, x + 2.1, y + .4), z, z + .46)
    zinc = ('paint_smooth', '#b9bdbb'); zz_ = z + .02; wz = ROOF + .06      # galvanised rails with uprights, round the terrace and down along the walk
    for P in ([(-13.5, 20.7, zz_), (-13.5, 24.0, zz_), (9.6, 24.0, zz_), (9.6, 20.7, zz_)], [(-13.5, 17.3, zz_), (-13.5, 14.2, zz_), (9.6, 14.2, zz_), (9.6, 17.3, zz_)], [(-13.5, 20.7, zz_), (-15.7, 20.7, zz_), (-17.2, 20.7, wz), (-31.2, 20.7, wz)], [(-13.5, 17.3, zz_), (-15.7, 17.3, zz_), (-17.2, 17.3, wz), (-31.2, 17.3, wz)]): posts(b, P, 1.05, .15, zinc, False)
    if b.lod == 0:
        for x, y in ((-26, 24.6), (-10, 26), (6, 26), (22, 25.4), (-24, 9), (-6, 9), (12, 9), (30, 12), (-37, -8), (-37, 6)):      # domed roof drains
            g.lathe([(.13, 0), (.13, .04), (.1, .1), (.0, .13)], ('paint_smooth', '#cfc5a4'), WORLD.at(x, y, ROOF), seg_=12, bevel=0)
    for y, s in ((21.88, -1), (14.92, 1)):      # flood lights on the inner sides of the two walls
        if b.lod == 0:
            for x in (-35.2, -37.6): g.box(x - .03, x + .03, *sorted((y, y + s * .24)), 4.27, 4.33, ALU, bevel=.004); g.skin([[(x + p * k_, y + s * (.24 + q * k_), zq) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for k_, zq in ((.13, 4.02), (.075, 4.3), (.0, 4.3))], ('aluminium', '#a9aaa8'), smooth=20)
    for x, y in ((-18.7, 23.2), (14.3, 23.1), (33.7, 9.0)): g.box(x - .85, x + .85, y - .85, y + .85, ROOF, ROOF + .32, ('metal_panel_light', '#e3e4e1'), bevel=.02, skip='d')
    if b.lod: return
    def lamp_(p):
        m = ('paint_smooth', '#7d8583'); p.tube([(0, 0, 0), (0, 0, 3.32)], .05, m, n=8); p.lathe([(.11, 0), (.11, .02), (.06, .05)], m, seg_=12, bevel=0); p.tube([(-.62, 0, 3.2), (-.5, 0, 3.27), (0, 0, 3.27)], .024, m, n=7)
        for s in (-1,): p.lathe([(.0, .02), (.24, .02), (.3, -.0), (.325, -.02), (.3, .06), (.14, .17), (.085, .2), (.075, .4), (.0, .41)], ('paint_smooth', '#c9ccc4'), F=WORLD.at(s * .62, 0, 2.84), seg_=14, bevel=0)
    q = b.cached('lamp', lamp_)
    for x, y, zz in ((13.6, 22.2, ROOF), (14.7, 14.5, ROOF), (-18.85, 21.3, ROOF), (-18.8, 15.6, ROOF)): b.place(q, x, y, zz); [b.lamp(x + s * .62, y, zz + 2.98, .35) for s in (-1,)]


def garden(b):
    """Llenroc walls that hold the lawns back from the sunken strips north and south, stepping up with the ground."""
    if b.lod == 2: return
    g = b.g; top = -.45
    for r in (rect(-48.4, -35.8, -47.85, -15.0), rect(-47.85, -35.8, -43.5, -35.25)):
        b.mass(r, top - .1, wall=LL); x0, y0, x1, y1 = bbox(r); long = y1 - y0 > x1 - x0; L = max(y1 - y0, x1 - x0); n = round(L / 1.15) if b.lod == 0 else 1
        for i in range(n): a, c = L * i / n + .003, L * (i + 1) / n - .003; g.box(*((x0 - .04, x1 + .04, y0 + a, y0 + c) if long else (x0 + a + .05 * (i == 0), x0 + c, y0 - .04, y1 + .04)), top - .1, top + g.rng.uniform(-.004, .004), 'bluestone_smooth', bevel=.01, tint=1 - .15 * g.rng.random(), w=.5)
    for x0, x1, y, top in ((11.7, 25.2, 34.2, 1.86), (25.2, 29.4, 34.2, 2.4), (29.4, 32.6, 34.2, 2.8), (-1.2, 14.4, -29.4, 1.05), (12.5, 22, -31.2, 2.2), (22, 34.5, -31.2, 2.75)):
        b.mass(rect(x0, y - .22, x1, y + .22), top - .1, wall=LL); n = round((x1 - x0) / 1.2) if b.lod == 0 else 1; [g.box(x0 + (x1 - x0) * i / n + .003, x0 + (x1 - x0) * (i + 1) / n - .003, y - .26, y + .26, top - .1, top + g.rng.uniform(-.004, .004), 'bluestone_smooth', bevel=.01, tint=1 - .15 * g.rng.random(), w=.5) for i in range(n)]


def age_stone(b):
    """Split stone is never one grey: one stone in seven is dark from its own iron, and black runs hang from the copings of the two stair walls."""
    def go():
        g = b.g; mid = mat_id(LL[0]); N = quarry.Noise(np.random.default_rng(5))
        ls = mat_id(LS)
        for i, (P, Nn, T, C, M, I) in enumerate(g.op):
            if len(M) and M[0] == ls:
                C = C.copy(); C[:, :3] *= (1., .955, .85); w = (P[:, 0] < -31.6) & (P[:, 0] > -42.6) & (P[:, 1] > 13.95) & (P[:, 2] < 4.55)
                if w.any() and len(P) < 400: x = P[:, 0] + .6 * P[:, 1]; f = np.clip(.5 + .8 * N(x, 0 * x, 1.1) + .35 * N(x, P[:, 2] * .3, 3.), 0, 1) + .9 * np.exp(-((P[:, 0] + 41.1) / .55) ** 2) + .35 * (P[:, 1] < 15.0); d = np.clip(f * 1.15 - (4.5 - P[:, 2]) / (1.2 + 3.2 * np.clip(f, 0, 1.2)), 0, .72); C[:, :3] *= np.where(w, (1 - d) * .8, 1.)[:, None]
                g.op[i] = (P, Nn, T, C, M, I); continue
            if not len(M) or M[0] != mid: continue
            C = C.copy(); h = (np.sin(C[:, 0] * 91.7 + C[:, 1] * 317.3 + C[:, 2] * 53.1) * 43758.5) % 1
            if len(np.unique(np.round(C[:, 0], 4))) > 12: C[:, :3] *= np.where(h < .06, .7, 1.)[:, None] * np.where((h > .9)[:, None], (1., .92, .76), 1.)
            w = (P[:, 0] < -31.6) & (P[:, 0] > -42.6) & (P[:, 1] > 13.9) & (P[:, 2] < 4.7)
            if w.any():
                x = P[:, 0] + .6 * P[:, 1]; f = np.clip(.5 + .8 * N(x, 0 * x, 1.1) + .35 * N(x, P[:, 2] * .3, 3.), 0, 1) + .9 * np.exp(-((P[:, 0] + 41.1) / .55) ** 2); f = f + .35 * (P[:, 1] < 15.2); d = np.clip(f * 1.15 - (4.5 - P[:, 2]) / (1.2 + 3.2 * np.clip(f, 0, 1.2)), 0, .72); C[:, :3] *= np.where(w, 1 - d, 1.)[:, None]
            C[:, :3] = np.clip(C[:, :3], 0, 1); g.op[i] = (P, Nn, T, C, M, I)
    b.extras.append(go)


def repairs(b):
    """What age did: a corner patched in fresher stone, rust on the west front."""
    if b.lod: return
    g = b.g; r = g.rng; F = Frame.wall((W_, Y1), (W_, Y0))
    for u, top, h in ((15.4, 9.9, 1.6), (15.75, 9.9, .8), (4.2, 12.75, .5), (18.2, 15.55, .4)):
        for k in range(7): x = u + r.normal(0, .06); w = r.uniform(.008, .03); l = h * r.uniform(.3, 1); rect_front(g, F, x, x + w, top - min(l, .42), top, -.0215 + .0006 * k, ('stucco', '#a8713c'), tint=r.uniform(.6, 1))
    for p, q in (((X0, S_), (X1, S_)), ((X1, N_), (X0, N_))):
        f = Frame.wall(p, q); g.plate(circle(.16, BASE + .02, .15, 14, 0, 90).tolist() + [(.16, BASE + .02)], -.03, -.0225, ('stucco', '#b3aa95'), F=f, bevel=0)


def build(b):
    see.use(b)
    b.style(wall=LL, trim=LS, roof='roof_gravel', frame=ALU, metal=MET, iron=('paint_smooth', '#7d8784'), gutter=MET)
    tower(b); open_storey(b, TOP + .12, 20.24, 'top'); open_storey(b, ROOF + .1, 6.4, 'low'); rail(b); crown(b); podium(b); hall(b); stair(b); terrace(b); garden(b); repairs(b); age_stone(b)
