"""Measures a statue by multi-view stereo from the Arts Quad photographs. Runs on the darkroom only (~/opt/bin/sf measure.py <which> pick sfm mvs fuse).
What leaves that machine is geometry in campus metres: a point cloud to sculpt against. No image content is exported.
  pick   link the photographs that have the statue in frame          sfm   cameras, solved afresh from these photographs alone
  mvs    crop, patch-match stereo with geometric consistency          fuse  points inside the statue's box -> <which>.ply"""
import sys, os, json, shutil, collections, numpy as np, pycolmap
sys.path.insert(0, os.path.expanduser("~/far-above/photo"))
from bundle import load, names, Q
from align_lidar import swap
from PIL import Image
S = {"white": dict(c=(95.5, 165.9), z=(246.0, 251.1), r=2.1, px=170, use=600), "ezra": dict(c=(-20.0, 160.3), z=(242.6, 247.6), r=1.9, px=110, use=300)}
which = sys.argv[1]; P = S[which]; H = os.path.expanduser("~/scratch/monuments"); W = f"{H}/{which}"; IMG = f"{W}/images"; DB = f"{W}/db.db"; os.makedirs(W, exist_ok=True)
w = np.load(f"{Q}/world_iba.npz"); s_, Rw, tw = float(w["s"]), w["R"], w["t"]
def frames():
    """Photographs with the statue in frame by the 2011 poses, with its height in pixels."""
    return {l["name"]: l for l in json.load(open(f"{Q}/inframe_{which}.json"))}
def pick():
    F = frames(); shutil.rmtree(IMG, ignore_errors=True); os.makedirs(IMG); n = 0
    for k, l in F.items():
        if l["px"] >= P["px"] and os.path.exists(f"{H}/img/{k}"): os.symlink(os.path.realpath(f"{H}/img/{k}"), f"{IMG}/{k}"); n += 1
    print("photographs", n, "of", len(F))
def sfm():
    if os.path.exists(DB): os.remove(DB)
    d = load("iba"); ix = {n: i for i, n in enumerate(names())}; L = sorted(os.listdir(IMG)); g = collections.defaultdict(list)
    for n in L:
        im = Image.open(f"{IMG}/{n}"); e = im._getexif() or {}; g[(str(e.get(271, ""))[:12], *im.size, round(float(e.get(37386) or 0), 1) or n)].append(n)
    x = pycolmap.FeatureExtractionOptions(); x.sift.max_num_features = 14000; x.sift.peak_threshold = .004
    for k, v in g.items():
        f = np.median([d["f"][ix[n]] for n in v]); r = pycolmap.ImageReaderOptions(); r.camera_model = "SIMPLE_RADIAL"; r.camera_params = f"{f},{k[1]/2},{k[2]/2},0"
        pycolmap.extract_features(DB, IMG, image_names=v, camera_mode=pycolmap.CameraMode.SINGLE, reader_options=r, extraction_options=x)
    m = pycolmap.FeatureMatchingOptions(); m.guided_matching = True; pycolmap.match_exhaustive(DB, matching_options=m); out = f"{W}/sparse"; shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    o = pycolmap.IncrementalPipelineOptions(); o.min_num_matches = 12; o.multiple_models = True; R = pycolmap.incremental_mapping(DB, IMG, out, o); print("models", {k: r.num_reg_images() for k, r in R.items()})
    r = max(R.values(), key=lambda q: q.num_reg_images()); C = s_*swap(d["C"])@Rw.T+tw; nm = [im.name for im in r.images.values() if im.has_pose and d["ok"][ix[im.name]]]; ra = pycolmap.RANSACOptions(); ra.max_error = .5
    a = pycolmap.align_reconstruction_to_locations(r, nm, np.array([C[ix[n]] for n in nm]), 3, ra); r.transform(a); e = np.array([np.linalg.norm(im.projection_center()-C[ix[im.name]]) for im in r.images.values() if im.name in nm])
    os.makedirs(f"{W}/world", exist_ok=True); r.write(f"{W}/world"); print("registered", r.num_reg_images(), "points", len(r.points3D), "error px", round(r.compute_mean_reprojection_error(), 3), "| against the 2011 cameras: median", np.median(e).round(3), "m, p90", np.percentile(e, 90).round(3))
def corners(): cx, cy = P["c"]; r = P["r"]; return np.array([(cx+a*r, cy+b*r, z) for a in (-1, 1) for b in (-1, 1) for z in P["z"]])
def mvs():
    U = f"{W}/und"; shutil.rmtree(U, ignore_errors=True); os.makedirs(U); rec = pycolmap.Reconstruction(f"{W}/world"); F = frames(); K = corners(); keep = []
    pycolmap.undistort_images(U, f"{W}/world", IMG); rec = pycolmap.Reconstruction(f"{U}/sparse"); T = f"{W}/txt"; shutil.rmtree(T, ignore_errors=True); os.makedirs(T); rec.write_text(T)
    V = f"{W}/dense"; shutil.rmtree(V, ignore_errors=True); [os.makedirs(f"{V}/{q}") for q in ("images", "sparse", "stereo/depth_maps", "stereo/normal_maps", "stereo/consistency_graphs")]; cams, box = [], {}
    for i, im in rec.images.items():
        c = rec.cameras[im.camera_id]; f, fy, cx, cy = c.params; X = im.cam_from_world() * K; u, v = f*X[:, 0]/X[:, 2]+cx, fy*X[:, 1]/X[:, 2]+cy; x0, x1, y0, y1 = max(int(u.min()), 0), min(int(u.max()), c.width), max(int(v.min()), 0), min(int(v.max()), c.height)
        if (X[:, 2] < .3).any() or x1-x0 < 150 or y1-y0 < P["use"]*.8 or v.max()-v.min() < P["use"]: continue
        box[im.name] = (i, x0, y0); Image.open(f"{U}/images/{im.name}").crop((x0, y0, x1, y1)).save(f"{V}/images/{im.name}", quality=97); cams.append(f"{i} PINHOLE {x1-x0} {y1-y0} {f} {fy} {cx-x0} {cy-y0}")
    L = [l.rstrip("\n") for l in open(f"{T}/images.txt") if l[0] != "#"]; O = []; ids = {b[0] for b in box.values()}
    for a, b in zip(L[::2], L[1::2]):
        q = a.split(); n = " ".join(q[9:])
        if n not in box: continue
        i, x0, y0 = box[n]; t = b.split(); q[8] = str(i); O += [" ".join(q[:9])+" "+n, " ".join(f"{float(t[k])-x0} {float(t[k+1])-y0} {t[k+2]}" for k in range(0, len(t), 3))]
    open(f"{V}/sparse/images.txt", "w").write("\n".join(O)+"\n"); open(f"{V}/sparse/cameras.txt", "w").write("\n".join(cams)+"\n"); G = []
    for l in open(f"{T}/points3D.txt"):
        if l[0] == "#": continue
        q = l.split(); t = [(q[k], q[k+1]) for k in range(8, len(q), 2) if int(q[k]) in ids]
        if t: G.append(" ".join(q[:8]+[k for p in t for k in p]))
    open(f"{V}/sparse/points3D.txt", "w").write("\n".join(G)+"\n"); open(f"{V}/stereo/patch-match.cfg", "w").write("".join(f"{n}\n__auto__, 20\n" for n in box)); open(f"{V}/stereo/fusion.cfg", "w").write("".join(n+"\n" for n in box))
    print("dense stereo on", len(box), "crops,", round(sum(np.prod(Image.open(f"{V}/images/{n}").size) for n in box)/1e6, 1), "megapixels", flush=True)
    o = pycolmap.PatchMatchOptions(); o.window_radius = 5; o.num_iterations = 5; o.geom_consistency = True; o.filter_min_ncc = .1; pycolmap.patch_match_stereo(V, options=o)
def fuse():
    V = f"{W}/dense"; o = pycolmap.StereoFusionOptions(); o.min_num_pixels = 3; o.max_reproj_error = 2.0; o.max_depth_error = .008; o.max_normal_error = 18; K = corners(); o.bounding_box = (K.min(0), K.max(0))
    r = pycolmap.stereo_fusion(f"{W}/{which}.ply", V, options=o, output_type="ply"); print("fused points", len(r.points3D))
for a in sys.argv[2:]: print("==", a, flush=True); globals()[a]()
