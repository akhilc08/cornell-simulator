"""Impostors: every tree seen from 8 x 8 directions over the upper half sphere (hemi-octahedral), 128 px each, as material data that the shader lights and colours by season.
  impostor-a  leaves: light and dark of the blade / 2, random (drop order, hue), sky seen, coverage
  impostor-b  normal xy in the frame of the picture (z to the viewer), depth towards the viewer, limb random
  impostor-c  wood without leaves: normal xy, brightness of the bark / 0.5, coverage
usage: impostor.py [file...]   bakes the given trees (or all), then writes the layers of all baked trees. Run with ~/opt/trees-venv/bin/python"""
import sys, os, json, glob, numpy as np, moderngl, cv2
H = os.path.expanduser('~/'); RAW = H + 'scratch/trees/raw/'; TEX = H + 'scratch/trees/tex/'; IMP = H + 'scratch/trees/imp/'; GEN = H + 'far-above/web/public/gen/trees/'; os.makedirs(IMP, exist_ok=True)
N, F, SS = 8, 128, 8
VS = '''#version 330
uniform mat3 B; uniform vec3 C; uniform float R, px; uniform int kind; in vec3 p, n; in vec2 uv; in vec4 c; out vec3 P, Nn; out vec2 U; out vec4 K; flat out float cov;
void main(){ vec3 q = p - C; cov = 1.; if (kind == 1) { vec3 v = B[2], s = normalize(cross(n, v)); float r = uv.y * .001, w = max(r, .55 * px); cov = r / w; q += s * uv.x * w; Nn = s * uv.x; } else Nn = n;
  P = transpose(B) * q; U = uv; K = c; gl_Position = vec4(P.xy / R, -P.z / (R * 1.3), 1.); }'''
FS = '''#version 330
uniform sampler2D ta, tb; uniform mat3 B; uniform float R, lum; uniform int kind, mode; uniform vec3 limb, twig; in vec3 P, Nn; in vec2 U; in vec4 K; flat in float cov; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1;
float tri(float x){ return abs(fract(x * .5) * 2. - 1.); } float h2(vec2 p){ return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
void main(){ vec3 n = normalize(transpose(B) * normalize(Nn));
  if (kind < 2) { if (cov < h2(gl_FragCoord.xy)) discard; if (mode == 0) { o0 = o1 = vec4(0.); return; } float l = .11; if (kind == 0) { vec3 a = pow(texture(ta, U).rgb, vec3(2.2)); l = mix(dot(limb, vec3(.33, .5, .17)), dot(a, vec3(.33, .5, .17)), smoothstep(.1, .55, K.y)); }
    else { l = mix(dot(twig, vec3(.33, .5, .17)), dot(limb, vec3(.33, .5, .17)), smoothstep(2.5, 7., U.y)); n = normalize(vec3(n.xy, sqrt(max(1. - dot(n.xy, n.xy), .02)))); } if (n.z < 0.) n = -n; o0 = vec4(n.xy * .5 + .5, l * 2., 1.); o1 = vec4(0.); return; }
  vec4 a = texture(ta, U), b = texture(tb, U); if (a.a < .5) discard; vec3 fn = normalize(cross(dFdx(P), dFdy(P))); if (fn.z < 0.) fn = -fn; vec2 sx = dFdx(U), sy = dFdy(U); vec3 A = cross(dFdy(P), fn), D = cross(fn, dFdx(P)); vec3 T = A * sx.x + D * sy.x, Bt = A * sx.y + D * sy.y; float k = inversesqrt(max(max(dot(T, T), dot(Bt, Bt)), 1e-20)); vec2 m = b.xy * 2. - 1.;
  vec3 l = normalize(T * k * m.x + Bt * k * m.y + fn * sqrt(max(1. - dot(m, m), .06))); if (n.z < 0.) n = -n; n = normalize(mix(l, n, .5)); float L = dot(pow(a.rgb, vec3(2.2)), vec3(.3, .59, .11)) / lum;
  o0 = vec4(L * .5, tri(b.z + K.y * 2.), K.x, 1.); o1 = vec4(n.xy * .5 + .5, P.z / (2. * R) + .5, K.z); }'''
def oct_dir(i, j): x, y = i / (N - 1) * 2 - 1, j / (N - 1) * 2 - 1; a, b = (x + y) / 2, (y - x) / 2; v = np.array([a, 1 - abs(a) - abs(b), b]); return v / np.linalg.norm(v)
def basis(d): r = np.cross([0, 1., 0], d); r = r / np.linalg.norm(r) if np.linalg.norm(r) > 1e-4 else np.array([1., 0, 0]); return np.stack([r, np.cross(d, r), d], 1)
class Baker:
    def __init__(s):
        s.x = moderngl.create_context(standalone=True, backend='egl', require=330); s.p = s.x.program(vertex_shader=VS, fragment_shader=FS); s.x.enable(moderngl.DEPTH_TEST); s.tx = {}; W = F * SS; s.T = [s.x.texture((W, W), 4, dtype='f2') for _ in range(2)]; s.fb = s.x.framebuffer(s.T, s.x.depth_renderbuffer((W, W)))
    def tex(s, f):
        if f not in s.tx: im = cv2.imread(TEX + f + '.0.png', -1); im = im[..., [2, 1, 0, 3]].copy(); t = s.x.texture(im.shape[1::-1], 4, im.tobytes()); t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); s.tx[f] = t
        return s.tx[f]
    def set(s, k, v):
        if k in s.p: s.p[k].write(np.asarray(v, 'f4').tobytes()) if not np.isscalar(v) else s.p[k].__setattr__('value', v)
    def bake(s, f, sp, limb, twig):
        z = np.load(RAW + f + '.npz'); parts = {}
        for k in ('bark', 'twigs', 'leaves'):
            v = np.c_[z[k + '_p'], z[k + '_n'], z[k + '_u'], z[k + '_c']].astype('f4'); parts[k] = s.x.vertex_array(s.p, [(s.x.buffer(v.tobytes()), '3f 3f 2f 4f', 'p', 'n', 'uv', 'c')], s.x.buffer(z[k + '_f'].astype('i4').tobytes()))
        P = np.r_[z['leaves_p'], z['bark_p'][z['bark_p'][:, 1] > -.05]]; lo, hi = P.min(0), P.max(0); C = np.array([0, (max(lo[1], 0) + hi[1]) / 2, 0]); R = float(np.linalg.norm(P - C, axis=1).max() * 1.01); A = np.zeros((N * F, N * F, 4), np.float32); B = A.copy(); W = A.copy()
        s.set('C', C); s.p['R'].value = R; s.p['px'].value = 2 * R / (F * SS); s.p['lum'].value = sp['lum']; s.set('limb', limb); s.set('twig', twig)
        for j in range(N):
            for i in range(N):
                M = basis(oct_dir(i, j)); s.p['B'].write(M.T.astype('f4').tobytes()); r = []
                for mode in (0, 1):
                    s.fb.use(); s.fb.clear(0, 0, 0, 0); s.p['mode'].value = mode; s.tex(f"bark_{sp['bark']}_a").use(0); s.p['ta'].value = 0; s.p['kind'].value = 0; parts['bark'].render(); s.p['kind'].value = 1; parts['twigs'].render()
                    if mode == 0: s.tex(sp['leaf'] + '_0a').use(0); s.tex(sp['leaf'] + '_0b').use(1); s.p['tb'].value = 1; s.p['kind'].value = 2; parts['leaves'].render()
                    for t in s.T[:2 - mode]: t.build_mipmaps(); r.append(np.nan_to_num(np.frombuffer(t.read(level=3), 'f2').reshape(F, F, 4).astype(np.float32), nan=0., posinf=0., neginf=0.))
                y, x = slice(j * F, (j + 1) * F), slice(i * F, (i + 1) * F); a = r[0][..., 3:]; d = np.maximum(a, 1e-4); A[y, x] = np.dstack([r[0][..., :3] / d, a]); B[y, x] = np.where(a > .003, r[1] / d, [.5, .5, .5, .5]); w = r[2][..., 3:]; W[y, x] = np.dstack([np.where(w > .003, r[2][..., :3] / np.maximum(w, 1e-4), [.5, .5, .25]), w])
        for v in parts.values(): v.release()
        A[..., :3] = grow(A[..., :3], A[..., 3]); B = np.dstack([grow(B[..., :3], A[..., 3]), B[..., 3]]); W[..., :3] = grow(W[..., :3], W[..., 3]); np.savez_compressed(IMP + f + '.npz', a=(A.clip(0, 1) * 255).round().astype(np.uint8), b=(B.clip(0, 1) * 255).round().astype(np.uint8), c=(W.clip(0, 1) * 255).round().astype(np.uint8), C=C[1], R=R); print(f, 'R %.2f' % R, 'leaf cover %.2f' % A[..., 3].mean(), flush=True)
def half(x): n = x.shape[0] // 2; w = np.maximum(x[..., 3:], .002); c = (x[..., :3] * w).reshape(n, 2, n, 2, 3).sum((1, 3)) / w.reshape(n, 2, n, 2, 1).sum((1, 3)); return np.dstack([c, x[..., 3].reshape(n, 2, n, 2).mean((1, 3))])
def grow(c, a):
    w = (a > .01).astype(np.float32); o = c * w[..., None]
    for k in (3, 7, 15):
        b = cv2.blur(o, (k, k)); bw = cv2.blur(w, (k, k)); g = (w < .5) & (bw > 1e-3); o[g] = (b / np.maximum(bw, 1e-6)[..., None])[g]; w[g] = 1
    m = c[a > .01].mean(0) if (a > .01).any() else np.zeros(3); o[w < .5] = m; return o
def sheets():
    order = [f for f in ORDER if os.path.exists(IMP + f + '.npz')]; L = {}; info = []; tmp = IMP + 'png/'; os.makedirs(tmp, exist_ok=True); [os.remove(x) for x in glob.glob(tmp + '*')]
    for i, f in enumerate(order):
        z = np.load(IMP + f + '.npz'); L[f] = i; info.append([round(float(z['C']), 3), round(float(z['R']), 3)])
        for k in 'abc':
            x = z[k].astype(np.float32); lv = 0
            while True:
                cv2.imwrite(f'{tmp}{k}.{lv}.{i:03d}.png', x[..., [2, 1, 0, 3]].round().astype(np.uint8)); lv += 1
                if x.shape[0] / N <= 8: break
                n = x.shape[0] // 2; w = np.maximum(x[..., 3:], 1.) if k != 'b' else np.ones_like(x[..., 3:]); c = (x[..., :3] * w).reshape(n, 2, n, 2, 3).sum((1, 3)) / w.reshape(n, 2, n, 2, 1).sum((1, 3)); x = np.dstack([c, x[..., 3].reshape(n, 2, n, 2).mean((1, 3))])
    json.dump(dict(grid=N, frame=F, layers=L, size=info), open(GEN + 'impostors.json', 'w')); print(len(order), 'layers')
if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from species import SPECIES; from palette import P
    ORDER = [f'{k}_{i + 1}' for k, s in SPECIES.items() for i in range(len(s['v'])) if s['v'][i].get('imp', True)]; b = None
    for f in sys.argv[1:] or ORDER:
        k = f.rsplit('_', 1)[0]; s = SPECIES[k]
        if not os.path.exists(RAW + f + '.npz') or f == 'none': continue
        b = b or Baker(); b.bake(f, dict(leaf=s['leaf'], bark=s['bark'], lum=json.load(open(f"{TEX}{s['leaf']}.json"))['lum']), P[k]['limb'], P[k]['twig'])
    sheets()
