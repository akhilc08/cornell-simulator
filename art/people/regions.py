"""Gives every UV island of a body a region. Rules first, then corrections by hand (looked at one by one)."""
import numpy as np
from clips import NAMES
SKIN, HAND, TOP, BOTTOM, SHOE, UNDER, HAIR, EYE = range(8)
RNAMES = ['skin', 'hand', 'top', 'bottom', 'shoe', 'under', 'hair', 'eye']
H = [i for i, n in enumerate(NAMES) if n in ('handL', 'handR') or n[0] == 'f' and n[1] in 'LR']; F = [NAMES.index(n) for n in ('footL', 'footR', 'toeL', 'toeR')]
G = [NAMES.index(n) for n in ('thighL', 'thighR', 'calfL', 'calfR')]; CALF = [NAMES.index(n) for n in ('calfL', 'calfR')]
# name: {region: [islands]}, only where the rules get it wrong
FIX = {
    'Business_Female_04': {UNDER: [8, 9, 19]}, 'Delivery_Male_01': {TOP: [0, 3, 4, 7, 15, 16], SHOE: [8, 9, 10, 11, 12, 13, 17, 18]},
    'Female_Adult_01': {TOP: [0, 7, 12, 13, 15, 16]}, 'Female_Adult_02': {TOP: [0], UNDER: [8, 9, 12, 13, 20, 21]}, 'Female_Adult_03': {TOP: [2, 3, 10, 11, 18, 19, 20, 29, 32, 33, 34, 35, 36, 37], UNDER: [14, 15, 23, 24, 25, 26, 27, 28]},
    'Female_Adult_04': {SHOE: [8, 9, 11, 12, 15, 16], UNDER: [5, 7]}, 'Female_Adult_05': {TOP: [0, 3, 4, 9, 12, 13, 18, 19], UNDER: [7, 8, 16, 17, 24, 25]}, 'Female_Adult_06': {TOP: [0, 1, 4, 5, 10, 11], BOTTOM: [2, 3], SHOE: [8, 9, 12, 13]},
    'Female_Adult_07': {SHOE: [7, 8, 9, 10, 14, 15, 16, 17]}, 'Female_Adult_09': {UNDER: [9, 10, 14, 17, 18, 19]}, 'Female_Adult_12': {BOTTOM: [2, 3, 12, 13, 14, 15], SKIN: [4, 5, 18, 19, 20]}, 'Female_Adult_13': {UNDER: [7, 8, 15, 16, 17, 24]},
    'Female_Adult_15': {BOTTOM: [1, 2, 14, 16], SHOE: [8, 9, 10, 11, 12, 13, 15, 19, 20, 21, 22]}, 'Female_Adult_17': {TOP: [0, 3, 12], SHOE: [8, 9, 10, 11, 16, 17]}, 'Gardener_Male_01': {SHOE: [9, 10, 11, 12, 15, 16], HAND: [7, 8]},
    'Male_Adult_01': {TOP: [0, 7, 8, 13, 15], UNDER: [14]}, 'Male_Adult_03': {TOP: [0, 3, 4, 12, 13], UNDER: [7, 14, 15, 16]}, 'Male_Adult_04': {TOP: [2, 3, 4, 5, 6, 16, 21, 22, 26, 27], UNDER: [9, 12, 13, 14, 15, 24, 25, 28]},
    'Male_Adult_05': {TOP: [0, 5, 6, 13, 14, 15, 16], UNDER: [3, 4, 7, 10, 19, 20, 23, 24]}, 'Male_Adult_07': {TOP: [2, 3, 4, 5, 6, 13, 14, 15, 16, 24, 25], UNDER: [7, 12, 19, 20, 21, 22, 23, 26, 27]},
    'Male_Adult_08': {TOP: [0, 3, 4, 9, 10, 11, 15, 16], UNDER: [14, 17, 18]}, 'Male_Adult_10': {TOP: [0, 3, 4, 11, 12, 13, 14]}, 'Male_Adult_12': {TOP: [0, 3, 4, 5, 13, 14], UNDER: [8]}, 'Male_Adult_14': {TOP: [0, 3, 4, 9, 10, 13, 14], BOTTOM: [1, 2]},
    'Male_Adult_16': {TOP: [0, 5, 6], UNDER: [11, 12, 13, 14]}, 'Male_Adult_18': {TOP: [0, 3, 4, 5, 10, 13, 14, 15, 16, 17]}, 'Sports_Female_02': {TOP: [2, 3, 15, 16, 19]}, 'Sports_Male_04': {TOP: [0, 15, 16], BOTTOM: [5, 6, 11, 12], SHOE: [7, 8, 13, 14]},
}
def classify(n, W, I, t, info):
    """info: rows of islands.py. Returns the region of every triangle."""
    k_ = t.max() + 1; reg = np.full(k_, UNDER); rows = {r['k']: r for r in info}; share = np.zeros((k_, len(NAMES)))
    for k in range(k_): share[k] = W[np.unique(I[t == k])].sum(0); share[k] /= share[k].sum() + 1e-9
    hands = [k for k in rows if share[k][H].sum() > 0.85 and rows[k]['tris'] > 300] or [k for k in rows if share[k][H].sum() > 0.5 and rows[k]['tris'] > 300]
    hc = np.mean([rows[k]['rgb'] for k in hands], 0); chroma = lambda c: np.array(c[:2]) / (sum(c) + 1e-6)
    def skinlike(c): return sum(c) > 0.12 and c[0] > c[1] * 1.25 and c[1] > c[2] * 1.05 and np.abs(chroma(c) - chroma(hc)).max() < 0.075 and 0.3 < sum(c) / sum(hc) < 2.6
    tops = [k for k in rows if share[k][F + G].sum() < 0.3 and k not in hands and not skinlike(rows[k]['rgb'])]; main = np.array(rows[min(tops)]['rgb']) if tops else np.zeros(3)
    for k in range(k_):
        r = rows.get(k); s = share[k]
        if r is None: reg[k] = SHOE if s[F].sum() > 0.5 else BOTTOM if s[G].sum() > 0.5 else HAND if s[H].sum() > 0.8 else UNDER; continue
        c = r['rgb']; sk = skinlike(c)
        if k in hands: reg[k] = HAND
        elif s[F].sum() > 0.55: reg[k] = SKIN if sk and max(share[k][G]) < 0.9 and r['z'][1] > 0.05 else SHOE
        elif sk: reg[k] = SKIN
        elif s[G].sum() > 0.45 and r['area'] > 0.004: reg[k] = BOTTOM
        elif s[H].sum() > 0.7 and r['area'] < 0.012: reg[k] = UNDER
        elif np.abs(np.array(c) - main).max() < 0.04 + 0.35 * main.max(): reg[k] = TOP
        else: reg[k] = UNDER
    for g, ks in FIX.get(n, {}).items():
        for k in ks: reg[k] = g
    return reg[t], reg
