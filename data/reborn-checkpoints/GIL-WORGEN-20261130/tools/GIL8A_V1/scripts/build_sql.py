# -*- coding: utf-8 -*-
"""GIL8A world data: the last eleven quests, Gilneas City to Rut'theran Village. Offline checked in sqlite on top of
batches 1 to 7."""
import io, os, sys, re, math, glob, pickle, sqlite3, struct, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
W = r'D:\_zsdc\gil\b8'
EARLY = [J(r'D:\_zsdc\gil', 'b%d' % i) for i in range(1, 8)]
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
CODE = J(WS, 'beascendcode', 'AzerothCore-wotlk-with-PlayerBots-NPCBots')
SRV = J(WS, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend', 'Data', 'dbc')
exec(open(J(W, 'floor.py'), encoding='utf-8').read().split("if __name__ == '__main__':")[0].replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)", ''))
COLS = pickle.load(open(J(EARLY[0], 'cols.pkl'), 'rb'))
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


for t in ('smart_scripts', 'conditions', 'gameobject_questender', 'quest_template', 'quest_template_locale', 'quest_template_addon',
          'creature_template_movement', 'creature_template_spell', 'npc_spellclick_spells', 'creature_template_addon', 'creature_model_info'):
    COLS[t] = base_cols(t)
for c in ('detection_range', 'KillCredit1', 'VehicleId', 'speed_flight', 'IconName'):
    if c not in COLS['creature_template']:
        assert c in base_cols('creature_template'), c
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


FRIEND, MONSTER, SAFE = 11, 14, 35
#        entry: (level, npcflag, display)       people who never fight the player
PEOPLE = OD([
    (36616, (15, 3, 4849)), (38144, (15, 2, 712038)), (38149, (15, 2, 712033)), (38218, (15, 0, 712041)), (38465, (15, 0, 712025)), (38466, (15, 0, 712027)),
    (38467, (15, 0, 712022)), (38533, (15, 0, 9794)), (38539, (15, 3, 712034)), (38553, (15, 1, 712038)), (38611, (15, 2, 4618)), (43727, (15, 2, 4618)),
    (43749, (15, 0, 712032))])
#        entry: (level, damage, health, displays, rooted, flying, faction)
FOES = OD([
    (38331, (15, 0.7, 4.0, [31001], 0, 0, MONSTER)), (38363, (14, 0.55, 0.7, [22532, 22533, 22534], 0, 0, MONSTER)), (38287, (14, 0.4, 1.2, [23884], 1, 0, MONSTER)),
    (38420, (15, 0.7, 2.0, [24812], 0, 0, MONSTER)), (37916, (15, 0.6, 0.8, [9796, 9794, 9797], 0, 0, MONSTER)), (37938, (15, 0.6, 1.0, [4259, 4260, 4602], 0, 0, MONSTER)),
    (37921, (15, 0.5, 1.8, [27655], 1, 0, MONSTER)), (42141, (15, 0.4, 0.7, [9796, 9794, 9797], 1, 1, MONSTER))])
CREDIT = OD([(38854, (u'Battle for Gilneas City', u'吉尔尼斯城之战', 11686)), (38469, (u'Lady Sylvanas Windrunner', u'希尔瓦娜斯·风行者', 30776))])
BAT, THROWER, HIPPO = 9196501, 9196502, 9196503
#        entry: (name, zh, display, VehicleId, spells, flies, run speed, quest that allows boarding)
VEHICLES = OD([
    (BAT, (u'Captured Riding Bat', u'缴获的轰炸蝙蝠', 1566, 156, [53114], 1, 2.0, 24920)),
    (THROWER, (u'Night Elven Glaive Thrower', u'暗夜精灵投刃车', 29642, 447, [66456, 67195], 0, 1.6, 24681)),
    (HIPPO, (u'Night Elven Hippogryph', u'暗夜精灵角鹰兽', 479, 156, [53114], 1, 2.5, 26706))])
MEMENTO, OFFERING, SHIP1, SHIP2 = 9201871, 9201964, 9210082, 9210083
#        object: (type, display, name, size, data1 quest, data3 auto close, data5 used up, respawn)
OBJECTS = OD([
    (MEMENTO, (10, 49, u'Unearthed Memento 出土的纪念品', 1, 24602, 1500, 1, 30)),
    (OFFERING, (10, 7355, u'Aderic\'s Tomb 阿德里克之墓(放下祭品)', 1, 24679, 0, 0, 60)),
    (SHIP1, (5, 9151, u'Horde Gunship 部落炮艇', 1, 0, 0, 0, 120))])
QUESTS = [24904, 24902, 24903, 24920, 24678, 24602, 24679, 24680, 24681, 26706, 14434]
SHIPPED = (37783, 38029)             # templates from earlier batches that get no new template here
OWN = sorted(set(PEOPLE) | set(FOES) | set(CREDIT) | set(VEHICLES))
entries = ', '.join(map(str, OWN))
qids = ', '.join(map(str, QUESTS))
foes = ', '.join(map(str, sorted(FOES)))
goes = ', '.join(map(str, sorted(OBJECTS)))
early_files = [p for b in EARLY for p in sorted(glob.glob(J(b, 'sql', '02_world_*.sql')))]
assert len(early_files) == 7, early_files
earlier = ''.join(open(p, encoding='utf-8').read() for p in early_files)
for t, ids in (('creature_template', OWN), ('quest_template', QUESTS), ('gameobject_template', list(OBJECTS))):
    assert not set(ids) & stock_ids(t), (t, set(ids) & stock_ids(t))
for e in OWN:
    assert not re.search(r'^\(%d, ' % e, earlier, re.M), ('template already shipped', e)
for e in SHIPPED:
    assert re.search(r'^\(%d, ' % e, earlier, re.M), ('expected earlier template', e)
later = [p for p in glob.glob(J(WS, '000Ascendupdate', '*', '*', '*', '*.sql')) if 'GIL8A' not in p]
for p in later:
    s = open(p, encoding='utf-8', errors='replace').read()
    assert not [e for e in list(OBJECTS) + list(VEHICLES) if str(e) in s], p


def sdbc(name):
    d = open(J(SRV, name), 'rb').read()
    _, n, nf, rs, ss = struct.unpack_from('<4sIIII', d)
    return {struct.unpack_from('<I', d, 20 + i * rs)[0] for i in range(n)}


all_displays = {v[2] for v in PEOPLE.values()} | {d for v in FOES.values() for d in v[3]} | {v[2] for v in CREDIT.values()} | {v[2] for v in VEHICLES.values()}
assert all_displays <= sdbc('CreatureDisplayInfo.dbc'), all_displays - sdbc('CreatureDisplayInfo.dbc')
assert {v[1] for v in OBJECTS.values()} <= sdbc('GameObjectDisplayInfo.dbc')
assert {53114, 53112, 66456, 67195, 46598, 130} <= sdbc('Spell.dbc') and {v[3] for v in VEHICLES.values()} <= sdbc('Vehicle.dbc')
info = base('creature_model_info')
NEW_INFO = {31001: (4.89152, 5.0)}      # no size record in the base database: retail values
for d in sorted(all_displays - set(NEW_INFO)):
    assert (d >= 712000 and re.search(r'\(%d, ' % d, earlier)) or re.search(r'^\s*\(%d,' % d, info, re.M), ('no model info', d)
names = {e: ('%s %s' % (unq(ce[str(e)]['name']), cn.get(str(e), ''))).strip() for e in OWN if e not in CREDIT and e not in VEHICLES}
names.update({e: '%s %s' % v[:2] for e, v in CREDIT.items()})
names.update({e: '%s %s' % v[:2] for e, v in VEHICLES.items()})
sql.append('SET NAMES utf8mb4;\nSET @spawn_limit := 16777215;')
sql.append('DELETE FROM `creature_model_info` WHERE `DisplayID` IN (%s);' % ', '.join(map(str, NEW_INFO)))
insert('creature_model_info', [OD(DisplayID=d, BoundingRadius=v[0], CombatReach=v[1], Gender=2, DisplayID_Other_Gender=0) for d, v in NEW_INFO.items()])
sql.append('DELETE FROM `creature_template` WHERE `entry` IN (%s);' % entries)
rows = []
for e in OWN:
    veh = e in VEHICLES
    foe = e in FOES
    if foe:
        lvl, dmg, hp = FOES[e][:3]
        fac, npc, flags = FOES[e][6], 0, 512
    elif veh:
        lvl, dmg, hp, fac, npc, flags = 15, 1.0, 60.0, SAFE, 16777216, 0
    elif e in PEOPLE:
        lvl, npc = PEOPLE[e][:2]
        fac, flags, dmg, hp = (SAFE if e == 36616 else FRIEND), 770, 1.0, 1.0
    else:
        lvl, npc, flags, hp, fac, dmg = 15, 0, 770, 1.0, SAFE, 1.0
    kind = 9 if e == BAT else 1 if e == HIPPO else 9 if e == THROWER else int(ce[str(e)]['type']) if str(e) in ce else 10
    run = VEHICLES[e][6] if veh else 1.14286
    rows.append(OD(entry=e, name=names[e], subname='', IconName='vehichleCursor' if veh else '', minlevel=lvl, maxlevel=lvl, exp=0, faction=fac, npcflag=npc,
                   speed_walk=2.0 if veh else 1.0, speed_run=run, speed_flight=VEHICLES[e][6] if veh and VEHICLES[e][5] else 1.0, detection_range=12.0 if foe else 20.0, rank=0,
                   DamageModifier=dmg, BaseAttackTime=2000, RangeAttackTime=2000, unit_class=2 if veh and VEHICLES[e][5] else 1, unit_flags=flags, unit_flags2=2048, type=kind,
                   VehicleId=VEHICLES[e][3] if veh else 0,
                   lootid=e if foe and e not in (38287, 37921) else 0, mingold=8 if foe and e not in (38287, 37921) else 0, maxgold=22 if foe and e not in (38287, 37921) else 0,
                   AIName='', MovementType=0, HealthModifier=hp, ManaModifier=100.0 if veh else 1.0, ArmorModifier=1.0,
                   ExperienceModifier=1.0 if foe else 0.0, RegenHealth=1, flags_extra=100663296 if foe else 0, KillCredit1=0))
insert('creature_template', rows)
sql.append("DELETE FROM `creature_template_locale` WHERE `entry` IN (%s) AND `locale` = 'zhCN';" % entries)
zh_name = lambda e: CREDIT[e][1] if e in CREDIT else VEHICLES[e][1] if e in VEHICLES else cn.get(str(e)) or names[e]
insert('creature_template_locale', [OD(entry=e, locale='zhCN', Name=zh_name(e), Title='') for e in OWN])
sql.append('DELETE FROM `creature_template_model` WHERE `CreatureID` IN (%s);' % entries)
mrows = []
for e in OWN:
    shown = FOES[e][3] if e in FOES else [PEOPLE[e][2]] if e in PEOPLE else [CREDIT[e][2]] if e in CREDIT else [VEHICLES[e][2]]
    for i, d in enumerate(shown):
        mrows.append(OD(CreatureID=e, Idx=i, CreatureDisplayID=d, DisplayScale=1.0, Probability=1.0))
insert('creature_template_model', mrows)
sql.append('DELETE FROM `creature_template_movement` WHERE `CreatureId` IN (%s);' % entries)
moves = [OD(CreatureId=e, Ground=0 if v[5] else 1, Swim=1, Flight=1 if v[5] else 0, Rooted=v[4], Chase=0, Random=0) for e, v in FOES.items() if v[4] or v[5]]
moves += [OD(CreatureId=e, Ground=0 if v[5] else 1, Swim=1, Flight=1 if v[5] else 0, Rooted=0, Chase=0, Random=0) for e, v in VEHICLES.items()]
insert('creature_template_movement', moves)
sql.append('DELETE FROM `creature_template_spell` WHERE `CreatureID` IN (%s);' % entries)
insert('creature_template_spell', [OD(CreatureID=e, Index=i, Spell=s) for e, v in VEHICLES.items() for i, s in enumerate(v[4])])
vids = ', '.join(map(str, VEHICLES))
sql.append('DELETE FROM `npc_spellclick_spells` WHERE `npc_entry` IN (%s);' % vids)
insert('npc_spellclick_spells', [OD(npc_entry=e, spell_id=46598, cast_flags=1, user_type=0) for e in VEHICLES])
sql.append('DELETE FROM `conditions` WHERE `SourceTypeOrReferenceId` = 18 AND `SourceGroup` IN (%s);' % vids)
insert('conditions', [OD(SourceTypeOrReferenceId=18, SourceGroup=e, SourceEntry=46598, SourceId=0, ElseGroup=0, ConditionTypeOrReference=9, ConditionTarget=0, ConditionValue1=v[7], ConditionValue2=0,
                         ConditionValue3=0, NegativeCondition=0, ErrorType=0, ErrorTextId=0, ScriptName='', Comment='GIL8A board while the quest is open') for e, v in VEHICLES.items()])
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
insert('creature_template_addon', [OD(entry=e, path_id=0, mount=0, bytes1=0, bytes2=1, emote=0, visibilityDistanceType=3 if v[5] else 0, auras='53112' if v[5] else '') for e, v in VEHICLES.items()]
       + [OD(entry=42141, path_id=0, mount=0, bytes1=0, bytes2=1, emote=0, visibilityDistanceType=3, auras='')])
sql.append("DELETE FROM `creature_loot_template` WHERE `Entry` IN (%s) AND `Comment` = 'GIL8A foes';" % foes)
sql.append("INSERT INTO `creature_loot_template` (`Entry`, `Item`, `Reference`, `Chance`, `QuestRequired`, `LootMode`, `GroupId`, `MinCount`, `MaxCount`, `Comment`) VALUES\n%s;" % ',\n'.join(
    "(%d, %d, 0, %d, 0, 1, 0, 1, 1, 'GIL8A foes')" % (e, i, c) for e in sorted(FOES) if e not in (38287, 37921) for i, c in ((7073, 30), (7074, 25), (4541, 12), (1179, 10))))
A_ = pickle.load(open(r'D:\_zsdc\gil\retail654.pkl', 'rb'))
# ------------------------------------------------------------------ spawns
every = collections.defaultdict(dict)
for r in A_['creature']:
    every[r['id']][r['guid']] = r
pos = lambda r: (float(r['position_x']), float(r['position_y']), float(r['position_z']))


def floor(p, reach=2.0):
    """Walkable height of the connected world under a point, closest to the retail height."""
    near = [h for h, c in walk(p[0], p[1]) if c == 'M' and abs(h - p[2]) <= reach]
    return min(near, key=lambda h: abs(h - p[2])) if near else None


def place(e, x, y, z, o=None, move=0, m=MAP):
    return dict(entry=int(e), x=x, y=y, z=z, o=float(o or 0), wander=move, map=m)


spawns = []
where = {}


def one(e, phases=None, reach=3.0):
    got = sorted((r for r in every[str(e)].values() if phases is None or r['PhaseId'] in phases), key=lambda r: r['guid'])
    assert got, e
    x, y, z = pos(got[0])
    h = floor((x, y, z), reach)
    assert h is not None, ('no floor', e, x, y, z, walk(x, y))
    where[e] = (x, y, h + 0.05, float(got[0]['orientation']))
    spawns.append(place(e, x, y, h + 0.05, got[0]['orientation']))


for e, ph in ((38553, None), (38218, None), (38465, None), (38466, None), (38467, None), (38331, None), (38611, None), (38539, None), (38144, None), (38149, None), (43727, None), (43749, None), (36616, None)):
    one(e, ph)
for r in sorted(every['38420'].values(), key=lambda r: r['guid']):
    x, y, z = pos(r)
    h = floor((x, y, z))
    if h is not None:
        spawns.append(place(38420, x, y, h + 0.05, r['orientation']))


def spot(cx, cy, cz, offsets, clear=2.5, reach=1.5):
    """A free walkable spot near a point."""
    for dx, dy in offsets:
        h = floor((cx + dx, cy + dy, cz), reach)
        if h is not None and all(math.hypot(cx + dx - s['x'], cy + dy - s['y']) > clear for s in spawns if s['map'] == MAP):
            return (cx + dx, cy + dy, h + 0.15)
    raise AssertionError(('no free spot', cx, cy, cz))


ring = lambda r, n=24: [(r * math.cos(k * 2 * math.pi / n), r * math.sin(k * 2 * math.pi / n)) for k in range(n)]
face = lambda frm, to: math.atan2(to[1] - frm[1], to[0] - frm[0]) % (2 * math.pi)
# the overlook where the Banshee Queen is spied on; Tobias waits a few steps away
ov = floor((-1606.3, 1510.0, 29.6), 2.0)
assert ov is not None
OVER = (-1606.3, 1510.0, ov + 0.1, 0.81)
guide = spot(OVER[0], OVER[1], OVER[2], ring(11) + ring(9) + ring(13), reach=2.5)
spawns.append(place(38029, guide[0], guide[1], guide[2] - 0.1, face(guide, OVER)))
where[38469] = OVER[:3]
# the cathedral square scene
sq = floor((-1678.1, 1611.8, 21.5), 2.0)
SQUARE = (-1678.1, 1611.8, sq + 0.1, 5.5)
where[38854] = SQUARE[:3]
field = spot(where[38331][0] - 14, where[38331][1] - 12, where[38331][2], [(0, 0)] + ring(4) + ring(8), reach=2.5)
FIELD = field + (face(field, where[38331]),)
king = spot(where[38539][0], where[38539][1], where[38539][2], ring(5) + ring(7))
KING = king + (face(king, where[38539]),)
harbor = spot(where[43727][0], where[43727][1], where[43727][2], ring(6) + ring(8))
HARBOR = harbor + (face(harbor, where[43727]),)
# vehicles
for k in range(3):
    s_ = spot(where[38539][0], where[38539][1], where[38539][2], ring(10 + 2 * k) + ring(14), clear=4, reach=2.5)
    spawns.append(place(BAT, s_[0], s_[1], s_[2], face(where[38539], s_)))
    where.setdefault(BAT, s_)
for r in sorted(every['38150'].values(), key=lambda r: r['guid']):
    x, y, z = pos(r)
    h = floor((x, y, z))
    if h is not None and sum(1 for s in spawns if s['entry'] == THROWER) < 4:
        spawns.append(place(THROWER, x, y, h + 0.1, r['orientation']))
        where.setdefault(THROWER, (x, y, h))
assert sum(1 for s in spawns if s['entry'] == THROWER) >= 3
for k in range(3):
    s_ = spot(where[43749][0], where[43749][1], where[43749][2], ring(7 + 2 * k) + ring(11) + ring(13), clear=3.5, reach=2.0)
    spawns.append(place(HIPPO, s_[0], s_[1], s_[2], 1.6))
    where.setdefault(HIPPO, s_)


def thin(e, phase, gap, at_least, at_most, wander=0):
    out = []
    for r in sorted((r for r in every[str(e)].values() if r['PhaseId'] == phase), key=lambda r: r['guid']):
        x, y, z = pos(r)
        h = floor((x, y, z))
        if h is None or any(math.hypot(x - o['x'], y - o['y']) < gap for o in out):
            continue
        out.append(place(e, x, y, h + 0.05, r['orientation'], wander))
        if len(out) == at_most:
            break
    assert len(out) >= at_least, (e, len(out))
    return out


spawns += thin(38363, '40402', 13, 45, 70, wander=3) + thin(38287, '40402', 28, 7, 10)
spawns += thin(37916, '40404', 14, 45, 60, wander=3) + thin(37938, '40404', 14, 8, 10, wander=3) + thin(37921, '40404', 20, 5, 6)
grunts = sorted((r for r in every['42141'].values() if r['PhaseId'] == '40405'), key=lambda r: r['guid'])
assert len(grunts) >= 8
spawns += [place(42141, *pos(r), o=r['orientation']) for r in grunts]
dock_nw = place(36616, 8700.9, 945.3, 13.60, 6.11, 0, 1)
spawns.append(dock_nw)
# ------------------------------------------------------------------ objects
G = collections.defaultdict(dict)
for r in A_['gameobject']:
    G[r['id']][r['guid']] = r
gos = []
for r in sorted(G['201871'].values(), key=lambda r: r['guid']):
    x, y, z = pos(r)
    h = floor((x, y, z))
    if h is not None and all(math.hypot(x - g[1], y - g[2]) > 5 for g in gos):
        gos.append((MEMENTO, x, y, h, float(r['orientation'])))
assert len(gos) >= 6, len(gos)
where[MEMENTO] = gos[0][1:4]
tx, ty, tz = -1649.5, 1903.5, 31.4
th = floor((tx, ty, tz), 2.0)
assert th is not None, walk(tx, ty)
gos.append((OFFERING, tx, ty, th, 0.42))
where[OFFERING] = (tx, ty, th)
for r in sorted(G['210082'].values(), key=lambda r: r['guid']):
    x, y, z = pos(r)
    gos.append((SHIP1, x, y, z, float(r['orientation'])))
assert sum(1 for g in gos if g[0] == SHIP1) >= 1
where[SHIP1] = next(g[1:4] for g in gos if g[0] == SHIP1 and math.hypot(g[1] + 1369, g[2] - 3332) < 20)
mine_ = "`Comment` LIKE 'GIL8A %'"
sql.append("DELETE FROM `creature` WHERE `map` IN (1, %d) AND %s;" % (MAP, mine_))
sql.append('SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;')
sql.append("SELECT IF(@g + %d + 10000 < @spawn_limit, 'guid base OK', 'ABORT: no guid room') AS guid_check;" % len(spawns))
srows = []
for n, s in enumerate(sorted(spawns, key=lambda s: (s['entry'], s['x'])), 1):
    e = s['entry']
    respawn = 20 if e in (38331, 42141) else 30 if e in FOES or e in VEHICLES else 120
    srows.append("(@g + %d, %d, %d, 1, 1, %d, %.3f, %.3f, %.3f, %.4f, %d, %d, %d, 'GIL8A %d')" % (
        n, e, s['map'], 1 if e in equip else 0, s['x'], s['y'], s['z'], s['o'], respawn, int(s['wander']), 1 if s['wander'] >= 1 else 0, e))
sql.append('INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`) VALUES\n%s;' % ',\n'.join(srows))
sql.append("DELETE FROM `gameobject` WHERE `map` = %d AND %s;" % (MAP, mine_))
sql.append('DELETE FROM `gameobject_template` WHERE `entry` IN (%s);' % goes)
sql.append("INSERT INTO `gameobject_template` (`entry`, `type`, `displayId`, `name`, `IconName`, `castBarCaption`, `size`, `Data0`, `Data1`, `Data2`, `Data3`, `Data4`, `Data5`, `Data6`, `Data7`, `Data8`) VALUES\n%s;" % ',\n'.join(
    "(%d, %d, %d, %s, '', '', %d, 0, %d, 0, %d, 0, %d, 0, 0, 0)" % (e, v[0], v[1], q(v[2]), v[3], v[4], v[5], v[6]) for e, v in OBJECTS.items()))
sql.append('SELECT COALESCE(MAX(`guid`), 0) INTO @o FROM `gameobject` WHERE `guid` < @spawn_limit;')
gorows = ["(@o + %d, %d, %d, 1, 1, %.3f, %.3f, %.3f, %.4f, 0.00000, 0.00000, %.5f, %.5f, %d, 255, 1, 'GIL8A %d')" % (n, e, MAP, x, y, z, o, math.sin(o / 2), math.cos(o / 2), OBJECTS[e][7], e)
          for n, (e, x, y, z, o) in enumerate(gos, 1)]
sql.append('INSERT INTO `gameobject` (`guid`, `id`, `map`, `spawnMask`, `phaseMask`, `position_x`, `position_y`, `position_z`, `orientation`, `rotation0`, `rotation1`, `rotation2`, `rotation3`, `spawntimesecs`, `animprogress`, `state`, `Comment`) VALUES\n%s;' % ',\n'.join(gorows))
# ------------------------------------------------------------------ quests
qt = {r['ID']: r for r in T['quest_template']}
rw = {r['ID']: unq(r['RewardText']) for r in T['quest_offer_reward']}
rq = {r['ID']: unq(r['CompletionText']) for r in T['quest_request_items']}
TEXT = pickle.load(open(J(W, 'texts.pkl'), 'rb'))
#        quest: giver, taker, next popup, previous, level, money, objectives
PLAN = OD([
    (24904, (37783, 38611, 24902, 24675, 15, 500, [(38331, 1), (38854, 1)])), (24902, (38611, 38611, 24903, 24904, 15, 300, [(38469, 1)])),
    (24903, (38611, 38539, 24920, 24902, 15, 150, [])), (24920, (38539, 38539, 24678, 24903, 15, 350, [(38287, 4), (38363, 25)])),
    (24678, (38539, 38144, 24602, 24920, 15, 200, [])), (24602, (38144, 38144, 24679, 24678, 15, 250, [(-MEMENTO, 5)])),
    (24679, (38144, 38144, 24680, 24602, 15, 250, [(-OFFERING, 1)])), (24680, (38144, 38149, 24681, 24679, 15, 100, [])),
    (24681, (38149, 38149, 0, 24680, 15, 400, [(37916, 25), (37938, 5), (37921, 3)])), (26706, (43727, 43727, 0, 24681, 15, 600, [(42141, 5)])),
    (14434, (36616, 36616, 0, 26706, 15, 100, []))])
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
    assert len(t['obj']) == len(objs), i
    row = OD(ID=i, QuestType=2, QuestLevel=level, MinLevel=1, QuestSortID=4714, RewardNextQuest=nxt, RewardXPDifficulty=int(r['RewardXPDifficulty']) or 1, RewardMoney=money, Flags=0, AllowableRaces=0,
             LogTitle='%s %s' % (en_title, t['title']), LogDescription=t['log'], QuestDescription=t['desc'] + ('$B$B' + en_desc if en_desc else ''), QuestCompletionLog='')
    lrow = OD(ID=i, locale='zhCN', Title=t['title'], Details=t['desc'], Objectives=t['log'])
    for k in range(1, 4):
        o = objs[k - 1] if k <= len(objs) else (0, 0)
        text = t['obj'][k - 1] if k <= len(objs) else ''
        row['RequiredNpcOrGo%d' % k], row['RequiredNpcOrGoCount%d' % k], row['ObjectiveText%d' % k] = o[0], o[1], text
        lrow['ObjectiveText%d' % k] = text
    qrows.append(row)
    lrows.append(lrow)
    orw.append(OD(ID=i, Emote1=1, RewardText=t['reward'] + ('$B$B' + rw[str(i)] if rw.get(str(i)) else '')))
    orwz.append(OD(ID=i, locale='zhCN', RewardText=t['reward']))
    if t.get('request'):
        req.append(OD(ID=i, EmoteOnComplete=0, EmoteOnIncomplete=0, CompletionText=t['request'] + ('$B$B' + rq[str(i)] if rq.get(str(i)) else '')))
        reqz.append(OD(ID=i, locale='zhCN', CompletionText=t['request']))
insert('quest_template', qrows)
insert('quest_template_addon', [OD(ID=i, PrevQuestID=p[3], NextQuestID=0, ExclusiveGroup=0) for i, p in PLAN.items()])
sql.append('UPDATE `quest_template` SET `RewardNextQuest` = 24904 WHERE `ID` = 24675;')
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
where[37783] = (-1369.1, 1209.9, 35.7)
spots_ = collections.defaultdict(list)
for s in spawns:
    if s['map'] == MAP:
        spots_[s['entry']].append((s['x'], s['y']))
for e, x, y, z, o in gos:
    if e != SHIP1:
        spots_[-e].append((x, y))
spots_[38854] = [SQUARE[:2]]
spots_[38469] = [OVER[:2]]
box = lambda p: sorted({(round(min(a for a, _ in p)), round(min(b for _, b in p))), (round(max(a for a, _ in p)), round(min(b for _, b in p))),
                        (round(max(a for a, _ in p)), round(max(b for _, b in p))), (round(min(a for a, _ in p)), round(max(b for _, b in p)))},
                       key=lambda c: math.atan2(c[1] - sum(b for _, b in p) / len(p), c[0] - sum(a for a, _ in p) / len(p)))
in_city = lambda pts: all(-1900 <= x <= -1306 and 1044 <= y <= 1933 for x, y in pts)
sql.append('DELETE FROM `quest_poi` WHERE `QuestID` IN (%s);' % qids)
sql.append('DELETE FROM `quest_poi_points` WHERE `QuestID` IN (%s);' % qids)
poi, pts = [], []
for i, p in PLAN.items():
    marks = [(-1, MAP, [tuple(map(round, where[p[1]][:2]))])]
    if i == 14434:
        marks = [(-1, 1, [(8701, 945)])]
    for k, (e, n) in enumerate(p[6]):
        assert spots_[e], (i, e)
        marks.append((k, MAP, box(spots_[e])))
    for k, (obj, m, h) in enumerate(marks):
        area = 41 if m == 1 else 20431 if in_city(h) else 20430
        poi.append(OD(QuestID=i, id=k, ObjectiveIndex=obj, MapID=m, WorldMapAreaId=area, Floor=0, Priority=0, Flags=1))
        pts += [OD(QuestID=i, Idx1=k, Idx2=n, X=x, Y=y) for n, (x, y) in enumerate(h)]
insert('quest_poi', poi)
insert('quest_poi_points', pts)
checks = [('creature_template', '`entry` IN (%s)' % entries, len(OWN)), ('creature', mine_, len(srows)), ('creature_template_model', '`CreatureID` IN (%s)' % entries, len(mrows)),
          ('npc_spellclick_spells', '`npc_entry` IN (%s)' % vids, len(VEHICLES)),
          ('gameobject_template', '`entry` IN (%s)' % goes, len(OBJECTS)), ('gameobject', mine_, len(gorows)), ('quest_template', '`ID` IN (%s)' % qids, len(QUESTS)),
          ('quest_template_addon', '`ID` IN (%s) AND `PrevQuestID` > 0' % qids, len(QUESTS)),
          ('creature_queststarter', '`quest` IN (%s)' % qids, len(starts)), ('creature_questender', '`quest` IN (%s)' % qids, len(ends)), ('quest_poi', '`QuestID` IN (%s)' % qids, len(poi))]
sql.append('SELECT ' + ',\n       '.join('(SELECT COUNT(*) FROM `%s` WHERE %s) AS %s_must_be_%d' % (t, w, t, n) for t, w, n in checks) + ';')
install = u'-- GIL8A V1 (Claude) - 吉尔尼斯第八批(收尾)：吉尔尼斯城之战到鲁瑟兰村 11 个任务。前提：GIL7A V1 已装。先跑 01 检查，停 worldserver 后执行本文件(acore_world)。可重复执行。\n' + '\n'.join(sql) + '\n'
ours = ', '.join(q(names[e]) for e in OWN)
titles = ', '.join(q(r['LogTitle']) for r in qrows)
objnames = ', '.join(q(v[2]) for v in OBJECTS.values())
check = u'''-- GIL8A V1 安装前检查(只读，acore_world)。最后一行应为 0、0、0、1、1。不符就先别安装，把结果发给我。
SET NAMES utf8mb4;
SELECT (SELECT COUNT(*) FROM `creature_template` WHERE `entry` IN (%s) AND `name` NOT IN (%s)) AS foreign_creatures_must_be_0,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` IN (%s) AND `LogTitle` NOT IN (%s)) AS foreign_quests_must_be_0,
       (SELECT COUNT(*) FROM `gameobject_template` WHERE `entry` IN (%s) AND `name` NOT IN (%s)) AS foreign_objects_must_be_0,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` = 24675) AS batch7_must_be_1,
       (SELECT COUNT(*) FROM `creature_template` WHERE `entry` = 37783) AS lorna_must_be_1;
''' % (entries, ours, qids, titles, goes, objnames)
undo_lines = ["DELETE FROM `creature` WHERE `map` IN (1, %d) AND %s;" % (MAP, mine_), "DELETE FROM `gameobject` WHERE `map` = %d AND %s;" % (MAP, mine_), 'DELETE FROM `gameobject_template` WHERE `entry` IN (%s);' % goes]
undo_lines += ['DELETE FROM `%s` WHERE `entry` IN (%s);' % (t, entries) for t in ('creature_template', 'creature_template_addon')]
undo_lines += ["DELETE FROM `creature_template_locale` WHERE `entry` IN (%s) AND `locale` = 'zhCN';" % entries]
undo_lines += ['DELETE FROM `%s` WHERE `CreatureID` IN (%s);' % (t, entries) for t in ('creature_template_model', 'creature_equip_template', 'creature_template_spell')]
undo_lines += ['DELETE FROM `creature_template_movement` WHERE `CreatureId` IN (%s);' % entries, 'DELETE FROM `npc_spellclick_spells` WHERE `npc_entry` IN (%s);' % vids,
               'DELETE FROM `conditions` WHERE `SourceTypeOrReferenceId` = 18 AND `SourceGroup` IN (%s);' % vids]
undo_lines += ["DELETE FROM `creature_loot_template` WHERE `Entry` IN (%s) AND `Comment` = 'GIL8A foes';" % foes]
undo_lines += ['DELETE FROM `%s` WHERE `ID` IN (%s);' % (t, qids) for t in ('quest_template', 'quest_template_addon', 'quest_offer_reward', 'quest_request_items')]
undo_lines += ["DELETE FROM `%s` WHERE `ID` IN (%s) AND `locale` = 'zhCN';" % (t, qids) for t in ('quest_template_locale', 'quest_offer_reward_locale', 'quest_request_items_locale')]
undo_lines += ['DELETE FROM `%s` WHERE `quest` IN (%s);' % (t, qids) for t in ('creature_queststarter', 'creature_questender')]
undo_lines += ['DELETE FROM `%s` WHERE `QuestID` IN (%s);' % (t, qids) for t in ('quest_poi', 'quest_poi_points')]
undo_lines += ['UPDATE `quest_template` SET `RewardNextQuest` = 0 WHERE `ID` = 24675;']
undo_lines += ['DELETE FROM `creature_model_info` WHERE `DisplayID` = %d;' % d for d in NEW_INFO]
undo = u'-- 撤销 GIL8A (停服执行，acore_world)。只删本批内容。\nSET NAMES utf8mb4;\n' + '\n'.join(undo_lines) + '\n'
# ------------------------------------------------------------------ Lua positions
lua = open(J(W, 'RebornGilneasFinale.lua'), encoding='utf-8').read()
marks_ = {'--FIELD--': FIELD, '--SQUARE--': SQUARE, '--OVERLOOK--': OVER, '--KING--': KING, '--HARBOR--': HARBOR}
for k, v in marks_.items():
    assert lua.count(k) == 1, k
    lua = lua.replace(k, '%.2f, %.2f, %.2f, %.3f' % tuple(v))
os.makedirs(J(W, 'sql'), exist_ok=True)
open(J(W, 'sql', 'RebornGilneasFinale.lua'), 'w', encoding='utf-8', newline='\n').write(lua)
# ------------------------------------------------------------------ offline run: earlier batches, then this batch twice, then undo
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
    if t != 'quest_template':
        assert set(before[t]) <= set(once[t]), ('earlier rows changed', t)
assert len(set(before['quest_template']) - set(once['quest_template'])) == 1
for t, key in (('creature', 'guid'), ('gameobject', 'guid'), ('creature_template', 'entry'), ('gameobject_template', 'entry')):
    assert not db.execute('select %s, count(*) from %s group by %s having count(*) > 1' % (key, t, key)).fetchall(), t
done = {24675}
assert not any(db.execute('select PrevQuestID from quest_template_addon where ID=?', (i,)).fetchone()[0] in done for i in QUESTS[1:])
for i in QUESTS:
    prev = db.execute('select PrevQuestID from quest_template_addon where ID=?', (i,)).fetchone()[0]
    assert prev in done, (i, prev)
    giver = [e for (e,) in db.execute('select id from creature_queststarter where quest=?', (i,))]
    taker = [e for (e,) in db.execute('select id from creature_questender where quest=?', (i,))]
    for who in (giver, taker):
        assert len(who) == 1 and db.execute('select count(*) from creature where id1=?', (who[0],)).fetchone()[0] >= 1 and db.execute('select npcflag from creature_template where entry=?', (who[0],)).fetchone()[0] & 2, (i, who)
    row = db.execute('select RequiredNpcOrGo1, RequiredNpcOrGoCount1, RequiredNpcOrGo2, RequiredNpcOrGoCount2, RequiredNpcOrGo3, RequiredNpcOrGoCount3 from quest_template where ID=?', (i,)).fetchone()
    for e, n in zip(*[iter(row)] * 2):
        if e < 0:
            assert db.execute('select count(*) from gameobject where id=?', (-e,)).fetchone()[0] >= min(n, 6) and db.execute('select Data1 from gameobject_template where entry=?', (-e,)).fetchone()[0] == i, (i, e)
        elif e:
            assert db.execute('select count(*) from creature_template_model where CreatureID=?', (e,)).fetchone()[0] >= 1, (i, e)
            if e not in CREDIT:
                have = db.execute('select count(*) from creature where id1=?', (e,)).fetchone()[0]
                assert have >= min(n, 6), (i, e, have)
    done.add(i)
run(undo)
after = snapshot()
assert after == before, {t: (len(before[t]), len(after[t])) for t in ALL if after[t] != before[t]}
for n, text in (('01_check_gil8a.sql', check), ('02_world_gil8a_v1.sql', install), ('undo_gil8a.sql', undo)):
    open(J(W, 'sql', n), 'w', encoding='utf-8', newline='\n').write(text)
pickle.dump(dict(checks=checks, want=want, where=where, spawns=spawns, gos=gos, names=names, field=FIELD, square=SQUARE, over=OVER, king=KING, harbor=HARBOR), open(J(W, 'sql.pkl'), 'wb'))
print('spawns', collections.Counter(s['entry'] for s in spawns))
print('objects', collections.Counter(g[0] for g in gos), '| equipment', equip)
for k, v in (('field', FIELD), ('square', SQUARE), ('overlook', OVER), ('king', KING), ('harbor', HARBOR)):
    print(k, [round(a, 1) for a in v])
print('where', {k: tuple(round(a, 1) for a in v[:3]) for k, v in where.items()})
print('readback', want)
