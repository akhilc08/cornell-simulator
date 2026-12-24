"""Rocketbox motions -> compact clips. Every rotation is relative to the rest pose, in the person's own axes: +x left, +y up, +z forward.
   blender -b -P clips.py -- out_dir part parts      (one share of the list, as .npz)
   $GEO clips.py pack out_dir gen_dir                 (joins the shares into gen/life/clips.{json,bin.z})"""
import sys, os, json, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
RB = os.path.expanduser('~/data/rocketbox/Assets')
# our name, Rocketbox name, parent. Thighs hang from the pelvis and collar bones from the chest (in the files their parents are Spine and Neck, but they do not follow them).
BODY = [('pelvis', 'Pelvis', None), ('spine', 'Spine', 'pelvis'), ('spine1', 'Spine1', 'spine'), ('chest', 'Spine2', 'spine1'), ('neck', 'Neck', 'chest'), ('head', 'Head', 'neck'),
        ('clavL', 'L Clavicle', 'chest'), ('armL', 'L UpperArm', 'clavL'), ('foreL', 'L Forearm', 'armL'), ('handL', 'L Hand', 'foreL'),
        ('clavR', 'R Clavicle', 'chest'), ('armR', 'R UpperArm', 'clavR'), ('foreR', 'R Forearm', 'armR'), ('handR', 'R Hand', 'foreR'),
        ('thighL', 'L Thigh', 'pelvis'), ('calfL', 'L Calf', 'thighL'), ('footL', 'L Foot', 'calfL'), ('toeL', 'L Toe0', 'footL'),
        ('thighR', 'R Thigh', 'pelvis'), ('calfR', 'R Calf', 'thighR'), ('footR', 'R Foot', 'calfR'), ('toeR', 'R Toe0', 'footR')]
FING = [(f'f{s}{i}{j}', f'{s} Finger{i}{"" if j == 0 else j}', f'hand{s}' if j == 0 else f'f{s}{i}{j-1}') for s in 'LR' for i in range(5) for j in range(3)]
FACE = [('jaw', 'MJaw', 'head'), ('eyeL', 'LEye', 'head'), ('eyeR', 'REye', 'head'), ('lidL', 'LEyeBlinkTop', 'head'), ('lidR', 'REyeBlinkTop', 'head')]
BONES = BODY + FING + FACE; NAMES = [b[0] for b in BONES]; PAR = [NAMES.index(b[2]) if b[2] else -1 for b in BONES]; NB, NF = len(BODY), len(FING)
C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)   # Blender (x, y, z) -> person (x, z, -y)
RIG = {'m': 'Male_Adult_20', 'f': 'Female_Adult_08'}

def quat(m):
    """rotation matrices (...,3,3) -> xyzw, w >= 0"""
    m = np.asarray(m); q = np.empty(m.shape[:-2] + (4,)); t = np.einsum('...ii', m)
    K = np.empty(m.shape[:-2] + (4, 4)); a = m
    K[..., 0, 0] = a[..., 0, 0] - a[..., 1, 1] - a[..., 2, 2]; K[..., 1, 1] = a[..., 1, 1] - a[..., 0, 0] - a[..., 2, 2]; K[..., 2, 2] = a[..., 2, 2] - a[..., 0, 0] - a[..., 1, 1]; K[..., 3, 3] = t
    K[..., 0, 1] = K[..., 1, 0] = a[..., 1, 0] + a[..., 0, 1]; K[..., 0, 2] = K[..., 2, 0] = a[..., 2, 0] + a[..., 0, 2]; K[..., 1, 2] = K[..., 2, 1] = a[..., 2, 1] + a[..., 1, 2]
    K[..., 0, 3] = K[..., 3, 0] = a[..., 2, 1] - a[..., 1, 2]; K[..., 1, 3] = K[..., 3, 1] = a[..., 0, 2] - a[..., 2, 0]; K[..., 2, 3] = K[..., 3, 2] = a[..., 1, 0] - a[..., 0, 1]
    w, v = np.linalg.eigh(K / 3); q = v[..., :, -1]; return q * np.where(q[..., 3:] < 0, -1, 1)

def rest(sex):
    """(head positions, world rotations) of the rest pose, person axes"""
    from rb import avatar, bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); arm, me = avatar(RIG[sex]); P, R = [], []
    for n, b, p in BONES:
        m = np.array(arm.matrix_world @ arm.data.bones['Bip01 ' + b].matrix_local); P.append(C @ m[:3, 3]); r = m[:3, :3] / np.linalg.norm(m[:3, :3], axis=0); R.append(r)
    return np.array(P), np.array(R)

EXTRA = ['grass_cross', 'grass_lean', 'grass_knees', 'grass_easy', 'grass_front']   # made by poses.py
def sources(extra=False):
    an = {os.path.basename(p)[:-8]: p for p in glob.glob(f'{RB}/Animations/*/*.max.fbx')}; out = []
    for l in open(f'{HERE}/clips.txt'):
        if l.startswith('#') or not l.strip(): continue
        n, s, loop, kind = [x.strip() for x in l.split('|')]; sexes = 'mf'
        if n[1:2] == ':': sexes, n = n[0], n[2:]
        for g in sexes: out.append((n, g, an[f'{g}_{s}'], int(loop), kind))
    if extra: out += [(n, g, None, 1, 'ground') for n in EXTRA for g in 'mf']
    return out

def bake(out, part, parts):
    from rb import import_fbx, bpy
    os.makedirs(out, exist_ok=True); R0 = {}
    for n, g, path, loop, kind in sources()[part::parts]:
        if g not in R0: R0[g] = rest(g)
        bpy.ops.wm.read_factory_settings(use_empty=True); new = import_fbx(path); s = bpy.context.scene
        arm = [o for o in new if o.type == 'ARMATURE'][0]; a, b = [int(v) for v in arm.animation_data.action.frame_range]; step = {'walk': 1, 'move': 1, 'sit': 3}.get(kind, 3 if n.startswith('idle') else 2)
        T = list(range(a, b + 1, step)); P = np.empty((len(T), len(BONES), 3)); W = np.empty((len(T), len(BONES), 3, 3)); pb = [arm.pose.bones.get('Bip01 ' + x[1]) for x in BONES]
        for i, t in enumerate(T):
            s.frame_set(t); mw = arm.matrix_world
            for k, q in enumerate(pb): m = np.array(mw @ q.matrix); P[i, k] = C @ m[:3, 3]; W[i, k] = m[:3, :3] / np.linalg.norm(m[:3, :3], axis=0)
        D = np.einsum('ij,tbjk,bkl,lm->tbim', C, W, np.linalg.inv(R0[g][1]), C.T)      # world rotation relative to rest, person axes
        np.savez_compressed(f'{out}/{g}_{n}.npz', P=P, D=D, rp=R0[g][0], fps=30 / step, loop=loop, kind=kind, last=b, a=a)
        print('baked', g, n, len(T), 'frames', flush=True)

def pack(out, gen):
    import zlib
    os.makedirs(gen, exist_ok=True); meta = dict(bones=NAMES, parents=PAR, body=NB, rest={}, clips=[]); blob = []; off = 0; rep = []
    for n, g, path, loop, kind in sources(True):
        z = np.load(f'{out}/{g}_{n}.npz'); D, P, rp, fps = z['D'], z['P'], z['rp'], float(z['fps']); meta['rest'][g] = [[round(float(v), 5) for v in p] for p in rp]
        L = D.copy()
        for k, p in enumerate(PAR):
            if p >= 0: L[:, k] = np.einsum('tji,tjk->tik', D[:, p], D[:, k])
        Q = quat(L); N = len(Q); root = P[:, 0].copy(); dist = 0.0
        if loop:  # the last frame repeats the first
            whole = (z['last'] - z['a']) * fps / 30
            if abs(whole - (N - 1)) < 1e-6: N -= 1
            else: N = min(N, int(np.floor(whole)) + 1)
            fps_true = N / ((z['last'] - z['a']) / 30) if kind != 'walk' else fps
        else: fps_true = fps
        if kind == 'walk': dist = float(root[-1, 2] - root[0, 2]); root[:, 2] -= np.arange(len(root)) / (len(root) - 1) * dist; side = root[:, 0].mean(); root[:, 0] -= side
        Q, root = Q[:N], root[:N]
        c = dict(name=n, sex=g, kind=kind, loop=loop, frames=N, fps=round(fps_true, 4), at=off)
        if kind == 'walk':
            c['dist'] = round(dist, 4); foot = []
            for s in 'LR':   # shares of the cycle [ankle start, length, toe start, length] during which each joint stands still in the world
                r = []
                for q in ('foot', 'toe'):
                    v = np.linalg.norm(np.diff(P[:, NAMES.index(q + s)][:, [0, 2]], axis=0), axis=1) * 30; n_ = len(v); down = v < max(.12, v.min() + .1); dd = np.r_[down, down, down]; best = (0, 0); i = n_
                    if not down.all():
                        i = 0
                        while i < 2 * n_:
                            if dd[i]:
                                j = i
                                while j < 3 * n_ and dd[j]: j += 1
                                if j - i > best[1]: best = (i, j - i)
                                i = j
                            else: i += 1
                    r += [round((best[0] % n_) / n_, 4), round(min(best[1], n_) / n_, 4)]
                foot.append(r)
            c['plant'] = foot; rep.append(f"{g} {n:13s} {N:3d} fr  {dist:.3f} m  {dist / N * fps:.2f} m/s  plant L {foot[0]} R {foot[1]}")
        if kind == 'move': c['path'] = [[round(float(v), 4) for v in p[[0, 2]]] for p in P[:N, 0]]
        c['hands'] = [int(round(v * 32767)) for v in Q[N // 2, NB:NB + NF, :3].ravel()]
        q = np.round(Q[:, :NB, :3] * 32767).astype(np.int32); r = np.round(root * 10000).astype(np.int32)
        A = np.concatenate([r, q.reshape(N, -1)], 1).astype(np.int64); d = (np.diff(A, axis=0, prepend=0) + 32768) % 65536 - 32768; zz = (np.where(d < 0, -2 * d - 1, 2 * d)).astype(np.uint32) & 0xFFFF
        flat = zz.T.reshape(-1); blob.append(flat); off += len(flat); meta['clips'].append(c)
    a = np.concatenate(blob).astype(np.uint16); raw = np.concatenate([(a & 255).astype(np.uint8), (a >> 8).astype(np.uint8)]).tobytes(); comp = zlib.compress(raw, 9)
    open(f'{gen}/clips.bin.z', 'wb').write(comp); json.dump(meta, open(f'{gen}/clips.json', 'w'), separators=(',', ':'))
    print('\n'.join(rep)); print('clips', len(meta['clips']), 'raw %.2f MB' % (len(raw) / 1e6), 'packed %.2f MB' % (len(comp) / 1e6), 'json %.2f MB' % (os.path.getsize(f'{gen}/clips.json') / 1e6))

if __name__ == '__main__':
    if '--' in sys.argv: a = sys.argv[sys.argv.index('--') + 1:]; bake(a[0], int(a[1]), int(a[2]))
    else: pack(sys.argv[2], sys.argv[3])
