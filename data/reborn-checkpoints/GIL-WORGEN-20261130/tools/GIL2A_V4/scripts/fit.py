# -*- coding: utf-8 -*-
"""Read only: with the retail sizes, how far does each gate reach compared with the walkable opening of its archway?"""
import io, sys, math, pickle

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
data = pickle.load(open(r'D:\_zsdc\gil\nav.pkl', 'rb'))


def inside(poly, x, y):
    n, hit = len(poly), False
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        if (a[1] > y) != (b[1] > y) and x < a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
            hit = not hit
    return hit


for name, (x, y, z), o, half, size in (('north 195581 (model B)', (-1403.0, 1450.0, 35.9), 4.707, 18.6, 0.6), ('east 195578 (model A)', (-1429.6, 1342.8, 35.4), 1.818, 15.1, 0.89)):
    near = [p for p, c in data if any(math.hypot(v[0] - x, v[1] - y) < 25 and abs(v[2] - z) < 4 for v in p)]
    dx, dy = -math.sin(o), math.cos(o)          # the gate's local Y axis
    fx, fy = math.cos(o), math.sin(o)
    print(name, 'half width', round(half * size, 1), '(unscaled', half, ')')
    for off in (-3, 0, 3):
        walk = [t / 4 for t in range(-100, 101) if any(inside(p, x + fx * off + dx * t / 4, y + fy * off + dy * t / 4) for p in near)]
        runs = []
        for t in walk:
            if runs and t - runs[-1][1] <= 0.3:
                runs[-1][1] = t
            else:
                runs.append([t, t])
        print('   %+d yd from the gate plane, walkable along the gate line: %s' % (off, [tuple(r) for r in runs]))
