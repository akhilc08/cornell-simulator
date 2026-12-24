"""See-through glass and lit rooms behind it (olin). Needs web/src/core/arch/pane.ts in the app: docs/notes/pane.md.

    from kit_ext import pane
    pane.clear(b, F, ring, z=-.04)          a sheet of real glass in the plane z of the wall frame F. Whatever you built behind it is seen through it.
    pane.clear(..., tint=pane.BRONZE)       coloured glass: what is behind it is seen through that colour
    R = pane.room(b)                        draws like b.g (box, plate, face, tube, skin, lathe, merge ...), but everything belongs to the lit room.
    R.box(..., 'oak colour')                w=0 (default) is lit by the room's lamps, w=1 is a lamp itself, .1 to .3 a wall washed with light
    pane.kind(g, ring, z, size, 5, ...)     ordinary painted glass with a stated room (5 library, 6 cafe, 7 lobby), as g.glass otherwise

The first call of any of them hooks the exporter for this building. Levels: use them at LOD0 and LOD1, at LOD2 give g.glass(..., lit=1)."""
import json, os, subprocess
import numpy as np
import kit.export as ex
from kit.core import *
from kit.core import Geo


BRONZE = (.40, .31, .19)      # dark bronze glass of about 1980


def _on(b):
    if ex.write is not write: ex.write = write
    if not hasattr(b, 'clear_'): b.clear_ = Geo(b.lod, 11, 0, 0); b.room_ = Geo(b.lod, 12, 0, 0); b.room_.default = 'paint_smooth'; b.room_.sty = b.sty; b.room_.wallmat = b.sty['wall']; b.tint_ = []
    return b


def clear(b, F, R, z=0., tint=None):
    """One sheet of see-through glass. R: outline in the plane of F (or a list of them, one per sheet: every sheet mirrors a little differently). It faces along F's z.
    tint: share of red, green and blue that coloured glass lets through, e.g. BRONZE. Default: clear glass."""
    g = _on(b).clear_; first = len(g.gl)
    for q in polys(R):
        x0, y0, x1, y1 = bbox(q[0]); g.glass(poly(q[0]) if len(q) == 1 else Polygon(q[0], q[1:]), z, (x1 - x0, y1 - y0), F=F, org=(x0, y0), lights=(1, 1), lit=0, blind=0)
    if tint is not None: b.tint_ += [(q, tint) for q in g.gl[first:]]


def room(b): return _on(b).room_


def kind(g, R, z, size, k=5, blind=.008, **kw):
    """g.glass with a stated kind of room, carried in the unused frame width. Call _on(b) (any other function here) or use(b) first."""
    g.glass(R, z, size, blind=blind, frame=-k, **kw)


use = _on


def write(b, B, path):
    """kit.export.write with three more things: the glass attribute _ROOM, and the meshes `pane` and `indoor`."""
    raw = path + '.raw'; os.makedirs(os.path.dirname(path), exist_ok=True); spec = dict(meshes=[], out=path); blob = []; off = 0; c, s = math.cos(rad(b.rot)), math.sin(rad(b.rot)); T = arr([[c, s, 0], [-s, c, 0], [0, 0, 1]])
    L = B['gL'].copy(); m = -L[:, 3:4]; big = m[:, 0] > 50; kd = np.where(m > 50, m // 1000, np.clip(m, 0, 7)); B['gC'][big, 0] = (m[big, 0] % 1000 - 100) / 255; L[:, 3] = np.clip(L[:, 3], 0, None)
    def put(a, t): nonlocal off; a = np.ascontiguousarray(a, t); q = a.tobytes(); q += b'\0' * (-len(q) % 4); blob.append(q); r = off; off += len(q); return dict(offset=r, n=1 if a.ndim == 1 else a.shape[1], t=np.dtype(t).name)
    ax = lambda v: np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1); M = [('opaque', B['P'], B['I'], dict(NORMAL=(ax(B['N']), 'f4'), TEXCOORD_0=(B['T'], 'f4'), COLOR_0=(np.round(B['C'] * 255), 'u1'), _MATID=(B['M'], 'u1'))),
        ('glass', B['gP'], B['gI'], dict(NORMAL=(ax(B['gN']), 'f4'), TEXCOORD_0=(B['gT'], 'f4'), TEXCOORD_1=(B['gS'], 'f4'), COLOR_0=(np.round(B['gC'] * 255), 'u1'), _LIGHTS=(L, 'f4'), _FRAME=(np.round(B['gK'] * 255), 'u1'), _ROOM=(kd, 'f4')))]
    def joined(ch, k, ix): o = np.cumsum([0] + [len(q[0]) for q in ch[:-1]]); return [np.concatenate([q[j] for q in ch]) for j in k] + [np.concatenate([q[ix] + a for q, a in zip(ch, o)])]
    G, R = getattr(b, 'clear_', None), getattr(b, 'room_', None)
    if G is not None and G.gl:
        P, N, uv, sz, n, I = joined(G.gl, (0, 1, 2, 3, 7), 8); C = np.zeros((len(P), 4)); C[:, 0] = np.round(n * 73) % 256; C[:, 3] = 255; M.append(('pane', P @ T, I, dict(NORMAL=(ax(N @ T), 'f4'), TEXCOORD_0=(uv, 'f4'), TEXCOORD_1=(sz, 'f4'), COLOR_0=(C, 'u1'))))
        if b.tint_: P, I = joined([q for q, _ in b.tint_], (0,), 8); C = np.concatenate([np.tile([*np.multiply(c, 255), 255], (len(q[0]), 1)) for q, c in b.tint_]); M.append(('tint', P @ T, I, dict(COLOR_0=(np.round(C), 'u1'))))
    if R is not None and R.op:
        P, N, C, ids, I = joined(R.op, (0, 1, 3, 4), 5); alb = np.zeros((max(MATID.values()) + 1, 3)); [alb.__setitem__(q['id'], q['albedo']) for q in MATERIALS]; C = C.copy(); C[:, :3] = np.clip(C[:, :3] * alb[ids], 0, 1); K = np.concatenate([np.round(P * 4000), np.round(N * 100), np.round(C * 255)], 1).astype(np.int64); _, f, v = np.unique(K, axis=0, return_index=True, return_inverse=True); I = v.ravel()[I]; P, N, C = P[f], N[f], C[f]
        M.append(('indoor', P @ T, I, dict(NORMAL=(ax(unit(N) @ T), 'f4'), COLOR_0=(np.round(C * 255), 'u1'))))
    for name, p, i, at in M:
        if len(i): spec['meshes'].append(dict(name=name, count=len(p), index=dict(put(i.ravel(), 'u4'), count=i.size), attributes=dict(POSITION=put(ax(p), 'f4'), **{k: put(*v) for k, v in at.items()})))
    print(f"  LOD{b.lod}: {sum(len(q[2]) for q in M):,} triangles with rooms and panes" + ''.join(f', {q[0]} {len(q[2]):,}' for q in M[2:]), flush=True)
    open(raw, 'wb').write(b''.join(blob)); json.dump(spec, open(raw + '.json', 'w')); r = subprocess.run(['node', os.path.join(ex.HERE, 'pack.mjs'), raw], capture_output=True, text=True); os.remove(raw); os.remove(raw + '.json')
    if r.returncode: raise RuntimeError(r.stderr[-800:])
    return os.path.getsize(path)
