# -*- coding: utf-8 -*-
"""GIL7A world data: twelve quests from Tal'doren to Emberstone. Offline checked in sqlite on top of batches 1 to 6."""
import io, os, sys, re, math, glob, pickle, sqlite3, struct, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
W = r'D:\_zsdc\gil\b7'
B1, B2, B3, B4, B5, B6 = (r'D:\_zsdc\gil\b%d' % i for i in (1, 2, 3, 4, 5, 6))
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
    (37694, (10, 0, 770, 1.0, [712007, 712009, 712010])), (37783, (14, 2, 770, 1.0, [4618])), (37803, (12, 2, 770, 1.0, [712002])),
    (37873, (14, 2, 770, 1.0, [2865])), (37874, (14, 2, 770, 1.0, [712038])), (37876, (15, 2, 770, 1.0, [712034])), (38029, (14, 0, 770, 1.0, [712032])),
    (38143, (10, 2, 770, 1.0, [1692])), (38764, (12, 1, 770, 1.0, [712008]))])
#        entry: (level, damage, health, displays, spacing, kill credit)
STAG = 37786
FOES = OD([
    (37685, (14, 0.8, 1.8, [16176], 0, 0)), (37686, (14, 0.9, 2.2, [3545], 0, 0)), (37692, (13, 0.55, 0.85, [1648, 1666, 2855], 9, 0)),
    (37733, (13, 0.8, 1.8, [4321], 0, 0)), (37735, (13, 0.8, 1.8, [1758], 0, 0)), (37757, (12, 0.55, 0.85, [10702], 14, 0)),
    (STAG, (11, 0.4, 0.8, [1917], 14, 0)), (37802, (14, 1.0, 3.0, [7864], 0, 0)), (38022, (13, 0.6, 1.0, [21746], 8, 0))])
CREDIT = OD()
SUMMONED = ()
MOONLEAF, ARTIFACT, FURY, TRANQ, BALANCE, CHAIN = 9201914, 9201939, 9201950, 9201951, 9201952, 9201775
#        object: (display, name, quest, respawn seconds, retail entry, how many at most, auto close ms, used up on click)
OBJECTS = OD([(MOONLEAF, (270, u'Moonleaf 月叶草', 24628, 30, '201914', 14, 1500, 1)), (ARTIFACT, (5743, u'Mysterious Artifact 神秘古物', 24646, 15, '201939', 1, 1500, 1)),
              (FURY, (439, u'Well of Fury 愤怒之泉', 24593, 120, '201950', 1, 0, 0)), (TRANQ, (439, u'Well of Tranquility 宁静之泉', 24593, 120, '201951', 1, 0, 0)),
              (BALANCE, (439, u'Well of Balance 平衡之泉', 24593, 120, '201952', 1, 0, 0)), (CHAIN, (181, u'Ball and Chain 铁球镣铐', 24575, 30, '201775', 14, 1500, 1))])
QUESTS = [24627, 24628, 24646, 24593, 24673, 24672, 24592, 24677, 24575, 24674, 24675, 24676]
OWN = sorted(set(PEOPLE) | set(FOES) | set(CREDIT))
entries = ', '.join(map(str, OWN))
qids = ', '.join(map(str, QUESTS))
foes = ', '.join(map(str, sorted(FOES)))
goes = ', '.join(map(str, sorted(OBJECTS)))
early_files = [p for b in (B1, B2, B3, B4, B5, B6) for p in sorted(glob.glob(J(b, 'sql', '02_world_*.sql')))]
assert len(early_files) == 6, early_files
earlier = ''.join(open(p, encoding='utf-8').read() for p in early_files)
assert not set(OWN) & stock_ids('creature_template') and not set(QUESTS) & stock_ids('quest_template') and not set(OBJECTS) & stock_ids('gameobject_template')
for e in OWN:
    assert not re.search(r'^\(%d, ' % e, earlier, re.M), ('template already shipped', e)
for p in glob.glob(J(WS, '000Ascendupdate', '*', '*', '*', '*.sql')):
    if 'GIL7A' not in p:
        s = open(p, encoding='utf-8', errors='replace').read()
        assert not [e for e in OBJECTS if str(e) in s], p


def sdbc(name):
    d = open(J(SRV, name), 'rb').read()
    _, n, nf, rs, ss = struct.unpack_from('<4sIIII', d)
    return {struct.unpack_from('<I', d, 20 + i * rs)[0] for i in range(n)}


all_displays = {d for v in PEOPLE.values() for d in v[4]} | {d for v in FOES.values() for d in v[3]} | {11686}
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
        if e == STAG:
            fac, flags = 7, 0                   # a wild animal: can be hunted, never attacks first
    elif e in PEOPLE:
        lvl, npc, flags, hp = PEOPLE[e][:4]
        fac, dmg, credit = FRIEND, 0.2 if e == 36405 else 1.0, 0
    else:
        lvl, npc, flags, hp, fac, dmg, credit = 1, 0, 770, 1.0, 35, 1.0, 0
    kind = int(ce[str(e)]['type']) if str(e) in ce else 10
    rows.append(OD(entry=e, name=names[e], subname='', minlevel=lvl, maxlevel=lvl, exp=0, faction=fac, npcflag=npc, speed_walk=1.0, speed_run=1.14286, detection_range=10.0 if foe else 20.0, rank=0,
                   DamageModifier=dmg, BaseAttackTime=2000, RangeAttackTime=2000, unit_class=1, unit_flags=flags, unit_flags2=2048, type=kind,
                   lootid=e if foe else 0, mingold=6 if foe and e != STAG else 0, maxgold=18 if foe and e != STAG else 0, AIName='', MovementType=0, HealthModifier=hp, ManaModifier=1.0, ArmorModifier=1.0,
                   ExperienceModifier=1.0 if foe else 0.0, RegenHealth=1, flags_extra=100663296 if foe and e != STAG else 0, KillCredit1=credit))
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
sql.append('DELETE FROM `creature_template_addon` WHERE `entry` IN (%s);' % entries)
sql.append("DELETE FROM `creature_loot_template` WHERE `Entry` IN (%s) AND `Comment` = 'GIL7A foes';" % foes)
sql.append("INSERT INTO `creature_loot_template` (`Entry`, `Item`, `Reference`, `Chance`, `QuestRequired`, `LootMode`, `GroupId`, `MinCount`, `MaxCount`, `Comment`) VALUES\n%s;" % ',\n'.join(
    "(%d, %d, 0, %d, 0, 1, 0, 1, 1, 'GIL7A foes')" % (e, i, c) for e in sorted(FOES) if e != STAG for i, c in ((7073, 30), (7074, 25), (4541, 12), (1179, 10))))
A_ = pickle.load(open(r'D:\_zsdc\gil\retail654.pkl', 'rb'))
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
where = {37195: (-2070.0, 1278.0, -85.3), 37102: (-2457.0, 1556.0, 18.8)}
for r in A_['creature']:
    if r['id'] in ('37694', '37783', '37803', '37873', '37874', '37876', '38029', '38143', '38764', '37685', '37686', '37692', '37733', '37735', '37757', '37786', '37802', '38022'):
        every[r['id']].setdefault(r['guid'], r)
for e, phase in ((37873, '0'), (37874, '0'), (37876, '40395'), (38764, '40395'), (37783, '0'), (37803, '0'), (38143, '0'), (38029, '0'), (37735, '0'), (37733, '0'), (37686, '0'), (37685, '0'), (37802, '0')):
    got = sorted((r for r in every[str(e)].values() if r['PhaseId'] == phase), key=lambda r: pos(r)[1])
    assert len(got) == 1 or e == 37802 and len(got) == 3, (e, len(got))
    x, y, z = pos(got[0])                       # of the slavemaster's spots: the one deep in the mine
    h = floor((x, y, z), 1.6)
    assert h is not None, ('no floor', e, x, y, z, walk(x, y))
    spawns.append(place(e, x, y, max(z, h) + 0.05, got[0]['orientation']))
    where[e] = (x, y, z)


def thin(ids, gap, keep, count_floor, reach=1.6, phases=('0',), wanderers=True):
    out = []
    for r in sorted((r for e in ids for r in every[str(e)].values()), key=lambda r: r['guid']):
        if r['PhaseId'] not in phases:
            continue
        p = pos(r)
        h = floor(p, reach)
        if h is None:
            continue
        p = (p[0], p[1], h)
        if any(math.dist(p, o) < d for o, d in keep):
            continue
        if all(math.dist(p, (o['x'], o['y'], o['z'])) >= gap for o in out):
            wander = float(r.get('wander_distance') or 0) if wanderers and int(r.get('MovementType') or 0) == 1 else 0
            out.append(place(r['id'], p[0], p[1], h + 0.05, r['orientation'], min(wander, 6)))
    assert len(out) >= count_floor, (ids, len(out))
    return out


quiet = [(where[e], 18) for e in (37873, 37874, 37876, 38764, 37783, 37803, 38143)] + [(where[37195], 20), (where[37102], 25)]
banshees = thin([37757], 16, quiet, 10, reach=3.0)
rangers = thin([38022], 6, quiet, 4, reach=3.0)
bosses = [(where[e], 9) for e in (37686, 37685, 37802)]
soldiers = thin([37692], 9, quiet + bosses, 6, reach=3.0)
stags = thin([37786], 18, quiet + [(where[e], 20) for e in (37686, 37685, 37735, 37733)], 14, reach=3.0)
villagers = thin([37694], 6, quiet + [((s_['x'], s_['y'], s_['z']), 6) for s_ in soldiers], 3, reach=2.0, wanderers=False)
spawns += banshees + rangers + soldiers + stags + villagers
# ------------------------------------------------------------------ objects at their retail places
gmine = collections.defaultdict(dict)
for r in D['gnear'] + A_['gameobject']:
    gmine[r['id']][r['guid']] = r
gos = []
for entry, v in OBJECTS.items():
    got = []
    for r in sorted(gmine[v[4]].values(), key=lambda r: (r['PhaseId'] != '0', r['guid'])):
        if r['PhaseId'] not in ('0', '186'):
            continue
        x, y, z = pos(r)
        h = floor((x, y, z), 2.0)
        if h is None or any(math.hypot(x - g[1], y - g[2]) < (7 if entry in (MOONLEAF, CHAIN) else 3) for g in got):
            continue
        got.append((entry, x, y, z, float(r['orientation'])))
        if len(got) == v[5]:
            break
    assert len(got) >= {MOONLEAF: 10, CHAIN: 8}.get(entry, 1), (entry, len(got))
    gos += got
    where[entry] = got[0][1:4]
sql.append("DELETE FROM `creature` WHERE `map` = %d AND `Comment` LIKE 'GIL7A %%';" % MAP)
sql.append('SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;')
sql.append("SELECT IF(@g + %d + 10000 < @spawn_limit, 'guid base OK', 'ABORT: no guid room') AS guid_check;" % len(spawns))
srows = []
for n, s in enumerate(sorted(spawns, key=lambda s: (s['entry'], s['x'])), 1):
    e = s['entry']
    srows.append("(@g + %d, %d, %d, 1, 1, %d, %.3f, %.3f, %.3f, %.4f, %d, %d, %d, 'GIL7A %d')" % (
        n, e, MAP, 1 if e in equip else 0, s['x'], s['y'], s['z'], s['o'], 30 if e in FOES or e == 51589 else 120, int(s['wander']), 1 if s['wander'] >= 1 else 0, e))
sql.append('INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`) VALUES\n%s;' % ',\n'.join(srows))
sql.append("DELETE FROM `gameobject` WHERE `map` = %d AND `Comment` LIKE 'GIL7A %%';" % MAP)
sql.append('DELETE FROM `gameobject_template` WHERE `entry` IN (%s);' % goes)
sql.append("INSERT INTO `gameobject_template` (`entry`, `type`, `displayId`, `name`, `IconName`, `castBarCaption`, `size`, `Data0`, `Data1`, `Data2`, `Data3`, `Data4`, `Data5`, `Data6`, `Data7`, `Data8`) VALUES\n%s;" % ',\n'.join(
    "(%d, 10, %d, %s, '', '', 1, 0, %d, 0, %d, 0, %d, 0, 0, 0)" % (e, v[0], q(v[1]), v[2], v[6], v[7]) for e, v in OBJECTS.items()))
sql.append('SELECT COALESCE(MAX(`guid`), 0) INTO @o FROM `gameobject` WHERE `guid` < @spawn_limit;')
gorows = ["(@o + %d, %d, %d, 1, 1, %.3f, %.3f, %.3f, %.4f, 0.00000, 0.00000, %.5f, %.5f, %d, 255, 1, 'GIL7A %d')" % (n, e, MAP, x, y, z, o, math.sin(o / 2), math.cos(o / 2), OBJECTS[e][3], e)
          for n, (e, x, y, z, o) in enumerate(gos, 1)]
sql.append('INSERT INTO `gameobject` (`guid`, `id`, `map`, `spawnMask`, `phaseMask`, `position_x`, `position_y`, `position_z`, `orientation`, `rotation0`, `rotation1`, `rotation2`, `rotation3`, `spawntimesecs`, `animprogress`, `state`, `Comment`) VALUES\n%s;' % ',\n'.join(gorows))
# ------------------------------------------------------------------ quests
qt = {r['ID']: r for r in T['quest_template']}
rw = {r['ID']: unq(r['RewardText']) for r in T['quest_offer_reward']}
rq = {r['ID']: unq(r['CompletionText']) for r in T['quest_request_items']}
TEXT = pickle.load(open(J(W, 'texts.pkl'), 'rb'))
DARIUS, VASSANDRA, GWEN, KRENNAN, GENN, LORNA, MARCUS, MAGDA = 37195, 37873, 37102, 37874, 37876, 37783, 37803, 38143
#        quest: giver, taker, next popup, previous, level, money, objectives
PLAN = OD([
    (24627, (DARIUS, DARIUS, 0, 24617, 12, 150, [(37757, 6)])), (24628, (VASSANDRA, VASSANDRA, 0, 24617, 12, 125, [(-MOONLEAF, 6)])),
    (24646, (DARIUS, DARIUS, 24593, 24627, 12, 175, [(-ARTIFACT, 1)])), (24593, (DARIUS, DARIUS, 24673, 24646, 12, 150, [(-FURY, 1), (-TRANQ, 1), (-BALANCE, 1)])),
    (24673, (DARIUS, GWEN, 24672, 24593, 13, 100, [])), (24672, (GWEN, KRENNAN, 24592, 24673, 13, 125, [])),
    (24592, (KRENNAN, GENN, 24677, 24672, 13, 250, [(37735, 1), (37733, 1)])), (24677, (GENN, LORNA, 24575, 24592, 13, 100, [])),
    (24575, (LORNA, LORNA, 0, 24677, 14, 200, [(-CHAIN, 5)])), (24674, (MARCUS, MARCUS, 0, 24677, 14, 200, [(37802, 1)])),
    (24675, (MAGDA, MAGDA, 0, 24677, 13, 200, [(STAG, 10)])), (24676, (LORNA, LORNA, 0, 24575, 14, 250, [(37692, 4), (37686, 1), (37685, 1)]))])
PAIRS = {}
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
sql.append('UPDATE `quest_template` SET `RewardNextQuest` = 24627 WHERE `ID` = 24617;')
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
mine_ = "`map` = %d AND `Comment` LIKE 'GIL7A %%'" % MAP
checks = [('creature_template', '`entry` IN (%s)' % entries, len(OWN)), ('creature', mine_, len(srows)), ('creature_template_model', '`CreatureID` IN (%s)' % entries, len(mrows)),
          ('gameobject_template', '`entry` IN (%s)' % goes, len(OBJECTS)), ('gameobject', mine_, len(gorows)), ('quest_template', '`ID` IN (%s)' % qids, len(QUESTS)),
          ('quest_template_addon', '`ID` IN (%s) AND `PrevQuestID` > 0' % qids, len(QUESTS)),
          ('creature_queststarter', '`quest` IN (%s)' % qids, len(starts)), ('creature_questender', '`quest` IN (%s)' % qids, len(ends)), ('quest_poi', '`QuestID` IN (%s)' % qids, len(poi))]
sql.append('SELECT ' + ',\n       '.join('(SELECT COUNT(*) FROM `%s` WHERE %s) AS %s_must_be_%d' % (t, w, t, n) for t, w, n in checks) + ';')
install = u'-- GIL7A V1 (Claude) - 吉尔尼斯第七批：塔多伦到烬石村 12 个任务。前提：GIL6A V1 已装。先跑 01 检查，停 worldserver 后执行本文件(acore_world)。可重复执行。\n' + '\n'.join(sql) + '\n'
ours = ', '.join(q(names[e]) for e in OWN)
titles = ', '.join(q(r['LogTitle']) for r in qrows)
objnames = ', '.join(q(v[1]) for v in OBJECTS.values())
check = u'''-- GIL7A V1 安装前检查(只读，acore_world)。最后一行应为 0、0、0、1、1。不符就先别安装，把结果发给我。
SET NAMES utf8mb4;
SELECT (SELECT COUNT(*) FROM `creature_template` WHERE `entry` IN (%s) AND `name` NOT IN (%s)) AS foreign_creatures_must_be_0,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` IN (%s) AND `LogTitle` NOT IN (%s)) AS foreign_quests_must_be_0,
       (SELECT COUNT(*) FROM `gameobject_template` WHERE `entry` IN (%s) AND `name` NOT IN (%s)) AS foreign_objects_must_be_0,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` = 24617) AS batch6_must_be_1,
       (SELECT COUNT(*) FROM `creature_template` WHERE `entry` = 37195) AS darius_must_be_1;
''' % (entries, ours, qids, titles, goes, objnames)
undo_lines = ["DELETE FROM `creature` WHERE %s;" % mine_, "DELETE FROM `gameobject` WHERE %s;" % mine_, 'DELETE FROM `gameobject_template` WHERE `entry` IN (%s);' % goes]
undo_lines += ['DELETE FROM `%s` WHERE `entry` IN (%s);' % (t, entries) for t in ('creature_template', 'creature_template_addon')]
undo_lines += ["DELETE FROM `creature_template_locale` WHERE `entry` IN (%s) AND `locale` = 'zhCN';" % entries]
undo_lines += ['DELETE FROM `%s` WHERE `CreatureID` IN (%s);' % (t, entries) for t in ('creature_template_model', 'creature_equip_template')]
undo_lines += ["DELETE FROM `creature_loot_template` WHERE `Entry` IN (%s) AND `Comment` = 'GIL7A foes';" % foes]
undo_lines += ['DELETE FROM `%s` WHERE `ID` IN (%s);' % (t, qids) for t in ('quest_template', 'quest_template_addon', 'quest_offer_reward', 'quest_request_items')]
undo_lines += ["DELETE FROM `%s` WHERE `ID` IN (%s) AND `locale` = 'zhCN';" % (t, qids) for t in ('quest_template_locale', 'quest_offer_reward_locale', 'quest_request_items_locale')]
undo_lines += ['DELETE FROM `%s` WHERE `quest` IN (%s);' % (t, qids) for t in ('creature_queststarter', 'creature_questender')]
undo_lines += ['DELETE FROM `%s` WHERE `QuestID` IN (%s);' % (t, qids) for t in ('quest_poi', 'quest_poi_points')]
undo_lines += ['UPDATE `quest_template` SET `RewardNextQuest` = 0 WHERE `ID` = 24617;']
undo = u'-- 撤销 GIL7A (停服执行，acore_world)。只删本批内容。\nSET NAMES utf8mb4;\n' + '\n'.join(undo_lines) + '\n'
# ------------------------------------------------------------------ Lua positions
lua = open(J(W, 'RebornGilneasTaldoren.lua'), encoding='utf-8').read()
L_ = where[37783]
land = None
for k in range(16):
    x, y = L_[0] + 7 * math.cos(k * math.pi / 8), L_[1] + 7 * math.sin(k * math.pi / 8)
    h = floor((x, y, L_[2]), 1.0)
    if h is not None and all(math.hypot(x - s_['x'], y - s_['y']) > 3 for s_ in spawns):
        land = (x, y, h + 0.2, math.atan2(L_[1] - y, L_[0] - x) % (2 * math.pi))
        break
assert land
decks = {'--LIVERY--': '%.2f, %.2f, %.2f, %.3f' % land}
for k, v in decks.items():
    assert lua.count(k) == 1, k
    lua = lua.replace(k, v)
os.makedirs(J(W, 'sql'), exist_ok=True)
open(J(W, 'sql', 'RebornGilneasTaldoren.lua'), 'w', encoding='utf-8', newline='\n').write(lua)
# ------------------------------------------------------------------ offline run: batches 1 to 4, then this batch twice, then undo
ALL = sorted(set(COLS) | {'creature_loot_template'})
db = sqlite3.connect(':memory:')
for t, cols in COLS.items():
    db.execute('create table `%s` (%s)' % (t, ', '.join('`%s` default 0' % c for c in cols)))
db.execute('create table creature_loot_template (Entry, Item, Reference, Chance, QuestRequired, LootMode, GroupId, MinCount, MaxCount, Comment)')
db.execute('create unique index one_model on creature_model_info (DisplayID)')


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
        s = s.replace('INSERT IGNORE INTO', 'INSERT OR IGNORE INTO')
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
    if t not in ('quest_template',):
        assert set(before[t]) <= set(once[t]), ('earlier rows changed', t)
assert len(set(before['quest_template']) - set(once['quest_template'])) == 1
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


done = {24617}
assert available(24627, done) and available(24628, done) and not available(24646, done) and not available(24575, done)
for i in QUESTS:
    assert available(i, done), (i, sorted(done))
    giver = [e for (e,) in db.execute('select id from creature_queststarter where quest=?', (i,))]
    taker = [e for (e,) in db.execute('select id from creature_questender where quest=?', (i,))]
    for who in (giver, taker):
        assert len(who) == 1 and db.execute('select count(*) from creature where id1=?', (who[0],)).fetchone()[0] >= 1 and db.execute('select npcflag from creature_template where entry=?', (who[0],)).fetchone()[0] & 2, (i, who)
    for e, n in zip(*[iter(db.execute('select RequiredNpcOrGo1, RequiredNpcOrGoCount1, RequiredNpcOrGo2, RequiredNpcOrGoCount2, RequiredNpcOrGo3, RequiredNpcOrGoCount3 from quest_template where ID=?', (i,)).fetchone())] * 2):
        if e < 0:
            assert db.execute('select count(*) from gameobject where id=?', (-e,)).fetchone()[0] >= min(n, 6) and db.execute('select Data1 from gameobject_template where entry=?', (-e,)).fetchone()[0] == i, (i, e)
        elif e:
            assert db.execute('select count(*) from creature_template_model where CreatureID=?', (e,)).fetchone()[0] >= 1, (i, e)
            have = db.execute('select count(*) from creature where id1=?', (e,)).fetchone()[0]
            assert have >= min(n, 6), (i, e, have)
    done.add(i)
run(undo)
after = snapshot()
assert after == before, {t: (len(before[t]), len(after[t])) for t in ALL if after[t] != before[t]}
for n, text in (('01_check_gil7a.sql', check), ('02_world_gil7a_v1.sql', install), ('undo_gil7a.sql', undo)):
    open(J(W, 'sql', n), 'w', encoding='utf-8', newline='\n').write(text)
pickle.dump(dict(checks=checks, want=want, where=where, spawns=spawns, gos=gos, names=names, decks=decks), open(J(W, 'sql.pkl'), 'wb'))
print('spawns', collections.Counter(s['entry'] for s in spawns))
print('objects', collections.Counter(g[0] for g in gos), '| equipment', equip)
print('landing', decks['--LIVERY--'], '| readback', want)
