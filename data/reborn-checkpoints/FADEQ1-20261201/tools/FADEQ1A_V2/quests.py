# -*- coding: utf-8 -*-
"""Quest texts and rows of batch one (executed inside build.py)."""
CLASS_NOTE = u''
#   id: (giver, ender, previous, level, money, xp difficulty, [(target, count)], [objective text])
PLAN = OD([
    (927001, (MORA, TESS, 0, 1, 25, 2, [], [])),
    (927002, (TESS, TESS, 927001, 1, 40, 4, [(CRAB, 6)], [u'消灭退潮寄居蟹'])),
    (927003, (SHELL, SHELL, 927001, 2, 60, 4, [(-CRATE, 6)], [u'打捞漂流箱'])),
    (927004, (WARM, WARM, 927001, 2, 60, 4, [(-WOOD, 5)], [u'拾取浮木'])),
    (927005, (MORA, MORA, 927002, 2, 80, 4, [(BOAR, 4)], [u'赶走偷粮小野猪'])),
    (927006, (MORA, SQUEAK, 927005, 2, 80, 2, [], [])),
    (927007, (SQUEAK, SQUEAK, 927006, 2, 120, 4, [(THUG, 8)], [u'消灭叛逃打手'])),
    (927008, (SQUEAK, SQUEAK, 927006, 3, 150, 4, [(MURLOC, 8)], [u'消灭咸鳍拾荒鱼人'])),
    (927009, (SQUEAK, SQUEAK, 927008, 3, 150, 4, [(-CRYSTAL, 5)], [u'收集潮晶'])),
    (927010, (KEG, KEG, 927006, 3, 120, 4, [(-BELL1, 1), (-BELL2, 1), (-BELL3, 1)], [u'敲响码头警钟', u'敲响集市警钟', u'敲响路口警钟'])),
    (927011, (SQUEAK, SQUEAK, 927009, 3, 200, 5, [(CHIEF, 1)], [u'击杀咸鳍头目'])),
    (927012, (SQUEAK, RIKA, 927011, 3, 150, 3, [], []))])
QUESTS = list(PLAN)
CHOICE = {927009: [2494, 2495, 2496, 2492, 2506, 2491], 927011: [2568, 5957, 10421, 2302]}
REWARD_ITEM = {927012: (4496, 1)}
#   id: (title, english title, log, description, reward text, unfinished text)
TEXT = {
    927001: (u'潮水送来的人', u'Brought by the Tide', u'向协和码头的船医苔丝报到。',
             u'你醒了？别急着起身。把你冲上岸的那阵潮，一个月只来一次。$B$B这座岛平时藏在雾里，进得来，眼下可出不去。码头上哪族的人都有，我们立过约定：不分阵营，先活下去。$B$B去找船医苔丝，让她看看你有没有摔坏哪儿。',
             u'还能走能说，那就没大碍。欢迎加入倒霉蛋的行列，$N。', u''),
    927002: (u'寄居蟹的麻烦', u'Crabs in the Shallows', u'在协和码头附近的浅滩消灭6只退潮寄居蟹。',
             u'退潮以后，浅滩上全是寄居蟹。它们钻进我们的补给箱，还夹伤了两个水手。$B$B就在码头附近的水边，清掉六只。动手前先把血量看好，别逞强。',
             u'干得利索。看来你的身子骨确实没事了。', u'浅滩上的寄居蟹清掉了吗？'),
    927003: (u'打捞行李', u'Salvage the Cargo', u'在协和码头附近的水边打捞6个漂流箱。',
             u'这次潮水不只送来了人，还送来一批行李。再泡下去，里面的东西全得发霉。$B$B沿着码头附近的水边找找，把箱子捞上来，六个就够。',
             u'瞧瞧，盐渍的靴子、湿透的面包……还有能用的。算你一份工钱。', u'箱子呢？可别让潮水又卷走了。'),
    927004: (u'营火边的同伴', u'Company by the Fire', u'在协和码头周围拾取5堆浮木。',
             u'夜里雾一上来，冷得骨头缝都疼。营火不能灭，大家全指着它。$B$B去岸边拾五堆浮木来。添完柴就坐下歇歇——这里的人来自天南地北，围着一堆火，就算是同伴了。',
             u'够烧一整夜了。坐吧，这儿永远给你留个位置。', u'火快小下去了。'),
    927005: (u'第一课', u'The First Lesson', u'先去导师那里看看能学什么，再到通往霉运港的路上赶走4只偷粮小野猪。',
             u'要在这岛上活下去，光有力气不够。营地里有人能教你本职业的本事，学得起的先学上。$B$B学完去试试身手：通往东北边霉运港的路上，有一群小野猪总来偷粮。赶走四只。',
             u'不错。能自己照顾自己，我才放心让你出营地。', u'路上的小野猪还在拱粮袋呢。'),
    927006: (u'前往霉运港', u'The Road to Hardluck', u'沿路向东北走，到霉运港找港务官吱吱。',
             u'营地东北边有座地精港镇，叫霉运港——名字是他们自己起的。那里有旅店，有铺子，消息也比我们灵通。$B$B沿大路走过去，找港务官吱吱，就说是莫拉让你来的。',
             u'莫拉又给我送劳力来了？好好好，霉运港正缺人手。记得去旅店把炉石绑上，$N。', u''),
    927007: (u'港口的偷货贼', u'Deserters on the Docks', u'在霉运港西边的郊外消灭8名叛逃打手。',
             u'公司雇的那帮打手跑了一批，如今专偷我的货。$B$B他们就扎在镇子西边的郊外。替我收拾八个，让剩下的知道，霉运港的东西不是白拿的。',
             u'八个！这个月的账本总算能看了。', u'货还在丢，人还没收拾够。'),
    927008: (u'鱼人的新玩具', u'The Murlocs\' New Toys', u'到西南方的锯齿海岸消灭8名咸鳍拾荒鱼人。',
             u'锯齿海岸的鱼人最近不对劲。它们拿着发亮的石头当玩具，胆子也大得敢上岸抢东西了。$B$B从镇子出发往西南走到海岸尽头，清理八个。留神那些会放电的。',
             u'你说它们个个攥着发光的石头？那可不是什么好兆头。', u'海岸那边还是乱哄哄的。'),
    927009: (u'发光的石头', u'Glowing Stones', u'在锯齿海岸收集5块潮晶。',
             u'我得亲眼看看那种石头。$B$B回锯齿海岸，捡五块带回来。挑个武器带上——算我预支的，回来的路上用得着。',
             u'这是潮晶……公司拿炸药开的就是它。难怪这些天地面一直在抖。', u'石头呢？'),
    927010: (u'退潮钟', u'The Ebb Bells', u'敲响霉运港里的码头警钟、集市警钟和路口警钟。',
             u'老规矩：大潮要来之前，得把镇上三口警钟都敲一遍，让船和人早做准备。我这把老腰爬不动了。$B$B码头、集市、路口，各敲一下。',
             u'钟声还是那么脆。听见钟，大伙儿心里就踏实。', u'我还没听见三声钟响。'),
    927011: (u'咸鳍头目', u'Chief Saltfin', u'到锯齿海岸击杀咸鳍头目。',
             u'鱼人不会自己想到去挖石头。有个大个子在领着它们，水手们叫它咸鳍头目。$B$B它待在锯齿海岸最南头靠水的地方。这家伙比手下结实得多，带足药水和面包再去。',
             u'干掉了？好！这几件护具你挑一件，穿着它去干下一桩活。', u'那个大个子还活着，海岸就消停不了。'),
    927012: (u'石头从哪来', u'Where the Stones Come From', u'到东北山上的暮谷森林营地找斥候瑞卡。',
             u'潮晶是从高处冲下来的，源头得往山上找。公司的地盘我们进不去，可有个人一直在盯着他们。$B$B沿大路往东北上山，到暮谷森林找斥候瑞卡，把石头的事告诉她。这个小包给你路上装东西。',
             u'吱吱让你来的？潮晶……果然。坐下说，公司干的事比他知道的多。', u'')}
assert set(TEXT) == set(PLAN)


def write_quests():
    for t in ('quest_template', 'quest_template_addon', 'quest_offer_reward', 'quest_request_items'):
        sql.append('DELETE FROM `%s` WHERE `ID` IN (%s);' % (t, qids))
    for t in ('quest_template_locale', 'quest_offer_reward_locale', 'quest_request_items_locale'):
        sql.append("DELETE FROM `%s` WHERE `ID` IN (%s) AND `locale` = 'zhCN';" % (t, qids))
    quest_rows, lrows, orw, orwz, req, reqz = [], [], [], [], [], []
    for i, (giver, ender, prev, level, money, xp, objs, texts) in PLAN.items():
        zh, en, log, desc, done, waiting = TEXT[i]
        row = OD(ID=i, QuestType=2, QuestLevel=level, MinLevel=1, QuestSortID=ZONE, RewardNextQuest=0, RewardXPDifficulty=xp, RewardMoney=money, Flags=0, AllowableRaces=0,
                 LogTitle=u'%s %s' % (en, zh), LogDescription=log, QuestDescription=desc, QuestCompletionLog='', StartItem=0)
        lrow = OD(ID=i, locale='zhCN', Title=zh, Details=desc, Objectives=log)
        for k in range(1, 5):
            o = objs[k - 1] if k <= len(objs) else (0, 0)
            s = texts[k - 1] if k <= len(texts) else ''
            row['RequiredNpcOrGo%d' % k], row['RequiredNpcOrGoCount%d' % k], row['ObjectiveText%d' % k] = o[0], o[1], s
            lrow['ObjectiveText%d' % k] = s
        for k in range(1, 3):
            row['RequiredItemId%d' % k], row['RequiredItemCount%d' % k] = 0, 0
        item = REWARD_ITEM.get(i, (0, 0))
        row['RewardItem1'], row['RewardAmount1'] = item
        choice = CHOICE.get(i, [])
        assert all(c in items for c in choice) and (not item[0] or item[0] in items)
        for k in range(1, 7):
            row['RewardChoiceItemID%d' % k] = choice[k - 1] if k <= len(choice) else 0
            row['RewardChoiceItemQuantity%d' % k] = 1 if k <= len(choice) else 0
        quest_rows.append(row)
        lrows.append(lrow)
        orw.append(OD(ID=i, Emote1=1, RewardText=done))
        orwz.append(OD(ID=i, locale='zhCN', RewardText=done))
        if waiting:
            req.append(OD(ID=i, EmoteOnComplete=0, EmoteOnIncomplete=0, CompletionText=waiting))
            reqz.append(OD(ID=i, locale='zhCN', CompletionText=waiting))
    insert('quest_template', quest_rows)
    insert('quest_template_addon', [OD(ID=i, AllowableClasses=0, PrevQuestID=p[2], NextQuestID=0, ExclusiveGroup=0) for i, p in PLAN.items()])
    insert('quest_template_locale', lrows)
    insert('quest_offer_reward', orw)
    insert('quest_offer_reward_locale', orwz)
    insert('quest_request_items', req)
    insert('quest_request_items_locale', reqz)
    for t in ('creature_queststarter', 'creature_questender'):
        sql.append('DELETE FROM `%s` WHERE `quest` IN (%s);' % (t, qids))
    insert('creature_queststarter', [OD(id=p[0], quest=i) for i, p in PLAN.items()])
    insert('creature_questender', [OD(id=p[1], quest=i) for i, p in PLAN.items()])
    # map marks: the turn-in and the area of every objective
    at = collections.defaultdict(list)
    for e, x, y, *_ in spawns:
        at[e].append((x, y))
    for e, x, y, *_ in gos:
        at[-e].append((x, y))
    sql.append('DELETE FROM `quest_poi` WHERE `QuestID` IN (%s);' % qids)
    sql.append('DELETE FROM `quest_poi_points` WHERE `QuestID` IN (%s);' % qids)
    poi, points = [], []
    for i, p in PLAN.items():
        marks = [(-1, [(round(at[p[1]][0][0]), round(at[p[1]][0][1]))])]
        for k, (e, n) in enumerate(p[6]):
            xs, ys = [a for a, _ in at[e]], [b for _, b in at[e]]
            box = [(round(min(xs)), round(min(ys))), (round(max(xs)), round(min(ys))), (round(max(xs)), round(max(ys))), (round(min(xs)), round(max(ys)))]
            marks.append((k, list(OD.fromkeys(box))))
        for k, (obj, shape) in enumerate(marks):
            poi.append(OD(QuestID=i, id=k, ObjectiveIndex=obj, MapID=MAP, WorldMapAreaId=WMA, Floor=0, Priority=0, Flags=1))
            points.extend(OD(QuestID=i, Idx1=k, Idx2=n, X=x, Y=y) for n, (x, y) in enumerate(shape))
    insert('quest_poi', poi)
    insert('quest_poi_points', points)
    return quest_rows
