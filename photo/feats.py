"""ALIKED features and LightGlue matches (environment: ~/opt/bin/sp).  feats.py extract | match
Keypoints in pixels with the first pixel centre at 0.5, as COLMAP wants them. ALIKED is BSD-3, LightGlue is Apache-2.0."""
import sys, os, time, glob, numpy as np, torch, cv2, threading, queue
from concurrent.futures import ThreadPoolExecutor
Q = os.path.expanduser("~/data/quad"); F = f"{Q}/sfm/feat"; M = f"{Q}/sfm/match"; os.makedirs(F, exist_ok=True); os.makedirs(M, exist_ok=True)
torch.backends.cudnn.benchmark = False
def read(n):
    im = cv2.imread(f"{Q}/img/{n}", cv2.IMREAD_COLOR | cv2.IMREAD_IGNORE_ORIENTATION); return n, (None if im is None else torch.from_numpy(im[:, :, ::-1].copy()).permute(2, 0, 1))
def extract(maxk=4096):
    from lightglue import ALIKED
    e = ALIKED(max_num_keypoints=maxk, model_name="aliked-n16rot", detection_threshold=.1).eval().cuda(); L = [os.path.basename(f) for f in sorted(glob.glob(f"{Q}/img/*.jpg"))]; L = [n for n in L if int(n[:4]) >= 963 and not os.path.exists(f"{F}/{n}.npz")]; t = time.time(); k = 0      # the first 963 are poor phone pictures
    with ThreadPoolExecutor(12) as ex, torch.inference_mode():
        for s in range(0, len(L), 64):
            for n, x in ex.map(read, L[s:s + 64]):
                if x is None: continue
                r = e({"image": x[None].cuda().float() / 255}); h, w = x.shape[1:]; kp = (r["keypoints"][0]).cpu().numpy().astype(np.float32); np.savez(f"{F}/{n}.npz", kp=kp, desc=r["descriptors"][0].half().cpu().numpy(), size=np.array([w, h])); k += len(kp)
    print(f"extracted {len(L)} photos, {k/max(len(L),1):.0f} points each, {time.time()-t:.0f} s")
def match(minm=15):
    from lightglue import LightGlue
    m = LightGlue(features="aliked", depth_confidence=.95, width_confidence=.99, mp=True).eval().cuda(); P = [l.split() for l in open(f"{Q}/sfm/pairs.txt")]; done = set()
    for f in glob.glob(f"{M}/*.npz"): z = np.load(f, allow_pickle=True); done |= {tuple(p) for p in z["pairs"]}
    P = [p for p in P if tuple(p) not in done and os.path.exists(f"{F}/{p[0]}.npz") and os.path.exists(f"{F}/{p[1]}.npz")]; print("pairs to match", len(P), "already", len(done), flush=True); cache = {}; t = time.time(); out = []; names = []; part = len(glob.glob(f"{M}/*.npz"))
    def get(n):
        if n not in cache:
            z = np.load(f"{F}/{n}.npz"); cache[n] = {"keypoints": torch.from_numpy(z["kp"])[None].cuda(), "descriptors": torch.from_numpy(z["desc"].astype(np.float32))[None].cuda(), "image_size": torch.from_numpy(z["size"].astype(np.float32))[None].cuda()}
            if len(cache) > 2500: cache.pop(next(iter(cache)))
        return cache[n]
    def flush():
        nonlocal out, names, part
        if names: o = np.cumsum([0] + [len(x) for x in out]); np.savez(f"{M}/m{part:04d}.npz", pairs=np.array(names), off=o, idx=np.concatenate(out) if out else np.zeros((0, 2), np.uint16)); part += 1; out = []; names = []
    with torch.inference_mode():
        for i, (a, b) in enumerate(P):
            r = m({"image0": get(a), "image1": get(b)}); x = r["matches"][0].cpu().numpy().astype(np.uint16); out.append(x if len(x) >= minm else x[:0]); names.append((a, b))
            if len(names) >= 5000: flush(); print(f"{i+1}/{len(P)} {(i+1)/(time.time()-t):.0f} pairs/s", flush=True)
    flush(); print(f"matched {len(P)} pairs in {time.time()-t:.0f} s")
if __name__ == "__main__":
    for a in sys.argv[1:]: globals()[a]()
