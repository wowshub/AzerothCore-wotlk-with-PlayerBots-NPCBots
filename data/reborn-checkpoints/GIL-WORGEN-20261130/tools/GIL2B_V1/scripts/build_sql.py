# -*- coding: utf-8 -*-
"""GIL2B world data: the Military District, seven class chains (21 quests), one quest for every other class, practice credit.
Offline checked in sqlite on top of the installed batch 1."""
import io, os, sys, re, math, pickle, sqlite3, struct, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
J = os.path.join
W = r'D:\_zsdc\gil\b2'
B1 = r'D:\_zsdc\gil\b1'
CODE = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendcode\AzerothCore-wotlk-with-PlayerBots-NPCBots'
SRV = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend\Data\dbc'
D = pickle.load(open(J(W, 'data.pkl'), 'rb'))
L1 = pickle.load(open(J(B1, 'looks_built.pkl'), 'rb'))['made']
L2 = pickle.load(open(J(W, 'looks_built.pkl'), 'rb'))['made']
COLS = pickle.load(open(J(B1, 'cols.pkl'), 'rb'))
for t in ('smart_scripts',):
    s_ = open(J(CODE, 'data', 'sql', 'base', 'db_world', t + '.sql'), encoding='utf-8', errors='replace').read()
    COLS[t] = re.findall(r'^\s+`(\w+)`\s', s_[s_.index('CREATE TABLE'):s_.index(') ENGINE')], re.M)


def stock_ids(t):
    s = open(J(CODE, 'data', 'sql', 'base', 'db_world', t + '.sql'), encoding='utf-8', errors='replace').read()
    return {int(m) for m in re.findall(r'^\s*\((\d+),', s[s.index('INSERT INTO `%s`' % t):], re.M)}


U, T = D['world'], D['quests']
MAP = 12654
unq = lambda s: '' if s in (None, 'NULL') else s.strip()[1:-1].replace("\\'", "'").replace('\\"', '"').replace('\\\\', '\\') if s.strip().startswith("'") else s.strip()
loc = lambda r: unq(r.get('locale') or r.get('Locale'))
cn = {r['entry']: unq(r['Name']) for r in U['creature_template_locale'] if loc(r) == 'zhCN'}
ce = {r['entry']: r for r in U['creature_template']}
CREDIT = 44175
FRIEND, MONSTER = 11, 14
# entry: faction, level, npcflag, unit_flags, DamageModifier, HealthModifier
C = {35112: (FRIEND, 10, 2, 770, 1.0, 1.0), 35115: (FRIEND, 8, 0, 770, 1.0, 1.0), 35118: (MONSTER, 3, 0, 512, 0.45, 0.75), 35916: (MONSTER, 3, 0, 512, 0.45, 0.75),
     35456: (MONSTER, 2, 0, 512, 0.4, 0.6), 35457: (MONSTER, 4, 0, 512, 0.5, 0.9), 35232: (FRIEND, 5, 0, 770, 1.0, 1.0), 35233: (FRIEND, 3, 0, 770, 1.0, 1.0),
     35504: (FRIEND, 5, 0, 770, 1.0, 1.0), 35509: (FRIEND, 5, 0, 770, 1.0, 1.0), 35915: (FRIEND, 5, 0, 770, 1.0, 1.0), 50474: (FRIEND, 5, 0, 770, 1.0, 1.0),
     47091: (FRIEND, 5, 0, 770, 1.0, 1.0), 35912: (FRIEND, 3, 0, 770, 1.0, 1.0), 35914: (35, 5, 0, 770, 1.0, 1.0), 51947: (35, 1, 0, 770, 1.0, 1.0),
     35839: (FRIEND, 10, 2, 770, 1.0, 1.0), 35869: (FRIEND, 10, 2, 770, 1.0, 1.0), 35870: (FRIEND, 10, 2, 770, 1.0, 1.0), 35871: (FRIEND, 10, 2, 770, 1.0, 1.0),
     35872: (FRIEND, 10, 2, 770, 1.0, 1.0), 35873: (FRIEND, 10, 2, 770, 1.0, 1.0), 35874: (FRIEND, 10, 2, 770, 1.0, 1.0)}
WORGEN = (35118, 35916, 35456, 35457)
INSTRUCTORS = {35839, 35869, 35870, 35871, 35872, 35873, 35874}
SPAWN_ONLY = {4075: None, 4076: None, 14881: None, 39095: None, 50260: None}      # stock rows and batch 1 rows: spawn, never rewrite
GWEN = 35840
stock = stock_ids('creature_template')
assert not (set(C) | {CREDIT}) & stock, (set(C) | {CREDIT}) & stock
assert {4075, 4076, 14881} <= stock
# ------------------------------------------------------------------ spawns
wanted = set(C) | set(SPAWN_ONLY)
spawns = [r for r in D['near'] if int(r['id']) in wanted - INSTRUCTORS and ((r['_area'] in (34757, 34755) and r['PhaseId'] == '0') or
                                                                               (r['_area'] == 34757 and r['PhaseId'] == '40369' and int(r['id']) in (35112, 35115, 35232)))]
inst = [r for r in D['mine'] if int(r['id']) in INSTRUCTORS and not (r['id'] == '35871' and not float(r['position_x']) < -1696)]
assert sorted(int(r['id']) for r in inst) == sorted(INSTRUCTORS), sorted(r['id'] for r in inst)
spawns += inst
seen_at, unique = set(), []
for r in spawns:
    k = (r['id'], round(float(r['position_x'])), round(float(r['position_y'])))
    if k not in seen_at:
        seen_at.add(k)
        unique.append(r)
spawns = unique
have = {int(r['id']) for r in spawns}
assert set(C) <= have, set(C) - have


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


OD = collections.OrderedDict
OWN = sorted(set(C) | {CREDIT})
entries = ', '.join(map(str, OWN))
names = {e: ('%s %s' % (unq(ce[str(e)]['name']), cn.get(str(e), ''))).strip() for e in C}
names[CREDIT] = 'Spell Practice Credit 技能练习计数'
sql.append('SET NAMES utf8mb4;\nSET @spawn_limit := 16777215;')
sql.append('DELETE FROM `creature_template` WHERE `entry` IN (%s);' % entries)
rows = []
for e in OWN:
    if e == CREDIT:
        fac, lvl, npc, flags, dmg, hp, typ, extra = 35, 1, 0, 33554432, 1.0, 1.0, 10, 128
    else:
        (fac, lvl, npc, flags, dmg, hp), typ, extra = C[e], int(ce[str(e)]['type']), 0
    foe = e in WORGEN
    rows.append(OD(entry=e, name=names[e], subname='', minlevel=lvl, maxlevel=lvl, exp=0, faction=fac, npcflag=npc, speed_walk=1.0, speed_run=1.14286, rank=0, DamageModifier=dmg,
                   BaseAttackTime=2000, RangeAttackTime=2000, unit_class=1, unit_flags=flags, unit_flags2=2048, type=typ, lootid=e if foe else 0, mingold=3 if foe else 0, maxgold=9 if foe else 0,
                   AIName='SmartAI' if foe else '', MovementType=0, HealthModifier=hp, ManaModifier=1.0, ArmorModifier=1.0, ExperienceModifier=1.0 if foe else 0.0, RegenHealth=1,
                   flags_extra=extra, KillCredit1=35118 if e == 35916 else 0))
insert('creature_template', rows)
sql.append("DELETE FROM `creature_template_locale` WHERE `entry` IN (%s) AND `locale` = 'zhCN';" % entries)
insert('creature_template_locale', [OD(entry=e, locale='zhCN', Name=cn.get(str(e)) or names[e], Title='') for e in OWN])


# ------------------------------------------------------------------ looks
def dbc(name):
    d = open(J(SRV, name), 'rb').read()
    _, n, nf, rs, ss = struct.unpack_from('<4sIIII', d)
    return {struct.unpack_from('<I', d, 20 + i * rs)[0]: struct.unpack_from('<%dI' % nf, d, 20 + i * rs) for i in range(n)}


sv_cdi, sv_cmd = dbc('CreatureDisplayInfo.dbc'), dbc('CreatureModelData.dbc')
flt = lambda v: struct.unpack('<f', struct.pack('<I', v))[0]
total = lambda d: flt(sv_cdi[d][4]) * flt(sv_cmd[sv_cdi[d][1]][4])
# client displays that stand in for retail ones: retail total scale (CreatureModelData x CreatureDisplayInfo)
CLIENT_LOOK = {'23960': (23960, 1.1), '29757': (27770, 0.7)}
made = dict(L1)
made.update(L2)
sql.append('DELETE FROM `creature_template_model` WHERE `CreatureID` IN (%s);' % entries)
tm = collections.defaultdict(list)
for m in U['creature_template_model']:
    if int(m['CreatureID']) in C:
        tm[int(m['CreatureID'])].append(m)
mrows, used = [], set()
for e in OWN:
    if e == CREDIT:
        mrows.append(OD(CreatureID=e, Idx=0, CreatureDisplayID=11686, DisplayScale=1.0, Probability=1.0))
        continue
    for i, m in enumerate(sorted(tm[e], key=lambda m: int(m.get('Idx') or 0))[:4]):
        d = m['CreatureDisplayID']
        if d in made:
            disp, sc = made[d]['id'], float(m.get('DisplayScale') or 1)
        else:
            disp, want = CLIENT_LOOK[d]
            sc = round(want / total(disp), 3)
        used.add(disp)
        mrows.append(OD(CreatureID=e, Idx=i, CreatureDisplayID=disp, DisplayScale=sc, Probability=1.0))
    assert tm[e], e
insert('creature_template_model', mrows)
new_ids = {v['id']: v for v in L2.values()}
assert set(new_ids) <= used, set(new_ids) - used
assert min(new_ids) >= 712020 and all(d in sv_cdi or d in new_ids for d in used), used
sql.append('DELETE FROM `creature_model_info` WHERE `DisplayID` BETWEEN 712020 AND 712099;')
insert('creature_model_info', [OD(DisplayID=i, BoundingRadius=v['radius'], CombatReach=v['reach'], Gender=v['gender'], DisplayID_Other_Gender=0) for i, v in sorted(new_ids.items())])
items = stock_ids('item_template')
EQUIP = {}
for r in U['creature_equip_template']:
    e = int(r['CreatureID'])
    if e in C and r.get('ID') == '1':
        three = tuple(int(r['ItemID%d' % i]) if int(r['ItemID%d' % i]) in items else 0 for i in (1, 2, 3))
        if any(three):
            EQUIP[e] = three
sql.append('DELETE FROM `creature_equip_template` WHERE `CreatureID` IN (%s);' % entries)
insert('creature_equip_template', [OD(CreatureID=e, ID=1, ItemID1=a, ItemID2=b, ItemID3=c) for e, (a, b, c) in sorted(EQUIP.items())])
# mounts, lying and kneeling, cosmetic self auras this server has (feign death, cower, stun look, two channel visuals)
SPELLS = ('29266', '52385', '52165', '45104', '13236')


def dress(a):
    mount, stand, emote = int(a.get('mount') or 0), int(a.get('StandState') or 0), int(a.get('emote') or 0)
    auras = ' '.join(x for x in unq(a.get('auras') or '').split() if x in SPELLS)
    stand = stand if stand in (1, 3, 7, 8) else 0
    emote = emote if 0 < emote <= 480 else 0
    return (mount, stand, emote, auras) if (mount or stand or emote or auras) else None


ta = {int(r['entry']): dress(r) for r in U.get('creature_template_addon', []) if int(r['entry']) in C}
ta = {e: v for e, v in ta.items() if v}
sql.append('DELETE FROM `creature_template_addon` WHERE `entry` IN (%s);' % entries)
insert('creature_template_addon', [OD(entry=e, path_id=0, mount=v[0], bytes1=v[1], bytes2=1, emote=v[2], auras=v[3]) for e, v in sorted(ta.items())])
sql.append('DELETE FROM `creature_loot_template` WHERE `Entry` IN (%s) AND `Comment` = \'GIL2B worgen\';' % ', '.join(map(str, WORGEN)))
sql.append("INSERT INTO `creature_loot_template` (`Entry`, `Item`, `Reference`, `Chance`, `QuestRequired`, `LootMode`, `GroupId`, `MinCount`, `MaxCount`, `Comment`) VALUES\n%s;" % ',\n'.join(
    "(%d, %d, 0, %d, 0, 1, 0, 1, 1, 'GIL2B worgen')" % (e, i, c) for e in WORGEN for i, c in ((7073, 30), (7074, 25), (4540, 12), (159, 10))))
# ------------------------------------------------------------------ practice: a worgen struck by the lesson skill gives the credit
LESSON = collections.OrderedDict([        # quest: (class, spell ranks, zh skill, en skill, count)
    (14266, (1, (100, 6178), '冲锋', 'Charge', 1)), (14272, (4, (2098, 6760), '刺骨', 'Eviscerate', 1)), (14274, (9, (172, 6222), '腐蚀术', 'Corruption', 1)),
    (14276, (3, (1978, 13549), '毒蛇钉刺', 'Serpent Sting', 2)), (14281, (8, (122, 865), '冰霜新星', 'Frost Nova', 1)), (14279, (5, (589, 594), '暗言术：痛', 'Shadow Word: Pain', 2)),
    (14283, (11, (8921, 8924), '月火术', 'Moonfire', 1))])
worg = ', '.join(map(str, WORGEN))
sql.append('DELETE FROM `smart_scripts` WHERE `entryorguid` IN (%s) AND `source_type` = 0;' % worg)
srows_ = []
for e in sorted(WORGEN):
    n = 0
    for quest, (cls, ranks, zh, en, count) in LESSON.items():
        for spell in ranks:
            r = OD((c, 0) for c in COLS['smart_scripts'])
            r.update(entryorguid=e, id=n, event_type=8, event_chance=100, event_param1=spell, action_type=33, action_param1=CREDIT, target_type=7,
                     target_x=0.0, target_y=0.0, target_z=0.0, target_o=0.0, comment='GIL2B hit by %s - practice credit' % en)
            srows_.append(r)
            n += 1
insert('smart_scripts', srows_)
# ------------------------------------------------------------------ spawns
sql.append("DELETE FROM `creature_addon` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = %d AND `Comment` LIKE 'GIL2B %%');" % MAP)
sql.append("DELETE FROM `creature` WHERE `map` = %d AND `Comment` LIKE 'GIL2B %%';" % MAP)
sql.append('SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;')
sql.append("SELECT IF(@g + %d + 10000 < @spawn_limit, 'guid base OK', 'ABORT: no guid room') AS guid_check;" % len(spawns))
ra = {r['guid']: r for r in U.get('creature_addon', [])}
armed = set(EQUIP) | {39095}
srows, arows = [], []
for n, r in enumerate(sorted(spawns, key=lambda r: (int(r['id']), r['guid'])), 1):
    e = int(r['id'])
    dist = float(r.get('wander_distance') or r.get('spawndist') or 0)
    mt = int(r.get('MovementType') or 0)
    move = 1 if mt == 1 and dist > 0 else 0
    wait = 45 if e in WORGEN else max(30, min(300, int(float(r.get('spawntimesecs') or 120))))
    srows.append("(@g + %d, %d, %d, 1, 1, %d, %.3f, %.3f, %.3f, %.4f, %d, %s, %d, 'GIL2B %d')" % (
        n, e, MAP, 1 if e in armed else 0, float(r['position_x']), float(r['position_y']), float(r['position_z']), float(r['orientation']), wait, q(dist if move else 0.0), move, e))
    a = ra.get(r['guid'])
    v = dress(a) if a else None
    if v:
        arows.append("(@g + %d, 0, %d, %d, 1, %d, %s)" % (n, v[0], v[1], v[2], q(v[3])))
sql.append('INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`) VALUES\n%s;' % ',\n'.join(srows))
sql.append('INSERT INTO `creature_addon` (`guid`, `path_id`, `mount`, `bytes1`, `bytes2`, `emote`, `auras`) VALUES\n%s;' % ',\n'.join(arows))
# ------------------------------------------------------------------ quests
qt = {r['ID']: r for r in T['quest_template']}
zh = {r['ID']: r for r in T['quest_template_locale'] if loc(r) == 'zhCN'}
rw = {r['ID']: unq(r['RewardText']) for r in T['quest_offer_reward']}
LESSON_ZH = {
    14266: '你还活着，$n！这说明我教得还不错。$B$B可惜我们的课程中断得早了点。不过只要继续历练，你就会慢慢掌握新招式。$B$B现在就在西边的血牙狼人身上试一试。',
    14272: '看到你还活着真好！$B$B不，我当然没欠你那笔钱。现在可不是提这个的时候，对吧？$B$B听着，我给你指点几招，好让你在这场屠杀里保住小命。$B$B拿血牙狼人试试看，我会盯着的。',
    14274: '原来是真的！你还活着！$B$B我一直没机会把我最伟大的发现告诉你。修习小有所成之后，我在脑海中听见了邪影里巴尔塞佛斯的声音……他把禁忌的秘密教给了我……$B$B腐蚀术！$B$B去吧，用在西边的血牙狼人身上。',
    14276: '我有一个好消息和一个坏消息。$B$B坏消息是树林里的狼人比这里还多……所以我们没有真正安全的去处。$B$B好消息是你开始上手了。到西边找血牙狼人练练手。',
    14281: '前路艰难，$n。我们必须全神贯注地应对眼前的任务。$B$B随着力量增长，通往奥术的新途径会在你脑海中显现。$B$B把学到的东西用在血牙狼人身上。',
    14279: '你要学的还很多，$n，而我要教你的也很多。$B$B但时局危急，恐怕很多东西只能靠你自己摸索。$B$B别害怕，圣光会指引我们渡过难关。$B$B用新学的法术对付附近的血牙狼人。',
    14283: '我们曾经濒临灭亡，$n。是我们这些守护古老之道的德鲁伊，把人民从饥荒中救了出来。$B$B你力量的增长，会加深你与古老技艺的联系。$B$B去吧，把学到的东西用在血牙狼人身上。'}
GENERIC = 9214286
SAFE_ZH = '你应该前往南边与其他幸存者汇合。据说格雷迈恩国王和他的皇家卫队就在那里。$B$B人多的话，也会安全一点。'
SAFE_EN = 'It is time you joined the other survivors. King Greymane and his royal guard are just south of here.$B$BThere is safety in numbers.'
REWARD_EN = {14269: 'You are alive. Good. We should talk.', 14272: 'Not bad. You might survive this after all.', 14273: 'At last. I have been waiting for you.', 14274: 'Yes... the shadows answer you.',
             14275: 'Glad you made it. The hunt is far from over.', 14276: 'Clean shots. You are getting the hang of this.', 14278: 'Light be praised, you are safe.', 14279: 'The Light answers you.',
             14285: "You've done well in coming here. If we Gilneans stick together we might yet defeat this terrible enemy."}
SAFE_DONE_ZH = '你能赶到这里，做得很好。只要吉尔尼斯人团结一心，我们或许还能击败这可怕的敌人。'
REWARD_ZH = {14265: '$N！你跑哪儿去了？$B$B总之……看到你平安无事真是太好了。', 14266: '干得漂亮！', 14269: '你还活着。很好，我们得谈谈。', 14272: '不赖。看来你能活过这一劫。', 14273: '总算来了。我一直在等你。',
             14274: '没错……暗影回应了你。', 14275: '你能赶来真好。狩猎还远没有结束。', 14276: '射得干净利落。你开始上手了。', 14277: '奥术的信徒总能找到出路。很高兴见到你，$N。', 14278: '赞美圣光，你平安无事。',
             14279: '圣光回应了你。', 14280: '今天我们受到了祝福！你安然无恙！', 14281: '你学得又快又轻松。很快就该你来教别人了。', 14283: '干得不错。也许古老之道还有希望。'}
for safety in (14286, 14285, 14287, 14290, 14288, 14289, 14291, GENERIC):
    REWARD_ZH[safety] = SAFE_DONE_ZH
CHAINS = D['chains']
spec = collections.OrderedDict()          # quest -> dict
for cls, (first, lesson, safety) in CHAINS.items():
    boss = next(int(r['id']) for r in T['creature_questender'] if r['quest'] == str(first))
    givers = sorted({int(r['id']) for r in T['creature_queststarter'] if r['quest'] == str(first)})
    spec[first] = dict(cls=1 << (cls - 1), prev=14099, nxt=safety, money=25, start=givers, end=boss, obj=None)
    spec[lesson] = dict(cls=1 << (cls - 1), prev=first, nxt=0, money=60, start=[boss], end=boss, obj=LESSON[lesson])
    spec[safety] = dict(cls=1 << (cls - 1), prev=first, nxt=0, money=25, start=[boss], end=35112, obj=None)
    assert GWEN in givers and LESSON[lesson][0] == cls, (cls, givers)
others = sum(1 << (c - 1) for c in (2, 6, 7, 13, 14, 15))      # paladin, death knight, shaman, witch doctor, monk, witch hunter
spec[GENERIC] = dict(cls=others, prev=14099, nxt=0, money=25, start=[GWEN], end=35112, obj=None)
assert others == 28770
QUESTS = list(spec)
qids = ', '.join(map(str, QUESTS))
for t in ('quest_template', 'quest_template_addon', 'quest_offer_reward', 'quest_request_items'):
    sql.append('DELETE FROM `%s` WHERE `ID` IN (%s);' % (t, qids))
for t in ('quest_template_locale', 'quest_offer_reward_locale', 'quest_request_items_locale'):
    sql.append("DELETE FROM `%s` WHERE `ID` IN (%s) AND `locale` = 'zhCN';" % (t, qids))
qrows, lrows, orw, orwz = [], [], [], []
for i in QUESTS:
    s, key = spec[i], str(i)
    if i == GENERIC:
        en_title, zh_title = 'Safety in Numbers', '人多安全'
        en_desc, zh_desc = SAFE_EN, SAFE_ZH
        en_log, zh_log = 'Speak to King Genn Greymane in the Military District.', '跟军事区的吉恩·格雷迈恩国王谈一谈。'
        xp = int(qt['14286']['RewardXPDifficulty'])
    else:
        r, z = qt[key], zh.get(key, {})
        en_title, en_desc, en_log = unq(r['LogTitle']), unq(r['QuestDescription']), unq(r['LogDescription'])
        zh_title, zh_desc, zh_log = unq(z.get('LogTitle')), unq(z.get('QuestDescription')), unq(z.get('LogDescription'))
        xp = int(r['RewardXPDifficulty'])
    obj = s['obj']
    otext = otext_zh = ''
    if obj:
        cls, ranks, zskill, eskill, count = obj
        if i == 14276:
            en_title = 'Serpent Sting'       # Steady Shot is a level 50 skill on this client: the lesson teaches the level 4 shot instead
        zh_title = {14266: '冲锋', 14272: '刺骨', 14274: '腐蚀术', 14276: '毒蛇钉刺', 14281: '冰霜新星', 14279: '圣言之道', 14283: '月火术'}[i]
        zh_desc = LESSON_ZH[i]
        zh_log = '你学会了%s。对血牙狼人使用%d次。' % (zskill, count)
        en_log = 'You have learned %s. Use it against a Bloodfang Worgen %d time(s).' % (eskill, count)
        otext, otext_zh = '%s practised' % eskill, '练习%s' % zskill
    assert en_title and zh_title and zh_desc, i
    qrows.append(OD(ID=i, QuestType=2, QuestLevel=3, MinLevel=1, QuestSortID=4755, RewardNextQuest=s['nxt'], RewardXPDifficulty=xp, RewardMoney=s['money'], Flags=0, AllowableRaces=0,
                    LogTitle='%s %s' % (en_title, zh_title), LogDescription=zh_log or en_log, QuestDescription=zh_desc + '$B$B' + en_desc, QuestCompletionLog='',
                    RequiredNpcOrGo1=CREDIT if obj else 0, RequiredNpcOrGoCount1=obj[4] if obj else 0, ObjectiveText1=otext_zh))
    lrows.append(OD(ID=i, locale='zhCN', Title=zh_title, Details=zh_desc, Objectives=zh_log or en_log, ObjectiveText1=otext_zh))
    en_done = rw.get(key) or REWARD_EN.get(i) or "You've done well in coming here. If we Gilneans stick together we might yet defeat this terrible enemy."
    orw.append(OD(ID=i, Emote1=1, RewardText=REWARD_ZH[i] + '$B$B' + en_done))
    orwz.append(OD(ID=i, locale='zhCN', RewardText=REWARD_ZH[i]))
insert('quest_template', qrows)
insert('quest_template_addon', [OD(ID=i, PrevQuestID=spec[i]['prev'], AllowableClasses=spec[i]['cls']) for i in QUESTS])
insert('quest_template_locale', lrows)
insert('quest_offer_reward', orw)
insert('quest_offer_reward_locale', orwz)
req_en = unq(T['quest_request_items'][0]['CompletionText'])
insert('quest_request_items', [OD(ID=14283, EmoteOnComplete=0, EmoteOnIncomplete=0, CompletionText='大地在向我们低语，$N。即便在这样危险的时刻，它也不会抛弃我们。$B$B' + req_en)])
insert('quest_request_items_locale', [OD(ID=14283, locale='zhCN', CompletionText='大地在向我们低语，$N。即便在这样危险的时刻，它也不会抛弃我们。')])
starts = sorted({(e, i) for i in QUESTS for e in spec[i]['start']})
ends = sorted({(spec[i]['end'], i) for i in QUESTS})
for t, m in (('creature_queststarter', starts), ('creature_questender', ends)):
    sql.append('DELETE FROM `%s` WHERE `quest` IN (%s);' % (t, qids))
    insert(t, [OD(id=e, quest=i) for e, i in m])
pos = collections.defaultdict(list)
for r in spawns:
    pos[int(r['id'])].append((float(r['position_x']), float(r['position_y'])))
pos[GWEN] = [(-1633.1, 1303.8)]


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


sql.append('DELETE FROM `quest_poi` WHERE `QuestID` IN (%s);' % qids)
sql.append('DELETE FROM `quest_poi_points` WHERE `QuestID` IN (%s);' % qids)
poi, pts = [], []
for i in QUESTS:
    marks = [(-1, hull(pos[spec[i]['end']][:1]))]
    if spec[i]['obj']:
        marks.append((0, hull(pos[35118] + pos[35916])))
    for k, (obj, h) in enumerate(marks):
        poi.append(OD(QuestID=i, id=k, ObjectiveIndex=obj, MapID=MAP, WorldMapAreaId=20431, Floor=0, Priority=0, Flags=1))
        pts += [OD(QuestID=i, Idx1=k, Idx2=n, X=x, Y=y) for n, (x, y) in enumerate(h)]
insert('quest_poi', poi)
insert('quest_poi_points', pts)
mine_ = "`map` = %d AND `Comment` LIKE 'GIL2B %%'" % MAP
checks = [('creature_template', '`entry` IN (%s)' % entries, len(OWN)), ('creature', mine_, len(srows)), ('creature_model_info', '`DisplayID` BETWEEN 712020 AND 712099', len(new_ids)),
          ('creature_template_model', '`CreatureID` IN (%s)' % entries, len(mrows)), ('creature_addon', '`guid` IN (SELECT `guid` FROM `creature` WHERE %s)' % mine_, len(arows)),
          ('smart_scripts', '`entryorguid` IN (%s) AND `source_type` = 0' % worg, len(srows_)), ('quest_template', '`ID` IN (%s)' % qids, len(QUESTS)),
          ('creature_queststarter', '`quest` IN (%s)' % qids, len(starts)), ('creature_questender', '`quest` IN (%s)' % qids, len(ends)), ('quest_poi', '`QuestID` IN (%s)' % qids, len(poi))]
sql.append('SELECT ' + ',\n       '.join('(SELECT COUNT(*) FROM `%s` WHERE %s) AS %s_must_be_%d' % (t, w, t, n) for t, w, n in checks) + ';')
install = u'-- GIL2B V1 (Claude) - 吉尔尼斯第二批：军事区与各职业入门 22 个任务。前提：GIL2A V4 已装。先跑 01 检查，停 worldserver 后执行本文件(acore_world)。可重复执行。\n' + '\n'.join(sql) + '\n'
ours = ', '.join(q(names[e]) for e in OWN)
titles = ', '.join(q(r['LogTitle']) for r in qrows)
check = u'''-- GIL2B V1 安装前检查(只读，acore_world)。最后一行：前两项应为 0，第三项应为 1(第一批已装)。不符就先别安装，把结果发给我。
SET NAMES utf8mb4;
SELECT `entry`, `name` FROM `creature_template` WHERE `entry` IN (%s) AND `name` NOT IN (%s);
SELECT `ID`, `LogTitle` FROM `quest_template` WHERE `ID` IN (%s) AND `LogTitle` NOT IN (%s);
SELECT (SELECT COUNT(*) FROM `creature_template` WHERE `entry` IN (%s) AND `name` NOT IN (%s)) AS foreign_creatures_must_be_0,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` IN (%s) AND `LogTitle` NOT IN (%s)) AS foreign_quests_must_be_0,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` = 14099 AND `QuestSortID` = 4755) AS batch1_must_be_1;
''' % (entries, ours, qids, titles, entries, ours, qids, titles)
undo = u'''-- 撤销 GIL2B (停服执行，acore_world)。只删除本批内容，第一批保留。只在安装前检查通过后使用。
DELETE FROM `creature_addon` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = %(m)d AND `Comment` LIKE 'GIL2B %%');
DELETE FROM `creature` WHERE `map` = %(m)d AND `Comment` LIKE 'GIL2B %%';
DELETE FROM `creature_template` WHERE `entry` IN (%(e)s);
DELETE FROM `creature_template_locale` WHERE `entry` IN (%(e)s) AND `locale` = 'zhCN';
DELETE FROM `creature_template_model` WHERE `CreatureID` IN (%(e)s);
DELETE FROM `creature_template_addon` WHERE `entry` IN (%(e)s);
DELETE FROM `creature_equip_template` WHERE `CreatureID` IN (%(e)s);
DELETE FROM `creature_model_info` WHERE `DisplayID` BETWEEN 712020 AND 712099;
DELETE FROM `creature_loot_template` WHERE `Entry` IN (%(w)s) AND `Comment` = 'GIL2B worgen';
DELETE FROM `smart_scripts` WHERE `entryorguid` IN (%(w)s) AND `source_type` = 0;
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
''' % dict(m=MAP, e=entries, w=worg, q=qids)
# ------------------------------------------------------------------ offline run: batch 1 installed, then this batch twice, then undo
ALL = sorted(set(COLS) | {'creature_loot_template'})


def fresh():
    db = sqlite3.connect(':memory:')
    for t, cols in COLS.items():
        db.execute('create table `%s` (%s)' % (t, ', '.join('`%s`' % c for c in cols)))
    db.execute('create table creature_loot_template (Entry, Item, Reference, Chance, QuestRequired, LootMode, GroupId, MinCount, MaxCount, Comment)')
    return db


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


db = fresh()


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
run(open(J(B1, 'sql', '02_world_gil2a_v1.sql'), encoding='utf-8').read())
after1 = snapshot()
first = run(install)
once = snapshot()
second = run(install)
assert first == second and list(first[0]) == [c[2] for c in checks], (first, second, [c[2] for c in checks])
assert snapshot() == once, 'second run changed rows'
for t in ALL:                       # this batch only adds rows on top of batch 1
    assert set(after1[t]) <= set(once[t]), t
assert run(check)[0] == (0, 0, 1)
assert not db.execute('select guid, count(*) from creature group by guid having count(*) > 1').fetchall()
assert not db.execute('select entry, count(*) from creature_template group by entry having count(*) > 1').fetchall()
near_dup = db.execute('select count(*) from creature a, creature b where a.guid < b.guid and a.id1 = b.id1 and b.Comment like "GIL2B%" and abs(a.position_x - b.position_x) < 0.5 and abs(a.position_y - b.position_y) < 0.5').fetchone()[0]
if near_dup:
    for row in db.execute("select a.guid, b.guid, a.id1, a.position_x, a.position_y, a.position_z, b.position_z, a.Comment, b.Comment, a.phaseMask, b.phaseMask from creature a, creature b where a.guid < b.guid and a.id1 = b.id1 and abs(a.position_x - b.position_x) < 0.5 and abs(a.position_y - b.position_y) < 0.5"):
        print(row)
    raise SystemExit("doubled spawns")
assert not db.execute('select CreatureDisplayID from creature_template_model where CreatureDisplayID >= 712000 and CreatureDisplayID not in (select DisplayID from creature_model_info)').fetchall()
for i in QUESTS:
    for t in ('creature_queststarter', 'creature_questender'):
        got = [e for (e,) in db.execute('select id from %s where quest=?' % t, (i,))]
        assert got and all(db.execute('select count(*) from creature where id1=?', (e,)).fetchone()[0] >= 1 for e in got), (t, i, got)
        assert all(db.execute('select npcflag from creature_template where entry=?', (e,)).fetchone()[0] & 2 for e in got), (t, i, got)
# every class can walk the chain to the king
for cls in (1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 13, 14, 15):
    done, grew = {14099}, True
    while grew:
        grew = False
        for i, prev, mask in db.execute('select ID, PrevQuestID, AllowableClasses from quest_template_addon where ID in (%s)' % qids):
            if i not in done and prev in done and mask & (1 << (cls - 1)):
                done.add(i)
                grew = True
    at_king = [i for i in done if db.execute('select count(*) from creature_questender where id=35112 and quest=?', (i,)).fetchone()[0]]
    assert len(at_king) == 1, (cls, at_king)
assert db.execute('select count(*) from smart_scripts where action_type=33 and action_param1=44175').fetchone()[0] == len(WORGEN) * 14
run(undo)
assert snapshot() == after1, {t: (len(after1[t]), len(snapshot()[t])) for t in ALL if snapshot()[t] != after1[t]}
os.makedirs(J(W, 'sql'), exist_ok=True)
for n, text in (('01_check_gil2b.sql', check), ('02_world_gil2b_v1.sql', install), ('undo_gil2b.sql', undo)):
    open(J(W, 'sql', n), 'w', encoding='utf-8', newline='\n').write(text)
pickle.dump(dict(checks=checks, spawns=len(srows), creatures=len(C), names=names, kinds=collections.Counter(int(r['id']) for r in spawns), spec=spec, equip=EQUIP, addon=len(arows),
                 scales={(r['CreatureID'], r['CreatureDisplayID']): r['DisplayScale'] for r in mrows if r['DisplayScale'] != 1}), open(J(W, 'sql.pkl'), 'wb'))
print('creatures', len(C), 'spawns', len(srows), 'addon', len(arows), 'quests', len(QUESTS))
print('spawn kinds', sorted(collections.Counter(int(r['id']) for r in spawns).items()))
print('scaled displays', {(r['CreatureID'], r['CreatureDisplayID']): r['DisplayScale'] for r in mrows if r['DisplayScale'] != 1})
print('equipment', EQUIP)
print('readback', ', '.join('%s=%d' % (t, n) for t, _, n in checks))
print('SQL offline checks passed (on batch 1: install twice, pre-check, every class reaches the king, undo restores batch 1)')
