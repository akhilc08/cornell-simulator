"""Poses the library lacks: sitting and lying on the grass. Placed by inverse kinematics on the real skeletons, with the small movements of the seated clips on top.
   python poses.py preview clip_dir mesh_dir out.jpg [name ...]      pictures of the poses on real bodies
   python poses.py bake clip_dir                                      writes <sex>_<name>.npz next to the other clips (clips.py pack picks them up from EXTRA)"""
import sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clips import NAMES, PAR, NB, NF
B = {n: i for i, n in enumerate(NAMES)}
def unit(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-12)
def rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def euler(p, y=0, r=0): p, y, r = (math.radians(v) for v in (p, y, r)); return ry(y) @ rx(p) @ rz(r)   # pitch forward, yaw to the left, roll
def arc(a, b): a, b = unit(a), unit(b); v = np.cross(a, b); c = a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c + 1e-9)
def frame(f, n): f = unit(f); n = unit(np.asarray(n, float) - f * (np.asarray(n, float) @ f)); return np.stack([f, n, np.cross(f, n)], 1)

class Rig:
    def __init__(s, rp): s.rp = rp; s.D = np.repeat(np.eye(3)[None], len(NAMES), 0); s.P = rp.copy()
    def fk(s, L, root):
        for k, p in enumerate(PAR):
            if p < 0: s.D[k] = L[k]; s.P[k] = root
            else: s.D[k] = s.D[p] @ L[k]; s.P[k] = s.P[p] + s.D[p] @ (s.rp[k] - s.rp[p])
    def limb(s, a, b, c, target, pole, end=None):
        """a -> b -> c reaches the target, the middle joint towards the pole direction"""
        o = s.rp; la, lb = np.linalg.norm(o[b] - o[a]), np.linalg.norm(o[c] - o[b]); H = s.P[a]; d = np.asarray(target, float) - H; L = np.linalg.norm(d); m = (la + lb) * .999
        if L > m: d *= m / L; L = m
        u = unit(d); pole = unit(np.asarray(pole, float) - u * (np.asarray(pole, float) @ u)); x = (la * la - lb * lb + L * L) / (2 * L); h = math.sqrt(max(0, la * la - x * x)); K = H + u * x + pole * h; E = H + d; ra, rb = o[b] - o[a], o[c] - o[b]; side = np.cross(u, pole)
        rest_n = np.cross(unit(ra), unit(rb)); rest_n = rest_n if np.linalg.norm(rest_n) > .02 else np.array([-1., 0, 0]); s.D[a] = np.stack([unit(K - H), unit(side), np.cross(unit(K - H), unit(side))], 1) @ np.stack([unit(ra), s.hinge[a], np.cross(unit(ra), s.hinge[a])], 1).T
        hb = unit(s.hinge[a] - unit(rb) * (s.hinge[a] @ unit(rb))); sb = unit(side - unit(E - K) * (side @ unit(E - K))); s.D[b] = np.stack([unit(E - K), sb, np.cross(unit(E - K), sb)], 1) @ np.stack([unit(rb), hb, np.cross(unit(rb), hb)], 1).T; s.P[b], s.P[c] = K, E
    def prepare(s):
        """axis of every knee and elbow in the rest pose, so that limbs bend without twisting"""
        o = s.rp; s.hinge = {}
        for S in 'LR':
            for a, b, c, bend in (('thigh', 'calf', 'foot', [0, 0, 1.]), ('arm', 'fore', 'hand', [0, -.35, -1.])): i, j, k = B[a + S], B[b + S], B[c + S]; u = unit(o[j] - o[i]); p = unit(np.array(bend) - u * (np.array(bend) @ u)); h = np.cross(u, p); s.hinge[i] = unit(h - u * (h @ u))
        s.hand = {S: frame(o[B[f'f{S}20']] - o[B['hand' + S]], np.cross(o[B[f'f{S}10']] - o[B['hand' + S]], o[B[f'f{S}40']] - o[B['hand' + S]]) * (-1 if S == 'L' else 1)) for S in 'LR'}; return s
    def locals(s): return np.array([s.D[k] if p < 0 else s.D[p].T @ s.D[k] for k, p in enumerate(PAR)])

def build(sp, rp, relaxed, scale):
    """sp: dictionary in centimetres of a 1.80 m man; scaled for the other skeleton"""
    r = Rig(rp).prepare(); L = np.repeat(np.eye(3)[None], len(NAMES), 0); L[NB:NB + NF] = relaxed; k = scale / 100; q = lambda v: np.asarray(v, float) * k; L[B['pelvis']] = euler(*sp['pelvis'][1])
    for n in ('spine', 'spine1', 'chest', 'neck', 'head', 'clavL', 'clavR'):
        if n in sp: L[B[n]] = euler(*sp[n])
    r.fk(L, q(sp['pelvis'][0]))
    for S in 'LR':
        t, pole, toe, up = sp['leg' + S]; r.limb(B['thigh' + S], B['calf' + S], B['foot' + S], q(t), pole); f, c = B['foot' + S], B['toe' + S]; r.D[f] = frame(toe, up) @ frame([0, 0, 1], [0, 1, 0]).T; r.D[c] = r.D[f]; r.P[c] = r.P[f] + r.D[f] @ (rp[c] - rp[f])
        t, pole, fd, pn = sp['arm' + S]; r.limb(B['arm' + S], B['fore' + S], B['hand' + S], q(t), pole); h = B['hand' + S]; r.D[h] = frame(fd, pn) @ r.hand[S].T
    L = r.locals(); L[NB:NB + NF] = relaxed if sp.get('fingers') != 'flat' else np.eye(3); return L, r.P[0].copy()

def groups(z):
    """vertices of seat, feet, hands and elbows on a real body"""
    W = z['body_w']; sh = lambda *n: W[:, [B[k] for k in n]].sum(1); f = lambda S: W[:, [i for i, n in enumerate(NAMES) if n.startswith('f' + S)]].sum(1); return dict(seat=sh('pelvis', 'thighL', 'thighR') > .85, legL=sh('footL', 'toeL') > .9, legR=sh('footR', 'toeR') > .9, armL=sh('handL') + f('L') > .9, armR=sh('handR') + f('R') > .9, hips=sh('pelvis') > .5)
def settle(sp, rp, rel, scale, z, touch):
    """moves pelvis, ankles and wrists up or down until what should touch the ground does"""
    import copy
    sp = copy.deepcopy(sp); g = groups(z); p = z['body_p']; W = z['body_w']; press = dict(seat=-1.6, legL=-.4, legR=-.4, armL=-.3, armR=-.3, hips=-2.)
    for _ in range(6):
        L, root = build(sp, rp, rel, scale); r = Rig(rp); r.fk(L, root); t = r.P - np.einsum('bij,bj->bi', r.D, rp); y = np.einsum('vb,bj,vj->v', W, r.D[:, 1], p) + W @ t[:, 1]
        for k in touch:
            e = np.percentile(y[g[k]], .6) * 100 / scale - press[k]
            if k in ('seat', 'hips'): (a, b, c), q = sp['pelvis']; sp['pelvis'] = ((a, b - e, c), q)
            else: (a, b, c), *q = sp[k]; sp[k] = ((a, b - e, c), *q)
    return sp
TOUCH = {'grass_cross': ['seat', 'legL', 'legR'], 'grass_lean': ['seat', 'legL', 'legR', 'armL', 'armR'], 'grass_knees': ['seat', 'legL', 'legR'], 'grass_easy': ['seat', 'legL', 'legR', 'armL'], 'grass_front': ['hips', 'legL', 'armL', 'armR']}
# centimetres; x to the person's left, y up, z forward. leg: ankle, knee direction, toe direction, instep direction. arm: wrist, elbow direction, finger direction, palm direction (where the palm looks)
POSES = {
    # cross-legged, hands together in the lap, looking down at a phone or book
    'grass_cross': dict(pelvis=((0, 11.5, -6), (-4, 0, 0)), spine=(9, 0, 0), spine1=(9, 0, 0), chest=(8, 0, 0), neck=(6, 0, 0), head=(8, 0, 0), legL=((-13, 11, 20), (.95, .42, .5), (-.9, .02, .4), (.1, .62, .75)), legR=((12, 12, 31), (-.95, .42, .5), (.92, .03, .32), (-.1, .6, .78)), armL=((7, 30, 26), (.9, -.45, -.1), (-.75, .25, .55), (-.3, .8, -.5)), armR=((-7, 30, 26), (-.9, -.45, -.1), (.75, .25, .55), (.3, .8, -.5))),
    # legs out, leaning back on both hands, face to the sun
    'grass_lean': dict(pelvis=((0, 11.5, 0), (-24, 0, 0)), spine=(-3, 0, 0), spine1=(2, 0, 0), chest=(4, 0, 0), neck=(8, 0, 0), head=(6, 0, 0), legL=((9, 8.5, 80), (.12, 1, .1), (.22, .93, .28), (0, -.25, 1)), legR=((-5, 13.5, 86), (-.12, 1, .1), (-.1, .95, .3), (0, -.3, 1)), armL=((27, 5.5, -44), (.5, .1, -1), (.35, -.3, -.88), (0, -1, .25)), armR=((-27, 5.5, -44), (-.5, .1, -1), (-.35, -.3, -.88), (0, -1, .25)), fingers='flat'),
    # knees up, arms round them
    'grass_knees': dict(pelvis=((0, 11.5, -8), (-8, 0, 0)), spine=(12, 0, 0), spine1=(12, 0, 0), chest=(10, 0, 0), neck=(-6, 0, 0), head=(-8, 0, 0), legL=((11, 9.5, 38), (.12, 1, .35), (.12, -.05, 1), (0, 1, .05)), legR=((-10, 9.5, 41), (-.12, 1, .35), (-.1, -.05, 1), (0, 1, .05)), armL=((4, 34, 42), (.9, -.3, -.2), (-.95, -.05, .2), (0, .1, -1)), armR=((-6, 36, 43), (-.9, -.3, -.2), (.95, -.05, .2), (0, .1, -1))),
    # one leg folded, one knee up, weight on one hand
    'grass_easy': dict(pelvis=((0, 11.5, -4), (-14, 6, -4)), spine=(4, 0, 2), spine1=(6, 0, 3), chest=(6, 4, 2), neck=(4, 6, 0), head=(2, 8, 0), legL=((-10, 11, 26), (.92, .4, .5), (-.92, .02, .34), (.1, .6, .76)), legR=((-15, 9.5, 42), (-.25, 1, .3), (-.2, -.05, 1), (0, 1, .05)), armL=((30, 5.5, -30), (.6, .1, -1), (.6, -.3, -.7), (0, -1, .2)), armR=((-14, 42, 28), (-.9, -.2, -.2), (.15, -.5, .85), (.1, -.85, -.5))),
    # on the front, propped on the elbows, reading
    'grass_front': dict(pelvis=((0, 12, 0), (76, 0, 0)), spine=(-9, 0, 0), spine1=(-15, 0, 0), chest=(-18, 0, 0), neck=(-12, 0, 0), head=(-8, 0, 0), legL=((12, 9, -86), (.1, -1, 0), (.25, -.35, -.9), (0, -1, .35)), legR=((-9, 26, -78), (-.1, -1, 0), (-.1, .55, -.8), (0, -.8, -.55)), armL=((8, 7, 66), (.75, -1, .1), (-.62, .1, .78), (-.2, -.9, 0)), armR=((-8, 7, 66), (-.75, -1, .1), (.62, .1, .78), (.2, -.9, 0))),
}
MOVE = {'grass_cross': ('sit_a', .5), 'grass_lean': ('sit_look', .45), 'grass_knees': ('sit_c', .5), 'grass_easy': ('sit_b', .6), 'grass_front': ('sit_a', .3)}
def relaxed(cd, s): z = np.load(f'{cd}/{s}_walk_b.npz'); D = z['D'][4]; return np.array([D[PAR[k]].T @ D[k] for k in range(NB, NB + NF)]), z['rp']
def power(R, k):
    """the same turn, k times as large"""
    a = math.acos(max(-1, min(1, (np.trace(R) - 1) / 2)));
    if a < 1e-6: return np.eye(3)
    ax = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / (2 * math.sin(a)); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + math.sin(a * k) * K + (1 - math.cos(a * k)) * K @ K
def bake_one(a):
    cd, md, s = a; rel, rp = relaxed(cd, s); body = dict(np.load(f"{md}/{dict(m='Male_Adult_20', f='Female_Adult_08')[s]}.npz")); k = 1. if s == 'm' else .955; UP = [B[b] for b in ('spine', 'spine1', 'chest', 'neck', 'head')]; r = Rig(rp).prepare()
    for n, sp in POSES.items():
        sp = settle(sp, rp, rel, k, body, TOUCH[n]); L0, root = build(sp, rp, rel, k); src, amt = MOVE[n]; z = np.load(f'{cd}/{s}_{src}.npz'); Z = z['D'][::2]; T = len(Z); D = np.empty((T, len(NAMES), 3, 3)); P = np.empty((T, len(NAMES), 3))
        for t in range(T):
            L = L0.copy()
            for q in UP: p = PAR[q]; L[q] = L0[q] @ power((Z[0][p].T @ Z[0][q]).T @ (Z[t][p].T @ Z[t][q]), amt * (1.6 if q >= B['neck'] else .5))
            r.fk(L, root)
            if n != 'grass_front':
                for S in 'LR': tg, pole, fd, pn = sp['arm' + S]; r.limb(B['arm' + S], B['fore' + S], B['hand' + S], np.asarray(tg, float) * k / 100, pole); h = B['hand' + S]; r.D[h] = frame(fd, pn) @ r.hand[S].T
            for q in range(NB, len(NAMES)): r.D[q] = r.D[PAR[q]] @ L[q]
            D[t], P[t] = r.D, r.P
        last = float(z['last'] - z['a']); np.savez_compressed(f'{cd}/{s}_{n}.npz', P=P, D=D, rp=rp, fps=float(z['fps']) / 2, loop=1, kind='ground', last=last, a=0)
    print('baked', s, list(POSES), flush=True)
def bake(cd, md):
    from multiprocessing import Pool
    with Pool(2) as p: p.map(bake_one, [(cd, md, 'm'), (cd, md, 'f')])
def preview(cd, md, out, names):
    import mitsuba as mi, cv2
    mi.set_variant('llvm_ad_rgb'); rows = []
    for n in names or POSES:
        row = []
        for s, who in (('m', 'Male_Adult_20'), ('f', 'Female_Adult_08')):
            rel, rp = relaxed(cd, s); z = dict(np.load(f'{md}/{who}.npz')); k_ = 1. if s == 'm' else .955; L, root = build(settle(POSES[n], rp, rel, k_, z, TOUCH[n]), rp, rel, k_); r = Rig(rp); r.fk(L, root); t = r.P - np.einsum('bij,bj->bi', r.D, rp); parts = [k for k in ('body', 'head', 'hair') if k + '_p' in z]; p = np.concatenate([z[k + '_p'] for k in parts]); W = np.concatenate([z[k + '_w'] for k in parts]); o = np.cumsum([0] + [len(z[k + '_p']) for k in parts]); I = np.concatenate([z[k + '_i'] + o[i] for i, k in enumerate(parts)]); q = np.einsum('vb,bij,vj->vi', W, r.D, p) + W @ t; low = q[:, 1].min()
            m = mi.Mesh('m', len(q), len(I)); a = mi.traverse(m); a['vertex_positions'] = q.astype(np.float32).ravel(); a['faces'] = I.astype(np.uint32).ravel(); a.update()
            m.write_ply('/tmp/people_pose.ply'); c = q.mean(0); c[1] = .42
            for d in ((1.1, .45, 1.9), (-2.2, .35, .05), (0, 1.7, 1.6)):
                e = c + np.array(d) * 1.05; sc = mi.load_dict({'type': 'scene', 'i': {'type': 'path', 'max_depth': 4}, 'e': {'type': 'constant', 'radiance': .7}, 's': {'type': 'directional', 'direction': [-.5, -1, -.6], 'irradiance': 2.}, 'f': {'type': 'rectangle', 'to_world': mi.ScalarTransform4f().rotate([1, 0, 0], -90).scale(5), 'b': {'type': 'diffuse', 'reflectance': {'type': 'rgb', 'value': [.16, .22, .1]}}}, 'm': {'type': 'ply', 'filename': '/tmp/people_pose.ply', 'face_normals': False, 'b': {'type': 'twosided', 'b': {'type': 'diffuse', 'reflectance': {'type': 'rgb', 'value': [.55, .5, .46]}}}}, 'c': {'type': 'perspective', 'fov': 34, 'to_world': mi.ScalarTransform4f().look_at(origin=e.tolist(), target=c.tolist(), up=[0, 1, 0]), 'film': {'type': 'hdrfilm', 'width': 330, 'height': 280}, 's': {'type': 'independent', 'sample_count': 24}}}); im = np.array(mi.util.convert_to_bitmap(mi.render(sc)))[..., :3][..., ::-1].copy(); cv2.putText(im, f'{n} {s} low {low * 100:.1f}', (6, 14), 0, .42, (0, 0, 255), 1); row.append(im)
        rows.append(np.concatenate(row, 1))
    cv2.imwrite(out, np.concatenate(rows))
if __name__ == '__main__':
    if sys.argv[1] == 'bake': bake(sys.argv[2], sys.argv[3])
    else: preview(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:])
