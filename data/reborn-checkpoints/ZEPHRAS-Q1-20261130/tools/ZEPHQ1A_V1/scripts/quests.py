# -*- coding: utf-8 -*-
"""The quest rows of ZEPHQ1 (executed inside build.py)."""
qt = {int(r['ID']): r for r in D['quest_template']}
zh = {int(r['ID']): r for r in D['quest_template_locale'] if r['locale'] == 'zhCN'}
rz = {int(r['ID']): r.get('RewardText') or '' for r in D['quest_offer_reward_locale'] if r['locale'] == 'zhCN'}
cz = {int(r['ID']): r.get('CompletionText') or '' for r in D['quest_request_items_locale'] if r['locale'] == 'zhCN'}
ren = {int(r['ID']): r.get('RewardText') or '' for r in D['quest_offer_reward']}
cen_ = {int(r['ID']): r.get('CompletionText') or '' for r in D['quest_request_items']}
clean = lambda s: (s or '').replace('\r', '').replace('\n', '$B').strip()
RORIAN, AILEE, ELATRELL, YALA, AETHEEN, VALREAA, FALORNE, HALAAN, DALIA, MYRIAAL = 251361, 251362, 251368, 249363, 251366, 257551, 251371, 257554, 251363, 263113
DORII, TAIREE, AKERI, BORO, XYTON, REN, SPIRIT = 251379, 251376, 251389, 251374, 251373, 251964, 251166
AERITH, VELANA, SORIN = 9251001, 9251002, 9251003
#        quest: giver, ender, previous, level, class mask, money, objectives, start item, required item
PLAN = OD([
    (92460, (AILEE, RORIAN, 0, 1, 0, 0, [], 0, 0)), (92461, (RORIAN, RORIAN, 92460, 1, 0, 30, [(250873, 8)], 0, 0)),
    (92462, (ELATRELL, ELATRELL, 92460, 2, 0, 40, [(251169, 8)], 0, 0)), (92463, (ELATRELL, ELATRELL, 92462, 3, 0, 60, [(251404, 1)], 0, 0)),
    (92474, (MYRIAAL, RORIAN, 0, 2, 0, 0, [(9251011, 1)], 0, 0)), (92464, (RORIAN, YALA, 92461, 3, 0, 0, [], 0, 0)),
    (92465, (YALA, YALA, 92464, 3, 0, 60, [(251160, 7), (251143, 6)], 0, 0)), (92469, (YALA, RORIAN, 92465, 4, 0, 0, [], 0, 0)),
    (92471, (RORIAN, AETHEEN, 92469, 4, 0, 0, [], 0, 0)), (92473, (VALREAA, VALREAA, 92471, 4, 0, 80, [(250926, 6)], 0, 0)),
    (92597, (FALORNE, FALORNE, 92461, 4, 0, 50, [(-9251101, 1)], 0, 0)), (94414, (HALAAN, HALAAN, 0, 2, 0, 40, [(9251012, 1)], 0, 0)),
    (93552, (DALIA, DALIA, 92462, 4, 0, 80, [(-613286, 8)], 0, 0)),
    (92481, (RORIAN, DORII, 92461, 2, 128, 0, [], 0, 0)), (92482, (RORIAN, TAIREE, 92460, 2, 4, 0, [], 0, 0)), (92483, (RORIAN, AKERI, 92460, 2, 8, 0, [], 0, 0)),
    (92484, (RORIAN, BORO, 92460, 2, 64, 0, [], 0, 0)), (92485, (RORIAN, XYTON, 92461, 2, 1024, 0, [], 0, 0)), (92532, (RORIAN, REN, 92460, 2, 1, 0, [], 0, 0)),
    (9250001, (RORIAN, AERITH, 92460, 2, 2, 0, [], 0, 0)), (9250002, (RORIAN, VELANA, 92460, 2, 16, 0, [], 0, 0)), (9250003, (RORIAN, SORIN, 92460, 2, 256, 0, [], 0, 0)),
    (92466, (BORO, BORO, 92484, 4, 64, 60, [(9251010, 1)], 0, 0)), (92467, (BORO, SPIRIT, 92466, 4, 64, 0, [], 6635, 0)), (92468, (SPIRIT, BORO, 92467, 4, 64, 80, [], 6656, 6656))])
assert list(PLAN) == QUESTS
LOG = {92460: u'在森达尔林地与逐日者罗里安交谈。', 92473: u'在森达尔林地消灭6只瘦弱的乌萨拉(取它们的爪子)。', 93552: u'在森达尔林地采集8簇风之石(点击地上的水晶)。',
       92597: u'到森达尔林地东南边的魔网节点(地图有标记)，点击它感应魔网。', 94414: u'和瞭望塔顶的哈兰·鹰眼对话，请他让你观察远处的锚点水晶塔。',
       92474: u'登上森达尔村的瞭望塔顶，从上面跳下去(风会托住你)。', 92481: u'到多莉·明语那里报到。', 92482: u'到泰丽·远见那里报到。', 92483: u'到瞭望塔里找阿克利·暮刃。',
       92484: u'到塑风者波罗那里报到。', 92485: u'到锡顿·银风那里报到。', 92532: u'到森达尔村的瞭望塔里找剑圣任。', 92466: u'消灭1名奥拉凯斯信徒，把阿基尔印记交给塑风者波罗。',
       92467: u'前往南边的众灵高地(地图有标记)，向大地的微型化身交任务。', 92468: u'将粗糙的石英交给森达尔林地的塑风者波罗。'}
OBJTEXT = {92474: [u'从瞭望塔顶跳下'], 94414: [u'观察锚点水晶塔'], 93552: [u'采集风之石簇'], 92597: [u'感应魔网'], 92466: [u'取得阿基尔印记'], 92473: [u'消灭瘦弱的乌萨拉'],
           92461: [u'消灭幼年瓦尔德伦'], 92462: [u'消灭烦人的卷云蝇'], 92463: [u'消灭卷云蝇女王'], 92465: [u'消灭奥拉凯斯信徒', u'消灭翻滚的狂风']}
OWN_REWARD = {92597: u'你感应到了脚下流动的魔网。记住这种感觉，它会一直指引你。', 92481: u'你来了。奥术之道漫长而美妙，随时可以来找我学习。', 92483: u'没被人发现就摸到了我这里？不错。需要磨练技艺就来找我。',
              92485: u'自然欢迎你。想要学习德鲁伊之道，随时来找我。', 92532: u'拿稳你的武器。想变强，就常来我这里。'}
GENERIC = {9250001: (u'The Path of the Light', u'圣光之路', u'泽风岛的风里也有圣光。艾瑞丝一直在等像你这样的人，去找她吧。', u'到誓光者艾瑞丝那里报到。', u'愿圣光与长风同在。需要训练就来找我。'),
           9250002: (u'The Way of Devotion', u'虔诚之道', u'倾听风声的人，往往也听得见祈祷。薇拉娜女祭司想见见你。', u'到女祭司薇拉娜那里报到。', u'心怀虔诚，你就不会迷路。'),
           9250003: (u'Whispers in the Void', u'虚空低语', u'有些力量并不属于天空。索林知道怎么驾驭它们——小心点，去找他。', u'到唤虚者索林那里报到。', u'力量总有代价。想学，就来找我。')}
XP = {i: int(qt[i]['RewardXPDifficulty'] or 1) if i in qt else 3 for i in QUESTS}
CHOICE = {92463: [2186, 2691, 11192], 92473: [80, 6070]}
items = stock_ids('item_template')
assert all(x in items for v in CHOICE.values() for x in v) and {6635, 6656} <= items
for t in ('quest_template', 'quest_template_addon', 'quest_offer_reward', 'quest_request_items'):
    sql.append('DELETE FROM `%s` WHERE `ID` IN (%s);' % (t, qids))
for t in ('quest_template_locale', 'quest_offer_reward_locale', 'quest_request_items_locale'):
    sql.append("DELETE FROM `%s` WHERE `ID` IN (%s) AND `locale` = 'zhCN';" % (t, qids))
qrows, lrows, orw, orwz, req, reqz = [], [], [], [], [], []
for i, (giver, ender, prev, level, mask, money, objs, start, item) in PLAN.items():
    if i in GENERIC:
        en_title, title, desc, log, reward = GENERIC[i]
        en_desc = ''
    else:
        r, z = qt[i], zh.get(i, {})
        en_title, title = r['LogTitle'], z.get('LogTitle') or r['LogTitle']
        desc, en_desc = clean(z.get('QuestDescription')) or clean(r['QuestDescription']), clean(r['QuestDescription'])
        log = LOG.get(i) or z.get('LogDescription') or r['LogDescription']
        reward = OWN_REWARD.get(i) or clean(rz.get(i)) or clean(ren.get(i)) or u'干得好。'
    text = OBJTEXT.get(i, [u''] * len(objs))
    assert len(text) >= len(objs), i
    row = OD(ID=i, QuestType=2, QuestLevel=level, MinLevel=1, QuestSortID=SORT, RewardNextQuest=0, RewardXPDifficulty=XP[i], RewardMoney=money, Flags=0, AllowableRaces=0,
             LogTitle=u'%s %s' % (en_title, title), LogDescription=log, QuestDescription=desc + (u'$B$B' + en_desc if en_desc and en_desc != desc else u''), QuestCompletionLog='', StartItem=start)
    lrow = OD(ID=i, locale='zhCN', Title=title, Details=desc, Objectives=log)
    for k in range(1, 4):
        o = objs[k - 1] if k <= len(objs) else (0, 0)
        s = text[k - 1] if k <= len(objs) else ''
        row['RequiredNpcOrGo%d' % k], row['RequiredNpcOrGoCount%d' % k], row['ObjectiveText%d' % k] = o[0], o[1], s
        lrow['ObjectiveText%d' % k] = s
    row['RequiredItemId1'], row['RequiredItemCount1'] = item, 1 if item else 0
    choice = CHOICE.get(i, [])
    for k in range(1, 4):
        row['RewardChoiceItemID%d' % k] = choice[k - 1] if k <= len(choice) else 0
        row['RewardChoiceItemQuantity%d' % k] = 1 if k <= len(choice) else 0
    qrows.append(row)
    lrows.append(lrow)
    orw.append(OD(ID=i, Emote1=1, RewardText=reward + (u'$B$B' + clean(ren.get(i)) if ren.get(i) and clean(ren.get(i)) != reward else u'')))
    orwz.append(OD(ID=i, locale='zhCN', RewardText=reward))
    c = clean(cz.get(i)) or clean(cen_.get(i))
    if c:
        req.append(OD(ID=i, EmoteOnComplete=0, EmoteOnIncomplete=0, CompletionText=c))
        reqz.append(OD(ID=i, locale='zhCN', CompletionText=c))
insert('quest_template', qrows)
insert('quest_template_addon', [OD(ID=i, AllowableClasses=p[4], PrevQuestID=p[2], NextQuestID=0, ExclusiveGroup=0, ProvidedItemCount=1 if p[7] else 0) for i, p in PLAN.items()])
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
# ---------------- map marks
at_ = {}
for s in spawns:
    at_.setdefault(s['entry'], []).append((s['x'], s['y']))
for e, x, y, z, o in gos:
    at_.setdefault(-e, []).append((x, y))
at_[9251010] = at_[251160]
at_[9251011] = at_[263113]
at_[9251012] = at_[257554]
box = lambda p: sorted({(round(min(a for a, _ in p)), round(min(b for _, b in p))), (round(max(a for a, _ in p)), round(min(b for _, b in p))),
                        (round(max(a for a, _ in p)), round(max(b for _, b in p))), (round(min(a for a, _ in p)), round(max(b for _, b in p)))},
                       key=lambda c: math.atan2(c[1] - sum(b for _, b in p) / len(p), c[0] - sum(a for a, _ in p) / len(p)))
sql.append('DELETE FROM `quest_poi` WHERE `QuestID` IN (%s);' % qids)
sql.append('DELETE FROM `quest_poi_points` WHERE `QuestID` IN (%s);' % qids)
poi, pts = [], []
for i, p in PLAN.items():
    marks = [(-1, [tuple(map(round, at_[p[1]][0]))])]
    for k, (e, n) in enumerate(p[6]):
        marks.append((k, box(at_[e])))
    for k, (obj, h) in enumerate(marks):
        poi.append(OD(QuestID=i, id=k, ObjectiveIndex=obj, MapID=MAP, WorldMapAreaId=WMA, Floor=0, Priority=0, Flags=1))
        pts += [OD(QuestID=i, Idx1=k, Idx2=n, X=x, Y=y) for n, (x, y) in enumerate(h)]
insert('quest_poi', poi)
insert('quest_poi_points', pts)
