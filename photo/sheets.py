"""Contact sheets. sheets.py <out dir> [--date YYYY:MM:DD] [--n 60] [--cols 8] [--w 1500] [ids...]"""
import sys, os, glob, argparse, collections
import numpy as np, cv2
from PIL import Image, ImageOps
I = os.path.expanduser("~/data/quad/img")
def files(): return {int(os.path.basename(f)[:4]): f for f in sorted(glob.glob(f"{I}/*.jpg"))}
def exif(f):
    try: e = Image.open(f)._getexif() or {}
    except Exception: e = {}
    return dict(date=str(e.get(36867, "?")), make=str(e.get(271, "?")), model=str(e.get(272, "?")), exp=e.get(33434), fn=e.get(33437), iso=e.get(34855), fl=e.get(37386), ori=e.get(274))
def sheet(ids, out, cols=8, w=1500, label=None):
    F = files(); tw = w // cols; rows = []; row = []; y = 0
    for i in ids:
        im = cv2.imread(F[i], cv2.IMREAD_REDUCED_COLOR_4); h = int(tw * .75); s = min(tw / im.shape[1], h / im.shape[0]); im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); c = np.zeros((h, tw, 3), np.uint8); a, b = (h - im.shape[0]) // 2, (tw - im.shape[1]) // 2; c[a:a + im.shape[0], b:b + im.shape[1]] = im
        cv2.putText(c, str(i) if label is None else label[i], (4, h - 5), 0, .4, (0, 0, 0), 3); cv2.putText(c, str(i) if label is None else label[i], (4, h - 5), 0, .4, (255, 255, 255), 1); row.append(c)
        if len(row) == cols: rows.append(np.hstack(row)); row = []
    if row: rows.append(np.hstack(row + [np.zeros_like(row[0])] * (cols - len(row))))
    cv2.imwrite(out, np.vstack(rows), [1, 82])
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("out"); a.add_argument("--date"); a.add_argument("--n", type=int, default=56); a.add_argument("--cols", type=int, default=8); a.add_argument("--w", type=int, default=1500); a.add_argument("ids", nargs="*", type=int); a = a.parse_args(); os.makedirs(a.out, exist_ok=True)
    if a.ids: sheet(a.ids, f"{a.out}/sheet_ids.jpg", a.cols, a.w); sys.exit()
    F = files(); g = collections.defaultdict(list); lab = {}
    for i, f in F.items(): e = exif(f); d = e["date"][:10]; g[d].append((e["date"], i)); lab[i] = f"{i} {e['date'][11:16]}"
    for d, L in sorted(g.items()):
        if a.date and d != a.date: continue
        if len(L) < 5: continue
        L.sort(); k = [L[j][1] for j in np.linspace(0, len(L) - 1, min(a.n, len(L))).astype(int)]; sheet(k, f"{a.out}/sheet_{d.replace(':','')}.jpg", a.cols, a.w, lab); print(d, len(L), "photos", L[0][0][11:], "to", L[-1][0][11:])
