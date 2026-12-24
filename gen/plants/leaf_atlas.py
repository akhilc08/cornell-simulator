"""Atlas of small leaves and sprays for shrubs, hedges, ivy, clover and flowers. 4 x 4 cells of 512 px, sRGB albedo + shape. Leaf base at the bottom middle, tip up.
Scans: ambientCG LeafSet001 002 004 014 019 022 024 (CC0). Yew, ivy, clover, flowers are drawn here. $GEO gen/plants/leaf_atlas.py
Cells: 0,1 boxwood sprig  2,3 yew spray  4,5 rhododendron leaf  6,7 juniper spray / 8 oval leaf  9 toothed long leaf  10 heart leaf  11 broad toothed leaf / 12 ivy leaf  13 forsythia flower  14 flower truss  15 clover leaf"""
import cv2, os, numpy as np
D = os.path.expanduser("~/scratch/trees/cc0"); O = os.path.expanduser("~/far-above/web/public/gen/plants"); N = 512; SS = 4; rng = np.random.default_rng(5)
lin = lambda c: np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4); srgb = lambda c: np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c, 1e-7)**(1/2.4)-.055)
def scan(k, idx, rot=None, lum=None, turn=False):
    """one leaf or sprig cut from a sheet, stood upright: base down, filling the cell"""
    c = cv2.imread(f"{D}/LeafSet{k}/color.jpg").astype("f4")/255; h, w = c.shape[:2]; a = cv2.resize(cv2.imread(f"{D}/LeafSet{k}/opacity.jpg", 0), (w, h)).astype("f4")/255
    n, lab, st, ce = cv2.connectedComponentsWithStats((cv2.GaussianBlur(a, (0, 0), 3) > .3).astype("u1")); L = [i for i in range(1, n) if st[i][4] > 9000]; L.sort(key=lambda i: (round(ce[i][1]/500), ce[i][0])); i = L[idx % len(L)]
    m = (lab == i).astype("f4"); ys, xs = np.where(m > 0); q = np.stack([xs, ys], 1).astype("f4"); p = q.mean(0); u, s, v = np.linalg.svd(q[::7]-p, full_matrices=False); t = (q-p)@v[0]; o = (q-p)@v[1]
    # the stalk end is the thin one
    wid = lambda lo, hi: np.ptp(o[(t >= lo) & (t <= hi)]) if ((t >= lo) & (t <= hi)).any() else 0
    T0, T1 = t.min(), t.max(); e = (T1-T0)*.12; flip = wid(T0, T0+e) > wid(T1-e, T1); ang = np.degrees(np.arctan2(v[0, 1], v[0, 0])); 
    if turn: flip = not flip
    want = -90 if not flip else 90; S = (N-10)/max(T1-T0, np.ptp(o)); M = cv2.getRotationMatrix2D((0, 0), ang-want, S); r = (q@M[:, :2].T); M[:, 2] = [N/2-(r[:, 0].max()+r[:, 0].min())/2, N-5-r[:, 1].max()]
    f = dict(flags=cv2.INTER_AREA); aa = cv2.warpAffine(a*cv2.dilate(m, np.ones((3, 3), "u1")), M, (N, N), **f); cc = lin(cv2.warpAffine(c, M, (N, N), **f)[..., ::-1])
    g = aa > .6; blur = cv2.GaussianBlur(g.astype("f4"), (0, 0), 5)[..., None]+1e-3; cc = np.where(g[..., None], cc, cv2.GaussianBlur(cc*g[..., None], (0, 0), 5)/blur)
    if lum: cc = cc*(lum/np.average(cc@np.array([.3, .6, .1]), weights=g))
    return cc, aa
def canvas(): return np.zeros((N*SS, N*SS, 3), "f4"), np.zeros((N*SS, N*SS), "f4")
def poly(C, A, P, col, shade=None):
    P = np.array(P)*SS; x0, y0 = np.maximum(np.floor(P.min(0)).astype(int)-2, 0); x1, y1 = np.minimum(np.ceil(P.max(0)).astype(int)+3, A.shape[0])
    if x1 <= x0 or y1 <= y0: return
    m = np.zeros((y1-y0, x1-x0), "u1"); cv2.fillPoly(m, [np.round((P-[x0, y0])*16).astype("i4")], 255, cv2.LINE_AA, 4); k = (m/255.)[..., None].astype("f4"); c = np.array(col, "f4"); r = slice(y0, y1), slice(x0, x1); C[r] = C[r]*(1-k)+(c if shade is None else c*shade[r][..., None])*k; A[r] = np.maximum(A[r], k[..., 0])
def done(C, A):
    a = cv2.resize(A, (N, N), interpolation=cv2.INTER_AREA); c = cv2.resize(C*A[..., None], (N, N), interpolation=cv2.INTER_AREA)/np.maximum(a, 1e-3)[..., None]; g = a > .4; b = cv2.GaussianBlur(g.astype("f4"), (0, 0), 6)[..., None]+1e-3
    return np.where(g[..., None], c, cv2.GaussianBlur(c*g[..., None], (0, 0), 6)/b), a
def yew(seed):
    r = np.random.default_rng(seed); C, A = canvas()
    def shoot(x, y, ang, L, w):
        n = int(L/8.2); d = np.array([np.sin(ang), -np.cos(ang)]); q = np.array([d[1], -d[0]])
        for i in range(n):
            t = i/n; p = np.array([x, y])+d*L*t+q*np.sin(t*3)*3
            for s in (-1, 1):
                l = w*(.55+.45*np.sin(np.pi*min(1, t*1.15+.12)))*r.uniform(.85, 1.1); a2 = r.uniform(.95, 1.2)*(1-.45*t); u = d*np.cos(a2)+q*s*np.sin(a2); v = np.array([u[1], -u[0]]); wd = 4.1*r.uniform(.85, 1.1); b = p+u*l; mid = p+u*l*.5+v*s*-3
                col = np.array([.036, .056, .019])*r.uniform(.75, 1.5)*(1+1.1*max(0, t-.6)*np.array([1.5, 1.35, .7])); poly(C, A, [p-v*wd*.4, mid-v*wd, b-v*wd*.45, b+u*4, b+v*wd*.45, mid+v*wd, p+v*wd*.4], col)
                poly(C, A, [p, mid-v*.9, b, mid+v*.9], col*1.7)
        poly(C, A, [np.array([x, y])-q*3, np.array([x, y])+d*L-q*1, np.array([x, y])+d*L+q*1, np.array([x, y])+q*3], [.07, .075, .03])
    for k, (t, a, L) in enumerate([(.18, .85, 190), (.22, -.8, 200), (.42, .7, 165), (.47, -.72, 170), (.62, .6, 120), (.66, -.55, 115)]): shoot(N/2+r.uniform(-3, 3), N-8-(N-60)*t, a+r.uniform(-.1, .1), L*r.uniform(.85, 1.1), 40)
    shoot(N/2, N-6, r.uniform(-.05, .05), N-60, 44); return done(C, A)
def ivy():
    C, A = canvas(); b = np.array([N/2, N-96.]); K = [(-178, .10), (-160, .30), (-138, .46), (-112, .66), (-86, .80), (-70, .72), (-52, .50), (-40, .56), (-24, .78), (-8, .97), (0, 1.0)]
    K = K+[(-a, r) for a, r in K[::-1][1:]]; i = np.linspace(0, len(K)-1, 260); ang = np.radians(np.interp(i, range(len(K)), [k[0] for k in K])); rad = np.interp(i, range(len(K)), [k[1] for k in K]); w = np.hanning(17); rad = np.convolve(np.pad(rad, 8, "edge"), w/w.sum(), "valid"); teeth = (np.arange(260)*.31) % 1; rad = rad*(.965+.06*teeth)
    q = np.stack([b[0]+np.sin(ang)*rad*265, b[1]-np.cos(ang)*rad*385], 1); no = cv2.resize(rng.random((14, 14)).astype("f4"), (N*SS, N*SS), interpolation=cv2.INTER_CUBIC); poly(C, A, q, [.048, .118, .022], .86+.28*no); Z = np.zeros_like(A)
    for a, r in [(0, .95), (-80, .74), (80, .74), (-128, .44), (128, .44)]:
        e = b+np.array([np.sin(np.radians(a))*265*r, -np.cos(np.radians(a))*385*r]); v = e-b; v /= np.linalg.norm(v); w = np.array([v[1], -v[0]]); poly(C, Z, [b-w*3., e, b+w*3.], [.105, .185, .05])
        for t in np.linspace(.18, .85, 6):
            for s in (-1, 1): p = b+(e-b)*t; k = p+(v*.7+w*s*.72)*78*(1-t*.55)*r; poly(C, Z, [p-v*1.4, k, p+v*1.4], [.078, .15, .034])
    poly(C, A, [b+[-3, -4], b+[3, -4], b+[4, 92], b+[-1, 92]], [.13, .075, .035]); return done(C*(A > .01)[..., None], A)
def clover():
    C, A = canvas(); c0 = np.array([N/2, N/2+6.]); yy, xx = np.mgrid[0:N*SS, 0:N*SS]/SS
    for k in range(3):
        a = np.radians(90+120*k-90+rng.uniform(-5, 5)); d = np.array([np.sin(a), -np.cos(a)]); q = np.array([d[1], -d[0]]); t = np.linspace(0, np.pi*2, 90); r = 118; X = np.sin(t)*r*.92; Y = -np.cos(t)*r+r+6-np.exp(-(X/26)**2)*np.where(np.cos(t) < 0, 30, 0)*1.0; P = c0+d*Y[:, None]+q*X[:, None]
        rr = np.stack([(xx-c0[0])*d[0]+(yy-c0[1])*d[1], (xx-c0[0])*q[0]+(yy-c0[1])*q[1]]); chev = np.exp(-((rr[0]-(100-np.abs(rr[1])*.55))/13)**2); poly(C, A, P, [.05, .135, .022], .85+.35*np.clip(rr[0]/240, 0, 1)); m = np.zeros(A.shape, "u1"); cv2.fillPoly(m, [np.round(P*SS*16).astype("i4")], 1, 8, 4); C += (chev*m*.32)[..., None]*np.array([.12, .17, .1]); poly(C, A, [c0-q*1.6, c0+d*212, c0+q*1.6], [.085, .18, .045])
    return done(C, A)
def petals(n, L, W, col, mid, seed=1, center=None):
    r = np.random.default_rng(seed); C, A = canvas(); c0 = np.array([N/2, N/2.]) if center is None else np.array(center, "f4")
    for k in range(n):
        a = 2*np.pi*k/n+r.uniform(-.12, .12); d = np.array([np.sin(a), -np.cos(a)]); q = np.array([d[1], -d[0]]); t = np.linspace(0, 1, 20); w = W*np.sin(np.pi*np.clip(t*.93+.05, 0, 1))**.75; l = L*r.uniform(.92, 1.06); P = np.concatenate([c0+d*(t*l)[:, None]+q*w[:, None], (c0+d*(t*l)[:, None]-q*w[:, None])[::-1]]); poly(C, A, P, np.array(col)*r.uniform(.85, 1.1)); poly(C, A, [c0-q*2, c0+d*l*.85, c0+q*2], np.array(col)*.72)
    cv2.circle(C, tuple(int(v*SS) for v in c0), int(16*SS), tuple(map(float, mid)), -1); cv2.circle(A, tuple(int(v*SS) for v in c0), int(16*SS), 1., -1); return done(C, A)
def truss():
    r = np.random.default_rng(9); C = np.zeros((N, N, 3), "f4"); A = np.zeros((N, N), "f4")
    for k in range(34):
        a = r.uniform(0, 6.28); d = 170*np.sqrt(r.uniform(0, 1)); c, m = petals(5, 200, 95, [.62, .3, .5], [.5, .42, .3], 20+k); s = r.uniform(.28, .36); M = np.array([[s, 0, N/2+np.cos(a)*d-N*s/2], [0, s, N/2+np.sin(a)*d-N*s/2]]); c2 = cv2.warpAffine(c.astype("f4"), M, (N, N), flags=cv2.INTER_AREA); m2 = cv2.warpAffine(m, M, (N, N), flags=cv2.INTER_AREA)[..., None]; C = C*(1-m2)+c2*(.75+.25*k/34)*m2; A = np.maximum(A, m2[..., 0])
    return C, A
cells = [scan("002", 0, lum=.075, turn=True), scan("002", 4, lum=.075, turn=True), yew(1), yew(2), scan("022", 1, lum=.075), scan("022", 4, lum=.075), scan("019", 1, lum=.05), scan("019", 2, lum=.05),
  scan("024", 1, lum=.09), scan("001", 0, lum=.09), scan("004", 1, lum=.075), scan("014", 2, lum=.09, turn=True), ivy(), petals(4, 235, 62, [.78, .55, .02], [.6, .38, .02]), truss(), clover()]
im = np.zeros((4*N, 4*N, 4), "f4")
for i, (c, a) in enumerate(cells): y, x = divmod(i, 4); im[y*N:(y+1)*N, x*N:(x+1)*N, :3] = srgb(np.clip(c, 0, 1)); im[y*N:(y+1)*N, x*N:(x+1)*N, 3] = a
v = (im*255+.5).clip(0, 255).astype("u1"); cv2.imwrite(O+"/leaves.webp", v[..., [2, 1, 0, 3]], [cv2.IMWRITE_WEBP_QUALITY, 90]); print(round(os.path.getsize(O+"/leaves.webp")/1e3), "kB")
pv = v[..., [2, 1, 0]]*(v[..., 3:]/255.)+90*(1-v[..., 3:]/255.); cv2.imwrite(os.path.expanduser("~/scratch/grass/atlas2.jpg"), cv2.resize(pv.astype("u1"), (1400, 1400), interpolation=cv2.INTER_AREA))
