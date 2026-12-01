# -*- coding: utf-8 -*-
"""The quests of ZEPHQ3 (executed inside build.py in two parts: the plan first, the rows after the spawns)."""
ELAADRIN, VALENNIA, TALAANIS, DONDALLION, IAADARIA, FENDAAL = 252475, 252383, 252476, 253204, 253004, 273017
FILLION, FILLION_V, YORANA, TURNCOAT, VAL_ROAD, HYUSAA, VAL_SANCT, DENAARIS = 253284, 253285, 252378, 253372, 253844, 253576, 253590, 259084
AYESSA, MATRIARCH, ASSASSIN, SHRIEKLING, PILLAGER, HEALER, BRAWLER, BELGUILOS = 251968, 253283, 254626, 256092, 253511, 254596, 270201, 252666
GUARD_, CALLER, BLADE = 252762, 252763, 252765
SATCHEL, WINDSTONE = 581822, 616907
LORTHUNA = 264712
LISTEN, ESCORT, FOUND, CONFRONT, HOUSE, TRAITOR, CRYSTAL, REC_W, REC_H, REC_V = range(9251015, 9251025)
CREDIT_NAMES = [(LISTEN, u'倾听至高法师'), (ESCORT, u'护送菲里昂到安全处'), (FOUND, u'找到菲里昂'), (CONFRONT, u'击败大祭司洛苏娜'), (HOUSE, u'找到高地上的僻静屋子'),
                (TRAITOR, u'找到密教叛徒'), (CRYSTAL, u'查看水晶里的密谈'), (REC_W, u'说服塑风者'), (REC_H, u'说服高阶会'), (REC_V, u'向瓦伦妮亚复命')]
QUESTS = [92699, 92709, 92741, 92727, 92849, 92850, 99260, 92840, 92834, 92860, 93320, 98512, 92642, 92645, 92880, 92881, 92643, 92644, 94568, 92640, 93065, 92947,
          93958, 93835, 94369, 93089, 94946]
#        quest: giver (negative: an object), ender, previous, level, money, kill/click objectives, item objectives
PLAN = collections.OrderedDict([
    (92699, (VALENNIA, ELAADRIN, 92701, 9, 0, [], [])),
    (92709, (ELAADRIN, ELAADRIN, 92699, 10, 0, [(LISTEN, 1)], [])),
    (92741, (IAADARIA, IAADARIA, 92699, 11, 500, [(SHRIEKLING, 8)], [])),
    (92727, (DONDALLION, -SATCHEL, 92699, 10, 0, [], [])),
    (92849, (-SATCHEL, FILLION, 92727, 10, 300, [(FOUND, 1), (ESCORT, 1)], [])),
    (92850, (FILLION, FILLION_V, 92849, 10, 500, [(MATRIARCH, 1)], [])),
    (99260, (FILLION_V, ELAADRIN, 92850, 10, 0, [], [])),
    (92840, (ELAADRIN, ELAADRIN, 99260, 11, 500, [(-WINDSTONE, 6)], [])),
    (92834, (ELAADRIN, ELAADRIN, 92840, 11, 500, [(PILLAGER, 10)], [])),
    (92860, (ELAADRIN, VALENNIA, 92834, 11, 0, [], [])),
    (93320, (VALENNIA, YORANA, 92860, 11, 0, [], [])),
    (98512, (FENDAAL, FENDAAL, 0, 11, 500, [(ASSASSIN, 8)], [])),
    (92642, (YORANA, YORANA, 93320, 11, 450, [(HEALER, 4), (BRAWLER, 8)], [])),
    (92645, (YORANA, YORANA, 93320, 11, 600, [(BELGUILOS, 1)], [])),
    (92880, (YORANA, VALENNIA, 92645, 11, 0, [], [])),
    (92881, (VALENNIA, TALAANIS, 92880, 11, 0, [], [])),
    (92643, (TALAANIS, TURNCOAT, 92881, 11, 0, [(HOUSE, 1), (TRAITOR, 1)], [])),
    (92644, (TURNCOAT, TALAANIS, 92643, 11, 400, [], [])),
    (94568, (TALAANIS, TALAANIS, 92644, 11, 500, [(CRYSTAL, 1)], [])),
    (92640, (TALAANIS, VALENNIA, 94568, 11, 0, [(REC_W, 1), (REC_H, 1), (REC_V, 1)], [])),
    (93065, (VALENNIA, VAL_ROAD, 92640, 12, 0, [], [])),
    (92947, (VAL_ROAD, HYUSAA, 93065, 12, 700, [(GUARD_, 7), (CALLER, 7), (BLADE, 7)], [])),
    (93958, (HYUSAA, VAL_SANCT, 92947, 12, 300, [], [])),
    (93835, (VAL_SANCT, ELAADRIN, 93958, 12, 900, [(CONFRONT, 1)], [])),
    (94369, (ELAADRIN, TALAANIS, 93835, 12, 0, [], [])),
    (93089, (TALAANIS, ELAADRIN, 94369, 13, 0, [], [])),
    (94946, (ELAADRIN, DENAARIS, 93089, 13, 1000, [], []))])
assert list(PLAN) == QUESTS
#   new objects: display, name, size, quest, consumed on use, respawn seconds, type
OBJ = collections.OrderedDict([
    (WINDSTONE, (STONE_DISPLAY, u'Windstone Formation 风石阵列', 1.0, 92840, 1, 45, 10)),
    (SATCHEL, (323, u'Bloodstained Satchel 染血的背包', 1.0, 0, 0, 60, 2))])
# ---------------- rows
qt = {int(r['ID']): r for r in D['quest_template']}
zq = {int(r['ID']): r for r in D['quest_template_locale'] if r['locale'] == 'zhCN'}
ren = {int(r['ID']): r.get('RewardText') or '' for r in D['quest_offer_reward']}
clean = lambda s: (s or '').replace('\r', '').replace('\n', '$B').strip()
TITLES = {94946: u'启程：暴风城', 93065: u'备战', 98512: u'奥拉凯斯刺客'}
LOG = {
    92699: u'到瓦拉纳尔东南角的旅屋找至高法师伊拉德林·晚风。', 92709: u'和伊拉德林·晚风对话，听他讲高阶会的计划。',
    92741: u'到东北边的暗风森林消灭8只暗风尖啸幼兽。', 92727: u'沿瓦拉纳尔通往申达尔高地的西路寻找菲里昂·炎风的下落(地上有他染血的背包)。',
    92849: u'到背包北边的洞口找菲里昂，和他对话后护送他到南边的安全处。', 92850: u'回到洞里消灭尖啸女族长，然后回瓦拉纳尔找菲里昂。', 99260: u'向至高法师伊拉德林复命。',
    92840: u'到申达尔高地的瞰台立石，从6处风石阵列采集数据(点击发光的水晶)。', 92834: u'在瓦拉纳尔北边的阵风浆果低地消灭10名奥拉凯斯掠夺者。', 92860: u'向维和者队长瓦伦妮亚·风暴之拳报告。',
    93320: u'到阵风浆果低地的东部瞭望塔找尤拉娜·风苇。', 98512: u'在申达尔高地边境的屋子周围消灭8名奥拉凯斯刺客。', 92642: u'在瞭望塔山下消灭4名奥拉凯斯治疗者和8名奥拉凯斯打手。',
    92645: u'到山脚下的别墅消灭密教指挥官“破坏者”贝尔吉洛斯。', 92880: u'回瓦拉纳尔向瓦伦妮亚·风暴之拳报告。', 92881: u'找大长者塔拉尼斯·影歌谈话。',
    92643: u'到瓦拉纳尔西北高地的僻静屋子，找到投诚的密教徒。', 92644: u'把水晶带回给大长者影歌。', 94568: u'和大长者影歌对话，一起查看水晶里记录的密谈。',
    92640: u'分别说服塑风者的阿耶莎·晨歌和高阶会的伊拉德林参战，然后向瓦伦妮亚复命。', 93065: u'到瓦拉纳尔北门外的东边大路上与瓦伦妮亚会合。',
    92947: u'在阿基尔神殿消灭7名守卫、7名唤灵者和7名剑圣，然后到神殿台阶旁找休萨·疾风。', 93958: u'进入神殿内殿找瓦伦妮亚。',
    93835: u'让瓦伦妮亚送你穿过传送门到高处的尖塔，击败大祭司洛苏娜，然后回瓦拉纳尔向伊拉德林复命。', 94369: u'把尖塔上发生的一切告诉大长者影歌。',
    93089: u'准备好离开泽风岛时，去和伊拉德林谈谈。', 94946: u'找旅屋外码头边的破天船船长，乘船前往暴风城，向德纳里斯·星风报到。'}
TEXT = {92709: [u'倾听至高法师'], 92741: [u'消灭暗风尖啸幼兽'], 92849: [u'找到菲里昂', u'护送菲里昂到安全处'], 92850: [u'消灭尖啸女族长'], 92840: [u'采集风石数据'],
        92834: [u'消灭奥拉凯斯掠夺者'], 98512: [u'消灭奥拉凯斯刺客'], 92642: [u'消灭治疗者', u'消灭打手'], 92645: [u'消灭贝尔吉洛斯'], 92643: [u'找到僻静屋子', u'找到密教叛徒'],
        94568: [u'查看水晶'], 92640: [u'说服塑风者', u'说服高阶会', u'向瓦伦妮亚复命'], 92947: [u'消灭神殿守卫', u'消灭唤灵者', u'消灭剑圣'], 93835: [u'击败洛苏娜']}
DESC = {94946: u'我原本打算第一个踏上艾泽拉斯，可密教的事打乱了计划，我得在瓦拉纳尔多留一阵。别担心，我们的人德纳里斯·星风正在暴风城接应。趁我们收拾这边的事，你不妨去看看艾泽拉斯。$B$B准备好了就到旅屋外的码头找破天船船长，登船出发。',
        93089: u'请代我向伊拉德林道声谢，感谢高阶会为泽风岛所做的一切。我知道高阶会打算离开这座岛，衷心祝愿你们此行顺利。$B$B我只希望，无论高阶会找到什么样的办法，都能为我们带来这些年一直盼望的安宁。如果你打算和他们同行……这趟任务定会如虎添翼。$B$B愿风与你同在，$N。'}
REWARD = {
    92699: u'欢迎。拉西里尔用魔法给我捎过信，说你很有潜力。$B$B现在见到你本人，我明白他为什么让你来找我了。你身上的奥术光环很强。如今有这份天赋、又肯为拯救家园出力的人不多了。',
    92709: u'现在你明白了吗？重拾先祖的古老魔法，是解开泽风岛秘密、保住我们未来的钥匙。可要拯救家园，我们必须找回这几千年里失去的东西。$B$B艾泽拉斯就是钥匙。',
    92741: u'好大一堆爪子！我等不及要研究了。$B$B感谢你为高阶会出力，$C。',
    92727: u'<背包盖上有几点像是干了的血迹。你仔细看了看，盖子上还绣着一个名字：“菲里昂·炎风”。>',
    92849: u'谢……谢谢你，陌生人。我从瞰台立石回来时突然遭到塑风者伏击。他们把我拖到洞口丢下，我流着血，几乎没了知觉。昏过去之前最后看见的，是一头长翅膀的巨兽从洞里冲出来把我叼走。',
    92850: u'再次谢谢你，$N。这下瓦拉纳尔附近少了个大隐患。',
    99260: u'谢谢你救了菲里昂，$n。想必他告诉过你，他要取的数据有多重要。$B$B没有那些数据，打通前往艾泽拉斯的安全航道就成了问题。据我们的眼线说，塑风者自己搞到了穿越位面的办法，显然想独占这个秘密。',
    92840: u'让塑风者流血并非我所愿，但这场毫无意义的冲突全怪他们自己。我们本想和平地采集数据，他们却以暴力回应。$B$B消息已经传开，塑风者管这叫“屠杀”。',
    92834: u'高阶会向来以务实和理性自傲。理性告诉我们，多数时候避免冲突和伤亡才是上策。$B$B<伊拉德林的双眼亮起噼啪作响的奥术光芒。>$B$B……可密教把我们的谨慎当成了软弱，他们根本付不起这个错误的代价。',
    92860: u'贝拉萨恩的事我很难过。他是个好法师，也是泽风岛的忠仆。我们会为他报仇。$B$B看得出你急着出力。来，我们细说眼下的局势。',
    93320: u'眼下我们还顶得住，可他们人多，我们的战士开始累了。得想办法打破僵局，而且要快。',
    98512: u'你回来了就好。那帮奥拉凯斯看着个个是冷血杀手。$B$B多谢帮忙，回瓦拉纳尔时我会把你的功劳写进报告。',
    92642: u'你还活着？风神保佑，总算有件好事。',
    92645: u'贝尔吉洛斯死了？四风保佑你，$C。$B$B我们也许真能活着熬过这一关。',
    92880: u'<听你讲完东部瞭望塔的情况，瓦伦妮亚明显松了一口气。>$B$B感谢风神。',
    92881: u'我手头有件小事，正需要你这样的冒险者帮忙。',
    92643: u'<这个人显然已经死了，是你在屋外交手的那些刺客下的手。你蹲下查看尸体时，看见他身下有什么东西在反光……>',
    92644: u'你是说你赶到时叛徒已经死了？真是个坏消息。$B$B<你递上从尸体上找到的水晶。>$B$B有意思……',
    94568: u'派维和者去正面硬拼密教，在开阔地上我们讨不到便宜。$B$B得换个法子。',
    92640: u'眼下塑风者和高阶会关系紧张，可要执行这个计划，缺了哪一边都别想成。',
    93065: u'我们已经准备到不能再准备了。',
    92947: u'我们拼了命才打到这里，可还没完。',
    93958: u'<瓦伦妮亚看起来伤得很重。>',
    93835: u'我派了几名剩下的法师，确保瓦伦妮亚和她的部队也能撤出来。她现在应该在大长者影歌的住处休息。$B$B今天我们活下来了，可泽风岛如今脆弱得可怕，必须为将来早作打算。',
    94369: u'<听你讲完神殿上空发生的一切，以及伊拉德林离开泽风岛的打算，大长者影歌沉思良久。>$B$B这事我得再想想。往好处看，我们除掉了洛苏娜，密教群龙无首。家园还没有遭到入侵，按元素半神的时间算，那也许是多年以后的事。',
    93089: u'能得到大长者影歌的祝福，我很欣慰。密教已除，准备也已就绪，是时候了。$B$B通往艾泽拉斯的破天船航线已经试飞稳定，该启程了。',
    94946: u'啊，你到了，太好了。我们要在这里安顿一阵子，你可以先在城里转转。$B$B不过要当心，这片新大陆看着美好，没做好准备就乱跑可是很危险的。$B$B欢迎来到暴风城。'}
COMPLETE = {92699: u'瓦伦妮亚让你来的？', 92741: u'爪子带来了吗？', 92850: u'那头野兽解决了吗？', 92840: u'数据拿到了吗？', 92834: u'见一个杀一个，别手软。', 98512: u'那屋子附近还太平吗？',
            92642: u'治疗者解决了多少？', 92645: u'贝尔吉洛斯还活着吗？', 92947: u'神殿里还有不少敌人。', 93835: u'洛苏娜呢？'}
CHOICE = {92850: [9598, 2817, 9599], 92645: [5459, 15397, 15396], 92947: [5617, 6085, 10549], 93835: [7229, 15335, 5587]}
XP = {i: int(qt[i]['RewardXPDifficulty'] or 1) for i in QUESTS}
items_ = stock_ids('item_template')
assert all(x in items_ for v in CHOICE.values() for x in v)
for t in ('quest_template', 'quest_template_addon', 'quest_offer_reward', 'quest_request_items'):
    sql.append('DELETE FROM `%s` WHERE `ID` IN (%s);' % (t, qids))
for t in ('quest_template_locale', 'quest_offer_reward_locale', 'quest_request_items_locale'):
    sql.append("DELETE FROM `%s` WHERE `ID` IN (%s) AND `locale` = 'zhCN';" % (t, qids))
qrows, lrows, orw, orwz, req, reqz = [], [], [], [], [], []
has_cn = lambda s: any(u'一' <= ch <= u'鿿' for ch in s)
for i, (giver, ender, prev, level, money, objs, need) in PLAN.items():
    r, z = qt[i], zq.get(i, {})
    en_title = r['LogTitle']
    title = TITLES.get(i) or z.get('Title') or z.get('LogTitle') or en_title
    desc = DESC.get(i) or clean(z.get('Details') or z.get('QuestDescription'))
    en_desc = clean(r['QuestDescription'])
    assert desc and has_cn(desc), ('description not Chinese', i)
    log, reward = LOG[i], REWARD[i]
    text = TEXT.get(i, [u''] * len(objs))
    assert len(text) >= len(objs), i
    row = collections.OrderedDict(ID=i, QuestType=2, QuestLevel=level, MinLevel=1, QuestSortID=SORT, RewardNextQuest=0, RewardXPDifficulty=XP[i], RewardMoney=money, Flags=0,
                                  AllowableRaces=0, LogTitle=u'%s %s' % (en_title if i != 94946 else u'Passage to Stormwind', title), LogDescription=log,
                                  QuestDescription=desc + (u'$B$B' + en_desc if en_desc and i not in DESC else u''), QuestCompletionLog='', StartItem=0)
    lrow = collections.OrderedDict(ID=i, locale='zhCN', Title=title, Details=desc, Objectives=log)
    for k in range(1, 5):
        o = objs[k - 1] if k <= len(objs) else (0, 0)
        s = text[k - 1] if k <= len(objs) else ''
        row['RequiredNpcOrGo%d' % k], row['RequiredNpcOrGoCount%d' % k], row['ObjectiveText%d' % k] = o[0], o[1], s
        lrow['ObjectiveText%d' % k] = s
    for k in range(1, 3):
        row['RequiredItemId%d' % k], row['RequiredItemCount%d' % k] = 0, 0
    choice = CHOICE.get(i, [])
    for k in range(1, 4):
        row['RewardChoiceItemID%d' % k] = choice[k - 1] if k <= len(choice) else 0
        row['RewardChoiceItemQuantity%d' % k] = 1 if k <= len(choice) else 0
    qrows.append(row)
    lrows.append(lrow)
    en_reward = clean(ren.get(i)) if i not in (93089, 94946) else u''
    orw.append(collections.OrderedDict(ID=i, Emote1=1, RewardText=reward + (u'$B$B' + en_reward if en_reward else u'')))
    orwz.append(collections.OrderedDict(ID=i, locale='zhCN', RewardText=reward))
    c = COMPLETE.get(i)
    if c:
        req.append(collections.OrderedDict(ID=i, EmoteOnComplete=0, EmoteOnIncomplete=0, CompletionText=c))
        reqz.append(collections.OrderedDict(ID=i, locale='zhCN', CompletionText=c))
insert('quest_template', qrows)
insert('quest_template_addon', [collections.OrderedDict(ID=i, AllowableClasses=0, PrevQuestID=p[2], NextQuestID=0, ExclusiveGroup=0) for i, p in PLAN.items()])
insert('quest_template_locale', lrows)
insert('quest_offer_reward', orw)
insert('quest_offer_reward_locale', orwz)
insert('quest_request_items', req)
insert('quest_request_items_locale', reqz)
starts = sorted((p[0], i) for i, p in PLAN.items() if p[0] > 0)
gostarts = sorted((-p[0], i) for i, p in PLAN.items() if p[0] < 0)
ends = sorted((p[1], i) for i, p in PLAN.items() if p[1] > 0)
goends = sorted((-p[1], i) for i, p in PLAN.items() if p[1] < 0)
for t in ('creature_queststarter', 'creature_questender', 'gameobject_queststarter', 'gameobject_questender'):
    sql.append('DELETE FROM `%s` WHERE `quest` IN (%s);' % (t, qids))
insert('creature_queststarter', [collections.OrderedDict(id=e, quest=i) for e, i in starts])
insert('gameobject_queststarter', [collections.OrderedDict(id=e, quest=i) for e, i in gostarts])
insert('creature_questender', [collections.OrderedDict(id=e, quest=i) for e, i in ends])
insert('gameobject_questender', [collections.OrderedDict(id=e, quest=i) for e, i in goends])
# ---------------- map marks
at_ = {}
for s in B1['spawns'] + B2['spawns'] + spawns:
    at_.setdefault(s['entry'], []).append((s['x'], s['y'], s['map'] if 'map' in s else MAP))
for e, x, y, z, o in gos:
    at_.setdefault(-e, []).append((x, y, MAP))
for credit, who in ((LISTEN, ELAADRIN), (ESCORT, FILLION), (FOUND, FILLION), (CONFRONT, VAL_SANCT), (HOUSE, TURNCOAT), (TRAITOR, TURNCOAT), (CRYSTAL, TALAANIS),
                    (REC_W, AYESSA), (REC_H, ELAADRIN), (REC_V, VALENNIA)):
    at_[credit] = at_[who]


def box(p):
    cx, cy = sum(a for a, _, _ in p) / len(p), sum(b_ for _, b_, _ in p) / len(p)
    d = sorted(math.hypot(a - cx, b_ - cy) for a, b_, _ in p)
    near = [(a, b_) for a, b_, _ in p if math.hypot(a - cx, b_ - cy) <= max(30.0, d[int(len(d) * 0.85) if len(d) > 4 else len(d) - 1])]
    lo_x, hi_x = min(a for a, _ in near), max(a for a, _ in near)
    lo_y, hi_y = min(b_ for _, b_ in near), max(b_ for _, b_ in near)
    c = {(round(lo_x), round(lo_y)), (round(hi_x), round(lo_y)), (round(hi_x), round(hi_y)), (round(lo_x), round(hi_y))}
    return sorted(c, key=lambda t: math.atan2(t[1] - cy, t[0] - cx))


sql.append('DELETE FROM `quest_poi` WHERE `QuestID` IN (%s);' % qids)
sql.append('DELETE FROM `quest_poi_points` WHERE `QuestID` IN (%s);' % qids)
poi, pts = [], []
for i, p in PLAN.items():
    if p[1] == DENAARIS:
        marks = [(-1, [(round(CAPTAIN_AT[0]), round(CAPTAIN_AT[1]))])]       # on the isle: the way to board the ship
    else:
        e = at_[p[1]][0]
        marks = [(-1, [(round(e[0]), round(e[1]))])]
    for k, (e, n) in enumerate(p[5]):
        marks.append((k, box(at_[e])))
    for k, (obj, h) in enumerate(marks):
        poi.append(collections.OrderedDict(QuestID=i, id=k, ObjectiveIndex=obj, MapID=MAP, WorldMapAreaId=WMA, Floor=0, Priority=0, Flags=1))
        pts += [collections.OrderedDict(QuestID=i, Idx1=k, Idx2=n, X=x, Y=y) for n, (x, y) in enumerate(h)]
insert('quest_poi', poi)
insert('quest_poi_points', pts)
