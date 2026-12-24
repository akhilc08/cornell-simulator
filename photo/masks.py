"""Label every photograph: sky, people, vehicles, trees, snow, building (environment: ~/opt/bin/sp). One small PNG per photo, class ids below.
Mask2Former trained on Mapillary Vistas. Used only to weigh photographs while reconstructing, nothing from it ships."""
import os, glob, sys, time, numpy as np, torch, cv2
from concurrent.futures import ThreadPoolExecutor
from transformers import AutoImageProcessor, Mask2FormerForUniversalSegmentation
Q = os.path.expanduser("~/data/quad"); OUT = f"{Q}/seg"; os.makedirs(OUT, exist_ok=True); NAME = "facebook/mask2former-swin-large-mapillary-vistas-semantic"
# 0 other, 1 sky, 2 person, 3 vehicle, 4 vegetation, 5 building, 6 snow, 7 ground (road, path, grass), 8 pole, sign, lamp, bin and other small things
RULE = [("sky", 1), ("person", 2), ("rider", 2), ("bicyclist", 2), ("motorcyclist", 2), ("animal", 2), ("ground animal", 2), ("bird", 2), ("car", 3), ("truck", 3), ("bus", 3), ("bicycle", 3), ("motorcycle", 3), ("vehicle", 3), ("caravan", 3), ("trailer", 3), ("on rails", 3), ("boat", 3), ("vegetation", 4), ("building", 5), ("wall", 5), ("bridge", 5), ("snow", 6), ("road", 7), ("sidewalk", 7), ("terrain", 7), ("curb", 7), ("crosswalk", 7), ("lane", 7), ("parking", 7), ("pole", 8), ("sign", 8), ("light", 8), ("bench", 8), ("bin", 8), ("banner", 8), ("billboard", 8), ("fence", 8)]
def main():
    p = AutoImageProcessor.from_pretrained(NAME); m = Mask2FormerForUniversalSegmentation.from_pretrained(NAME, dtype=torch.float16).eval().cuda(); L = m.config.id2label; lut = np.zeros(256, np.uint8)
    for i, n in L.items(): lut[int(i)] = next((c for k, c in RULE if k in n.lower()), 0)
    F = [f for f in sorted(glob.glob(f"{Q}/img/*.jpg")) if not os.path.exists(f"{OUT}/{os.path.basename(f)[:-4]}.png")]; t = time.time(); B = 4
    def read(f): im = cv2.imread(f, cv2.IMREAD_COLOR | cv2.IMREAD_IGNORE_ORIENTATION); return f, im
    with ThreadPoolExecutor(12) as ex, torch.inference_mode():
        for s in range(0, len(F), 32):
            G = {}
            for f, im in ex.map(read, F[s:s + 32]):
                if im is None: continue
                h, w = im.shape[:2]; k = 1024 / max(h, w); im = cv2.resize(im[:, :, ::-1], (int(w * k) // 32 * 32, int(h * k) // 32 * 32), interpolation=cv2.INTER_AREA); G.setdefault(im.shape, []).append((f, im))
            for sh, X in G.items():
                for b in range(0, len(X), B):
                    x = torch.from_numpy(np.stack([im for _, im in X[b:b + B]])).cuda().permute(0, 3, 1, 2).float() / 255; x = ((x - torch.tensor([.485, .456, .406], device="cuda").view(1, 3, 1, 1)) / torch.tensor([.229, .224, .225], device="cuda").view(1, 3, 1, 1)).half(); r = m(pixel_values=x)
                    y = p.post_process_semantic_segmentation(r, target_sizes=[sh[:2]] * len(x))
                    for (f, _), z in zip(X[b:b + B], y): cv2.imwrite(f"{OUT}/{os.path.basename(f)[:-4]}.png", lut[z.cpu().numpy().astype(np.uint8)])
            if s % 320 == 0: print(s + 32, "of", len(F), f"{time.time()-t:.0f} s", flush=True)
if __name__ == "__main__": main()
