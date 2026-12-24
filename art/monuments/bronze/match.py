"""Matches between all photographs that show a statue (ALIKED + LightGlue), whole picture plus an enlarged window on the statue. Darkroom:
   ./py match.py ezra 110        then   ~/opt/bin/sf posed.py ezra"""
import sys, os, json, glob, numpy as np, torch, cv2
from lightglue import LightGlue, ALIKED
w, px = sys.argv[1], float(sys.argv[2]); Q = os.path.expanduser('~/data/quad'); O = os.path.expanduser(f'~/scratch/bronze/{w}_sfm'); os.makedirs(O, exist_ok=True); F = {l['name']: l for l in json.load(open(f'{Q}/inframe_{w}.json')) if l['px'] >= px}; N = sorted(F); print(len(N), 'photographs', {k: v for k, v in F[N[0]].items() if not isinstance(v, list)}, flush=True)
ex = ALIKED(max_num_keypoints=3500, detection_threshold=.05).eval().cuda(); lg = LightGlue(features='aliked').eval().cuda(); K = []; tt = lambda im: torch.tensor(im[:, :, ::-1].copy()).permute(2, 0, 1).float()[None].cuda() / 255
BX = json.load(open(f'{O}/boxes.json')) if os.path.exists(f'{O}/boxes.json') else {}
with torch.no_grad():
    for n in N:
        im = cv2.imread(f'{Q}/img/{n}'); h, W = im.shape[:2]; a = ex.extract(tt(im), resize=None); P, D = [a['keypoints'][0]], [a['descriptors'][0]]; b = BX.get(n[:4])
        if b:
            x0, y0, x1, y1 = [int(v) for v in b]; x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, h); c = im[y0:y1, x0:x1]; s = min(1400 / max(c.shape[:2]), 4.)
            if s > 1.15 and min(c.shape[:2]) > 20: c = cv2.resize(c, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC); a = ex.extract(tt(c), resize=None); P.append((a['keypoints'][0] + .5) / s - .5 + torch.tensor([x0, y0], device='cuda')); D.append(a['descriptors'][0])
        K.append((torch.cat(P), torch.cat(D), (W, h))); print(n, W, h, [len(p) for p in P], round(F[n]['px']), flush=True)
    np.savez(f'{O}/kp.npz', names=np.array(N), size=np.array([k[2] for k in K]), **{f'k{i}': k[0].cpu().numpy() for i, k in enumerate(K)}); M = {}
    for i in range(len(N)):
        for j in range(i + 1, len(N)):
            A, B = K[i], K[j]; r = lg({'image0': dict(keypoints=A[0][None], descriptors=A[1][None], image_size=torch.tensor([A[2]], device='cuda').float()), 'image1': dict(keypoints=B[0][None], descriptors=B[1][None], image_size=torch.tensor([B[2]], device='cuda').float())}); m = r['matches'][0].cpu().numpy()
            if len(m) >= 15: M[f'{i}_{j}'] = m.astype('i4')
        print(i, sum(k.startswith(f'{i}_') for k in M), flush=True)
np.savez(f'{O}/matches.npz', **M); print('pairs', len(M))
