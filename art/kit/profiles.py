"""Moulding profiles: points (a, b), a = out from the wall, b = up. Listed from the wall at the bottom, out, up, back to the wall."""
import json, math, os
import numpy as np
from .core import MATBY, arr


def curve(p, q, bulge, n=5):
    """Arc from p to q; bulge > 0 swells to the right of travel (outwards), < 0 hollows."""
    p, q = arr(p), arr(q); d = q - p; m = arr([d[1], -d[0]]); t = np.linspace(0, 1, n + 1)[:, None]; return p + d * t + m * bulge * 4 * t * (1 - t) * .5


def cyma(p, q, n=6, recta=True):
    """S-curve from p (bottom, in) to q (top, out)."""
    m = (arr(p) + arr(q)) / 2; s = .42 if recta else -.42; return np.concatenate([curve(p, m, s, n // 2), curve(m, q, -s, n // 2)[1:]])


def flat(h=.2, out=.05): return arr([(0, 0), (out, 0), (out, h), (0, h)])
def plinth(h=.3, out=.08): return arr([(0, -h), (out, -h), (out, -min(out * 1.2, h * .5)), (0, 0)])
def string(h=.2, out=.09): return arr([(0, 0), (out * .55, 0), (out * .6, h * .22), (out, h * .34), (out, h * .74), (0, h)])
def belt(h=.3, out=.07): return arr([(0, 0), (out * .8, 0), (out * .8, h * .12), (out, h * .16), (out, h * .86), (out * .5, h), (0, h)])
def drip(h=.18, out=.1): return arr([(0, 0), (out * .35, h * .02), *curve((out * .45, h * .3), (out * .92, h * .18), -.5, 3), (out, h * .3), (out, h * .45), (0, h)])
def torus(h=.12, out=.07): return np.concatenate([[(0, 0)], curve((out * .25, 0), (out * .25, h), .95, 8), [(0, h)]])
def cavetto(h=.2, out=.14): return np.concatenate([[(0, 0), (.012, 0)], curve((.012, h * .1), (out, h * .72), -.4, 5), [(out, h), (0, h)]])
def ovolo(h=.2, out=.14): return np.concatenate([[(0, 0), (.012, 0)], curve((.012, h * .1), (out, h * .72), .4, 5), [(out, h), (0, h)]])
def bead(h=.05, out=.03): return np.concatenate([[(0, 0)], curve((0, 0), (0, h), 1.2 * out / max(h, 1e-3), 6), [(0, h)]])
def watertable(h=.35, out=.14): return np.concatenate([[(0, -h), (out, -h), (out, -h * .55)], curve((out, -h * .55), (out * .3, -h * .1), .3, 4)[1:], [(0, 0)]])
def coping(h=.14, out=.06): return arr([(0, 0), (out * .5, .0), (out, .012), (out, h * .55), (0, h)])
def classical(h=.6, out=.55):
    """Bed mould, corona with a drip, cyma on top."""
    return np.concatenate([[(0, 0), (out * .06, 0), (out * .06, h * .1)], curve((out * .08, h * .12), (out * .36, h * .36), .35, 4), [(out * .4, h * .38), (out * .8, h * .4), (out * .8, h * .37), (out * .84, h * .37), (out * .84, h * .64)], cyma((out * .86, h * .67), (out, h * .93), 6), [(out, h), (0, h + out * .05)]])
def bold(h=.5, out=.4): return np.concatenate([[(0, 0), (out * .15, 0), (out * .15, h * .14)], curve((out * .2, h * .16), (out * .7, h * .5), -.35, 5), [(out * .78, h * .52), (out, h * .55), (out, h * .86), (0, h)]])
def architrave(w=.2, d=.06): return np.concatenate([[(0, -.05), (0, d * .5), (w * .32, d * .5), (w * .32, d * .68), (w * .64, d * .68), (w * .64, d * .85)], curve((w * .7, d * .87), (w * .92, d * 1.25), .3, 3), [(w, d * 1.25), (w, -.05)]])
def gutter(h=.16, out=.16): return np.concatenate([[(0, 0)], curve((0, 0), (out, h * .8), .5, 7)[1:], [(out + .012, h * .8), (out + .012, h * .92), (out - .01, h * .92)], curve((out - .01, h * .85), (.01, h * .25), -.45, 5), [(0, h)]])


NAMES = {k: v for k, v in globals().items() if callable(v) and k not in ('arr', 'curve', 'cyma')}


def get(p, **k):
    if not isinstance(p, str): return arr(p)
    if p not in NAMES: raise KeyError(f"no profile '{p}'. Have: {sorted(NAMES)}")
    return NAMES[p](**{q: v for q, v in k.items() if v is not None})


def cornice(kind, h=None, out=None, step=None):
    """-> points, repeated blocks under it, height above its own zero line that reaches the wall top"""
    if kind == 'classical': h, out = h or .6, out or .5; return classical(h, out), None, h
    if kind == 'dentil':
        h, out = h or .75, out or .5; d = h * .16; P = np.concatenate([[(0, 0), (.05, 0), (.05, h * .16), (.06, h * .18), (.06, h * .4), (out * .3, h * .43)], classical(h * .57, out)[3:] + [0, h * .43]])
        return P, dict(step=step or d * 1.55, w=d, h=d * 1.25, d=out * .26 - .02, z=h * .185, out=.055), h
    if kind == 'modillion':
        h, out = h or .9, out or .75; P = np.concatenate([[(0, 0), (.05, 0), (.05, h * .15), (.07, h * .17), (.07, h * .45), (out * .82, h * .46), (out * .82, h * .66)], cyma((out * .84, h * .69), (out, h * .93)), [(out, h), (0, h + .03)]])
        return P, dict(step=step or .62, w=.2, h=h * .24, d=out * .66, z=h * .21, out=.06, shape='modillion'), h
    if kind == 'bracket':
        h, out = h or 1.0, out or .7; P = np.concatenate([[(0, 0), (.05, 0), (.05, .06), (.025, .08), (.025, h * .62), (out * .9, h * .64), (out * .9, h * .76)], cyma((out * .92, h * .78), (out, h * .94)), [(out, h), (0, h + .03)]])
        return P, dict(step=step or .9, w=.16, h=h * .58, d=out * .78, z=h * .05, out=.02, shape='bracket'), h
    if kind == 'corbel':
        h, out = h or .55, out or .22; P = arr([(0, h * .5), (out, h * .5), (out, h * .82), (out * .8, h * .9), (0, h)]); return P, dict(step=step or .46, w=.2, h=h * .5, d=out * .86, z=0, out=0, shape='corbel'), h
    if kind == 'block':
        h, out = h or .5, out or .16; P = arr([(0, 0), (.03, 0), (.03, h * .1), (.012, h * .12), (.012, h * .5), (out, h * .52), (out, h * .86), (0, h)]); return P, dict(step=step or .42, w=.2, h=h * .32, d=out * .8, z=h * .17, out=.01), h
    if kind == 'gutter': h, out = h or .17, out or .17; return gutter(h, out), None, h
    if kind == 'eaves': h, out = h or .3, out or .35; return arr([(0, 0), (.02, 0), (out, h * .35), (out, h * .9), (0, h)]), None, h
    raise KeyError(f"no cornice '{kind}'. Have: classical dentil modillion bracket corbel block gutter eaves")


_lay = {}
def courses(mat, u, lo, hi, rng):
    """Bed joints [(v0, v1)] of a masonry material between two heights at running length u. Read from the texture's own layout when the materials track has written one, else plausible."""
    m = MATBY[mat]
    if mat not in _lay:
        f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'materials', f'{mat}.layout.json'); _lay[mat] = json.load(open(f)) if os.path.exists(f) else None
    L = _lay[mat]
    if L and L.get('stones'):
        tu, tv = m['tile']; x = u % tu; S = sorted((s[1], s[3]) for s in L['stones'] if s[0] <= x <= s[2] or s[0] <= x - tu <= s[2] or s[0] <= x + tu <= s[2]); out = []
        for k in range(int(math.floor(lo / tv)), int(math.floor(hi / tv)) + 1): out += [(a + k * tv, b + k * tv) for a, b in S]
        out = [(max(a, lo), min(b, hi)) for a, b in out if b > lo and a < hi]
        if out: return out
    out = []; z = lo; c = m.get('course')
    while z < hi - .02: h = c or rng.uniform(.2, .36); out.append((z, min(hi, z + h))); z += h
    return out
