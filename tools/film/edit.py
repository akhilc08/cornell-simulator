"""Cuts shots together, pictures and sound.  python3 edit.py <edit.json> <shots root> <W> <H> <out.mp4> [every of the shots, 1 = all pictures]
edit.json: {"cut": [{"d": "r2", "a": 0, "b": 3} | {"wipe": ["wa", "wb"], "a": 0, "b": 6}], "words": [[t0, t1, "cornell"]], "end": seconds of the end card over the last shot, "bells": ...}"""
import sys, json, os, subprocess, numpy as np, cv2, wave
from concurrent.futures import ThreadPoolExecutor
E = json.load(open(sys.argv[1])); root = sys.argv[2]; W, H = int(sys.argv[3]), int(sys.argv[4]); out = sys.argv[5]; ev = int(sys.argv[6]) if len(sys.argv) > 6 else 1; FPS = 60; port = os.environ.get("P", "5703")
tr = {}
def track(d):
    if d not in tr: tr[d] = json.load(open(f"{root}/{d}/track.json"))
    return tr[d]
def pic(d, i):
    n0 = 0; k = track(d).get("keep0", 0); p = f"{root}/{d}/{max(0, i - k) // ev:05d}.jpg"; im = cv2.imread(p)
    if im is None: raise SystemExit("no picture " + p)
    return im if im.shape[:2] == (H, W) else cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)
xx = np.arange(W, dtype=np.float32)[None, :, None]
plan = []                                                         # per picture: item, index
for c in E["cut"]:
    a, b = round(c["a"] * FPS), round(c["b"] * FPS); sp = c.get("speed", 1); n = round((b - a) / sp); c["n"] = n; plan += [(c, a + int(k * sp)) for k in range(n)]
N = len(plan); T = N / FPS; print(f"{T:.2f} s, {N} pictures")
def frame(k):
    c, i = plan[k]
    if "wipe" in c:
        L = c["wipe"]; M = track(L[0])["marks"][i]; on = 0; edge = None; first = c.get("first", 0)
        for j in range(len(L) - 1):
            x = M[first + j]
            if x == -9 or x > 1.02: on = j + 1; edge = None
            elif x > -.02: on = j; edge = x; break
            else: on = j; edge = None; break
        im = pic(L[on], i)
        if edge is not None: m = np.clip((edge * W - xx) / (W * .004) + .5, 0, 1); im = (pic(L[on + 1], i) * m + im * (1 - m)).astype(np.uint8)
        return im
    im = pic(c["d"], i)
    if "zoom" in c:                                                # [[t, how close, x, y], ...]: a slow step closer into the 4K picture
        t = i / FPS; Z = c["zoom"]; k = 0
        while k < len(Z) - 2 and t > Z[k + 1][0]: k += 1
        a, b = Z[k], Z[k + 1]; u = min(1, max(0, (t - a[0]) / (b[0] - a[0]))); u = u * u * u * (u * (u * 6 - 15) + 10); z, x, y = [a[q] + (b[q] - a[q]) * u for q in (1, 2, 3)]
        if z > 1.001:
            src = cv2.imread(f"{root}/{c['d']}/{i // ev:05d}.jpg"); h, w = src.shape[:2]; cw, ch = w / z, h / z; x0 = min(max(x * w - cw / 2, 0), w - cw); y0 = min(max(y * h - ch / 2, 0), h - ch)
            im = cv2.warpAffine(src, np.float32([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]]), (W, H), flags=cv2.INTER_AREA if W <= cw else cv2.INTER_CUBIC)
    return im
words = {w: cv2.imread(f"words/{W}x{H}/{w}.png", -1) for w in {w[2] for w in E.get("words", [])} | ({"end"} if E.get("end") else set())}
def lay(im, w, a):
    p = words[w].astype(np.float32); al = p[..., 3:] / 255 * a; return (im * (1 - al) + p[..., :3] * al).astype(np.uint8)
def full(k):
    im = frame(k); t = k / FPS
    for t0, t1, w in E.get("words", []):
        if t0 <= t < t1: im = lay(im, w, min(1, (t - t0) / .25, (t1 - t) / .25))
    e = E.get("end", 0)
    if e and t > T - e: u = min(1, (t - (T - e)) / .5); im = (im * (1 - .5 * u)).astype(np.uint8); im = lay(im, "end", u)
    return im
# sound: each shot has its own, worked out from its track; at a cut the two overlap for a moment
sr = 48000
def sound(d, bell=None):
    f = f"{root}/{d}/s.wav"
    if not os.path.exists(f) or os.path.getmtime(f) < os.path.getmtime(f"{root}/{d}/track.json") or bell: subprocess.run(["node", "sound.mjs", port, f"{root}/{d}/track.json", f] + ([json.dumps({"bell": bell})] if bell else []), check=True, stdout=subprocess.DEVNULL)
    w = wave.open(f); return np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768
A = np.zeros((int(T * sr) + sr, 2), np.float32); X = int(.04 * sr); at = 0
def put(s, a, n, p, g=1):
    a0 = max(0, a - X); lead = a - a0; seg = s[a0:min(len(s), a + n + X)].copy(); seg[:lead] *= np.linspace(0, 1, max(1, lead))[:lead, None]; tail = len(seg) - lead - n
    if tail > 0: seg[-tail:] *= np.linspace(1, 0, tail)[:, None]
    q = p - lead
    if q < 0: seg = seg[-q:]; q = 0
    A[q:q + len(seg)] += seg * g
for c in E["cut"]:
    n = int(c["n"] / FPS * sr)
    if "wipe" in c:
        L = c["wipe"]; M = np.array(track(L[0])["marks"]); i0 = round(c["a"] * FPS); i1 = round(c["b"] * FPS); cuts = [i0]
        for j in range(len(L) - 1): x = M[:, c.get("first", 0) + j]; q = np.where((x > .5) | (x == -9))[0]; cuts.append(int(q[q >= i0][0]) if len(q[q >= i0]) else i1)
        cuts.append(i1)
        for d, a, b in zip(L, cuts, cuts[1:]): put(sound(d), int(a / FPS * sr), int((b - a) / FPS * sr), at + int((a - i0) / FPS * sr), c.get("gain", 1))
    else: put(sound(c["d"], c.get("bell")), int(c["a"] * sr), n, at, c.get("gain", 1))
    at += n
A = A[:int(T * sr)]; v = np.sqrt((A ** 2).mean()) + 1e-9; A *= min(12, 10 ** (-19 / 20) / v); A = np.tanh(A * .9) ; f = np.ones(len(A)); q = int(.6 * sr); f[-q:] = np.linspace(1, 0, q); f[:1200] = np.linspace(0, 1, 1200); A *= f[:, None]
w = wave.open(out + ".wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(A, -.98, .98) * 32767).astype(np.int16).tobytes()); w.close()
crf, rate = ("16", "60M") if max(W, H) > 2000 else ("17", "22M")
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "60", "-i", "-", "-i", out + ".wav", "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709", "-c:v", "libx264", "-profile:v", "high", "-preset", os.environ.get("PRESET", "slow"), "-crf", crf, "-maxrate", rate, "-bufsize", rate, "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-map_metadata", "-1", out], stdin=subprocess.PIPE)
with ThreadPoolExecutor(10) as P:
    for s in range(0, N, 40):
        for im in P.map(full, range(s, min(N, s + 40))): ff.stdin.write(im.tobytes())
ff.stdin.close(); ff.wait(); os.remove(out + ".wav"); print(out, os.path.getsize(out) >> 20, "MB")
