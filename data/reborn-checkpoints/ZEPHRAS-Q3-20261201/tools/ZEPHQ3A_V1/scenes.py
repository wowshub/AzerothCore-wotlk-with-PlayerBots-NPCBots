# -*- coding: utf-8 -*-
"""Positions for the server script (executed inside build.py): the escort path and the ambush, then the Lua file."""
first = {}
for s in spawns + B2['spawns']:
    first.setdefault(s['entry'], s)
fil = first[FILLION]


def walk_line(x, y, z, ang, dist, step=4.0):
    """points along a straight walkable line, or None"""
    pts = []
    for k in range(1, int(dist / step) + 1):
        px, py = x + math.cos(ang) * step * k, y + math.sin(ang) * step * k
        h = floor(px, py, z, 2.5)
        if h is None:
            return None
        z = h
        pts.append((px, py, z + 0.1))
    return pts


path = None
#   a safe spot to the south (toward Valanaar), up to three straight legs
start = (fil['x'], fil['y'], fil['z'])
best = None
for a1 in range(0, 360, 10):
    leg1 = walk_line(start[0], start[1], start[2], math.radians(a1), 28)
    if not leg1:
        continue
    for a2 in range(0, 360, 15):
        leg2 = walk_line(*leg1[-1], math.radians(a2), 28)
        if not leg2:
            continue
        end = leg2[-1]
        away = math.hypot(end[0] - 2520, end[1] - 1340)          # away from the matriarch's den
        south = start[0] - end[0]
        score = away + south * 0.8
        if best is None or score > best[0]:
            best = (score, [leg1[len(leg1) // 2], leg1[-1], leg2[len(leg2) // 2], end])
assert best, 'no walkable way out for the scholar'
path = best[1]
print('escort from', [round(v) for v in start], 'to', [round(v) for v in path[-1]])
amb = path[1]
house = first[TURNCOAT]
POINTS = dict(path=path, ambush=amb, house=(house['x'], house['y'], house['z']))
lua = open(J(W, 'ZephrasBatch3.lua'), encoding='utf-8').read()
fmt = lambda p: '%.2f, %.2f, %.2f' % (p[0], p[1], p[2])
for tag, val in (('--PATH--', ', '.join('{ %s }' % fmt(p) for p in path)), ('--HOUSE--', fmt(POINTS['house'])), ('--SPIRE--', '%.2f, %.2f, %.2f, %.2f' % SPIRE_ARRIVE),
                 ('--CAPTAIN--', '%.2f, %.2f, %.2f, %.2f' % (CAPTAIN_AT[0] - 3, CAPTAIN_AT[1] - 2, CAPTAIN_AT[2], CAPTAIN_AT[3])), ('--STORMWIND--', '%.2f, %.2f, %.2f, %.2f' % SW_ARRIVE)):
    assert lua.count(tag) == 1, tag
    lua = lua.replace(tag, val)
write(J(OUT, 'lua', 'ZephrasBatch3.lua'), lua.encode('utf-8'))
