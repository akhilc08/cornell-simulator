"""Where do the triangles go?  tools/on2 tools/forge run '$GEO art/kit_ext/count.py lincoln-hall [lod]'   triangles by the line that drew them (before hidden ones are removed)"""
import os, sys, collections, time
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, A)
import build_hero as H
from kit import Building
slug, lod = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 0; t = time.time(); m = H.load(slug); b = Building(slug, lod, m.INFO); C = collections.Counter(); N = collections.Counter(); g = b.g; add = type(g).add
def spy(s, P, *a, **k):
    n = len(s.op); add(s, P, *a, **k)
    if len(s.op) > n:
        f = sys._getframe(1); L = []
        while f and len(L) < 3:
            fn = os.path.basename(f.f_code.co_filename)
            if fn not in ('core.py', 'count.py') : L.append(f'{fn[:-3]}.{f.f_code.co_name}:{f.f_lineno}')
            f = f.f_back
        s.op[-1] = s.op[-1]; TAG[id(s.op[-1][5])] = (' < '.join(L), s.op[-1][5])
TAG = {}; type(g).add = spy; m.build(b); b.finish()
for c in b.g.op: k = TAG.get(id(c[5]), ('?',))[0]; C[k] += len(c[5]); N[k] += 1
tot = sum(C.values()); print(f'{tot:,} triangles, {time.time() - t:.0f} s')
for k, v in C.most_common(int(sys.argv[3]) if len(sys.argv) > 3 else 28): print(f'{v:9,} {v / tot:6.1%} {N[k]:6d}x  {k}')
