"""Contact sheets of automatic buildings in the real app, each from its street side. Runs on the forge.
  $GEO geo/buildings/facades/look.py out.jpg --use house -n 12 --seed 3 | --near x y | --ids a,b | --slug a,b   [--dist 1.0] [--side street|back|left|right|air] [--size 640x440] [--cols 4] [--hour 14.5] [--flags ..] [--only buildings,terrain]"""
import sys, os, json, math, time, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import dress, cv2
A = sys.argv[1:]; o = lambda k, d=None, n=1: (A[A.index(k)+1] if n == 1 else A[A.index(k)+1:A.index(k)+1+n]) if k in A else d
M = dress.load(); byid = {m["id"]: m for m in M}; out = A[0]; n = int(o("-n", 12)); hour = float(o("--hour", 14.5)); W, H = map(int, o("--size", "640x440").split("x")); cols = int(o("--cols", 4))
try: hidden = {str(i) for h in json.load(open(os.path.join(HERE, "../../../web/public/gen/heroes/manifest.json")))["heroes"].values() for i in h.get("osm", [])}; hidden = {"".join(c for c in i if c.isdigit()) for i in hidden}
except Exception: hidden = set()
if o("--ids"): P = [byid[i] for i in o("--ids").split(",") if i in byid]
elif o("--slug"): P = [m for s in o("--slug").split(",") for m in M if m["slug"] == s]
else:
    P = [m for m in M if m["id"][1:].split(".")[0] not in hidden]
    if o("--use"): P = [m for m in P if m["use"] in o("--use").split(",")]
    if o("--near"): x, y = map(float, o("--near", n=2)); P.sort(key=lambda m: math.hypot(m["origin"][0]-x, m["origin"][1]-y)); P = P[:n]
    else: P = [P[i] for i in np.random.default_rng(int(o("--seed", 1))).permutation(len(P))[:n]]
V = []; names = []; side = o("--side", "street"); k = float(o("--dist", 1.0))
for m in P:
    x, y, z = m["origin"]; r = m["rot"]; q = np.array(m["outline"]); w, d = np.ptp(q[:, 0]), np.ptp(q[:, 1]); s = m.get("street") or [x+10, y]; a = math.atan2(s[1]-y, s[0]-x); a = r+round((a-r)/(math.pi/2))*math.pi/2       # square on to the side that looks at the street
    a += {"street": .42, "front": 0, "back": math.pi-.42, "left": math.pi/2-.3, "right": -math.pi/2+.3, "air": .5}[side]; R = max(w, d); h = m["top"]; f = 50; D = k*max(R*1.05, h*1.35)+.35*R+3
    if side == "air": pos = [x+math.cos(a)*D, y+math.sin(a)*D, z+h+D*.6]; look = [x, y, z+h*.4]
    else: pos = [x+math.cos(a)*D, y+math.sin(a)*D, "+1.7" if k < 3 else "+3"]; look = [x, y, z+h*.47]
    V.append(dict(pos=[round(p, 2) if not isinstance(p, str) else p for p in pos], look=[round(float(p), 2) for p in look], fov=f)); names.append(m["id"])
d = os.path.expanduser(f"~/scratch/facades/sheets/{int(time.time()*10)}"); os.makedirs(d); job = dict(views=V, names=names, size=[W, H], only=o("--only", "buildings,terrain"), hour=hour, flags=o("--flags", "heroes=0"), dir=d, timeout=90000, settle=60000)
if o("--season"): job["season"] = o("--season")
r = subprocess.run(["node", "tools/shot.mjs", "shoot", json.dumps(job)], env=dict(os.environ, FA_SHOT_PORT=o("--port", "5189")), capture_output=True, text=True, cwd=os.path.join(HERE, "../../..")); t = [l for l in r.stdout.splitlines() if "error" in l.lower() or "FAIL" in l or "warn" in l]; print("\n".join(t[:8]))
T = []
for m in P:
    f = next((os.path.join(d, g) for g in os.listdir(d) if g.startswith(m["id"]+"-") or g.startswith(m["id"]+".")), None); im = cv2.imread(f) if f else None
    if im is None: im = np.zeros((H, W, 3), "u1")
    cv2.putText(im, f"{m['id']} {(m['name'] or m['addr'] or '')[:30]} | {m['use']} {m['style']} {m['year'] or ''} {m['storeys']}st", (6, 14), 0, .42, (0, 0, 0), 3, cv2.LINE_AA); cv2.putText(im, f"{m['id']} {(m['name'] or m['addr'] or '')[:30]} | {m['use']} {m['style']} {m['year'] or ''} {m['storeys']}st", (6, 14), 0, .42, (255, 255, 255), 1, cv2.LINE_AA); T.append(im)
T += [np.zeros((H, W, 3), "u1")]*(-len(T) % cols); cv2.imwrite(out, np.vstack([np.hstack(T[i:i+cols]) for i in range(0, len(T), cols)]), [1, 88]); print(len(P), "buildings ->", out)
