# -*- coding: utf-8 -*-
"""GIL4A world data: fifteen quests from the arsenal to Duskhaven. Offline checked in sqlite on top of batches 1, 2 and 3A."""
import io, os, sys, re, math, glob, pickle, sqlite3, struct, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
J = os.path.join
W = r'D:\_zsdc\gil\b4'
B1, B2, B3 = r'D:\_zsdc\gil\b1', r'D:\_zsdc\gil\b2', r'D:\_zsdc\gil\b3'
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
CODE = J(WS, 'beascendcode', 'AzerothCore-wotlk-with-PlayerBots-NPCBots')
SRV = J(WS, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend', 'Data', 'dbc')
D = pickle.load(open(J(W, 'data.pkl'), 'rb'))
made = {}
for p in (B1, B2, B3, W):
    made.update(pickle.load(open(J(p, 'looks_built.pkl'), 'rb'))['made'])
COLS = pickle.load(open(J(B1, 'cols.pkl'), 'rb'))
base_text = {}


def base(t):
    if t not in base_text:
        base_text[t] = open(J(CODE, 'data', 'sql', 'base', 'db_world', t + '.sql'), encoding='utf-8', errors='replace').read()
    return base_text[t]


def base_cols(t):
    s = base(t)
    return re.findall(r'^\s+`(\w+)`\s', s[s.index('CREATE TABLE'):s.index(') ENGINE')], re.M)


def stock_ids(t):
    s = base(t)
    return {int(m) for m in re.findall(r'^\s*\((\d+),', s[s.index('INSERT INTO `%s`' % t):], re.M)}


for t in ('smart_scripts', 'conditions', 'gameobject_questender', 'quest_template', 'quest_template_locale', 'quest_template_addon'):
    COLS[t] = base_cols(t)
U, T = D['world'], D['quests']
MAP = 12654
unq = lambda s: '' if s in (None, 'NULL') else s.strip()[1:-1].replace("\\'", "'").replace('\\"', '"').replace('\\\\', '\\') if s.strip().startswith("'") else s.strip()
loc = lambda r: unq(r.get('locale') or r.get('Locale'))
cn = {r['entry']: unq(r['Name']) for r in U['creature_template_locale'] if loc(r) == 'zhCN'}
ce = {r['entry']: r for r in U['creature_template']}
OD = collections.OrderedDict


def q(v):
    if v is None:
        return 'NULL'
    if isinstance(v, str):
        return "'" + v.replace('\\', '\\\\').replace("'", "''") + "'"
    if isinstance(v, float):
        return ('%.5f' % v).rstrip('0').rstrip('.') or '0'
    return str(v)


sql = []


def insert(table, rows):
    cols = list(rows[0])
    unknown = [c for c in cols if c not in COLS[table]]
    assert not unknown, (table, unknown)
    assert all(list(r) == cols for r in rows), table
    sql.append('INSERT INTO `%s` (%s) VALUES\n%s;' % (table, ', '.join('`%s`' % c for c in cols), ',\n'.join('(%s)' % ', '.join(q(r[c]) for c in cols) for r in rows)))


L = lambda d: made[d]['id']
FRIEND, MONSTER = 11, 14
#        entry: (faction, level, npcflag, damage, health, displays)
PEOPLE = OD([
    (35369, (FRIEND, 10, 2, [L('36784')])), (35378, (FRIEND, 10, 2, [4618])), (35753, (FRIEND, 5, 1, [L('29906')])), (35911, (FRIEND, 10, 2, [L('29613')])),
    (35552, (FRIEND, 10, 2, [L('29694')])), (35618, (FRIEND, 10, 2, [L('31161')])), (35566, (FRIEND, 10, 2, [L('29694')])), (36332, (FRIEND, 10, 2, [L('29613')])),
    (36170, (FRIEND, 10, 2, [L('29675')])), (36132, (FRIEND, 10, 2, [L('29301')])), (34571, (FRIEND, 10, 2, [L('29290')])), (36205, (35, 5, 2, [L('29466')])),
    (36140, (FRIEND, 10, 2, [L('30052')]))])
#        entry: (level, damage, health, displays, retail phases, spacing)
FOES = OD([
    (35463, (5, 0.5, 0.8, [L('36781'), L('36777')], ('40375',), 6)), (35229, (5, 0.45, 0.75, [L('36770'), L('36771'), L('36772')], ('0', '40379'), 12)),
    (35627, (6, 0.55, 0.85, [L('36770'), L('36771'), L('36772')], ('40381',), 7)), (34511, (7, 0.6, 0.9, [1590, 1588, 2858], ('0', '40384'), 10))])
OWN = sorted(set(PEOPLE) | set(FOES))
CRATE, CANNON = 9196394, 9196400
QUESTS = [14159, 14204, 14214, 14293, 14294, 14212, 14218, 14221, 14222, 14375, 14313, 14320, 14321, 14336, 14347]
entries = ', '.join(map(str, OWN))
qids = ', '.join(map(str, QUESTS))
foes = ', '.join(map(str, sorted(FOES)))
earlier = ''.join(open(p, encoding='utf-8').read() for p in (J(B1, 'sql', '02_world_gil2a_v1.sql'), J(B2, 'sql', '02_world_gil2b_v1.sql'), J(B3, 'sql', '02_world_gil3a_v1.sql')))
assert not set(OWN) & stock_ids('creature_template') and not set(QUESTS) & stock_ids('quest_template') and not {CRATE, CANNON} & stock_ids('gameobject_template')
tmpl = earlier[:]
for e in OWN:
    assert not re.search(r'^\(%d, ' % e, tmpl, re.M), ('template already shipped', e)
for e in (CRATE, CANNON):
    assert not [p for p in glob.glob(J(WS, '000Ascendupdate', '*', '*', '*', '*.sql')) if 'GIL4A' not in p and str(e) in open(p, encoding='utf-8', errors='replace').read()], e


def sdbc(name):
    d = open(J(SRV, name), 'rb').read()
    _, n, nf, rs, ss = struct.unpack_from('<4sIIII', d)
    return {struct.unpack_from('<I', d, 20 + i * rs)[0] for i in range(n)}


server_cdi = sdbc('CreatureDisplayInfo.dbc') | {v['id'] for v in made.values()}
all_displays = {d for v in PEOPLE.values() for d in v[3]} | {d for v in FOES.values() for d in v[3]}
assert all_displays <= server_cdi
names = {e: ('%s %s' % (unq(ce[str(e)]['name']), cn.get(str(e), ''))).strip() for e in OWN}
sql.append('SET NAMES utf8mb4;\nSET @spawn_limit := 16777215;')
sql.append('DELETE FROM `creature_template` WHERE `entry` IN (%s);' % entries)
rows = []
for e in OWN:
    foe = e in FOES
    if foe:
        lvl, dmg, hp = FOES[e][:3]
        fac, npc = MONSTER, 0
    else:
        fac, lvl, npc = PEOPLE[e][:3]
        dmg = hp = 1.0
    rows.append(OD(entry=e, name=names[e], subname='', minlevel=lvl, maxlevel=lvl, exp=0, faction=fac, npcflag=npc, speed_walk=1.0, speed_run=1.14286, detection_range=10.0 if foe else 20.0, rank=0,
                   DamageModifier=dmg, BaseAttackTime=2000, RangeAttackTime=2000, unit_class=1, unit_flags=512 if foe else 770, unit_flags2=2048, type=int(ce[str(e)]['type']),
                   lootid=e if foe else 0, mingold=4 if foe else 0, maxgold=12 if foe else 0, AIName='', MovementType=0, HealthModifier=hp, ManaModifier=1.0, ArmorModifier=1.0,
                   ExperienceModifier=1.0 if foe else 0.0, RegenHealth=1, flags_extra=100663296 if foe else 0))
if 'detection_range' not in COLS['creature_template']:
    assert 'detection_range' in base_cols('creature_template')
    COLS['creature_template'] = list(COLS['creature_template']) + ['detection_range']
insert('creature_template', rows)
sql.append("DELETE FROM `creature_template_locale` WHERE `entry` IN (%s) AND `locale` = 'zhCN';" % entries)
insert('creature_template_locale', [OD(entry=e, locale='zhCN', Name=cn.get(str(e)) or names[e], Title='') for e in OWN])
sql.append('DELETE FROM `creature_template_model` WHERE `CreatureID` IN (%s);' % entries)
mrows = []
for e in OWN:
    for i, d in enumerate((FOES[e][3] if e in FOES else PEOPLE[e][3])):
        mrows.append(OD(CreatureID=e, Idx=i, CreatureDisplayID=d, DisplayScale=1.0, Probability=1.0))
insert('creature_template_model', mrows)
new_looks = {v['id']: v for v in pickle.load(open(J(W, 'looks_built.pkl'), 'rb'))['made'].values()}
sql.append('DELETE FROM `creature_model_info` WHERE `DisplayID` IN (%s);' % ', '.join(map(str, sorted(new_looks))))
insert('creature_model_info', [OD(DisplayID=i, BoundingRadius=v['radius'], CombatReach=v['reach'], Gender=v['gender'], DisplayID_Other_Gender=0) for i, v in sorted(new_looks.items())])
items = stock_ids('item_template')
equip = {}
for r in U['creature_equip_template']:
    e = int(r['CreatureID'])
    if e in OWN and r.get('ID') == '1':
        three = tuple(int(r['ItemID%d' % i]) if int(r['ItemID%d' % i]) in items else 0 for i in (1, 2, 3))
        if any(three):
            equip[e] = three
sql.append('DELETE FROM `creature_equip_template` WHERE `CreatureID` IN (%s);' % entries)
insert('creature_equip_template', [OD(CreatureID=e, ID=1, ItemID1=a, ItemID2=b, ItemID3=c) for e, (a, b, c) in sorted(equip.items())])
# mounts and the lying watchman
retail_mount = {int(r['entry']): int(r.get('mount') or 0) for r in U['creature_template_addon'] if int(r['entry']) in PEOPLE}
addon = OD((e, (m, 0)) for e, m in sorted(retail_mount.items()) if m == 2410)
addon[36205] = (0, 3)
addon = OD(sorted(addon.items()))
sql.append('DELETE FROM `creature_template_addon` WHERE `entry` IN (%s);' % entries)
insert('creature_template_addon', [OD(entry=e, path_id=0, mount=m, bytes1=s, bytes2=1, emote=0, auras='') for e, (m, s) in addon.items()])
sql.append("DELETE FROM `creature_loot_template` WHERE `Entry` IN (%s) AND `Comment` = 'GIL4A foes';" % foes)
sql.append("INSERT INTO `creature_loot_template` (`Entry`, `Item`, `Reference`, `Chance`, `QuestRequired`, `LootMode`, `GroupId`, `MinCount`, `MaxCount`, `Comment`) VALUES\n%s;" % ',\n'.join(
    "(%d, %d, 0, %d, 0, 1, 0, 1, 1, 'GIL4A foes')" % (e, i, c) for e in sorted(FOES) for i, c in ((7073, 30), (7074, 25), (4540, 12), (159, 10))))
# ------------------------------------------------------------------ spawns
every = {}
for r in D['mine'] + D['near']:
    every.setdefault(r['id'], {})[r['guid']] = r
pos = lambda r: (float(r['position_x']), float(r['position_y']), float(r['position_z']))
friends = []
for e in PEOPLE:
    got = sorted(every.get(str(e), {}).values(), key=lambda r: (r['PhaseId'] != '0', r['guid']))
    assert got, e
    friends.append(got[0])
    assert len(got) == 1 or e == 35753, (e, len(got))
where = {int(r['id']): pos(r) for r in friends}
# cannons: on level ground beside Tobias, on the side the worgen come from
nav = pickle.load(open(r'D:\_zsdc\gil\nav.pkl', 'rb'))
near_polys = [p for p, _ in nav if -1640 < p[0][0] < -1470 and 1500 < p[0][1] < 1660]


def height(x, y, z0):
    best = None
    for p in near_polys:
        a = p[0]
        for b, c in zip(p[1:], p[2:]):
            den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(den) < 1e-6:
                continue
            u = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / den
            v = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / den
            if u >= -1e-4 and v >= -1e-4 and u + v <= 1 + 1e-4:
                z = u * a[2] + v * b[2] + (1 - u - v) * c[2]
                if abs(z - z0) < 3 and (best is None or abs(z - z0) < abs(best - z0)):
                    best = z
    return best


stalk = [pos(r) for r in every['35229'].values() if r['PhaseId'] in ('0', '40379') and pos(r)[2] < 60]
T0 = where[35618]
cand = []
for radius in range(7, 19):
    for k in range(48):
        a = k * math.pi / 24
        x, y = T0[0] + radius * math.cos(a), T0[1] + radius * math.sin(a)
        z = height(x, y, T0[2])
        if z is None:
            continue
        ring = [height(x + 2.0 * math.cos(t * math.pi / 4), y + 2.0 * math.sin(t * math.pi / 4), z) for t in range(8)]
        if any(v is None or abs(v - z) > 0.7 for v in ring):
            continue
        reach = sum(1 for p in stalk if math.dist(p, (x, y, z)) <= 45)
        cand.append((reach, -radius, x, y, z))
cannons = []
for c in sorted(cand, reverse=True):
    if all(math.hypot(c[2] - o[2], c[3] - o[3]) >= 8 for o in cannons):
        cannons.append(c)
    if len(cannons) == 3:
        break
assert len(cannons) == 3, len(cand)


# the cathedral has no floor in the server collision model: Crowley and the last stand move to the square in front of it
links = pickle.load(open(r'D:\_zsdc\gil\nav.pkl.links', 'rb'))
graph = collections.defaultdict(list)
for a_, b_ in links:
    graph[a_].append(b_)
    graph[b_].append(a_)
cen = [tuple(sum(v[k] for v in p) / len(p) for k in range(3)) for p, _ in nav]
start = min((i for i in range(len(cen)) if abs(cen[i][0] - T0[0]) < 20 and abs(cen[i][1] - T0[1]) < 20 and abs(cen[i][2] - T0[2]) < 5), key=lambda i: math.dist(cen[i], T0))
reach_, stack = {start}, [start]
while stack:
    u = stack.pop()
    for v_ in graph[u]:
        if v_ not in reach_:
            reach_.add(v_)
            stack.append(v_)
assert len(reach_) > 1000
near_polys = [nav[i][0] for i in reach_ if -1620 < nav[i][0][0][0] < -1450 and 1520 < nav[i][0][0][1] < 1690]


def flat(x, y, z0):
    z = height(x, y, z0)
    if z is None:
        return None
    ring = [height(x + 2.0 * math.cos(t * math.pi / 4), y + 2.0 * math.sin(t * math.pi / 4), z) for t in range(8)]
    return None if any(v_ is None or abs(v_ - z) > 0.7 for v_ in ring) else z


grid = []
for gx in range(-1600, -1455, 2):
    for gy in range(1530, 1680, 2):
        for z0 in (25.5, 21.5, 29.0):
            z = flat(gx, gy, z0)
            if z is not None:
                grid.append((float(gx), float(gy), z))
                break
gun = [(c[2], c[3], c[4]) for c in cannons]
opts = [p for p in grid if 9 <= math.dist(p, T0) <= 16 and all(math.dist(p, o) >= 7 for o in gun)]
assert opts, len(grid)
boss = max(opts, key=lambda p: (p[1] - T0[1], -math.dist(p, T0)))
stand = []
for p in sorted(grid, key=lambda p: (abs(math.dist(p, boss) - 34), p)):
    if 22 <= math.dist(p, boss) <= 62 and math.dist(p, T0) >= 18 and all(math.dist(p, o) >= 12 for o in gun) and all(math.dist(p, o) >= 7 for o in stand):
        stand.append(p)
    if len(stand) == 11:
        break
assert len(stand) >= 9, (len(stand), len(grid))
for r in friends:
    if r['id'] == '35566':
        r.update(position_x=str(boss[0]), position_y=str(boss[1]), position_z=str(boss[2] + 0.1), orientation=str(math.atan2(stand[0][1] - boss[1], stand[0][0] - boss[0]) % (2 * math.pi)))
where[35566] = pos(next(r for r in friends if r['id'] == '35566'))
old = sorted(every['35627'].values(), key=lambda r: r['guid'])
every['35627'] = {r['guid']: dict(r, PhaseId='40381', position_x=str(p[0]), position_y=str(p[1]), position_z=str(p[2] + 0.1), MovementType='0') for r, p in zip(old, stand)}
print('cathedral square: Crowley', [round(v_, 1) for v_ in boss], '| frenzied', len(stand), 'z', sorted({round(p[2]) for p in stand}))


def thin(e, phases, gap, blockers):
    out = []
    for r in sorted(every[str(e)].values(), key=lambda r: r['guid']):
        p = pos(r)
        if r['PhaseId'] not in phases or p[2] > 60:
            continue
        if e == 35229 and not (-1760 < p[0] < -1450 and 1500 < p[1] < 1720):
            continue
        if any(math.dist(p, o) < d for o, d in blockers):
            continue
        if all(math.dist(p, pos(o)) >= gap for o in out):
            out.append(r)
    return out


keep_clear = [(where[e], 15) for e in PEOPLE if e not in (35369, 35378)] + [((c[2], c[3], c[4]), 10) for c in cannons] + [(where[35369], 8), (where[35378], 8), (where[35566], 22), (where[36140], 18)]
stalker_extra = [(p, 14) for p in stand]
hostile = []
for e, v in FOES.items():
    got = thin(e, v[4], v[5], keep_clear + (stalker_extra if e == 35229 else []) if e != 35627 else [])
    print('foe %d %s: %d spawns' % (e, names[e], len(got)))
    assert len(got) >= {35463: 6, 35229: 30, 35627: 8, 34511: 12}[e], (e, len(got))
    hostile += got
spawns = friends + hostile
sql.append("DELETE FROM `creature` WHERE `map` = %d AND `Comment` LIKE 'GIL4A %%';" % MAP)
sql.append('SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;')
sql.append("SELECT IF(@g + %d + 10000 < @spawn_limit, 'guid base OK', 'ABORT: no guid room') AS guid_check;" % len(spawns))
srows = []
for n, r in enumerate(sorted(spawns, key=lambda r: (int(r['id']), r['guid'])), 1):
    e = int(r['id'])
    wander = e in FOES and int(r.get('MovementType') or 0) == 1 and float(r.get('wander_distance') or 0) > 0
    srows.append("(@g + %d, %d, %d, 1, 1, %d, %.3f, %.3f, %.3f, %.4f, %d, %d, %d, 'GIL4A %d')" % (
        n, e, MAP, 1 if e in equip else 0, float(r['position_x']), float(r['position_y']), float(r['position_z']), float(r['orientation']), 30 if e in FOES else 120, 3 if wander else 0, 1 if wander else 0, e))
sql.append('INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`) VALUES\n%s;' % ',\n'.join(srows))
# ------------------------------------------------------------------ the crate and the cannons
crate_at = next(r for r in D['gnear'] if r['id'] == '196394' and r['PhaseId'] == '0')
GO_NAMES = {CRATE: 'Crate of Mandrake Essence 曼德拉草精华箱', CANNON: 'Rebel Cannon 叛军火炮(点击开炮)'}
sql.append("DELETE FROM `gameobject` WHERE `map` = %d AND `Comment` LIKE 'GIL4A %%';" % MAP)
sql.append('DELETE FROM `gameobject_template` WHERE `entry` IN (%d, %d);' % (CRATE, CANNON))
sql.append("INSERT INTO `gameobject_template` (`entry`, `type`, `displayId`, `name`, `IconName`, `castBarCaption`, `size`, `Data0`, `Data1`, `Data2`, `Data3`, `Data4`, `Data5`, `Data6`, `Data7`, `Data8`) VALUES\n"
           "(%d, 2, 31, %s, '', '', 1, 0, 0, 0, 0, 0, 0, 0, 0, 0),\n(%d, 10, 245, %s, 'Cast', '', 1, 0, %d, 0, 3000, 0, 0, 0, 0, 0);" % (CRATE, q(GO_NAMES[CRATE]), CANNON, q(GO_NAMES[CANNON]), 14218))
sql.append('SELECT COALESCE(MAX(`guid`), 0) INTO @o FROM `gameobject` WHERE `guid` < @spawn_limit;')
gorows = []
objs = [(CRATE, float(crate_at['position_x']), float(crate_at['position_y']), float(crate_at['position_z']), float(crate_at['orientation']))]
for c in cannons:
    aim = min(stalk, key=lambda p: math.dist(p, c[2:5]))
    objs.append((CANNON, c[2], c[3], c[4], math.atan2(aim[1] - c[3], aim[0] - c[2]) % (2 * math.pi)))
for n, (e, x, y, z, o) in enumerate(objs, 1):
    gorows.append("(@o + %d, %d, %d, 1, 1, %.3f, %.3f, %.3f, %.4f, 0.00000, 0.00000, %.5f, %.5f, 60, 255, 1, 'GIL4A %d')" % (n, e, MAP, x, y, z, o, math.sin(o / 2), math.cos(o / 2), e))
sql.append('INSERT INTO `gameobject` (`guid`, `id`, `map`, `spawnMask`, `phaseMask`, `position_x`, `position_y`, `position_z`, `orientation`, `rotation0`, `rotation1`, `rotation2`, `rotation3`, `spawntimesecs`, `animprogress`, `state`, `Comment`) VALUES\n%s;' % ',\n'.join(gorows))
# ------------------------------------------------------------------ quests
qt = {r['ID']: r for r in T['quest_template']}
rw = {r['ID']: unq(r['RewardText']) for r in T['quest_offer_reward']}
rq = {r['ID']: unq(r['CompletionText']) for r in T['quest_request_items']}
TEXT = pickle.load(open(J(W, 'texts.pkl'), 'rb'))
KING, GODFREY = 35112, 35115
#        quest: giver, taker, next popup, previous, level, money, objective
PLAN = OD([
    (14159, (KING, 35369, 0, 26129, 5, 25, None)), (14204, (35378, 35378, 14214, 14159, 5, 100, (35463, 6))), (14214, (35378, KING, 14293, 14204, 5, 50, None)),
    (14293, (KING, GODFREY, 14294, 14214, 5, 75, (35753, 1))), (14294, (GODFREY, 35911, 0, 14293, 5, 25, None)), (14212, (35552, 35618, 14218, 14294, 6, 100, (35229, 10))),
    (14218, (35618, 35618, 14221, 14212, 6, 150, (35229, 20))), (14221, (35618, 35566, 14222, 14218, 6, 75, None)), (14222, (35566, 35566, 14375, 14221, 6, 150, (35627, 8))),
    (14375, (35566, 36332, 0, 14222, 6, 100, None)), (14313, (36170, 36132, 14320, 14375, 7, 75, None)), (14320, (36132, None, 0, 14313, 7, 100, None)),
    (14321, (36205, 34571, 14336, 14320, 7, 100, None)), (14336, (34571, 36140, 14347, 14321, 7, 75, None)), (14347, (36140, 36140, 0, 14336, 7, 150, (34511, 10)))])
assert list(PLAN) == QUESTS and set(TEXT) == set(QUESTS)
for t in ('quest_template', 'quest_template_addon', 'quest_offer_reward', 'quest_request_items'):
    sql.append('DELETE FROM `%s` WHERE `ID` IN (%s);' % (t, qids))
for t in ('quest_template_locale', 'quest_offer_reward_locale', 'quest_request_items_locale'):
    sql.append("DELETE FROM `%s` WHERE `ID` IN (%s) AND `locale` = 'zhCN';" % (t, qids))
qrows, lrows, orw, orwz, req, reqz = [], [], [], [], [], []
for i, (giver, taker, nxt, prev, level, money, obj) in PLAN.items():
    r, t = qt[str(i)], TEXT[i]
    area = 4714 if giver in (36205,) else 4755
    en_title = unq(r['LogTitle'])
    en_desc = (unq(r.get('QuestDescription')) or t.get('en_desc', '')).replace('  ', ' ')
    qrows.append(OD(ID=i, QuestType=2, QuestLevel=level, MinLevel=1, QuestSortID=area, RewardNextQuest=nxt, RewardXPDifficulty=int(r['RewardXPDifficulty']) or 1, RewardMoney=money, Flags=0, AllowableRaces=0,
                    LogTitle='%s %s' % (en_title, t['title']), LogDescription=t['log'], QuestDescription=t['desc'] + '$B$B' + en_desc, QuestCompletionLog='',
                    RequiredNpcOrGo1=obj[0] if obj else 0, RequiredNpcOrGoCount1=obj[1] if obj else 0, ObjectiveText1=t.get('obj', '')))
    lrows.append(OD(ID=i, locale='zhCN', Title=t['title'], Details=t['desc'], Objectives=t['log'], ObjectiveText1=t.get('obj', '')))
    orw.append(OD(ID=i, Emote1=1, RewardText=t['reward'] + '$B$B' + rw[str(i)]))
    orwz.append(OD(ID=i, locale='zhCN', RewardText=t['reward']))
    if t.get('request'):
        req.append(OD(ID=i, EmoteOnComplete=0, EmoteOnIncomplete=0, CompletionText=t['request'] + ('$B$B' + rq[str(i)] if str(i) in rq else '')))
        reqz.append(OD(ID=i, locale='zhCN', CompletionText=t['request']))
insert('quest_template', qrows)
insert('quest_template_addon', [OD(ID=i, PrevQuestID=p[3]) for i, p in PLAN.items()])
insert('quest_template_locale', lrows)
insert('quest_offer_reward', orw)
insert('quest_offer_reward_locale', orwz)
insert('quest_request_items', req)
insert('quest_request_items_locale', reqz)
starts = sorted((p[0], i) for i, p in PLAN.items())
ends = sorted((p[1], i) for i, p in PLAN.items() if p[1])
for t in ('creature_queststarter', 'creature_questender', 'gameobject_questender'):
    sql.append('DELETE FROM `%s` WHERE `quest` IN (%s);' % (t, qids))
insert('creature_queststarter', [OD(id=e, quest=i) for e, i in starts])
insert('creature_questender', [OD(id=e, quest=i) for e, i in ends])
insert('gameobject_questender', [OD(id=CRATE, quest=14320)])
sql.append('UPDATE `quest_template` SET `RewardNextQuest` = 14159 WHERE `ID` = 26129;')
# ------------------------------------------------------------------ map marks
known = {KING: (-1767.7, 1347.9), GODFREY: (-1767.0, 1353.0)}
known.update({e: p[:2] for e, p in where.items()})
foe_pos = collections.defaultdict(list)
for r in hostile:
    foe_pos[int(r['id'])].append(pos(r)[:2])
box = lambda p: [(round(min(a for a, _ in p)), round(min(b for _, b in p))), (round(max(a for a, _ in p)), round(min(b for _, b in p))),
                 (round(max(a for a, _ in p)), round(max(b for _, b in p))), (round(min(a for a, _ in p)), round(max(b for _, b in p)))]
sql.append('DELETE FROM `quest_poi` WHERE `QuestID` IN (%s);' % qids)
sql.append('DELETE FROM `quest_poi_points` WHERE `QuestID` IN (%s);' % qids)
poi, pts = [], []
for i, p in PLAN.items():
    marks = [(-1, [tuple(map(round, known[p[1]] if p[1] else objs[0][1:3]))])]
    if p[6]:
        marks.append((0, box(foe_pos[p[6][0]]) if p[6][0] in foe_pos else [tuple(map(round, known[p[6][0]]))]))
    for k, (obj, h) in enumerate(marks):
        poi.append(OD(QuestID=i, id=k, ObjectiveIndex=obj, MapID=MAP, WorldMapAreaId=20431, Floor=0, Priority=0, Flags=1))
        pts += [OD(QuestID=i, Idx1=k, Idx2=n, X=x, Y=y) for n, (x, y) in enumerate(h)]
insert('quest_poi', poi)
insert('quest_poi_points', pts)
mine_ = "`map` = %d AND `Comment` LIKE 'GIL4A %%'" % MAP
checks = [('creature_template', '`entry` IN (%s)' % entries, len(OWN)), ('creature', mine_, len(srows)), ('creature_model_info', '`DisplayID` IN (%s)' % ', '.join(map(str, sorted(new_looks))), len(new_looks)),
          ('creature_template_model', '`CreatureID` IN (%s)' % entries, len(mrows)), ('gameobject', mine_, len(gorows)), ('quest_template', '`ID` IN (%s)' % qids, 15),
          ('creature_queststarter', '`quest` IN (%s)' % qids, len(starts)), ('creature_questender', '`quest` IN (%s)' % qids, len(ends)), ('gameobject_questender', '`quest` IN (%s)' % qids, 1),
          ('quest_poi', '`QuestID` IN (%s)' % qids, len(poi))]
sql.append('SELECT ' + ',\n       '.join('(SELECT COUNT(*) FROM `%s` WHERE %s) AS %s_must_be_%d' % (t, w, t, n) for t, w, n in checks) + ';')
install = u'-- GIL4A V1 (Claude) - 吉尔尼斯第四批：军火库到暮湾镇 15 个任务。前提：GIL3A V1 已装。先跑 01 检查，停 worldserver 后执行本文件(acore_world)。可重复执行。\n' + '\n'.join(sql) + '\n'
ours = ', '.join(q(names[e]) for e in OWN)
titles = ', '.join(q(r['LogTitle']) for r in qrows)
check = u'''-- GIL4A V1 安装前检查(只读，acore_world)。最后一行应为 0、0、0、1、1。不符就先别安装，把结果发给我。
SET NAMES utf8mb4;
SELECT (SELECT COUNT(*) FROM `creature_template` WHERE `entry` IN (%s) AND `name` NOT IN (%s)) AS foreign_creatures_must_be_0,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` IN (%s) AND `LogTitle` NOT IN (%s)) AS foreign_quests_must_be_0,
       (SELECT COUNT(*) FROM `gameobject_template` WHERE `entry` IN (%d, %d) AND `name` NOT IN (%s, %s)) AS foreign_objects_must_be_0,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` = 26129) AS batch3_must_be_1,
       (SELECT COUNT(*) FROM `creature_model_info` WHERE `DisplayID` = 712035) AS crowley_look_must_be_1;
''' % (entries, ours, qids, titles, CRATE, CANNON, q(GO_NAMES[CRATE]), q(GO_NAMES[CANNON]))
undo_lines = ["DELETE FROM `creature` WHERE `map` = %d AND `Comment` LIKE 'GIL4A %%';" % MAP, "DELETE FROM `gameobject` WHERE `map` = %d AND `Comment` LIKE 'GIL4A %%';" % MAP,
              'DELETE FROM `gameobject_template` WHERE `entry` IN (%d, %d);' % (CRATE, CANNON)]
undo_lines += ['DELETE FROM `%s` WHERE `entry` IN (%s);' % (t, entries) for t in ('creature_template', 'creature_template_addon')]
undo_lines += ["DELETE FROM `creature_template_locale` WHERE `entry` IN (%s) AND `locale` = 'zhCN';" % entries]
undo_lines += ['DELETE FROM `%s` WHERE `CreatureID` IN (%s);' % (t, entries) for t in ('creature_template_model', 'creature_equip_template')]
undo_lines += ['DELETE FROM `creature_model_info` WHERE `DisplayID` IN (%s);' % ', '.join(map(str, sorted(new_looks))),
               "DELETE FROM `creature_loot_template` WHERE `Entry` IN (%s) AND `Comment` = 'GIL4A foes';" % foes]
undo_lines += ['DELETE FROM `%s` WHERE `ID` IN (%s);' % (t, qids) for t in ('quest_template', 'quest_template_addon', 'quest_offer_reward', 'quest_request_items')]
undo_lines += ["DELETE FROM `%s` WHERE `ID` IN (%s) AND `locale` = 'zhCN';" % (t, qids) for t in ('quest_template_locale', 'quest_offer_reward_locale', 'quest_request_items_locale')]
undo_lines += ['DELETE FROM `%s` WHERE `quest` IN (%s);' % (t, qids) for t in ('creature_queststarter', 'creature_questender', 'gameobject_questender')]
undo_lines += ['DELETE FROM `%s` WHERE `QuestID` IN (%s);' % (t, qids) for t in ('quest_poi', 'quest_poi_points')]
undo_lines += ['UPDATE `quest_template` SET `RewardNextQuest` = 0 WHERE `ID` = 26129;']
undo = u'-- 撤销 GIL4A (停服执行，acore_world)。只删本批内容。\nSET NAMES utf8mb4;\n' + '\n'.join(undo_lines) + '\n'
# ------------------------------------------------------------------ Lua wake point
king = where[36332]
wake = (king[0] - 3.5, king[1] - 1.5, king[2] + 0.2, math.atan2(1.5, 3.5))
lua = open(J(W, 'RebornGilneasDusk.lua'), encoding='utf-8').read()
assert lua.count('{ --WAKE-- }') == 1
lua = lua.replace('{ --WAKE-- }', '{ %.2f, %.2f, %.2f, %.3f }' % wake)
os.makedirs(J(W, 'sql'), exist_ok=True)
open(J(W, 'sql', 'RebornGilneasDusk.lua'), 'w', encoding='utf-8', newline='\n').write(lua)
# ------------------------------------------------------------------ offline run: batches 1, 2, 3A, then this batch twice, then undo
ALL = sorted(set(COLS) | {'creature_loot_template'})
db = sqlite3.connect(':memory:')
for t, cols in COLS.items():
    db.execute('create table `%s` (%s)' % (t, ', '.join('`%s` default 0' % c for c in cols)))
db.execute('create table creature_loot_template (Entry, Item, Reference, Chance, QuestRequired, LootMode, GroupId, MinCount, MaxCount, Comment)')


def statements(text):
    body = '\n'.join(l for l in text.splitlines() if not l.startswith('--'))
    out, cur, inq, i = [], '', False, 0
    while i < len(body):
        ch = body[i]
        if inq:
            if ch == '\\':
                cur += body[i:i + 2]
                i += 2
                continue
            if ch == "'":
                inq = False
        elif ch == "'":
            inq = True
        elif ch == ';':
            out.append(cur)
            cur = ''
            i += 1
            continue
        cur += ch
        i += 1
    return [s.strip() for s in out if s.strip()]


def run(text):
    var = {'@spawn_limit': 16777215, '@g': 0, '@o': 0}
    last = None
    for s in statements(text):
        if s.startswith('SET '):
            continue
        m = re.match(r'SELECT COALESCE\(MAX\(`guid`\), 0\) INTO (@\w+) FROM `(\w+)` WHERE `guid` < @spawn_limit', s)
        if m:
            var[m.group(1)] = db.execute('select coalesce(max(guid),0) from %s' % m.group(2)).fetchone()[0]
            continue
        if s.startswith('SELECT IF('):
            continue
        for k in ('@spawn_limit', '@g', '@o'):
            s = re.sub(re.escape(k) + r'\b', str(var[k]), s)
        s = re.sub(r"'((?:[^'\\]|\\.|'')*)'", lambda m: "'" + m.group(1).replace("\\'", "''").replace('\\\\', '\\') + "'", s)
        last = db.execute(s).fetchall()
    return last


snapshot = lambda: {t: sorted(map(repr, db.execute('select * from `%s`' % t).fetchall())) for t in ALL}
for p in (J(B1, 'sql', '02_world_gil2a_v1.sql'), J(B2, 'sql', '02_world_gil2b_v1.sql'), J(B3, 'sql', '02_world_gil3a_v1.sql')):
    run(open(p, encoding='utf-8').read())
db.execute('update quest_template_addon set NextQuestID = coalesce(NextQuestID, 0)')
before = snapshot()
assert run(check)[0] == (0, 0, 0, 1, 1), run(check)
first = run(install)
once = snapshot()
second = run(install)
want = [c[2] for c in checks]
assert first == second and list(first[0]) == want, (first, second, want)
assert snapshot() == once, 'second run changed rows'
assert run(check)[0] == (0, 0, 0, 1, 1)
for t in ALL:
    if t != 'quest_template':
        assert set(before[t]) <= set(once[t]), ('earlier rows changed', t)
assert not db.execute('select guid, count(*) from creature group by guid having count(*) > 1').fetchall()
assert not db.execute('select guid, count(*) from gameobject group by guid having count(*) > 1').fetchall()
assert not db.execute('select entry, count(*) from creature_template group by entry having count(*) > 1').fetchall()
# the whole chain can be walked, one quest after the other, with a living quest giver and taker and a spawned target
done = {26129}
for i in QUESTS:
    prev = db.execute('select PrevQuestID from quest_template_addon where ID=?', (i,)).fetchone()[0]
    assert prev in done, (i, prev)
    giver = [e for (e,) in db.execute('select id from creature_queststarter where quest=?', (i,))]
    taker = [e for (e,) in db.execute('select id from creature_questender where quest=?', (i,))]
    assert len(giver) == 1 and db.execute('select count(*) from creature where id1=?', (giver[0],)).fetchone()[0] >= 1 and db.execute('select npcflag from creature_template where entry=?', (giver[0],)).fetchone()[0] & 2, (i, giver)
    if i == 14320:
        assert not taker and db.execute('select count(*) from gameobject a, gameobject_questender b where a.id=b.id and b.quest=14320').fetchone()[0] == 1
    else:
        assert len(taker) == 1 and db.execute('select count(*) from creature where id1=?', (taker[0],)).fetchone()[0] >= 1 and db.execute('select npcflag from creature_template where entry=?', (taker[0],)).fetchone()[0] & 2, (i, taker)
    e, n = db.execute('select RequiredNpcOrGo1, RequiredNpcOrGoCount1 from quest_template where ID=?', (i,)).fetchone()
    if e:
        assert db.execute('select count(*) from creature where id1=?', (e,)).fetchone()[0] >= (1 if e == 35753 else min(n, 6)), (i, e)
    done.add(i)
assert db.execute('select RewardNextQuest from quest_template where ID=26129').fetchone()[0] == 14159
assert not db.execute('select CreatureDisplayID from creature_template_model where CreatureDisplayID >= 712000 and CreatureDisplayID not in (select DisplayID from creature_model_info)').fetchall()
run(undo)
after = snapshot()
assert after == before, {t: (len(before[t]), len(after[t])) for t in ALL if after[t] != before[t]}
for n, text in (('01_check_gil4a.sql', check), ('02_world_gil4a_v1.sql', install), ('undo_gil4a.sql', undo)):
    open(J(W, 'sql', n), 'w', encoding='utf-8', newline='\n').write(text)
pickle.dump(dict(checks=checks, want=want, where=where, cannons=cannons, wake=wake, foes={e: len(v) for e, v in foe_pos.items()}, names=names, crate=objs[0]), open(J(W, 'sql.pkl'), 'wb'))
print('cannons (stalkers in range, x, y, z):', [(c[0], round(c[2], 1), round(c[3], 1), round(c[4], 1)) for c in cannons])
print('equipment', equip, '| addon', dict(addon))
print('spawns', len(srows), '| readback', want)
print('SQL offline checks passed (on batches 1+2+3A: pre-check, install twice, chain walk, undo restores)')
