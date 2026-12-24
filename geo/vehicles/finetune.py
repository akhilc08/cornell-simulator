"""Teaches the detector to read the softer 0.3 m aerials (2015, 2018, 2023).
The 2012 flight is twice as sharp and the stock detector finds nearly every car in it. Those finds are the labels; the pictures are the same
places blurred down to 0.3 m with the tone, noise and sharpening halos of the later flights. Writes ~/scratch/vehicles/ft/best.pt."""
import os, json, numpy as np, rasterio, cv2, shutil
from rasterio.windows import from_bounds
os.chdir(os.path.expanduser("~/scratch/vehicles")); rng = np.random.default_rng(3)
D = [d for d in json.load(open("det/2012.json")) if d["s"] > 0.3]
src = rasterio.open("/home/ubuntu/data/ortho/2012.tif"); S = 8; w = 1024 / S
shutil.rmtree("ft/data", ignore_errors=True)
for p in ("train", "val"): os.makedirs(f"ft/data/images/{p}"); os.makedirs(f"ft/data/labels/{p}")
P = np.array([[d["x"], d["y"]] for d in D]); n = 0
def corners(d):
    a = np.radians(d["yaw"]); u = np.array([np.cos(a), np.sin(a)]); v = np.array([-u[1], u[0]]); c = np.array([d["x"], d["y"]])
    return np.array([c + u * d["l"] / 2 * i + v * d["w"] / 2 * j for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))])
for i in range(900):
    c = P[rng.integers(len(P))] + rng.uniform(-45, 45, 2) if i % 9 else np.array([rng.uniform(-1300, 1800), rng.uniform(-1300, 1300)])
    x0, y0 = c[0] - w / 2, c[1] - w / 2; m = int(round(w / 0.30))
    a = src.read([3, 2, 1], window=from_bounds(x0, y0, x0 + w, y0 + w, src.transform), out_shape=(3, 853, 853), boundless=True, fill_value=0, resampling=rasterio.enums.Resampling.bilinear).transpose(1, 2, 0).astype(np.float32)
    if a.max() < 1: continue
    a = cv2.GaussianBlur(a, (0, 0), rng.uniform(0.7, 1.35)); a = cv2.resize(a, (m, m), interpolation=cv2.INTER_AREA)
    a = a + rng.uniform(0.2, 1.3) * (a - cv2.GaussianBlur(a, (0, 0), 1.2))                       # the later flights are sharpened
    g = rng.uniform(0.75, 1.15); mean = a.mean(); a = (a - mean) * g + mean * rng.uniform(0.85, 1.15) + rng.uniform(-6, 12)
    a *= rng.uniform(0.93, 1.07, 3); a += rng.normal(0, rng.uniform(1, 5), a.shape)
    a = cv2.resize(np.clip(a, 0, 255), (1024, 1024), interpolation=cv2.INTER_CUBIC); a = np.clip(a, 0, 255).astype(np.uint8)
    L = []
    for d in D:
        if not (x0 - 1 < d["x"] < x0 + w + 1 and y0 - 1 < d["y"] < y0 + w + 1): continue
        q = corners(d); q = np.stack([(q[:, 0] - x0) / w, (y0 + w - q[:, 1]) / w], 1)
        if ((q < 0) | (q > 1)).any(1).sum() > 2: continue
        L.append(("9" if d["cls"] == "large" else "10") + " " + " ".join(f"{v:.5f}" for v in np.clip(q, 0, 1).ravel()))
    p = "val" if c[0] > 1500 and c[1] > -400 else "train"
    cv2.imwrite(f"ft/data/images/{p}/{i:04d}.jpg", a, [cv2.IMWRITE_JPEG_QUALITY, int(rng.integers(82, 96))]); open(f"ft/data/labels/{p}/{i:04d}.txt", "w").write("\n".join(L)); n += len(L)
print("tiles", len(os.listdir("ft/data/images/train")), len(os.listdir("ft/data/images/val")), "boxes", n)
from ultralytics import YOLO
m = YOLO("yolo11m-obb.pt"); nm = m.names
open("ft/data.yaml", "w").write(f"path: {os.getcwd()}/ft/data\ntrain: images/train\nval: images/val\nnames:\n" + "\n".join(f"  {k}: {v}" for k, v in nm.items()))
m.train(data="ft/data.yaml", epochs=26, imgsz=1024, batch=12, device=0, workers=8, project=os.getcwd() + "/ft", name="run", exist_ok=True, lr0=0.002, optimizer="AdamW", degrees=180, scale=0.25, mosaic=0.3, close_mosaic=6, plots=False, verbose=False, amp=True, warmup_epochs=1)
shutil.copy("ft/run/weights/best.pt", "ft/best.pt"); print("ok")
