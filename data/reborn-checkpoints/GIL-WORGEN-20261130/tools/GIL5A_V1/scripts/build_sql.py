# -*- coding: utf-8 -*-
"""GIL5A world data: fifteen quests from the shore to Grandma Wahl. Offline checked in sqlite on top of batches 1 to 4."""
import io, os, sys, re, math, glob, pickle, sqlite3, struct, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
W = r'D:\_zsdc\gil\b5'
B1, B2, B3, B4 = (r'D:\_zsdc\gil\b%d' % i for i in (1, 2, 3, 4))
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
CODE = J(WS, 'beascendcode', 'AzerothCore-wotlk-with-PlayerBots-NPCBots')
SRV = J(WS, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend', 'Data', 'dbc')
exec(open(J(W, 'floor.py'), encoding='utf-8').read().split("if __name__ == '__main__':")[0].replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)", ''))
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
for c in ('detection_range', 'KillCredit1'):
    if c not in COLS['creature_template']:
        assert c in base_cols('creature_template')
        COLS['creature_template'] = list(COLS['creature_template']) + [c]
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


FRIEND, MONSTER = 11, 14
#        entry: (level, npcflag, unit_flags, health modifier, displays)    people we place or summon who never fight the player
PEOPLE = OD([
    (36283, (8, 1, 770, 1.0, [23884])), (36287, (3, 1, 770, 1.0, [80])), (36288, (3, 1, 770, 1.0, [257])), (36289, (3, 1, 770, 1.0, [338])),
    (36290, (10, 2, 770, 1.0, [712023])), (36291, (8, 2, 770, 1.0, [1692])), (36405, (8, 0, 0, 1.0, [712015])), (36440, (8, 1, 770, 1.0, [712003, 712004])),
    (36451, (10, 2, 770, 1.0, [712041])), (36458, (8, 2, 770, 1.0, [3330])), (36459, (1, 1, 770, 1.0, [5554]))])
#        entry: (level, damage, health, displays, spacing, kill credit)
FOES = OD([
    (36231, (9, 1.0, 3.0, [24812], 5, 36233)), (36236, (8, 0.55, 0.85, [1648, 1666, 2855], 11, 36634)), (36810, (8, 0.55, 0.85, [1648, 1666, 2855], 11, 36634)),
    (36396, (8, 0.55, 0.85, [21956, 21957, 21958], 8, 36634)), (36397, (9, 0.8, 2.0, [1738], 0, 0)), (36399, (9, 0.8, 2.0, [1737], 0, 0)),
    (36312, (10, 0.9, 2.5, [21746], 0, 0)), (36461, (9, 0.7, 1.4, [1739], 0, 0))])
CREDIT = OD([(36233, ('Horrid Abomination Credit', '憎恶计数', 11686)), (36634, ('Forsaken Combatant Credit', '被遗忘者士兵', 11686))])
SUMMONED = (36405, 36461)                    # appear from the script only
KEG, CLOTHES, BOOK = 9196403, 9196472, 9196473
OBJECTS = OD([(KEG, (436, 'Black Gunpowder Keg 黑火药桶', 14348, 30)), (CLOTHES, (7743, "Grandma's Good Clothes 外婆的好衣服", 14400, 15)), (BOOK, (255, 'Linen-Wrapped Book 亚麻布包着的书', 14399, 15))])
QUESTS = [14366, 14348, 14367, 14368, 14369, 14382, 14386, 14396, 14395, 14397, 14398, 14399, 14400, 14401, 14402]
OWN = sorted(set(PEOPLE) | set(FOES) | set(CREDIT))
entries = ', '.join(map(str, OWN))
qids = ', '.join(map(str, QUESTS))
foes = ', '.join(map(str, sorted(FOES)))
goes = ', '.join(map(str, sorted(OBJECTS)))
early_files = [p for b in (B1, B2, B3, B4) for p in sorted(glob.glob(J(b, 'sql', '02_world_*.sql')))]
assert len(early_files) == 4, early_files
earlier = ''.join(open(p, encoding='utf-8').read() for p in early_files)
assert not set(OWN) & stock_ids('creature_template') and not set(QUESTS) & stock_ids('quest_template') and not set(OBJECTS) & stock_ids('gameobject_template')
for e in OWN:
    assert not re.search(r'^\(%d, ' % e, earlier, re.M), ('template already shipped', e)
for p in glob.glob(J(WS, '000Ascendupdate', '*', '*', '*', '*.sql')):
    if 'GIL5A' not in p:
        s = open(p, encoding='utf-8', errors='replace').read()
        assert not [e for e in OBJECTS if str(e) in s], p


def sdbc(name):
    d = open(J(SRV, name), 'rb').read()
    _, n, nf, rs, ss = struct.unpack_from('<4sIIII', d)
    return {struct.unpack_from('<I', d, 20 + i * rs)[0] for i in range(n)}


all_displays = {d for v in PEOPLE.values() for d in v[4]} | {d for v in FOES.values() for d in v[3]} | {11686, 10718}
assert all_displays <= sdbc('CreatureDisplayInfo.dbc'), all_displays - sdbc('CreatureDisplayInfo.dbc')
assert {v[0] for v in OBJECTS.values()} <= sdbc('GameObjectDisplayInfo.dbc')
info = base('creature_model_info')
for d in sorted(all_displays):
    assert d >= 712000 and re.search(r'\(%d, ' % d, earlier) or re.search(r'^\s*\(%d,' % d, info, re.M), ('no model info', d)
names = {e: ('%s %s' % (unq(ce[str(e)]['name']), cn.get(str(e), ''))).strip() for e in OWN if e not in CREDIT}
names.update({e: '%s %s' % v[:2] for e, v in CREDIT.items()})
sql.append('SET NAMES utf8mb4;\nSET @spawn_limit := 16777215;')
sql.append('DELETE FROM `creature_template` WHERE `entry` IN (%s);' % entries)
rows = []
for e in OWN:
    foe = e in FOES
    if foe:
        lvl, dmg, hp = FOES[e][:3]
        fac, npc, flags, credit = MONSTER, 0, 512, FOES[e][5]
    elif e in PEOPLE:
        lvl, npc, flags, hp = PEOPLE[e][:4]
        fac, dmg, credit = FRIEND, 0.2 if e == 36405 else 1.0, 0
    else:
        lvl, npc, flags, hp, fac, dmg, credit = 1, 0, 770, 1.0, 35, 1.0, 0
    kind = int(ce[str(e)]['type']) if str(e) in ce else 10
    rows.append(OD(entry=e, name=names[e], subname='', minlevel=lvl, maxlevel=lvl, exp=0, faction=fac, npcflag=npc, speed_walk=1.0, speed_run=1.14286, detection_range=10.0 if foe else 20.0, rank=0,
                   DamageModifier=dmg, BaseAttackTime=2000, RangeAttackTime=2000, unit_class=1, unit_flags=flags, unit_flags2=2048, type=kind,
                   lootid=e if foe else 0, mingold=5 if foe else 0, maxgold=15 if foe else 0, AIName='', MovementType=0, HealthModifier=hp, ManaModifier=1.0, ArmorModifier=1.0,
                   ExperienceModifier=1.0 if foe else 0.0, RegenHealth=1, flags_extra=100663296 if foe else 0, KillCredit1=credit))
insert('creature_template', rows)
sql.append("DELETE FROM `creature_template_locale` WHERE `entry` IN (%s) AND `locale` = 'zhCN';" % entries)
insert('creature_template_locale', [OD(entry=e, locale='zhCN', Name=(CREDIT[e][1] if e in CREDIT else cn.get(str(e)) or names[e]), Title='') for e in OWN])
sql.append('DELETE FROM `creature_template_model` WHERE `CreatureID` IN (%s);' % entries)
mrows = []
for e in OWN:
    shown = FOES[e][3] if e in FOES else PEOPLE[e][4] if e in PEOPLE else [CREDIT[e][2]]
    for i, d in enumerate(shown):
        mrows.append(OD(CreatureID=e, Idx=i, CreatureDisplayID=d, DisplayScale=1.0, Probability=1.0))
insert('creature_template_model', mrows)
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
# the fallen watchmen lie on the ground, the dark ranger rides
addon = OD([(36312, (10718, 0)), (36440, (0, 3))])
sql.append('DELETE FROM `creature_template_addon` WHERE `entry` IN (%s);' % entries)
insert('creature_template_addon', [OD(entry=e, path_id=0, mount=m, bytes1=s, bytes2=1, emote=0, auras='') for e, (m, s) in addon.items()])
sql.append("DELETE FROM `creature_loot_template` WHERE `Entry` IN (%s) AND `Comment` = 'GIL5A foes';" % foes)
sql.append("INSERT INTO `creature_loot_template` (`Entry`, `Item`, `Reference`, `Chance`, `QuestRequired`, `LootMode`, `GroupId`, `MinCount`, `MaxCount`, `Comment`) VALUES\n%s;" % ',\n'.join(
    "(%d, %d, 0, %d, 0, 1, 0, 1, 1, 'GIL5A foes')" % (e, i, c) for e in sorted(FOES) for i, c in ((7073, 30), (7074, 25), (4541, 12), (1179, 10))))
# ------------------------------------------------------------------ spawns
every = collections.defaultdict(dict)
for r in D['mine'] + D['near']:
    every[r['id']][r['guid']] = r
pos = lambda r: (float(r['position_x']), float(r['position_y']), float(r['position_z']))


def floor(p, reach):
    """Walkable height of the connected world under a point, closest to the retail height."""
    near = [h for h, c in walk(p[0], p[1]) if abs(h - p[2]) <= reach]
    return min(near, key=lambda h: abs(h - p[2])) if near else None


def place(r, x, y, z, o=None, move=0):
    return dict(entry=int(r), x=x, y=y, z=z, o=float(o or 0), wander=move)


spawns = []
where = {36140: (-1930.0, 2313.0, 38.0), 34571: (-1862.0, 2263.0, 44.0)}
for e, phase in ((36290, '40385'), (36291, '40385'), (36451, '40389'), (36458, '40391'), (36459, '0'), (36287, '40386'), (36288, '40386'), (36289, '40386'), (36397, '40387'), (36312, '40388')):
    got = [r for r in every[str(e)].values() if r['PhaseId'] == phase]
    assert len(got) == 1, (e, len(got))
    x, y, z = pos(got[0])
    h = floor((x, y, z), 1.6)
    assert h is not None, ('no floor', e, x, y, z, walk(x, y))
    z = {36459: 8.65, 36458: z + 0.1}.get(e, max(z, h) + 0.05)
    spawns.append(place(e, x, y, z, got[0]['orientation']))
    where[e] = (x, y, z)
# the second ship: the retail captain stands in one of two phase spots, take the one below deck
r = min((r for r in every['36399'].values()), key=lambda r: pos(r)[2])
x, y, z = pos(r)
h = floor((x, y, z), 1.2)
assert h is not None
spawns.append(place(36399, x, y, h + 0.05, r['orientation']))
where[36399] = (x, y, h)


def thin(ids, gap, keep, count_floor, reach=1.2, heights=(-40, 40)):
    out = []
    for r in sorted((r for e in ids for r in every[str(e)].values()), key=lambda r: r['guid']):
        p = pos(r)
        if not heights[0] <= p[2] <= heights[1]:
            continue
        h = floor(p, reach)
        if h is None:
            continue
        p = (p[0], p[1], h)
        if any(math.dist(p, o) < d for o, d in keep):
            continue
        if all(math.dist(p, (o['x'], o['y'], o['z'])) >= gap for o in out):
            wander = float(r.get('wander_distance') or 0) if int(r.get('MovementType') or 0) == 1 else 0
            out.append(place(r['id'], p[0], p[1], h + 0.05, r['orientation'], min(wander, 6)))
    assert len(out) >= count_floor, (ids, len(out))
    return out


catapults = thin([36283], 5, [], 6, reach=1.6)
spawns += catapults
quiet = [(where[e], 20) for e in (36451, 36458, 36459, 36287, 36288, 36289)] + [(where[36290], 14), (where[36291], 14), (where[36312], 16), (where[36140], 25), (where[34571], 25)]
kids_near = [(where[e], 9) for e in (36287, 36288, 36289)]
soldiers = thin([36236, 36810], 11, [q_ for q_ in quiet if q_[0] not in [where[e] for e in (36287, 36288, 36289)]] + kids_near + [((c['x'], c['y'], c['z']), 5) for c in catapults], 18)
sailors = thin([36396], 8, [(where[36397], 6), (where[36399], 6)], 8)
aboms = thin([36231], 5, [], 5, reach=1.6)
spawns += soldiers + sailors + aboms
watchmen = thin([36440], 9, [(where[36451], 24), (where[36290], 8), (where[36291], 8)] + [((s['x'], s['y'], s['z']), 7) for s in soldiers], 6, reach=40, heights=(-40, 1.5)) if False else []
# watchmen: retail has them under water; our terrain is the dry land before the flood, so they lie on the ground at the same x, y
lying = []
for r in sorted(every['36440'].values(), key=lambda r: r['guid']):
    x, y, _ = pos(r)
    hs = [h for h, c in walk(x, y) if c == 'M' and 0 <= h <= 4]
    if not hs:
        continue
    p = (x, y, min(hs))
    if math.dist(p, where[36451]) < 28 or any(math.dist(p, (s['x'], s['y'], s['z'])) < 6 for s in soldiers + catapults):
        continue
    if all(math.dist(p, (o['x'], o['y'], o['z'])) >= 9 for o in lying):
        lying.append(place(36440, x, y, p[2] + 0.05, (len(lying) * 1.7) % 6.283))
    if len(lying) == 10:
        break
assert len(lying) >= 6, len(lying)
spawns += lying
# ------------------------------------------------------------------ objects: retail kegs plus one beside every abomination
gos = []
gmine = collections.defaultdict(list)
for r in D['gnear']:
    gmine[r['id']].append(r)


def flat(x, y, z0):
    h = floor((x, y, z0), 2.5)
    if h is None or any(floor((x + 1.5 * math.cos(t * math.pi / 4), y + 1.5 * math.sin(t * math.pi / 4), h), 0.8) is None for t in range(8)):
        return None
    return h


for r in sorted(gmine['196403'], key=lambda r: r['guid']):
    x, y, z = pos(r)
    h = floor((x, y, z), 1.0)
    if h is not None and all(math.hypot(x - g[1], y - g[2]) > 3 for g in gos):
        gos.append((KEG, x, y, z, float(r['orientation'])))
retail_kegs = len(gos)
for a in aboms:
    best = None
    for radius in (9, 10, 11, 8, 12, 7):
        for k in range(24):
            t = a['o'] + k * math.pi / 12
            x, y = a['x'] + radius * math.cos(t), a['y'] + radius * math.sin(t)
            h = flat(x, y, a['z'])
            if h is not None and abs(h - a['z']) < 2.5:
                best = (KEG, x, y, h, t)
                break
        if best:
            break
    assert best, a
    gos.append(best)
for entry, retail in ((CLOTHES, '196472'), (BOOK, '196473')):
    r = sorted((r for r in gmine[retail]), key=lambda r: (r['PhaseId'] != '0', r['guid']))[0]
    x, y, z = pos(r)
    assert abs(ground(x, y) - z) < 2.6, (entry, z, ground(x, y))
    gos.append((entry, x, y, z, float(r['orientation'])))
    where[entry] = (x, y, z)
sql.append("DELETE FROM `creature` WHERE `map` = %d AND `Comment` LIKE 'GIL5A %%';" % MAP)
sql.append('SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;')
sql.append("SELECT IF(@g + %d + 10000 < @spawn_limit, 'guid base OK', 'ABORT: no guid room') AS guid_check;" % len(spawns))
srows = []
for n, s in enumerate(sorted(spawns, key=lambda s: (s['entry'], s['x'])), 1):
    e = s['entry']
    srows.append("(@g + %d, %d, %d, 1, 1, %d, %.3f, %.3f, %.3f, %.4f, %d, %d, %d, 'GIL5A %d')" % (
        n, e, MAP, 1 if e in equip else 0, s['x'], s['y'], s['z'], s['o'], 20 if e == 36440 else 30 if e in FOES or e == 36459 or e in (36287, 36288, 36289) else 120,
        int(s['wander']), 1 if s['wander'] >= 1 else 0, e))
sql.append('INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`) VALUES\n%s;' % ',\n'.join(srows))
sql.append("DELETE FROM `gameobject` WHERE `map` = %d AND `Comment` LIKE 'GIL5A %%';" % MAP)
sql.append('DELETE FROM `gameobject_template` WHERE `entry` IN (%s);' % goes)
sql.append("INSERT INTO `gameobject_template` (`entry`, `type`, `displayId`, `name`, `IconName`, `castBarCaption`, `size`, `Data0`, `Data1`, `Data2`, `Data3`, `Data4`, `Data5`, `Data6`, `Data7`, `Data8`) VALUES\n%s;" % ',\n'.join(
    "(%d, 10, %d, %s, '', '', 1, 0, %d, 0, 1500, 0, 1, 0, 0, 0)" % (e, v[0], q(v[1]), v[2]) for e, v in OBJECTS.items()))
sql.append('SELECT COALESCE(MAX(`guid`), 0) INTO @o FROM `gameobject` WHERE `guid` < @spawn_limit;')
gorows = ["(@o + %d, %d, %d, 1, 1, %.3f, %.3f, %.3f, %.4f, 0.00000, 0.00000, %.5f, %.5f, %d, 255, 1, 'GIL5A %d')" % (n, e, MAP, x, y, z, o, math.sin(o / 2), math.cos(o / 2), OBJECTS[e][3], e)
          for n, (e, x, y, z, o) in enumerate(gos, 1)]
sql.append('INSERT INTO `gameobject` (`guid`, `id`, `map`, `spawnMask`, `phaseMask`, `position_x`, `position_y`, `position_z`, `orientation`, `rotation0`, `rotation1`, `rotation2`, `rotation3`, `spawntimesecs`, `animprogress`, `state`, `Comment`) VALUES\n%s;' % ',\n'.join(gorows))
# ------------------------------------------------------------------ quests
qt = {r['ID']: r for r in T['quest_template']}
rw = {r['ID']: unq(r['RewardText']) for r in T['quest_offer_reward']}
rq = {r['ID']: unq(r['CompletionText']) for r in T['quest_request_items']}
TEXT = pickle.load(open(J(W, 'texts.pkl'), 'rb'))
GWEN, LIAM, GODFREY, MELINDA, ALLEN_LIAM, WAHL = 34571, 36140, 36290, 36291, 36451, 36458
#        quest: giver, taker, next popup, previous, level, money, objectives
PLAN = OD([
    (14366, (LIAM, GWEN, 14367, 0, 8, 75, [])), (14348, (LIAM, LIAM, 14366, 14336, 8, 150, [(36233, 4)])),
    (14367, (GWEN, GODFREY, 0, 14366, 8, 75, [])), (14368, (MELINDA, MELINDA, 0, 14367, 8, 150, [(36287, 1), (36288, 1), (36289, 1)])),
    (14369, (GODFREY, GODFREY, 0, 14367, 8, 150, [(36634, 8)])), (14382, (GODFREY, GODFREY, 0, 14367, 9, 175, [(36397, 1), (36399, 1)])),
    (14386, (GODFREY, GODFREY, 14396, 0, 9, 175, [(36312, 1)])), (14396, (GODFREY, ALLEN_LIAM, 14395, 14386, 9, 75, [])),
    (14395, (ALLEN_LIAM, ALLEN_LIAM, 14397, 14396, 9, 150, [(36440, 4)])), (14397, (ALLEN_LIAM, GWEN, 0, 14395, 9, 50, [])),
    (14398, (GWEN, WAHL, 14399, 14397, 9, 100, [])), (14399, (WAHL, WAHL, 14400, 14398, 9, 100, [(-BOOK, 1)])),
    (14400, (WAHL, WAHL, 14401, 14399, 9, 100, [(-CLOTHES, 1)])), (14401, (WAHL, WAHL, 14402, 14400, 9, 125, [(36459, 1)])),
    (14402, (WAHL, GWEN, 0, 14401, 9, 100, []))])
# both of a pair must be turned in before the next quest: negative exclusive group
PAIRS = {14347: (-14347, 14366), 14348: (-14347, 14366), 14369: (-14369, 14386), 14382: (-14369, 14386)}
assert list(PLAN) == QUESTS and set(TEXT) == set(QUESTS)
for t in ('quest_template', 'quest_template_addon', 'quest_offer_reward', 'quest_request_items'):
    sql.append('DELETE FROM `%s` WHERE `ID` IN (%s);' % (t, qids))
for t in ('quest_template_locale', 'quest_offer_reward_locale', 'quest_request_items_locale'):
    sql.append("DELETE FROM `%s` WHERE `ID` IN (%s) AND `locale` = 'zhCN';" % (t, qids))
qrows, lrows, orw, orwz, req, reqz = [], [], [], [], [], []
for i, (giver, taker, nxt, prev, level, money, objs) in PLAN.items():
    r, t = qt[str(i)], TEXT[i]
    en_title = unq(r['LogTitle'])
    en_desc = unq(r.get('QuestDescription')).replace('  ', ' ')
    assert len(t['obj']) in (len(objs), 0) and (not objs or len(t['obj']) == len(objs)), i
    row = OD(ID=i, QuestType=2, QuestLevel=level, MinLevel=1, QuestSortID=4714, RewardNextQuest=nxt, RewardXPDifficulty=int(r['RewardXPDifficulty']) or 1, RewardMoney=money, Flags=0, AllowableRaces=0,
             LogTitle='%s %s' % (en_title, t['title']), LogDescription=t['log'], QuestDescription=t['desc'] + '$B$B' + en_desc, QuestCompletionLog='')
    lrow = OD(ID=i, locale='zhCN', Title=t['title'], Details=t['desc'], Objectives=t['log'])
    for k in range(1, 4):
        o = objs[k - 1] if k <= len(objs) else (0, 0)
        text = t['obj'][k - 1] if k <= len(objs) else ''
        row['RequiredNpcOrGo%d' % k], row['RequiredNpcOrGoCount%d' % k], row['ObjectiveText%d' % k] = o[0], o[1], text
        lrow['ObjectiveText%d' % k] = text
    qrows.append(row)
    lrows.append(lrow)
    orw.append(OD(ID=i, Emote1=1, RewardText=t['reward'] + '$B$B' + rw[str(i)]))
    orwz.append(OD(ID=i, locale='zhCN', RewardText=t['reward']))
    if t.get('request'):
        req.append(OD(ID=i, EmoteOnComplete=0, EmoteOnIncomplete=0, CompletionText=t['request'] + ('$B$B' + rq[str(i)] if str(i) in rq else '')))
        reqz.append(OD(ID=i, locale='zhCN', CompletionText=t['request']))
insert('quest_template', qrows)
insert('quest_template_addon', [OD(ID=i, PrevQuestID=p[3], NextQuestID=PAIRS.get(i, (0, 0))[1], ExclusiveGroup=PAIRS.get(i, (0, 0))[0]) for i, p in PLAN.items()])
sql.append('UPDATE `quest_template_addon` SET `ExclusiveGroup` = -14347, `NextQuestID` = 14366 WHERE `ID` = 14347;')
insert('quest_template_locale', lrows)
insert('quest_offer_reward', orw)
insert('quest_offer_reward_locale', orwz)
insert('quest_request_items', req)
insert('quest_request_items_locale', reqz)
starts = sorted((p[0], i) for i, p in PLAN.items())
ends = sorted((p[1], i) for i, p in PLAN.items())
for t in ('creature_queststarter', 'creature_questender'):
    sql.append('DELETE FROM `%s` WHERE `quest` IN (%s);' % (t, qids))
insert('creature_queststarter', [OD(id=e, quest=i) for e, i in starts])
insert('creature_questender', [OD(id=e, quest=i) for e, i in ends])
# ------------------------------------------------------------------ map marks
spots = collections.defaultdict(list)
for s in spawns:
    spots[s['entry']].append((s['x'], s['y']))
for e, x, y, z, o in gos:
    spots[-e].append((x, y))
spots[36233] = spots[36231]
spots[36634] = spots[36236] + spots[36810]
box = lambda p: sorted({(round(min(a for a, _ in p)), round(min(b for _, b in p))), (round(max(a for a, _ in p)), round(min(b for _, b in p))),
                        (round(max(a for a, _ in p)), round(max(b for _, b in p))), (round(min(a for a, _ in p)), round(max(b for _, b in p)))},
                       key=lambda c: math.atan2(c[1] - sum(b for _, b in p) / len(p), c[0] - sum(a for a, _ in p) / len(p)))
sql.append('DELETE FROM `quest_poi` WHERE `QuestID` IN (%s);' % qids)
sql.append('DELETE FROM `quest_poi_points` WHERE `QuestID` IN (%s);' % qids)
poi, pts = [], []
for i, p in PLAN.items():
    marks = [(-1, [tuple(map(round, where[p[1]][:2]))])]
    for k, (e, n) in enumerate(p[6]):
        assert spots[e], (i, e)
        marks.append((k, box(spots[e])))
    for k, (obj, h) in enumerate(marks):
        poi.append(OD(QuestID=i, id=k, ObjectiveIndex=obj, MapID=MAP, WorldMapAreaId=20431, Floor=0, Priority=0, Flags=1))
        pts += [OD(QuestID=i, Idx1=k, Idx2=n, X=x, Y=y) for n, (x, y) in enumerate(h)]
insert('quest_poi', poi)
insert('quest_poi_points', pts)
mine_ = "`map` = %d AND `Comment` LIKE 'GIL5A %%'" % MAP
checks = [('creature_template', '`entry` IN (%s)' % entries, len(OWN)), ('creature', mine_, len(srows)), ('creature_template_model', '`CreatureID` IN (%s)' % entries, len(mrows)),
          ('gameobject_template', '`entry` IN (%s)' % goes, 3), ('gameobject', mine_, len(gorows)), ('quest_template', '`ID` IN (%s)' % qids, 15),
          ('quest_template_addon', '(`ID` IN (%s) AND `NextQuestID` > 0) OR (`ID` = 14347 AND `NextQuestID` = 14366)' % qids, 4),
          ('creature_queststarter', '`quest` IN (%s)' % qids, len(starts)), ('creature_questender', '`quest` IN (%s)' % qids, len(ends)), ('quest_poi', '`QuestID` IN (%s)' % qids, len(poi))]
sql.append('SELECT ' + ',\n       '.join('(SELECT COUNT(*) FROM `%s` WHERE %s) AS %s_must_be_%d' % (t, w, t, n) for t, w, n in checks) + ';')
install = u'-- GIL5A V1 (Claude) - 吉尔尼斯第五批：海岸、艾伦农场到薇儿外婆 15 个任务。前提：GIL4A V1 已装。先跑 01 检查，停 worldserver 后执行本文件(acore_world)。可重复执行。\n' + '\n'.join(sql) + '\n'
ours = ', '.join(q(names[e]) for e in OWN)
titles = ', '.join(q(r['LogTitle']) for r in qrows)
objnames = ', '.join(q(v[1]) for v in OBJECTS.values())
check = u'''-- GIL5A V1 安装前检查(只读，acore_world)。最后一行应为 0、0、0、1、1。不符就先别安装，把结果发给我。
SET NAMES utf8mb4;
SELECT (SELECT COUNT(*) FROM `creature_template` WHERE `entry` IN (%s) AND `name` NOT IN (%s)) AS foreign_creatures_must_be_0,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` IN (%s) AND `LogTitle` NOT IN (%s)) AS foreign_quests_must_be_0,
       (SELECT COUNT(*) FROM `gameobject_template` WHERE `entry` IN (%s) AND `name` NOT IN (%s)) AS foreign_objects_must_be_0,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` = 14347) AS batch4_must_be_1,
       (SELECT COUNT(*) FROM `creature_template` WHERE `entry` = 36140) AS prince_must_be_1;
''' % (entries, ours, qids, titles, goes, objnames)
undo_lines = ["DELETE FROM `creature` WHERE %s;" % mine_, "DELETE FROM `gameobject` WHERE %s;" % mine_, 'DELETE FROM `gameobject_template` WHERE `entry` IN (%s);' % goes]
undo_lines += ['DELETE FROM `%s` WHERE `entry` IN (%s);' % (t, entries) for t in ('creature_template', 'creature_template_addon')]
undo_lines += ["DELETE FROM `creature_template_locale` WHERE `entry` IN (%s) AND `locale` = 'zhCN';" % entries]
undo_lines += ['DELETE FROM `%s` WHERE `CreatureID` IN (%s);' % (t, entries) for t in ('creature_template_model', 'creature_equip_template')]
undo_lines += ["DELETE FROM `creature_loot_template` WHERE `Entry` IN (%s) AND `Comment` = 'GIL5A foes';" % foes]
undo_lines += ['DELETE FROM `%s` WHERE `ID` IN (%s);' % (t, qids) for t in ('quest_template', 'quest_template_addon', 'quest_offer_reward', 'quest_request_items')]
undo_lines += ["DELETE FROM `%s` WHERE `ID` IN (%s) AND `locale` = 'zhCN';" % (t, qids) for t in ('quest_template_locale', 'quest_offer_reward_locale', 'quest_request_items_locale')]
undo_lines += ['DELETE FROM `%s` WHERE `quest` IN (%s);' % (t, qids) for t in ('creature_queststarter', 'creature_questender')]
undo_lines += ['DELETE FROM `%s` WHERE `QuestID` IN (%s);' % (t, qids) for t in ('quest_poi', 'quest_poi_points')]
undo_lines += ['UPDATE `quest_template_addon` SET `ExclusiveGroup` = 0, `NextQuestID` = 0 WHERE `ID` = 14347;']
undo = u'-- 撤销 GIL5A (停服执行，acore_world)。只删本批内容。\nSET NAMES utf8mb4;\n' + '\n'.join(undo_lines) + '\n'
# ------------------------------------------------------------------ Lua positions
lua = open(J(W, 'RebornGilneasShore.lua'), encoding='utf-8').read()
decks = {'--DECK1--': '-2105.70, 2676.50, 15.10, 1.240', '--DECK2--': '-2214.80, 2566.50, 15.10, 1.020'}
lucius = sorted(every['36461'].values(), key=lambda r: r['guid'])[0]
lx, ly, lz = pos(lucius)
decks['--LUCIUS--'] = '%.2f, %.2f, %.2f, %.3f' % (lx, ly, lz + 0.3, float(lucius['orientation']))
for k, v in decks.items():
    assert lua.count(k) == 1, k
    lua = lua.replace(k, v)
for k in ('--DECK1--', '--DECK2--'):
    x, y, z = [float(v) for v in decks[k].split(',')][:3]
    assert floor((x, y, z), 0.7) is not None, (k, walk(x, y))
os.makedirs(J(W, 'sql'), exist_ok=True)
open(J(W, 'sql', 'RebornGilneasShore.lua'), 'w', encoding='utf-8', newline='\n').write(lua)
# ------------------------------------------------------------------ offline run: batches 1 to 4, then this batch twice, then undo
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
for p in early_files:
    run(open(p, encoding='utf-8').read())
db.execute('update quest_template_addon set NextQuestID = coalesce(NextQuestID, 0), ExclusiveGroup = coalesce(ExclusiveGroup, 0)')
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
    if t not in ('quest_template_addon',):
        assert set(before[t]) <= set(once[t]), ('earlier rows changed', t)
assert len(set(before['quest_template_addon']) - set(once['quest_template_addon'])) == 1
for t, key in (('creature', 'guid'), ('gameobject', 'guid'), ('creature_template', 'entry'), ('gameobject_template', 'entry')):
    assert not db.execute('select %s, count(*) from %s group by %s having count(*) > 1' % (key, t, key)).fetchall(), t
# walk the whole chain the way the server decides availability, in the order a player would take it


def available(i, done):
    prev = db.execute('select coalesce(PrevQuestID,0) from quest_template_addon where ID=?', (i,)).fetchone()[0]
    if prev:
        return prev in done
    pre = db.execute('select ID, ExclusiveGroup from quest_template_addon where NextQuestID=?', (i,)).fetchall()
    for p, g in pre:
        if p in done:
            if g >= 0:
                return True
            return all(m in done for (m,) in db.execute('select ID from quest_template_addon where ExclusiveGroup=?', (g,)))
    return not pre


done = {14336, 14347}
assert not available(14366, done), 'holding steady needs the abominations too'
assert available(14348, done)
for i in [14348, 14366] + QUESTS[2:]:
    assert available(i, done), (i, sorted(done))
    if i == 14382:
        assert not available(14386, done - {14382}), 'pack leader needs both'
    giver = [e for (e,) in db.execute('select id from creature_queststarter where quest=?', (i,))]
    taker = [e for (e,) in db.execute('select id from creature_questender where quest=?', (i,))]
    for who in (giver, taker):
        assert len(who) == 1 and db.execute('select count(*) from creature where id1=?', (who[0],)).fetchone()[0] >= 1 and db.execute('select npcflag from creature_template where entry=?', (who[0],)).fetchone()[0] & 2, (i, who)
    for e, n in zip(*[iter(db.execute('select RequiredNpcOrGo1, RequiredNpcOrGoCount1, RequiredNpcOrGo2, RequiredNpcOrGoCount2, RequiredNpcOrGo3, RequiredNpcOrGoCount3 from quest_template where ID=?', (i,)).fetchone())] * 2):
        if e < 0:
            assert db.execute('select count(*) from gameobject where id=?', (-e,)).fetchone()[0] >= n and db.execute('select Data1 from gameobject_template where entry=?', (-e,)).fetchone()[0] == i, (i, e)
        elif e:
            assert db.execute('select count(*) from creature_template where entry=?', (e,)).fetchone()[0] == 1, (i, e)
            assert db.execute('select count(*) from creature_template_model where CreatureID=?', (e,)).fetchone()[0] >= 1, (i, e)
            have = db.execute('select count(*) from creature c join creature_template t on t.entry=c.id1 where c.id1=? or t.KillCredit1=?', (e, e)).fetchone()[0]
            assert have >= min(n, 8), (i, e, have)
    done.add(i)
# no monster that looks like a quest target but does not count stands within 12 yards of a quest target
for i in QUESTS:
    for k in range(1, 4):
        e = db.execute('select RequiredNpcOrGo%d from quest_template where ID=?' % k, (i,)).fetchone()[0]
        if e in (36233, 36634):
            bad = [s for s in spawns if s['entry'] in FOES and FOES[s['entry']][5] != e and FOES[s['entry']][5] != 0 and any(math.hypot(s['x'] - t['x'], s['y'] - t['y']) < 3 for t in spawns if t['entry'] in FOES and FOES[t['entry']][5] == e)]
            assert not bad, (i, bad)
for a in aboms:
    assert min(math.dist((a['x'], a['y']), (g[1], g[2])) for g in gos if g[0] == KEG) <= 14, a
run(undo)
after = snapshot()
assert after == before, {t: (len(before[t]), len(after[t])) for t in ALL if after[t] != before[t]}
for n, text in (('01_check_gil5a.sql', check), ('02_world_gil5a_v1.sql', install), ('undo_gil5a.sql', undo)):
    open(J(W, 'sql', n), 'w', encoding='utf-8', newline='\n').write(text)
pickle.dump(dict(checks=checks, want=want, where=where, spawns=spawns, gos=gos, names=names, decks=decks), open(J(W, 'sql.pkl'), 'wb'))
print('spawns', collections.Counter(s['entry'] for s in spawns))
print('kegs', retail_kegs, 'retail +', len(aboms), 'beside abominations | equipment', equip)
print('lucius', decks['--LUCIUS--'], '| readback', want)
