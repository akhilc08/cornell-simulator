"""The trees of the Arts Quad that get a model of their own: who they are, where their trunk really stands, what kind they are, and hints from looking at the photographs.
Sources: census.json (census.py: list from trees.bin, inventory names, true foot from lidar and photographs, trunk width in the photographs)."""
import json, os, re, numpy as np
S = os.path.expanduser('~/scratch/quadtrees/')
# by botanical name, first match wins: (pattern, kind)
KIND = [(r'Quercus alba|Quercus montana|bicolor|muehlenb|macrocarpa', 'white_oak'), (r'Quercus robur', 'english_oak'), (r'velutina|coccinea', 'black_oak'), (r'imbricaria', 'shingle_oak'), (r'palustris', 'pin_oak'), (r'Quercus', 'red_oak'),
        (r'Acer saccharum', 'sugar_maple'), (r'Acer (rubrum|x freemanii)', 'red_maple'), (r'Acer (campestre|platanoides)', 'field_maple'), (r'Acer', 'small'), (r'Tilia', 'linden'), (r'Cercidiphyllum', 'katsura'), (r'Liquidambar', 'sweetgum'), (r'Aesculus', 'buckeye'),
        (r'Zelkova', 'zelkova'), (r'Ulmus', 'elm'), (r'Fagus|Carpinus', 'beech'), (r'Ginkgo', 'ginkgo'), (r'Carya|Fraxinus|Juglans', 'hickory'), (r'Pinus strobus', 'white_pine'), (r'Pinus', 'scots_pine'), (r'Magnolia', 'magnolia'), (r'Prunus', 'cherry'), (r'Platanus', 'plane'),
        (r'Larix', 'larch'), (r'Juniperus|Chamaecyparis|Thuja', 'arborvitae'), (r'Malus|Crataegus|Syringa|Cornus|Cercis|Amelanchier|Koelreuteria|Cotinus|Stewartia|Nyssa', 'small')]
BYKEY = dict(red_oak='red_oak', pin_oak='pin_oak', sugar_maple='sugar_maple', red_maple='red_maple', norway_maple='field_maple', linden='linden', elm='elm', beech='beech', ginkgo='ginkgo', ash_walnut='hickory', white_pine='white_pine', austrian_pine='scots_pine', norway_spruce='larch', magnolia='magnolia', cherry='cherry', london_plane='plane', arborvitae='arborvitae', honeylocust='elm', crabapple='small', birch='elm', hemlock='arborvitae')
def kind(t):
    for p, k in KIND:
        if t['bot'] and re.search(p, t['bot']): return k
    return BYKEY.get(t['sp'], 'red_oak')
# growth habit in grow.py for each kind
HABIT = dict(red_oak='red_oak', black_oak='red_oak', white_oak='white_oak', english_oak='white_oak', shingle_oak='pin_oak', pin_oak='pin_oak', sugar_maple='sugar_maple', red_maple='sugar_maple', field_maple='sugar_maple', linden='linden', katsura='linden', sweetgum='linden', buckeye='sugar_maple', zelkova='elm', elm='elm', beech='linden', ginkgo='linden', hickory='red_oak', plane='red_oak', magnolia='linden', cherry='linden', small='linden')
# what the photographs say, by id: stem = height up to which there is one single stem, girth = trunk in cm where the inventory is wrong, base = lowest foliage today
HINT = {'e0065n1335': dict(stem=5.5), 'e0687n2093': dict(girth=95), 'e0224n0870': dict(stem=3.3, base=3.2, r=7.3, fill=True)}   # 95: about 36 px at 16 m in the client's picture of 2019
def ident(t): return f"{'e' if t['x'] >= 0 else 'w'}{abs(round(t['x'] * 10)):04d}{'n' if t['y'] >= 0 else 's'}{abs(round(t['y'] * 10)):04d}"
SHIFT = np.array([.35, -.85])                      # inventory to true foot, median over the trunks that lidar and photographs both show
def foot(t):
    """lidar returns on the lower trunk first, then photographs, then the median shift of the inventory"""
    p = np.array([t['x'], t['y']]); l = np.array(t['lt']) if t.get('lt') else None; q = np.array(t['pt']) if t.get('pt') and t.get('ps', 0) - max(t.get('pbg', 0), 0) > .06 else None; g = p + (SHIFT if t['flags'] & 1 else 0)
    if l is not None and q is not None and np.hypot(*(l - q)) < .7: return .65 * l + .35 * q
    if l is not None and t['ln'] >= 4 and np.hypot(*(l - g)) < 1.3: return l
    if q is not None and np.hypot(*(q - g)) < 1.2: return q
    if l is not None and np.hypot(*(l - g)) < .8: return .6 * l + .4 * g
    return g
def trees():
    T = json.load(open(S + 'census.json'))
    for t in T:
        t['id'] = ident(t); t['kind'] = kind(t); f = foot(t); t['fx'], t['fy'] = round(float(f[0]), 2), round(float(f[1]), 2); h = HINT.get(t['id'], {}); t['stem'] = h.get('stem', 0.); t['girth'] = h.get('girth', t.get('girth') or t['dbh']); t['base'] = h.get('base', t['base']); t['r'] = h.get('r', t['r']); t['fill'] = h.get('fill', False)      # fill: shape by eye from a newer picture, not traced
    return T
if __name__ == '__main__':
    import collections
    T = trees(); print(len(T), collections.Counter(t['kind'] for t in T))
