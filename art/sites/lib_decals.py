"""Marks on the ground in one picture: worn paint, stains, leaf prints, cracks, gum, moss, chalk. All drawn here from noise.
RECTS[name] = (u0, v0, u1, v1, width m, height m). Use: s.decal('shoe', x, y, yaw, tint=...). After a change run once on the second machine:  $GEO art/sites/lib_decals.py   (writes gen/sites/decal-a.ktx2 and a look at it)"""
import math, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); ATLAS = 'decal-a.ktx2'; N = 2048
# name -> x, y, w, h in pixels, width in metres (height follows)
BOX = dict(emblem=(8, 8, 1000, 1000, 3.0), shoe_l=(1020, 8, 104, 240, .20), shoe_r=(1136, 8, 104, 240, .20), chalk1=(1256, 8, 780, 300, 2.0), chalk2=(1256, 320, 780, 300, 2.0),
           leaf1=(1020, 260, 110, 110, .13), leaf2=(1140, 260, 110, 110, .14), leaf3=(1020, 380, 110, 110, .12), leaf4=(1140, 380, 110, 110, .11), rust=(1020, 500, 230, 230, .5), oil=(1020, 740, 230, 230, .45),
           tide1=(1256, 640, 380, 380, 1.5), tide2=(1650, 640, 380, 380, 1.3), crack1=(8, 1024, 1010, 90, 2.2), crack2=(8, 1124, 1010, 90, 2.4), crack3=(8, 1224, 1010, 90, 1.8), craze=(1030, 1030, 480, 480, 1.4), gum=(1520, 1030, 250, 250, .8), drops=(1780, 1030, 250, 250, .7),
           moss=(8, 1324, 1010, 60, 1.6), seal1=(8, 1394, 1010, 60, 1.9), seal2=(8, 1464, 1010, 60, 1.7), scuff=(1520, 1290, 510, 220, 1.1), arrow=(8, 1540, 300, 480, .9), flour=(320, 1540, 480, 480, 1.6), tyre=(810, 1540, 1220, 60, 3.0), litter=(810, 1610, 420, 420, .8))
RECTS = {k: (x / N, y / N, (x + w) / N, (y + h) / N, m, m * h / w) for k, (x, y, w, h, m) in BOX.items()}


def draw():
    import numpy as np, cv2
    from PIL import Image, ImageDraw, ImageFont
    r = np.random.default_rng(11); A = np.zeros((N, N, 4), np.float32); F = os.path.join(ROOT, 'art/kit/fonts'); fonts = sorted(os.listdir(F)); pick = lambda *k: next(os.path.join(F, f) for q in k for f in fonts if q.lower() in f.lower() and f.lower().endswith(('.ttf', '.otf')))
    def cloud(h, w, size, beta=1.7, seed=None):
        """noise with features up to `size` pixels, unit variance"""
        q = np.random.default_rng(r.integers(1 << 30) if seed is None else seed); n = max(64, int(2 ** math.ceil(math.log2(max(h, w))))); f = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.fftfreq(n)[None]); f[0, 0] = 1; z = np.fft.ifft2(np.fft.fft2(q.normal(size=(n, n))) * (f > 1 / max(size, 2)) * f ** (-beta)).real; z = z[:h, :w]; return (z - z.mean()) / (z.std() + 1e-9)
    def cells(h, w, size):
        """distance to the nearest of scattered points, 0..1: stones of an asphalt"""
        k = max(4, int(h * w / size ** 2)); p = np.c_[r.uniform(0, h, k), r.uniform(0, w, k)]; from scipy.spatial import cKDTree; y, x = np.mgrid[:h, :w]; d, _ = cKDTree(p).query(np.c_[y.ravel(), x.ravel()]); return (d.reshape(h, w) / size).clip(0, 1)
    ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); lin = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
    def put(name, rgb, a): x, y, w, h, _ = BOX[name]; A[y:y + h, x:x + w, :3] = rgb; A[y:y + h, x:x + w, 3] = np.clip(a, 0, 1)
    def mask(name, fn, ss_=4): x, y, w, h, m = BOX[name]; im = Image.new('L', (w * ss_, h * ss_)); fn(ImageDraw.Draw(im), w * ss_, h * ss_); return np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255
    def worn(m, wear, ppm, seed=None):
        """Paint after a year on rough asphalt: gone from the tops of the stones first, thin where feet go. ppm: pixels a metre"""
        h, w = m.shape; low = cloud(h, w, .5 * ppm, 1.6); mid = cloud(h, w, .06 * ppm, 1.2); st = cells(h, w, max(2.2, .011 * ppm)); g = 1.25 * (1 - st) + .42 * mid + .55 * low; a = ss(-.42, .12, 1.55 - wear * 1.6 - g * .62); soft = cv2.GaussianBlur(m, (0, 0), 1.1); return a * ss(.35, .65, soft + .10 * cloud(h, w, .03 * ppm, 1.)) * .97
    def tone(h, w, base, ppm): return np.clip(base * np.exp(.07 * cloud(h, w, .3 * ppm) + .05 * cloud(h, w, .02 * ppm, .8))[..., None], 0, 1)
    # footprints: one mask, tinted white or red
    for n, sg in (('shoe_l', 1), ('shoe_r', -1)):
        def shoe(d, w, h, sg=sg):
            t = np.linspace(0, 2 * np.pi, 80); s = w / 104; cx = w / 2; y = np.sin(t); x = np.cos(t); W = 40 * (1 + .15 * y) * (1 - .1 * np.cos(2 * t)); d.polygon([(cx + sg * 5 * s * b + a * q * s, (88 - 74 * b) * s) for a, b, q in zip(x, y, W)], fill=255); d.polygon([(cx - sg * 2 * s + 33 * s * a, (200 - 29 * min(b, .86)) * s) for a, b in zip(x, y)], fill=255)
        m = mask(n, shoe); put(n, tone(*m.shape, lin('#e9e7e0'), 520), worn(m, .47, 520))
    # the emblem on the path between the statues
    def tri(d, w, h): d.polygon([(w * .04, h * .93), (w * .96, h * .93), (w * .5, h * .03)], fill=255)
    def disc(d, w, h): d.ellipse((w * .19, h * .31, w * .81, h * .93), fill=255)
    f = ImageFont.truetype(pick('garamond', 'cinzel'), 4 * 235)
    try: f.set_variation_by_axes([700] + [a['default'] for a in f.get_variation_axes()[1:]])
    except Exception: pass
    def year(d, w, h): q = d.textbbox((0, 0), '1865', font=f); d.text((w / 2 - (q[2] + q[0]) / 2, h * .62 - (q[3] + q[1]) / 2), '1865', font=f, fill=255)
    T, D, Y = mask('emblem', tri), mask('emblem', disc), mask('emblem', year); w_, h_ = 1000, 1000; red, white = lin('#b2353f'), lin('#e6e4dc'); C = tone(h_, w_, np.ones(3, np.float32), 333); c = red[None, None] * (1 - D[..., None]) + white[None, None] * D[..., None]; c = c * (1 - Y[..., None]) + red[None, None] * Y[..., None]; put('emblem', np.clip(c * C, 0, 1), worn(np.maximum(T, D), .40, 333))
    # tannin prints of leaves that lay on wet concrete
    def leaf(kind):
        def g(d, w, h):
            t = np.linspace(0, 2 * np.pi, 220); lob = {0: 1 + .42 * np.cos(5 * t) + .12 * np.cos(15 * t), 1: 1 + .30 * np.cos(7 * t) + .10 * np.cos(21 * t), 2: 1 + .05 * np.cos(24 * t), 3: 1 + .04 * np.cos(30 * t)}[kind]; e = {0: (1, 1), 1: (.72, 1.05), 2: (.55, 1.1), 3: (.62, 1.0)}[kind]; d.polygon([(w / 2 + .33 * w * a * math.cos(q) * e[0], h * .47 + .33 * h * a * math.sin(q) * e[1]) for a, q in zip(lob, t)], fill=255); d.line([(w / 2, h * .5), (w * .53, h * .96)], fill=255, width=max(2, w // 60))
        return g
    for i in range(4): n = f'leaf{i + 1}'; m = mask(n, leaf(i)); h, w = m.shape; e = cv2.GaussianBlur(m, (0, 0), 3) ; rim = np.clip(m - cv2.GaussianBlur(m, (0, 0), 6), 0, 1); put(n, lin('#5d432c'), (cv2.GaussianBlur(m, (0, 0), 1.6) * .34 + rim * .5) * np.clip(1 + .4 * cloud(h, w, 30), 0, 2) * .8)
    # rust, oil, tide marks, drops, gum
    def radial(n): x, y, w, h, m = BOX[n]; v, u = np.mgrid[:h, :w]; return np.hypot((u - w / 2) / (w / 2), (v - h / 2) / (h / 2)), h, w
    d, h, w = radial('rust'); q = d + .22 * cloud(h, w, 120) * .5; put('rust', tone(h, w, lin('#7c4a26'), 460), ss(.72, .1, q) * .6 * np.clip(1 + .35 * cloud(h, w, 20), .2, 2)); d, h, w = radial('oil'); q = d + .10 * cloud(h, w, 140); put('oil', lin('#1d1c1b'), (ss(.75, .3, q) * .5 + .25 * ss(.12, 0, abs(q - .72))) * np.clip(1 + .25 * cloud(h, w, 14, 1.), .2, 2))
    for n in ('tide1', 'tide2'): d, h, w = radial(n); q = d + .19 * cloud(h, w, 260); put(n, lin('#5f584c'), .13 * ss(.74, .45, q) + .22 * ss(.05, 0, abs(q - .68)) * (.6 + .4 * cloud(h, w, 60)).clip(0, 1.4) + .10 * ss(.04, 0, abs(q - .5)))
    for n, k, lo, hi, col, op in (('gum', 26, 2.5, 6.5, '#34312d', .72), ('drops', 60, 1.2, 9, '#4b443a', .42)):
        x, y, w, h, m = BOX[n]; g = np.zeros((h, w), np.float32); v, u = np.mgrid[:h, :w]
        for _ in range(k): cx, cy = np.clip(r.normal(w / 2, w * .2, 2), 14, w - 14); R = r.uniform(lo, hi) * (.5 if r.random() < .6 else 1); a = r.uniform(.7, 1.3); g = np.maximum(g, ss(R + 1.2, R - 1.2, np.hypot((u - cx) * a, (v - cy) / a) + .6 * cloud(h, w, 9, 1., 5)) * r.uniform(.5, 1))
        put(n, lin(col), g * op)
    # cracks: a walk that never jumps, with side branches; seal: tar poured over one
    def crackline(d, w, h, wd, branches=5, amp=.13):
        k = 90; x = np.linspace(.01, .99, k) * w; y = h / 2 + np.cumsum(r.normal(0, 1, k)) * h * .035; y -= np.linspace(y[0] - h / 2, y[-1] - h / 2, k); y = np.clip(y + r.normal(0, h * .025, k), h * .12, h * .88); d.line(list(zip(x, y)), fill=255, width=wd, joint='curve')
        for _ in range(branches): i = int(r.integers(5, k - 5)); L = int(r.integers(4, 12)); a = r.choice([-1, 1]) * r.uniform(.5, 1.3); X = [x[i]]; Y = [y[i]]; [(X.append(X[-1] + (x[1] - x[0]) * math.cos(a) * r.uniform(.6, 1.4)), Y.append(float(np.clip(Y[-1] + (x[1] - x[0]) * math.sin(a) * r.uniform(.3, 1.2), 2, h - 2)))) for _ in range(L)]; d.line(list(zip(X, Y)), fill=255, width=max(2, int(wd * .6)))
    for i, n in enumerate(('crack1', 'crack2', 'crack3')): m = mask(n, lambda d, w, h: crackline(d, w, h, 13 - 2 * i, 4 + 2 * i)); h, w = m.shape; s = cv2.GaussianBlur(m, (0, 0), 3.2); put(n, lin('#211d18'), np.maximum(m * np.clip(.86 + .25 * cloud(h, w, 60), .15, 1), s * .30))
    x, y, w, h, m_ = BOX['craze']; c0 = np.zeros((h, w), np.float32); from scipy.spatial import Voronoi; p = np.c_[r.uniform(-20, w + 20, 95), r.uniform(-20, h + 20, 95)]; V = Voronoi(p); im = Image.new('L', (w * 4, h * 4)); dd = ImageDraw.Draw(im); wob = cloud(h + 60, w + 60, 26) * 2.4
    for a, b in V.ridge_vertices:
        if a < 0 or b < 0: continue
        P, Q = V.vertices[a], V.vertices[b]; t = np.linspace(0, 1, 9)[:, None]; L = P + (Q - P) * t; L = L + np.stack([wob[np.clip(L[:, 1], 0, h).astype(int), np.clip(L[:, 0], 0, w).astype(int)], wob[np.clip(L[:, 0], 0, w).astype(int) % h, np.clip(L[:, 1], 0, h).astype(int)]], 1) * np.sin(np.pi * t); dd.line([tuple(v * 4) for v in L], fill=int(r.uniform(120, 255)), width=int(r.integers(5, 12)))
    m = np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255; d, *_ = radial('craze'); fade = ss(.98, .55, d + .16 * cloud(h, w, 180)); put('craze', lin('#1f1c18'), np.maximum(m, .28 * cv2.GaussianBlur(m, (0, 0), 3)) * fade * .9)
    x, y, w, h, m_ = BOX['moss']; v = abs(np.arange(h) - h / 2)[:, None] / (h / 2) * np.ones((1, w)); z = cloud(h, w, 60, 1.1); a = ss(.55, -.1, v * 1.5 - .45 * z + .25 * cloud(h, w, 300)); put('moss', tone(h, w, lin('#46552a'), 600) * (1 + .2 * cloud(h, w, 5, .5))[..., None].clip(.4, 1.6), a * .92)
    for n in ('seal1', 'seal2'):
        x, y, w, h, m_ = BOX[n]; c = h / 2 + 6 * cloud(4, w, 500)[1] ; v = np.abs(np.arange(h)[:, None] - c[None]); W = 13 + 3.5 * cloud(4, w, 90)[2]; put(n, tone(h, w, lin('#1a1a1b'), 530), ss(1.6, -1.2, v - W[None] - 1.2 * cloud(h, w, 9, 1.)) * .93)
    x, y, w, h, m_ = BOX['scuff']; z = np.zeros((h, w), np.float32)
    for _ in range(26): L = r.uniform(30, 200); X, Y = r.uniform(20, w - 20), r.uniform(12, h - 12); a = r.normal(0, .5); p0 = (int(X - L / 2 * math.cos(a)), int(Y - L / 2 * math.sin(a))); p1 = (int(X + L / 2 * math.cos(a)), int(Y + L / 2 * math.sin(a))); t = np.zeros((h, w), np.float32); cv2.line(t, p0, p1, float(r.uniform(.3, 1)), int(r.integers(1, 4)), cv2.LINE_AA); z = np.maximum(z, t)
    put('scuff', lin('#2b2925'), cv2.GaussianBlur(z, (0, 0), .8) * np.clip(.55 + .5 * cloud(h, w, 10, 1.), 0, 1) * .6); x, y, w, h, m_ = BOX['tyre']; v = np.arange(h)[:, None] * np.ones((1, w)); tr = ss(.9, .5, abs(v - h / 2) / (h / 2)) * (.55 + .45 * (np.sin(np.arange(w)[None] * .55 + (v // 9 % 2) * 2.2) > -.2)); put('tyre', lin('#2a2826'), tr * ss(0, .15, np.arange(w)[None] / w) * ss(1, .8, np.arange(w)[None] / w) * np.clip(.5 + .5 * cloud(h, w, 40), 0, 1) * .5)
    # chalk advertisements, the kind that cover Ho Plaza
    hand = ImageFont.truetype(pick('jost', 'franklin'), 4 * 96); small = ImageFont.truetype(pick('jost', 'franklin'), 4 * 52)
    for n, (a, b, col) in (('chalk1', ('A CAPPELLA', 'SAT 8PM  bring friends!', '#f0eef2')), ('chalk2', ('BAKE SALE', 'today till 3', '#f3d9e2'))):
        def g(d, w, h, a=a, b=b):
            for txt, ft, y0 in ((a, hand, .06), (b, small, .60)):
                X = w * .05 + r.uniform(0, .08) * w
                for ch in txt: q = ft.getlength(ch); lay = Image.new('L', (int(q * 2 + 80), int(ft.size * 1.8))); ImageDraw.Draw(lay).text((40, 20), ch, font=ft, fill=255, stroke_width=6); lay = lay.rotate(r.normal(0, 4), resample=Image.BICUBIC); d._image.paste(255, (int(X - 40), int(h * y0 + r.normal(0, 14))), lay); X += q * 1.12
            d.line([(w * .05, h * .92 + r.normal(0, 10)), (w * .4, h * .95), (w * .8, h * .91)], fill=255, width=16)
        m = mask(n, g); h, w = m.shape; e = cv2.GaussianBlur(m, (0, 0), 1.2); edge = np.clip(m - .55 * cv2.erode(m, np.ones((7, 7), np.uint8)), 0, 1); put(n, lin(col), np.clip(edge * 1.15 + .16 * cv2.GaussianBlur(m, (0, 0), 5), 0, 1) * ss(-.7, .35, cloud(h, w, 5, .7) + .35 * cloud(h, w, 60)) * .85)
    def arr_(d, w, h): d.polygon([(w * .5, h * .03), (w * .92, h * .42), (w * .64, h * .42), (w * .64, h * .97), (w * .36, h * .97), (w * .36, h * .42), (w * .08, h * .42)], fill=255)
    m = mask('arrow', arr_); put('arrow', tone(*m.shape, lin('#e4e2d8'), 330), worn(m, .55, 330)); d, h, w = radial('flour'); put('flour', lin('#d9d3c4'), ss(.9, .2, d + .3 * cloud(h, w, 120)) * np.clip(.5 + .6 * cloud(h, w, 9, .8), 0, 1) * .3)
    x, y, w, h, m_ = BOX['litter']; g = np.zeros((h, w), np.float32); col = np.zeros((h, w, 3), np.float32) + lin('#5a4630')       # crumbs: bud scales, twigs, bits of leaf
    for _ in range(230): X, Y = np.clip(r.normal(.5, .2, 2), .03, .97) * [w, h]; L = r.uniform(2, 13) if r.random() < .75 else r.uniform(14, 40); a = r.uniform(0, 3.14); t = np.zeros((h, w), np.float32); q = (int(X + L * math.cos(a)), int(Y + L * math.sin(a))); cv2.line(t, (int(X), int(Y)), q, 1., int(r.integers(1, 4)) if L < 14 else 1, cv2.LINE_AA); c = lin(r.choice(['#5a4630', '#7b6242', '#3d3022', '#8b7a52', '#6a4a2a'])); col = np.where(t[..., None] > .2, c, col); g = np.maximum(g, t)
    put('litter', col, g * .9)
    return A


def main():
    import numpy as np, cv2
    A = draw(); G = os.path.join(ROOT, 'web/public/gen/sites'); T = os.path.expanduser('~/scratch/sites/tmp'); os.makedirs(T, exist_ok=True); os.makedirs(G, exist_ok=True); B = (np.clip(A, 0, 1) * 255 + .5).astype(np.uint8)
    for k, (x, y, w, h, _) in BOX.items():      # colour runs on past the edge of each picture, so that small mipmaps have no dark rim
        m = B[y:y + h, x:x + w]; c = m[..., :3].reshape(-1, 3)[(m[..., 3].ravel() > 40)]; c = np.median(c, 0) if len(c) else m[..., :3].reshape(-1, 3).mean(0); y0, y1, x0, x1 = max(0, y - 4), min(N, y + h + 4), max(0, x - 4), min(N, x + w + 4); q = B[y0:y1, x0:x1]; pad = np.ones(q.shape[:2], bool); pad[y - y0:y - y0 + h, x - x0:x - x0 + w] = False; q[pad, :3] = c
    p = f'{T}/decal-a.png'; cv2.imwrite(p, B[..., [2, 1, 0, 3]]); r = subprocess.run([os.path.expanduser('~/opt/ktx/bin/toktx'), '--t2', '--encode', 'etc1s', '--clevel', '4', '--qlevel', '255', '--genmipmap', '--assign_oetf', 'srgb', '--target_type', 'RGBA', f'{G}/{ATLAS}', p], capture_output=True, text=True, env=dict(os.environ, LD_LIBRARY_PATH=os.path.expanduser('~/opt/ktx/lib'))); print(r.stderr[-400:] or 'ok', os.path.getsize(f'{G}/{ATLAS}') // 1024, 'KB')
    bg = np.full((N, N, 3), 118, np.float32); bg[1024:1300, :] = 160; bg[260:1024, 1010:] = 165; a = B[..., 3:] / 255.; v = bg * (1 - a) + B[..., :3] * a; os.makedirs(os.path.expanduser('~/scratch/sites/look'), exist_ok=True); cv2.imwrite(os.path.expanduser('~/scratch/sites/look/decals.jpg'), cv2.resize(v[..., ::-1], (1500, 1500), interpolation=cv2.INTER_AREA), [1, 90])
if __name__ == '__main__': main()
