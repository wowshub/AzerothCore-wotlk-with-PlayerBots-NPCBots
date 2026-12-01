# -*- coding: utf-8 -*-
"""Choose the V3 escort path on real terrain heights and write the V3 script from V2."""
import sys, io, os, struct, pickle, math
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
exec(open(r'D:\_zsdc\forever\q3\v2\ground.py', encoding='utf-8').read().split("nav = pickle.load")[0].split("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')")[1])
START = (2383.0, 1334.0)
PATH = [(2372.0, 1329.0), (2360.0, 1325.5), (2349.0, 1323.5), (2338.0, 1322.0)]
prev, worst, gap = START, 0.0, 0.0
for p in PATH:
    n = int(math.dist(prev, p)) or 1
    last = terrain(*prev)
    for k in range(1, n + 1):
        t = k / n
        x, y = prev[0] + (p[0] - prev[0]) * t, prev[1] + (p[1] - prev[1]) * t
        h = terrain(x, y)
        worst = max(worst, abs(h - last) / (math.dist(prev, p) / n))
        last = h
    a, b = terrain(*prev), terrain(*p)
    for k in range(1, n):
        t = k / n
        x, y = prev[0] + (p[0] - prev[0]) * t, prev[1] + (p[1] - prev[1]) * t
        gap = max(gap, abs(terrain(x, y) - (a + (b - a) * t)))
    prev = p
pts = [(x, y, terrain(x, y) + 0.15) for x, y in PATH]
amb = {2: (PATH[1][0] + 4, PATH[1][1] - 4), 3: (PATH[2][0] - 4, PATH[2][1] - 4)}
amb = {k: (x, y, terrain(x, y) + 0.3) for k, (x, y) in amb.items()}
print('path', [tuple(round(v, 2) for v in p) for p in pts])
print('steepest metre %.2f, largest distance between straight leg and ground %.2f' % (worst, gap))
print('ambush', {k: tuple(round(v, 2) for v in p) for k, p in amb.items()})
assert worst < 0.5 and gap < 0.8
src = io.open(r'D:\_zsdc\forever\q3\v2\ZephrasBatch3.lua', encoding='utf-8', newline='').read()


def sub(old, new):
    global src
    assert src.count(old) == 1, old
    src = src.replace(old, new)


sub('-- V2: the people you walk with fight beside you; ambushes come one at a time and weaker.',
    '-- V2: the people you walk with fight beside you; ambushes come one at a time and weaker.\n-- V3: the walk follows the real ground (the old end point lay inside the hill).')
a = src.index('local PATH = {')
b = src.index('\n', a)
src = src[:a] + 'local PATH = { %s }' % ', '.join('{ %.2f, %.2f, %.2f }' % p for p in pts) + src[b:]
sub('local AMBUSH = { [2] = { 6, 4 }, [3] = { -5, 6 } }', 'local AMBUSH = { [2] = { %.2f, %.2f, %.2f }, [3] = { %.2f, %.2f, %.2f } }' % (amb[2] + amb[3]))
sub('npc:SpawnCreature(SHRIEKLING, aim[1] + off[1], aim[2] + off[2], aim[3] + 2, 0, TIMED, 120000)', 'npc:SpawnCreature(SHRIEKLING, off[1], off[2], off[3], 0, TIMED, 120000)')
os.makedirs(r'D:\_zsdc\forever\q3\v3', exist_ok=True)
io.open(r'D:\_zsdc\forever\q3\v3\ZephrasBatch3.lua', 'w', encoding='utf-8', newline='').write(src)
print('written')
