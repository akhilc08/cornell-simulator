"""gen/trees/quad/index.json: kinds (how leaves sit, colours, textures) and the trees whose files are there. usage: index.py      (on the main forge, after the .qt files have arrived)"""
import json, os, sys, glob, gzip, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from quad import trees, S
G = os.path.expanduser('~/far-above/web/public/gen/trees/'); O = G + 'quad/'; SP = json.load(open(G + 'species.json'))['species']; TK = os.path.expanduser('~/scratch/trees/tex/'); TQ = S + 'tex/'
def meta(p): return json.load(open(p)) if os.path.exists(p) else None
# kind: palette of the kit, single leaves, spray sheet of the kit, bark, then what differs
#   leaf: per = leaves crowding at the tip, ang = angle to the shoot (radians), size = smallest and largest against the mean length, face = turned to the light;  lai = leaf area over ground area
B = dict(per=4, droop=.22, fold=.30, ang=(.6, 1.45), face=.55, petiole=.03, opp=False, size=(.62, 1.18)); D = dict(lai=5.6, flare=.62, tile=.9, moss=.8, relief=1., barkTile=1.)
K = {
 'red_oak': dict(pal='red_oak', leaf='oak', spray='oak', bark='oak', **D), 'black_oak': dict(pal='red_oak', leaf='oak', spray='oak', bark='oak', **D, over=dict(fall=[[.20, .075, .025], [.225, .125, .040], [.13, .11, .034]])),
 'white_oak': dict(pal='red_oak', leaf='oak', spray='oak', bark='oak', **D, over=dict(fall=[[.17, .060, .034], [.19, .095, .046], [.125, .10, .036]], limb=[.20, .19, .165])), 'english_oak': dict(pal='red_oak', leaf='oak', spray='oak', bark='oak', **{**D, 'lai': 6.2}, over=dict(fall=[[.16, .115, .032], [.185, .13, .042], [.075, .085, .026]], turn=[.45, 1.0, .95, .3])),
 'shingle_oak': dict(pal='red_oak', leaf='lance', spray='lance', bark='oak', **D), 'pin_oak': dict(pal='red_oak', leaf='oak', spray='pinoak', bark='oak', **D, scale=.72), 'sugar_maple': dict(pal='sugar_maple', leaf='maple', spray='maple', bark='maple', **D, opp=True), 'red_maple': dict(pal='red_maple', leaf='redmaple', spray='redmaple', bark='redmaple', **D, opp=True),
 'field_maple': dict(pal='norway_maple', leaf='maple', spray='maple', bark='ridge', **D, opp=True, scale=.6), 'linden': dict(pal='linden', leaf='linden', spray='linden', bark='ridge', **D), 'katsura': dict(pal='linden', leaf='heart', spray='linden', bark='ridge', **D), 'sweetgum': dict(pal='red_maple', leaf='maple', spray='maple', bark='ridge', **D, scale=.9), 'buckeye': dict(pal='norway_maple', leaf='lance', spray='pinnate', bark='maple', **D),
 'zelkova': dict(pal='elm', leaf='beech', spray='elm', bark='smooth', **D, scale=.8, over=dict(fall=[[.21, .10, .034], [.22, .075, .030], [.13, .10, .030]])), 'elm': dict(pal='elm', leaf='elm', spray='elm', bark='elm', **D), 'beech': dict(pal='beech', leaf='beech', spray='beech', bark='smooth', **D), 'ginkgo': dict(pal='ginkgo', leaf='heart', spray='ginkgo', bark='ginkgo', **D, scale=.8),
 'hickory': dict(pal='ash_walnut', leaf='lance', spray='pinnate', bark='locust', **D), 'magnolia': dict(pal='magnolia', leaf='lance', spray='magnolia', bark='smooth', **D), 'cherry': dict(pal='cherry', leaf='round', spray='cherry', bark='cherry', **D), 'plane': dict(pal='london_plane', leaf='maple', spray='plane', bark='plane', **D, scale=1.35), 'small': dict(pal='crabapple', leaf='apple', spray='apple', bark='apple', **D)}
NEAR = dict(linden='sugar_maple', beech='sugar_maple', ginkgo='honeylocust', ash_walnut='honeylocust', magnolia='crabapple', cherry='crabapple', norway_maple='sugar_maple')
def kinds(used):
    out = {}
    for k in used:
        c = K[k]; pal = c['pal']; pal = pal if pal in SP else NEAR.get(pal, 'red_oak'); P = {**SP[pal]['palette'], **c.get('over', {})}; tl = sum(a * b for a, b in zip(P['twig'], (.3, .59, .11))) * .72; P['twig'] = [round(tl * a, 4) for a in (1.10, 1., .84)]; ll = sum(a * b for a, b in zip(P['limb'], (.3, .59, .11))) * .86; P['limb'] = [round(ll * a, 4) for a in (1.06, 1., .87)]; L = meta(f"{TQ}leaf_{c['leaf']}.json"); sp = c['spray'] if os.path.exists(f"{G}tex/{c['spray']}_0a.ktx2") and meta(f"{TK}{c['spray']}.json") else SP[pal]['leaf']; M = meta(f'{TK}{sp}.json'); leaf = {**B, 'len': L['diag'] * c.get('scale', 1.), 'cells': 4, 'cover': L['cover'], 'opp': c.get('opp', False)}
        tw = 'opp' if c.get('opp') else 'alt'; TW = meta(f'{TQ}twigs_{tw}.json'); out[k] = dict(haze=dict(**TW, depth=c.get('depth', .46)), leaf=leaf, spray=M['0'], bough=M['1'], lai=c['lai'], tile=c['tile'], flare=c['flare'], needle=False, look=dict(twigs=f'quad/tex/twigs_{tw}_b', palette={q: P[q] for q in ('summer', 'spring', 'fall', 'brown', 'turn', 'lum', 'twig', 'limb', 'gloss')}, sheets=[f"quad/tex/leaf_{c['leaf']}_", f'tex/{sp}_0', f'tex/{sp}_1'], lums=[L['lum'], M['lum'], M['lum']], cells=[4, 2, 2], bark=f"tex/bark_{c['bark']}_", barkTile=c['barkTile'], relief=c['relief'], moss=c['moss']))
    return out
if __name__ == '__main__':
    T = []; used = set(); rng = np.random.default_rng(3)
    for t in trees():
        f = f"{O}{t['id']}.qt"
        if not os.path.exists(f): continue
        raw = gzip.open(f).read(200000); n = int(np.frombuffer(raw[:4], '<u4')[0]); h = json.loads(raw[4:4 + n]); used.add(t['kind']); T.append(dict(id=t['id'], at=[t['x'], t['y']], foot=h['foot'], key=t['kind'], h=h['h'], r=h['r'], dbh=h['dbh'], base=h['base'], seed=round(float(rng.uniform()), 3), time=round(t['time'] / 127, 3), cover=round(t['cover'] / 127, 3), fall=[*t['fall'], t['fk']], tone=round(float(rng.uniform(.3, .8)), 2), lichen=round(float(rng.uniform(.2, .9)), 2)))
    json.dump(dict(version=1, kinds=kinds(sorted(used)), trees=T), open(O + 'index.json.tmp', 'w'), separators=(',', ':')); os.replace(O + 'index.json.tmp', O + 'index.json'); print(len(T), 'trees,', sorted(used))
