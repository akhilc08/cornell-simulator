"""Raw bake -> gen/light/*. args: any of  ref sky ground bounce json  (default all), --q N for the AVIF quality.

light.json    where everything is: boxes, layers, slices, atlas tiles, keyframes
ref.bin       2 m reference ground (int16, 1/64 m around 244 m, left-up predictor, two byte planes, deflate). All heights in the volumes count from it.
sky.ktx2      texture array 768 x 896, RGBA = sqrt of sky share. Per level: slices with leaves (+x -x +z -z), bare (same), up face (leaf i, bare i, leaf i+1, bare i+1)
sky-lo.ktx2   the outer two levels at half size, for the first seconds
ground.ktx2   0.5 m map with mips: r = sqrt sky share with leaves, g = bare, b = lamp light at night (sqrt, 1 = 60 lux)
b/<season>-<k>.avif, b/<season>-sky.avif   bounce light, sqrt of irradiance per unit of sun (sky). Atlas of 192 x 224 tiles, 12 across: level, face (+x -x +y -y +z -z), layer"""
import os, sys, json, zlib, subprocess, shutil, tempfile, time, numpy as np, cv2, concurrent.futures as cf
from PIL import Image
from fa import SKY, BNC, GND, SETS, SKY_H, BNC_H, WD
IN = os.path.expanduser("~/scratch/light/bake/"); GEN = os.path.expanduser("~/far-above/web/public/gen/light/"); os.makedirs(GEN+"b", exist_ok=True)
KTX = os.path.expanduser("~/opt/ktx/bin/ktx"); LIB = dict(os.environ, LD_LIBRARY_PATH=os.path.expanduser("~/opt/ktx/lib"))
TW, TH, BW, BH, COLS = 768, 896, 192, 224, 12
u8 = lambda v: (np.sqrt(np.clip(v, 0, 1))*255+.5).astype(np.uint8)


DRY = "--meta" in sys.argv      # only rewrite light.json


def ktx(path, imgs, size, levels=1, rdo=.6):
    """imgs: list of RGBA arrays, one per array layer, or one per mip level when levels > 1."""
    if DRY: return
    t = tempfile.mkdtemp(dir=IN); w, h = size; files = []
    for k, m in enumerate(imgs): f = f"{t}/{k:03d}.raw"; m.tofile(f); files.append(f)
    cmd = [KTX, "create", "--format", "R8G8B8A8_UNORM", "--raw", "--width", str(w), "--height", str(h), "--assign-tf", "linear", "--encode", "uastc", "--uastc-quality", "2", "--uastc-rdo", "--uastc-rdo-l", str(rdo), "--uastc-rdo-d", "8192", "--zstd", "20"]
    if levels > 1: cmd += ["--levels", str(levels)]
    elif len(imgs) > 1: cmd += ["--layers", str(len(imgs))]
    r = subprocess.run(cmd+files+[path], env=LIB, capture_output=True, text=True); shutil.rmtree(t)
    if r.returncode: sys.exit("ktx: "+r.stderr+r.stdout)
    print(f"{os.path.basename(path)}: {len(imgs)} layers {w}x{h}, {os.path.getsize(path)/1e6:.2f} MB", flush=True)


def tiles(a):
    """[layer][z][x][c] of a small level -> slices with 2 x 2 tiles, padded by repeating the edge."""
    n, h, w, c = a.shape; a = np.pad(a, ((0, -n % 4), (0, TH//2-h), (0, TW//2-w), (0, 0)), "edge"); return [np.concatenate([np.concatenate([a[i], a[i+1]], 1), np.concatenate([a[i+2], a[i+3]], 1)], 0) for i in range(0, len(a), 4)]


def level(n):
    v = np.load(IN+f"sky{n}.npy").astype(np.float32); up = np.minimum(np.arange(len(v))+1, len(v)-1)
    return v[..., [0, 1, 3, 4]], v[..., [5, 6, 8, 9]], np.stack([v[..., 2], v[..., 7], v[up][..., 2], v[up][..., 7]], -1)


def do_sky():
    out, meta = [], []; lo, mlo = [], []
    for n, box in enumerate(SKY):
        parts = level(n); small = box[3] <= TW//2; m = dict(box=[box[0], box[1], TW*box[2]*(.5 if small else 1), TH*box[2]*(.5 if small else 1)], cells=[box[3], box[4]], cell=box[2], layers=box[5], per=2 if small else 1, first=[])
        for p in parts: m["first"].append(len(out)); out += [u8(q) for q in (tiles(p) if small else p)]
        meta.append(m)
        if n == 0: continue
        if n == 1: parts = [np.stack([cv2.resize(l, (TW//2, TH//2), interpolation=cv2.INTER_AREA) for l in p]) for p in parts]
        m = dict(m, per=2, first=[], cells=[TW//2, TH//2] if n == 1 else m["cells"], cell=box[2]*(2 if n == 1 else 1))
        for p in parts: m["first"].append(len(lo)); lo += [u8(q) for q in tiles(p)]
        mlo.append(m)
    ktx(GEN+"sky-lo.ktx2", lo, (TW, TH), rdo=1.5); ktx(GEN+"sky.ktx2", out, (TW, TH)); return dict(levels=meta, lo=mlo, heights={k: SKY_H[k] for k in ("h0", "a", "r")})


def do_ground():
    g = np.load(IN+"ground.npy").astype(np.float32); lamps = np.load(IN+"lamps_ground.npy").astype(np.float32) if os.path.exists(IN+"lamps_ground.npy") else np.zeros(g.shape[:2], np.float32)
    m = np.dstack([g[..., 0], g[..., 1], lamps]); mips = []
    while True:
        mips.append(np.dstack([u8(m), np.full(m.shape[:2], 255, np.uint8)]))
        if min(m.shape[:2]) <= 8: break
        m = cv2.resize(m, (m.shape[1]//2, m.shape[0]//2), interpolation=cv2.INTER_AREA)
    ktx(GEN+"ground.ktx2", mips, (g.shape[1], g.shape[0]), levels=len(mips), rdo=1.)
    return dict(box=[GND[0], GND[1], GND[3]*GND[2], GND[4]*GND[2]])


def atlas(name, k):
    """All levels of one keyframe side by side."""
    t = []
    for n, box in enumerate(BNC):
        q = np.load(IN+f"bounce_{name}_{n}.npy", mmap_mode="r")[:, :, :, k].astype(np.float32); q = np.pad(q, ((0, 0), (0, BH-q.shape[1]), (0, BW-q.shape[2]), (0, 0), (0, 0)), "edge")
        t += [q[l, :, :, f] for f in range(6) for l in range(box[5])]
    t += [np.zeros_like(t[0])]*(-len(t) % COLS); return np.concatenate([np.concatenate(t[i:i+COLS], 1) for i in range(0, len(t), COLS)], 0)


def do_bounce(q):
    jobs = [(s, k, "sky" if k == len(h) else str(k)) for s, (_, _, h) in SETS.items() if os.path.exists(IN+f"bounce_{s}_0.npy") for k in range(len(h)+1)]
    def one(j):
        s, k, n = j; a = u8(atlas(s, k)); p = f"{GEN}b/{s}-{n}.avif"; Image.fromarray(a).save(p, quality=q, speed=4, subsampling="4:2:0", range="full"); d = np.asarray(Image.open(p).convert("RGB")).astype(np.float32)-a; return os.path.getsize(p), float(np.sqrt((d**2).mean())), a.shape
    with cf.ThreadPoolExecutor(10) as ex: r = list(ex.map(one, jobs))
    print(f"bounce: {len(r)} atlases {r[0][2]}, {sum(v[0] for v in r)/1e6:.2f} MB in total, {np.mean([v[0] for v in r])/1e3:.0f} kB each, coding error {np.mean([v[1] for v in r]):.2f} of 255", flush=True)


def do_ref():
    r = np.load(WD+"ref.npy"); q = np.clip(np.round((r-244)*64), -32767, 32767).astype(np.int32); up = np.vstack([np.zeros((1, q.shape[1]), np.int32), q[:-1]]); d = q-up; d = d-np.hstack([np.zeros((q.shape[0], 1), np.int32), d[:, :-1]])
    z = ((d << 1) ^ (d >> 31)).astype(np.uint16); b = zlib.compress((z & 255).astype(np.uint8).tobytes()+(z >> 8).astype(np.uint8).tobytes(), 9); open(GEN+"ref.bin", "wb").write(b); print(f"ref.bin {len(b)/1e6:.2f} MB", r.shape)


def bounce_meta():
    lv, first = [], 0
    for box in BNC: lv.append(dict(box=[box[0], box[1], BW*box[2], BH*box[2]], cells=[box[3], box[4]], cell=box[2], layers=box[5], first=first)); first += box[5]*6
    return dict(levels=lv, tile=[BW, BH], cols=COLS, rows=-(-first//COLS), heights={k: BNC_H[k] for k in ("h0", "a", "r")}, sets={s: dict(dec=d, hours=h) for s, (_, d, h) in SETS.items() if os.path.exists(IN+f"bounce_{s}_0.npy")})


if __name__ == "__main__":
    a = [v for v in sys.argv[1:] if not v.startswith("--")] or ["ref", "sky", "ground", "bounce"]; q = int(sys.argv[sys.argv.index("--q")+1]) if "--q" in sys.argv else 70; a = [v for v in a if v != str(q)]
    p = GEN+"light.json"; J = json.load(open(p)) if os.path.exists(p) else {}
    def save(**k): J.update(k, version=int(time.time())); json.dump(J, open(p, "w"))
    if "ref" in a: DRY or do_ref(); save(ref=dict(file="ref.bin", box=[-1500, -1500, 3500, 3000], size=[1750, 1500], step=1/64, base=244))
    if "sky" in a: save(sky=do_sky())
    if "ground" in a: save(ground=do_ground())
    if "bounce" in a: DRY or do_bounce(q); save(bounce=bounce_meta())
    print("gen/light total", round(sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(GEN) for f in fs)/1e6, 2), "MB")
