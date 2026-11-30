# -*- coding: utf-8 -*-
"""ZEPHQ2: which creatures of the surveyed region this batch spawns -> q2/sel.pkl."""
import io, os, sys, pickle, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
W = r'D:\_zsdc\forever\q2'
P = pickle.load(open(os.path.join(W, 'region.pkl'), 'rb'))
Q1 = pickle.load(open(r'D:\_zsdc\forever\q1\built.pkl', 'rb'))
OWN1 = set(Q1['names'])
ct, lv = P['ct'], P['lv']
fac = lambda e: int(ct[e].get('faction') or 0)
#   factions of the repack: which of them fight the player here
HOSTILE = {14, 16, 3578, 3672, 3559}
NEUTRAL = {7, 189, 634, 3587}
CRITTER = {31, 188}
#   spawn markers, other phases of a character already placed, and the spirit healers ZEPH1A placed
SKIP = {253357, 272049, 6491, 15384, 256997, 270313, 263612, 252957, 253590, 253844, 260628, 253284, 253285, 253812, 253813, 253286, 254128, 268679, 268762, 253306, 256252}


def later(x, y):
    """The cult fortress, the Shadowgale woods and the druid camp in the east: the next batch."""
    return (x >= 2900 and y <= 1300) or (x >= 2370 and y <= 870)      # the second: the siege west of Valanaar


keep, why = {}, collections.Counter()
for e, pts in P['here'].items():
    r = ct.get(e)
    if not r or e in SKIP:
        why['marker or phase'] += 1
        continue
    if e not in lv:
        why['no level (newer addition)'] += 1
        continue
    low = int(lv[e][0])
    f = fac(e)
    pts = [p for p in pts if not later(p[0], p[1])]
    if not pts:
        why['later area'] += 1
        continue
    if f in HOSTILE | NEUTRAL and low > 10:
        why['above this batch'] += 1
        continue
    if e in (254294, 254296):
        why['war scene of the next batch'] += 1
        continue
    keep[e] = pts
need = {251523, 251903, 254089, 251993, 251905, 251906, 251991, 251904, 257065, 252095, 252155, 252172, 252383, 252476, 257006, 252448, 252800, 250929,
        251966, 256966, 252076, 252077, 255534, 256935, 254589, 251918, 252068, 251662, 251291, 251284, 251261, 257532, 251145, 251448, 252802, 252820, 251707,
        254588, 251727, 251314, 251245, 251661, 251366}
missing = need - set(keep) - {251366}          # Aetheen already stands in the start village
assert not missing, missing
print('kept', len(keep), 'entries', sum(map(len, keep.values())), 'spawns; of them defined by batch 1:', sorted(set(keep) & OWN1), '| dropped', dict(why))
print('factions', collections.Counter(fac(e) for e in keep))
pickle.dump(dict(keep=keep, HOSTILE=HOSTILE, NEUTRAL=NEUTRAL, CRITTER=CRITTER, own1=sorted(set(keep) & OWN1)), open(os.path.join(W, 'sel.pkl'), 'wb'))
