# -*- coding: utf-8 -*-
"""ZEPHQ3: which creatures of the final region this batch places -> q3/sel.pkl."""
import io, os, sys, pickle, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
W = r'D:\_zsdc\forever\q3'
P = pickle.load(open(os.path.join(W, 'region.pkl'), 'rb'))
B1 = pickle.load(open(r'D:\_zsdc\forever\q1\built.pkl', 'rb'))
B2 = pickle.load(open(r'D:\_zsdc\forever\q2\built.pkl', 'rb'))
DEFINED = set(B1['names']) | set(B2['own'])
#   spawn markers, spirit healers placed by the map package, invisible helpers
SKIP = {6491, 256997, 270313, 256634, 273972, 255013, 253281, 253306}
HOSTILE = {14, 16, 3578, 3672, 3559}
NEUTRAL = {7, 189, 634, 3587, 91}
CRITTER = {31, 188}
keep = {}
for e, pts in P['here'].items():
    if e in SKIP or e not in P['ct']:
        continue
    keep[e] = pts
need = {253590, 253844, 253284, 253285, 256635, 252378, 252762, 252763, 252765, 254596, 270201, 252666}
assert need <= set(keep), need - set(keep)
print('kept', len(keep), 'entries', sum(map(len, keep.values())), 'spawns | defined by earlier batches', len(set(keep) & DEFINED))
print('factions', collections.Counter(int(P['ct'][e].get('faction') or 0) for e in keep))
pickle.dump(dict(keep=keep, HOSTILE=HOSTILE, NEUTRAL=NEUTRAL, CRITTER=CRITTER, own=sorted(set(keep) - DEFINED), old=sorted(set(keep) & DEFINED)), open(os.path.join(W, 'sel.pkl'), 'wb'))
