"""Where people can sit: every chair and bench of the places round the Arts Quad -> gen/life/seats.json, [x, y, yaw of the sitter in degrees from east, height of the seat above the ground, group, ground]. Run after lib_build.py:  $GEO art/sites/seats.py"""
import json, math, os, glob
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); G = R+'/web/public/gen/'
# part: (places along x, front edge y, height); people look towards -y of the part
SEAT = dict(cafe_chair=((0,), -.30, .435), cafe_bench=((-.38, .38), -.30, .435), bench_teak=((-.72, 0, .72), -.27, .42), bench_wood=((-.45, .45), -.27, .42), bench_arms=((-.42, .42), -.24, .448), bench_steel=((-.45, .45), -.25, .43))
out = []
for f in sorted(glob.glob(G+'sites/*/place.json')):
    P = json.load(open(f))
    for n, (us, v, h) in SEAT.items():
        L = P.get('put', {}).get(n, [])
        for i in range(0, len(L), 6):
            x, y, z, yaw = L[i:i+4]; a = math.radians(yaw)
            for u in us: w = v+(.06 if n.startswith('cafe') else .17); out.append([round(x+u*math.cos(a)-w*math.sin(a), 2), round(y+u*math.sin(a)+w*math.cos(a), 2), round((yaw-90) % 360, 1), h, 'cafe' if P['slug'] == 'goldwin-front' else 'bench', round(z, 2)])
json.dump(dict(version=1, seats=out), open(G+'life/seats.json', 'w'), separators=(',', ':')); print(len(out), 'seats')
