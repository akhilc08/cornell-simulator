"""White Hall, 1866 to 1869, Wilcox and Porter. The twin of Morrill Hall at the north end of the row.

Same plan and count as Morrill (see there): 7 + 7 + 7 openings a floor on both long sides, 3 doors a side, 17 dormers a side, 2 at each end.
What is different here, from photographs
  South       no annexes: 2 windows a floor on 3 floors, 2 basement windows, one downpipe that turns west near the ground, a railed ramp round the corner.
  North       2 windows on the ground and first floor; on the top floor one wide wooden studio window of 4 sashes under the cornice (quad photograph 4818).
  Dormers     the small ones are little arched windows with ears, not circles.
  Levels      floors 0.05 to 0.2 m lower than Morrill, cornice 0.1 m higher (lidar).
  Colour      paler cream woodwork, more even grey-olive stone, side stairs with light granite blocks and iron rails.
  Letters     WHITE HALL over the west door and, on the east, over the first triple of the north part. A lantern on a bracket at the east door, a small lamp at the west door.
  Roof        a glass monitor on the ridge, 14 flat roof lights, 2 chimneys (21.6). No air conditioners.
Guessed: basement windows of the north end (hidden by a fence), exact sizes of the roof lights."""
from kit import *
from kit_ext import stone_row_a as sr

INFO = dict(slug='white-hall', name='White Hall', osm=[155290560], year=1869, old=True, landmark=True, rotation=-87.72, eye='17,3,7.4,-3,5', corner='se', sun=[215, 32])
Z = dict(b0=.3, b1=1.45, wt=1.78, d=1.79, g0=2.33, g1=4.66, f0=6.2, f1=8.56, s0=9.98, s1=12.2, top=14.16, curb=16.46)
CREAM = ('paint_smooth', '#d6c79c'); TRIM = ('sandstone_buff_smooth', (1.02, 1.12, 1.3)); GRAN = ('granite_grey', (1.12, 1.12, 1.14))


def build(b):
    t = sr.Twins(b, (.03, -.19), Z, cream=CREAM, trim=TRIM, wall=(.85, .87, .8), wall_mid=(.8, .81, .79), small='arched', seed=8, slate=[(.5, .54, .57), (.46, .5, .53), (.55, .59, .6), (.5, .54, .5)])
    t.fronts(); t.end(t.sp, 'S'); t.end(t.np, 'N', floors='gf'); n = t.np['N']; n.put(Studio(5.0, 2.78), n.L / 2 - .1, Z['s0'])
    t.stonework(); t.roof(); t.dormers(); t.chimneys(top=21.6); t.pipes(); q = t.sp['S']; sr.pipe(b, q, q.L / 2 - .15, Z['top'] - .95, r=.07, kink=(2.55, q.L / 2 - 4.9)); sr.pipe(b, n, n.L / 2 + .2, Z['top'] - .95, r=.06, kink=(2.5, n.L / 2 + 3.2)); doors(b, t); roofs(b, t); ramp(b, t)
    w = t.mid['W']; white = ('paint_smooth', '#e9e7e0'); w.text('WHITE HALL', w.L / 2 + .02, 5.83, h=.26, font='sans', mat=white, raised=.03, out=.075); w.text('123', w.L / 2 + 1.95, 4.05, h=.17, font='sans', mat=white, raised=.02, out=.075); e = t.np['E']; e.text('WHITE HALL', e.L / 2 - 4.0, 5.7, h=.27, font='sans', mat=white, raised=.03, out=.075)


class Studio(sr.RowWindow):
    """Four sashes in one wooden frame."""
    def __init__(s, w, h): super().__init__(w, h, 'flat', recess=.1)
    def fill(s, g, lod):
        w, h = s.w, s.h; c = g.sty['frame']; z = -.1; p = w / 4; o = [rect(-w / 2 + p * i + .16, .1, -w / 2 + p * (i + 1) - .16, h - .52) for i in range(4)]
        if lod == 2: g.glass(rect(-w / 2, 0, w / 2, h - .4), .03, (w, h), lights=(4, 1), bar=.3, frame=.12, color=rgb(c[1])); g.plate(rect(-w / 2, h - .4, w / 2, h), 0, .03, c, sides=False, bevel=0); return
        g.plate(poly(rect(-w / 2, 0, w / 2, h)).difference(MultiPolygon([poly(q) for q in o])), z - .1, z, c, bevel=.012 if lod == 0 else 0)
        for q in o:
            x0, y0, x1, y1 = bbox(q)
            if lod: g.glass(q, z - .05, (x1 - x0, y1 - y0), org=(x0, y0), lights=(2, 4), bar=.03, frame=.05, color=rgb(sr.SASH[1])); continue
            F = Frame(((x0 + x1) / 2, 0, 0)); k = g.panes; H = Geo(g.lod, int(g.rng.integers(1 << 30)), g.base, g.bevel); H.sty = g.sty; H.default = g.default; sr.sashes(H, q - [(x0 + x1) / 2, 0], z - .04, 2, 2, sr.SASH, (x1 - x0, y1 - y0)); g.merge(H, F); g.plate(rect(x0 - .06, y1 + .1, x1 + .06, h - .1), z, z + .018, c, bevel=.008)
        if lod == 0: g.sweep([(-w / 2 - .02, 0), (w / 2 + .02, 0)], [(0, 0), (.05, .0), (.06, .04), (.12, .07), (.14, .08), (.14, .12), (0, .14)], c, F=sr.UP.at(0, 0, h - .46) * Frame((0, .1, 0))); g.box(-w / 2 - .05, w / 2 + .05, -.02, .07, z - .05, .09, c, bevel=.012)
from shapely.geometry import MultiPolygon


def doors(b, t):
    lime = ('limestone_smooth', (.9, .97, 1.1)); tread = ('granite_grey', (.42, .43, .46))
    for side in 'EW':
        w = t.mid[side]; sr.grand_stair(b, w, w.L / 2, Z['d'], stone_=lime, wallm=('bluestone_smooth', (.7, .74, .76)), tread=tread, rail=False)
        for m in (t.sp, t.np): q = m[side]; sr.block_stair(b, q, q.L / 2, Z['d'], stone_=GRAN, pale=GRAN, tread=tread, rail=True); sr.walllamp(b, q.F.at(q.L / 2 + 1.35, 4.35))
    e = t.mid['E']; sr.lantern(b, e.F.at(e.L / 2 + .02, 5.3, .1), 1.15, .62); w = t.mid['W']; sr.walllamp(b, w.F.at(w.L / 2 + 1.55, 4.35))
    if b.lod == 0: p = b.part(); p.plate(rect(-.62, 0, .62, .36), -.02, .05, lime, bevel=.012); b.g.merge(p, e.F.at(e.L / 2, 5.62)); [m.text('1868', m.L / 2, 5.2, h=.12, font='text', mat=b.sty['trim'], out=.085, raised=.01) for m in (w,)]


def roofs(b, t):
    if b.lod == 2: return
    g = b.g; k = math.degrees(math.atan(math.tan(rad(18.9)))); dk = ('metal_dark', (.8, .8, .85))
    def light(x, y, w=1.0, h=.85):
        s = 1 if x > 0 else -1; F = Frame((t.c[0] + x, t.c[1] + y, t.rz(x, y)), (0, s, 0), (-s * math.cos(rad(k)), 0, math.sin(rad(k)))); g.box(-w / 2, w / 2, -h / 2, h / 2, -.05, .12, dk, F=F, bevel=.01, skip='d'); g.glass(rect(-w / 2 + .07, -h / 2 + .07, w / 2 - .07, h / 2 - .07), .123, (w - .14, h - .14), F=F, org=(-w / 2 + .07, -h / 2 + .07), lit=.4)
    for x, y in ((-4.8, 9.6), (4.3, 9.8), (-5.0, 6.2), (4.8, 6.5), (-4.8, 1.9), (-4.6, -3.6), (5.0, -3.3), (-4.8, -7.9), (5.0, -7.5), (-4.0, -11.2), (5.6, -10.2), (-.9, 6.1), (-.6, -7.8), (-.7, -12.9)): light(x, y)
    z = t.rz(1.35, -.6); F = Frame((t.c[0] + .3, t.c[1] - .6, z)); a, c = 1.5, 2.0; g.box(-a - .5, a + .5, -c - .4, c + .4, -.5, .22, dk, F=F, bevel=.02, skip='d'); g.box(-a, a, -c, c, .2, .5, dk, F=F, bevel=.02, skip='d')
    for s in (-1, 1): G = Frame(F.p((s * a, 0, .5)), (0, s, 0), (-s * .92, 0, .39)); g.glass(rect(-c + .06, .05, c - .06, a / .92), .0, (2 * c, a), F=G, lights=(4, 1), org=(-c, 0), lit=.5); [g.box(q - .03, q + .03, 0, a / .92, -.02, .03, dk, F=G, bevel=.004) for q in np.linspace(-c, c, 5)]
    al = ('aluminium', '#b5b7b7')
    for x, y in ((4.85, 20.5), (3.6, -21.9), (6.0, -21.2)): g.box(-.5, .5, -.45, .45, -.3, .45, al, F=Frame((t.c[0] + x, t.c[1] + y, t.rz(x, y))), bevel=.03)
    for x, y in ((-4.4, 17.2), (-2.8, -19.0)): g.lathe([(.26, -.3), (.26, .75), (.42, .78), (.42, 1.0), (.25, 1.12), (0, 1.14)], al, Frame((t.c[0] + x, t.c[1] + y, t.rz(x, y))), seg_=18)


def ramp(b, t):
    """Concrete ramp with an iron rail round the south-east corner to the basement side door."""
    x0, x1, y = t.c[0] - 2.5, t.c[0] + t.xp + 1.9, t.c[1] - t.yp - 1.15; g = b.g; h = b.ground(x1, y); P = [(x0, y, b.ground(x0, y) + .12), (x1, y, h + .5), (x1, y + 4.6, h + .62)]
    if b.lod < 2: b.railing(P, h=.95, step=0, post=1.8, r=.024, rails=(.5,)); [g.prism(rect(a[0] - .1, a[1] - .12, c[0] + .1, c[1] + .12) if a[1] == c[1] else rect(a[0] - .12, a[1] - .1, a[0] + .12, c[1] + .1), min(b.ground(*a[:2]), b.ground(*c[:2])) - .5, a[2] * .5 + c[2] * .5 - .04, 'concrete_walk', bevel=.015) for a, c in zip(P[:-1], P[1:])]
