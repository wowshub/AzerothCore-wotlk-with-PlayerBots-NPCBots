# -*- coding: utf-8 -*-
"""GIL3A world data: the prison line (14157, 24930, 28850, 14154, 26129) and the quest flow from batch 2.
Offline checked in sqlite on top of the installed batches 1 and 2."""
import io, os, sys, re, math, glob, pickle, sqlite3, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
J = os.path.join
W = r'D:\_zsdc\gil\b3'
B1, B2 = r'D:\_zsdc\gil\b1', r'D:\_zsdc\gil\b2'
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
CODE = J(WS, 'beascendcode', 'AzerothCore-wotlk-with-PlayerBots-NPCBots')
D = pickle.load(open(J(W, 'data.pkl'), 'rb'))
L2 = pickle.load(open(J(B2, 'looks_built.pkl'), 'rb'))['made']
L3 = pickle.load(open(J(W, 'looks_built.pkl'), 'rb'))['made']
COLS = pickle.load(open(J(B1, 'cols.pkl'), 'rb'))


def base_cols(t):
    s = open(J(CODE, 'data', 'sql', 'base', 'db_world', t + '.sql'), encoding='utf-8', errors='replace').read()
    return re.findall(r'^\s+`(\w+)`\s', s[s.index('CREATE TABLE'):s.index(') ENGINE')], re.M)


def stock_ids(t):
    s = open(J(CODE, 'data', 'sql', 'base', 'db_world', t + '.sql'), encoding='utf-8', errors='replace').read()
    return {int(m) for m in re.findall(r'^\s*\((\d+),', s[s.index('INSERT INTO `%s`' % t):], re.M)}


for t in ('smart_scripts', 'conditions'):
    COLS[t] = base_cols(t)
U, T = D['world'], D['quests']
MAP = 12654
unq = lambda s: '' if s in (None, 'NULL') else s.strip()[1:-1].replace("\\'", "'").replace('\\"', '"').replace('\\\\', '\\') if s.strip().startswith("'") else s.strip()
loc = lambda r: unq(r.get('locale') or r.get('Locale'))
cn = {r['entry']: unq(r['Name']) for r in U['creature_template_locale'] if loc(r) == 'zhCN'}
ce = {r['entry']: r for r in U['creature_template']}


def q(v):
    if v is None:
        return 'NULL'
    if isinstance(v, str):
        return "'" + v.replace('\\', '\\\\').replace("'", "''") + "'"
    if isinstance(v, float):
        return ('%.5f' % v).rstrip('0').rstrip('.') or '0'
    return str(v)


sql = []
OD = collections.OrderedDict


def insert(table, rows):
    cols = list(rows[0])
    unknown = [c for c in cols if c not in COLS[table]]
    assert not unknown, (table, unknown)
    assert all(list(r) == cols for r in rows), table
    sql.append('INSERT INTO `%s` (%s) VALUES\n%s;' % (table, ', '.join('`%s`' % c for c in cols), ',\n'.join('(%s)' % ', '.join(q(r[c]) for c in cols) for r in rows)))


CREDIT, RUNT, KING, GODFREY, CROWLEY, BRODERICK = 9214154, 35456, 35112, 35115, 35077, 50371
NEWC = [CROWLEY, BRODERICK, CREDIT]
QUESTS = [14157, 24930, 28850, 14154, 26129]
qids = ', '.join(map(str, QUESTS))
entries = ', '.join(map(str, NEWC))
assert not set(NEWC) & stock_ids('creature_template') and not set(QUESTS) & stock_ids('quest_template')
earlier = open(glob.glob(J(B1, 'sql', '02_world_gil2a_v1.sql'))[0], encoding='utf-8').read() + open(J(B2, 'sql', '02_world_gil2b_v1.sql'), encoding='utf-8').read()
for e in NEWC:
    assert not re.search(r'^\(%d,' % e, earlier, re.M), e
names = {e: ('%s %s' % (unq(ce[str(e)]['name']), cn.get(str(e), ''))).strip() for e in (CROWLEY, BRODERICK)}
names[CREDIT] = 'Rooftop Held 坚守屋顶'
sql.append('SET NAMES utf8mb4;\nSET @spawn_limit := 16777215;')
# ------------------------------------------------------------------ people
sql.append('DELETE FROM `creature_template` WHERE `entry` IN (%s);' % entries)
rows = []
for e in NEWC:
    credit = e == CREDIT
    rows.append(OD(entry=e, name=names[e], subname='', minlevel=1 if credit else 10, maxlevel=1 if credit else 10, exp=0, faction=35 if credit else 11, npcflag=0 if credit else 2, speed_walk=1.0,
                   speed_run=1.14286, rank=0, DamageModifier=1.0, BaseAttackTime=2000, RangeAttackTime=2000, unit_class=1, unit_flags=33554432 if credit else 770, unit_flags2=2048,
                   type=10 if credit else 7, lootid=0, mingold=0, maxgold=0, AIName='', MovementType=0, HealthModifier=1.0, ManaModifier=1.0, ArmorModifier=1.0, ExperienceModifier=0.0,
                   RegenHealth=1, flags_extra=128 if credit else 0))
insert('creature_template', rows)
sql.append("DELETE FROM `creature_template_locale` WHERE `entry` IN (%s) AND `locale` = 'zhCN';" % entries)
insert('creature_template_locale', [OD(entry=e, locale='zhCN', Name=cn.get(str(e)) or '坚守屋顶', Title='') for e in NEWC])
retail = {e: [m['CreatureDisplayID'] for m in U['creature_template_model'] if m['CreatureID'] == str(e)] for e in (CROWLEY, BRODERICK)}
assert retail == {CROWLEY: ['29593'], BRODERICK: ['29935']}, retail
look = {CROWLEY: L3['29593']['id'], BRODERICK: L2['29935']['id'], CREDIT: 11686}
sql.append('DELETE FROM `creature_template_model` WHERE `CreatureID` IN (%s);' % entries)
insert('creature_template_model', [OD(CreatureID=e, Idx=0, CreatureDisplayID=look[e], DisplayScale=1.0, Probability=1.0) for e in NEWC])
v = L3['29593']
sql.append('DELETE FROM `creature_model_info` WHERE `DisplayID` = %d;' % v['id'])
insert('creature_model_info', [OD(DisplayID=v['id'], BoundingRadius=v['radius'], CombatReach=v['reach'], Gender=v['gender'], DisplayID_Other_Gender=0)])
items = stock_ids('item_template')
equip = []
for r in U['creature_equip_template']:
    if int(r['CreatureID']) in (CROWLEY, BRODERICK) and r.get('ID') == '1':
        three = [int(r['ItemID%d' % i]) if int(r['ItemID%d' % i]) in items else 0 for i in (1, 2, 3)]
        if any(three):
            equip.append(OD(CreatureID=int(r['CreatureID']), ID=1, ItemID1=three[0], ItemID2=three[1], ItemID3=three[2]))
sql.append('DELETE FROM `creature_equip_template` WHERE `CreatureID` IN (%s);' % entries)
insert('creature_equip_template', equip)
armed = {r['CreatureID'] for r in equip}
spawns = []
for e, phase in ((BRODERICK, '40366'), (CROWLEY, '40368')):
    got = {r['guid']: r for r in D['mine'] + D['near'] if r['id'] == str(e) and r['PhaseId'] == phase}
    assert len(got) == 1, (e, got)
    spawns.append(next(iter(got.values())))
sql.append("DELETE FROM `creature` WHERE `map` = %d AND `Comment` LIKE 'GIL3A %%';" % MAP)
sql.append('SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;')
sql.append('INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`) VALUES\n%s;' % ',\n'.join(
    "(@g + %d, %s, %d, 1, 1, %d, %.3f, %.3f, %.3f, %.4f, 120, 0, 0, 'GIL3A %s')" % (n + 1, r['id'], MAP, 1 if int(r['id']) in armed else 0, float(r['position_x']), float(r['position_y']),
                                                                                   float(r['position_z']), float(r['orientation']), r['id']) for n, r in enumerate(spawns)))
sql.append('UPDATE `creature_template` SET `npcflag` = `npcflag` | 2 WHERE `entry` = %d;' % GODFREY)
# ------------------------------------------------------------------ quests
qt = {r['ID']: r for r in T['quest_template']}
rw = {r['ID']: unq(r['RewardText']) for r in T['quest_offer_reward']}
ZH = {   # title, details, objectives, reward
    14157: ('旧日恩怨', '达利乌斯·克罗雷领主有过许多称呼。叛军。叛徒。恐怖分子。$B$B内战之前，我称他为……朋友。$B$B他起兵反抗我，我从未因此责怪他。一道石墙把他的土地和人民与吉尔尼斯隔开……可我们别无选择。$B$B无论如何……现在我们需要的正是克罗雷这样的人。$B$B进入石卫监狱，向布罗德里克队长打听克罗雷的下落。我本想派自己人去，可旧怨还没有化解。',
            '跟吉尔尼斯城石卫监狱里的布罗德里克队长谈一谈。', '格雷迈恩想救克罗雷？他疯了吗？'),
    24930: ('顺手的事', '格雷迈恩国王想让你冒着生命危险去救一个出了名的叛徒，我没意见。$B$B既然你要出去，那就顺便做点有用的事，把这些该死的跳蚤袋子杀掉几只。',
            '杀死5只血牙狼人。', '要不是亲眼看见你宰了几只脏东西，我还以为我交代的事你没办呢。$B$B看样子，我们连它们的零头都没打掉。'),
    28850: ('监狱屋顶', '我真不明白国王为什么要浪费时间去救他那条命。你要是愿意拼上性命，那就请便吧。$B$B克罗雷和他的手下躲在楼上，说不定正在密谋对付国王呢！',
            '到石卫监狱楼上跟达利乌斯·克罗雷领主谈一谈。', '格雷迈恩说得对。这些野兽才不管我们的政治立场。$B$B吉尔尼斯必须团结一致。'),
    14154: ('命悬一线', '有只脏兮兮的跳蚤袋子把邓普西伤得不轻。不替他止住血，我们没法挪动他。$B$B帮我们挡住这些杂种。只要几分钟就够了，$G兄弟:姐妹;！',
            '在监狱屋顶挡住狼人2分钟，并杀死10只狼人幼崽。', '我们成功了，$N。多亏了你，一个好人活了下来。'),
    26129: ('手足同袍', '听着，$N。内战以来，我头一次赞同格雷迈恩。现在该放下我们的争执了。$B$B这些野兽根本不在乎你是叛军还是王党。$B$B替我给格雷迈恩带个话：我的人会加入他。$B$B离这儿不远，约书亚家的地窖里有个安全屋。我的弟兄们在那里藏了一些重炮。$B$B告诉国王，我的军火库现在听他调遣。',
            '到吉尔尼斯城军事区跟吉恩·格雷迈恩国王谈一谈。', '叛军军火库？就在我自己的城里？$B$B克罗雷这家伙到底想干什么？'),
}
REQUEST = {24930: '什么事，$N？', 14154: '快撑住了！小心点，不然我们会失去他！'}
EN_LOG = {14154: 'Hold the prison rooftop for 2 minutes and slay 10 Worgen Runts.'}
#        quest: giver, taker, next popup, previous, money, objectives
PLAN = OD([(14157, (KING, BRODERICK, 28850, 0, 25, [])), (24930, (GODFREY, GODFREY, 0, 0, 60, [(35118, 5, '')])), (28850, (BRODERICK, CROWLEY, 14154, 14157, 25, [])),
           (14154, (CROWLEY, CROWLEY, 26129, 28850, 100, [(RUNT, 10, ''), (CREDIT, 1, '坚守屋顶2分钟')])), (26129, (CROWLEY, KING, 0, 14154, 25, []))])
for t in ('quest_template', 'quest_template_addon', 'quest_offer_reward', 'quest_request_items'):
    sql.append('DELETE FROM `%s` WHERE `ID` IN (%s);' % (t, qids))
for t in ('quest_template_locale', 'quest_offer_reward_locale', 'quest_request_items_locale'):
    sql.append("DELETE FROM `%s` WHERE `ID` IN (%s) AND `locale` = 'zhCN';" % (t, qids))
qrows, lrows, orw, orwz = [], [], [], []
for i, (giver, taker, nxt, prev, money, objs) in PLAN.items():
    r = qt[str(i)]
    zt, zd, zo, zr = ZH[i]
    en_title, en_desc = unq(r['LogTitle']), unq(r['QuestDescription']).replace('  ', ' ')
    o = (objs + [(0, 0, '')] * 2)[:2]
    qrows.append(OD(ID=i, QuestType=2, QuestLevel=4, MinLevel=1, QuestSortID=4755, RewardNextQuest=nxt, RewardXPDifficulty=int(r['RewardXPDifficulty']), RewardMoney=money, Flags=0,
                    AllowableRaces=0, LogTitle='%s %s' % (en_title, zt), LogDescription=zo, QuestDescription=zd + '$B$B' + en_desc, QuestCompletionLog='',
                    RequiredNpcOrGo1=o[0][0], RequiredNpcOrGoCount1=o[0][1], ObjectiveText1=o[0][2], RequiredNpcOrGo2=o[1][0], RequiredNpcOrGoCount2=o[1][1], ObjectiveText2=o[1][2]))
    lrows.append(OD(ID=i, locale='zhCN', Title=zt, Details=zd, Objectives=zo, ObjectiveText1=o[0][2], ObjectiveText2=o[1][2]))
    orw.append(OD(ID=i, Emote1=1, RewardText=zr + '$B$B' + rw[str(i)]))
    orwz.append(OD(ID=i, locale='zhCN', RewardText=zr))
for c in ('RequiredNpcOrGo2', 'RequiredNpcOrGoCount2', 'ObjectiveText2'):
    if c not in COLS['quest_template']:
        assert c in base_cols('quest_template'), c
        COLS['quest_template'] = list(COLS['quest_template']) + [c]
if 'ObjectiveText2' not in COLS['quest_template_locale']:
    assert 'ObjectiveText2' in base_cols('quest_template_locale')
    COLS['quest_template_locale'] = list(COLS['quest_template_locale']) + ['ObjectiveText2']
insert('quest_template', qrows)
insert('quest_template_addon', [OD(ID=i, PrevQuestID=p[3], AllowableClasses=0) for i, p in PLAN.items()])
insert('quest_template_locale', lrows)
insert('quest_offer_reward', orw)
insert('quest_offer_reward_locale', orwz)
req_en = {r['ID']: unq(r['CompletionText']) for r in T['quest_request_items']}
insert('quest_request_items', [OD(ID=i, EmoteOnComplete=0, EmoteOnIncomplete=0, CompletionText=z + '$B$B' + req_en[str(i)]) for i, z in sorted(REQUEST.items())])
insert('quest_request_items_locale', [OD(ID=i, locale='zhCN', CompletionText=z) for i, z in sorted(REQUEST.items())])
starts = sorted((p[0], i) for i, p in PLAN.items())
ends = sorted((p[1], i) for i, p in PLAN.items())
for t, m in (('creature_queststarter', starts), ('creature_questender', ends)):
    sql.append('DELETE FROM `%s` WHERE `quest` IN (%s);' % (t, qids))
    insert(t, [OD(id=e, quest=i) for e, i in m])
# 24930 is offered by Godfrey once 14157 is taken (in progress, complete or done)
sql.append('DELETE FROM `conditions` WHERE `SourceTypeOrReferenceId` = 19 AND `SourceEntry` = 24930;')
r = OD((c, 0) for c in COLS['conditions'])
r.update(SourceTypeOrReferenceId=19, SourceEntry=24930, ConditionTypeOrReference=47, ConditionValue1=14157, ConditionValue2=74, ScriptName='', Comment='GIL3A offer once Old Divisions is taken')
insert('conditions', [r])
# ------------------------------------------------------------------ batch 2: lead on from the class quests
#      intro, lesson, safety
CHAINS = [(14265, 14266, 14286), (14269, 14272, 14285), (14273, 14274, 14287), (14275, 14276, 14290), (14277, 14281, 14288), (14278, 14279, 14289), (14280, 14283, 14291)]
SAFETY = [c[2] for c in CHAINS] + [9214286]
for intro, lesson, safety in CHAINS:
    sql.append('UPDATE `quest_template` SET `RewardNextQuest` = %d WHERE `ID` = %d;' % (lesson, intro))
    sql.append('UPDATE `quest_template` SET `RewardNextQuest` = %d WHERE `ID` = %d;' % (safety, lesson))
safes = ', '.join(map(str, SAFETY))
sql.append('UPDATE `quest_template` SET `RewardNextQuest` = 14157 WHERE `ID` IN (%s);' % safes)
sql.append('UPDATE `quest_template_addon` SET `NextQuestID` = 14157 WHERE `ID` IN (%s);' % safes)
# ------------------------------------------------------------------ map marks
spawn_sql = earlier + open(glob.glob(r'D:\_zsdc\gil\aggro\sql\02*.sql')[0], encoding='utf-8').read()
bloodfang = [(float(a), float(b)) for a, b, c in re.findall(r'^\(@g \+ \d+, 35118, 12654, 1, 1, \d, (-?[\d.]+), (-?[\d.]+), (-?[\d.]+),', earlier, re.M) if float(c) < 45]
assert len(bloodfang) >= 5
where = {int(r['id']): (float(r['position_x']), float(r['position_y'])) for r in spawns}
where.update({KING: (-1767.7, 1347.9), GODFREY: (-1767.0, 1353.0)})
box = lambda p: [(round(min(a for a, _ in p)), round(min(b for _, b in p))), (round(max(a for a, _ in p)), round(min(b for _, b in p))),
                 (round(max(a for a, _ in p)), round(max(b for _, b in p))), (round(min(a for a, _ in p)), round(max(b for _, b in p)))]
sql.append('DELETE FROM `quest_poi` WHERE `QuestID` IN (%s);' % qids)
sql.append('DELETE FROM `quest_poi_points` WHERE `QuestID` IN (%s);' % qids)
poi, pts = [], []
for i, p in PLAN.items():
    marks = [(-1, [tuple(map(round, where[p[1]]))])]
    if i == 24930:
        marks.append((0, box(bloodfang)))
    if i == 14154:
        marks.append((0, [(-1695, 1432), (-1665, 1432), (-1665, 1462), (-1695, 1462)]))
    for k, (obj, h) in enumerate(marks):
        poi.append(OD(QuestID=i, id=k, ObjectiveIndex=obj, MapID=MAP, WorldMapAreaId=20431, Floor=0, Priority=0, Flags=1))
        pts += [OD(QuestID=i, Idx1=k, Idx2=n, X=x, Y=y) for n, (x, y) in enumerate(h)]
insert('quest_poi', poi)
insert('quest_poi_points', pts)
mine_ = "`map` = %d AND `Comment` LIKE 'GIL3A %%'" % MAP
checks = [('creature_template', '`entry` IN (%s)' % entries, 3), ('creature', mine_, len(spawns)), ('creature_model_info', '`DisplayID` = %d' % v['id'], 1),
          ('creature_template_model', '`CreatureID` IN (%s)' % entries, 3), ('quest_template', '`ID` IN (%s)' % qids, 5), ('creature_queststarter', '`quest` IN (%s)' % qids, 5),
          ('creature_questender', '`quest` IN (%s)' % qids, 5), ('conditions', '`SourceTypeOrReferenceId` = 19 AND `SourceEntry` = 24930', 1), ('quest_poi', '`QuestID` IN (%s)' % qids, len(poi))]
sql.append('SELECT ' + ',\n       '.join('(SELECT COUNT(*) FROM `%s` WHERE %s) AS %s_must_be_%d' % (t, w, t, n) for t, w, n in checks) + ',\n       (SELECT COUNT(*) FROM `quest_template_addon` WHERE `ID` IN (%s) AND `NextQuestID` = 14157) AS class_quests_lead_on_must_be_8;' % safes)
install = u'-- GIL3A V1 (Claude) - 吉尔尼斯第三批前半：监狱线 5 个任务 + 第二批任务接续。前提：GIL2B V1 已装。先跑 01 检查，停 worldserver 后执行本文件(acore_world)。可重复执行。\n-- 重装 GIL2B 的 SQL 会断开接续，需要再执行本文件。\n' + '\n'.join(sql) + '\n'
ours = ', '.join(q(names[e]) for e in NEWC)
titles = ', '.join(q(r['LogTitle']) for r in qrows)
check = u'''-- GIL3A V1 安装前检查(只读，acore_world)。最后一行应为 0、0、8、1、1。不符就先别安装，把结果发给我。
SET NAMES utf8mb4;
SELECT (SELECT COUNT(*) FROM `creature_template` WHERE `entry` IN (%s) AND `name` NOT IN (%s)) AS foreign_creatures_must_be_0,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` IN (%s) AND `LogTitle` NOT IN (%s)) AS foreign_quests_must_be_0,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` IN (%s) AND `QuestSortID` = 4755) AS batch2_safety_quests_must_be_8,
       (SELECT COUNT(*) FROM `creature_template` WHERE `entry` = %d) AS godfrey_must_be_1,
       (SELECT COUNT(*) FROM `creature_model_info` WHERE `DisplayID` = %d) AS broderick_look_must_be_1;
''' % (entries, ours, qids, titles, safes, GODFREY, look[BRODERICK])
undo_lines = ["DELETE FROM `creature` WHERE `map` = %d AND `Comment` LIKE 'GIL3A %%';" % MAP,
              'DELETE FROM `creature_template` WHERE `entry` IN (%s);' % entries,
              "DELETE FROM `creature_template_locale` WHERE `entry` IN (%s) AND `locale` = 'zhCN';" % entries,
              'DELETE FROM `creature_template_model` WHERE `CreatureID` IN (%s);' % entries,
              'DELETE FROM `creature_equip_template` WHERE `CreatureID` IN (%s);' % entries,
              'DELETE FROM `creature_model_info` WHERE `DisplayID` = %d;' % v['id'],
              'UPDATE `creature_template` SET `npcflag` = 0 WHERE `entry` = %d;' % GODFREY]
undo_lines += ['DELETE FROM `%s` WHERE `ID` IN (%s);' % (t, qids) for t in ('quest_template', 'quest_template_addon', 'quest_offer_reward', 'quest_request_items')]
undo_lines += ["DELETE FROM `%s` WHERE `ID` IN (%s) AND `locale` = 'zhCN';" % (t, qids) for t in ('quest_template_locale', 'quest_offer_reward_locale', 'quest_request_items_locale')]
undo_lines += ['DELETE FROM `%s` WHERE `quest` IN (%s);' % (t, qids) for t in ('creature_queststarter', 'creature_questender')]
undo_lines += ['DELETE FROM `%s` WHERE `QuestID` IN (%s);' % (t, qids) for t in ('quest_poi', 'quest_poi_points')]
undo_lines += ['DELETE FROM `conditions` WHERE `SourceTypeOrReferenceId` = 19 AND `SourceEntry` = 24930;']
for intro, lesson, safety in CHAINS:
    undo_lines += ['UPDATE `quest_template` SET `RewardNextQuest` = %d WHERE `ID` = %d;' % (safety, intro), 'UPDATE `quest_template` SET `RewardNextQuest` = 0 WHERE `ID` = %d;' % lesson]
undo_lines += ['UPDATE `quest_template` SET `RewardNextQuest` = 0 WHERE `ID` IN (%s);' % safes, 'UPDATE `quest_template_addon` SET `NextQuestID` = 0 WHERE `ID` IN (%s);' % safes]
undo = u'-- 撤销 GIL3A (停服执行，acore_world)。删掉本批内容，并把第二批任务的接续改回原样。\nSET NAMES utf8mb4;\n' + '\n'.join(undo_lines) + '\n'
# ------------------------------------------------------------------ the Lua rooftop spots
spots = sorted({(float(r['position_x']), float(r['position_y']), float(r['position_z']), float(r['orientation'])) for r in D['mine'] + D['near'] if r['id'] == str(RUNT) and r['PhaseId'] == '40367'})
assert len(spots) == 4
lua = open(J(W, 'RebornGilneasPrison.lua'), encoding='utf-8').read()
assert lua.count('--SPOTS--\n') == 1
lua = lua.replace('--SPOTS--\n', ''.join('    { %.2f, %.2f, %.2f, %.3f },\n' % s for s in spots))
os.makedirs(J(W, 'sql'), exist_ok=True)
open(J(W, 'sql', 'RebornGilneasPrison.lua'), 'w', encoding='utf-8', newline='\n').write(lua)
# ------------------------------------------------------------------ offline run: batches 1 and 2, then this batch twice, then undo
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
run(open(J(B1, 'sql', '02_world_gil2a_v1.sql'), encoding='utf-8').read())
run(open(J(B2, 'sql', '02_world_gil2b_v1.sql'), encoding='utf-8').read())
for t, cols in (('quest_template_addon', ('NextQuestID',)),):
    db.execute('update `%s` set %s' % (t, ', '.join('`%s` = coalesce(`%s`, 0)' % (c, c) for c in cols)))
before = snapshot()
assert run(check)[0] == (0, 0, 8, 1, 1), run(check)
first = run(install)
once = snapshot()
second = run(install)
want = [c[2] for c in checks] + [8]
assert first == second and list(first[0]) == want, (first, second, want)
assert snapshot() == once, 'second run changed rows'
assert run(check)[0] == (0, 0, 8, 1, 1)
# every class can walk from the intro quest to the king's new quest and on to the end of the prison line
quests = {i: (p or 0, n or 0, c or 0) for i, p, n, c in db.execute('select ID, PrevQuestID, NextQuestID, AllowableClasses from quest_template_addon')}
for cls in (1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 13, 14, 15):
    done, grew = {14099}, True
    while grew:
        grew = False
        for i, (prev, _, mask) in quests.items():
            if i in done or (mask and not mask & (1 << (cls - 1))):
                continue
            prevs = ([prev] if prev else []) + [j for j, v_ in quests.items() if v_[1] == i]
            cond = i != 24930 or 14157 in done
            if cond and (not prevs or any(p in done for p in prevs)) and (prev or prevs or i == 24930):
                done.add(i)
                grew = True
    assert set(QUESTS) <= done, (cls, set(QUESTS) - done)
    assert 14157 not in done or any(s_ in done for s_ in SAFETY), cls
# without any safety quest the king offers nothing new
prevs = [j for j, v_ in quests.items() if v_[1] == 14157]
assert sorted(prevs) == sorted(SAFETY) and quests[14157][0] == 0
for i in QUESTS:
    for t in ('creature_queststarter', 'creature_questender'):
        got = [e for (e,) in db.execute('select id from %s where quest=?' % t, (i,))]
        assert got and all(db.execute('select count(*) from creature where id1=?', (e,)).fetchone()[0] >= 1 for e in got), (t, i, got)
        assert all(db.execute('select npcflag from creature_template where entry=?', (e,)).fetchone()[0] & 2 for e in got), (t, i, got)
    for e, n in db.execute('select RequiredNpcOrGo1, RequiredNpcOrGoCount1 from quest_template where ID=? union all select RequiredNpcOrGo2, RequiredNpcOrGoCount2 from quest_template where ID=?', (i, i)):
        if e:
            assert db.execute('select count(*) from creature_template where entry=?', (e,)).fetchone()[0] == 1 and n > 0, (i, e)
run(undo)
after = snapshot()
assert after == before, {t: (len(before[t]), len(after[t]), [x for x in after[t] if x not in before[t]][:2]) for t in ALL if after[t] != before[t]}
for n, text in (('01_check_gil3a.sql', check), ('02_world_gil3a_v1.sql', install), ('undo_gil3a.sql', undo)):
    open(J(W, 'sql', n), 'w', encoding='utf-8', newline='\n').write(text)
pickle.dump(dict(checks=checks, want=want, look=look, spots=spots, names=names), open(J(W, 'sql.pkl'), 'wb'))
print('spawns', [(r['id'], round(float(r['position_x'])), round(float(r['position_y'])), round(float(r['position_z']))) for r in spawns], 'equip', equip)
print('readback', want)
print('SQL offline checks passed (on batches 1+2: pre-check, install twice, all classes reach 26129, undo restores)')
