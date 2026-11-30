# -*- coding: utf-8 -*-
"""GIL2A world data: creatures, spawns, objects, quest items, the six quests, map markers. Offline checked in sqlite."""
import io, os, sys, re, math, pickle, sqlite3, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
J = os.path.join
W = r'D:\_zsdc\gil\b1'
D = pickle.load(open(J(W, 'data.pkl'), 'rb'))
A = pickle.load(open(r'D:\_zsdc\gil\retail654.pkl', 'rb'))
L = pickle.load(open(J(W, 'looks_built.pkl'), 'rb'))
COLS = pickle.load(open(J(W, 'cols.pkl'), 'rb'))
U, T = D['world'], D['quests']
MAP, OFF = 12654, 30000
unq = lambda s: '' if s in (None, 'NULL') else s.strip()[1:-1].replace("\\'", "'").replace('\\"', '"').replace('\\\\', '\\') if s.strip().startswith("'") else s.strip()
loc = lambda r: unq(r.get('locale') or r.get('Locale'))
cn = {r['entry']: unq(r['Name']) for r in U['creature_template_locale'] if loc(r) == 'zhCN'}
ce = {r['entry']: r for r in U['creature_template']}
PHASE = {'0': 1, '40364': 2, '40365': 4}
QUESTS = ['14078', '14091', '14093', '14094', '14098', '14099']
CRATE_ITEM, CLOAK, BAG = 9246896, 9255004, 9252040
# entry: faction, level, npcflag, unit_flags, DamageModifier
FRIEND, MONSTER = 11, 14
C = {4075: (31, 1, 0, 0, 1.0), 6368: (190, 1, 0, 0, 1.0), 34850: (FRIEND, 10, 3, 770, 1.0), 34851: (FRIEND, 1, 0, 770, 1.0), 34863: (FRIEND, 5, 3, 770, 1.0),
     34864: (FRIEND, 5, 0, 770, 1.0), 34884: (MONSTER, 2, 0, 512, 0.4), 34913: (FRIEND, 10, 3, 770, 1.0), 34916: (FRIEND, 5, 0, 770, 1.0), 34936: (FRIEND, 5, 3, 770, 1.0),
     35081: (FRIEND, 3, 0, 770, 1.0), 35123: (FRIEND, 3, 0, 770, 1.0), 35840: (FRIEND, 5, 3, 770, 1.0), 38468: (FRIEND, 3, 0, 770, 1.0), 39095: (FRIEND, 3, 0, 770, 1.0),
     44086: (FRIEND, 1, 0, 770, 1.0), 44426: (31, 1, 0, 0, 1.0), 50260: (35, 1, 0, 770, 1.0)}
CRITTERS = {4075, 6368, 44426}
EQUIP = {34850: (3364, 0, 2552), 34913: (3364, 0, 2552), 34864: (5305, 1984, 2551), 34916: (5305, 1984, 2551), 39095: (5305, 1984, 2551), 34936: (3364, 0, 0), 35840: (3364, 0, 0)}
spawns = [r for r in D['spawns'] if int(r['id']) in C and r['PhaseId'] in PHASE]
spawns += [r for r in A['creature'] if r['id'] == '35840']
have = {int(r['id']) for r in spawns}
assert have == set(C), (set(C) - have)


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


STOCK = {4075, 6368}                 # Rat and Cat belong to the stock world database: spawn them, never rewrite their rows
OWN = {e: v for e, v in C.items() if e not in STOCK}
entries = ', '.join(map(str, sorted(OWN)))
spawned = ', '.join(map(str, sorted(C)))
STOCKROWS = pickle.load(open(r'D:\_zsdc\gil\gate\stock.pkl', 'rb'))
names = {e: ('%s %s' % (unq(ce[str(e)]['name']), cn.get(str(e), ''))).strip() for e in C}
sql.append('SET NAMES utf8mb4;\nSET @spawn_limit := 16777215;')
# creature templates
def stock_rows(table, ids, only=None):
    """the stock rows of the base database, limited to the columns the running core has"""
    cols, rows = STOCKROWS[table]
    key = 'CreatureID' if 'CreatureID' in cols else 'entry'
    out = []
    for r in rows:
        d = dict(zip(cols, r))
        if int(d[key]) in ids and (only is None or all(d[k] == v for k, v in only.items())):
            out.append(d)
    keep = [c for c in cols if c in COLS[table]]
    return keep, out


def restore(table, key, only=None, extra=''):
    keep, rows = stock_rows(table, STOCK, only)
    assert rows, table
    ids_ = ', '.join(map(str, sorted(STOCK)))
    sql.append('DELETE FROM `%s` WHERE `%s` IN (%s)%s;' % (table, key, ids_, extra))
    sql.append('INSERT INTO `%s` (%s) VALUES\n%s;' % (table, ', '.join('`%s`' % c for c in keep), ',\n'.join('(%s)' % ', '.join(r[c] for c in keep) for r in rows)))
    return len(rows)


sql.append('-- restore the stock Rat and Cat that GIL2A V1-V3 had rewritten')
restored = {'creature_template': restore('creature_template', 'entry'),
            'creature_template_model': restore('creature_template_model', 'CreatureID'),
            'creature_template_addon': restore('creature_template_addon', 'entry'),
            'creature_template_locale': restore('creature_template_locale', 'entry', {'locale': "'zhCN'"}, " AND `locale` = 'zhCN'")}
sql.append('DELETE FROM `creature_template` WHERE `entry` IN (%s);' % entries)
rows = []
for e in sorted(OWN):
    fac, lvl, npc, flags, dmg = C[e]
    t = ce[str(e)]
    worgen = e == 34884
    rows.append(collections.OrderedDict(entry=e, name=names[e], subname='', minlevel=lvl, maxlevel=lvl, exp=0, faction=fac, npcflag=npc, speed_walk=1.0, speed_run=1.14286,
                                        rank=0, DamageModifier=dmg, BaseAttackTime=2000, RangeAttackTime=2000, unit_class=1, unit_flags=flags, unit_flags2=2048,
                                        type=int(t['type']), lootid=e if worgen else 0, mingold=2 if worgen else 0, maxgold=7 if worgen else 0, AIName='', MovementType=0,
                                        HealthModifier=0.7 if worgen else 1.0, ManaModifier=1.0, ArmorModifier=1.0, ExperienceModifier=1.0 if worgen else 0.0, RegenHealth=1, flags_extra=0))
insert('creature_template', rows)
sql.append('DELETE FROM `creature_template_locale` WHERE `entry` IN (%s) AND `locale` = \'zhCN\';' % entries)
insert('creature_template_locale', [collections.OrderedDict(entry=e, locale='zhCN', Name=cn.get(str(e), unq(ce[str(e)]['name'])), Title='') for e in sorted(OWN)])
# looks
# retail scales the model in its client tables; our display rows are 1.0, so the server applies it (hounds 0.7, crow 0.5 x 0.5)
RETAIL_SCALE = {712015: 0.7, 712016: 0.7, 712017: 0.7, 712018: 0.7, 712019: 0.25}
sql.append('DELETE FROM `creature_template_model` WHERE `CreatureID` IN (%s);' % entries)
mrows, used = [], set()
tm = collections.defaultdict(list)
for m in U['creature_template_model']:
    if int(m['CreatureID']) in C:
        tm[int(m['CreatureID'])].append(m)
for e in sorted(OWN):
    ms = sorted(tm[e], key=lambda m: int(m.get('Idx') or 0))
    if e in (39095,):
        ms = ms[:2]
    for i, m in enumerate(ms[:4]):
        d = m['CreatureDisplayID']
        new = L['made'].get(d)
        disp = new['id'] if new else int(d)
        used.add(disp)
        mrows.append(collections.OrderedDict(CreatureID=e, Idx=i, CreatureDisplayID=disp, DisplayScale=RETAIL_SCALE.get(disp, float(m.get('DisplayScale') or 1)), Probability=1.0))
insert('creature_template_model', mrows)
new_ids = {v['id']: v for v in L['made'].values()}
assert set(new_ids) <= used, set(new_ids) - used
sql.append('DELETE FROM `creature_model_info` WHERE `DisplayID` BETWEEN 712001 AND 712099;')
insert('creature_model_info', [collections.OrderedDict(DisplayID=i, BoundingRadius=v['radius'], CombatReach=v['reach'], Gender=v['gender'], DisplayID_Other_Gender=0) for i, v in sorted(new_ids.items())])
sql.append('DELETE FROM `creature_equip_template` WHERE `CreatureID` IN (%s);' % entries)
insert('creature_equip_template', [collections.OrderedDict(CreatureID=e, ID=1, ItemID1=a, ItemID2=b, ItemID3=c) for e, (a, b, c) in sorted(EQUIP.items())])
sql.append('DELETE FROM `creature_template_addon` WHERE `entry` IN (%s);' % entries)
# dressing the retail data carries: mounts, lying and kneeling, cosmetic auras (only spells this client and server have)
SPELLS = ('29266', '52385', '52165')            # permanent feign death, periodic cower, permanent stun look


def dress(a):
    mount, stand, emote = int(a.get('mount') or 0), int(a.get('StandState') or 0), int(a.get('emote') or 0)
    auras = ' '.join(x for x in unq(a.get('auras') or '').split() if x in SPELLS)
    stand = stand if stand in (1, 3, 7, 8) else 0
    emote = emote if 0 < emote <= 480 else 0
    return (mount, stand, emote, auras) if (mount or stand or emote or auras) else None


ta = {int(r['entry']): dress(r) for r in U.get('creature_template_addon', []) if int(r['entry']) in OWN}
insert('creature_template_addon', [collections.OrderedDict(entry=e, path_id=0, mount=v[0], bytes1=v[1], bytes2=1, emote=v[2], auras=v[3]) for e, v in sorted(ta.items()) if v])
# worgen loot: coins from the template, a few stock grey things and food
sql.append('DELETE FROM `creature_loot_template` WHERE `Entry` = 34884;')
sql.append("INSERT INTO `creature_loot_template` (`Entry`, `Item`, `Reference`, `Chance`, `QuestRequired`, `LootMode`, `GroupId`, `MinCount`, `MaxCount`, `Comment`) VALUES\n"
           "(34884, 7073, 0, 30, 0, 1, 0, 1, 1, 'GIL2A worgen'),\n(34884, 7074, 0, 25, 0, 1, 0, 1, 1, 'GIL2A worgen'),\n(34884, 4540, 0, 12, 0, 1, 0, 1, 1, 'GIL2A worgen'),\n(34884, 159, 0, 10, 0, 1, 0, 1, 1, 'GIL2A worgen');")
# spawns
sql.append("DELETE FROM `creature_addon` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = %d AND `Comment` LIKE 'GIL2A %%');" % MAP)
sql.append("DELETE FROM `creature` WHERE `map` = %d AND `Comment` LIKE 'GIL2A %%';" % MAP)
sql.append('SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;')
sql.append("SELECT IF(@g + %d + 10000 < @spawn_limit, 'guid base OK', 'ABORT: no guid room') AS guid_check;" % len(spawns))
ra = {r['guid']: r for r in U.get('creature_addon', [])}
srows, arows = [], []
for n, r in enumerate(sorted(spawns, key=lambda r: (int(r['id']), r['guid'])), 1):
    e = int(r['id'])
    dist = float(r.get('wander_distance') or r.get('spawndist') or 0)
    mt = int(r.get('MovementType') or 0)
    move = 1 if mt == 1 and dist > 0 else 0
    wait = 45 if e == 34884 else max(30, min(300, int(float(r.get('spawntimesecs') or 120))))
    srows.append("(@g + %d, %d, %d, 1, %d, %d, %.3f, %.3f, %.3f, %.4f, %d, %s, %d, 'GIL2A %d')" % (
        n, e, MAP, PHASE.get(r['PhaseId'], 1), 1 if e in EQUIP else 0, float(r['position_x']), float(r['position_y']), float(r['position_z']), float(r['orientation']), wait, q(dist if move else 0.0), move, e))
    a = ra.get(r['guid'])
    v = dress(a) if a else None                 # a spawn row replaces the template row, as in retail
    if v:
        arows.append("(@g + %d, 0, %d, %d, 1, %d, %s)" % (n, v[0], v[1], v[2], q(v[3])))
sql.append('INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`) VALUES\n%s;' % ',\n'.join(srows))
if arows:
    sql.append('INSERT INTO `creature_addon` (`guid`, `path_id`, `mount`, `bytes1`, `bytes2`, `emote`, `auras`) VALUES\n%s;' % ',\n'.join(arows))
# objects
GO = {195306: ('Supply Crate 补给品箱', 3, 336, '', [43, 195306, 0, 1, 0, 0, 0, 0, 14094]),
      195327: ('Merchant Square Door 商人广场房门', 10, L['door'], 'Interact', [0, 14098, 0, 15000, 0, 0, 0, 0, 0]),
      202591: ('Mailbox 邮箱', 19, L['mail'], '', [0] * 9)}
GATES = {195581: ('Gilneas City Gate 吉尔尼斯城门(北)', 712003, (-1403.0, 1450.0)), 195578: ('Gilneas City Gate 吉尔尼斯城门(东)', 712002, (-1429.6, 1342.8))}
GATE_SIZE = {195581: 0.6, 195578: 0.89}          # retail gameobject_template.size
for e, (n, disp, _) in GATES.items():
    GO[e] = (n, 5, disp, '', [0] * 9)
gate_rows = []
for e, (_, _, at) in GATES.items():
    near_ = [r for r in A['gameobject'] if r['id'] == str(e) and math.hypot(float(r['position_x']) - at[0], float(r['position_y']) - at[1]) < 3]
    assert near_, e
    gate_rows.append(near_[0])
gids = ', '.join(map(str, GO))
sql.append('DELETE FROM `gameobject_template` WHERE `entry` IN (%s);' % gids)
insert('gameobject_template', [collections.OrderedDict([('entry', e), ('type', t), ('displayId', d), ('name', n), ('IconName', icon), ('castBarCaption', ''), ('size', GATE_SIZE.get(e, 1.0))] + [('Data%d' % i, v) for i, v in enumerate(data)])
                               for e, (n, t, d, icon, data) in GO.items()])
sql.append('DELETE FROM `gameobject_loot_template` WHERE `Entry` = 195306;')
sql.append("INSERT INTO `gameobject_loot_template` (`Entry`, `Item`, `Reference`, `Chance`, `QuestRequired`, `LootMode`, `GroupId`, `MinCount`, `MaxCount`, `Comment`) VALUES (195306, %d, 0, 100, 1, 1, 0, 1, 1, 'GIL2A supplies');" % CRATE_ITEM)
objs = [r for r in D['objects'] if int(r['id']) in GO and int(r['id']) not in GATES and r['PhaseId'] == '0'] + gate_rows
sql.append("DELETE FROM `gameobject` WHERE `map` = %d AND `Comment` LIKE 'GIL2A %%';" % MAP)
sql.append('SELECT COALESCE(MAX(`guid`), 0) INTO @o FROM `gameobject` WHERE `guid` < @spawn_limit;')
orows = []
for n, r in enumerate(sorted(objs, key=lambda r: (int(r['id']), r['guid'])), 1):
    e = int(r['id'])
    rot = [float(r.get('rotation%d' % i) or 0) for i in range(4)]
    o = float(r['orientation'])
    if not any(rot):
        rot = [0, 0, math.sin(o / 2), math.cos(o / 2)]
    orows.append("(@o + %d, %d, %d, 1, 1, %.3f, %.3f, %.3f, %.4f, %.5f, %.5f, %.5f, %.5f, %d, 255, 1, 'GIL2A %d')" % (
        n, e, MAP, float(r['position_x']), float(r['position_y']), float(r['position_z']), o, rot[0], rot[1], rot[2], rot[3], 30 if e == 195306 else 120, e))
sql.append('INSERT INTO `gameobject` (`guid`, `id`, `map`, `spawnMask`, `phaseMask`, `position_x`, `position_y`, `position_z`, `orientation`, `rotation0`, `rotation1`, `rotation2`, `rotation3`, `spawntimesecs`, `animprogress`, `state`, `Comment`) VALUES\n%s;' % ',\n'.join(orows))
# items
items = '%d, %d, %d' % (CRATE_ITEM, CLOAK, BAG)
sql.append('DELETE FROM `item_template` WHERE `entry` IN (%s);' % items)
base = lambda **kw: collections.OrderedDict([('entry', 0), ('class', 0), ('subclass', 0), ('name', ''), ('displayid', 0), ('Quality', 1), ('Flags', 0), ('BuyCount', 1), ('BuyPrice', 0), ('SellPrice', 0), ('InventoryType', 0),
                                             ('AllowableClass', -1), ('AllowableRace', -1), ('ItemLevel', 1), ('RequiredLevel', 0), ('maxcount', 0), ('stackable', 1), ('ContainerSlots', 0), ('armor', 0), ('bonding', 1),
                                             ('description', ''), ('Material', 0), ('sheath', 0), ('BagFamily', 0)], **{})


def item(**kw):
    r = base()
    for k, v in kw.items():
        r['class' if k == 'cls' else k] = v
    return r


d = L['item_disp']
insert('item_template', [item(entry=CRATE_ITEM, cls=12, name='回收的补给品 Salvaged Supplies', displayid=d[CRATE_ITEM], stackable=20, bonding=4, Material=-1),
                         item(entry=CLOAK, cls=4, subclass=1, name='狼皮斗篷 Wolf Fur Coat', displayid=d[CLOAK], InventoryType=16, armor=4, SellPrice=5, BuyPrice=25, Material=7),
                         item(entry=BAG, cls=1, name='救援人员的背包 Salvager\'s Bag', displayid=d[BAG], InventoryType=18, ContainerSlots=6, SellPrice=250, BuyPrice=1000, Material=8)])
# quests
qt = {r['ID']: r for r in T['quest_template']}
zh = {r['ID']: r for r in T['quest_template_locale'] if loc(r) == 'zhCN'}
REWARD_ZH = {'14078': '尸体上布满了深深的爪痕。', '14091': '又是你。看来你不是遇到危险就躲起来的人。那好吧。', '14093': '没用的，$N！它们根本不肯罢休。',
             '14094': '太好了！我会让人把这些送到安全的地方。', '14098': '干得好，$N。多亏了你，许多吉尔尼斯人能活着见到明天。', '14099': '我们这边都没事。受了点惊吓……但还活着。'}
REQUEST_ZH = {'14094': '$N，补给品抢救回来了吗？'}
rw = {r['ID']: unq(r['RewardText']) for r in T['quest_offer_reward']}
rq = {r['ID']: unq(r['CompletionText']) for r in T['quest_request_items']}
OBJ = {'14093': dict(RequiredNpcOrGo1=34884, RequiredNpcOrGoCount1=6), '14094': dict(RequiredItemId1=CRATE_ITEM, RequiredItemCount1=4),
       '14098': dict(RequiredNpcOrGo1=-195327, RequiredNpcOrGoCount1=3)}
PREV = {'14078': 0, '14091': 14078, '14093': 14091, '14094': 14093, '14098': 14093, '14099': 14098}
NEXT = {'14078': 14091, '14091': 14093}
REWARD = {'14093': CLOAK, '14094': BAG}
MONEY = {'14078': 25, '14091': 25, '14093': 60, '14094': 60, '14098': 60, '14099': 25}
qids = ', '.join(QUESTS)
for t in ('quest_template', 'quest_template_addon', 'quest_offer_reward', 'quest_request_items'):
    sql.append('DELETE FROM `%s` WHERE `ID` IN (%s);' % (t, qids))
for t in ('quest_template_locale', 'quest_offer_reward_locale', 'quest_request_items_locale'):
    sql.append("DELETE FROM `%s` WHERE `ID` IN (%s) AND `locale` = 'zhCN';" % (t, qids))
qrows, lrows = [], []
for i in QUESTS:
    r, z = qt[i], zh[i]
    title = '%s %s' % (unq(r['LogTitle']), unq(z['LogTitle']))
    desc = unq(z['QuestDescription']) + '$B$B' + unq(r['QuestDescription'])
    log_ = unq(z['LogDescription'])
    row = collections.OrderedDict(ID=int(i), QuestType=2, QuestLevel=3, MinLevel=1, QuestSortID=4755, RewardNextQuest=NEXT.get(i, 0), RewardXPDifficulty=int(r['RewardXPDifficulty']),
                                  RewardMoney=MONEY[i], Flags=0, AllowableRaces=0, RewardItem1=REWARD.get(i, 0), RewardAmount1=1 if i in REWARD else 0, LogTitle=title, LogDescription=log_,
                                  QuestDescription=desc, QuestCompletionLog='', RequiredNpcOrGo1=0, RequiredNpcOrGoCount1=0, RequiredItemId1=0, RequiredItemCount1=0,
                                  ObjectiveText1='撤离商户住宅' if i == '14098' else '')
    row.update(OBJ.get(i, {}))
    qrows.append(row)
    lrows.append(collections.OrderedDict(ID=int(i), locale='zhCN', Title=unq(z['LogTitle']), Details=unq(z['QuestDescription']), Objectives=log_, ObjectiveText1='撤离商户住宅' if i == '14098' else ''))
insert('quest_template', qrows)
insert('quest_template_addon', [collections.OrderedDict(ID=int(i), PrevQuestID=PREV[i]) for i in QUESTS])
insert('quest_template_locale', lrows)
insert('quest_offer_reward', [collections.OrderedDict(ID=int(i), Emote1=1, RewardText=REWARD_ZH[i] + '$B$B' + rw[i]) for i in QUESTS])
insert('quest_offer_reward_locale', [collections.OrderedDict(ID=int(i), locale='zhCN', RewardText=REWARD_ZH[i]) for i in QUESTS])
insert('quest_request_items', [collections.OrderedDict(ID=14094, EmoteOnComplete=1, EmoteOnIncomplete=1, CompletionText=REQUEST_ZH['14094'] + '$B$B' + rq['14094'])])
insert('quest_request_items_locale', [collections.OrderedDict(ID=14094, locale='zhCN', CompletionText=REQUEST_ZH['14094'])])
STARTS = {34850: [14078], 34863: [14091], 34913: [14093, 14098, 14099], 34936: [14094]}
ENDS = {34863: [14078], 34913: [14091, 14093, 14098], 34936: [14094], 35840: [14099]}
for t, m in (('creature_queststarter', STARTS), ('creature_questender', ENDS)):
    sql.append('DELETE FROM `%s` WHERE `quest` IN (%s);' % (t, qids))
    insert(t, [collections.OrderedDict(id=e, quest=i) for e, v in m.items() for i in v])
# map markers: where to hand in, and the hull around the targets
pos = collections.defaultdict(list)
for r in spawns:
    pos[int(r['id'])].append((float(r['position_x']), float(r['position_y'])))
for r in objs:
    pos[int(r['id'])].append((float(r['position_x']), float(r['position_y'])))


def hull(p):
    p = sorted(set((round(x), round(y)) for x, y in p))
    if len(p) <= 2:
        return p
    cross = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for v in p:
        while len(lo) > 1 and cross(lo[-2], lo[-1], v) <= 0:
            lo.pop()
        lo.append(v)
    for v in reversed(p):
        while len(up) > 1 and cross(up[-2], up[-1], v) <= 0:
            up.pop()
        up.append(v)
    h = lo[:-1] + up[:-1]
    return h[::max(1, len(h) // 10)]


TARGET = {'14093': (0, 34884), '14094': (4, 195306), '14098': (0, 195327)}
sql.append('DELETE FROM `quest_poi` WHERE `QuestID` IN (%s);' % qids)
sql.append('DELETE FROM `quest_poi_points` WHERE `QuestID` IN (%s);' % qids)
poi, pts = [], []
for i in QUESTS:
    ender = next(e for e, v in ENDS.items() if int(i) in v)
    marks = [(-1, hull(pos[ender][:1]))]
    if i in TARGET:
        idx, e = TARGET[i]
        marks.append((idx, hull(pos[e])))
    for k, (obj, h) in enumerate(marks):
        poi.append(collections.OrderedDict(QuestID=int(i), id=k, ObjectiveIndex=obj, MapID=MAP, WorldMapAreaId=20431, Floor=0, Priority=0, Flags=1))
        pts += [collections.OrderedDict(QuestID=int(i), Idx1=k, Idx2=n, X=x, Y=y) for n, (x, y) in enumerate(h)]
insert('quest_poi', poi)
insert('quest_poi_points', pts)
checks = [('creature_template', "`entry` IN (%s)" % entries, len(OWN)), ('creature', "`map` = %d AND `Comment` LIKE 'GIL2A %%'" % MAP, len(srows)),
          ('creature_model_info', '`DisplayID` BETWEEN 712001 AND 712099', len(new_ids)), ('gameobject', "`map` = %d AND `Comment` LIKE 'GIL2A %%'" % MAP, len(orows)),
          ('quest_template', '`ID` IN (%s)' % qids, 6), ('creature_queststarter', '`quest` IN (%s)' % qids, sum(map(len, STARTS.values()))),
          ('creature_questender', '`quest` IN (%s)' % qids, sum(map(len, ENDS.values()))), ('item_template', '`entry` IN (%s)' % items, 3), ('quest_poi', '`QuestID` IN (%s)' % qids, len(poi)),
          ('creature_template_addon', '`entry` IN (%s)' % entries, sum(1 for v in ta.values() if v)), ('creature_addon', "`guid` IN (SELECT `guid` FROM `creature` WHERE `map` = %d AND `Comment` LIKE 'GIL2A %%')" % MAP, len(arows)),
          ('creature_template_model', '`CreatureID` IN (%s)' % ', '.join(map(str, sorted(STOCK))), restored['creature_template_model'])]
sql.append('SELECT ' + ',\n       '.join('(SELECT COUNT(*) FROM `%s` WHERE %s) AS %s_must_be_%d' % (t, w, t, n) for t, w, n in checks) + ';')
HEAD = u'-- GIL2A V1 (Claude) - 吉尔尼斯第一批：商人广场开场 6 个任务。先跑 01 检查(两项都应为 0)，停 worldserver 后执行本文件(acore_world)，再启动。可重复执行。\n'
install = HEAD + '\n'.join(sql) + '\n'
ours = ', '.join(q(names[e]) for e in sorted(OWN))
titles = ', '.join(q(r['LogTitle']) for r in qrows)
check = u'''-- GIL2A V1 安装前检查(只读，acore_world)。两项都应为 0；不为 0 说明编号已被别的内容占用，先别安装，把结果发给我。
SET NAMES utf8mb4;
SELECT `entry`, `name` FROM `creature_template` WHERE `entry` IN (%s) AND `name` NOT IN (%s);
SELECT `ID`, `LogTitle` FROM `quest_template` WHERE `ID` IN (%s) AND `LogTitle` NOT IN (%s);
SELECT (SELECT COUNT(*) FROM `creature_template` WHERE `entry` IN (%s) AND `name` NOT IN (%s)) AS foreign_creatures_must_be_0,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` IN (%s) AND `LogTitle` NOT IN (%s)) AS foreign_quests_must_be_0,
       (SELECT COUNT(*) FROM `gameobject_template` WHERE `entry` IN (%s) AND `name` NOT IN (%s)) AS foreign_objects_must_be_0;
''' % (entries, ours, qids, titles, entries, ours, qids, titles, gids, ', '.join(q(v[0]) for v in GO.values()))
check = check.replace(u'两项都应为 0', u'最后一行三项都应为 0')
undo = u'''-- 撤销 GIL2A (停服执行，acore_world)。注意：只在安装前检查三项为 0 时使用。
DELETE FROM `creature_addon` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = %(m)d AND `Comment` LIKE 'GIL2A %%');
DELETE FROM `creature` WHERE `map` = %(m)d AND `Comment` LIKE 'GIL2A %%';
DELETE FROM `gameobject` WHERE `map` = %(m)d AND `Comment` LIKE 'GIL2A %%';
DELETE FROM `creature_template` WHERE `entry` IN (%(e)s);
DELETE FROM `creature_template_locale` WHERE `entry` IN (%(e)s) AND `locale` = 'zhCN';
DELETE FROM `creature_template_model` WHERE `CreatureID` IN (%(e)s);
DELETE FROM `creature_template_addon` WHERE `entry` IN (%(e)s);
DELETE FROM `creature_equip_template` WHERE `CreatureID` IN (%(e)s);
DELETE FROM `creature_model_info` WHERE `DisplayID` BETWEEN 712001 AND 712099;
DELETE FROM `creature_loot_template` WHERE `Entry` = 34884 AND `Comment` = 'GIL2A worgen';
DELETE FROM `gameobject_template` WHERE `entry` IN (%(g)s);
DELETE FROM `gameobject_loot_template` WHERE `Entry` = 195306 AND `Comment` = 'GIL2A supplies';
DELETE FROM `item_template` WHERE `entry` IN (%(i)s);
DELETE FROM `quest_template` WHERE `ID` IN (%(q)s);
DELETE FROM `quest_template_addon` WHERE `ID` IN (%(q)s);
DELETE FROM `quest_template_locale` WHERE `ID` IN (%(q)s) AND `locale` = 'zhCN';
DELETE FROM `quest_offer_reward` WHERE `ID` IN (%(q)s);
DELETE FROM `quest_offer_reward_locale` WHERE `ID` IN (%(q)s) AND `locale` = 'zhCN';
DELETE FROM `quest_request_items` WHERE `ID` IN (%(q)s);
DELETE FROM `quest_request_items_locale` WHERE `ID` IN (%(q)s) AND `locale` = 'zhCN';
DELETE FROM `creature_queststarter` WHERE `quest` IN (%(q)s);
DELETE FROM `creature_questender` WHERE `quest` IN (%(q)s);
DELETE FROM `quest_poi` WHERE `QuestID` IN (%(q)s);
DELETE FROM `quest_poi_points` WHERE `QuestID` IN (%(q)s);
''' % dict(m=MAP, e=entries, g=gids, i=items, q=qids)
# ------------------------------------------------------------------ offline run in sqlite, twice
db = sqlite3.connect(':memory:')
for t, cols in COLS.items():
    db.execute('create table `%s` (%s)' % (t, ', '.join('`%s`' % c for c in cols)))
db.execute('create table creature_loot_template (Entry, Item, Reference, Chance, QuestRequired, LootMode, GroupId, MinCount, MaxCount, Comment)')


def statements(text):
    body = '\n'.join(l for l in text.splitlines() if not l.startswith('--'))
    out, cur, inq = [], '', False
    i = 0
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
        if s.startswith("SELECT IF("):
            continue
        for k in ('@spawn_limit', '@g', '@o'):
            s = re.sub(re.escape(k) + r'\b', str(var[k]), s)
        s = re.sub(r"'((?:[^'\\]|\\.|'')*)'", lambda m: "'" + m.group(1).replace("\\'", "''").replace('\\\\', '\\') + "'", s)
        last = db.execute(s).fetchall()
    return last


first = run(install)
second = run(install)
assert first == second and list(first[0]) == [c[2] for c in checks], (first, second, [c[2] for c in checks])
assert run(check)[0] == (0, 0, 0)
bad = db.execute('select CreatureDisplayID from creature_template_model where CreatureDisplayID >= 712000 and CreatureDisplayID not in (select DisplayID from creature_model_info)').fetchall()
assert not bad
for i in QUESTS:
    assert db.execute('select count(*) from creature_queststarter where quest=?', (int(i),)).fetchone()[0] >= 1 and db.execute('select count(*) from creature_questender where quest=?', (int(i),)).fetchone()[0] >= 1
    for t in ('creature_queststarter', 'creature_questender'):
        for (e,) in db.execute('select id from %s where quest=?' % t, (int(i),)):
            assert db.execute('select count(*) from creature where id1=?', (e,)).fetchone()[0] >= 1, (i, e)
run(undo)
left = {t: db.execute('select count(*) from `%s`' % t).fetchone()[0] for t in list(COLS) + ['creature_loot_template'] if t != 'game_tele'}
assert {t: n for t, n in left.items() if n} == restored, ('undo must leave exactly the restored stock rows', left)
# damaged database: stock rat/cat rewritten by V3, then the new script puts them back
db2 = sqlite3.connect(':memory:')
for t, cols in COLS.items():
    db2.execute('create table `%s` (%s)' % (t, ', '.join('`%s`' % c for c in cols)))
db2.execute('create table creature_loot_template (Entry, Item, Reference, Chance, QuestRequired, LootMode, GroupId, MinCount, MaxCount, Comment)')
keep_db, db = db, db2
v3 = open(r'D:\_zsdc\gil\b1\sql\v3_installed.sql', encoding='utf-8').read()
run(v3)
assert db.execute('select name, faction from creature_template where entry = 4075').fetchone() == ('Rat 老鼠', 31)
run(install)
cat = db.execute('select name, faction, HealthModifier, MovementType from creature_template where entry = 6368').fetchone()
assert cat == ('Cat', 188, 0.01, 1), cat
assert db.execute('select name from creature_template where entry = 4075').fetchone()[0] == 'Rat'
assert [r[0] for r in db.execute('select CreatureDisplayID from creature_template_model where CreatureID = 6368 order by Idx')] == [5555, 5556, 5585, 5586]
assert db.execute('select count(*) from creature_template_addon where entry in (4075, 6368)').fetchone()[0] == 2
assert sorted(set(db.execute('select CreatureDisplayID, DisplayScale from creature_template_model where CreatureDisplayID between 712015 and 712019').fetchall())) == [(712015, 0.7), (712016, 0.7), (712017, 0.7), (712018, 0.7), (712019, 0.25)]
assert db.execute('select entry, size from gameobject_template where entry in (195578, 195581) order by entry').fetchall() == [(195578, 0.89), (195581, 0.6)]
db = keep_db
print('repair of a V3 database checked')
os.makedirs(J(W, 'sql'), exist_ok=True)
for n, text in (('01_check_gil2a.sql', check), ('02_world_gil2a_v1.sql', install), ('undo_gil2a.sql', undo)):
    open(J(W, 'sql', n), 'w', encoding='utf-8', newline='\n').write(text)
pickle.dump(dict(checks=checks, spawns=len(srows), objects=len(orows), creatures=len(C), names=names, addon=len(arows),
                 phases=collections.Counter(PHASE.get(r['PhaseId'], 1) for r in spawns), kinds=collections.Counter(int(r['id']) for r in spawns)), open(J(W, 'sql.pkl'), 'wb'))
print('creatures', len(C), 'spawns', len(srows), dict(collections.Counter(PHASE.get(r['PhaseId'], 1) for r in spawns)), 'objects', len(orows), 'addon rows', len(arows))
print('readback', ', '.join('%s=%d' % (t, n) for t, _, n in checks))
print('worgen', sum(int(r['id']) == 34884 for r in spawns), 'crates', sum(int(r['id']) == 195306 for r in objs), 'doors', sum(int(r['id']) == 195327 for r in objs))
print('SQL offline checks passed (install twice, pre-check zero, undo clean)')
