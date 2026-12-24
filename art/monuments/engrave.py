"""Inscriptions and carved ornament as one distance-field atlas: gen/monuments/engraved.png + engraved.json. Forge: $GEO art/monuments/engrave.py
White's west face is laid out from the rectified photograph (every line's place, height and width); the ornament is redrawn, no pixels are used.
Lettering: Goudy Bookletter 1911 (OFL), the revival of Kennerley, which is what the plinth's letters look like. White and gate also in V-for-U."""
import json, math, os, subprocess, sys, time
import numpy as np, cv2, shapely
from shapely.geometry import Polygon as Pg, LineString, Point, MultiPolygon
from shapely.affinity import rotate, scale, translate
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path[:0] = [os.path.join(ROOT, 'art'), HERE]
from kit import Frame, Building, arr, unit, rad
import inspect, kit.parts as _parts
# The kit's reader takes every outline that starts inside another for a hole. Cinzel draws the lower arm of E and L as an overlapping outline, so that arm was punched out.
# Here the direction of the outline decides: a hole runs the other way round.
_ns = dict(vars(_parts)); exec(inspect.getsource(_parts.glyphs).replace('if g.contains(q.representative_point()) else', 'if area(r) * max((area(i) for i in R), key=abs) < 0 else'), _ns); glyphs = _ns['glyphs']
GEN = os.path.join(ROOT, 'web/public/gen/monuments'); GOUDY = os.path.join(HERE, 'fonts/GoudyBookletter1911.ttf'); RANGE = 16          # atlas pixels over which the distance runs from 0 to 1
r = np.random.default_rng(1915); ITEMS = []


def line(text, x, y, h, width=None, font=GOUDY, track=.07, weight=0):
    """One line of capitals, cap height h, middle at x, y. width: letters are drawn narrower or wider to fill it, as the carver did."""
    if text.isdigit() and font == GOUDY: font, track, weight = 'serif', .05, weight - .0002                                      # lining figures
    P, w = glyphs(text, h, font, track); g = shapely.unary_union(P); g = scale(g, width / w, 1, origin=(0, 0)) if width else g; g = g.buffer(weight) if weight else g; return translate(g, x, y)


def lobe(L, w, bend=0):
    t = np.linspace(0, 1, 14); s = np.sin(np.pi * t ** .72) ** .9 * w / 2; c = bend * L * np.sin(np.pi * t) * .5; return Pg(np.concatenate([np.stack([t * L, c + s], 1), np.stack([t * L, c - s], 1)[-2:0:-1]])).buffer(0)


def leaf(L, lobes=3):
    """Three-lobed leaf from its stalk, veins left standing."""
    A = [(0, 1.0, .46, 0)] + ([(50, .78, .44, .12), (-50, .78, .44, -.12)] if lobes == 3 else []); g, v = [], []
    for a, l, w, b in A: l = l * L * r.uniform(.92, 1.08); g.append(rotate(lobe(l, w * L, b), a, origin=(0, 0))); v.append(rotate(LineString([(l * .10, 0), (l * .55, b * l * .45), (l * .93, 0)]), a, origin=(0, 0)).buffer(.00055 + .00001 * L))
    return shapely.unary_union(g).difference(shapely.unary_union(v))


def vine(H, T=.092, A=.024, w0=.118):
    """The border: a rose, then a stem swinging from side to side with a leaf in every bend and berries outside it."""
    parts = []; top = H - .078; R = .056
    for k in range(5): parts.append(rotate(translate(scale(Point(0, 0).buffer(.0245, 12), 1, 1.12), 0, .0315), 72 * k + 12, origin=(0, 0)))
    rose = shapely.unary_union(parts).difference(Point(0, 0).buffer(.0262)); rose = rose.difference(shapely.unary_union([rotate(LineString([(0, .024), (0, .062)]), 72 * k + 48, origin=(0, 0)).buffer(.0009) for k in range(5)]))
    inner = shapely.unary_union([rotate(translate(Point(0, 0).buffer(.0105, 10), 0, .0142), 72 * k + 48, origin=(0, 0)) for k in range(5)]).difference(Point(0, 0).buffer(.0075)).difference(shapely.unary_union([rotate(LineString([(0, .006), (0, .026)]), 72 * k + 12, origin=(0, 0)).buffer(.0007) for k in range(5)]))
    sep = shapely.unary_union([rotate(translate(Pg([(-.006, 0), (.006, 0), (0, .016)]), 0, .052), 72 * k + 48, origin=(0, 0)) for k in range(5)]); out = [translate(shapely.unary_union([rose, inner, Point(0, 0).buffer(.0055), sep.difference(rose.buffer(.001))]), 0, top)]
    y1 = top - R - .002; n = int((y1 - .02) / T); T = (y1 - .012) / n; ys = np.linspace(0, y1 - .012, 40 * n); f = lambda s: A * math.sin(math.pi * s / T); out.append(LineString([(f(s), y1 - s) for s in ys]).buffer(.0021))
    for i in range(n):
        s = (i + .5) * T; d = 1 if i % 2 == 0 else -1; x = d * A; y = y1 - s                                                                        # the stem bulges to side d here
        a = 270 - d * r.uniform(14, 34); bx, by = f(s - .30 * T), y1 - (s - .30 * T); L = .066 * r.uniform(.94, 1.06); q = (-d * .017, by - .010); out.append(LineString([(f(s - .42 * T), y1 - s + .42 * T), (bx - d * .010, by + .004), q]).buffer(.0013)); out.append(translate(rotate(leaf(L), a, origin=(0, 0)), *q))
        for e, a2 in ((.18, 205), (.40, 250)): q = (x + d * .004, y - e * T + .012); out.append(translate(rotate(leaf(.036 * r.uniform(.9, 1.1), 1), a2 if d < 0 else 540 - a2, origin=(0, 0)), *q))
        o = (f(s - .06 * T), y + .06 * T)
        for ang, l in ((62, .027), (28, .030), (92, .023)):                                                                                           # three berries on hair-thin stalks
            t = rad(ang if d > 0 else 180 - ang); p = (o[0] + l * math.cos(t) * .78, o[1] + l * math.sin(t)); out.append(LineString([o, ((o[0] + p[0]) / 2 + .002 * d, (o[1] + p[1]) / 2), p]).buffer(.0008)); out.append(Point(p).buffer(.0052, 8))
    g = shapely.unary_union([q.buffer(0) for q in out]); return g.intersection(shapely.box(-w0 / 2 - .012, .004, w0 / 2 + .012, H))


def add(id, g, w, h, F, s, depth, ink, **k):
    """g in metres with its origin at the lower left of a w x h panel; F is the frame of that corner in campus metres."""
    a, b, c, d = g.bounds; p = .008; a, b, c, d = max(0, a - p), max(0, b - p), min(w, c + p), min(h, d + p); W, H = int(math.ceil((c - a) * s)), int(math.ceil((d - b) * s)); ss = 4; im = np.zeros((H * ss, W * ss), np.uint8)
    for q in (g.geoms if hasattr(g, 'geoms') else [g]):
        if q.is_empty or q.geom_type != 'Polygon': continue
        f = lambda R: np.round(np.stack([(arr(R)[:, 0] - a) * s * ss, (d - arr(R)[:, 1]) * s * ss], 1) * 16).astype(np.int32); m = np.zeros_like(im); cv2.fillPoly(m, [f(q.exterior.coords)] + [f(i.coords) for i in q.interiors], 255, shift=4); im |= m
    i = cv2.distanceTransform((im > 0).astype(np.uint8), cv2.DIST_L2, 5) - cv2.distanceTransform((im == 0).astype(np.uint8), cv2.DIST_L2, 5); i = cv2.resize(i, (W, H), interpolation=cv2.INTER_AREA) / ss; ITEMS.append(dict(id=id, im=np.clip(i / RANGE + .5, 0, 1), F=F, a=a, b=b, w=c - a, h=d - b, depth=depth, ink=ink, k=k))


def world(piece, F):
    """Frame in a piece's own axes -> campus metres."""
    import importlib; m = importlib.import_module(piece); b = Building(piece, 0, dict(m.INFO), measure=dict(footprint=[])); o = b.world(F.o); G = Frame(); G.o = arr(o); G.A = np.stack([b.world(F.o + v) - o for v in F.A]); return G


def main():
    # --- White: photograph at 900 px/m, face 1.4584 m wide there, 1.430 m on the lidar's scale
    import white as wh
    k = 1.430 / 1.4584 / 900; W, H = 2 * wh.HY, wh.Z['top'] - wh.Z['die']; F = world('white', Frame((-wh.HX, wh.HY, wh.Z['die']), (0, -1, 0), (0, 0, 1))); y = lambda a, b: H - ((a + b) / 2 - 60) * k; T = []
    for t, x0, x1, a, b in (('ANDREW DICKSON WHITE', 180, 1135, 95, 155), ('1832', 400, 515, 230, 277), ('1918', 785, 907, 230, 277), ('FRIEND AND COVNSELLOR', 308, 988, 333, 373), ('OF', 632, 680, 403, 427), ('EZRA CORNELL', 390, 935, 452, 507), ('AND WITH HIM ASSOCIATED IN THE FOVNDING', 250, 1050, 567, 593),
                            ('OF THE CORNELL VNIVERSITY', 383, 920, 627, 653), ('ITS FIRST PRESIDENT', 350, 706, 688, 714), ('1865', 734, 806, 688, 714), ('1885', 886, 962, 688, 714), ('AND FOR FIFTY YEARS A MEMBER', 360, 947, 752, 777), ('OF ITS GOVERNING BOARD', 407, 905, 813, 838)): T.append(line(t, (x0 + x1) / 2 * k, y(a, b), (b - a) * k, (x1 - x0) * k, weight=.0009 if b - a < 35 else .0006))
    for x0, x1, yy in ((617, 700, 253), (832, 868, 702)): T.append(shapely.box(x0 * k, H - (yy - 60) * k - .0021, x1 * k, H - (yy - 60) * k + .0021))
    fr = LineString([(192 * k, .03), (192 * k, H - 123 * k), (1117 * k, H - 123 * k), (1117 * k, .03), (192 * k, .03)]).buffer(.0008, join_style=2); add('white-text', shapely.unary_union(T + [fr]), W, H, F, 1200, 2.6, (.026, .024, .020, .95))
    for n, x in (('l', .1035), ('r', W - .1065)): add(f'white-vine-{n}', translate(vine(H - .02), x, .006), W, H, F, 1150, 2.8, (.024, .029, .023, .92))
    # --- Ezra Cornell: wide capitals on the upper course
    import ezra as ez
    F = world('ezra', Frame((ez.HX - .025, -ez.HY + .025, ez.Z['course']), (0, 1, 0), (0, 0, 1))); W, H = 2 * (ez.HY - .025), ez.Z['top'] - ez.Z['course'];
    # Raised bronze letters, each where data/refs/_places/statues/photos/02 has it (crop 1800 px wide; course joint at 433 px, 1.237 mm a pixel by the height of the course, middle of the block at 926 px)
    q = 1.237e-3; X = lambda p: W / 2 + (p - 926) * q; put = lambda t, y0, y1: shapely.unary_union([line(c, X((l + e) / 2), (433 - (y0 + y1) / 2) * q, (y1 - y0) * q, (e - l) * q, 'bold', weight=k) for c, l, e, k in t])
    name = [(c, l, e, .0016) for c, l, e in (('E', 185, 250), ('Z', 320, 382), ('R', 462, 540), ('A', 577, 665), ('C', 815, 880), ('O', 953, 1027), ('R', 1103, 1184), ('N', 1240, 1306), ('E', 1383, 1448), ('L', 1512, 1570), ('L', 1632, 1692))]
    wide = dict(M=38, D=28, C=26, V=30, I=11, L=24, X=30); years = [(c, m - wide[c] / 2, m + wide[c] / 2, .0013) for c, m in zip('MDCCCVIIMDCCCLXXIV', (211, 298, 382, 460, 541, 624, 699, 770, 933, 1022, 1102, 1186, 1267, 1353, 1432, 1510, 1586, 1670))]
    add('ezra-name', put(name, 268, 338), W, H, F, 1000, 5, (.024, .038, .034, .97), raised=True); add('ezra-dates', shapely.unary_union([put(years, 363, 393), shapely.box(X(843), (433 - 380) * q, X(859), (433 - 376) * q)]), W, H, F, 1000, 3, (.024, .037, .032, .97), raised=True)
    # --- Sundial: south face of the tapered pillar
    import sundial as sd
    s = (sd.T1 + .02 - sd.T0) / (sd.H + .2); z0 = .42; hw = sd.T0 + s * (sd.H - z0); F = world('sundial', Frame((-hw, -hw, z0), (1, 0, 0), (0, s, 1))); W, H = 2 * hw, .62; T = [line(t, W / 2, H - .045 - i * .062 - (.03 if i > 2 else 0), .030 if i in (1, 2) else .023, None, 'serif', .10) for i, t in enumerate(('THE', 'JOSEPH N. PEW, JR.', 'SUNDIAL', 'DESIGNED AND ERECTED', 'IN MEMORY OF HIS', 'LOYALTY TO ENGINEERING', 'AT CORNELL'))]; add('sundial-text', shapely.unary_union(T), W, H, F, 1150, 1.8, (.60, .60, .58, .75))
    # --- Eddy gate: two tablets let into the street side of the main piers
    import eddy_gate as eg
    for n, x, L in (('w', -eg.PX, ('SO ENTER', 'THAT DAILY THOU MAYEST', 'BECOME MORE LEARNED', 'AND THOUGHTFUL', '', 'SO DEPART', 'THAT DAILY THOU MAYEST', 'BECOME MORE USEFUL', 'TO THY COUNTRY', 'AND TO MANKIND')), ('e', eg.PX, ('IN REMEMBRANCE OF ALL WHO WITH HIM', 'HAD PART IN FOUNDING THIS UNIVERSITY', 'OF ALL WHO WITH HIM HERE GAVE INSTRUCTION', 'OF ALL WHO HERE PURSUED THEIR STUDIES', 'UNDER HIS PRESIDENCY', 'AND WITH A GOD SPEED TO ALL WHO HAVE GONE', 'OR SHALL GO HENCE TO THEIR LIFE WORK', 'WITH NOBLE PURPOSES AND FIRM RESOLVES', 'THIS GATEWAY IS ERECTED BY', 'ANDREW DICKSON WHITE', '1896'))):
        w, h = eg.TAB; F = world('eddy_gate', Frame((x - w / 2, -eg.TABY, eg.TABZ), (1, 0, 0), (0, 0, 1))); m = len(L); st = (h - .10) / m; T = [line(t.replace('U', 'V'), w / 2, h - .05 - (i + .5) * st, st * (.60 if n == 'w' else .50) * (1.15 if t in ('SO ENTER', 'SO DEPART', 'ANDREW DICKSON WHITE') else 1), None, GOUDY, .07) for i, t in enumerate(L) if t]; g = shapely.unary_union(T); f = min(1, (w - .09) / (g.bounds[2] - g.bounds[0])); g = scale(g, f, 1 - (1 - f) * .75, origin=(w / 2, h / 2)); add(f'gate-{n}', g, w, h, F, 1000, 2.2, (.045, .040, .034, .85))
    pack()


def pack():
    """Shelves, 4 px apart."""
    I = sorted(ITEMS, key=lambda q: -q['im'].shape[0]); W = 2048; x = y = row = 0
    for q in I:
        h, w = q['im'].shape
        if x + w + 4 > W: x, y, row = 0, y + row + 4, 0
        q['px'] = [x, y, w, h]; x += w + 4; row = max(row, h)
    H = (y + row + 3) // 4 * 4; A = np.zeros((H, W), np.uint8); out = []
    for q in I:
        x, y, w, h = q['px']; A[y:y + h, x:x + w] = np.round(q['im'] * 255); F = q['F']; f = lambda v: np.round(v, 5).tolist(); out.append(dict(id=q['id'], at=f(F.p((q['a'], q['b'], 0))), u=f(F.v((q['w'], 0, 0))), v=f(F.v((0, q['h'], 0))), px=q['px'], depth=q['depth'], tint=q['ink'], **q['k']))
    os.makedirs(GEN, exist_ok=True); png = os.path.expanduser('~/scratch/monuments/engraved.png'); cv2.imwrite(png, cv2.merge([A, A, A])); subprocess.run(['ktx', 'create', '--format', 'R8G8B8_UNORM', '--assign-tf', 'linear', '--assign-primaries', 'none', '--generate-mipmap', '--encode', 'uastc', '--uastc-quality', '2', '--zstd', '19', png, f'{GEN}/engraved.ktx2'], check=True); json.dump(dict(v=int(time.time()), atlas='monuments/engraved.ktx2', size=[W, H], range=RANGE, items=out), open(f'{GEN}/engraved.json', 'w'), separators=(',', ':')); print('atlas', W, H, os.path.getsize(f'{GEN}/engraved.ktx2') // 1024, 'KB', [q['id'] for q in out])


if __name__ == '__main__': main()
