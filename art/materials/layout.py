"""Where the stones are.  layout.py (on the forge, needs torch): writes art/materials/<name>.layout.json for every wall with a stone pattern.
From other Python code (no torch needed):
    from layout import stones; stones('sandstone_buff_rockface', u0, u1, v0, v1) -> [(u_left, v_bottom, u_right, v_top, variant, number), ...] in the wall's own uv metres,
exactly the stones the shader shows there (same tile shifts and variants as archTile in web/src/core/arch/set.ts). Use it to give corners, quoins and silhouettes the real joints.
File: { tile, joint, variants: [[[x0, y0, x1, y1], ...] x 1 or 4], stones: variant 0 again }   metres inside the tile; stones that cross the left or right edge stick out of it."""
import os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); _c = {}
def rnd(x, y, z):
    """archRnd: three even random numbers for a cell"""
    M = 0xffffffff; v = [((k + 32768) & M) * 1664525 + 1013904223 & M for k in (x, y, z)]
    def mixv(): v[0] = v[0] + v[1] * v[2] & M; v[1] = v[1] + v[2] * v[0] & M; v[2] = v[2] + v[0] * v[1] & M
    mixv(); v[:] = [a ^ (a >> 16) for a in v]; mixv(); return [a / 4294967295 for a in v]
def _mat(name):
    if name not in _c: _c[name] = (next(m for m in json.load(open(f'{HERE}/../materials.json'))['materials'] if m['name'] == name), json.load(open(f'{HERE}/{name}.layout.json')))
    return _c[name]
def shift(m, row):
    s = rnd(row, m['id'], 7)[0]; q = m.get('module') or 0; W = m['tile'][0]; return math.floor(s * W / q) * q / W if q else s
def variant(m, L, col, row):
    if len(L['variants']) < 4: return 0
    l, e = (rnd(c, row, m['id'])[1] > .5 for c in (col, col + 1)); return (1 if e else 0) if not l else (2 if e else 3)
def stones(name, u0, u1, v0, v1):
    m, L = _mat(name); W, V = m['tile']; out = []
    for row in range(math.floor(v0 / V), math.floor((v1 - 1e-9) / V) + 1):
        s = shift(m, row)
        for col in range(math.floor(u0 / W + s) - 1, math.floor(u1 / W + s) + 2):
            t = variant(m, L, col, row)
            for k, (a, b, c, d) in enumerate(L['variants'][t]):
                if a < 0: continue          # drawn by the tile on the left
                p = ((col - s) * W + a, row * V + b, (col - s) * W + c, row * V + d)
                if p[2] > u0 and p[0] < u1 and p[3] > v0 and p[1] < v1: out.append((*p, t, k))
    return out
if __name__ == '__main__':
    import sys; sys.path.insert(0, HERE); os.environ.setdefault('TEXN', '256'); import recipes, inspect, re
    M = {m['name']: m for m in json.load(open(f'{HERE}/../materials.json'))['materials']}
    for n, f in recipes.LAYOUTS.items():
        W, V = M[n]['tile']; T = recipes.R[n][1]; lay = f(); vs = []
        for t in range(T):
            r = []
            for a, b, w, h, _ in lay:
                for k in (-1, 0, 1):
                    x = a + k * W * T - t * W
                    if x + w > 1e-6 and x < W - 1e-6: r.append([round(v, 4) for v in (x, b, x + w, b + h)])
            vs.append(sorted(r, key=lambda q: (q[1], q[0])))
        json.dump(dict(tile=[W, V], variants=vs, stones=vs[0]), open(f'{HERE}/{n}.layout.json', 'w'), separators=(',', ':')); print(n, [len(v) for v in vs])
