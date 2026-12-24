"""Song of the Vowels (Jacques Lipchitz, 1931-32; the cast between the libraries) as a smooth solid: two harpists grown together with their harps. Sculpted here from photographs as blended round forms, then meshed.
x = across the figure (harps open to both sides), y = depth, z up from the top of the pedestal. About 1.95 m high."""
from lib import *
BRONZE = ('bronze_patina', '#ffffff')


def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def capsule(P, a, b, ra, rb=None, flat=1.):
    a, b = arr(a), arr(b); rb = ra if rb is None else rb; Q = P - a; d = b - a; t = np.clip((Q @ d) / (d @ d), 0, 1); e = Q - t[..., None] * d; e = e * arr([1, 1 / flat, 1]); return np.linalg.norm(e, axis=-1) - (ra + (rb - ra) * t)
def ball(P, c, r, s=(1, 1, 1)): return (np.linalg.norm((P - arr(c)) / arr(s), axis=-1) - r) * min(s)
def bow(P, pts, rad_, k=.05, flat=1.):
    d = None
    for i in range(len(pts) - 1): q = capsule(P, pts[i], pts[i + 1], rad_[i], rad_[i + 1], flat); d = q if d is None else smin(d, q, k)
    return d


def field(P):
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    # round drum, then the faceted block the figures grow from
    base = np.maximum(np.hypot(x, y) - np.interp(z, [0, .06, .2, .3], [.47, .46, .36, .34]), np.maximum(-z, z - .30)); d = base
    rock = np.maximum.reduce([np.abs(x * .92 + y * .38) - .33 - .25 * np.clip(z - .3, 0, .4) * .3, np.abs(y * .92 - x * .38) - .30, np.abs(x * .6 - y * .8) - .36, .18 - z, z - .78 - .2 * x]); d = smin(d, rock, .05)
    # two harps: crescents that rise and turn outwards, one towards +x, one towards -x and forwards
    for s, tw, up in ((1, .10, 0.), (-1, -.16, .05)):
        X = lambda a, b, c: (s * a, tw * a * 2 + b, c + up)
        one = s > 0
        arc = bow(P, [X(.06, 0, .62), X(.34, .02, .70), X(.60, .02, .92), X(.74, 0, 1.22), X(.80, -.02, 1.52)], [.17, .16, .13, .11, .085], .10, 1.0); horn = bow(P, [X(.80, -.02, 1.52), X(.88, -.03, 1.62), X(.96, -.04, 1.665)], [.085, .06, .018], .04); beam = bow(P, [X(.80, -.02, 1.50), X(.60, 0, 1.50), X(.38, .02, 1.60), X(.16, .03, 1.72)], [.085, .12, .13, .14], .08)
        d = smin(d, arc, .10); d = smin(d, horn, .05) if one else smin(smin(d, ball(P, X(.80, -.04, 1.50), .125), .06), ball(P, X(.66, .10, 1.60), .10), .05); d = smin(d, beam, .08)
        for i, t in enumerate((.22, .42, .60)): top = arr(X(t, 0, 1.56 - .05 * i)); low = arr(X(t * .92 + .03, 0, .78 + .42 * t * t + .08)); d = smin(d, capsule(P, low, top, .036, .048), .055)        # strings, thick as ropes
    # the players: trunk, shoulders, heads thrown back, arms through the strings
    d = smin(d, bow(P, [(0, .02, .55), (.02, .06, .95), (0, .05, 1.35)], [.22, .20, .17], .12), .10)
    for s, dy in ((1, .10), (-1, -.10)):
        d = smin(d, ball(P, (s * .15, dy, 1.80), .135, (1.1, 1, 1.05)), .07); d = smin(d, ball(P, (s * .06, dy * 1.8, 1.62), .10), .06); d = smin(d, bow(P, [(s * .10, dy, 1.30), (s * .34, dy * 2.4, 1.18), (s * .58, dy * 1.9, 1.22), (s * .70, dy * .9, 1.27)], [.13, .11, .10, .075], .06), .06); d = smin(d, ball(P, (s * .72, dy * .9, 1.29), .095), .04)
    for i, (a, b_) in enumerate(((-.08, 1.86), (.04, 1.90), (.30, 1.72), (-.31, 1.74))): d = smin(d, ball(P, (a, -.12 if i % 2 else .14, b_), .078), .045)
    return d


def mesh(h):
    """The surface on a grid of h metres."""
    from skimage.measure import marching_cubes
    lo, hi = arr([-1.1, -.62, -.02]), arr([1.1, .62, 2.06]); n = np.ceil((hi - lo) / h).astype(int) + 1; G = np.stack(np.meshgrid(*[lo[i] + np.arange(n[i]) * h for i in range(3)], indexing='ij'), -1); D = field(G); V, I, N, _ = marching_cubes(D, 0., spacing=(h, h, h)); V = V + lo; e = .004; g = np.stack([field(V + d) - field(V - d) for d in np.eye(3) * e], -1); return V, unit(g), I


def vowels(s, at, yaw):
    """Put it on its pedestal in place s."""
    h = [.021, .06, .13][s.lod]; V, N, I = mesh(h); F = Frame(at).turn(yaw); g = s.g; k = np.abs(N).argmax(1); uv = np.where((k == 0)[:, None], V[:, 1:], np.where((k == 1)[:, None], V[:, [0, 2]], V[:, :2])); low = np.clip(N[:, 2] * -.5 + .3, 0, .8); t = np.clip(1.0 - .35 * np.clip(-N[:, 2], 0, 1), .5, 1)[:, None] * arr([.62, .62, .66]); g.add(V, N, uv, I, 'bronze_patina', t, .35 + .3 * low, F)
