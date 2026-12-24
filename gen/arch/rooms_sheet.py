"""Contact sheet of the rendered rooms: day above night.   $GEO gen/arch/rooms_sheet.py [DIR]"""
import sys, os, json, numpy as np, cv2, mitsuba as mi
mi.set_variant('scalar_rgb'); D = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else '~/scratch/archshader/rooms'); S = json.load(open(D+'/rooms.json')); rows = []
def read(p):
    b = mi.Bitmap(p); a = np.array(b, copy=False).astype(np.float32); n = [f.name for f in b.struct_()]; pick = lambda k: np.stack([a[..., next(i for i, q in enumerate(n) if q.endswith(k+'.'+c))] for c in 'RGB'], -1); z = a[..., next(i for i, q in enumerate(n) if 'Depth' in q or q.endswith('.Z'))]; return pick('Combined'), pick('Diffuse Color')+.5*pick('Glossy Color'), z
if __name__ == '__main__':
    for r in S:
        t = []
        for k in ('day', 'night'):
            c, al, z = read(f'{D}/{r}.{k}.exr'); m = np.percentile(c.mean(-1), 80); v = c/max(m, 1e-6)*.5; v = v/(1+v*.35); t.append(cv2.resize((np.clip(v, 0, 1)**(1/2.2)*255).astype(np.uint8)[..., ::-1], (400, 260), interpolation=cv2.INTER_AREA))
        cv2.putText(t[0], r+f' day mean {read(f"{D}/{r}.day.exr")[0].mean():.3f} night {c.mean():.2f}', (6, 16), 0, .42, (0, 0, 255), 1); rows.append(np.concatenate(t, 0))
    while len(rows) % 4: rows.append(np.zeros_like(rows[0]))
    cv2.imwrite(D+'/sheet.jpg', np.concatenate([np.concatenate(rows[i:i+4], 1) for i in range(0, len(rows), 4)], 0), [1, 88])
