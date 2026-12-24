"""Rendered rooms -> one texture array: layer 2i = daylight (rgb / 0.12, a = nearness), 2i + 1 = lamps (rgb / 8 of the room's own mean, a = brightness of the material itself).
  $GEO gen/arch/rooms_pack.py [DIR] [SIZE]      writes web/public/gen/arch/rooms.{ktx2,json}"""
import sys, os, json, subprocess, numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__)); from rooms_sheet import read
D = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else '~/scratch/archshader/rooms'); N = int(sys.argv[2]) if len(sys.argv) > 2 else 512; OUT = os.path.expanduser('~/far-above/web/public/gen/arch'); os.makedirs(OUT, exist_ok=True); S = json.load(open(D+'/rooms.json'))
ORDER = 'home_living home_bed home_kitchen dorm_room dorm_lounge office_prof office_modern open_office classroom seminar lab stacks reading_room cafe lobby stair'.split()
WIN = dict(home_living=(1.2, 3.4, .75, 2.2), home_bed=(1.1, 2.7, .8, 2.1), home_kitchen=(1.2, 2.8, 1.0, 2.1), dorm_room=(1.0, 2.6, .85, 2.3), dorm_lounge=(1.0, 5.5, .5, 2.6), office_prof=(1.0, 2.6, .8, 2.7), office_modern=(.4, 3.2, .8, 2.5), open_office=(.1, 7.9, .1, 2.9), classroom=(.8, 7.2, .9, 2.9), seminar=(.7, 5.3, .8, 2.7), lab=(.6, 6.4, .9, 3.0), stacks=(.6, 5.4, .8, 2.4), reading_room=(1.0, 8.0, 1.0, 5.0), cafe=(.2, 6.8, .1, 3.2), lobby=(.1, 8.9, .1, 4.1), stair=(.7, 2.7, .7, 3.0))
enc = lambda v: np.where(v < .0031308, v*12.92, 1.055*np.maximum(v, 1e-7)**(1/2.4)-.055); fit = lambda a: cv2.resize(a.astype(np.float32), (N, N), interpolation=cv2.INTER_AREA if a.shape[0] >= N else cv2.INTER_CUBIC); files = []; info = []; tmp = D+'/png'; os.makedirs(tmp, exist_ok=True)
for i, r in enumerate(ORDER):
    W, H, dp = S[r]; day, alb, z = read(f'{D}/{r}.day.exr'); night, _, _ = read(f'{D}/{r}.night.exr'); near = np.clip(2/np.maximum(z/dp, 1)-1, 0, 1); near = cv2.resize(near.astype(np.float32), (N, N), interpolation=cv2.INTER_NEAREST) if near.shape[0] < N else fit(cv2.erode(near.astype(np.float32), np.ones((1, 1))))
    lum = lambda c: c@np.array([.2126, .7152, .0722], np.float32); m = float(np.median(lum(night))); a = np.clip(lum(alb), 0, 1)
    for k, (rgb, al) in enumerate(((fit(day)/.12, near), (fit(night)/m/8, fit(a)))):
        im = np.dstack([np.clip(enc(np.clip(rgb, 0, 1)), 0, 1)[..., ::-1], np.clip(al, 0, 1)]); p = f'{tmp}/{i:02d}{k}.png'; cv2.imwrite(p, (im[::-1]*255+.5).astype(np.uint8)); files.append(p)          # row 0 = floor
    w = WIN[r]; info.append(dict(name=r, size=[W, H, dp], window=round((w[1]-w[0])*(w[3]-w[2]), 2), day=round(float(day.mean()), 4)))
ktx = os.path.expanduser('~/opt/ktx/bin/ktx'); ktx = ktx if os.path.exists(ktx) else subprocess.check_output('find ~/opt/ktx -name ktx -type f | head -1', shell=True, text=True).strip()
subprocess.run([ktx, 'create', '--format', 'R8G8B8A8_SRGB', '--layers', str(len(files)), '--generate-mipmap', '--encode', 'uastc', '--uastc-quality', '2', '--uastc-rdo', '--uastc-rdo-l', '1.2', '--zstd', '19', *files, OUT+'/rooms.ktx2'], check=True)
json.dump(dict(version=1, size=N, rooms=info), open(OUT+'/rooms.json', 'w')); print(os.path.getsize(OUT+'/rooms.ktx2')//1024, 'KB', [(q['name'], q['day']) for q in info])
