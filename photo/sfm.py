"""Refine the cameras with modern features. The 2011 solution (artsquad.iba.out) starts it off; ALIKED + LightGlue tracks and a new bundle
adjustment sharpen it.   order: feats.py extract, sfm.py pairs, feats.py match, sfm.py importdb solve   (this file: ~/opt/bin/sf)"""
import sys, os, json, collections, sqlite3, numpy as np
try: import pycolmap
except ImportError: pycolmap = None      # the other environment only borrows a helper
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle import load, names, Q
from PIL import Image
W = f"{Q}/sfm"; os.makedirs(W, exist_ok=True); DB = f"{W}/db.db"; IMG = f"{Q}/img"
def meta():
    f = f"{W}/meta.json"; m = json.load(open(f)) if os.path.exists(f) else {}; new = 0
    for n in sorted(os.listdir(IMG)):
        if n in m or not n.endswith(".jpg"): continue
        try: im = Image.open(f"{IMG}/{n}"); im.load(); e = im._getexif() or {}
        except Exception: continue            # still being unpacked
        m[n] = dict(w=im.size[0], h=im.size[1], fl=float(e.get(37386) or 0), date=str(e.get(36867, "")), make=str(e.get(271, ""))[:12]); new += 1
    json.dump(m, open(f, "w")); print("photos", len(m), "new", new); return m
def groups(m):
    """Photos from the same lens at the same zoom share one camera, which steadies the calibration."""
    g = collections.defaultdict(list)
    for n, v in m.items(): g[(v["make"], v["w"], v["h"], round(v["fl"], 1), v["date"][:10] if v["fl"] == 0 else "")].append(n)
    return g
def importdb():
    """Photos, shared cameras, ALIKED points and LightGlue matches into a COLMAP database, then two-view geometry checks."""
    if os.path.exists(DB): os.remove(DB)
    m = meta(); d = load("iba"); ix = {n: i for i, n in enumerate(names())}; F = f"{W}/feat"; m = {n: v for n, v in m.items() if int(n[:4]) >= 963 and os.path.exists(f"{F}/{n}.npz")}; pycolmap.Database.open(DB).close()
    for k, L in sorted(groups(m).items(), key=lambda t: -len(t[1])):
        f = [d["f"][ix[n]] for n in L if d["ok"][ix[n]]]; k1 = [d["k1"][ix[n]] for n in L if d["ok"][ix[n]]]; f = float(np.median(f)) if f else 1.1 * max(k[1:3]); k1 = float(np.median(k1)) if k1 else 0.
        r = pycolmap.ImageReaderOptions(); r.camera_model = "RADIAL"; r.camera_params = f"{f},{k[1]/2},{k[2]/2},{k1},0"; pycolmap.import_images(DB, IMG, camera_mode=pycolmap.CameraMode.SINGLE, image_names=L, options=r)
    import glob
    with pycolmap.Database.open(DB) as db:
        ids = {im.name: im.image_id for im in db.read_all_images()}; print("images", len(ids), "cameras", len(db.read_all_cameras()))
        with pycolmap.DatabaseTransaction(db):
            for n, i in ids.items(): db.write_keypoints(i, (np.load(f"{F}/{n}.npz")["kp"] + .5).astype(np.float32))
            np_ = 0
            for f in sorted(glob.glob(f"{W}/match/*.npz")):
                z = np.load(f); o = z["off"]; X = z["idx"]
                for (a, b), i, j in zip(z["pairs"], o[:-1], o[1:]):
                    if j > i and a in ids and b in ids: db.write_matches(ids[a], ids[b], X[i:j].astype(np.uint32)); np_ += 1
    print("pairs with matches", np_); v = pycolmap.TwoViewGeometryOptions(); v.ransac.max_error = 2.5; v.min_num_inliers = 15; pycolmap.geometric_verification(DB, two_view_geometry_options=v)
    c = sqlite3.connect(DB); r = np.array([x[0] for x in c.execute("select rows from two_view_geometries")]); print("verified pairs", (r >= 15).sum(), "of", len(r), "median inliers", np.median(r[r >= 15]))
def campus_pose(d, i, s, Rw, tw):
    """Camera pose in campus axes, COLMAP convention (x right, y down, z forward)."""
    S = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]]); R = np.diag([1., -1, -1]) @ d["R"][i] @ S.T @ Rw.T; C = s * Rw @ S @ d["C"][i] + tw; return R, C
def ba(rec, prior=None, sigma=.3, intr=True, loss=1.5, it=40):
    o = pycolmap.BundleAdjustmentOptions(); o.refine_focal_length = o.refine_extra_params = intr; o.print_summary = False; o.ceres.loss_function_type = pycolmap.LossFunctionType.CAUCHY; o.ceres.loss_function_scale = loss; o.ceres.solver_options.max_num_iterations = it; o.ceres.solver_options.function_tolerance = 1e-5
    if prior is None: pycolmap.bundle_adjustment(rec, o); return
    c = pycolmap.BundleAdjustmentConfig(); P = []
    for i in rec.reg_image_ids():
        c.add_image(i); n = rec.images[i].name
        if n in prior: q = pycolmap.PosePrior(); q.corr_data_id = rec.images[i].data_id; q.position = prior[n]; q.position_covariance = np.eye(3) * sigma ** 2; q.coordinate_system = pycolmap.PosePriorCoordinateSystem.CARTESIAN; P.append(q)
    po = pycolmap.PosePriorBundleAdjustmentOptions(); po.ceres.prior_position_loss_function_type = pycolmap.LossFunctionType.CAUCHY; po.ceres.prior_position_loss_scale = 2.; pycolmap.create_pose_prior_bundle_adjuster(o, po, c, P, rec).solve()
def report(rec, tag):
    e = np.array([p.error for p in rec.points3D.values()]); L = np.array([p.track.length() for p in rec.points3D.values()]); print(f"{tag}: images {rec.num_reg_images()} points {len(e)} mean track {L.mean():.1f} reprojection median {np.median(e):.3f} mean {e.mean():.3f} px", flush=True)
def filt(rec, px=3., ang=1.5):
    om = pycolmap.ObservationManager(rec); return om.filter_all_points3D(px, ang)
def solve(rounds=3):
    import time; t0 = time.time(); d = load("iba"); N = names(); ix = {n: i for i, n in enumerate(N)}; w = np.load(f"{Q}/world_iba.npz"); s, Rw, tw = float(w["s"]), w["R"], w["t"]; rec = pycolmap.Reconstruction(); prior = {}
    with pycolmap.Database.open(DB) as db: cams = db.read_all_cameras(); ims = db.read_all_images(); rigs = db.read_all_rigs(); frames = db.read_all_frames()
    for c in cams: rec.add_camera(c)
    for r in rigs: rec.add_rig(r)
    pose = {im.image_id: campus_pose(d, ix[im.name], s, Rw, tw) for im in ims if d["ok"][ix[im.name]]}; img_of = {im.frame_id: im.image_id for im in ims}
    for f in frames:
        i = img_of.get(f.frame_id)
        if i in pose: R, C = pose[i]; f.rig_from_world = pycolmap.Rigid3d(pycolmap.Rotation3d(R), -R @ C)
        rec.add_frame(f)
    for im in ims:
        rec.add_image(im)
        if im.image_id in pose: prior[im.name] = pose[im.image_id][1]
    for i in pose: rec.register_frame(rec.images[i].frame_id)
    print("start with", rec.num_reg_images(), "photos"); out = f"{W}/r0"; os.makedirs(out, exist_ok=True)
    o = pycolmap.IncrementalPipelineOptions(); o.triangulation.ignore_two_view_tracks = True; o.triangulation.min_angle = 1.0; o.triangulation.create_max_angle_error = 3.; o.triangulation.continue_max_angle_error = 3.; o.triangulation.merge_max_reproj_error = 8.; o.triangulation.complete_max_reproj_error = 8.; o.mapper.filter_max_reproj_error = 12.
    for r in range(rounds):
        rec = pycolmap.triangulate_points(rec, DB, IMG, out, clear_points=True, options=o); report(rec, f"round {r} triangulated"); ba(rec, prior, .4); print("  dropped", filt(rec, [6, 4, 3][min(r, 2)])); report(rec, f"round {r} adjusted, {time.time()-t0:.0f} s"); rec.write(out)
        if r == 0: o.triangulation.create_max_angle_error = o.triangulation.continue_max_angle_error = 1.5; o.triangulation.merge_max_reproj_error = o.triangulation.complete_max_reproj_error = 4.
    ba(rec, prior, .4); filt(rec, 2.5); report(rec, "final"); rec.write(out)
    dv = np.array([im.projection_center() - prior[im.name] for im in rec.images.values() if im.has_pose and im.name in prior]); print("camera moves from the 2011 solution: median", np.median(np.linalg.norm(dv, axis=1)).round(3), "m, p90", np.percentile(np.linalg.norm(dv, axis=1), 90).round(3))
def pairs(top=45):
    N = names(); have = {f[:-4] for f in os.listdir(f"{W}/feat")}; ix = {n: i for i, n in enumerate(N)}; H = np.array([n in have and i >= 963 for i, n in enumerate(N)]); d = load("iba", True)
    # photos that saw the same points
    import scipy.sparse as sp
    pi = np.repeat(np.arange(len(d["nv"])), d["nv"]); q = H[d["ci"]] & (d["nv"][pi] >= 2); A = sp.csr_matrix((np.ones(q.sum(), np.float32), (d["ci"][q], pi[q])), (len(N), len(d["nv"]))); S = (A @ A.T).tocsr(); P = set()
    for i in np.where(H)[0]:
        r = S.getrow(i); j, v = r.indices, r.data; k = j != i; j, v = j[k], v[k]; o = np.argsort(-v)[:top]
        for a, b in zip(j[o], v[o]):
            if b >= 12: P.add((min(i, a), max(i, a)))
    n0 = len(P); g = collections.defaultdict(list)          # the original match graph, which also covers photos the old solution lost
    with open(f"{Q}/meta/pairs.txt") as h:
        h.readline()
        for l in h: a, b = l.split()[:2]; a, b = int(a), int(b); (H[a] and H[b]) and (g[a].append(b), g[b].append(a))
    rng = np.random.default_rng(0)
    for a, L in g.items():
        k = top if not d["ok"][a] else 12
        for b in (rng.permutation(L)[:k] if len(L) > k else L): P.add((min(a, int(b)), max(a, int(b))))
    open(f"{W}/pairs.txt", "w").write("\n".join(f"{N[a]} {N[b]}" for a, b in sorted(P))); print("pairs", len(P), "from shared points", n0)
def register(src="r0", dst="r1", minn=30):
    """Add photos the old solution lost: absolute pose from verified matches to photos that already have points."""
    rec = pycolmap.Reconstruction(f"{W}/{src}"); added = 0
    with pycolmap.Database.open(DB) as db:
        ims = {i.image_id: i for i in db.read_all_images()}
        for x in db.read_all_cameras():
            if x.camera_id not in rec.cameras: rec.add_camera(x)
        for x in db.read_all_rigs():
            if x.rig_id not in rec.rigs: rec.add_rig(x)
        for x in db.read_all_frames():
            if x.frame_id not in rec.frames: rec.add_frame(x)
        for i, x in ims.items():
            if i not in rec.images: x.points2D = pycolmap.Point2DList([pycolmap.Point2D(q) for q in db.read_keypoints(i)[:, :2].astype(np.float64)]); rec.add_image(x)
    c = sqlite3.connect(DB); T = collections.defaultdict(list); M = 2147483647
    for pid, rows, data in c.execute("select pair_id, rows, data from two_view_geometries where rows >= 15"): b = pid % M; a = (pid - b) // M; x = np.frombuffer(data, np.uint32).reshape(rows, 2); T[a].append((b, x)); T[b].append((a, x[:, ::-1]))
    todo = {i for i in ims if i not in rec.images or not rec.images[i].has_pose}; tried = {}
    while todo:
        cand = []
        for i in todo:
            v = collections.defaultdict(collections.Counter)
            for j, x in T[i]:
                if j in rec.images and rec.images[j].has_pose:
                    P = rec.images[j].points2D
                    for u, w in x:
                        q = P[int(w)]
                        if q.has_point3D(): v[int(u)][q.point3D_id] += 1
            if len(v) >= minn and len(v) > 1.3 * tried.get(i, 0): cand.append((len(v), i, {u: m.most_common(1)[0][0] for u, m in v.items()}))
        if not cand: break
        cand.sort(key=lambda t: -t[0]); k = 0
        for n, i, v in cand:
            tried[i] = n; im = rec.images[i]; cam = rec.cameras[im.camera_id]; u = list(v); p2 = np.array([im.points2D[k_].xy for k_ in u]); p3 = np.array([rec.points3D[v[k_]].xyz for k_ in u]); o = pycolmap.AbsolutePoseEstimationOptions(); o.ransac.max_error = 8.
            ro = pycolmap.AbsolutePoseRefinementOptions(); ro.refine_focal_length = cam.camera_id not in used(rec); r = pycolmap.estimate_and_refine_absolute_pose(p2, p3, cam, o, ro)
            if r is None or r["num_inliers"] < minn or r["num_inliers"] < .25 * n: continue
            f = rec.frames[im.frame_id]; f.rig_from_world = r["cam_from_world"]; rec.register_frame(im.frame_id); todo.discard(i); added += 1; k += 1
            for k_, ok in zip(u, r["inlier_mask"] if "inlier_mask" in r else r["inliers"]):
                if ok and not im.points2D[k_].has_point3D(): rec.add_observation(v[k_], pycolmap.TrackElement(i, k_))
        print("registered", k, "more", flush=True)
        if not k: break
    os.makedirs(f"{W}/{dst}", exist_ok=True); rec.write(f"{W}/{dst}"); print("added", added, "photos, still lost", len(todo)); report(rec, "after registering")
def used(rec): return {rec.images[i].camera_id for i in rec.reg_image_ids()}
def thin(rec, per=450):
    """Keep the best tracks only, enough for every photo, so that the joint adjustment stays quick."""
    P = sorted(rec.points3D.items(), key=lambda t: (-min(t[1].track.length(), 12), t[1].error)); n = collections.Counter(); keep = set()
    for i, p in P:
        L = [e.image_id for e in p.track.elements]
        if min(n[j] for j in L) < per: keep.add(i); n.update(L)
    for i, p in P:
        if i not in keep: rec.delete_point3D(i)
def lidar(src="r1", dst="r2", sched=(1.2, 1.0, .8, .6, .5, .4, .35, .3, .3, .3), sn=.04):
    """Bundle adjustment with the lidar in it: points near a flat piece of roof, wall or ground are pulled along its normal."""
    import pyceres, time; from pycolmap import cost_functions as cf; from align_lidar import lidar as cloud, planes; t0 = time.time(); rec = pycolmap.Reconstruction(f"{W}/{src}"); thin(rec); report(rec, "thinned"); L, K = cloud(); T, N, th, wd = planes(L); from scipy.spatial import cKDTree
    q = (th < .05) & (wd > .15); L, N = L[q], N[q]; T = cKDTree(L); o = pycolmap.BundleAdjustmentOptions(); o.refine_focal_length = o.refine_extra_params = True; o.print_summary = False; o.ceres.loss_function_type = pycolmap.LossFunctionType.CAUCHY; o.ceres.loss_function_scale = 1.; o.ceres.solver_options.max_num_iterations = 12
    from align_lidar import DTM; dtm = DTM(); ims = [rec.images[i] for i in rec.reg_image_ids()]; C0 = np.array([im.projection_center() for im in ims]); g0 = dtm(C0[:, 0], C0[:, 1]); eye = (C0[:, 2] - g0 > .8) & (C0[:, 2] - g0 < 2.6); print(f"  {eye.sum()} of {len(ims)} cameras stand at eye height and are held there")
    for it, lim in enumerate(sched):
        ids = [i for i, p in rec.points3D.items() if p.track.length() >= 3 and p.error < 1.5]; X = np.array([rec.points3D[i].xyz for i in ids]); h = X[:, 2] - dtm(X[:, 0], X[:, 1]); dist, j = T.query(X, distance_upper_bound=lim, workers=-1); ok = np.isfinite(dist); e = np.zeros(len(X)); e[ok] = ((X[ok] - L[j[ok]]) * N[j[ok]]).sum(1); up = np.zeros(len(X), bool); up[ok] = np.abs(N[j[ok]][:, 2]) > .97
        ground = ok & up & (np.abs(h) < lim); ok &= ground | (h > 2.); cfg = pycolmap.BundleAdjustmentConfig(); [cfg.add_image(i) for i in rec.reg_image_ids()]; b = pycolmap.create_default_ceres_bundle_adjuster(o, cfg, rec); pr = b.problem; k = 0
        for a in np.where(ok)[0]:
            n = N[j[a]]; w = .5 if ground[a] else 1.; cov = (sn / w) ** 2 * np.outer(n, n) + 1e6 * (np.eye(3) - np.outer(n, n)); x = rec.points3D[ids[a]].xyz
            if pr.has_parameter_block(x): pr.add_residual_block(pyceres.factors.NormalPrior(L[j[a]], cov), pyceres.CauchyLoss(max(lim / sn / 6, 1.)), [x]); k += 1
        kp = 0
        for im, c, g, e_ in zip(ims, C0, g0, eye):      # photographers walk on the ground: a soft hold on height, a very soft one on position
            x = rec.frames[im.frame_id].rig_from_world.params
            if pr.has_parameter_block(x): pr.add_residual_block(cf.AbsolutePosePositionPriorCost(np.diag([.5 ** 2, .5 ** 2, (.22 if e_ else .8) ** 2]), np.array([c[0], c[1], g + 1.68 if e_ else c[2]])), pyceres.CauchyLoss(2.), [x]); kp += 1
        b.solve(); rec.update_point_3d_errors(); print(f"  held {kp}", end="") if it == 0 else None; print(f"  lidar round {it} reach {lim} m: {k} ties ({int(ground.sum())} ground), misfit before: roofs and walls {np.median(np.abs(e[ok & ~up])):.3f} ground {np.median(np.abs(e[ground])):.3f} m, {time.time()-t0:.0f} s", flush=True)
        if it in (4, 7): filt(rec, 3.)
    report(rec, "with lidar"); os.makedirs(f"{W}/{dst}", exist_ok=True); rec.write(f"{W}/{dst}")
def compare(src="r2"):
    """How far the cameras sit from the survey GPS, and what each building still wants."""
    from align_lidar import lidar as cloud, planes, DTM; from scipy.spatial import cKDTree; rec = pycolmap.Reconstruction(f"{W}/{src}"); g = np.load(f"{Q}/gpsfit_iba.npz"); NN = names(); gps = {NN[i]: h for i, h in zip(g["idx"], g["H"])}
    C = {im.name: im.projection_center() for im in rec.images.values() if im.has_pose}; v = np.array([C[n][:2] - gps[n] for n in C if n in gps])
    if len(v): m = np.median(v, 0); e = np.hypot(*(v - m).T); print(f"survey GPS: {len(v)} photos, common offset {m.round(3)} m, spread about it median {np.median(e):.3f} p90 {np.percentile(e, 90):.3f} m")
    dtm = DTM(); c = np.array(list(C.values())); h = c[:, 2] - dtm(c[:, 0], c[:, 1]); print("camera height over ground p10/50/90", np.percentile(h, [10, 50, 90]).round(2)); L, K = cloud(); T, N, th, wd = planes(L); q = (th < .05) & (wd > .15); L, N = L[q], N[q]; T = cKDTree(L); X = np.array([p.xyz for p in rec.points3D.values()]); h = X[:, 2] - dtm(X[:, 0], X[:, 1]); d, j = T.query(X, distance_upper_bound=.8, workers=-1); ok = np.isfinite(d) & (h > 2.5); X, j = X[ok], j[ok]; n = N[j]; e = ((X - L[j]) * n).sum(1); print("building: ties, shift still wanted in cm (east, north, up), median misfit cm")
    for b in json.load(open(f"{Q}/footprints.json")):
        r = np.array(b["ring"]); m = (X[:, 0] > r[:, 0].min() - 1) & (X[:, 0] < r[:, 0].max() + 1) & (X[:, 1] > r[:, 1].min() - 1) & (X[:, 1] < r[:, 1].max() + 1)
        if m.sum() < 120 or not b["name"]: continue
        w = np.ones(m.sum())
        for _ in range(30): x = np.linalg.lstsq(np.vstack([n[m] * w[:, None], np.eye(3) * .5]), np.concatenate([-e[m] * w, np.zeros(3)]), rcond=None)[0]; w = 1 / (1 + ((e[m] + n[m] @ x) / .08) ** 2)
        print(f"  {b['name'][:26]:26s} {m.sum():6d} {np.round(100*x,1)} {100*np.median(np.abs(e[m])):.1f}")
def export(src="r2"):
    """Plain numpy for the rest of the pipeline: ~/data/quad/sfm/cams.npz"""
    rec = pycolmap.Reconstruction(f"{W}/{src}"); I = sorted((im for im in rec.images.values() if im.has_pose), key=lambda i: i.name); K = []; R = []; t = []; wh = []
    for im in I: c = rec.cameras[im.camera_id]; p = c.params; K.append([p[0], p[1], p[2], p[3], p[4]]); m = im.cam_from_world().matrix(); R.append(m[:, :3]); t.append(m[:, 3]); wh.append([c.width, c.height])
    r1 = pycolmap.Reconstruction(f"{W}/r1") if src == "r2" else rec; P = rec.points3D; np.savez(f"{W}/cams.npz", name=np.array([i.name for i in I]), K=np.array(K), R=np.array(R), t=np.array(t), wh=np.array(wh), X=np.array([p.xyz for p in P.values()]), rgb=np.array([p.color for p in P.values()]), err=np.array([p.error for p in P.values()]), track=np.array([p.track.length() for p in P.values()])); print("exported", len(I), "cameras", len(P), "points")
if __name__ == "__main__":
    for a in sys.argv[1:]: globals()[a]()
