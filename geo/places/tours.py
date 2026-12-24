#!/usr/bin/env python3
"""The six guided flights. Runs on the forge: $GEO geo/places/tours.py [slug ...]  -> web/public/data/tours.json and a flight report.
Camera keys: (seconds, east, north, height, look east, look north, look height, vertical field of view).
A height as text ('+1.7') is metres above the ground there, a number is metres above sea level (NAVD88).
Every shot is flown with path.mjs, the same curve the app uses, and tested ten times a second against ground, houses, bridges and every tree."""
import json, subprocess, sys
import numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(HERE))

def shot(seconds, into, season, weather, hour, keys, captions, cues=None, ease=None, sees=None):
    s = dict(seconds=seconds, into=into, season=season, weather=weather, hour=list(hour), keys=keys, captions=[dict(t=c[0], d=c[1], text=c[2], **({'place': c[3]} if len(c) > 3 and c[3] else {})) for c in captions])
    if cues: s['cues'] = [dict(t=t, sound=x) for t, x in cues]
    if ease: s['ease'] = ease
    return s

TOURS = [
 dict(slug='first-light', name='First light', about='A clear October morning, from before sunrise to the end of the first bells.', shots=[
  shot(20, 'fade', 'autumn', 'clear', (7.45, 7.8), [
    (0, -900, 326, 258, 0, 3, 266, 13), (20, -846, 256, 264, 0, 3, 269, 10)],
    [(4, 7, 'The sun comes up behind the campus. Seen from the city, the hill is still in its own shadow.')]),
  shot(20, 'dissolve', 'autumn', 'clear', (7.75, 7.84), [
    (0, 16, -60, 288, 0, 0, 280, 38), (20, 48, -30, 284, 0, 0, 280, 36)],
    [(2, 7, 'A quarter to eight. A student is up there with her hands and feet on the levers.', 'cornell-chimes'), (11, 7.5, 'The morning concert always starts with the Jennie McGraw Rag, named for the woman who gave the bells.', 'mcgraw-tower')],
    cues=[(1.5, 'jennie-mcgraw-rag')]),
  shot(18, 'dissolve', 'autumn', 'fair', (7.95, 8.05), [
    (0, -3, 180, '+1.7', -34, 100, 253, 50), (18, -8, 174, '+1.7', -36, 100, 253, 50)],
    [(3, 9, 'Ezra Cornell came to Ithaca on foot at 21, looking for work. The telegraph made him rich, and he gave the university his farm.', 'ezra-cornell-statue')]),
  shot(18, 'dissolve', 'autumn', 'fair', (8.1, 8.2), [
    (0, 15, 190, '+1.7', -22, 222, 256, 52), (18, 14, 204, '+1.7', -22, 238, 256, 52)],
    [(3, 7, 'Morrill, McGraw and White, all three with their backs to the lawn.', 'mcgraw-hall')]),
  shot(18, 'dissolve', 'autumn', 'fair', (8.25, 8.35), [
    (0, 92, 157, '+1.7', 4, 10, 264, 36), (18, 92, 131, '+1.7', 2, 4, 266, 36)],
    [(3, 8, 'The bells are older than the tower. On opening day in 1868 they rang from a scaffold, on the spot where it stands.', 'mcgraw-tower')]),
  shot(18, 'dissolve', 'autumn', 'mist', (8.45, 8.55), [
    (0, 806, 402, 240.3, 560, 464, 244, 40), (18, 778, 406, 240.3, 540, 468, 244, 40)],
    [(3, 7, "Beebe Lake was a swamp until Ezra Cornell dammed it in 1838, to run another man's mill.", 'beebe-lake')]),
 ]),

 dict(slug='the-quad-and-its-ghosts', name='The quad and its ghosts', about='What stands on the Arts Quad, and what used to.', shots=[
  shot(19, 'fade', 'autumn', 'fair', (15.9, 16.0), [
    (0, 106, 172, '+2.5', -10, 163, 246, 28), (19, 103.5, 168.6, '+2.5', -14, 160.6, 246, 27)],
    [(3, 6, 'The founders have faced each other across this lawn since 1919.', 'ad-white-statue'), (10.5, 7, 'When a virgin crosses it at midnight, the story goes, they walk to the middle and shake hands.', 'footprints')]),
  shot(17, 'dissolve', 'autumn', 'fair', (16.1, 16.2), [
    (0, -80.5, 216.5, '+1.7', -36, 209, 257, 52), (17, -69, 205.5, '+1.7', -36, 207, 258, 54)],
    [(3, 8.5, 'The oldest halls show their best side to the valley. A grand terrace was planned along here, and never built.', 'white-hall')]),
  shot(17, 'dissolve', 'autumn', 'fair', (16.35, 16.45), [
    (0, 57.5, 126, '+1.7', 48, 44, 255, 48), (17, 57.5, 108, '+1.7', 50, 44, 256, 48)],
    [(3, 8, 'Boardman Hall stood where the library is now. Pieces of its carving are built into the ground floor.', 'boardman-hall')]),
  shot(16, 'dissolve', 'autumn', 'fair', (16.6, 16.7), [
    (0, 79, 257.5, '+1.7', 122, 217, 253, 44), (16, 77.5, 243, '+1.7', 122, 212, 253, 44)],
    [(3, 8, 'This end of Goldwin Smith Hall was a dairy, set close to the barn so that the milk had a short trip.', 'goldwin-smith-hall')]),
  shot(17, 'dissolve', 'autumn', 'fair', (16.85, 16.95), [
    (0, -48, 334, '+1.7', -92, 351, 262, 54), (17, -58, 343.5, '+1.7', -94, 352, 263, 58)],
    [(3, 8.5, 'Morse Hall, the chemistry building, burned here on a February day in 1916. The museum stands on the spot.', 'morse-hall')]),
  shot(24, 'dissolve', 'autumn', 'fair', (17.15, 17.35), [
    (0, 56, 112, '+17', 50, 226, 249, 48), (24, 48, 76, '+52', 40, 230, 245, 50)],
    [(4, 9.5, 'Elms once closed over these paths. By the 1970s disease had killed more than a thousand trees on campus.', 'arts-quad')]),
  shot(19, 'dissolve', 'autumn', 'clear', (18.4, 18.6), [
    (0, -100, 202.5, '+1.7', -41, 208, 266, 46), (19, -84, 203.5, '+1.7', -41, 208, 269, 48)],
    [(3, 11, 'In January 1880 an arc lamp was lit in this tower. Nothing else burned electric light for miles around, and people miles away could see it.', 'mcgraw-hall')]),
 ]),

 dict(slug='down-the-gorge', name='Down the gorge', about='Fall Creek from Beebe Lake to the city: a mile, and nearly 400 feet down.', shots=[
  shot(18, 'fade', 'autumn', 'fair', (13.0, 13.1), [
    (0, 660, 446, 242.3, 470, 478, 240, 48), (18, 522, 474, 243, 420, 466, 237, 50)],
    [(3, 7, 'The lake ends at a dam. Below it the creek has been cutting rock since the ice left.', 'beebe-lake')], ease='in'),
  shot(24, 'dissolve', 'autumn', 'fair', (13.2, 13.35), [
    (0, 484, 480, 246.5, 430, 466, 226, 55), (9, 450, 474.5, 241, 402, 455, 222, 55), (16, 422, 464, 231.5, 374, 440, 219, 55), (24, 390, 446, 225, 330, 436, 220, 55)],
    [(3, 7, 'Triphammer Falls, named for a hammer that the water used to work.', 'triphammer-falls'), (13, 7.5, 'The walls were mud and sand on the floor of a sea, in the Devonian.', 'fall-creek-gorge')]),
  shot(28, 'dissolve', 'autumn', 'fair', (13.4, 13.6), [
    (0, 372, 439, 223.2, 324, 435, 219.9, 56), (7, 308, 435, 222.7, 265, 454, 219, 56), (14, 251, 462, 221.8, 213, 491, 218.1, 56), (21, 202, 503, 220.9, 166, 534, 216.6, 56), (28, 152, 541, 219.4, 105, 549, 215.5, 56)],
    [(4, 8, 'Thurston Avenue goes over. The first bridge up there opened in 1897 and later carried the trolley.', 'thurston-avenue-bridge')], ease='none'),
  shot(31, 'dissolve', 'autumn', 'fair', (13.7, 13.9), [
    (0, 121, 550, 218.7, 72, 530, 213, 56), (8, 66, 524, 215.9, 20, 486, 203, 56), (17, 22, 482, 204.6, -30, 484, 200, 56), (24, -42, 489, 203.3, -92, 489, 196, 56), (31, -100, 490, 196.5, -150, 486, 192, 56)],
    [(3, 7, 'The small house by the water has made electricity for the campus since 1904.', 'hydro-plant'), (17, 8, 'Refuse a kiss on the Suspension Bridge at midnight, students say, and it falls into the gorge.', 'suspension-bridge')], ease='none'),
  shot(24, 'dissolve', 'autumn', 'fair', (14.4, 14.6), [
    (0, -137, 488, 193.8, -185, 484, 189.9, 56), (8, -205, 484, 192.5, -250, 496, 185, 56), (16, -274, 509, 182, -320, 528, 175, 56), (24, -340, 533, 176.6, -390, 540, 171, 56)],
    [(3, 7.5, 'From here down there is no path. The walls are too steep, and swimming is forbidden for good reasons.', 'fall-creek-gorge')], ease='none'),
  shot(22, 'dissolve', 'autumn', 'fair', (14.9, 15.1), [
    (0, -372, 538, 174.6, -420, 539, 171.5, 54), (9, -444, 541, 175, -487, 559, 171, 54), (16, -498, 570, 173, -545, 584, 165, 54), (22, -522, 578.5, 172.6, -640, 606, 128, 56)],
    [(3, 8, 'Ezra Cornell was a mechanic of 23 when he blasted a tunnel through the cliff on the left, for the mills below.', 'ithaca-falls')], ease='out'),
  shot(20, 'dissolve', 'autumn', 'fair', (15.6, 15.75), [
    (0, -640, 606, 128, -548, 585, 141, 50), (20, -700, 624, 150, -540, 580, 146, 44)],
    [(3, 8.5, 'Ithaca Falls. From here on the creek is an ordinary creek, and runs past back yards to Cayuga Lake.', 'ithaca-falls')]),
 ]),

 dict(slug='slope-at-sunset', name='Slope at sunset', about='The best free seat in Ithaca, from an hour before sunset until the lights come on.', shots=[
  shot(18, 'fade', 'autumn', 'fair', (17.05, 17.2), [
    (0, -73, 151, '+1.7', -14, 56, 260, 52), (18, -67, 130, '+1.7', -12, 44, 262, 52)],
    [(3, 8.5, 'Its real name is Library Slope. Students came down it on dining-hall trays until that was forbidden, around 1970.', 'libe-slope')]),
  shot(20, 'dissolve', 'autumn', 'fair', (17.3, 17.45), [
    (0, -57, 28, '+1.7', -600, -120, 214, 48), (20, -62, 20, '+1.7', -600, -60, 212, 46)],
    [(3, 7.5, 'The reading room under your feet has its windows in the hill. Everybody calls it the Cocktail Lounge.', 'uris-terrace')]),
  shot(20, 'dissolve', 'autumn', 'fair', (17.5, 17.65), [
    (0, -204, -8, '+1.7', 0, 0, 262, 34), (20, -221, -8, '+1.7', 0, 0, 261, 34)],
    [(3, 10, 'The War Memorial was placed so that its arch looks straight up the hill at the tower. It holds 264 names from the First World War.', 'war-memorial')]),
  shot(22, 'dissolve', 'autumn', 'fair', (17.75, 17.95), [
    (0, -168, 2, '+1.7', -10, 4, 264, 40), (22, -140, 0, '+1.7', -6, 2, 268, 42)],
    [(4, 7, 'The last sun goes up the tower and is gone from the clock a few minutes later.', 'mcgraw-tower')]),
  shot(26, 'dissolve', 'autumn', 'fair', (18.0, 18.4), [
    (0, -420, -120, 262, -10, 20, 252, 40), (26, -330, -190, 278, 0, 10, 258, 40)],
    [(3, 7, 'At six the bells play again. The evening concert ends with the Evening Song.', 'cornell-chimes')], cues=[(1, 'evening-song')]),
 ]),

 dict(slug='first-snow', name='First snow', about='A winter afternoon that turns white, from the quad to the lake and back.', shots=[
  shot(18, 'fade', 'winter', 'snow', (14.8, 14.9), [
    (0, 40, 318, '+1.7', 18, 200, 252, 50), (18, 33, 296, '+1.7', 12, 170, 254, 48)],
    [(3, 7.5, 'Ithaca has a word of its own for what falls when it cannot decide between rain and snow: ithacation.', 'arts-quad')]),
  shot(17, 'dissolve', 'winter', 'snow', (15.1, 15.2), [
    (0, 9, 6, '+1.7', 50, -38, 252, 48), (17, 23, -5, '+1.7', 50, -40, 253, 48)],
    [(3, 8, 'Sage Chapel is brick because the money did not run to stone. The founder lies in a crypt under this end.', 'sage-chapel')]),
  shot(22, 'dissolve', 'winter', 'snow', (15.4, 15.5), [
    (0, -83.7, 462, 227.5, -83, 540, 226, 56), (11, -83.6, 473, 227.7, -92, 545, 219, 56), (22, -83.4, 484, 227.8, -128, 540, 207, 56)],
    [(3, 7, 'Two professors of engineering designed this bridge. It moves a little when you walk on it.', 'suspension-bridge')]),
  shot(20, 'dissolve', 'winter', 'overcast', (15.8, 16.0), [
    (0, 517, 517, 240.2, 660, 425, 242, 48), (20, 536, 512, 240.2, 672, 420, 242, 46)],
    [(3, 10, 'They skated on this lake, played hockey on it, and came down the far bank on a toboggan slide until too many of them had broken their backs.', 'toboggan-slide')]),
  shot(24, 'dissolve', 'winter', 'snow', (16.9, 17.25), [
    (0, 70, 128, '+1.7', 2, 6, 266, 46), (24, 50, 94, '+1.7', 0, 2, 273, 46)],
    [(4, 7, 'The clock can be read from the lake, when it can be seen at all.', 'mcgraw-tower')], cues=[(6, 'hour')]),
 ]),

 dict(slug='night-on-the-hill', name='Night on the hill', about='Lamps, late windows and, when the sky is clear, everything else.', shots=[
  shot(20, 'fade', 'autumn', 'clear', (18.75, 18.95), [
    (0, -3, -108, '+1.7', 0, 0, 266, 52), (20, -3, -88, '+1.7', 0, 0, 270, 54)],
    [(3, 7, 'The tower keeps its lights on all night. So do some of the people around it.', 'mcgraw-tower')], cues=[(6, 'hour')]),
  shot(18, 'dissolve', 'autumn', 'clear', (19.6, 19.7), [
    (0, -119, 417, '+1.7', -94, 364, 262, 50), (18, -117.5, 411, '+1.7', -94, 363, 264, 50)],
    [(3, 9, 'Nearly 12,000 small lights on the ceiling of the open floor. Leo Villareal made it with Carl Sagan in mind.', 'johnson-museum')]),
  shot(18, 'dissolve', 'autumn', 'clear', (20.5, 20.6), [
    (0, 21, 102, '+1.7', -10, 24, 262, 52), (18, 14, 89, '+1.7', -10, 22, 263, 52)],
    [(3, 7, 'Andrew White gave this library 30,000 books. The iron shelves made for them are still inside.', 'uris-library')]),
  shot(18, 'dissolve', 'autumn', 'clear', (21.5, 21.6), [
    (0, 102, -348.5, '+1.7', 188, -331, 256, 46), (18, 119, -348.5, '+1.7', 188, -331, 256, 48)],
    [(3, 8, 'Duffield Hall. The atrium is open all night, and in the clean room behind it people are at work in white suits.', 'duffield-hall')]),
  shot(20, 'dissolve', 'autumn', 'clear', (22.4, 22.6), [
    (0, 879, 543, '+1.7', 868, 578, 284, 50), (20, 871, 535, '+1.7', 866, 578, 290, 56)],
    [(3, 8, 'Fuertes Observatory. On a clear Friday night anyone may come and look through the telescope of 1923.', 'fuertes-observatory')]),
  shot(24, 'dissolve', 'autumn', 'clear', (23.6, 23.95), [
    (0, 150, -120, 330, -30, 40, 270, 46), (24, 230, -190, 372, -60, 60, 262, 46)],
    [(4, 9, 'Carl Sagan taught here from 1968 and is buried across the gorge, under a flat black stone that people cover with blue marbles.', 'carl-sagan-grave')], cues=[(2, 'quarter')]),
 ]),
]

def flight(tours, step=.1):
    code = "import('%s').then(({track})=>{const T=JSON.parse(require('fs').readFileSync(0));console.log(JSON.stringify(T.map(t=>t.shots.map(s=>{const f=track(s),o=[];for(let x=0;x<=s.seconds+1e-6;x+=%g){const v=f(x);o.push([...v.p,...v.l,v.fov])}return o}))))})" % (HERE / 'path.mjs', step)
    return json.loads(subprocess.run(['node', '-e', code], input=json.dumps(tours), capture_output=True, text=True, check=True).stdout)

def main():
    from world import World, GEN
    W = World(); only = set(sys.argv[1:]); step = .1; out = ROOT / 'web/public/data/tours.json'
    P = {p['slug'] for p in json.loads((ROOT / 'web/public/data/places.json').read_text())['places']}
    B = json.loads((GEN / 'bridges/bridges.json').read_text())['bridges'] if (GEN / 'bridges/bridges.json').exists() else []
    z = lambda e, n, h: float(W.at(W.ground, e, n)) + float(h) if isinstance(h, str) else float(h)
    r = lambda x: round(float(x), 2)
    for t in TOURS:
        t['seconds'] = sum(s['seconds'] for s in t['shots'])
        for s in t['shots']:
            s['keys'] = [dict(t=k[0], p=[r(k[1]), r(k[2]), r(z(*k[1:4]))], l=[r(k[4]), r(k[5]), r(z(*k[4:7]))], fov=k[7]) for k in s['keys']]
    F = flight(TOURS, step); worst = 0
    for t, ff in zip(TOURS, F):
        if only and t['slug'] not in only: continue
        print(f"\n{t['name']}  {t['seconds']} s, {len(t['shots'])} shots")
        for i, (s, f) in enumerate(zip(t['shots'], ff)):
            f = np.array(f); p, l = f[:, :3], f[:, 3:6]; v = np.linalg.norm(np.diff(p, axis=0), axis=1) / step; d = l - p; d /= np.linalg.norm(d, axis=1)[:, None]
            pan = np.degrees(np.arccos(np.clip((d[1:] * d[:-1]).sum(1), -1, 1))) / step; g = p[:, 2] - W.at(W.ground, p[:, 0], p[:, 1]); say = []
            under = np.zeros(len(p), bool)
            for b in B:
                a, u = np.array(b['a']), np.array(b['u']); q = p[:, :2] - a; al = q @ u; ac = q @ np.array([-u[1], u[0]]) - b['tc']; on = (al > b['s'][0] - 2) & (al < b['s'][1] + 2) & (np.abs(ac) < b['hw'] + 3)
                if on.any():
                    dz = p[on, 2] - np.polyval(b['prof'], al[on]); under |= on
                    if (dz < 0).any(): say.append(f"{'under' if dz.max() < -2.5 else 'HITS'} {b['slug']} ({dz.max():+.1f} m)")
                    elif dz.min() < 1.4: say.append(f"HITS deck of {b['slug']} ({dz.min():+.1f})")
            sf = np.array([W.win(W.solid, *q, .8).max() for q in p[:, :2]]) - p[:, 2]; sf[under] = -9; c = W.crown(p); tr = W.trunk(p)
            if g.min() < 1.3: say.append(f'GROUND {g.min():.1f} m')
            if sf.max() > -.4: say.append(f'HOUSE {sf.max():+.1f} m at {np.argmax(sf)*step:.1f} s')
            if c.min() < .7: say.append(f'LEAVES {c.min():.1f} m at {np.argmin(c)*step:.1f} s')
            if tr.min() < .9 and g[np.argmin(tr)] < 14: say.append(f'TRUNK {tr.min():.1f} m')
            th = W.thing(p); low = g < 9
            if low.any() and th[low].min() < 1.1: say.append(f'LAMP {th[low].min():.1f} m at {np.flatnonzero(low)[np.argmin(th[low])]*step:.1f} s')
            if pan.max() > 7: say.append(f'pans {pan.max():.0f} deg/s')
            m = [k for k in range(0, len(f), 20)]; hid = [k * step for k in m if not W.sees(p[k], [l[k]], skip=32, leaves=s['season'] != 'winter')[0]]
            if hid: say.append(f'target hidden {len(hid)}/{len(m)}')
            for c0 in s['captions']:
                if c0.get('place') and c0['place'] not in P: say.append('no place ' + c0['place'])
                n = len(c0['text']); need = 1.2 + n / 17
                if c0['d'] < need: say.append(f'caption needs {need:.0f} s, has {c0["d"]}')
                if c0['t'] + c0['d'] > s['seconds']: say.append('caption runs past the shot')
            worst += any(x.isupper() for w in say for x in [w.split()[0]] if len(w.split()[0]) > 3)
            print(f"  {i+1} {s['seconds']:3} s {s['season'][:3]} {s['hour'][0]:5.2f}  {np.sum(v)*step:5.0f} m, up to {v.max():4.1f} m/s, turn {pan.max():3.1f} deg/s, ground {g.min():5.1f}, leaves {c.min():5.1f}  {'; '.join(say)}")
    out.write_text(json.dumps(dict(version=1, tours=TOURS), ensure_ascii=False, separators=(',', ':'))); print('\n', out, out.stat().st_size, 'bytes;', worst, 'shots hit something')
if __name__ == '__main__': main()
