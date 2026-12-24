"""Ezra's cameras set on the granite block: its corners picked in four photographs, triangulated, compared with the block's record (3.02 x 2.42 m, seam 243.75, top 244.10). Darkroom, ~/opt/bin/sf block.py
Writes ezra_align.npz (local = (world - o) R^T - c, scale put into the reconstruction): origin in the middle of the block's top pad, x east, y north."""
import os, numpy as np, pycolmap
H = os.path.expanduser('~/scratch/monuments'); R = pycolmap.Reconstruction(f'{H}/ezra/world'); I = {i.name[:4]: i for i in R.images.values() if i.has_pose}
P = dict(SEs=dict(p5498=(571, 866), p2533=(610.8, 855.4)), NEs=dict(p5498=(1128, 876), p2534=(801.5, 797.1), p5497=(489, 887), p2535=(692, 1042.5), p2533=(842.9, 864.6)), NWs=dict(p2534=(1141.4, 774.3), p2535=(1194, 1017), p2533=(1064.6, 842.5)),
    NEt=dict(p2533=(842.5, 820), p2534=(800.4, 745.7), p2535=(692, 972), p5497=(490, 831), p5498=(1126.5, 821)), NWt=dict(p2534=(1139.6, 728.1), p2535=(1192, 949), p2533=(1062.9, 805)), SEt=dict(p5498=(573, 807), p2533=(610, 819.6)))
L = dict(SEs=(1.21, -1.51, -.35), NEs=(1.21, 1.51, -.35), NWs=(-1.21, 1.51, -.35), NEt=(1.185, 1.485, 0), NWt=(-1.185, 1.485, 0), SEt=(1.185, -1.485, 0), NEb=(1.21, 1.51, -1.0)); X = {}
for k, q in P.items():
    M, b, rr = np.zeros((3, 3)), np.zeros(3), []
    for n, uv in q.items(): im = I[n[1:]]; d = np.append(R.cameras[im.camera_id].cam_from_img(np.array([uv]) + .5)[0], 1.); d = im.cam_from_world().rotation.matrix().T @ d; d /= np.linalg.norm(d); O = im.projection_center(); Q = np.eye(3) - np.outer(d, d); M += Q; b += Q @ O; rr.append((O, d))
    X[k] = np.linalg.solve(M, b); print(k, X[k].round(3), 'miss mm', [round(np.linalg.norm(np.cross(X[k] - o, d)) * 1000) for o, d in rr])
K = list(P); A, B = np.array([X[k] for k in K]), np.array([L[k] for k in K]); a, b = A.mean(0), B.mean(0); U, S, Vt = np.linalg.svd((B - b).T @ (A - a)); D = np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))]); Rt = U @ D @ Vt; s = (S * np.diag(D)).sum() / ((A - a) ** 2).sum(); print('scale', round(s, 4), 'tilt degrees', round(np.degrees(np.arccos(Rt[2, 2])), 2), 'turn', round(np.degrees(np.arctan2(Rt[0, 1], Rt[0, 0])), 2)); r = s * (A - a) @ Rt.T + b - B; print('left over mm', (r * 1000).round(0).tolist())
R.transform(pycolmap.Sim3d(s, pycolmap.Rotation3d(np.eye(3)), (1 - s) * a)); R.write(f'{H}/ezra/world'); np.savez(f'{H}/ezra_align.npz', R=Rt, o=a, c=-b + np.array([0, 0, .035]), w=np.array([2.42, 3.02])); print('saved')
