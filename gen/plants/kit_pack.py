"""Pack the simplified plants: gen/plants/kit.bin (quantised), kit.json, kit-colour.ktx2 (array, 1024 px, sRGB + cut-out). $GEO gen/plants/kit_pack.py"""
import json, os, subprocess, numpy as np, cv2, glob
H = os.path.expanduser("~"); K = H+"/scratch/grass/kit"; P = H+"/scratch/grass/ph"; O = H+"/far-above/web/public/gen/plants"; T = K+"/tex"; os.makedirs(T, exist_ok=True); N = 1024
names = "fern dandelion periwinkle celandine nettle snakeroot sapling weed plantain sorrel sticks log log2 firlet".split(); layer = {}; tex = []; blob = bytearray(); J = dict(version=1, file="kit.bin", texture="kit-colour.ktx2", note="per level: n vertices, m triangles, o byte offset. Layout: position int16 x3 /32767*s, normal int8 x3, pad, uv uint16 x2 /65535 -> 16 bytes with 2 pad; then uint16 indices. z up in the scan is y up here.", plants={})
def srcs(s, mat):
    d = f"{P}/{s}/"; q = [f for f in glob.glob(d+"textures/*diff*") if "dry_diff" not in f]
    if s == "fir_sapling": q = [f for f in q if ("twigs" if mat else "branches") in f]
    a = [f for f in glob.glob(d+"*alpha*")+glob.glob(d+"*opacity*")]
    if s == "fir_sapling" and not mat: a = []
    return q[0], a[0] if a else None
def add_tex(s, mat=0):
    k = (s, mat)
    if k in layer: return layer[k]
    c, a = srcs(s, mat); im = cv2.imread(c).astype("f4"); al = cv2.imread(a, 0).astype("f4")/255 if a else np.ones(im.shape[:2], "f4"); al = cv2.resize(al, im.shape[1::-1])
    # Spread leaf colour over the empty parts, so that small copies of the picture do not pick up black.
    g = (al > .5).astype("f4"); col = im*g[..., None]; w = g.copy()
    for r in (3, 9, 27, 81): b = cv2.blur(w, (r, r)); cb = cv2.blur(col, (r, r))/np.maximum(b, 1e-4)[..., None]; m = (w < .5) & (b > 1e-3); col[m] = cb[m]; w[m] = 1
    if a: col[w < .5] = im[g > 0].mean(0)
    else: col = im
    v = np.dstack([cv2.resize(col, (N, N), interpolation=cv2.INTER_AREA), cv2.resize(al, (N, N), interpolation=cv2.INTER_AREA)*255]).clip(0, 255).astype("u1"); f = f"{T}/{len(tex):02d}.png"; cv2.imwrite(f, v); layer[k] = len(tex); tex.append(f); return layer[k]
for n in names:
    z = np.load(f"{K}/{n}.npz"); s = str(z["src"]); L = []
    for v in range(int(z["count"])):
        V = {}; big = max(np.abs(z[f"{v}_{k}_p"]).max() for k in (0, 1)); lv = []
        for k in (0, 1):
            p, no, u, i, mi = (z[f"{v}_{k}_{q}"] for q in "pnuim"); p = p[:, [0, 2, 1]]*[1, 1, -1]; no = no[:, [0, 2, 1]]*[1, 1, -1]
            if n == "firlet":                                   # two materials: second texture layer goes to the sign of the pad byte
                vm = np.zeros(len(p), int); vm[i[mi == 1].ravel()] = 1
            else: vm = np.zeros(len(p), int)
            u = np.clip(u % 1.00001, 0, 1); u[:, 1] = 1-u[:, 1]*1.0 if False else u[:, 1]
            a = np.zeros(len(p), np.dtype([("p", "<i2", 3), ("n", "i1", 3), ("m", "i1"), ("u", "<u2", 2), ("x", "<u2")])); a["p"] = np.round(p/big*32767); a["n"] = np.round(np.clip(no, -1, 1)*127); a["m"] = vm; a["u"] = np.round(np.stack([u[:, 0], 1-u[:, 1]], 1)*65535)
            while len(blob) % 4: blob.append(0)
            lv.append([len(p), len(i), len(blob)]); blob += a.tobytes()+i.astype("<u2").tobytes()
        L.append(dict(s=round(float(big), 5), h=round(float(z[f"{v}_0_p"][:, 2].max()), 3), r=round(float(np.hypot(z[f"{v}_0_p"][:, 0], z[f"{v}_0_p"][:, 1]).max()), 3), lod=lv))
    J["plants"][n] = dict(layer=add_tex(s, 0), layer2=add_tex(s, 1) if n == "firlet" else 0, variants=L)
open(O+"/kit.bin", "wb").write(blob)
tmp = T+"/kit.ktx2"; subprocess.run([H+"/opt/ktx/bin/ktx", "create", "--format", "R8G8B8A8_SRGB", "--assign-tf", "srgb", "--layers", str(len(tex)), "--generate-mipmap", "--encode", "basis-lz", "--clevel", "2", "--qlevel", "200", *tex, tmp], check=True); os.replace(tmp, O+"/kit-colour.ktx2")
J["layers"] = len(tex); json.dump(J, open(O+"/kit.json", "w")); print(len(tex), "layers", round(len(blob)/1e3), "kB geometry", round(os.path.getsize(O+"/kit-colour.ktx2")/1e3), "kB texture")
S = [cv2.imread(f, -1) for f in tex]; S = [cv2.resize((a[..., :3]*(a[..., 3:]/255.)+90*(1-a[..., 3:]/255.)).astype("u1"), (300, 300), interpolation=cv2.INTER_AREA) for a in S]; S += [np.zeros((300, 300, 3), "u1")]*(-len(S) % 5); cv2.imwrite(H+"/scratch/grass/kit.jpg", np.vstack([np.hstack(S[i:i+5]) for i in range(0, len(S), 5)]))
