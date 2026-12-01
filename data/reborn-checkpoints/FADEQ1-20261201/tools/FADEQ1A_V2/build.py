# -*- coding: utf-8 -*-
"""FADEQ1A V1: Fading Island batch one - the Concord and Hardluck camps, their people, the first monsters and quests 1-12.
Server world database only; every model, item and object picture is stock.  python build.py -> q1/out + offline checks."""
import io, os, sys, re, math, glob, random, struct, shutil, pickle, sqlite3, hashlib, subprocess, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
W = r'D:\_zsdc\fading\q1'
OUT = J(W, 'out')
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
SRV = J(WS, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend')
CODE = J(WS, 'beascendcode', 'AzerothCore-wotlk-with-PlayerBots-NPCBots', 'data', 'sql', 'base', 'db_world')
TAG, MAP, ZONE, WMA = 'FADEQ1A', 907, 16202, 2065
OD = collections.OrderedDict
rng = random.Random(907)
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
# ---------------- SQL helpers of the earlier batches, base-data readers
Q2SRC = open(r'D:\_zsdc\forever\q2\build.py', encoding='utf-8').read()
exec(Q2SRC[Q2SRC.index('OD = collections.OrderedDict'):Q2SRC.index('# ====================================================================== creatures')])
exec(open(r'D:\_zsdc\fading\design\mobs.py', encoding='utf-8').read().split("WANT = [")[0].split("import sys, io, re, pickle")[1].replace(
    "sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", ''))
B = CODE
stock_creature = {int(r['entry']): r for r in rows('creature_template')}
items = {int(r['entry']): r for r in rows('item_template')}
stock_go = {int(r['entry']): r for r in rows('gameobject_template')}
vendor_rows = [r for r in rows('npc_vendor')]
shown_stock = collections.defaultdict(list)
for r in rows('creature_template_model'):
    shown_stock[int(r['CreatureID'])].append(int(r['CreatureDisplayID']))


def look(stock_entry, k=0):
    d = shown_stock[stock_entry]
    assert d, stock_entry
    return d[k % len(d)]


def dbc_ids(name):
    d = open(J(SRV, 'Data', 'dbc', name), 'rb').read()
    _, n, nf, rs, ss = struct.unpack_from('<4sIIII', d)
    return {struct.unpack_from('<I', d, 20 + i * rs)[0] for i in range(n)}


# ====================================================================== ground: navigation mesh and terrain height
nav = pickle.load(open(r'D:\_zsdc\fading\nav907.pkl', 'rb'))
polys = [p for p, c in nav]
comp = [c for p, c in nav]
MAIN, SEA = 374170, -8.55
grid = collections.defaultdict(list)
for i, p in enumerate(polys):
    if p and comp[i] == MAIN:
        cx, cy = sum(v[0] for v in p) / len(p), sum(v[1] for v in p) / len(p)
        grid[int(cx // 40), int(cy // 40)].append((i, cx, cy, sum(v[2] for v in p) / len(p)))
_maps = {}


def terrain(x, y):
    gx, gy = int(32 - x / 533.33333), int(32 - y / 533.33333)
    key = (gx, gy)
    if key not in _maps:
        p = J(SRV, 'Data', 'maps', '%03d%02d%02d.map' % (MAP, gx, gy))
        _maps[key] = open(p, 'rb').read() if os.path.exists(p) else None
    d = _maps[key]
    assert d and d[:4] == b'MAPS', ('no terrain file', key)
    off = struct.unpack_from('<I', d, 20)[0]
    assert d[off:off + 4] == b'MHGT'
    flags, lo, hi = struct.unpack_from('<Iff', d, off + 4)
    if flags & 1:
        return lo
    base_ = off + 16
    if flags & 2:
        get = lambda i, start: struct.unpack_from('<H', d, start + i * 2)[0] * (hi - lo) / 65535.0 + lo
        size = 2
    elif flags & 4:
        get = lambda i, start: d[start + i] * (hi - lo) / 255.0 + lo
        size = 1
    else:
        get = lambda i, start: struct.unpack_from('<f', d, start + i * 4)[0]
        size = 4
    v9, v8 = base_, base_ + 129 * 129 * size
    fx, fy = 128 * (32 - x / 533.33333), 128 * (32 - y / 533.33333)
    ix, iy = int(fx), int(fy)
    fx, fy = fx - ix, fy - iy
    ix, iy = ix & 127, iy & 127
    h = lambda a, b: get(a * 129 + b, v9)
    h5 = 2 * get(ix * 128 + iy, v8)
    if fx + fy < 1:
        if fx > fy:
            h1, h2 = h(ix, iy), h(ix + 1, iy)
            return (h2 - h1) * fx + (h5 - h1 - h2) * fy + h1
        h1, h3 = h(ix, iy), h(ix, iy + 1)
        return (h5 - h1 - h3) * fx + (h3 - h1) * fy + h1
    if fx > fy:
        h2, h4 = h(ix + 1, iy), h(ix + 1, iy + 1)
        return (h2 + h4 - h5) * fx + (h4 - h2) * fy + (h5 - h4)
    h3, h4 = h(ix, iy + 1), h(ix + 1, iy + 1)
    return (h4 - h3) * fx + (h3 + h4 - h5) * fy + (h5 - h4)


def around(cx, cy, rmin, rmax, zmin=-9.0, zmax=900.0):
    """walkable points (x, y, z, on_terrain) in a ring"""
    out = []
    for gx in range(int((cx - rmax) // 40), int((cx + rmax) // 40) + 1):
        for gy in range(int((cy - rmax) // 40), int((cy + rmax) // 40) + 1):
            for i, x, y, z in grid.get((gx, gy), []):
                r = math.hypot(x - cx, y - cy)
                if rmin <= r <= rmax and zmin <= z <= zmax:
                    t = terrain(x, y)
                    on = abs(t - z) < 0.9
                    out.append((x, y, t if on else z + 0.1, on))
    return sorted(out)


placed = []                                       # every spot already used, to keep things apart


def scatter(n, centre, rmin, rmax, spacing, zmin=-9.0, zmax=900.0, keep_off=(), terrain_only=True):
    cand = around(centre[0], centre[1], rmin, rmax, zmin, zmax)
    rng.shuffle(cand)
    got = []
    for x, y, z, on in cand:
        if terrain_only and not on:
            continue
        if any(math.hypot(x - a, y - b) < r for a, b, r in keep_off):
            continue
        if any(math.hypot(x - a, y - b) < spacing for a, b, _ in got) or any(math.hypot(x - a, y - b) < min(spacing, 2.5) for a, b in placed):
            continue
        got.append((x, y, z))
        if len(got) == n:
            break
    assert len(got) == n, ('only %d of %d places' % (len(got), n), centre, rmin, rmax, len(cand))
    placed.extend((x, y) for x, y, _ in got)
    return got


def camp(centre, z, wanted, rmin, rmax, spacing=3.5):
    """spots near a camp on the same deck or ground (measured on the collision model), each facing the middle"""
    mid = floor_near(centre[0], centre[1], z, 6.0)
    level = z if mid is None else mid
    cand = [(x, y, h) for x, y, h, on in around(centre[0], centre[1], rmin, rmax, z - 2.5, z + 2.5)]
    cand.sort(key=lambda p: math.hypot(p[0] - centre[0], p[1] - centre[1]))
    got = []
    for x, y, h in cand:
        if any(math.hypot(x - a, y - b) < spacing for a, b in placed):
            continue
        real = solid(x, y, h)
        if real is not None and abs(real - level) <= 1.6:
            got.append((x, y, real + 0.05, math.atan2(centre[1] - y, centre[0] - x) % (2 * math.pi)))
            placed.append((x, y))
            if len(got) == wanted:
                break
    assert len(got) == wanted, ('camp too small', centre, len(got), wanted, len(cand))
    return got


exec(open(J(W, 'floorlib.py'), encoding='utf-8').read())
CONCORD, HARDLUCK, DUSK, JAGGED = (933.37, -3416.0, 0.7), (1202.54, -3616.31, -6.34), (1466.14, -4064.35, 246.4), (430.0, -3394.0, 2.5)
placed.append(CONCORD[:2])                        # the arrival spot stays free
print('collision models near the camps:', load_floors([(CONCORD[0] + 10, CONCORD[1] - 15, 75), (HARDLUCK[0], HARDLUCK[1], 115), (DUSK[0], DUSK[1], 40)]))
# ====================================================================== people
MORA, TESS, SHELL, WARM, SQUEAK, KEG, WEAPON, ARMOR, RIKA = range(9270001, 9270010)
GUARD, CAST1, CAST2, CAST3, CAST4, CAST5 = range(9270010, 9270016)
MENTORS = [9180201, 9180202, 9180203, 9180204, 9180205, 9180206, 9180207, 9180208, 9180209, 9180211, 9180213, 9180214, 9180215]
#   entry: (english, chinese, subtitle, level, npcflag, display)
PEOPLE = OD([
    (MORA, ('Accord Keeper Mora', u'协定长莫拉', u'协和码头', 20, 3, look(2981))),
    (TESS, ('Ship Medic Tess', u'船医苔丝', u'', 10, 3, look(5759))),
    (SHELL, ('Trader Shell', u'杂货商贝壳', u'杂货与修理', 10, 3 | 128 | 4096, look(2663))),
    (WARM, ('Campfire Keeper Nuan', u'营火管事阿暖', u'', 10, 3, look(6090))),
    (SQUEAK, ('Harbormaster Squeak', u'港务官吱吱', u'霉运港', 15, 3, look(3453))),
    (KEG, ('Innkeeper Old Keg', u'旅店老板老桶', u'旅店', 30, 3 | 128 | 65536, look(6807))),
    (WEAPON, ('Gizmo Sharpwrench', u'武器商尖扳手', u'武器与修理', 10, 1 | 128 | 4096, look(2836))),
    (ARMOR, ('Patch Rivetson', u'护甲商铆钉', u'护甲与修理', 10, 1 | 128 | 4096, look(3498))),
    (RIKA, ('Scout Rika', u'斥候瑞卡', u'暮谷营地', 12, 3, look(17290))),
    (GUARD, ('Hardluck Bruiser', u'霉运港打手护卫', u'', 20, 0, look(4624))),
    (CAST1, ('Stranded Sailor', u'搁浅的水手', u'', 5, 0, look(152))),
    (CAST2, ('Stranded Scholar', u'搁浅的学者', u'', 5, 0, look(15278))),
    (CAST3, ('Stranded Hunter', u'搁浅的猎人', u'', 5, 0, look(26859))),
    (CAST4, ('Stranded Wanderer', u'搁浅的旅人', u'', 5, 0, look(10917))),
    (CAST5, ('Stranded Smith', u'搁浅的铁匠', u'', 5, 0, look(54)))])
VENDOR_OF = {SHELL: 152, WEAPON: 54, ARMOR: 1213, KEG: 295}
# ====================================================================== monsters
CRAB, BOAR, THUG, MURLOC, ORACLE, CHIEF = range(9270101, 9270107)
#   entry: (english, chinese, level lo, hi, faction, type, display, scale, lootid, gold lo, hi, health, detect)
MOBS = OD([
    (CRAB, ('Ebbtide Crab', u'退潮寄居蟹', 1, 2, 7, 1, look(3106), 0.7, 299, 0, 0, 1.0, 8.0)),
    (BOAR, ('Ration-thief Piglet', u'偷粮小野猪', 1, 2, 7, 1, look(1984), 0.9, 1984, 0, 0, 1.0, 8.0)),
    (THUG, ('Hardluck Deserter', u'叛逃打手', 2, 3, 14, 7, look(3381), 1.0, 38, 1, 5, 1.0, 10.0)),
    (MURLOC, ('Saltfin Scavenger', u'咸鳍拾荒鱼人', 2, 3, 18, 7, look(1543), 1.0, 257, 1, 5, 1.0, 10.0)),
    (ORACLE, ('Saltfin Oracle', u'咸鳍鱼人先知', 3, 3, 18, 7, look(1544), 1.0, 257, 2, 7, 0.9, 10.0)),
    (CHIEF, ('Chief Saltfin', u'咸鳍头目', 4, 4, 18, 7, look(1543, 0), 1.6, CHIEF, 25, 60, 1.6, 10.0))])
spawns = []                                       # (entry, x, y, z, o, wander, respawn)


def stand(entry, spot, respawn=120):
    spawns.append((entry, spot[0], spot[1], spot[2], spot[3], 0, respawn))


spots = camp(CONCORD, CONCORD[2], 11, 5.0, 40.0, 4.0)
for entry, spot in zip((MORA, TESS, SHELL, WARM, CAST1, CAST2, CAST3, CAST4, CAST5), spots):
    stand(entry, spot)
MENTOR_SPOT, FIRE_AT = spots[9], spots[10]
for m in MENTORS:
    stand(m, MENTOR_SPOT)
spots = camp(HARDLUCK, HARDLUCK[2], 8, 5.0, 60.0, 5.0)
for entry, spot in zip((SQUEAK, KEG, WEAPON, ARMOR, GUARD, GUARD, GUARD), spots):
    stand(entry, spot)
MAIL_AT = spots[7]
stand(RIKA, camp(DUSK, DUSK[2], 1, 3.0, 30.0)[0])
camps = [(CONCORD[0], CONCORD[1], 45.0), (HARDLUCK[0], HARDLUCK[1], 55.0)]
#   monsters: crabs on the shore beside the dock, boars on the way to town, deserters outside town, murlocs on the jagged coast
for entry, n, centre, r0, r1, sp, z0, z1 in (
        (CRAB, 14, CONCORD, 45, 230, 12, -9.0, -3.0), (BOAR, 12, ((CONCORD[0] + HARDLUCK[0]) / 2, (CONCORD[1] + HARDLUCK[1]) / 2), 0, 170, 14, -7.5, 60.0),
        (THUG, 12, (HARDLUCK[0] + 60, HARDLUCK[1] + 140), 0, 150, 18, -8.0, 80.0), (CHIEF, 1, (JAGGED[0] - 40, JAGGED[1]), 0, 90, 1, -8.0, 12.0), (MURLOC, 18, JAGGED, 0, 170, 16, -9.0, 8.0),
        (ORACLE, 6, JAGGED, 30, 200, 20, -9.0, 8.0)):
    keep = camps + [(x, y, 22.0) for e, x, y, *_ in spawns if e in (BOAR, CRAB) and entry in (THUG,)] + [(x, y, 28.0) for e, x, y, *_ in spawns if e == CHIEF] + [(x, y, 13.0) for e, x, y, *_ in spawns if e == MURLOC and entry == ORACLE]
    for x, y, z in scatter(n, centre, r0, r1, sp, z0, z1, keep):
        spawns.append((entry, x, y, z, rng.uniform(0, 6.28), 5 if entry != CHIEF else 3, 60 if entry != CHIEF else 120))
GRAVE = camp((CONCORD[0] + 18, CONCORD[1] - 30), CONCORD[2], 2, 0.0, 45.0, 4.0)
spawns.append((6491, GRAVE[1][0], GRAVE[1][1], GRAVE[1][2], GRAVE[1][3], 0, 120))
# ====================================================================== clickable things
CRATE, WOOD, CRYSTAL, BELL1, BELL2, BELL3 = range(9270201, 9270207)
#   entry: (english, chinese, display, size, quest)
OBJ = OD([(CRATE, ('Washed-up Crate', u'漂流箱', 31, 0.8, 927003)), (WOOD, ('Driftwood Pile', u'浮木堆', 1248, 0.5, 927004)),
          (CRYSTAL, ('Tidestone Shard', u'潮晶', 327, 1.0, 927009)), (BELL1, ('Dock Warning Bell', u'码头警钟', 4052, 1.0, 927010)),
          (BELL2, ('Market Warning Bell', u'集市警钟', 4052, 1.0, 927010)), (BELL3, ('Gate Warning Bell', u'路口警钟', 4052, 1.0, 927010))])
gos = []                                          # (entry, x, y, z, o, respawn)
for x, y, z in scatter(9, CONCORD, 25, 130, 12, -9.0, -2.0, [(CONCORD[0], CONCORD[1], 25.0)]):
    gos.append((CRATE, x, y, z, rng.uniform(0, 6.28), 60))
for x, y, z in scatter(8, CONCORD, 20, 140, 12, -8.8, 3.0, [(CONCORD[0], CONCORD[1], 20.0)]):
    gos.append((WOOD, x, y, z, rng.uniform(0, 6.28), 60))
for x, y, z in scatter(8, JAGGED, 20, 200, 18, -9.0, 15.0):
    gos.append((CRYSTAL, x, y, z, rng.uniform(0, 6.28), 60))
bells = []
for ang in (0.6, 2.7, 4.8):
    c = (HARDLUCK[0] + 45 * math.cos(ang), HARDLUCK[1] + 45 * math.sin(ang), HARDLUCK[2])
    bells.append(camp(c, HARDLUCK[2], 1, 0.0, 40.0)[0])
for (x, y, z, o), e in zip(bells, (BELL1, BELL2, BELL3)):
    gos.append((e, x, y, z, o, 30))
CAMPFIRE, MAILBOX = 1798, 142075
assert stock_go[CAMPFIRE]['type'] == '8' and stock_go[MAILBOX]['type'] == '19'
gos.append((CAMPFIRE, FIRE_AT[0], FIRE_AT[1], FIRE_AT[2], 0.0, 120))
gos.append((MAILBOX, MAIL_AT[0], MAIL_AT[1], MAIL_AT[2], MAIL_AT[3], 120))
assert {v[2] for v in OBJ.values()} <= dbc_ids('GameObjectDisplayInfo.dbc')
shows = dbc_ids('CreatureDisplayInfo.dbc')
assert {v[5] for v in PEOPLE.values()} | {v[6] for v in MOBS.values()} <= shows
# ====================================================================== quests
exec(open(J(W, 'quests.py'), encoding='utf-8').read())
# ====================================================================== SQL
own = list(PEOPLE) + list(MOBS)
entries = ', '.join(map(str, own))
qids = ', '.join(map(str, QUESTS))
goes = ', '.join(map(str, OBJ))
for t, ids in (('creature_template', own), ('quest_template', list(QUESTS)), ('gameobject_template', list(OBJ))):
    assert not set(ids) & stock_ids(t), (t, set(ids) & stock_ids(t))
sql.append('SET NAMES utf8mb4;\nSET @spawn_limit := 16777215;')
sql.append('DELETE FROM `creature_template` WHERE `entry` IN (%s);' % entries)
trows = []
for e, (en, zh, sub, lvl, npc, disp) in PEOPLE.items():
    trows.append(OD(entry=e, name='%s %s' % (en, zh), subname=sub, minlevel=lvl, maxlevel=lvl, exp=0, faction=35, npcflag=npc, speed_walk=1.0, speed_run=1.14286, detection_range=20.0, rank=0,
                    DamageModifier=1.0, BaseAttackTime=2000, RangeAttackTime=2000, unit_class=1, unit_flags=768, unit_flags2=2048, type=7, lootid=0, skinloot=0, mingold=0, maxgold=0,
                    AIName='', MovementType=0, HealthModifier=4.0 if e == GUARD else 2.0, ManaModifier=1.0, ArmorModifier=1.0, ExperienceModifier=0.0, RegenHealth=1, flags_extra=2))
for e, (en, zh, lo, hi, fac, typ, disp, scale, loot, g0, g1, hp, det) in MOBS.items():
    trows.append(OD(entry=e, name='%s %s' % (en, zh), subname='', minlevel=lo, maxlevel=hi, exp=0, faction=fac, npcflag=0, speed_walk=1.0, speed_run=1.14286, detection_range=det, rank=0,
                    DamageModifier=1.0, BaseAttackTime=2000, RangeAttackTime=2000, unit_class=1, unit_flags=0, unit_flags2=2048, type=typ, lootid=loot, skinloot=0,
                    mingold=g0, maxgold=g1, AIName='SmartAI' if e == ORACLE else '', MovementType=1, HealthModifier=hp, ManaModifier=1.0, ArmorModifier=1.0, ExperienceModifier=1.0,
                    RegenHealth=1, flags_extra=0x02000000 | 0x04000000))
insert('creature_template', trows)
sql.append("DELETE FROM `creature_template_locale` WHERE `entry` IN (%s) AND `locale` = 'zhCN';" % entries)
insert('creature_template_locale', [OD(entry=e, locale='zhCN', Name=v[1], Title=v[2]) for e, v in PEOPLE.items()] + [OD(entry=e, locale='zhCN', Name=v[1], Title='') for e, v in MOBS.items()])
sql.append('DELETE FROM `creature_template_model` WHERE `CreatureID` IN (%s);' % entries)
insert('creature_template_model', [OD(CreatureID=e, Idx=0, CreatureDisplayID=v[5], DisplayScale=1.0, Probability=1.0) for e, v in PEOPLE.items()] +
       [OD(CreatureID=e, Idx=0, CreatureDisplayID=v[6], DisplayScale=float(v[7]), Probability=1.0) for e, v in MOBS.items()])
#   vendors: the goods of stock starting-area merchants
sql.append('DELETE FROM `npc_vendor` WHERE `entry` IN (%s);' % ', '.join(map(str, VENDOR_OF)))
vrows = []
for mine, src in VENDOR_OF.items():
    goods = [r for r in vendor_rows if int(r['entry']) == src and int(r.get('ExtendedCost') or 0) == 0 and int(r['item']) in items]
    assert goods, src
    vrows += [OD(entry=mine, slot=int(r.get('slot') or 0), item=int(r['item']), maxcount=0, incrtime=0, ExtendedCost=0) for r in goods]
insert('npc_vendor', vrows)
#   the oracle throws lightning
sql.append('DELETE FROM `smart_scripts` WHERE `source_type` = 0 AND `entryorguid` = %d;' % ORACLE)
insert('smart_scripts', [OD(entryorguid=ORACLE, source_type=0, id=0, link=0, event_type=0, event_phase_mask=0, event_chance=100, event_flags=0, event_param1=1000, event_param2=2000,
                            event_param3=4000, event_param4=6000, action_type=11, action_param1=403, action_param2=64, target_type=2, comment='%s oracle - Lightning Bolt in combat' % TAG)])
#   the chief carries something to wear
CHIEF_LOOT = [(2568, 20), (5957, 20), (10421, 20), (2302, 20), (4496, 15)]
assert {i for i, _ in CHIEF_LOOT} <= set(items)
sql.append('DELETE FROM `creature_loot_template` WHERE `Entry` = %d;' % CHIEF)
insert('creature_loot_template', [OD(Entry=CHIEF, Item=i, Reference=0, Chance=c, QuestRequired=0, LootMode=1, GroupId=0, MinCount=1, MaxCount=1, Comment=TAG) for i, c in CHIEF_LOOT])
#   spawns
mine_ = "`Comment` LIKE '%s %%'" % TAG
sql.append('DELETE FROM `creature` WHERE %s;' % mine_)
sql.append('SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;')
sql.append("SELECT IF(@g + %d + 10000 < @spawn_limit, 'guid base OK', 'ABORT: no guid room') AS guid_check;" % len(spawns))
srows = ["(@g + %d, %d, %d, 1, 1, 0, %.3f, %.3f, %.3f, %.4f, %d, %d, %d, '%s %d')" % (n, e, MAP, x, y, z, o, resp, wd, 1 if wd else 0, TAG, e) for n, (e, x, y, z, o, wd, resp) in enumerate(spawns, 1)]
used_tables.add('creature')
sql.append('INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`) VALUES\n%s;' % ',\n'.join(srows))
sql.append('DELETE FROM `gameobject` WHERE %s;' % mine_)
sql.append('DELETE FROM `gameobject_template` WHERE `entry` IN (%s);' % goes)
used_tables.add('gameobject_template')
#   goober: Data1 quest, Data3 auto close, Data5 consumable (the core only removes it when auto close is above zero)
sql.append("INSERT INTO `gameobject_template` (`entry`, `type`, `displayId`, `name`, `IconName`, `castBarCaption`, `size`, `Data0`, `Data1`, `Data2`, `Data3`, `Data4`, `Data5`, `Data6`, `Data7`, `Data8`) VALUES\n%s;" % ',\n'.join(
    "(%d, 10, %d, %s, '', '', %s, 0, %d, 0, 1500, 0, %d, 0, 0, 0)" % (e, v[2], q('%s %s' % v[:2]), q(float(v[3])), v[4], 0 if e >= BELL1 else 1) for e, v in OBJ.items()))
sql.append("DELETE FROM `gameobject_template_locale` WHERE `entry` IN (%s) AND `locale` = 'zhCN';" % goes)
insert('gameobject_template_locale', [OD(entry=e, locale='zhCN', name=v[1], castBarCaption='') for e, v in OBJ.items()])
sql.append('SELECT COALESCE(MAX(`guid`), 0) INTO @o FROM `gameobject` WHERE `guid` < @spawn_limit;')
gorows = ["(@o + %d, %d, %d, 1, 1, %.3f, %.3f, %.3f, %.4f, 0.00000, 0.00000, %.5f, %.5f, %d, 255, 1, '%s %d')" % (n, e, MAP, x, y, z, o, math.sin(o / 2), math.cos(o / 2), resp, TAG, e)
          for n, (e, x, y, z, o, resp) in enumerate(gos, 1)]
used_tables.add('gameobject')
sql.append('INSERT INTO `gameobject` (`guid`, `id`, `map`, `spawnMask`, `phaseMask`, `position_x`, `position_y`, `position_z`, `orientation`, `rotation0`, `rotation1`, `rotation2`, `rotation3`, `spawntimesecs`, `animprogress`, `state`, `Comment`) VALUES\n%s;' % ',\n'.join(gorows))
#   a graveyard beside the dock
sql.append('DELETE FROM `game_graveyard` WHERE `ID` = 190706;')
sql.append("INSERT INTO `game_graveyard` (`ID`, `Map`, `x`, `y`, `z`, `Comment`) VALUES (190706, %d, %.2f, %.2f, %.2f, '消逝群岛 协和码头');" % (MAP, GRAVE[0][0], GRAVE[0][1], GRAVE[0][2]))
used_tables.add('game_graveyard')
sql.append('DELETE FROM `graveyard_zone` WHERE `ID` = 190706;')
sql.append("INSERT INTO `graveyard_zone` (`ID`, `GhostZone`, `Faction`, `Comment`) VALUES (190706, %d, 0, '%s Concord');" % (ZONE, TAG))
used_tables.add('graveyard_zone')
qrows = write_quests()
# ====================================================================== checks, undo, offline run
checks = [('creature_template', '`entry` IN (%s)' % entries, len(own)), ('creature', mine_, len(srows)), ('creature_template_model', '`CreatureID` IN (%s)' % entries, len(own)),
          ('npc_vendor', '`entry` IN (%s)' % ', '.join(map(str, VENDOR_OF)), len(vrows)), ('gameobject_template', '`entry` IN (%s)' % goes, len(OBJ)), ('gameobject', mine_, len(gorows)),
          ('quest_template', '`ID` IN (%s)' % qids, len(QUESTS)), ('creature_queststarter', '`quest` IN (%s)' % qids, len(QUESTS)),
          ('creature_questender', '`quest` IN (%s)' % qids, len(QUESTS)), ('game_graveyard', '`ID` = 190706', 1)]
readback = 'SELECT ' + ',\n       '.join('(SELECT COUNT(*) FROM `%s` WHERE %s) AS %s_must_be_%d' % (t, w, t, n) for t, w, n in checks) + ';'
sql.append(readback)
want = [c[2] for c in checks]
install = u'-- %s V2 (Claude) - 消逝群岛第一批：协和码头与霉运港营地、怪物、任务 1-12。前提：FADE1A V1、TRAINER1A V3 已装。先跑 01 检查，停 worldserver 后执行本文件(acore_world)。可重复执行。\n' % TAG + '\n'.join(sql) + '\n'
mentors_ = ', '.join(map(str, MENTORS))
check = u'''-- %s V2 安装前检查(只读，acore_world)。结果应为 0、0、0、0、13、6。
SET NAMES utf8mb4;
SELECT (SELECT COUNT(*) FROM `creature_template` WHERE `entry` IN (%s) AND `name` NOT IN (%s)) AS foreign_creatures_must_be_0,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` IN (%s) AND `LogTitle` NOT IN (%s)) AS foreign_quests_must_be_0,
       (SELECT COUNT(*) FROM `gameobject_template` WHERE `entry` IN (%s) AND `name` NOT IN (%s)) AS foreign_objects_must_be_0,
       (SELECT COUNT(*) FROM `game_graveyard` WHERE `ID` = 190706 AND `Map` <> 907) AS foreign_graveyard_must_be_0,
       (SELECT COUNT(*) FROM `creature_template` WHERE `entry` IN (%s)) AS mentors_must_be_13,
       (SELECT COUNT(*) FROM `game_graveyard` WHERE `ID` BETWEEN 190700 AND 190705 AND `Map` = 907) AS island_graveyards_must_be_6;
''' % (TAG, entries, ', '.join(q(r['name']) for r in trows), qids, ', '.join(q(r['LogTitle']) for r in qrows), goes, ', '.join(q('%s %s' % v[:2]) for v in OBJ.values()), mentors_)
undo_lines = ['DELETE FROM `creature` WHERE %s;' % mine_, 'DELETE FROM `gameobject` WHERE %s;' % mine_, 'DELETE FROM `gameobject_template` WHERE `entry` IN (%s);' % goes,
              "DELETE FROM `gameobject_template_locale` WHERE `entry` IN (%s) AND `locale` = 'zhCN';" % goes, 'DELETE FROM `creature_template` WHERE `entry` IN (%s);' % entries,
              "DELETE FROM `creature_template_locale` WHERE `entry` IN (%s) AND `locale` = 'zhCN';" % entries, 'DELETE FROM `creature_template_model` WHERE `CreatureID` IN (%s);' % entries,
              'DELETE FROM `npc_vendor` WHERE `entry` IN (%s);' % ', '.join(map(str, VENDOR_OF)), 'DELETE FROM `smart_scripts` WHERE `source_type` = 0 AND `entryorguid` = %d;' % ORACLE,
              'DELETE FROM `creature_loot_template` WHERE `Entry` = %d;' % CHIEF, 'DELETE FROM `game_graveyard` WHERE `ID` = 190706;', 'DELETE FROM `graveyard_zone` WHERE `ID` = 190706;']
undo_lines += ['DELETE FROM `%s` WHERE `ID` IN (%s);' % (t, qids) for t in ('quest_template', 'quest_template_addon', 'quest_offer_reward', 'quest_request_items')]
undo_lines += ["DELETE FROM `%s` WHERE `ID` IN (%s) AND `locale` = 'zhCN';" % (t, qids) for t in ('quest_template_locale', 'quest_offer_reward_locale', 'quest_request_items_locale')]
undo_lines += ['DELETE FROM `%s` WHERE `quest` IN (%s);' % (t, qids) for t in ('creature_queststarter', 'creature_questender')]
undo_lines += ['DELETE FROM `%s` WHERE `QuestID` IN (%s);' % (t, qids) for t in ('quest_poi', 'quest_poi_points')]
undo = u'-- 撤销 %s (停服执行，acore_world)。\nSET NAMES utf8mb4;\n' % TAG + '\n'.join(undo_lines) + '\n'
for n, text in (('01_check_fadeq1a.sql', check), ('02_world_fadeq1a_v2.sql', install), ('undo_fadeq1a.sql', undo)):
    p = J(OUT, 'sql', n)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'wb').write(text.encode('utf-8'))
exec(open(J(W, 'offline.py'), encoding='utf-8').read())
pickle.dump(dict(spawns=spawns, gos=gos, want=want, checks=checks, people=PEOPLE, mobs=MOBS, quests=qrows, plan=PLAN, grave=GRAVE[0], vendors=len(vrows)), open(J(W, 'built.pkl'), 'wb'))
print('people', len(PEOPLE), 'monsters', len(MOBS), 'spawns', len(spawns), 'objects', len(gos), 'vendor rows', len(vrows), 'readback', want)
