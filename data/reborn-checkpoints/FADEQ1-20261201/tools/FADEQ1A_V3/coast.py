# -*- coding: utf-8 -*-
"""Check the user's spot for the chief, and every monster and click object of batch one against collision models."""
import io, os, sys, math, struct, glob, pickle, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
J = os.path.join
SRV = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend'
W = r'D:\_zsdc\fading\q1'
MAP = 907
_maps = {}
src = open(J(W, 'build.py'), encoding='utf-8').read()
exec(src[src.index('def terrain(x, y):'):src.index('def around(')])
exec(open(J(W, 'floorlib.py'), encoding='utf-8').read())
D = pickle.load(open(J(W, 'built.pkl'), 'rb'))
mobs = [s for s in D['spawns'] if 9270101 <= s[0] <= 9270106]
pts = [('mob', s[0], s[1], s[2], s[3]) for s in mobs] + [('obj', g[0], g[1], g[2], g[3]) for g in D['gos'] if g[0] in (9270201, 9270202, 9270203)]
SPOT = (286.11, -3184.94, -6.41)
load_floors([(SPOT[0], SPOT[1], 40)] + [(p[2], p[3], 4) for p in pts])
print('user spot: terrain %.2f floors %s' % (terrain(*SPOT[:2]), [round(f, 2) for f in floors_at(*SPOT[:2]) if abs(f - SPOT[2]) < 12]))
for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2), (4, 0), (-4, 0), (0, 4), (0, -4)):
    print('   around %+d %+d floor %s' % (dx, dy, [round(f, 2) for f in floors_at(SPOT[0] + dx, SPOT[1] + dy) if abs(f - SPOT[2]) < 8]))
hidden = []
for kind, e, x, y, z in pts:
    above = [round(f - z, 1) for f in floors_at(x, y) if z + 0.35 < f < z + 12]
    if above:
        hidden.append((kind, e, round(x), round(y), round(z, 1), above[:4]))
print('placements with a model surface above them:', len(hidden), 'of', len(pts))
for h in hidden:
    print('  ', h)
old = next(s for s in mobs if s[0] == 9270106)
print('old chief', [round(v, 1) for v in old[1:4]], 'floors', [round(f, 2) for f in floors_at(old[1], old[2]) if abs(f - old[3]) < 20], 'sea -8.55')
print('distance old -> new %.0f yd' % math.dist(old[1:3], SPOT[:2]))
near = sorted((math.dist(s[1:3], SPOT[:2]), s[0]) for s in mobs if s[0] != 9270106)[:4]
print('nearest other monsters to the new spot', [(round(d), e) for d, e in near])
cx = sum(s[1] for s in mobs if s[0] == 9270104) / 18
cy = sum(s[2] for s in mobs if s[0] == 9270104) / 18
print('new spot from the murloc camp: north %+.0f west %+.0f' % (SPOT[0] - cx, SPOT[1] - cy))
print('new spot from Hardluck: north %+.0f west %+.0f' % (SPOT[0] - 1202.54, SPOT[1] + 3616.31))
