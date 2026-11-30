import pickle, math, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
exec(open(r'D:\_zsdc\gil\b7\paths.py', encoding='utf-8').read().split(chr(10) + "if __name__ == ")[0])
A = pickle.load(open(r'D:\_zsdc\gil\retail654.pkl', 'rb'))
by = collections.defaultdict(list)
for r in A['creature']:
    by[r['id']].append(r)
for r in A['gameobject']:
    by['g' + r['id']].append(r)
P = lambda r: (float(r['position_x']), float(r['position_y']), float(r['position_z']))
for e in '37873 37874 37876 38764 37875 37735 37733 37783 37803 38143 37802 37686 37685 g201939 g201950 g201951 g201952'.split():
    for r in sorted(by[e], key=lambda r: r['guid']):
        x, y, z = P(r)
        print(e, r['PhaseId'], (round(x), round(y), round(z, 1)), 'walk', walk(x, y), 'ground', round(ground(x, y), 1))
for e, limit in (('37757', 3), ('38022', 3), ('37692', 3), ('37786', 3), ('g201914', 3), ('g201775', 3)):
    got = [r for r in by[e] if r['PhaseId'] in ('0', '186')]
    ok = [r for r in got if any(c == 'M' and abs(h - P(r)[2]) < limit for h, c in walk(*P(r)[:2]))]
    ok0 = [r for r in ok if r['PhaseId'] == '0']
    print(e, 'spawns', len(got), 'with floor', len(ok), 'phase0', len(ok0))
dk = (-2064.0, 1259.0, -86.0)
pts = dict(darius=(-2070, 1278, -85.3), banshee=(-2217, 1546, -41), moonleaf=(-2102, 1499, -60), cabin=(-2119, 1630, -41.6), stormgwen=(-2457, 1556, 19), krennan=(-2213, 1152, 49), walden=(-1903, 957, 77), ashbury=(-2092, 765, 94), genn=(-2045, 977, 70),
           lorna=(-1369, 1210, 36), mine=(-1207, 912, 24), village=(-1129, 1148, 24))
for a, b in (('darius', 'banshee'), ('darius', 'moonleaf'), ('darius', 'cabin'), ('darius', 'stormgwen'), ('stormgwen', 'krennan'), ('krennan', 'walden'), ('krennan', 'ashbury'), ('genn', 'walden'), ('genn', 'lorna'), ('lorna', 'mine'), ('lorna', 'village')):
    report(a + ' > ' + b, tuple(map(float, pts[a])), tuple(map(float, pts[b])))
