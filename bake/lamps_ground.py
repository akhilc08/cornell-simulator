"""The light of all night lamps on the ground, into the blue of ground.ktx2. Same formula as faLamps() in web/src/core/lamps.ts, so that ground and steps meet without an edge.
    python lamps_ground.py lamps.json OLD_LIGHT_DIR NEW_LIGHT_DIR        $FA_BAKE and $FA_WORLD: raw bake and traced world, as in notches.py and world.py
lamps.json: what the running app has in `__lampList` (bake/lamps_dump.txt says how to get it). Run it again when a lamp moves. Red, green and all blocks without lamp light stay
bit for bit as they are. OLD must be the folder whose ground.ktx2 has no lamps yet (main forge: ~/scratch/light/gen-before-notches)."""
import os, sys, json, time, shutil, struct, subprocess, tempfile, numpy as np, cv2, zstandard
BK = os.path.expanduser(os.environ.get("FA_BAKE", "~/scratch/light/bake"))+"/"; WD = os.path.expanduser(os.environ.get("FA_WORLD", "~/scratch/light/world"))+"/"; KTX = os.path.expanduser("~/opt/ktx/bin/ktx"); LIB = dict(os.environ, LD_LIBRARY_PATH=os.path.expanduser("~/opt/ktx/lib"))
X0, Z0, CS, NX, NZ = -480, -1024, .5, 3072, 3584; BAKED = .06; u8 = lambda v: (np.sqrt(np.clip(v, 0, 1))*255+.5).astype(np.uint8); ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))


def light(lamps):
    T = np.load(WD+"T.npy", mmap_mode="r"); jz, jx = int((Z0+1500)/CS), int((X0+1500)/CS); G = np.asarray(T[jz:jz+NZ, jx:jx+NX]); E = np.zeros((NZ, NX), np.float32)
    for l in lamps:
        a, R = np.array(l["a"], float), float(l["reach"]); b = np.array(l.get("b") or l["a"], float); lo, hi = np.minimum(a, b)-R, np.maximum(a, b)+R
        i0, i1, j0, j1 = max(int((lo[0]-X0)/CS), 0), min(int((hi[0]-X0)/CS)+1, NX), max(int((lo[2]-Z0)/CS), 0), min(int((hi[2]-Z0)/CS)+1, NZ)
        if i0 >= i1 or j0 >= j1: continue
        x, z = np.meshgrid(X0+(np.arange(i0, i1)+.5)*CS, Z0+(np.arange(j0, j1)+.5)*CS); P = np.stack([x, G[j0:j1, i0:i1], z], -1); d = a-P; ab = b-a; q = ab@ab
        if q > .01: d = d+ab*np.clip(-(d@ab)/q, 0, 1)[..., None]
        r2 = (d*d).sum(-1); up = d[..., 1]/np.sqrt(r2+1e-3); w = np.maximum(1-r2/R**2, 0); f = l["power"]*w*w/(r2+(l.get("soft") or .02))*np.maximum(up, 0)
        if l.get("post"): f = f*(1-.7*ss(.80, .99, up))
        E[j0:j1, i0:i1] += f.astype(np.float32)
    return E


def read(p):
    b = open(p, "rb").read(); n = struct.unpack("<I", b[40:44])[0]; assert struct.unpack("<I", b[44:48])[0] == 2, "zstd"; I = [struct.unpack("<3Q", b[80+24*k:104+24*k]) for k in range(n)]
    return b, [np.frombuffer(zstandard.ZstdDecompressor().decompress(b[o:o+m], u), np.uint8).copy() for o, m, u in I]


if __name__ == "__main__":
    lamps = json.load(open(sys.argv[1])); old, new = sys.argv[2:4]; E = light(lamps); print(f"{len(lamps)} lamps, brightest place {E.max():.3f} (full scale {BAKED}), {(E > .0003).mean()*100:.1f} % of the map lit")
    g = np.load(BK+"ground.npy").astype(np.float32); m = np.dstack([g[..., 0], g[..., 1], E/BAKED]); mips = []
    while True:
        mips.append(np.dstack([u8(m), np.full(m.shape[:2], 255, np.uint8)]))
        if min(m.shape[:2]) <= 8: break
        m = cv2.resize(m, (m.shape[1]//2, m.shape[0]//2), interpolation=cv2.INTER_AREA)
    b, lv = read(old+"/ground.ktx2"); assert len(lv) == len(mips); t = tempfile.mkdtemp(dir=BK); fs = []
    for k, q in enumerate(mips): fs.append(f"{t}/{k:02d}.raw"); q.tofile(fs[-1])
    r = subprocess.run([KTX, "create", "--format", "R8G8B8A8_UNORM", "--raw", "--width", str(NX), "--height", str(NZ), "--assign-tf", "linear", "--encode", "uastc", "--uastc-quality", "2", "--zstd", "1", "--levels", str(len(mips)), *fs, t+"/n.ktx2"], env=LIB, capture_output=True, text=True); assert not r.returncode, r.stderr
    fresh = read(t+"/n.ktx2")[1]; shutil.rmtree(t); hits = 0
    for k, q in enumerate(mips):
        h, w = q.shape[:2]; H, W = -(-h//4), -(-w//4); hit = np.pad(q[..., 2] > 1, ((0, H*4-h), (0, W*4-w))).reshape(H, 4, W, 4).any((1, 3)).ravel(); A, B = lv[k].reshape(-1, 16), fresh[k].reshape(-1, 16); assert len(A) == H*W; A[hit] = B[hit]; hits += int(hit.sum()); lv[k] = A
    Z = [zstandard.ZstdCompressor(level=20).compress(a.tobytes()) for a in lv]; first = min(struct.unpack("<Q", b[80+24*k:88+24*k])[0] for k in range(len(lv))); out = bytearray(b[:first])
    for k in reversed(range(len(lv))): out[80+24*k:104+24*k] = struct.pack("<3Q", len(out), len(Z[k]), lv[k].size); out += Z[k]     # smallest level first, as the format asks
    os.makedirs(new, exist_ok=True); open(new+"/ground.ktx2", "wb").write(bytes(out)); print(f"ground.ktx2: {hits} blocks replaced, {len(b)/1e6:.2f} -> {len(out)/1e6:.2f} MB")
    if os.path.exists(new+"/light.json"): J = json.load(open(new+"/light.json")); J["version"] = int(time.time()); json.dump(J, open(new+"/light.json", "w"))
