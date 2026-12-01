# -*- coding: utf-8 -*-
"""Quest texts and rows of batch two (executed inside build.py)."""
#   id: (giver, ender, previous, level, money, xp difficulty, [(target, count)], [objective text])
PLAN = OD([
    (927013, (RIKA, TAM, 927012, 5, 150, 2, [], [])),
    (927014, (TAM, TAM, 927013, 5, 200, 4, [(-FUSE, 6)], [u'拆除爆破引信'])),
    (927015, (TAM, TAM, 927013, 5, 200, 4, [(THUG, 10)], [u'消灭速燃打手'])),
    (927016, (TAM, WORKER, 927013, 5, 100, 2, [], [])),
    (927017, (WORKER, TAM, 927016, 6, 300, 5, [(CREDIT, 1)], [u'护送工人脱离公司地盘'])),
    (927018, (TAM, TAM, 927017, 6, 250, 4, [(-LEDGER, 1)], [u'偷出爆破账本'])),
    (927019, (TAM, TAM, 927015, 6, 250, 4, [(SHREDDER, 3)], [u'毁掉失控伐木机'])),
    (927020, (TAM, TAM, 927018, 6, 500, 5, [(BOSS, 1)], [u'击杀总监工火药桶'])),
    (927021, (TAM, RIKA, 927020, 6, 150, 2, [], [])),
    (927022, (AMU, AMU, 927012, 5, 200, 4, [(CUB, 8)], [u'猎取暮谷幼豹'])),
    (927023, (AMU, AMU, 927012, 6, 250, 4, [(TREANT, 8)], [u'消灭躁动树人']))])
QUESTS = list(PLAN)
CHOICE = {927020: [2572, 4861, 3471, 2966], 927023: [1917, 4362, 4560, 4565]}
REWARD_ITEM = {927018: (4496, 1)}
#   id: (title, english title, log, description, reward text, unfinished text)
TEXT = {
    927013: (u'地底的爆炸声', u'Blasts Underground', u'到暮谷森林营地西边的前哨营地找斥候老锅。',
             u'你听见了吧？那闷响一天比一天密，是公司在炸潮晶。$B$B我在他们地盘外头安了个前哨，老锅守在那儿。出营地一直往西走，就能看见。去听他调遣。',
             u'瑞卡派来的？好，总算有帮手了。坐下，我把公司那边的情形说给你听。', u''),
    927014: (u'拆掉引线', u'Pull the Fuses', u'在前哨西南方的公司外围拆除6处爆破引信。',
             u'他们在坡上埋了一串引信，今晚就要点。炸了，整条山脊都得塌进海里。$B$B往西南边的公司外围去，拆掉六处。手脚轻点。',
             u'六根引信……够炸平半座岛的。你救了不少人。', u'引信还在冒烟呢。'),
    927015: (u'清理打手', u'Clear the Thugs', u'在公司外围消灭10名速燃打手。',
             u'外围全是公司雇来的打手，见人就抡扳手。不清掉他们，我们的人进不去。$B$B收拾十个。一个一个来，别一头扎进人堆里。',
             u'干净利落。这下路通了不少。', u'打手还没清够。'),
    927016: (u'失踪的工人', u'The Missing Worker', u'深入公司外围，找到被关的工人。',
             u'我们有个内应是公司的工人，三天没动静了。有人看见他被关在公司外围靠里的地方，笼子就立在路边。$B$B沿着通往公司的路往里走，找到他。',
             u'老锅让你来的？谢天谢地！我知道他们账本放在哪——可得先让我活着出去。', u''),
    927017: (u'带他出去', u'Get Him Out', u'护送被关的工人往东北走出公司地盘，然后向斥候老锅复命。',
             u'我腿还能走，打架也能搭把手。路上多半会撞见追兵，我来缠住它们，你在旁边帮着打。$B$B接下这活我就动身，往东北边走出公司地盘就安全了。要是走散了，回笼子边再叫我。',
             u'人带回来了！先给他口热汤。账本的事，缓过气就说。', u'工人还没脱身。'),
    927018: (u'爆破记录', u'The Blasting Ledger', u'潜入速燃公司，从总监工身边偷出爆破账本。',
             u'工人说，爆破的账全记在一个本子上，总监工走哪儿带哪儿，就搁在他脚边的箱子上头。$B$B公司在前哨西南方的坡下。把账本拿回来，路上用这个包装东西。',
             u'好家伙，他们打算下个月把整座岛的根基炸开。这本账够让所有人明白了。', u'账本到手了吗？'),
    927019: (u'伐木机失控', u'Runaway Shredders', u'在公司外围毁掉3台失控伐木机。',
             u'公司的伐木机没人管了，在坡上横冲直撞。这铁家伙比打手耐揍得多。$B$B毁掉三台。血量见底就先撤。',
             u'三堆废铁。清静了。', u'伐木机还在转呢。'),
    927020: (u'总监工', u'Foreman Powderkeg', u'到速燃公司击杀总监工火药桶，然后向斥候老锅复命。',
             u'账本上每一笔爆破都是他签的字。不除掉他，明天还会有人替公司点火。$B$B他就在公司里，会扔火药。带足吃喝再去，挑件趁手的护具回来。',
             u'爆炸声停了。听，岛上从没这么安静过。这些护具你挑一件。', u'总监工还活着。'),
    927021: (u'营火边的消息', u'News for the Campfire', u'回暮谷森林营地向斥候瑞卡报告。',
             u'瑞卡该知道这些。沿原路往东回暮谷营地，把账本上的事告诉她。', u'公司栽了跟头……可账本上写着，他们挖走的潮晶不在仓库里。有人在地底下收走了它们。', u''),
    927022: (u'猎户的皮货', u'Pelts for the Hunter', u'在暮谷森林营地周围猎取8只幼豹。',
             u'营地里缺铺盖，夜里冷得睡不着。林子里的幼豹多得成灾。$B$B帮我打八只，皮子我来剥。',
             u'好皮子。今晚大伙能睡个安稳觉了。', u'皮子还不够。'),
    927023: (u'树人为何躁动', u'Restless Timberlings', u'在暮谷森林消灭8个躁动树人。',
             u'地底下一炸，树根跟着疼，树人就发了狂。看着可怜，可它们见人就扑。$B$B让八个安静下来吧。完事挑把家伙带走。',
             u'爆炸停了，它们大概也能慢慢静下来。挑吧。', u'林子里还在闹腾。')}
assert set(TEXT) == set(PLAN)


def write_quests():
    qids = ', '.join(map(str, QUESTS))
    for t in ('quest_template', 'quest_template_addon', 'quest_offer_reward', 'quest_request_items'):
        sql.append('DELETE FROM `%s` WHERE `ID` IN (%s);' % (t, qids))
    for t in ('quest_template_locale', 'quest_offer_reward_locale', 'quest_request_items_locale'):
        sql.append("DELETE FROM `%s` WHERE `ID` IN (%s) AND `locale` = 'zhCN';" % (t, qids))
    quest_rows, lrows, orw, orwz, req, reqz = [], [], [], [], [], []
    for i, (giver, ender, prev_, level, money, xp, objs, texts) in PLAN.items():
        zh, en, log, desc, done, waiting = TEXT[i]
        row = OD(ID=i, QuestType=2, QuestLevel=level, MinLevel=4, QuestSortID=ZONE, RewardNextQuest=0, RewardXPDifficulty=xp, RewardMoney=money, Flags=0, AllowableRaces=0,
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
        assert all(c in items and int(items[c]['RequiredLevel']) <= 7 for c in choice) and (not item[0] or item[0] in items), (i, choice)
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
    where = collections.defaultdict(list)
    for e, x, y, *_ in [tuple(s) for s in B1['spawns']] + spawns:
        where[e].append((x, y))
    for e, x, y, *_ in gos:
        where[-e].append((x, y))
    where[CREDIT] = [(WALK[-1][0], WALK[-1][1])]
    sql.append('DELETE FROM `quest_poi` WHERE `QuestID` IN (%s);' % qids)
    sql.append('DELETE FROM `quest_poi_points` WHERE `QuestID` IN (%s);' % qids)
    poi, points = [], []
    for i, p in PLAN.items():
        marks = [(-1, [(round(where[p[1]][0][0]), round(where[p[1]][0][1]))])]
        for k, (e, n) in enumerate(p[6]):
            xs, ys = [a for a, _ in where[e]], [b for _, b in where[e]]
            shape = [(round(min(xs)), round(min(ys))), (round(max(xs)), round(min(ys))), (round(max(xs)), round(max(ys))), (round(min(xs)), round(max(ys)))]
            marks.append((k, list(OD.fromkeys(shape))))
        for k, (obj, shape) in enumerate(marks):
            poi.append(OD(QuestID=i, id=k, ObjectiveIndex=obj, MapID=MAP, WorldMapAreaId=WMA, Floor=0, Priority=0, Flags=1))
            points.extend(OD(QuestID=i, Idx1=k, Idx2=n, X=x, Y=y) for n, (x, y) in enumerate(shape))
    insert('quest_poi', poi)
    insert('quest_poi_points', points)
    return quest_rows
