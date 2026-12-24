"""Avatars -> plain arrays: body, head, hair, each as an indexed triangle list with weights on our bone list.  blender -b -P mesh.py -- out_dir name ..."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rb import *
import numpy as np
from clips import BONES, NAMES, PAR, C
IDX = {'Bip01 ' + b[1]: i for i, b in enumerate(BONES)}
def bone_of(name):
    """our bone for a Rocketbox one; small face bones ride on the head"""
    return IDX.get(name, NAMES.index('head'))
out, *names = args(); os.makedirs(out, exist_ok=True)
for n in names:
    bpy.ops.wm.read_factory_settings(use_empty=True); arm, me = avatar(n); m = me.data; M = np.array(me.matrix_world)
    nl, nv, nt = len(m.loops), len(m.vertices), 0; m.calc_loop_triangles()
    co = np.empty(nv * 3); m.vertices.foreach_get('co', co); co = (co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]) @ C.T
    li = np.empty(nl, int); m.loops.foreach_get('vertex_index', li); uv = np.empty(nl * 2); m.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
    no = np.empty(nl * 3); m.corner_normals.foreach_get('vector', no); R = M[:3, :3] / np.linalg.norm(M[:3, :3], axis=0); no = no.reshape(-1, 3) @ R.T @ C.T; no /= np.linalg.norm(no, axis=1, keepdims=True) + 1e-9
    tri = np.empty(len(m.loop_triangles) * 3, int); m.loop_triangles.foreach_get('loops', tri); tri = tri.reshape(-1, 3); tm = np.empty(len(tri), int); m.loop_triangles.foreach_get('material_index', tm)
    gn = [bone_of(g.name) for g in me.vertex_groups]; W = np.zeros((nv, len(BONES)), np.float32)
    for v in m.vertices:
        for g in v.groups: W[v.index, gn[g.group]] += g.weight
    W /= W.sum(1, keepdims=True) + 1e-9
    d = {}
    for i, s in enumerate(me.material_slots):
        part = 'body' if 'body' in s.material.name else 'head' if 'head' in s.material.name else 'hair'
        t = tri[tm == i]; L = t.ravel(); key = np.concatenate([li[L][:, None], np.round(uv[L] * 8192).astype(int), np.round(no[L] * 64).astype(int)], 1)
        u, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); f = L[first]
        d[part + '_p'] = co[li[f]].astype(np.float32); d[part + '_n'] = no[f].astype(np.float32); d[part + '_uv'] = uv[f].astype(np.float32); d[part + '_w'] = W[li[f]]; d[part + '_i'] = inv.reshape(-1, 3).astype(np.int32); d[part + '_v'] = li[f].astype(np.int32)
    np.savez_compressed(f'{out}/{n}.npz', **d); print(n, {k[:-2]: (len(d[k[:-2] + '_p']), len(d[k[:-2] + '_i'])) for k in d if k.endswith('_p')}, flush=True)
