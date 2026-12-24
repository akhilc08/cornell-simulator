"""Raw arrays of an unpacked GLB (glb.mjs) as metres in campus axes: x east, y north, z up, origin = the building's own node origin."""
import json, os
import numpy as np


def load(d):
    s = json.load(open(f'{d}/spec.json')); out = {}
    for m in s['meshes']:
        a = {k: np.fromfile(f"{d}/{m['name']}.{k}.bin", v['t']).reshape(-1, v['n']) for k, v in m['attributes'].items()}; I = np.fromfile(f"{d}/{m['name']}.index.bin", 'u4').reshape(-1, 3).astype(np.int64)
        p = a['POSITION'] * np.array(m['scale']) + np.array(m['translation']); n = a['NORMAL'].astype(float) if 'NORMAL' in a else np.zeros((len(p), 3)); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        out[m['name']] = dict(raw=a, I=I, P=np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1), N=np.stack([n[:, 0], -n[:, 2], n[:, 1]], 1), spec=m)
    out['spec'] = s; return out


def save(d, M):
    """Write arrays and spec back after vertices were split or attributes added."""
    for m in M['spec']['meshes']:
        q = M[m['name']]
        for k, v in m['attributes'].items(): q['raw'][k].astype(v['t']).tofile(f"{d}/{m['name']}.{k}.bin")
        q['I'].astype('u4').tofile(f"{d}/{m['name']}.index.bin"); m['count'] = len(q['raw']['POSITION']); m['indices'] = int(q['I'].size)
    json.dump(M['spec'], open(f'{d}/spec.json', 'w'))


def strip(M):
    """Take an older weather map off again: drop TEXCOORD_1 of the opaque mesh and join the vertices that were split for it."""
    o = M['opaque']; m = next(m for m in M['spec']['meshes'] if m['name'] == 'opaque'); m['extras'] = {}
    if 'TEXCOORD_1' not in o['raw']: return
    del o['raw']['TEXCOORD_1'], m['attributes']['TEXCOORD_1']; b = np.concatenate([np.ascontiguousarray(a).view('u1').reshape(len(a), -1) for a in o['raw'].values()], 1); b = np.ascontiguousarray(np.pad(b, ((0, 0), (0, -b.shape[1] % 8)))).view('u8'); h = np.zeros(len(b), 'u8')
    with np.errstate(over='ignore'):
        for k in b.T: h = (h ^ k) * np.uint64(0x9E3779B97F4A7C15); h ^= h >> np.uint64(31)
    _, first, inv = np.unique(h, return_index=True, return_inverse=True); o['raw'] = {k: a[first] for k, a in o['raw'].items()}; o['P'], o['N'] = o['P'][first], o['N'][first]; o['I'] = inv.ravel()[o['I']]
