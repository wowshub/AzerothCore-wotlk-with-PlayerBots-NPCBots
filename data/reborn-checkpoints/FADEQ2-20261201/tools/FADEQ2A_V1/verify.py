# -*- coding: utf-8 -*-
"""Independent pass over batch two: every placement and every metre of the escort walk against the real floor."""
exec(open(r'D:\_zsdc\fading\q2\ground.py', encoding='utf-8').read())
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
D = pickle.load(open(r'D:\_zsdc\fading\q2\built.pkl', 'rb'))
pts = [('npc', s[0], s[1], s[2], s[3]) for s in D['spawns']] + [('obj', g[0], g[1], g[2], g[3]) for g in D['gos']] + [('walk', k, p[0], p[1], p[2]) for k, p in enumerate(D['walk'], 1)] + \
      [('ambush', k, p[0], p[1], p[2]) for k, p in D['ambush'].items()]
load_floors([(p[2], p[3], 5) for p in pts])
bad = []
for kind, e, x, y, z in pts:
    floors = floors_at(x, y)
    under = [f for f in floors if f <= z + 0.6]
    gap = z - under[-1] if under else None
    through = [round(f - z, 1) for f in floors if z + 0.6 < f < z + 2.2]
    if gap is None or gap > 0.5 or through:
        bad.append((kind, e, round(x, 1), round(y, 1), round(z, 2), gap and round(gap, 2), through))
print('checked', len(pts), 'flagged', len(bad))
for b in bad:
    print('  ', b)
boss = next(s for s in D['spawns'] if s[0] == 9270114)
near = sorted((round(math.dist(boss[1:4], s[1:4])), s[0]) for s in D['spawns'] if s[0] in (9270111, 9270112, 9270113))[:4]
print('boss at (%.0f, %.0f, %.1f), nearest others %s, on terrain %s' % (boss[1], boss[2], boss[3], near, abs(terrain(boss[1], boss[2]) - boss[3]) < 0.4))
hostile = [s for s in D['spawns'] if s[0] in (9270111, 9270112, 9270113, 9270117)]
print('closest hostile to the escort walk %.1f yd, to the forward camp %.0f yd' % (
    min(math.dist((p[0], p[1]), (s[1], s[2])) for p in D['walk'] for s in hostile), min(math.dist(D['camp'][:2], (s[1], s[2])) for s in hostile)))
steps = [abs(b[2] - a[2]) / max(0.1, math.dist(a[:2], b[:2])) for a, b in zip(D['walk'], D['walk'][1:])]
print('steepest walk leg %.2f' % max(steps))
