"""Physical Sciences Building, 2010, Koetter Kim. Glass and silver metal between Baker, Clark and Rockefeller, with the glazed atria that join them.

Counted and measured from photographs (kit_ext/sciences_photo.py), three flights after 2010 and lidar. x east, y north, z above 259.29.
  West front    limestone base to 4.1, then glass to 16.35 in five rows of about 2.35. Four white fins 7.1 apart (y 14.55, 7.45, .35, -6.7), panes 1.77 wide between them.
                South end: glass box (y -13.2 to -21.0) hung one metre out from 8.3 up, entrance vestibule under it with four doors.
                Above: white fascias step back twice (17.8 at 0.9 m, 18.6 at 4 m), ribbon windows 11.6 m back, glass meeting room on the corner (22.9), two more setbacks to 30.0.
  North atrium  between Baker and the west front: pale fritted glass, 8 panes x 5 rows, pitched glass roof, glass balustrade.
  South front   metal panels over a glass ground floor. Three window bands with curved sunshades (sills 10.0, 14.6, 19.2): wide 2.33 and narrow .9 panes in turn, period 3.5.
                Glass bays: corner (x -27.2 to -24.2), low (10 to 12.7, up to 13.7), high (17.3 to 20.4, 13.6 to 22.7). Curved glass gallery along the plaza.
  East atrium   glass tower to Clark Hall, x 25.1 to 37.3, y -24.2 to 8.9, roof falls from 31.6 to 29.8. Lower glass link to Rockefeller (11.9) with a white porch.
  Plaza         at 4.1: two limestone planters, planted strip, round pavilion, stair down to the west between glass and a limestone guard house (3.9).
Guessed: pavilion walls, north and east metal walls, roof machinery details, backs of the parapets."""
from kit import *
from kit_ext import sciences as sc
from kit.openings import tone
from shapely.geometry import MultiPolygon, Polygon, box as sbox

INFO = dict(slug='physical-sciences-building', rotation=2.16, name='Physical Sciences Building', osm=[107869120, 1115844173, 1118471648, 1118471649, 1118675683], year=2010, old=False, landmark=False, corner='sw', eye='-46,-46,-20,-14,9,62', sun=[238, 36])

WHITE_, SILVER, LINE = ('metal_panel_light', '#eceded'), ('metal_panel_light', '#d3d6dc'), ('metal_dark', (.95, .95, 1.))
FRAME, GREEN_, LIME, RUB = ('aluminium', '#e3e6e5'), ('enamel_panel', '#6b978b'), 'limestone_panel', ('llenroc_rubble', (.95, .92, .88))
PAVE, CAP, WROOF = ('concrete_walk', (1., .95, .86)), 'granite_grey', ('roof_membrane', '#eeeeea')
ROWS = [4.12, 6.75, 8.3, 9.1, 11.5, 13.05, 13.9, 16.35]             # glass lines of the west front; 8.3 and 13.05 are slab edges without a mullion
XS, YS = 25.1, -24.2                                                # west and south faces of the tall atrium


def build(b):
    lod = b.lod; b.style(wall=SILVER, trim=WHITE_, roof=WROOF, frame=FRAME, metal='aluminium', iron='iron_black', door=FRAME)
    west(b, lod); south(b, lod); setbacks(b, lod); atrium_north(b, lod); atrium_east(b, lod); plaza(b, lod); plant(b, lod)


def slab(i, j): return GREEN_ if j in (2, 5) else None


# ------------------------------------------------------------------ west front
def west(b, lod):
    g = b.g; ring = [(-27.7, 15.1), (-27.7, -12.55), (-26.7, -12.55), (-26.7, -13.15), (-27.7, -13.15), (-27.7, -21.5), (26.3, -21.5), (26.3, 18.6), (-26.5, 18.6), (-26.5, 15.1)]
    m = b.mass(ring, top=16.5, wall=LIME, name='west'); [m[k].off() for k in ('S', 'E', 'N')]; w = m.at(-27.7, 1); U = lambda y: 15.1 - y
    X = [0, .55] + [U(14.55 - 1.775 * k) for k in range(1, 4)] + [U(7.45)] + [U(7.45 - 1.775 * k) for k in range(1, 4)] + [U(.35)] + [U(.35 - 1.7625 * k) for k in range(1, 4)] + [U(-6.7)] + [U(-8.45), U(-10.2), U(-11.95), U(-12.55)]
    fins = {1: (.34, .32, WHITE_), 5: (.34, .32, WHITE_), 9: (.34, .32, WHITE_), 13: (.34, .32, WHITE_)}
    w.put(sc.Grid(X, ROWS, mull=.065, cap=.06, hcap=.09, mat=FRAME, recess=.12, solid=slab, rows=[(0, 2), (3, 5), (6, 7)], heavy=fins, skip_h=(2, 5), lit=.55), w.L / 2, ROWS[0])
    # base: dark windows in the limestone, each with a panel of bluestone beside it
    for y, wd in ((8.3, 1.0), (2.4, 1.0), (-1.05, .9)):
        w.put(sc.Grid([0, wd], [0, 2.15], mat='metal_dark', recess=.35, lit=.5), U(y), 1.0); g.plate(rect(U(y) - wd / 2 - 1.15, .2, U(y) - wd / 2 - .06, 3.15), -.02, .035, RUB, F=w.F, bevel=.02)
    g.plate(rect(U(-6.9), .1, U(-12.45), 3.15), -.02, .035, RUB, F=w.F, bevel=.02) if lod else g.plate(poly(rect(U(-6.9), .1, U(-12.45), 3.15)).difference(poly(rect(U(-9.9) - .02, .98, U(-10.9) + .02, 3.17))), -.02, .035, RUB, F=w.F, bevel=.02)
    w.put(sc.Grid([0, 1.0], [0, 2.15], mat='metal_dark', recess=.35, lit=.5), U(-10.4), 1.0)
    # the two dark slots with their tilted vents
    for y0, y1, x in ((15.1, 16.0, -26.5), (-13.15, -12.55, -26.7)):
        q = m.at(x, (y0 + y1) / 2); c = (q.p0[1] - (y0 + y1) / 2); q.put(sc.Grid([0, y1 - y0 - .02], ROWS, mat=FRAME, recess=.05, solid=slab, rows=[(0, 2), (3, 5), (6, 7)], skip_h=(2, 5)), c, ROWS[0])
        if lod == 0:
            for z in (12.6, 15.4): F = q.F.at(c, z, 0).turn(-20, 'x'); g.plate(poly(rect(-.36, -1.5, .36, 0)).difference(poly(rect(-.29, -1.43, .29, -.07))), 0, .05, FRAME, F=F, back=True, bevel=0); g.glass(rect(-.3, -1.44, .3, -.06), .03, (.6, 1.4), F=F, org=(-.3, -1.44))
    # white head of the glass wall, then two stepped fascias
    P = [(-27.7, 15.1), (-27.7, -12.6)]; g.sweep(P, [(0, 0), (.42, 0), (.42, .12), (-.8, .5), (-.8, 0)], WHITE_, z=16.35)
    f1 = b.mass(rect(-26.9, -21.5, 26.3, 18.6), top=17.8, bottom=16.3, wall=WHITE_, name='fascia1'); f2 = b.mass(rect(-23.8, -21.5, 26.3, 18.6), top=18.6, bottom=17.4, wall=WHITE_, name='fascia2')
    for q in (f1, f2): [q[k].off() for k in 'SEN']; v = q['W']; sc.skin(b, v, sc.lines(v.L, pitch=5.9), [17.35 if q is f1 else 18.2], WHITE_, out=.02, gap=.02)
    g.prism(rect(-26.75, -21.4, -23.8, 18.5), 17.4, 17.55, WROOF); g.prism(rect(-23.65, -21.4, -16.0, 17.6), 18.2, 18.33, ('roof_gravel', (1., .98, .9))); g.prism(rect(-23.65, -21.4, -23.0, 17.6), 18.3, 18.36, WROOF); g.box(-23.65, -16.1, -4.2, -.5, 18.3, 18.37, ('roof_membrane', '#dcdcd6'), skip='d')
    for x, z in ((-26.9, 17.8), (-23.8, 18.6)): g.box(x - .03, x + .16, -21.5, 18.6, z - .02, z + .05, WHITE_)
    # glass box over the entrance
    o = b.mass(rect(-28.7, -21.05, -27.6, -13.15), top=16.75, bottom=8.95, wall=FRAME, name='box'); o['E'].off(); v = o['W']; Xb = [0, .5, 2.2, 3.9, 5.6, 7.3, 7.9]; Yb = [0, 2.35, 3.95, 4.75, 7.25]; sp = lambda i, j: GREEN_ if j == 2 else None; Gk = dict(mat=FRAME, recess=.04, mull=.06, solid=sp, rows=[(0, 2), (3, 4)], skip_h=(3,), lit=.7)
    v.put(sc.Grid(Xb, Yb, **Gk), v.L / 2, 9.1); [o[k].put(sc.Grid([0, 1.0], Yb, **Gk), .52, 9.1) for k in 'NS']; o.cap(mat=WROOF); g.box(-28.78, -26.7, -21.12, -13.1, 8.35, 9.02, WHITE_, bevel=.015); g.box(-28.95, -27.4, -21.15, -13.1, 16.4, 16.62, WHITE_)
    s = b.mass(rect(-27.25, -22.55, -24.2, -21.4), top=16.75, bottom=9.0, wall=FRAME, name='boxs'); s['N'].off(); s['S'].put(sc.Grid([0, 1.5, 3.0], Yb, **Gk), s['S'].L / 2, 9.1); [s[k].put(sc.Grid([0, 1.05], Yb, **Gk), s[k].L / 2, 9.1) for k in 'WE']; s.cap(mat=WROOF); g.plate(ccw([(-21.4, 8.1), (-21.4, 9.05), (-22.6, 9.05), (-22.6, 8.65)]), -27.3, -24.15, WHITE_, F=Frame((0, 0, 0), (0, 1, 0), (0, 0, 1)), back=True); g.box(-27.35, -24.1, -22.68, -21.4, 16.4, 16.62, WHITE_)
    # corner below it, and the vestibule
    lowc(b, m, lod); vest(b, -29.75, -27.72, -20.45, -14.2, 4.3, lod)


def lowc(b, m, lod):
    g = b.g; w = m.at(-27.7, -17); z0 = b.ground(-28.6, -14) - .1; Y = [0, 2.2 - z0, 3.75 - z0, 6.45 - z0, 8.32 - z0]; w.put(sc.Grid([0, .5, 1.35, 2.2, 3.9, 5.6, 6.45, 7.3, 7.9], Y, mat=FRAME, recess=.05, rows=[(0, 2), (2, 4)], lit=.8), w.L / 2 + .02, z0)
    c = b.mass(rect(-27.7, -21.5, -21.6, -20.4), top=8.4, bottom=-.6, wall=FRAME, name='cornerglass'); [c[k].off() for k in 'WNE']; c['S'].put(sc.Grid([0, .75, 2.25, 3.75, 5.25, 6.1], Y, mat=FRAME, recess=.05, rows=[(0, 2), (2, 4)], lit=.8), 3.05, z0); g.box(-27.8, -20.6, -21.5, -20.3, 8.3, 8.62, WHITE_, skip='b')


def vest(b, x0, x1, y0, y1, top, lod, face='W'):
    """Glass porch with four white doors and lit panels over them."""
    g = b.g; z0 = b.ground(x0 - .5, (y0 + y1) / 2) if face == 'W' and x0 < 0 else 4.14; m = b.mass(rect(x0, y0, x1, y1), top=top - .12, bottom=z0 - .4, wall=FRAME, name='vest'); m['E'].off(); w = m['W']; L = w.L; c = L / 2
    for k in 'NS': v = m[k]; v.put(sc.Grid(list(np.linspace(0, v.L - .1, 3)), [0, 2.55, top - .3 - z0], mat=FRAME, recess=.04, rows=[(0, 1), (1, 2)], lit=.8), v.L / 2, z0)
    w.put(sc.Grid([0, c - 2.1, c - 1.05, c, c + 1.05, c + 2.1, L - .1], [0, 2.4, 2.75, top - .3 - z0], mat=FRAME, recess=.06, lit=.8, rows=[(0, 1), (2, 3)], solid=lambda i, j: ('paint_smooth', '#f6efdc') if j == 1 and 0 < i < 5 else ('spandrel_glass', '#4d6a62') if j == 1 else None), c, z0)
    g.box(x0 - .25, x1, y0 - .2, y1 + .2, top - .16, top, WHITE_); b.walk(rect(x0 - .1, y0, x1, y1), z0 + .02, 'concrete')
    if lod == 0:
        for i in range(4):   # white door frames and pulls, door closers
            u = c - 2.1 + i * 1.05; F = w.F.at(u, z0, -.02); g.plate(poly(rect(.03, .02, 1.02, 2.36)).difference(poly(rect(.13, .24, .92, 2.24))), 0, .055, WHITE_, F=F, bevel=.006); hx = .86 if i % 2 == 0 else .19; g.tube([(hx, .95, .05), (hx, .95, .12), (hx, 1.3, .12), (hx, 1.3, .05)], .014, sc.STEEL, F=F, n=6); g.box(.3, .75, 2.14, 2.2, .05, .09, sc.STEEL, F=F, bevel=.004)
        for u in np.linspace(c - 1.6, c + 1.6, 3): b.lamp(*w.F.p((u, 2.6 + z0, .3)), .8)


# ------------------------------------------------------------------ south front
def south(b, lod):
    g = b.g; y = -21.5; x0 = -26.9; f = b.mass(rect(x0, y, 26.3, y + .5), top=23.05, bottom=8.4, wall=LINE if lod == 0 else SILVER, name='southwall'); [f[k].off() for k in 'WEN']; w = f['S']; w.top = [(0, 17.8), (3.1, 17.8), (3.1, 18.6), (6.4, 18.6), (6.4, 23.05), (w.L, 23.05)]; U = lambda x: x - x0
    def band(xa, xb, sill, n0):   # windows wide and narrow in turn; a level glazing bar where the sunshade hangs
        g_ = []; x = xa; k = n0
        while x < xb - .5: wd = 2.33 if k % 2 == 0 else .9; g_.append((x, min(wd, xb - x))); x += wd + (.27 if k % 2 == 0 else .0) + .0; k += 1
        for x, wd in g_: w.put(sc.Grid([0, wd], [0, 1.72, 2.25], mat=FRAME, mull=.07, recess=.13, reveal=SILVER, rows=[(0, 2)], lit=.55), U(x + wd / 2), sill)
        ar = sorted({round(U(v), 3) for x, wd in g_ for v in (x, x + wd)}); sc.sunshade(b, w, U(xa) - .1, U(xb) + .1, sill + 1.72, .95, arms=ar)
    band(-17.45, 9.6, 10.0, 0); band(-17.45, 24.9, 14.6, 0); band(-5.25, 17.1, 19.2, 1)
    for z in (10.0, 14.6): w.put(sc.Grid([0, .9], [0, 3.0], mat=FRAME, recess=.13, reveal=SILVER, lit=.5), U(-18.7), z - .35)
    w.put(sc.Grid([0, 3.05, 4.0], [0, 1.95, 2.55], mat=FRAME, mull=.09, recess=.13, reveal=SILVER, lit=.5), U(-9.9), 18.95)
    sc.skin(b, w, np.r_[3.1, 6.4, 9.45, sc.lines(w.L - 9.45, pitch=3.5) + 9.45], [9.55, 11.2, 13.0, 13.85, 15.9, 17.6, 18.45, 20.3, 21.9], SILVER, out=.03, gap=.018, crook=.0015)
    for z, xa in ((13.85, -22.6), (18.45, -4.6)): g.box(U(xa), w.L, z - .05, z + .05, 0, .14, SILVER, F=w.F, skip='b')   # ledges
    g.box(U(-24.2), w.L, 8.4, 8.62, -.3, .16, SILVER, F=w.F); g.sweep([(x0, y), (x0 + 3.1, y)], [(0, 0), (.06, 0), (.06, .06), (-.2, .06)], WHITE_, z=17.8); g.sweep([(x0 + 3.1, y), (x0 + 6.4, y)], [(0, 0), (.06, 0), (.06, .06), (-.2, .06)], WHITE_, z=18.6); g.sweep([(x0 + 6.4, y), (26.3, y)], [(0, 0), (.06, 0), (.06, .06), (-.25, .06), (-.25, -.3)], WHITE_, z=23.05)
    # glass ground floor on the plaza, set back under the metal
    z0 = 4.14; q = b.mass(rect(-21.7, -20.6, 0, -20.2), top=8.42, bottom=z0 - .4, wall=FRAME, name='shopfront'); [q[k].off() for k in 'WEN']; v = q['S']; n = 14; X = list(np.linspace(0, v.L, n + 1)); v.put(sc.Grid(X, [0, 2.75, 4.2], mat=FRAME, recess=.05, rows=[(0, 1), (1, 2)], lit=.75), v.L / 2, z0); g.box(-21.7, 0, -21.5, -20.25, 8.3, 8.45, WHITE_, skip='ub'); doors(b, v, 16.7, z0, 2)
    t = np.linspace(0, 1, 7); C = np.stack([-2.2 + 8.6 * t, -21.55 - 1.95 * np.sin(t * math.pi / 2) ** 1.6], 1); P = np.concatenate([C, [(15.5, -23.85), (24.9, -24.1)]]); ring = np.concatenate([P, [(24.9, -20.6), (-2.2, -20.6)]]); G = b.mass(ring, top=8.1, bottom=z0 - .4, wall=FRAME, name='gallery')
    for i, q in enumerate(G.walls):
        a = q.n[1]
        if a > -.5 or q.L < .3: q.off(); continue
        n = max(1, int(round(q.L / 1.45))); q.put(sc.Grid(list(np.linspace(0, q.L - .02, n + 1)), [0, 2.75, 3.75], mat=FRAME, recess=.04, rows=[(0, 1), (1, 2)], lit=.75), q.L / 2, z0)
        if q.L > 5: [doors(b, q, u, z0, 2) for u in ((q.L * .28, q.L * .78))]
    g.prism(offset(ring, .22), 8.02, 8.22, WHITE_, bottom=True); g.prism(offset(ring, .02), 8.2, 8.26, WROOF)
    if lod < 2: g.lathe([(.21, z0), (.21, 8.4)], WHITE_, Frame((-2.6, -21.15, 0)), seg_=[18, 8][lod], bevel=0)
    # two glass bays
    for xa, xb, za, zb in ((10.0, 12.75, 9.05, 13.7), (17.3, 20.4, 13.6, 22.7)):
        o = b.mass(rect(xa, y - 1.15, xb, y + .1), top=zb, bottom=za, wall=FRAME, name='bay'); o['N'].off(); H = zb - za; k = int(round(H / 2.3)); Y = list(np.linspace(0, H - .25, k + 1)); sp = (lambda i, j: GREEN_ if j % 2 == 1 and j else None) if k > 2 else (lambda i, j: None)
        for s in 'SWE': v = o[s]; v.put(sc.Grid(list(np.linspace(0, v.L - .06, 3 if v.L > 2 else 2)), Y, mat=FRAME, recess=.03, solid=sp if s == 'S' else None, lit=.6), v.L / 2, za + .1)
        g.box(xa - .06, xb + .06, y - 1.22, y, za - .16, za + .1, WHITE_); g.box(xa - .08, xb + .08, y - 1.24, y, zb - .1, zb + .1, WHITE_)


def doors(b, w, u, z0, n):
    """White framed glass doors standing in a glass wall."""
    if b.lod: return
    g = b.g
    for i in range(n):
        F = w.F.at(u - n * .5 + i * 1.0, z0, -.02); g.plate(poly(rect(.0, .0, 1.0, 2.7)).difference(poly(rect(.11, .22, .89, 2.12))).difference(poly(rect(.09, 2.24, .91, 2.62))), 0, .06, WHITE_, F=F, bevel=.006); hx = .8 if i % 2 == 0 else .2; g.tube([(hx, .95, .05), (hx, .95, .12), (hx, 1.3, .12), (hx, 1.3, .05)], .014, sc.STEEL, F=F, n=6)


# ------------------------------------------------------------------ the storeys that step back
def setbacks(b, lod):
    g = b.g; y0, y1 = -21.5, 17.7; m = b.mass([(-16.1, y1), (-16.1, -10.65), (-20.5, -10.65), (-20.5, y0 + .02), (26.28, y0 + .02), (26.28, 23.75), (-4.7, 23.75), (-4.7, y1)], top=23.05, bottom=18.2, wall=LINE if lod == 0 else SILVER, name='level5'); m['S'].off(); w = m.at(-16.1, 5); U = lambda y: y1 - y
    gr = [(14.4, [0, 1.42]), (12.85, [0, 1.75])] + [(10.85 - 3.48 * k, [0, 2.17, 3.2]) for k in range(5)] + [(-6.55, [0, .45])]; [w.put(sc.Grid(X, [0, 1.55, 2.95], mat=FRAME, mull=.09, recess=.12, reveal=SILVER, rows=[(0, 2)], lit=.6), U(y) + X[-1] / 2, 19.95) for y, X in gr]; w.put(sc.Grid([0, 1.1, 2.2, 3.1], [0, 1.4, 2.7], mat=FRAME, mull=.09, recess=.35, reveal=SILVER, rows=[(0, 2)], lit=.6), U(-7.15) + 1.55, 19.95)
    sc.skin(b, w, sc.lines(w.L, pitch=3.48), [19.3, 21.6], SILVER)
    c = m.at(-20.5, -16); Xc = [0, 1.0] + [1.0 + 1.76 * k for k in range(1, 6)] + [10.75]; Yc = [0, 2.35, 2.95, 4.3]; c.put(sc.Grid(Xc, Yc, mat=FRAME, recess=.04, lit=.8, rows=[(0, 1), (1, 3)]), c.L / 2, 18.5); n = m.at(-18.3, -10.65); n.put(sc.Grid([0, 1.45, 2.9, 4.3], Yc, mat=FRAME, recess=.04, lit=.8, rows=[(0, 1), (1, 3)]), n.L / 2, 18.5)
    s = b.mass(rect(-20.52, y0 - .02, -14.6, y0 + .4), top=23.0, bottom=18.45, wall=FRAME, name='corner5'); [s[k].off() for k in 'NE']; s['W'].off(); s['S'].put(sc.Grid([0, 1.15, 3.5, 5.85], Yc, mat=FRAME, recess=.04, lit=.8, rows=[(0, 1), (1, 3)]), 2.96, 18.6); g.box(-20.7, -14.55, y0 - .14, y0 + .1, 22.86, 23.08, WHITE_)
    for k in ('N', 'E'): q = m[k]; sc.skin(b, q, sc.lines(q.L, pitch=3.5), [19.4, 21.3], SILVER)
    q = m.at(-10, y1); sc.skin(b, q, sc.lines(q.L, pitch=3.5), [19.4, 21.3], SILVER)
    m.roof('flat', parapet=.27, mat=WROOF, cope=WHITE_, t=.22, inner=WHITE_)
    # level 6: panels below, a shelf over them, blank metal above
    a = b.mass([(-7.3, 17.7), (-7.3, -16.0), (26.2, -16.0), (26.2, 23.7), (-4.0, 23.7), (-4.0, 17.7)], top=28.3, bottom=22.7, wall=LINE if lod == 0 else SILVER, name='level6'); a['E'].off(); w = a['W']; U = lambda y: 17.7 - y; pan = lambda i, j: {0: ('metal_panel_grey', '#a3a5ab'), 4: ('metal_panel_grey', '#a3a5ab')}.get(i, WHITE_)
    w.put(sc.Grid([0, 3.1, 9.7, 13.6, 20.3, 25.6], [0, 2.2], mat=WHITE_, mull=.16, recess=.1, reveal=SILVER, solid=pan), U(1.0), 22.95); g.box(U(13.9), U(-13.3), 25.55, 25.68, 0, .85, SILVER, F=w.F, skip='b'); sc.skin(b, w, sc.lines(w.L, pitch=6.7), [26.9], SILVER, v0=25.7); sc.skin(b, w, sc.lines(w.L, pitch=6.7), [], SILVER, v1=25.5)
    q = a['S']; q.put(sc.Grid(list(np.arange(0, 24.6, 1.75)), [0, 1.6], mat=FRAME, recess=.12, reveal=SILVER, lit=.5), 12.6, 23.85); q.put(sc.Grid([0, 1.1, 2.2], [0, 1.6, 3.2], mat=FRAME, recess=.1, lit=.5), q.L - 2.3, 23.6); g.box(.2, 25.4, 25.55, 25.68, 0, .85, SILVER, F=q.F, skip='b'); sc.skin(b, q, sc.lines(q.L, pitch=6.7), [26.9], SILVER); a.roof('flat', parapet=.18, mat=WROOF, cope=WHITE_, t=.2, inner=WHITE_)
    # penthouse
    h = b.mass(rect(-3.95, -13.8, 26.2, 23.72), top=30.0, bottom=28.0, wall=SILVER, name='penthouse'); h.roof('flat', parapet=.3, mat=WROOF, cope=WHITE_, t=.2, inner=WHITE_); q = b.mass(rect(-3.96, 17.6, 26.22, 23.74), top=28.2, bottom=22.9, wall=SILVER, name='north6'); [q[k].off() for k in 'S']; sc.skin(b, q['N'], sc.lines(q['N'].L, pitch=3.5), [25.4], SILVER) if lod == 0 else None
    e = b.mass(rect(.1, -13.4, 8.3, -5.2), top=32.75, bottom=29.7, wall=SILVER, name='liftbox'); e.roof('flat', parapet=.1, mat=WROOF, cope=WHITE_, t=.15, inner=WHITE_)
    sc.rail(b, [(-3.75, 23.4, 29.95), (-3.75, -5.4, 29.95)], 1.1); sc.rail(b, [(-23.6, -20.9, 18.6), (-23.6, 17.0, 18.6)], .75, mid=(.4,)); sc.rail(b, [(-3.75, 23.4, 29.95), (26, 23.4, 29.95)], 1.1)


# ------------------------------------------------------------------ atria
def atrium_north(b, lod):
    g = b.g; ys, yn = 16.0, 27.2; m = b.mass(rect(-27.62, ys, -9.7, yn), top=16.5, wall=LIME, name='atriumn'); [m[k].off() for k in 'EN']; w = m['W']; n = 8; X = list(np.linspace(0, yn - ys, n + 1)); Y = [4.4, 6.8, 9.15, 11.5, 13.8, 16.3]
    w.put(sc.Grid(X, Y, mull=.07, cap=.07, hcap=.1, mat=('aluminium', '#d5dad8'), recess=.06, frost=.8, per=4, rows=[(0, 2), (2, 5)], lit=.9), w.L / 2, Y[0]); s = m['S']; s.put(sc.Grid([0, 1.1], Y, mat=FRAME, recess=.05, frost=.6), .56, Y[0]); g.sweep([(-26.4, yn), (-27.62, yn), (-27.62, ys), (-26.4, ys)], [(0, 0), (.38, 0), (.38, .22), (-.5, .42), (-.5, 0)], WHITE_, z=16.3)
    # low pitched glass roof with a hipped west end, balustrade in front of it
    x0, x1, y0, y1, zr = -26.4, -9.7, 17.9, 27.0, 18.05; ym = (y0 + y1) / 2; A = (x0, y0, 17.4), (x1, y0, 17.4), (x1, ym, zr), (x0 + 4.2, ym, zr), (x0, y1, 17.4), (x1, y1, 17.4)
    g.prism(rect(-26.6, ys, x1, yn), 16.4, 17.35, WHITE_, top=False)
    for P, nr in (((A[0], A[1], A[2], A[3]), 13), ((A[5], A[4], A[3], A[2]), 13), ((A[4], A[0], A[3]), 7)): pane(b, P, nr)
    for i in range(9 if lod == 0 else 1): y = ys + .1 + (yn - ys - .2) * i / 8; g.box(-26.72, -26.66, y - .03, y + .03, 16.6, 17.75, FRAME, skip='d') if lod == 0 else None
    F = Frame.wall((-26.7, yn - .1), (-26.7, ys + .1)); g.plate(rect(0, 16.7, yn - ys - .2, 17.7), 0, .02, ('enamel_panel', '#8fb5ab'), F=F, back=True, bevel=0)
    # white roof over the rest of the link, glass strip along Baker
    R = [(-9.7, 17.75), (-4.72, 17.75), (-4.72, 23.8), (26.3, 23.8), (26.3, 8.9), (37.4, 8.9), (37.4, 39.3), (28.6, 39.3), (28.6, 29.6), (-9.7, 29.6)]; k = b.mass(R, top=18.62, bottom=11.3, wall=SILVER, name='link');
    for q in k.walls:
        if not (q.n[0] > .9 and q.p0[0] > 30): q.off()
    q = k.at(37.4, 25); q.put(sc.Grid(list(np.linspace(0, 28.8, 21)), [0, 2.4, 4.6], mat=FRAME, recess=.08, lit=.6), q.L / 2, 12.6); g.prism(R, 18.25, 18.4, WROOF); g.sweep([(37.4, 8.9), (37.4, 39.3)], [(0, 0), (.05, 0), (.05, .06), (-.3, .06), (-.3, -.3)], WHITE_, z=18.6)
    z0, z1 = 18.4, 19.75; ya, yb = 27.6, 29.65; g.box(-8.2, 26.0, ya - .05, ya + .05, z0, z0 + .7, WHITE_); pane(b, [(-8.2, ya, z0 + .7), (26.0, ya, z0 + .7), (26.0, yb, z1), (-8.2, yb, z1)], 23)
    for x in (-8.2, 26.0): g.face([(x, ya, z0), (x, yb, z0), (x, yb, z1), (x, ya, z0 + .7)], WHITE_, n=(-1 if x < 0 else 1, 0, 0))


def pane(b, P, n, mat=FRAME, frost=.25, lit=.5, rise=.05):
    """Glass roof slope from 3-D corners, eave first: panes with real bars at LOD0."""
    g = b.g; P = arr(P); d = unit(P[1] - P[0]); nn = unit(np.cross(P[1] - P[0], P[2] - P[0])); nn = nn if nn[2] > 0 else -nn; v = np.cross(nn, d); F = Frame(P[0], d, v) if np.cross(d, v) @ nn > 0 else Frame(P[0], -d, v); q = (P - F.o) @ F.A.T; R = ccw(q[:, :2]); x0, y0, x1, y1 = bbox(R)
    g.glass(R, 0, (x1 - x0, y1 - y0), F=F, org=(x0, y0), lights=(n, max(1, round((y1 - y0) / 2.4))), bar=.06 if b.lod else 0, frame=.06 if b.lod else 0, color=mat[1], frost=frost, lit=lit)
    if b.lod: return
    S = Polygon(R)
    for i in range(n + 1):
        c = S.intersection(shapely.geometry.LineString([(x0 + (x1 - x0) * i / n * .998 + .001, y0 - 1), (x0 + (x1 - x0) * i / n * .998 + .001, y1 + 1)]))
        if c.length > .05: (a0, b0), (a1, b1) = c.coords[0], c.coords[-1]; g.box(a0 - .03, a0 + .03, min(b0, b1), max(b0, b1), -.02, rise, mat, F=F, bevel=0, skip='d')
    k = max(1, round((y1 - y0) / 2.4))
    for j in range(k + 1):
        c = S.intersection(shapely.geometry.LineString([(x0 - 1, y0 + (y1 - y0) * j / k * .998 + .001), (x1 + 1, y0 + (y1 - y0) * j / k * .998 + .001)]))
        if c.length > .05: g.box(c.bounds[0], c.bounds[2], c.bounds[1] - .035, c.bounds[1] + .035, -.02, rise + .012, mat, F=F, bevel=0, skip='d')


def atrium_east(b, lod):
    g = b.g; x1, yn = 37.3, 8.9; m = b.mass(rect(XS, YS, x1, yn), top=31.5, bottom=3.5, wall=WHITE_, name='atriume'); m['E'].off(); roof = lambda x: 31.62 - (x - XS) * .155; rows = [4.6 + 2.32 * k for k in range(12)]
    w = m['W']; U = lambda y: yn - y; X = [U(-15.4)] + [U(-15.4) + .75 + 1.45 * k for k in range(6)] + [U(YS) - .52, U(YS) - .04]; w.put(sc.Grid(X, rows, mat=FRAME, mull=.065, cap=.06, recess=.05, lit=.7, per=3, rows=[(k, k + 1) for k in range(11)]), (X[0] + X[-1]) / 2, rows[0]); w.put(sc.Grid(list(np.linspace(0, 23.6, 17)), [0, 2.1], mat=FRAME, recess=.05), 11.9, 28.7) if 0 else None
    s = m['S']; s.top = [(0, roof(XS)), (s.L, roof(x1))]; n = 8; Xs = list(np.linspace(.05, s.L - .3, n + 1)); s.put(sc.Grid(Xs, rows[3:11], mat=FRAME, mull=.065, cap=.06, recess=.05, lit=.7), (Xs[0] + Xs[-1]) / 2, rows[3])
    k = m['N']; k.top = [(0, roof(x1)), (k.L, roof(XS))]; k.put(sc.Grid(list(np.linspace(.05, k.L - .1, n + 1)), rows[6:11], mat=FRAME, mull=.065, recess=.05, lit=.7), k.L / 2, rows[6]); w.top = [(0, 31.62), (w.L, 31.62)]
    P = [(x1 - 2.6, YS + .1, roof(x1 - 2.6)), (x1 - 2.6, yn - .1, roof(x1 - 2.6)), (XS + .15, yn - .1, roof(XS + .15)), (XS + .15, YS + .1, roof(XS + .15))]; pane(b, P, 24, ('aluminium', '#d5dad8'), .45); g.face([(x1, YS, roof(x1)), (x1, yn, roof(x1)), (x1 - 2.6, yn, roof(x1 - 2.6)), (x1 - 2.6, YS, roof(x1 - 2.6))], WHITE_, n=(0, 0, 1))
    g.box(XS - .07, XS + .25, YS - .07, yn + .07, 31.55, 31.8, WHITE_)
    for y in (YS, yn): s_ = -1 if y == YS else 1; F = Frame.wall((XS - .05, y), (x1, y)) if s_ < 0 else Frame.wall((x1, y), (XS - .05, y)); L = x1 - XS + .05; z = lambda u: roof(XS - .05 + u) if s_ < 0 else roof(x1 - u); g.plate(ccw([(0, z(0) - .06), (L, z(L) - .06), (L, z(L) + .16), (0, z(0) + .16)]), -.22, .07, WHITE_, F=F, back=True)
    g.box(XS - .06, XS + .2, YS - .06, YS + .2, 4.1, 31.6, WHITE_, skip='du'); g.box(x1 - .35, x1, YS - .05, YS + .25, 11.9, roof(x1), WHITE_, skip='du')
    # lower link to Rockefeller, its skylight and the porch on the plaza
    d = b.mass(rect(XS, -36.6, x1, YS + .02), top=11.95, bottom=3.5, wall=WHITE_, name='linksouth'); [d[q].off() for q in 'NES']; w = d['W']; n = 11; w.put(sc.Grid(list(np.linspace(.12, w.L - .1, n + 1)), [4.14, 6.8, 7.6, 8.95, 11.1, 11.75], mat=FRAME, recess=.05, lit=.8, rows=[(0, 2), (3, 5)], solid=lambda i, j: GREEN_ if j == 2 else None), w.L / 2, 4.14); [doors(b, w, u, 4.14, 2) for u in (9.6,)]
    g.prism(rect(XS + .15, -36.6, x1, YS), 11.7, 11.88, WROOF); g.sweep([(XS, YS), (XS, -36.6)], [(0, 0), (.08, 0), (.08, .14), (-.25, .14), (-.25, -.1)], WHITE_, z=11.86); g.box(32.4, 35.6, -36.4, YS - .3, 11.85, 12.6, WHITE_, skip='d'); pane(b, [(35.5, -36.3, 12.62), (35.5, YS - .4, 12.62), (32.5, YS - .4, 13.05), (32.5, -36.3, 13.05)], 14)
    vest(b, 21.6, XS + .02, -30.45, -24.7, 8.4, lod, 'P')


# ------------------------------------------------------------------ plaza, planters, stair, guard house, pavilion, sign
def plaza(b, lod):
    g = b.g; Z = 4.12; gz = b.ground; ring = [(-18.7, -31.3), (18.0, -31.3), (18.0, -41.0), (XS + .1, -41.0), (XS + .1, -20.4), (-18.7, -20.4)]; g.prism(ring, Z - .3, Z, PAVE); b.walk(ring, Z, 'concrete')
    if lod == 0:   # darker bands in the paving
        for x in (-11.5, -4.4, 2.7, 9.8, 16.9): g.box(x - .33, x + .33, -31.2, -21.6, Z, Z + .004, ('concrete_smooth', (.62, .6, .57)), skip='dlrfb', bevel=0)
        g.box(-18.6, 24.8, -24.95, -24.5, Z, Z + .003, ('concrete_smooth', (.62, .6, .57)), skip='dlrfb', bevel=0)
    # south wall and planted strip
    lo = gz(0, -37) - .5; g.prism([(-19.6, -35.4), (12.2, -35.4), (12.2, -34.9), (-19.6, -34.9)], lo, 5.1, LIME, top=False); g.prism(rect(-19.65, -35.45, 12.25, -34.85), 5.1, 5.22, CAP, bottom=True); g.box(-19.1, 12.2, -34.9, -31.75, 4.2, 4.98, 'mulch', skip='db'); g.prism(rect(-19.1, -31.75, 12.2, -31.3), Z - .2, 5.02, LIME, top=False); g.prism(rect(-19.15, -31.8, 12.2, -31.25), 5.02, 5.14, CAP, bottom=True); g.prism(rect(-19.6, -35.4, -19.1, -31.3), -1, 5.1, LIME, top=False); g.prism(rect(-19.65, -35.4, -19.05, -31.25), 5.1, 5.22, CAP, bottom=True); g.prism(rect(12.0, -41.0, 12.5, -35), lo, 5.1, LIME) if 0 else None; b.solid(rect(-19.6, -35.4, 12.2, -31.3), lo, 5.2)
    for x0, x1 in ((-13.6, -8.7), (-4.9, -1.35)):   # planters
        y0, y1 = -29.65, -24.95; g.prism(poly(rect(x0, y0, x1, y1)).difference(poly(rect(x0 + .5, y0 + .5, x1 - .5, y1 - .5))), Z - .05, 4.95, LIME, top=False, corner=.01); g.prism(poly(rect(x0 - .03, y0 - .03, x1 + .03, y1 + .03)).difference(poly(rect(x0 + .53, y0 + .53, x1 - .53, y1 - .53))), 4.95, 5.07, CAP, bottom=True, bevel=.01); g.box(x0 + .4, x1 - .4, y0 + .4, y1 - .4, 4.4, 4.9, 'grass_rough', skip='db'); b.solid(rect(x0, y0, x1, y1), Z, 5.07)
    g.box(-17.2, -15.0, -26.3, -25.75, Z + .38, Z + .5, CAP); [g.box(x - .2, x + .2, -26.22, -25.83, Z, Z + .38, CAP, skip='du') for x in (-16.8, -15.4)]
    # stair from the west walk
    x0, x1 = -26.55, -18.7; z0 = gz(-27.2, -22.5); n = 26; b.steps(Frame((x1, -22.45, Z), (0, -1, 0), (1, 0, 0)), 1.85, n, (Z - z0) / n, (x1 - x0) / n, CAP)
    if lod < 2: b.railing([(x1 + .5, -21.75, Z), (x1, -21.75, Z), (x0, -21.75, z0), (x0 - .4, -21.75, z0)], h=.95, step=0, rails=(), post=1.3, mat=('metal_dark', (.9, .9, .9))); b.railing([(x1 + .5, -23.2, Z), (x1, -23.2, Z), (x0, -23.2, z0), (x0 - .4, -23.2, z0)], h=.95, step=0, rails=(), post=1.3, mat=('metal_dark', (.9, .9, .9)))
    # guard house: limestone over bluestone, a window round the south-west corner
    h = b.mass(rect(-26.05, -33.2, -20.2, -23.45), top=3.75, wall=LIME, name='guard'); h.roof('flat', parapet=.42, mat=PAVE, cope='limestone_smooth', t=.3, inner=LIME); w = h['W']; w.put(sc.Grid([0, .5], [0, 2.3], mat='metal_dark', recess=.25), 3.55, .3); g.plate(rect(.03, -.5, 3.2, 2.45), -.02, .04, RUB, F=w.F, bevel=.02); w.put(sc.Grid([0, 1.35, 2.7], [0, 1.6], mat=('aluminium', '#b9bcbf'), recess=.12, solid=lambda i, j: ('metal_panel_light', '#c9ccd2') if i == 1 else None, lit=.6), w.L - 1.45, .85); s = h['S']; s.put(sc.Grid([0, .9], [0, 1.6], mat=('aluminium', '#b9bcbf'), recess=.12, lit=.6), .65, .85); g.plate(rect(1.2, -.5, 3.4, 2.45), -.02, .04, RUB, F=s.F, bevel=.02); s.put(door(1.0, 2.2, style='flush', leaf_mat=('paint_smooth', '#d9d2c0'), frame=('paint_smooth', '#d9d2c0')), 4.3, gz(-21.7, -33.9) + .05); w.text('245 FEENEY WAY', 1.6, 2.78, .2, mat=('metal_dark', (1.2, 1.2, 1.2)), font='sans', raised=.03)
    g.prism(rect(-20.25, -23.75, -18.7, -23.45), z0 - .4, 4.95, LIME); g.prism(rect(-20.4, -31.4, -18.7, -23.7), 0, Z - .02, LIME, top=False); g.prism(rect(-20.4, -31.4, -18.6, -23.7), Z - .1, Z, PAVE); sc.rail(b, [(-25.9, -33.0, 3.75), (-25.9, -23.6, 3.75)], .45, mid=()); b.walk(rect(-26, -33.1, -20.2, -23.6), 3.33, 'concrete')
    if lod == 0:
        for k in range(5): u = 1.0 + k * 1.35; z = z0 + (Z - z0) * (u / 7.85) + .55; g.box(-26.05 + u, -26.05 + u + .2, -23.46, -23.41, z, z + .1, ('paint_smooth', '#ffe9b8'), bevel=0); b.lamp(-26.0 + u, -23.3, z, .3)
    # round pavilion
    C = circle(14.9, -35.2, 2.75, [40, 16, 10][lod]); p = b.mass(C, top=7.9, bottom=-.3, wall=LIME, name='pavilion', smooth=True); g.prism(circle(14.9, -35.2, 3.1, [48, 18, 10][lod]), 7.9, 8.25, WHITE_, bottom=True, smooth=20); g.lathe([(3.0, 8.25), (.3, 8.62), (0, 8.62)], WROOF, Frame((14.9, -35.2, 0)), seg_=[48, 18, 10][lod], bevel=0, smooth=60)
    if lod < 2:
        g.lathe([(2.79, 5.3), (2.79, 7.7)], ('spandrel_glass', '#5f7f78'), Frame((14.9, -35.2, 0)), seg_=[40, 16][lod], bevel=0)
        for i in range(20 if lod == 0 else 0): a = TAU_ * i / 20; g.box(2.76, 2.86, -.03, .03, 5.3, 7.75, FRAME, F=Frame((14.9, -35.2, 0)).turn(math.degrees(a)), skip='ud')
    # stone sign with a glass top on the lawn
    x, y = -32.2, -9.6; z = gz(x, y); S = [rect(-1.35, -1.85, 1.35, 1.85), rect(-.95, -1.4, .95, 1.4)]; g.skin([[(x + p[0], y + p[1], zz) for p in densify(q)] for q, zz in ((S[0], z - .3), (S[1], z + 1.75))], ('limestone_ashlar', (1, .97, .9)), closed=True, w=.4) if 0 else taper(b, x, y, z)


TAU_ = 2 * math.pi


def taper(b, x, y, z, a=(1.35, 1.85), c=(.98, 1.42), h=1.8):
    g = b.g; P = [arr([(sx * q[0] + x, sy * q[1] + y, zz) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) for q, zz in ((a, z - .3), (c, z + h))]
    for i in range(4): j = (i + 1) % 4; g.face([P[0][i], P[0][j], P[1][j], P[1][i]], 'limestone_panel', w=.35)
    g.box(x - c[0] - .04, x + c[0] + .04, y - c[1] - .04, y + c[1] + .04, z + h, z + h + .1, ('aluminium', '#cfd6d2')); g.box(x - c[0] + .05, x + c[0] - .05, y - c[1] + .05, y + c[1] - .05, z + h + .1, z + h + .42, ('enamel_panel', '#9cc4bd')); b.solid(rect(x - 1.35, y - 1.85, x + 1.35, y + 1.85), z, z + h)
    F = Frame((x - 1.17, y, z + 1.05), (0, -1, 0), (.19, 0, 1)); b.letters(F.at(0, .2, .02), 'PHYSICAL', .2, mat=('metal_dark', (1, 1, 1)), font='sans', raised=.02); b.letters(F.at(0, -.12, .02), 'SCIENCES', .2, mat=('metal_dark', (1, 1, 1)), font='sans', raised=.02)


# ------------------------------------------------------------------ roof machinery
def plant(b, lod):
    g = b.g; z = 29.7; W = WHITE_
    for y in (4.6, -1.9, -8.6):   # exhaust sets: fan with nozzle, silver duct, flared box at the atrium wall
        g.box(15.6, 18.0, y - .95, y + .95, z, z + 2.2, W); sc.stack(b, 16.8, y, z + 2.2, .62, 3.0, W, 'fan')
        if lod < 2:
            t = np.linspace(0, 1, 7 if lod == 0 else 3); g.tube([(17.9 + 4.4 * q, y, z + 1.55 + .75 * math.sin(math.pi * min(1, q * 1.15))) for q in t], .72, sc.STEEL, n=14 if lod == 0 else 6)
            if lod == 0: [g.tube([(17.9 + 4.4 * q - .04, y, z + 1.55 + .75 * math.sin(math.pi * min(1, q * 1.15))), (17.9 + 4.4 * q + .04, y, z + 1.55 + .75 * math.sin(math.pi * min(1, q * 1.15)))], .77, sc.STEEL, n=14) for q in (.15, .32, .5, .68, .85)]
        R = [(22.2, y - .8), (25.0, y - 2.3), (25.0, y + 2.3), (22.2, y + .8)]; g.prism(R, z, z + 1.75, W)
    for x, y in ((14.9, 20.3), (14.9, 17.6), (19.4, 20.3), (19.4, 17.6)): sc.stack(b, x, y, z, .56, 6.9)
    if lod < 2: g.box(14.3, 20.0, 17.0, 20.9, z, z + .5, 'metal_dark', skip='d'); [g.box(14.4, 19.9, y - .05, y + .05, z + 3.6, z + 3.7, sc.STEEL) for y in (17.0, 20.9)]
    sc.stack(b, 20.9, 12.6, z, .2, 5.6, ('metal_dark', (.9, .9, .9))); g.box(10.2, 13.6, 11.6, 14.6, z, z + .75, W, skip='d'); g.box(8.6, 11.4, -5.6, -3.6, z, z + .7, W, skip='d')
    for y in (9.5, 7.2): g.lathe([(.9, 18.35), (.9, 18.9), (.6, 19.05), (0, 19.05)], W, Frame((-9.8 if y < 0 else -13.2, y, 4.5)), seg_=[18, 8, 5][lod], bevel=0)
    [sc.stack(b, x, y, 18.35, .13, .5, sc.STEEL, band=False) for x, y in ((-25.3, 9.9), (-25.3, -6.1), (31.5, 24.9), (0.5, 25.6), (14, 25.6))]
