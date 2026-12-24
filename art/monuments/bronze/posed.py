"""Cameras of a statue's photographs from match.py: ~/opt/bin/sf posed.py ezra"""
import sys, os, json, shutil, numpy as np, pycolmap
w = sys.argv[1]; O = os.path.expanduser(f'~/scratch/bronze/{w}_sfm'); IM = os.path.expanduser('~/data/quad/img'); z, M = np.load(f'{O}/kp.npz'), np.load(f'{O}/matches.npz'); N = [str(n) for n in z['names']]; DB = f'{O}/db.db'
if os.path.exists(DB): os.remove(DB)
sys.path.insert(0, os.path.expanduser('~/far-above/photo')); from bundle import load, names; d = load('iba'); ix = {n: i for i, n in enumerate(names())}
from PIL import Image as PI
if '--keep' not in sys.argv:
  pass
db = pycolmap.Database.open(DB); g = {}; ids = []
for i, n in enumerate(N):
    e = PI.open(f'{IM}/{n}')._getexif() or {}; W, H = z['size'][i]; k = (str(e.get(271, ''))[:12], int(W), int(H), round(float(e.get(37386) or 0), 1) or n)
    if k not in g:
        v = [m for m in N if m in ix and tuple(z['size'][N.index(m)]) == (W, H) and round(float((PI.open(f'{IM}/{m}')._getexif() or {}).get(37386) or 0), 1) == k[3]] or [n]; f = float(np.median([d['f'][ix[m]] for m in v if m in ix] or [W * 1.1])); c = pycolmap.Camera(model='SIMPLE_RADIAL', width=int(W), height=int(H), params=[f, W / 2, H / 2, 0.]); c.has_prior_focal_length = True; g[k] = c; c.camera_id = db.write_camera(c); r = pycolmap.Rig(); r.add_ref_sensor(c.sensor_id); r.rig_id = db.write_rig(r); g[k] = (c, r)
    c, r = g[k]; im = pycolmap.Image(name=n, camera_id=c.camera_id); im.image_id = db.write_image(im); fr = pycolmap.Frame(); fr.rig_id = r.rig_id; fr.add_data_id(im.data_id); fr.frame_id = db.write_frame(fr); ids.append(im.image_id); db.write_keypoints(im.image_id, (z[f'k{i}'] + .5).astype('f4'))
P = []
for k in M.files: i, j = map(int, k.split('_')); db.write_matches(ids[i], ids[j], M[k].astype('u4')); P.append((N[i], N[j]))
db.close(); open(f'{O}/pairs.txt', 'w').write('\n'.join(' '.join(p) for p in P)); o = pycolmap.TwoViewGeometryOptions(); o.ransac.max_error = 3.; pycolmap.verify_matches(DB, f'{O}/pairs.txt', o); S = f'{O}/sparse'; shutil.rmtree(S, ignore_errors=True); os.makedirs(S)
o = pycolmap.IncrementalPipelineOptions(); o.min_num_matches = 15; o.multiple_models = True; o.mapper.abs_pose_min_num_inliers = 20; R = pycolmap.incremental_mapping(DB, IM, S, o)
for k, r in R.items(): print(k, r.num_reg_images(), len(r.points3D), round(r.compute_mean_reprojection_error(), 2), sorted(i.name[:4] for i in r.images.values() if i.has_pose))
# into campus metres by the 2011 cameras, then to where measure.py looks for it
r = max(R.values(), key=lambda q: q.num_reg_images()); from align_lidar import swap; Q = os.path.expanduser('~/data/quad'); q = np.load(f'{Q}/world_iba.npz'); C = float(q['s']) * swap(d['C']) @ q['R'].T + q['t']; nm = [i.name for i in r.images.values() if i.has_pose and i.name in ix and d['ok'][ix[i.name]]]; ra = pycolmap.RANSACOptions(); ra.max_error = .35
r.transform(pycolmap.align_reconstruction_to_locations(r, nm, np.array([C[ix[n]] for n in nm]), 3, ra)); e = [np.linalg.norm(r.images[i].projection_center() - C[ix[r.images[i].name]]) for i in r.images if r.images[i].name in nm]; print('against the 2011 cameras, metres: median', np.median(e).round(3), 'p75', np.percentile(e, 75).round(3), 'of', len(nm))
D = os.path.expanduser(f'~/scratch/monuments/{w}'); shutil.rmtree(f'{D}/world', ignore_errors=True); os.makedirs(f'{D}/world'); r.write(f'{D}/world'); shutil.rmtree(f'{D}/images', ignore_errors=True); os.makedirs(f'{D}/images'); [os.symlink(os.path.realpath(f'{IM}/{i.name}'), f'{D}/images/{i.name}') for i in r.images.values() if i.has_pose]
