"""Features picked by eye in two or more solved photographs -> points in the statue's own frame. Darkroom: ~/opt/bin/sf landmarks.py white
Picks are pixels in the 420 px crops of facecut.py (centre, half width below). Only the points leave the machine."""
import sys, os, json, numpy as np, pycolmap
H = os.path.expanduser('~/scratch/monuments'); w = sys.argv[1]
SETS = dict(white=dict(c=(.22, .12, 1.90), h=.24, p=dict(
    eye_r=dict(p3427=(133, 170), p3426=(156, 168), p1753=(232, 170), p1756=(295, 172)), eye_l=dict(p3427=(206, 157), p3426=(245, 155), p1753=(318, 177)), nasion=dict(p3427=(162, 165), p3426=(202, 160), p1753=(280, 170)),
    nose=dict(p3427=(168, 213), p3426=(208, 213), p1753=(283, 233), p1756=(323, 256), p1757=(332, 270)), mouth=dict(p3427=(178, 264), p3426=(216, 268), p1753=(280, 290)), beard=dict(p3427=(178, 380), p3426=(222, 378), p1753=(318, 400)),
    ear_l_top=dict(p3427=(340, 128), p3426=(352, 128)), ear_l_lobe=dict(p3427=(318, 232), p3426=(330, 236)), ear_r_top=dict(p1756=(163, 158), p1757=(190, 148), p3442=(225, 143)), ear_r_lobe=dict(p1756=(165, 228), p1757=(187, 226), p3442=(208, 236)))))[w]
A = np.load(f'{H}/{w}_align.npz'); R = pycolmap.Reconstruction(f'{H}/{w}/world'); loc = lambda X: (X - A['o']) @ A['R'].T - A['c']; wor = lambda p: (np.array(p) + A['c']) @ A['R'] + A['o']; C = wor(SETS['c']); I = {im.name[:4]: im for im in R.images.values() if im.has_pose}; out = {}
for k, P in SETS['p'].items():
    M, b, L = np.zeros((3, 3)), np.zeros(3), []
    for n, (px, py) in P.items():
        im = I[n[1:]]; cam = R.cameras[im.camera_id]; q = im.cam_from_world() * C; r = SETS['h'] * cam.params[0] / q[2]; u, v = cam.img_from_cam(np.array([q]))[0]; d = np.append(cam.cam_from_img(np.array([[u - r + px / 420 * 2 * r, v - r + py / 420 * 2 * r]]))[0], 1.); T = im.cam_from_world(); D = T.rotation.matrix().T @ d; D /= np.linalg.norm(D); O = im.projection_center(); Q = np.eye(3) - np.outer(D, D); M += Q; b += Q @ O; L.append((O, D))
    X = np.linalg.solve(M, b); e = [np.linalg.norm(np.cross(X - O, D)) * 1000 for O, D in L]; out[k] = loc(X).round(4).tolist(); print(f'{k:11s}', np.round(loc(X), 3), 'miss mm', np.round(e, 1))
json.dump(out, open(f'{H}/{w}_landmarks.json', 'w'))
