"""Baker Laboratory of Chemistry, 1923, Arnold W. Brunner and Frederick L. Ackerman. Local bluestone in thin beds, pale carved trim, on the brow above East Avenue.

Counted and measured from photographs (cameras solved, walls made straight, see kit_ext/sciences_photo.py), four flights of aerials and lidar. y north, x east, z above 260.28.
  West front    9 + 5 + 9 bays. Wings: nine two-storey window strips 2.80 apart (steel windows 2 x 3 lights, iron panel with shield between the floors, stone apron),
                nine square windows above the string course, a small Corinthian pilaster between the 1st and 2nd and the 8th and 9th. Rusticated strip 2.4 m from each end.
                Middle: portico in antis, 4 smooth Ionic columns at +-1.55 and +-4.25, niche with brick arch each side, 3 square windows, attic LABORATORY OF CHEMISTRY.
                Base with a slot window under every strip. Parapet stands higher over the middle of each wing, ending in scrolls.
  Steps         15 up from a landing at 0.8, 5 more down to the path. Terrace walls 1.6 high, two copper-clad pedestals with bronze lamps.
  Corners       both ends step back 1.35 m to a pavilion 15.5 m wide. South pavilion had a two-column entrance (now inside the Physical Sciences lobby), north one is taken to match.
  North front   11 bays as on the 1960 view of the south front, which mirrors it; the ground is 2.3 m lower, so the basement shows.
  East          brick range of 1967: 9 full-height slits 5.05 apart, concrete band, entrance canopy. Grey metal storey on top, higher at the north end, two plant boxes.
  Court         cream walls. West range stands on columns, rows of windows 2.85 apart. Lecture hall with a hipped roof and two pilasters on its east face.
Guessed: north pavilion openings, all court doors, the south court wall. The south front is left plain: it is inside the glass lobby."""
from kit import *
from kit_ext import sciences as sc
from kit import profiles as pf
from kit.openings import tone, glazed
from shapely.geometry import MultiPolygon, Polygon

INFO = dict(slug='baker-laboratory', rotation=2.16, name='Baker Laboratory', osm=[14912250], year=1923, old=True, corner='sw', eye='-62,-34,-29,-6,8,62', sun=[250, 34])

XW, YN, YP, XP0, XP1, YR = -29.3, 39.1, 40.75, -27.95, -12.4, 38.25     # west wall, its ends, pavilion fronts, pavilion sides, wall of the north range
CB, XC = 10.95, -29.42                                                  # half width and plane of the middle block
STONE, TRIM = ('llenroc_ashlar', (1.18, 1.04, .84)), ('limestone_smooth', (1.0, .93, .82))
CREAM_, IRON, BRICK = ('brick_painted', (.80, .72, .55)), ('metal_dark', (.75, .85, .95)), ('brick_buff', (1.02, .95, .86))
METAL, DARKROOF = ('enamel_panel', '#9a9ca3'), ('roof_membrane', (.13, .135, .15))
BAYS = [12.05 + 2.8 * k for k in range(9)]                              # distance of the wing windows from the middle axis

CORN = arr([(0, 0), (.04, 0), (.04, .13), (.065, .14), (.065, .30), (.085, .31), (.10, .36), (.10, .39), (.12, .40), (.12, .585), (.29, .60), (.34, .65), (.36, .70), (.96, .72), (.96, .69), (1.0, .69), (1.0, .82), (1.03, .83), *pf.cyma((1.04, .85), (1.19, .98), 6)[1:], (1.2, 1.02), (.55, 1.28), (0, 1.45)])
DENT = dict(step=.172, w=.10, h=.155, d=.13, z=.415, out=.12)
STRING = arr([(0, 0), (.035, 0), (.035, .30), (.06, .32), *pf.curve((.08, .34), (.30, .44), -.3, 4), (.60, .455), (.60, .43), (.63, .43), (.63, .56), (.60, .585), (0, .86)])
BASE = arr([(0, -.42), (.10, -.42), (.12, -.38), (.12, -.10), (.40, -.02), (.46, 0), (.46, .22), (.42, .26), (0, .52)])


class Strip(openings.Opening):
    """Two-storey window: stone apron, steel window, iron panel with a shield, steel window, all in one stone-lined recess."""
    w, h, sw = 1.26, 7.12, .2
    def __init__(s, plain=False): s.margin = .22; s.vary = True; s.plain = plain
    def cuts(s, lod): return [Cut(rect(-s.w / 2, 0, s.w / 2, s.h), .34, 0, TRIM)]
    def draw(s, g, lod):
        w, a = s.w, s.w / 2; z = -.34 if lod < 2 else 0; W = [(.92, 3.44), (4.76, 7.12)]; m = ('metal_dark', (.8, .8, .82))
        if lod == 2:
            g.glass(rect(-a, W[0][0], a, s.h), 0, (w, s.h), lights=(2, 5), bar=.05, frame=.05, color=(.06, .06, .065)); g.plate(rect(-a, 0, a, W[0][0]), -.05, 0, TRIM, sides=False); return
        g.plate(rect(-a, 0, a, W[0][0]), z - .02, z + .1, TRIM, bevel=.01, tint=tone(g)); g.box(-a, a, W[0][0] - .06, W[0][0], z, z + .18, TRIM, skip='lrb')
        for y0, y1 in W: glazed(g, rect(-a, y0, a, y1), z, 'fixed', (2, 3), .055, .034, m)
        g.box(-a, a, W[0][1], W[1][0], z - .06, z + .03, IRON, skip='lrb', bevel=0)
        if lod: return
        y0, y1 = W[0][1], W[1][0]; F = Frame((0, 0, z + .03)); h = y1 - y0
        for q in ([(-a, y0), (a, y0), (a, y0 + .1), (-a, y0 + .1)], [(-a, y1 - .13), (a, y1 - .13), (a, y1), (-a, y1)]): g.plate(arr(q), 0, .07, IRON, F=F, bevel=.012)
        g.plate(rect(-a, y0 + .1, a, y0 + .17), 0, .035, IRON, F=F, bevel=.008); [g.plate(rect(sg * (a - .05) - .05, y0 + .17, sg * (a - .05) + .05, y1 - .13), 0, .045, IRON, F=F, bevel=.008) for sg in (-1, 1)]
        yb, yt = y0 + .19, y1 - .15; n = 5
        for sg in (-1, 1):   # lattice each side of the shield
            c = Polygon(rect(*sorted((sg * .21, sg * (a - .1)))[:1], yb, sorted((sg * .21, sg * (a - .1)))[1], yt)); L = shapely.unary_union([shapely.geometry.LineString([(k * .115 - 1.2, yb), (k * .115 - 1.2 + (yt - yb), yt)]).buffer(.013) for k in range(24)] + [shapely.geometry.LineString([(k * .115 - 1.2 + (yt - yb), yb), (k * .115 - 1.2, yt)]).buffer(.013) for k in range(24)]); g.plate(L.intersection(c), 0, .018, IRON, F=F, bevel=0)
        cy = (yb + yt) / 2; S = np.concatenate([[(-.17, cy + .27), (.17, cy + .27)], pf.curve((.17, cy + .02), (0, cy - .31), .22, 5), pf.curve((0, cy - .31), (-.17, cy + .02), .22, 5)]); g.plate(ccw(S), 0, .05, IRON, F=F, bevel=.014, smooth=50); g.ball((0, cy, .05), .1, IRON, F=F, squash=1.3)
        g.tube([(-.2, cy + .3, .03), (-.13, cy + .39, .05), (0, cy + .36, .05), (.13, cy + .39, .05), (.2, cy + .3, .03)], .022, IRON, F=F, n=6)
        if g.rng.random() < .16: q = g.rng.integers(2); g.box(-a + .07, -.02, W[q][0] + .05, W[q][0] + .46, z - .1, z + .33, ('paint_smooth', '#cfcabc'), bevel=.012); g.box(-a + .1, -.05, W[q][0] + .09, W[q][0] + .42, z + .33, z + .335, ('metal_dark', (2., 2., 2.)), bevel=0)


class Square(openings.Window):
    """Square steel window in a flat stone frame."""
    def __init__(s, w=1.1, h=1.6, sw=.3, recess=.36, lights=(2, 2), **k): super().__init__(w, h, kind='fixed', lights=lights, recess=recess, sill=None, frame=('metal_dark', (.8, .8, .82)), fw=.05, bar=.032, reveal=TRIM, **k); s.sw = sw; s.margin = sw; s.vary = True
    def drips(s): return [(sg * (s.w / 2 + s.sw * .6), .05, -s.sw, .75, .8) for sg in (-1, 1)]
    def trimwork(s, g, lod):
        if lod: g.plate(poly(rect(-s.w / 2 - s.sw, -s.sw, s.w / 2 + s.sw, s.h + s.sw)).difference(poly(rect(-s.w / 2, 0, s.w / 2, s.h))), -.03, .02, TRIM, bevel=0)
        else: sc.frame_flat(g, s.w, s.h, s.sw, -.05, .022, TRIM)


def build(b):
    lod = b.lod; b.style(wall=STONE, trim=TRIM, roof=DARKROOF, frame=('metal_dark', (.8, .8, .82)), metal='lead', iron='iron_black', door=('metal_dark', (.7, .7, .75)))
    front(b, lod); portico(b, lod); steps_(b, lod); north(b, lod); court(b, lod); east(b, lod); roofs_(b, lod); sc.thin(b, 'llenroc_ashlar', 1.9)


# ------------------------------------------------------------------ west range
def front(b, lod):
    g = b.g; ring = [(XW, YN), (XW, CB), (XC, CB), (XC, -CB), (XW, -CB), (XW, -YN), (XP0, -YN), (XP0, -YP), (XP1, -YP), (XP1, YP), (XP0, YP), (XP0, YN)]
    m = b.west = b.mass(ring, top=16.68, name='west'); [m[k].off() for k in ('E',)]; W = [m.at(XW, 25), m.at(XC, 0), m.at(XW, -25)]; b.fronts = W
    st, sq, base = Strip(), Square(), fixed(1.2, .5, cols=2, recess=.3, sill=None, frame=('metal_dark', (.8, .8, .82)))
    for w, sg in ((W[0], 1), (W[2], -1)):
        us = [w.p0[1] - sg * y for y in BAYS]; w.put(st, us, 3.5); w.put(sq, us, 12.45); w.put(base, us, 2.02); u = w.p0[1] - sg * 36.15; sc.rustic(b, w, u, .92, 3.3, 10.72, .47); sc.rustic(b, w, u, .92, 11.62, 14.34, .47)
        for y in (13.45, 33.05): small_pilaster(b, w, w.p0[1] - sg * y)
        wing_parapet(b, w, sg)
    c = W[1]; U = lambda y: CB - y
    for y in (10.45, 7.15): [sc.rustic(b, c, U(s * y), .92, 3.3, 10.72, .47) for s in (1, -1)]; [sc.rustic(b, c, U(s * y), .92, 11.62, 14.34, .47) for s in (1, -1)]
    c.put(sq, [U(2.95), U(0), U(-2.95)], 12.45); [small_pilaster(b, c, U(s * 4.35)) for s in (1, -1)]
    for s in (1, -1):   # sunk panel over each niche
        u = U(s * 8.8); F = c.F
        if lod == 0: g.plate(poly(rect(u - .68, 12.0, u + .68, 14.0)).difference(poly(rect(u - .56, 12.12, u + .56, 13.88))), -.01, .03, STONE, F=F, bevel=.01); g.plate(poly(rect(u - .5, 12.18, u + .5, 13.82)).difference(poly(rect(u - .42, 12.26, u + .42, 13.74))), -.01, .018, STONE, F=F, bevel=.008)
        niche(b, c, u, lod)
    # pavilions: side and north faces
    n = m['N']; un = lambda x: XP1 - x; xs = [-23.1, -20.2, -17.3]
    n.put(st, [un(x) for x in xs], 3.5); n.put(sq, [un(x) for x in xs], 12.45); n.put(base, [un(x) for x in xs], 2.02)
    for x in (-25.35, -15.0): sc.rustic(b, n, un(x), .92, 3.3, 10.72, .47); sc.rustic(b, n, un(x), .92, 11.62, 14.34, .47)
    m.band(BASE, 2.92, over=False); m.band(STRING, 10.72, over=True); m.band(CORN, 14.34, over=True, blocks=DENT)
    coping(b, [(XP1, YP), (XP0, YP), (XP0, YN), (XW, YN), (XW, CB + .02)]); coping(b, [(XW, -CB - .02), (XW, -YN), (XP0, -YN), (XP0, -YP), (XP1, -YP), (XP1, -YR)])
    for x in (-25.35, -15.0): sc.rustic(b, n, un(x), .92, 15.8, 16.66, .43)
    for w, sg in ((W[0], 1), (W[2], -1)): sc.rustic(b, w, w.p0[1] - sg * 36.15, .92, 15.8, 16.66, .43)
    attic(b, lod)


def coping(b, P, z=16.68, t=.62):
    b.g.sweep(P, [(0, 0), (.06, 0), (.07, .03), (.06, .13), (-t / 2, .17), (-t - .05, .13), (-t - .05, 0), (-t, 0)] if b.lod == 0 else [(0, 0), (.06, 0), (.06, .14), (-t, .14), (-t, 0)], TRIM, z=z, w=.62); b.g.sweep(P, [(-t, 0), (-t, -.9)], STONE, z=z, caps=False)


def wing_parapet(b, w, sg):
    """The parapet stands half a metre higher over the middle of each wing and rolls down in a scroll at both ends."""
    g = b.g; a, c = sorted((w.p0[1] - sg * 13.0, w.p0[1] - sg * 32.6)); F = w.F.at(0, 16.8, 0); m = ('limestone_smooth', (.72, .71, .70))
    g.plate(arr([(-.52, 0), (-.03, 0), (-.03, .1), (-.10, .14), (-.34, .5), (-.40, .56), (-.52, .56)]), a, c, m, F=Frame(F.o, F.A[2], F.A[1], F.A[0]), back=True, bevel=.01, w=.7)
    if b.lod == 0: [scroll(b, F.at(u, 0, -.27), .3, s, m) for u, s in ((a, -1), (c, 1))]


def scroll(b, F, r, s, m, d=.44):
    """Console lying on its side: big roll at the foot, tail rising to the block. s: which way it runs down (-1 left, 1 right)."""
    g = b.g; t = np.linspace(0, 1, 9); top = np.stack([s * t * r * 2.4, .52 * (1 - t) ** 1.7 + .12 * (1 - t) + r * .5 * t], 1); P = np.concatenate([[(0, 0)], top, [(s * r * 2.4, 0)]]); g.plate(ccw(P), -d / 2, d / 2, m, F=F, back=True, bevel=.012, smooth=40, w=.65)
    G = F.at(s * r * 2.45, r * .62, 0); g.lathe([(0, -d / 2 - .02), (r * .62, -d / 2 - .02), (r * .62, d / 2 + .02), (0, d / 2 + .02)], m, G, seg_=18, bevel=.012, w=.6); g.ball((0, 0, d / 2 + .02), r * .2, m, F=G, n=8)


def small_pilaster(b, w, u):
    """Flat Corinthianesque pilaster between two upper windows, standing on the string course."""
    g = b.g; F = w.F.at(u, 0, 0); v0, v1 = 11.6, 14.34
    if b.lod: g.box(-.25, .25, v0, v1, -.02, .06, TRIM, F=F, skip='bud'); return
    g.plate(rect(-.24, v0 + .12, .24, v1 - .52), -.03, .06, TRIM, F=F, bevel=.008, tint=tone(g)); g.plate(rect(-.29, v0, .29, v0 + .12), -.03, .09, TRIM, F=F, bevel=.012); g.plate(rect(-.27, v1 - .55, .27, v1 - .50), -.03, .085, TRIM, F=F, bevel=.012)
    g.plate(arr([(-.22, v1 - .50), (.22, v1 - .50), (.27, v1 - .1), (-.27, v1 - .1)]), -.03, .07, TRIM, F=F, bevel=.01); g.plate(rect(-.36, v1 - .1, .36, v1), -.03, .15, TRIM, F=F, bevel=.014)
    for x, h, z in ((-.13, .24, .07), (0, .28, .08), (.13, .24, .07)): parts.leaf_(g, F.at(x, v1 - .5, z - .02), .16, h, .1, TRIM)
    for sg in (-1, 1): G = F.at(sg * .24, v1 - .17, .06); g.lathe([(0, 0), (.085, 0), (.085, .075), (0, .075)], TRIM, G, seg_=12, bevel=.012); g.ball((0, 0, .075), .028, TRIM, F=G, n=6); parts.leaf_(g, F.at(sg * .24, v1 - .46, .05), .13, .22, .1, TRIM)


def niche(b, w, u, lod):
    """Round-headed niche with a brick arch, plain back below the impost line."""
    g = b.g; hw, v0, vs = .8, 3.42, 6.95; ring = opening_ring(1.6, vs + hw - v0, 'round', n=[12, 5, 3][lod])
    if lod == 2: return
    w.hole(ring, .02, None, u, v0); n = [12, 5][lod]; th = np.linspace(0, math.pi, n + 1); F = w.F.at(u, 0, 0); up = np.linspace(v0, vs, 2); X = hw * np.cos(th); Z = -.02 - .62 * np.sin(th)
    g.skin([[(x, y, z) for x, z in zip(X, Z)] for y in up], TRIM, F=F, closed=False, w=.45); D = []
    for a in np.linspace(0, math.pi / 2, max(3, n // 2) + 1): D.append([(x * math.cos(a), vs + hw * math.sin(a), -.02 + (z + .02) * math.cos(a)) for x, z in zip(X, Z)])
    g.skin(D, TRIM, F=F, closed=False, w=.5); g.plate(np.array([(x, z) for x, z in zip(X, Z)]), 0, .02, TRIM, F=Frame(F.p((0, v0, 0)), F.A[0], F.A[2]), bevel=0)
    if lod == 0:
        from kit.openings import voussoirs
        voussoirs(p := b.part(), 1.6, vs + hw - v0, 'round', None, .32, 33, STONE, out=.03, joint=.012); g.merge(p, w.F.at(u, v0)); g.tube([(x * .995, vs, z * .99) for x, z in zip(X, Z)], .022, TRIM, F=F, n=5)
    g.box(u - .92, u + .92, v0 - .16, v0, -.05, .1, TRIM, F=w.F, bevel=.012, skip='b')


def attic(b, lod):
    g = b.g; y0, y1 = -10.45, 10.65; a = b.mass(rect(XC + .02, y0, -26.4, y1), top=19.28, bottom=15.6, name='attic'); w = a['W']; U = lambda y: y1 - y
    for y in (10.15, 7.05, -6.85, -9.95): sc.rustic(b, w, U(y), .92, 15.85, 17.92, .42)
    P = arr([(0, 0), (.05, 0), (.05, .1), *pf.curve((.08, .12), (.22, .26), -.35, 4), (.24, .28), (.56, .30), (.56, .27), (.6, .27), (.6, .40), *pf.cyma((.62, .42), (.74, .54), 5)[1:], (.75, .58), (0, .95)]); a.band(P, 17.9, over=True, sides=('W', 'N', 'S'))
    cp = [(0, 0), (.06, 0), (.07, .03), (.06, .13), (-.25, .17), (-.55, .13), (-.55, 0), (-.5, 0)] if lod == 0 else [(0, 0), (.06, 0), (.06, .14), (-.5, .14), (-.5, 0)]; X = XC + .02
    g.sweep([(-26.4, y1), (X, y1), (X, 5.95)], cp, TRIM, z=19.28, w=.62); g.sweep([(X, -5.75), (X, y0), (-26.4, y0)], cp, TRIM, z=19.28, w=.62); g.prism(rect(X, -5.85, X + .5, 6.05), 19.2, 20.26, STONE, top=False, corner=.01); g.sweep([(X + .5, 6.05), (X, 6.05), (X, -5.85), (X + .5, -5.85)], cp, TRIM, z=20.26, w=.62); g.sweep([(X, y1), (X, y0)], [(-.5, 0), (-.5, -.5)], STONE, z=19.28, caps=False)
    if lod: g.plate(rect(U(5.5), 17.1, U(-5.45), 17.86), 0, .05, TRIM, F=w.F, bevel=0) if lod == 1 else None; return
    for s, y in ((1, 6.05), (-1, -5.85)): scroll(b, Frame.wall((X, y), (X, y - 1)).at(0, 19.43, -.25), .32, -1 if s > 0 else 1, TRIM)
    # inscription, small squares, garlands
    F = w.F; c = U(0.02); g.plate(rect(c - 5.52, 17.02, c + 5.52, 17.86), -.02, .035, TRIM, F=F, bevel=.01); fr = poly(rect(c - 5.52, 17.02, c + 5.52, 17.86)).difference(poly(rect(c - 5.42, 17.12, c + 5.42, 17.76))); g.plate(fr, .03, .07, TRIM, F=F, bevel=.012)
    parts.letters(b, F.at(c, 17.44, .036), '· LABORATORY · OF · CHEMISTRY ·', h=.36, mat=('limestone_smooth', (.42, .39, .34)), raised=.004, font='serif', track=.21)
    for y in (6.35, -6.1): q = U(y); g.plate(rect(q - .3, 17.02, q + .3, 17.86), -.02, .03, TRIM, F=F, bevel=.01); g.plate(poly(rect(q - .3, 17.02, q + .3, 17.86)).difference(poly(rect(q - .21, 17.11, q + .21, 17.77))), .028, .06, TRIM, F=F, bevel=.012)
    for y in (8.75, -8.45):
        q = U(y); g.plate(rect(q - .9, 17.02, q + .9, 17.86), -.02, .03, TRIM, F=F, bevel=.01); g.plate(poly(rect(q - .9, 17.02, q + .9, 17.86)).difference(poly(rect(q - .82, 17.10, q + .82, 17.78))), .028, .055, TRIM, F=F, bevel=.01); t = np.linspace(-1, 1, 17)
        for k in range(16): x = (t[k] + t[k + 1]) / 2; r = .052 + .055 * (1 - x * x); g.ball((q + x * .48, 17.62 - .32 * (1 - x * x), .05), r, TRIM, F=F, n=8)
        for sg in (-1, 1): g.tube([(q + sg * .5, 17.66, .05), (q + sg * .58, 17.5, .06), (q + sg * .54, 17.32, .05), (q + sg * .62, 17.18, .04)], .035, TRIM, F=F, n=6); g.ball((q + sg * .52, 17.66, .06), .075, TRIM, F=F, n=8)


# ------------------------------------------------------------------ portico
def portico(b, lod):
    g = b.g; c = b.fronts[1]; U = lambda y: CB - y; H, z0, z1, XB, D = 6.62, 3.12, 10.72, -26.0, .95; ash, L = ('limestone_ashlar', (.98, .92, .82)), 'limestone_smooth'
    c.hole(rect(-H, 0, H, z1 - z0), D, TRIM, U(0), z0)
    if lod == 2:
        g.plate(rect(U(H), z0, U(-H), z1), -.8, -.75, ('limestone_ashlar', (.5, .48, .45)), F=c.F, sides=False)
        for y in (4.25, 1.55, -1.55, -4.25): g.box(U(y) - .45, U(y) + .45, z0, z1, -.6, -.1, TRIM, F=c.F, skip='bud')
        return
    back = b.mass(rect(XB, -H - .5, XB + .4, H + .5), top=z1 + .3, bottom=z0 - .1, wall=ash, name='porch'); [back[k].off() for k in 'NES']; w = back['W']; V = lambda y: H + .5 - y; dk = ('metal_dark', (.5, .5, .55))
    tall = fixed(1.24, 2.95, cols=2, rows=[.95 * 2.95 * .26, 2.95 * .72], recess=.28, sill=None, frame=dk, fw=.06, bar=.045); w.put(tall, [V(y) for y in (5.62, 2.95, -2.95, -5.62)], 6.55); w.put(fixed(.62, 1.2, recess=.22, sill=None, frame=dk), [V(2.6), V(-2.6)], 3.62)
    if lod == 0:   # panelled bronze doors with small square lights in the upper half
        w.put(openings.Window(1.95, 3.3, blind=True, recess=.42, sill=None, reveal=TRIM), V(0), z0); F = w.F.at(V(0), z0, -.40)
        for i in range(2):
            x0 = -.96 + i * .965; R = []
            for r in range(8):
                for k in range(2): R.append(rect(x0 + .1 + k * .41, .14 + r * .395, x0 + .1 + k * .41 + .33, .14 + r * .395 + .31))
            pn = [q for n, q in enumerate(R) if 3 <= n // 2 <= 5]; so = [q for n, q in enumerate(R) if not 3 <= n // 2 <= 5]; g.plate(poly(rect(x0, .01, x0 + .955, 3.27)).difference(MultiPolygon([Polygon(q) for q in R])), 0, .06, dk, F=F, bevel=.006)
            for q in so: g.plate(q, .0, .022, dk, F=F, sides=False); g.plate(offset(q, -.05), .02, .045, dk, F=F, chamfer=(.03, .016))
            for q in pn: g.plate(poly(q).difference(poly(offset(q, -.055))), .0, .035, dk, F=F, bevel=.004); g.glass(offset(q, -.05), .02, (1.95, 3.3), F=F, org=(-.975, 0))
            hx = -.09 if i == 0 else .09; g.tube([(hx, 1.0, .06), (hx, 1.0, .13), (hx, 1.35, .13), (hx, 1.35, .06)], .014, ('aluminium', '#d8d4c6'), F=F, n=6)
        G = w.F.at(V(0), z0, 0)   # architrave with egg moulding, frieze with shield, hood, dedication tablet
        g.sweep(openings.around(1.95, 3.3, 'flat'), pf.architrave(.34, .1)[::-1], TRIM, F=G); g.plate(rect(-1.35, 3.64, 1.35, 4.02), -.02, .09, TRIM, F=G, bevel=.01); g.sweep([(-1.38, .02), (-1.38, 0), (1.38, 0), (1.38, .02)], pf.classical(.3, .36), TRIM, F=G * openings.UP.at(0, 0, 4.02)); [g.box(-1.3 + k * .13, -1.3 + k * .13 + .075, 3.92, 4.02, .08, .17, TRIM, F=G, skip='b') for k in range(21)]
        S = np.concatenate([[(-.22, 3.98), (.22, 3.98)], pf.curve((.24, 3.72), (0, 3.32), .2, 5), pf.curve((0, 3.32), (-.24, 3.72), .2, 5)]); g.plate(ccw(S), .05, .2, TRIM, F=G, bevel=.03, smooth=50); [g.tube([(sg * .2, 3.95, .12), (sg * .42, 3.86, .12), (sg * .46, 3.68, .12), (sg * .33, 3.62, .12)], .04, TRIM, F=G, n=6) for sg in (-1, 1)]
        T = rect(-.78, 4.78, .78, 6.72); g.plate(T, -.02, .05, TRIM, F=G, bevel=.01); g.plate(poly(T).difference(poly(offset(T, -.07))), .045, .075, TRIM, F=G, bevel=.012); tx = ('TO THE SCIENCE OF CHEMISTRY', 'IN THE QUEST OF TRUTH', 'TO THE ART OF CHEMISTRY', 'FOR THE WELFARE OF MAN', 'TO THE TRAINING OF YOUTH', 'IN A SCIENCE', 'MINISTRANT OF SCIENCES', '', 'THIS BUILDING', 'THE GIFT OF', 'GEORGE FISHER BAKER', 'IS DEDICATED', 'MCMXXIII')
        for k, t in enumerate(tx): t and parts.letters(b, G.at(0, 6.5 - k * .118, .051), t, h=.068 if k != 10 else .095, mat=('limestone_smooth', (.35, .32, .28)), raised=.002, track=.1)
        for y in (2.6, -2.6): lantern(b, w.F.at(V(y), 5.35, 0))
        for v in (6.42, 9.62): w.band('string', v, h=.16, out=.07)
        for i, v in enumerate(np.arange(3.62, 6.4, .47)): g.box(.02, V(1.4), v - .012, v + .012, .0, .004, ('metal_dark', (1.5, 1.4, 1.2)), F=w.F, bevel=0, skip='b'); g.box(V(-1.4), 2 * H + .98, v - .012, v + .012, .0, .004, ('metal_dark', (1.5, 1.4, 1.2)), F=w.F, bevel=0, skip='b')
    else: w.put(door(1.95, 3.3, style='flush', leaf_mat=dk), V(0), z0)
    for s in (1, -1):   # side walls with a door below and a window above
        y0, y1 = sorted((s * H, s * (H + .4))); q = b.mass(rect(XC + D - .02, y0, XB + .02, y1), top=z1 + .3, bottom=z0 - .1, wall=ash, name='porchside'); k = 'S' if s > 0 else 'N'; [q[x].off() for x in 'NESW' if x != k]; v = q[k]; v.put(fixed(1.0, 2.4, cols=1, rows=2, recess=.2, sill=None, frame=dk), v.L / 2, z0 + .05); v.put(fixed(1.0, 2.4, cols=2, rows=2, recess=.2, sill=None, frame=dk), v.L / 2, 6.9)
        if lod == 0: v.band('string', 6.42, h=.16, out=.07)
    x0, x1 = XC + .05, XB; g.box(-30.25, x1 + .05, -H - .02, H + .02, z0 - .35, z0, 'granite_grey', bevel=.012, skip='db'); g.face([(x0, -H, z1), (x0, H, z1), (x1, H, z1), (x1, -H, z1)], ('stucco', '#c9c0ac'), n=(0, 0, -1), w=.3)
    b.walk(rect(-30.2, -H, XB, H), z0, 'stone')
    if lod == 0:   # beams from the columns to the back wall, a string round the ceiling
        for y in (4.25, 1.55, -1.55, -4.25): g.box(XC + .9, XB, y - .32, y + .32, z1 - .32, z1 + .01, ('stucco', '#cfc6b2'), skip='ulr')
        g.sweep([(XC + .9, H), (XB, H), (XB, -H), (XC + .9, -H)][::-1], [(0, 0), (-.05, .02), (-.16, .22), (-.18, .3), (0, .3)][::-1], ('stucco', '#cfc6b2'), z=z1 - .3)
        for y in (3.0, 0, -3.0): sc.hood_lamp(b, -27.7, y, z1 - .2, .17)
    for y in (4.25, 1.55, -1.55, -4.25): column_(b, XC + .56, y, z0, z1 - z0, 1.0)


def column_(b, x, y, z, h, d):
    F = Frame((x, y, z)).turn(-90)
    if b.lod: b.g.lathe([(d * .5, 0), (d * .42, h * .95)], TRIM, F, seg_=10); b.g.box(-d * .62, d * .62, -d * .5, d * .5, h * .94, h, TRIM, F=F, skip='u'); return
    b.column(0, 0, 0, h=h, d=d, order='ionic', flutes=0, F=F, mat=TRIM)


def lantern(b, F):
    """Iron lantern on a bracket, on a wall frame."""
    g = b.g; I = 'iron_black'; g.box(-.05, .05, -.3, .1, 0, .025, I, F=F, bevel=.006); g.tube([(0, -.22, .02), (0, -.26, .12), (0, -.14, .2)], .014, I, F=F, n=6); G = F * Frame((0, -.12, .2), (1, 0, 0), (0, 0, -1))
    g.lathe([(.05, 0), (.085, .02), (.1, .04)], I, G, seg_=6, bevel=0); g.lathe([(.095, .04), (.14, .46)], ('paint_smooth', '#efe6c8'), G, seg_=6, bevel=0, smooth=5); [g.tube([(math.cos(a) * .098, math.sin(a) * .098, .04), (math.cos(a) * .143, math.sin(a) * .143, .46)], .009, I, F=G, n=4) for a in np.arange(6) * TAU_ / 6]; g.lathe([(.165, .46), (.165, .49), (.09, .6), (.04, .64), (.03, .7), (0, .74)], I, G, seg_=6, bevel=0); b.lamp(*G.p((0, 0, .25)), .8)


TAU_ = 2 * math.pi


# ------------------------------------------------------------------ steps, terrace, lamps
def steps_(b, lod):
    g = b.g; c = b.fronts[1]; U = CB; S = 5.95; zt = .8; gz = min(b.ground(-39.2, y) for y in (-3, 0, 3)); rub, cop, gr = ('llenroc_rubble', (.98, .95, .92)), 'bluestone_smooth', 'granite_grey'
    b.steps(c.plan(U, 3.12, 30.22 - abs(XC)), 2 * S, 15, (3.12 - zt) / 15, .318, gr); n = 5; b.steps(c.plan(U, zt, 37.35 - abs(XC)), 8.4, n, (zt - gz) / n, .33, gr)
    g.box(-37.36, -29.0, -10.75, 10.75, -.7, zt, ('concrete_walk', (.95, .95, .95)), skip='db'); b.walk(rect(-37.3, -4.2, -34.9, 4.2), zt, 'concrete')
    for s in (1, -1):
        k = lambda x0, x1, y0, y1, z0, z1, m=rub: walled(b, x0, x1, *sorted((s * y0, s * y1)), z0, z1, m, cop)
        k(-34.95, -29.3, S, S + 1.05, -.6, 2.98); k(-37.85, -37.3, 5.55, 10.8, -.8, 1.5); k(-37.3, -33.8, 10.25, 10.8, -.8, 1.35); k(-33.85, -33.3, 10.8, 38.4 if s > 0 else 39.4, -.8, 1.38)
        g.box(-37.25, -29.35, *sorted((s * (S + 1.05), s * 10.25)), .55, zt + .1, 'mulch', skip='db'); g.box(-33.3, -29.35, *sorted((s * 10.8, s * 39)), .3, zt + .02, 'mulch', skip='db')
        # pedestal: granite block, copper box, bronze lamp standard with scrolled feet
        y = s * 4.92; x = -37.75; g.box(x - .62, x + .62, y - .78, y + .78, gz - .5, 1.0, gr, skip='d', bevel=.015); cu = ('copper_patina', (1.55, 1.18, 1.22)); g.box(x - .58, x + .58, y - .74, y + .74, 1.0, 1.86, cu, skip='d', bevel=.01); g.box(x - .66, x + .66, y - .82, y + .82, 1.86, 1.98, cu, bevel=.02); lamp_post(b, x, y, 1.98); b.solid(rect(x - .62, y - .78, x + .62, y + .78), gz - .5, 1.98)
        if lod == 0:
            for r0, r1 in ((2.05, None),):
                P = [(-30.05, s * r0, 3.12), (-30.25, s * r0, 3.12), (-35.0, s * r0, zt), (-35.25, s * r0, zt)]; b.railing(P, h=.92, step=0, rails=(), post=.95, r=.024, mat=('metal_dark', (1.1, 1.1, 1.1))); P = [(-37.0, s * r0, zt), (-37.4, s * r0, zt), (-39.0, s * r0, gz), (-39.2, s * r0, gz)]; b.railing(P, h=.92, step=0, rails=(), post=1.0, r=.024, mat=('metal_dark', (1.1, 1.1, 1.1)))


def walled(b, x0, x1, y0, y1, z0, z1, m, cop):
    b.g.prism(rect(x0, y0, x1, y1), z0, z1 - .12, m, top=False, corner=.015, w=.5); b.g.prism(rect(x0 - .05, y0 - .05, x1 + .05, y1 + .05), z1 - .12, z1, cop, bottom=True, bevel=.012, w=.6); b.solid(rect(x0, y0, x1, y1), z0, z1)


def lamp_post(b, x, y, z, h=2.75):
    """Bronze standard of 1923 with a six-sided lantern."""
    g = b.g; F = Frame((x, y, z)); m = ('copper_patina', (.75, .72, .78))
    if b.lod == 2: return
    if b.lod: g.lathe([(.12, 0), (.06, .4), (.05, h * .72), (.16, h * .74), (.2, h * .9), (0, h)], m, F, seg_=5); return
    for i in range(4):
        G = F.turn(45 + 90 * i); t = np.linspace(0, 1.55 * math.pi, 10); g.tube(np.concatenate([[(.05, 0, .42), (.08, 0, .30), (.18, 0, .23)], np.stack([.24 + .085 * np.sin(t), 0 * t, .12 + .085 * np.cos(t)], 1)]), .02, m, F=G, n=5)
    g.lathe([(.12, 0), (.12, .04), (.07, .08), (.06, .3), (.085, .36), (.085, .4), (.055, .46), (.05, .9), (.065, .92), (.065, .96), (.045, 1.0), (.042, h * .62), (.06, h * .635), (.06, h * .65), (.045, h * .67), (.08, h * .70), (.05, h * .725), (.11, h * .745)], m, F, seg_=12, smooth=40)
    a, c = h * .75, h * .93; g.lathe([(.105, a), (.175, c)], ('paint_smooth', '#f2ead2'), F, seg_=6, bevel=0, smooth=5); [g.tube([(math.cos(q) * .108, math.sin(q) * .108, a), (math.cos(q) * .18, math.sin(q) * .18, c)], .011, m, F=F, n=4) for q in np.arange(6) * TAU_ / 6]
    g.lathe([(.205, c - .01), (.21, c + .02), (.15, c + .08), (.07, c + .13), (.05, c + .17), (.03, c + .19), (.018, c + .3), (0, c + .36)], m, F, seg_=6, bevel=0, smooth=30); b.lamp(x, y, z + h * .84, 1.2)


# ------------------------------------------------------------------ north range
def north(b, lod):
    g = b.g; m = b.mass(rect(XP1 - .3, 27.45, 26.2, YR), top=16.68, name='north'); m['W'].off(); m['S'].off(); w = m['N']; U = lambda x: 26.2 - x; xs = [-10.4 + 2.8 * k for k in range(11)]
    w.put(Strip(), [U(x) for x in xs], 3.5); w.put(Square(), [U(x) for x in xs], 12.45); w.put(fixed(1.25, 1.75, cols=2, rows=2, recess=.3, sill=True, frame=('metal_dark', (.8, .8, .82))), [U(x) for x in xs if x != xs[3]], .55); w.put(door(1.5, 2.6, style='metal', leaf_mat='metal_dark'), U(xs[3]), b.ground(xs[3], YR + 1) + .08)
    for v in ((3.3, 10.72, .47), (11.62, 14.34, .47), (15.8, 16.66, .43)): sc.rustic(b, w, U(21.6), .92, *v)
    for x in (xs[0] + 1.4, xs[9] + 1.4): small_pilaster(b, w, U(x))
    m.band(BASE, 2.92, sides=('N', 'E')); m.band(STRING, 10.72, over=True, sides=('N', 'E')); m.band(CORN, 14.34, over=True, blocks=DENT, sides=('N', 'E')); coping(b, [(26.2, 30), (26.2, YR), (XP1, YR)])
    s = b.mass(rect(XP1 - .3, -YR, 26.2, -27.35), top=16.68, name='south'); [s[k].off() for k in 'WNE']; s.cornice('classical', 15.2, h=.5, out=.4, sides=('S',)); coping(b, [(XP1, -YR), (26.2, -YR)])
    # court faces, cream
    c = b.mass(rect(-5.9, 27.4, 12.8, 27.8), top=16.6, wall=CREAM_, name='courtn'); [c[k].off() for k in 'NEW']; d = b.mass(rect(-2.5, -27.7, 12.8, -27.3), top=16.6, wall=CREAM_, name='courts'); [d[k].off() for k in 'SEW']
    for q, k in ((c, 'S'), (d, 'N')): v = q[k]; v.put(sash(1.1, 1.9, lights=(2, 2), frame=('paint_smooth', '#6d6a60')), v.bays(6, .6, .6), [1.3, 5.3, 9.2, 13.0])


# ------------------------------------------------------------------ court
def court(b, lod):
    g = b.g; fr = ('paint_smooth', '#6d6a60'); pair = fixed(2.0, 1.75, cols=4, rows=2, recess=.16, frame=fr); one = sash(1.05, 1.6, lights=(1, 1), frame=fr)
    for y0, y1, ys in ((9.75, 27.4, (25.2, 22.4, 19.5, 16.7, 13.9)), (-27.3, -9.45, (-13.9, -16.7, -19.5, -22.3))):
        u = b.mass(rect(XP1, y0, -5.9, y1), top=14.9, bottom=3.55, wall=CREAM_, name='overhang'); [u[k].off() for k in 'NSW']; w = u['E']; w.put(pair, [y - y0 for y in ys], 11.1); w.put(pair, [y - y0 for y in ys], 7.0); w.put(one, [y - y0 for y in ys], 3.95 + .3); g.face([(XP1, y0, 3.55), (-5.9, y0, 3.55), (-5.9, y1, 3.55), (XP1, y1, 3.55)], ('stucco', '#b9b3a2'), n=(0, 0, -1))
        t = b.mass(rect(XP1, y0, -5.92, y1), top=19.3, bottom=14.88, wall=('metal_panel_grey', '#a59d8c'), name='penthouse'); [t[k].off() for k in 'NSW']; t['E'].band('flat', 19.18, h=.14, out=.05, mat=('aluminium', '#8f918f'))
        r = b.mass(rect(XP1, y0, -9.3, y1), top=3.6, wall=CREAM_, name='under'); [r[k].off() for k in 'NSW']; r['E'].put(one, [y - y0 for y in ys], .9)
        for y in (np.arange(y0 + 1.6, y1 - 1, 2.85)): g.box(-6.45, -6.05, y - .2, y + .2, b.ground(-6.2, y) - .3, 3.56, CREAM_, skip='du')
    st = b.mass(rect(-6.2, -27.3, -2.5, -23.8), top=19.3, wall=CREAM_, name='stair'); [st[k].off() for k in 'SW']; st.cap(mat=DARKROOF)
    a = b.mass(rect(-18.0, -9.45, 1.5, 9.75), top=16.3, wall=CREAM_, name='hall'); a['W'].off(); a.band('string', 11.3, h=.25, out=.12); a.cornice('classical', h=.5, out=.35); r = a.roof('hip', 17, mat=DARKROOF, cap=None, gables=['W'])
    e = a['E']; e.put(sash(.9, 1.4, lights=(2, 2), frame=fr), [1.4, 17.8], 12.6); e.put(sash(1.1, 1.9, lights=(2, 2), frame=fr), [3.2, 9.6, 16.0], [1.4, 7.2]); e.put(door(1.3, 2.3, style='glazed', leaf_mat='metal_dark'), 9.6, 12.2); g.box(1.5, 2.6, -1.0, 1.2, 11.95, 12.1, 'concrete_smooth'); b.railing([(1.5, -1.0, 12.1), (2.55, -1.0, 12.1), (2.55, 1.2, 12.1), (1.5, 1.2, 12.1)], h=1.0)
    for y in (-4.1, 4.2): g.prism(rect(1.4, y - .8, 1.95, y + .8), -1, 17.45, CREAM_); g.prism(rect(1.35, y - .88, 2.03, y + .88), 17.45, 17.62, TRIM, bottom=True)
    g.box(-13.0, -4.3, -3.6, 3.9, 18.2, 18.72, DARKROOF, skip='d') if lod < 2 else None
    for y in (5.4, -5.2): sc.stack(b, -9.2, y, 17.9, .55, 1.5, 'zinc', 'fan')


# ------------------------------------------------------------------ east wing and the brick range
def east(b, lod):
    g = b.g; fr = ('paint_smooth', '#5c5a52'); lo = b.mass(rect(12.75, -33.6, 29.4, 35.0), top=15.9, wall=CREAM_, name='eastwing'); [lo[k].off() for k in 'NSE']; w = lo['W']; ys = np.arange(-24.6, 26, 2.85); w.put(sash(1.25, 1.9, lights=(2, 2), frame=fr), [35.0 - y for y in ys], [1.2, 5.2, 9.2, 13.0]); w.band('string', 11.3, h=.22, out=.1)
    E = b.mass(rect(12.75, -33.6, 29.4, 16.5), top=22.32, bottom=15.6, wall=METAL if lod else ('metal_dark', (2.4, 2.4, 2.6)), name='metal'); H = b.mass([(12.75, 16.45), (29.4, 16.45), (29.4, 20.7), (32.0, 20.7), (32.0, 35.0), (12.75, 35.0)], top=23.9, bottom=15.6, wall=METAL if lod else ('metal_dark', (2.4, 2.4, 2.6)), name='metalhigh')
    for m in (E, H):
        for q in m.walls: sc.skin(b, q, sc.lines(q.L, pitch=2.4), [18.6, 21.4], METAL)
        m.roof('flat', parapet=.14, mat=DARKROOF, cope=('aluminium', '#a9abae'), t=.2, inner=METAL)
    E['S'].put(louvre(2.2, 1.6, frame=METAL), [4, 11], 18.6)
    p = b.mass(rect(16.9, -6.8, 25.0, 7.2), top=25.05, bottom=22.0, wall=METAL, name='plant'); p.roof('flat', parapet=.1, mat=DARKROOF, cope=('aluminium', '#a9abae'), t=.15, inner=METAL); p['E'].put(louvre(4.5, 1.7, frame=METAL), [3.5, 10.2], 22.7); g.box(25.0, 26.6, 1.2, 4.4, 22.2, 23.9, METAL, skip='db')
    for y in (-28.4, -30.8): g.box(27.2, 28.9, y - .85, y + .85, 22.2, 22.75, ('metal_panel_light', '#d9dcdc'), skip='d')
    for x, y in ((14.2, 14), (14.6, 4.2), (14.4, -1.8), (15.2, -16.6), (27.8, 6.8), (27.9, -6.6), (27.9, -19.8), (16, -24.4)): sc.stack(b, x, y, 22.2, .13, .5, 'aluminium', band=False)
    # brick range with nine slits
    B = b.mass(rect(29.4, -30.4, 32.75, 20.6), top=15.85, wall=BRICK, name='brick'); [B[k].off() for k in 'WN']; w = B['E']; sl = [15.65 - 5.05 * k for k in range(9)]
    for y in sl: z0 = max(1.45, b.ground(33.6, y) + .35); w.put(sc.Grid([0, .52], [0] + list(np.linspace(0, 14.3 - z0, 6)[1:-1]) + [14.3 - z0], mull=.05, mat='metal_dark', recess=.14, lit=.5), y + 30.4, z0)
    B.band('flat', 14.35, h=1.5, out=.03, mat='concrete_precast', over=True); B.roof('flat', parapet=.62, mat=DARKROOF, cope='concrete_precast', t=.3, inner=BRICK)
    sc.canopy(b, w.F.at(30.4 - .35, 7.05, 0), 4.5, 2.9, .4, ('metal_dark', (1.4, 1.3, 1.2)), lights=2); gz = b.ground(33.8, 1.6); w.put(sc.Grid([0, .9, 1.8, 2.7, 3.6], [0, 2.3, 7.0 - gz], mat='metal_dark', recess=.2), 30.4 + 1.9, gz + .05)
    for x0 in (32.75, 35.2): g.box(x0, x0 + .3, -.35, -.1, gz - .3, 7.1, 'metal_dark', skip='du') if x0 > 33 else None
    # glazed link to Olin, 5 m back from the north front
    k = b.mass(rect(26.2, 34.4, 31.95, 35.02), top=17.4, wall=BRICK, name='link'); [k[q].off() for q in 'SEW']; v = k['N']; z0 = b.ground(29, 36) + .2; v.put(sc.Grid([0, 1.35, 2.7, 4.05, 5.4], [0, 1.2, 2.6, 4.3, 5.2, 6.6, 8.3, 9.2, 10.6, 12.3, 13.4 - z0 + .9], mat='metal_dark', recess=.12, solid=lambda i, j: ('spandrel_glass', '#3b3f45') if j in (1, 4, 7) else None), v.L / 2, z0)


# ------------------------------------------------------------------ roofs
def roofs_(b, lod):
    g = b.g; R = ('standing_seam', (.12, .125, .14)); a = 16.62; q = b.west; ring = offset(q.R, -.55); k = q.roof('hip', 13, ring=ring, overhang=0, z=a, eave=None, mat=R, cap=None, rows=False, valley=False)
    d = b.mass(rect(-22.75, -34.0, XP1 + .02, 34.15), top=19.28, bottom=17.0, wall=('metal_dark', (2.2, 2.3, 2.5)), name='deck'); d['E'].off(); g.prism(rect(-22.75, -34.0, -5.92, 34.15), 19.2, 19.3, DARKROOF, bottom=False, w=.5)
    for y0, y1 in ((27.55, YR - .45), (-YR + .45, -27.4)):   # low gables over the north and south ranges with a run of roof lights
        ym = (y0 + y1) / 2; zr = 18.3
        for s, ye in ((-1, y0), (1, y1)): g.face([(-13, ye, a), (26.0, ye, a), (26.0, ym, zr), (-13, ym, zr)], R, n=(0, s * .3, 1), w=.42)
        if lod < 2:
            x0, x1 = -4.8, 6.6; g.box(x0, x1 + 1.5, ym - 1.45, ym + 1.45, 17.4, 18.75, ('metal_panel_grey', '#8a8d90'), skip='d'); n = 6
            for i in range(n): u = x0 + (x1 - x0) * i / n; w = (x1 - x0) / n; g.box(u, u + .1, ym - 1.45, ym + 1.45, 18.75, 19.2, ('metal_panel_light', '#dfe2e0'), skip='d'); g.glass(rect(u + .1, -1.35, u + w, 1.35), 0, (w, 2.7), F=Frame((0, ym, 18.95)), org=(u, -1.35), lights=(1, 2), lit=.2)
            for s in (-1, 1): g.box(x0, x1, ym + s * 1.4 - .06, ym + s * 1.4 + .06, 18.75, 19.24, ('metal_panel_light', '#dfe2e0'), skip='d')
    g.box(-22.6 + 1.1, -22.6 + 2.6, 30.4, 31.9, 19.28, 19.7, ('metal_panel_light', '#e4e6e4'), skip='d'); g.box(-26.5, -17.9, -9.7, 10.4, 17.5, 19.12, DARKROOF, skip='d')
    # louvred plant box behind the attic
    x0, x1, y0, y1 = -26.3, -20.9, -4.2, 4.4; L = ('metal_panel_light', '#c9cbc8'); m = b.mass(rect(x0, y0, x1, y1), top=22.1, bottom=19.0, wall=('metal_dark', (1.5, 1.5, 1.5)) if lod == 0 else ('metal_panel_grey', '#8b8d8b'), name='louvres'); g.prism(rect(x0 - .12, y0 - .12, x1 + .12, y1 + .12), 22.1, 22.42, L, bottom=True)
    if lod == 0:
        for w in m.walls:
            n = max(2, int(round(w.L / 1.35)))
            for i in range(n + 1): u = min(max(.06, w.L * i / n), w.L - .06); g.box(u - .06, u + .06, 19.1, 22.12, 0, .1, L, F=w.F, skip='du')
            for v in np.arange(19.35, 22.0, .22): g.box(.05, w.L - .05, -.005, .005, -.085, .085, L, F=w.F.at(0, v, .05).turn(-40, 'x'), bevel=0)
    g.box(-29.05, -28.75, -.95, -.55, 20.4, 20.72, 'metal_dark'); g.tube([(-28.9, -.75, 20.3), (-28.9, -.75, 20.45)], .03, 'metal_dark')
    b.plant(-8.6, 22.3, 1.6, 1.2, .9, z=19.3, kind='box'); [sc.stack(b, x, y, 19.3, .16, .6, 'aluminium', band=False) for x, y in ((-15, 28), (-9, 15), (-14, -20), (-9.5, -31))]
