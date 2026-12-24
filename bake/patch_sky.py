"""After notches.py: puts the repaired places into the sky maps and leaves every other block of the files bit for bit as it was. (pack.py would code all of it anew, and its
size optimiser then shifts the light here and there.)      python patch_sky.py OLD_LIGHT_DIR NEW_LIGHT_DIR     with $FA_BAKE as in notches.py; NEW may not exist yet."""
import os, sys, json, time, shutil, struct, subprocess, tempfile, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); BK = os.path.expanduser(os.environ.get("FA_BAKE", "~/scratch/light/bake"))+"/"; KTX = os.path.expanduser("~/opt/ktx/bin/ktx"); LIB = dict(os.environ, LD_LIBRARY_PATH=os.path.expanduser("~/opt/ktx/lib"))
import cv2, zstandard
TW, TH = 768, 896; SMALL = [False, False, True]
u8 = lambda v: (np.sqrt(np.clip(v, 0, 1))*255+.5).astype(np.uint8)


def tiles(a):
    n, h, w, c = a.shape; a = np.pad(a, ((0, -n % 4), (0, TH//2-h), (0, TW//2-w), (0, 0)), "edge"); return [np.concatenate([np.concatenate([a[i], a[i+1]], 1), np.concatenate([a[i+2], a[i+3]], 1)], 0) for i in range(0, len(a), 4)]


def slices(tag):
    """The same slices as pack.py do_sky(), from the raw files before or after the repair."""
    out, lo = [], []
    for n in range(3):
        f = f"{BK}sky{n}{tag}.npy"; v = np.load(f if os.path.exists(f) else f"{BK}sky{n}.npy").astype(np.float32); up = np.minimum(np.arange(len(v))+1, len(v)-1); parts = v[..., [0, 1, 3, 4]], v[..., [5, 6, 8, 9]], np.stack([v[..., 2], v[..., 7], v[up][..., 2], v[up][..., 7]], -1)
        for p in parts: out += [u8(q) for q in (tiles(p) if SMALL[n] else p)]
        if n == 0: continue
        if n == 1: parts = [np.stack([cv2.resize(l, (TW//2, TH//2), interpolation=cv2.INTER_AREA) for l in p]) for p in parts]
        for p in parts: lo += [u8(q) for q in tiles(p)]
    return {"sky.ktx2": out, "sky-lo.ktx2": lo}


def read(p):
    b = open(p, "rb").read(); assert struct.unpack("<I", b[44:48])[0] == 2 and struct.unpack("<I", b[40:44])[0] == 1, "one level, zstd"; o, n, u = struct.unpack("<3Q", b[80:104]); return b, o, np.frombuffer(zstandard.ZstdDecompressor().decompress(b[o:o+n], u), np.uint8)


if __name__ == "__main__":
    old, new = sys.argv[1:3]; A, B = slices(".before"), slices("")
    if not os.path.exists(new): shutil.copytree(old, new)
    for name in A:
        b, o, blk = read(f"{old}/{name}"); L = len(A[name]); blk = blk.reshape(L, TH//4, TW//4, 16).copy(); t = tempfile.mkdtemp(dir=BK); files = []
        for k, m in enumerate(B[name]): f = f"{t}/{k:03d}.raw"; m.tofile(f); files.append(f)
        r = subprocess.run([KTX, "create", "--format", "R8G8B8A8_UNORM", "--raw", "--width", str(TW), "--height", str(TH), "--assign-tf", "linear", "--encode", "uastc", "--uastc-quality", "2", "--zstd", "1", "--layers", str(L), *files, t+"/n.ktx2"], env=LIB, capture_output=True, text=True); assert not r.returncode, r.stderr
        fresh = read(t+"/n.ktx2")[2].reshape(blk.shape); shutil.rmtree(t); hit = np.stack([(p != q).any(-1).reshape(TH//4, 4, TW//4, 4).any((1, 3)) for p, q in zip(A[name], B[name])]); blk[hit] = fresh[hit]
        z = zstandard.ZstdCompressor(level=20).compress(blk.tobytes()); h = bytearray(b[:o]); h[88:96] = struct.pack("<Q", len(z)); open(f"{new}/{name}", "wb").write(bytes(h)+z); print(f"{name}: {int(hit.sum())} of {hit.size} blocks replaced, {len(b)/1e6:.2f} -> {(o+len(z))/1e6:.2f} MB")
    J = json.load(open(old+"/light.json")); J["version"] = int(time.time()); json.dump(J, open(new+"/light.json", "w"))
