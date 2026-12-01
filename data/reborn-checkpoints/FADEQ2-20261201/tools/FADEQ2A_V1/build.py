# -*- coding: utf-8 -*-
"""FADEQ2A V1: Fading Island batch two - the forward camp, Fastfuse Company, Duskglen, quests 13-23 and one escort.
Server world database and one Lua script; every model, item and object picture is stock."""
exec(open(r'D:\_zsdc\fading\q2\ground.py', encoding='utf-8').read())
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
W = r'D:\_zsdc\fading\q2'
OUT = J(W, 'out')
CODE = J(WS, 'beascendcode', 'AzerothCore-wotlk-with-PlayerBots-NPCBots', 'data', 'sql', 'base', 'db_world')
TAG = 'FADEQ2A'
OD = collections.OrderedDict
rng = random.Random(9072)
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
Q2SRC = open(r'D:\_zsdc\forever\q2\build.py', encoding='utf-8').read()
exec(Q2SRC[Q2SRC.index('OD = collections.OrderedDict'):Q2SRC.index('# ====================================================================== creatures')])
exec(open(r'D:\_zsdc\fading\design\mobs.py', encoding='utf-8').read().split("WANT = [")[0].split("import sys, io, re, pickle")[1].replace(
    "sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", ''))
B = CODE
items = {int(r['entry']): r for r in rows('item_template')}
vendor_rows = list(rows('npc_vendor'))
B1 = pickle.load(open(r'D:\_zsdc\fading\q1\built.pkl', 'rb'))
RIKA = 9270009
rika = next(s for s in B1['spawns'] if s[0] == RIKA)


def dbc_ids(name):
    d = open(J(SRV, 'Data', 'dbc', name), 'rb').read()
    _, n, nf, rs, ss = struct.unpack_from('<4sIIII', d)
    return {struct.unpack_from('<I', d, 20 + i * rs)[0] for i in range(n)}


CAMP = (1465.0, -3403.0, 233.2)
DUSK = AREAS['dusk']
COMPANY = AREAS['company']
print('collision models:', load_floors([(AREAS['outskirts'][0], AREAS['outskirts'][1], 190), (COMPANY[0], COMPANY[1], 190), (DUSK[0], DUSK[1], 150)]))
from_dusk, _ = dijkstra(poly_at(*DUSK))
placed = [(rika[1], rika[2])]


def take(n, centre, rmin, rmax, spacing, keep_off=(), zmin=-9.0, zmax=900.0, ground=False, seed=1):
    got = []
    for x, y, h, i in spots(centre[0], centre[1], rmin, rmax, zmin, zmax, seed):
        if i not in from_dusk or (ground and abs(terrain(x, y) - h) > 0.4):
            continue
        if any(math.hypot(x - a, y - b) < r for a, b, r in keep_off):
            continue
        if any(math.hypot(x - a, y - b) < spacing for a, b, _ in got) or any(math.hypot(x - a, y - b) < min(spacing, 3.0) for a, b in placed):
            continue
        got.append((x, y, h + 0.05))
        if len(got) == n:
            break
    assert len(got) == n, ('only %d of %d' % (len(got), n), centre, rmin, rmax)
    placed.extend((x, y) for x, y, _ in got)
    return got


def camp_spots(centre, n, rmin, rmax, spacing):
    got = take(n, centre, rmin, rmax, spacing, zmin=centre[2] - 1.6, zmax=centre[2] + 1.6, ground=True, seed=4)
    return [(x, y, z, math.atan2(centre[1] - y, centre[0] - x) % (2 * math.pi)) for x, y, z in got]


# ====================================================================== the escort walk: from inside the works back toward the forward camp
best, prev = dijkstra(poly_at(*CAMP), poly_at(*COMPANY), ok=lambda i: floor_near(cen[i][0], cen[i][1], cen[i][2], 2.0) is not None)
goal = poly_at(*COMPANY)
assert goal in best, 'no solid walk to the works'
line = [goal]
while line[-1] in prev:
    line.append(prev[line[-1]])
line = [cen[i] for i in line[::-1]]                    # camp -> works
along = [0.0]
for a, b in zip(line, line[1:]):
    along.append(along[-1] + math.dist(a[:2], b[:2]))
print('walk camp -> works %.0f yd' % along[-1])


def at(d):
    k = max(i for i, v in enumerate(along) if v <= d)
    if k == len(line) - 1:
        return line[k]
    t = (d - along[k]) / max(1e-6, along[k + 1] - along[k])
    return tuple(line[k][j] + (line[k + 1][j] - line[k][j]) * t for j in range(3))


def walk_ok(points):
    """every yard between the waypoints has floor close to the straight line"""
    worst = 0.0
    for a, b in zip(points, points[1:]):
        n = max(1, int(math.dist(a[:2], b[:2])))
        for k in range(n + 1):
            t = k / n
            x, y, z = (a[j] + (b[j] - a[j]) * t for j in range(3))
            f = floor_near(x, y, z, 1.4)
            if f is None:
                return None
            worst = max(worst, abs(f - z))
    return worst


route = None
for start_d in range(int(along[-1] * 0.85), int(along[-1] * 0.45), -3):
    p0 = at(start_d)
    h0 = real(*p0)
    if h0 is None or abs(terrain(p0[0], p0[1]) - h0) > 0.4:
        continue
    for step in (7, 5, 4):
        pts = []
        d = float(start_d)
        while d > start_d - 95:
            p = at(d)
            f = floor_near(p[0], p[1], p[2], 2.0)
            if f is None:
                break
            pts.append((p[0], p[1], f + 0.1))
            d -= step
        else:
            w = walk_ok(pts)
            if w is not None and w < 0.9:
                route = (start_d, step, pts, w)
        if route:
            break
    if route:
        break
assert route, 'no clean escort walk'
start_d, step, WALK, worst = route
print('escort: from %.0f yd out, %d waypoints every %d yd, length %.0f, worst height gap %.2f, ends %.0f yd from the camp' % (
    start_d, len(WALK), step, (len(WALK) - 1) * step, worst, math.dist(WALK[-1][:2], CAMP[:2])))
placed.extend((p[0], p[1]) for p in WALK[:1])
AMBUSH = {}
for frac in (0.33, 0.66):
    k = int(len(WALK) * frac)
    cx, cy, cz = WALK[k]
    side = next((x, y, h) for r in (7.0, 6.0, 8.0, 5.0, 9.0) for ang in range(0, 360, 30)
                for x, y in [(cx + r * math.cos(math.radians(ang)), cy + r * math.sin(math.radians(ang)))]
                for h in [floor_near(x, y, cz, 1.2)] if h is not None and walk_ok([(x, y, h), (cx, cy, cz)]) is not None and walk_ok([(x, y, h), (cx, cy, cz)]) < 0.9)
    AMBUSH[k + 1] = (side[0], side[1], side[2] + 0.2)
START = WALK[0]
# ====================================================================== people
TAM, SUPPLY, WORKER, AMU, GROCER = 9270020, 9270021, 9270022, 9270023, 9270024
PEOPLE = OD([
    (TAM, ('Scout Oldpot', u'斥候老锅', u'前哨营地', 12, 3, 10981)),
    (SUPPLY, ('Quartermaster Bolt', u'军需官螺栓', u'补给与修理', 12, 1 | 128 | 4096, 7109)),
    (WORKER, ('Imprisoned Worker', u'被关的工人', u'', 6, 3, 7132)),
    (AMU, ('Hunter Amu', u'猎户阿木', u'', 12, 3, 3265)),
    (GROCER, ('Camp Cook Tola', u'营地厨子', u'食物与饮水', 10, 1 | 128, 3686))])
VENDOR_OF = {SUPPLY: (152, 54, 1213), GROCER: (295,)}
THUG, OVERSEER, SHREDDER, BOSS, CUB, TREANT, OWLKIN, CREDIT = 9270111, 9270112, 9270113, 9270114, 9270115, 9270116, 9270117, 9270121
#   entry: (en, zh, lo, hi, faction, type, display, scale, lootid, gold lo, hi, health, detect)
MOBS = OD([
    (THUG, ('Fastfuse Thug', u'速燃打手', 5, 6, 14, 7, 355, 1.0, 2976, 3, 12, 1.0, 10.0)),
    (OVERSEER, ('Fastfuse Overseer', u'速燃监工', 6, 6, 14, 7, 3908, 1.0, 2977, 4, 15, 1.0, 10.0)),
    (SHREDDER, ('Runaway Shredder', u'失控伐木机', 6, 6, 14, 9, 1269, 0.8, 2977, 0, 0, 1.4, 10.0)),
    (BOSS, ('Foreman Powderkeg', u'总监工火药桶', 7, 7, 14, 7, 7134, 1.4, BOSS, 60, 150, 1.6, 10.0)),
    (CUB, ('Duskglen Cub', u'暮谷幼豹', 5, 6, 7, 1, 11454, 1.0, 113, 0, 0, 1.0, 8.0)),
    (TREANT, ('Restless Timberling', u'躁动树人', 6, 6, 7, 4, 3033, 1.0, 2022, 0, 0, 1.0, 8.0)),
    (OWLKIN, ('Twisted Owlkin', u'变异枭兽', 6, 7, 14, 7, 12238, 1.0, 16537, 0, 0, 1.0, 10.0))])
spawns = []                                       # (entry, x, y, z, o, wander, respawn)
spots_ = camp_spots(CAMP, 5, 2.0, 25.0, 4.5)
for entry, s in zip((TAM, SUPPLY, 6491), spots_[:3]):
    spawns.append((entry,) + s + (0, 120))
GRAVE, MAIL_AT, FIRE_AT = spots_[3], None, spots_[4]
dusk_spots = camp_spots((rika[1], rika[2], rika[3]), 3, 4.0, 25.0, 5.0)
for entry, s in zip((AMU, GROCER), dusk_spots[:2]):
    spawns.append((entry,) + s + (0, 120))
spawns.append((WORKER, START[0], START[1], START[2], math.atan2(WALK[1][1] - START[1], WALK[1][0] - START[0]) % (2 * math.pi), 0, 60))
camps = [(CAMP[0], CAMP[1], 45.0), (rika[1], rika[2], 45.0), (START[0], START[1], 20.0)] + [(a, b, 14.0) for a, b, _ in WALK[::3]]
works = at(along[-1] * 0.8)
mid = at(along[-1] * 0.55)
for entry, n, centre, r0, r1, sp, ground, seed in (
        (BOSS, 1, COMPANY, 10, 80, 1, False, 11), (SHREDDER, 3, works, 20, 110, 35, True, 12), (THUG, 18, mid, 0, 110, 17, False, 13), (OVERSEER, 12, COMPANY, 15, 120, 17, False, 14),
        (CUB, 14, DUSK, 45, 150, 16, True, 15), (TREANT, 12, DUSK, 60, 180, 18, True, 16), (OWLKIN, 8, DUSK, 90, 190, 24, True, 17)):
    keep = camps + [(x, y, 24.0) for e, x, y, *_ in spawns if e == BOSS] + [(x, y, 14.0) for e, x, y, *_ in spawns if e in MOBS and entry in (OVERSEER, TREANT, OWLKIN)]
    zr = (COMPANY[2] - 14, COMPANY[2] + 14) if entry == BOSS else (-9.0, 900.0)
    for x, y, z in take(n, centre, r0, r1, sp, keep, zr[0], zr[1], ground, seed):
        spawns.append((entry, x, y, z, rng.uniform(0, 6.28), 0 if entry == BOSS else 5, 120 if entry in (BOSS, SHREDDER) else 60))
boss = next(s for s in spawns if s[0] == BOSS)
# ====================================================================== clickable things and scenery
FUSE, LEDGER, CAGE = 9270210, 9270211, 9270212
OBJ = OD([(FUSE, ('Blasting Charge', u'爆破引信', 112, 1.0, 927014)), (LEDGER, ('Blasting Ledger', u'爆破账本', 107, 1.2, 927018))])
gos = []
for x, y, z in take(9, mid, 10, 130, 16, camps, seed=21):
    gos.append((FUSE, x, y, z, rng.uniform(0, 6.28), 60))
for x, y, z in take(1, (boss[1], boss[2]), 3, 14, 1, zmin=boss[3] - 3, zmax=boss[3] + 3, seed=22):
    gos.append((LEDGER, x, y, z, rng.uniform(0, 6.28), 20))
cage_at = next((x, y, h) for r in (2.2, 2.8, 3.4) for ang in range(0, 360, 20) for x, y in [(START[0] + r * math.cos(math.radians(ang)), START[1] + r * math.sin(math.radians(ang)))]
               for h in [floor_near(x, y, START[2], 0.5)] if h is not None and math.hypot(x - WALK[1][0], y - WALK[1][1]) > math.hypot(START[0] - WALK[1][0], START[1] - WALK[1][1]))
gos.append((CAGE, cage_at[0], cage_at[1], cage_at[2], 0.0, 120))
CAMPFIRE = 1798
gos.append((CAMPFIRE, FIRE_AT[0], FIRE_AT[1], FIRE_AT[2], 0.0, 120))
assert {v[2] for v in OBJ.values()} | {1787} <= dbc_ids('GameObjectDisplayInfo.dbc')
shows = dbc_ids('CreatureDisplayInfo.dbc')
assert {v[5] for v in PEOPLE.values()} | {v[6] for v in MOBS.values()} <= shows
exec(open(J(W, 'quests.py'), encoding='utf-8').read())
exec(open(J(W, 'sql.py'), encoding='utf-8').read())
