# -*- coding: utf-8 -*-
"""The quests of ZEPHQ2 (executed inside build.py in two parts: the plan first, the rows after the spawns)."""
AETHEEN, AONDA, HANAA, RATHIRIL, CORIELLA, INDARI, ZERRIL, TEERI, TALEEN = 251366, 251523, 252095, 251903, 254089, 251993, 251905, 251906, 251991
SANIA, JASAAN, VAANIEL, VALENNIA, TALAANIS, NYALAH, DANARII, ALVARION, AAMELIA_Q, CONSTRUCT = 251904, 257065, 252155, 252383, 252476, 257006, 252172, 252448, 252800, 250929
BOARD, NOTE, BODY_A, BODY_R, APPLE, DOWN, DUST, SUPPLY = 610954, 617704, 617674, 617675, 578937, 617839, 578959, 576179
EAVES_Q, STONES_Q = 9251013, 9251014
QUESTS = [92470, 92472, 92544, 93461, 92515, 92553, 92596, 94413, 92516, 92517, 93319, 93951, 93036, 92529, 92528, 92550, 93926, 93927, 93948, 92701, 93949,
          93317, 93318, 92551, 92679, 92682, 92683, 92684, 92685, 92693, 92698, 92703]
#        quest: giver (negative: an object), ender, previous, level, money, kill/click objectives, item objectives
PLAN = collections.OrderedDict([
    (92470, (AETHEEN, AETHEEN, 92471, 5, 120, [(250937, 8), (251115, 1)], [])),
    (92472, (AETHEEN, AONDA, 92470, 5, 0, [], [])),
    (92544, (HANAA, HANAA, 0, 5, 150, [(251145, 6), (251448, 4), (256935, 1)], [])),
    (93461, (AONDA, AONDA, 92472, 6, 0, [(RATHIRIL, 1), (CORIELLA, 1)], [])),
    (92515, (INDARI, INDARI, 0, 6, 200, [(251245, 10)], [])),
    (92553, (ZERRIL, ZERRIL, 0, 6, 180, [], [(6889, 3), (5469, 8)])),
    (92596, (RATHIRIL, RATHIRIL, 0, 6, 0, [(RATHIRIL, 1)], [])),
    (94413, (RATHIRIL, RATHIRIL, 92596, 6, 200, [(257532, 6)], [])),
    (92516, (TEERI, TEERI, 0, 7, 250, [(251291, 8), (251284, 6), (251261, 1)], [])),
    (92517, (AONDA, AONDA, 93461, 7, 280, [(251918, 10), (255534, 1)], [])),
    (93319, (TEERI, TEERI, 0, 7, 250, [(STONES_Q, 10)], [])),
    (93951, (TALEEN, TALEEN, 0, 7, 220, [(-DOWN, 8)], [])),
    (93036, (AONDA, SANIA, 92517, 8, 0, [], [])),
    (92529, (SANIA, JASAAN, 93036, 8, 0, [], [])),
    (92528, (JASAAN, AONDA, 92529, 8, 200, [(EAVES_Q, 1)], [])),
    (92550, (AONDA, AONDA, 92528, 8, 400, [(252068, 6), (251662, 4), (251966, 1)], [])),
    (93926, (AONDA, VAANIEL, 92528, 8, 0, [], [])),
    (93927, (VAANIEL, AONDA, 93926, 8, 350, [(-NOTE, 1), (256966, 1), (-BODY_R, 1), (-BODY_A, 1)], [])),
    (93948, (AONDA, TALAANIS, 93927, 9, 300, [], [])),
    (92701, (AONDA, VALENNIA, 93927, 9, 0, [], [])),
    (93949, (VALENNIA, VALENNIA, 92701, 8, 350, [(251727, 8)], [])),
    (93317, (NYALAH, NYALAH, 0, 9, 350, [], [(2674, 6)])),
    (93318, (-BOARD, DANARII, 0, 9, 500, [(254589, 1)], [])),
    (92551, (DANARII, DANARII, 93318, 8, 350, [(-SUPPLY, 10)], [])),
    (92679, (ALVARION, AAMELIA_Q, 0, 9, 0, [], [])),
    (92682, (AAMELIA_Q, AAMELIA_Q, 92679, 9, 350, [(-APPLE, 10), (252802, 5)], [])),
    (92683, (AAMELIA_Q, AAMELIA_Q, 92679, 9, 300, [(-DUST, 5)], [])),
    (92684, (AAMELIA_Q, AAMELIA_Q, 92679, 9, 350, [(251707, 7)], [])),
    (92685, (AAMELIA_Q, AAMELIA_Q, 92684, 9, 400, [(252820, 7)], [])),
    (92693, (AAMELIA_Q, AAMELIA_Q, 92685, 9, 600, [(252863, 1)], [])),
    (92698, (CONSTRUCT, AAMELIA_Q, 92679, 9, 150, [], [])),
    (92703, (AAMELIA_Q, ALVARION, 92693, 9, 450, [], []))])
assert list(PLAN) == QUESTS
#   new objects: display, name, size, quest, consumed on use, respawn seconds, type
OBJ = collections.OrderedDict([
    (APPLE, (1928, u'Ripe Stormapple 成熟的风暴苹果', 0.9, 92682, 1, 30, 10)),
    (DOWN, (3651, u'Hippogryph Down 角鹰兽绒毛', 1.5, 93951, 1, 30, 10)),
    (DUST, (250, u'Flutterfly Dust 扑翼蝶鳞粉', 0.8, 92683, 1, 30, 10)),
    (SUPPLY, (323, u'Stolen Supplies 被偷走的补给品', 1.0, 92551, 1, 30, 10)),
    (NOTE, (220, u'Bloody Note 带血的便笺', 0.8, 93927, 0, 60, 10)),
    (BODY_A, (211, u'Arvensus Shadowsong 阿文苏斯·影歌的遗体', 1.0, 93927, 0, 60, 10)),
    (BODY_R, (211, u'Raani Windgazer 拉妮·望风的遗体', 1.0, 93927, 0, 60, 10)),
    (BOARD, (17, u'Bounty: Vulgara 悬赏告示：贪得无厌的乌尔加拉', 1.0, 0, 0, 180, 2))])
# ---------------- rows
qt = {int(r['ID']): r for r in D['quest_template']}
loc = lambda t, f: {int(r['ID']): r.get(f) or '' for r in D[t] if r['locale'] == 'zhCN'}
zq = {int(r['ID']): r for r in D['quest_template_locale'] if r['locale'] == 'zhCN'}
rz = loc('quest_offer_reward_locale', 'RewardText')
cz = loc('quest_request_items_locale', 'CompletionText')
ren = {int(r['ID']): r.get('RewardText') or '' for r in D['quest_offer_reward']}
cen_ = {int(r['ID']): r.get('CompletionText') or '' for r in D['quest_request_items']}
clean = lambda s: (s or '').replace('\r', '').replace('\n', '$B').replace('Warriror', '$N').strip()
LOG = {
    92470: u'在森达尔林地消灭8只乌萨拉食腐者和巢穴之母乌萨娜(取她的头颅)。',
    92515: u'在申达尔高地消灭10只傲爪(取它们的毛皮)。',
    92553: u'从角鹰兽身上收集3枚小蛋，从疾风陆行鸟身上收集8份陆行鸟肉。',
    92596: u'和拉西里尔·日矛对话，选择“坐下来倾听”。',
    93319: u'消灭申达尔高地北边瀑布洞穴里的高地强盗，夺回10块风之石。',
    93951: u'在申达尔村东南的角鹰兽巢地捡8根角鹰兽绒毛(点击地上的羽毛)。',
    92529: u'去法拉斯村入口附近向传教士贾萨安报到。小心，村里的密教徒并不认识你。',
    92528: u'去法拉斯村北边的旅店，靠近正在谈话的高阶女祭司，偷听密教的计划。',
    93926: u'到西部瞭望塔找维和者瓦尼尔。',
    93927: u'在西部瞭望塔：捡起带血的便笺，消灭塔顶的天空祭司安德斯，从两名阵亡者的遗体上取回拉妮的羽毛和影歌图章。',
    92701: u'到泽风岛东南边的瓦拉纳尔，向瓦伦妮亚·风暴之拳报告。',
    93949: u'在瓦拉纳尔周围消灭8只天空跳跃者(带窃听结界的虫子分不出来，见到就打)。',
    93317: u'从风歌湖边和河里的风歌爬行者身上收集6块螃蟹肉。',
    92551: u'在法拉斯村收集10包被偷走的补给品。',
    92679: u'到瓦拉纳尔西边低地的风野果园找阿米莉亚·风野。',
    92683: u'在阵风浆果低地收集5堆扑翼蝶鳞粉(点击地上的鳞粉)。',
    92684: u'在阵风浆果低地消灭7只暴躁的疾风陆行鸟(取里脊肉)。',
    92685: u'在阵风浆果低地消灭7名拦路强盗(取沾血的面罩)。',
    92693: u'和阿米莉亚·风野对话，说你准备好了，打败来收账的“重锤”费劳。'}
DESC = {92683: u'我想你肯定注意到果园外边那些巨大的扑翼蝶了吧？它们不仅好看，翅膀上的鳞粉在家里也大有用处。它们飞过的地方会落下一堆堆鳞粉，替我去收集一些回来。'}
TEXT = {92470: [u'消灭乌萨拉食腐者', u'消灭乌萨娜'], 92544: [u'消灭奥拉凯斯蛮兵', u'消灭奥拉凯斯新教徒', u'消灭马尔杜科·碎云'], 93461: [u'与拉西里尔·日矛交谈', u'与科里埃拉·平风交谈'],
        92515: [u'消灭傲爪'], 92596: [u'倾听拉西里尔·日矛'], 94413: [u'击退塑风者见习先知'], 92516: [u'消灭幼年角鹰兽', u'消灭角鹰兽保卫者', u'消灭角鹰兽雌兽'], 92517: [u'消灭高地强盗', u'消灭“恶风”本尼克'],
        93319: [u'夺回风之石'], 93951: [u'捡起角鹰兽绒毛'], 92528: [u'偷听密教的计划'], 92550: [u'消灭风暴召唤者', u'消灭活体闪电', u'消灭指挥官塞克拉斯'],
        93927: [u'阅读带血的便笺', u'消灭天空祭司安德斯', u'取回拉妮的羽毛', u'取回影歌图章'], 93949: [u'消灭天空跳跃者'], 93318: [u'消灭乌尔加拉'], 92551: [u'取回补给品'],
        92682: [u'采摘风暴苹果', u'消灭饥饿的强盗'], 92683: [u'收集鳞粉'], 92684: [u'消灭暴躁的疾风陆行鸟'], 92685: [u'消灭拦路强盗'], 92693: [u'打败费劳']}
REWARD = {
    93461: u'见过拉西里尔了？很好。如今高阶会和塑风者之间关系很僵，不过在申达尔大家还算客气——至少在村子里是这样。野外发生的事，就留在野外吧。$B$B既然办完了，你看着像是闲不住的人。我手头正有几件事，愿不愿意帮个忙？',
    92596: u'高阶会的使命关系到我们族人的存亡。我们敬重元素恩主，但必须面对现实：它们已经离开，从此只能靠自己。$B$B内有奥拉凯斯这样的威胁，外有位面的安危难料。身为艾德拉希尔上层精灵的后裔，我们注定要运用天赋，让申多雷重新自立。',
    94413: u'有时候我真分不清，奥拉凯斯密教的盲目狂热，和塑风者的顽固守旧，到底哪个更糟。$B$B他们若真相信风会指引我们，就该感觉到风往哪边吹，顺风而行才对。',
    93948: u'我……很难过听到侄子的死讯。谢谢你找回它，送到我手里。$B$B高地上像你这样能干的年轻人可不多见。要是想找事做，去找本地的维和者队长瓦伦妮亚·风暴之拳吧。如今我们正缺人手。',
    92701: u'<瓦伦妮亚读着信，脸色越来越沉。>$B$B阿翁达既然信得过你，信里又对你赞不绝口，那我也试着信你。在多谈之前，我得先召集手头仅剩的几名维和者，商量密教打到这儿时该怎么办。先在瓦拉纳尔安顿下来吧。$B$B要是闲不住，城里需要帮手的人多得是。',
    93949: u'瓦拉纳尔周围这种虫子肯定还有，不过每踩死一只带结界的，城里就安全一分。',
    93317: u'风神保佑，这肉看着太棒了！$B$B多谢你，$C。',
    92679: u'<阿米莉亚听你讲完阿尔瓦里昂的近况。>$B$B至少他在瓦拉纳尔是安全的。$B$B陌生人，我不想这么说，可我那傻丈夫多半是把你叫来白白送死。你要是还有点理智，现在就走吧，这不是你的仗。',
    92682: u'我在窗口看着你收拾了那些强盗。身手不错。',
    92683: u'这东西沾得到处都是，你大概得抖好几个星期的裤腿。不过真的很感谢，这事在我清单上拖很久了。$B$B别问我拿它做什么。就是做点这个那个，别操心。',
    92684: u'好大的里脊肉！你在外面放倒的肯定是些大家伙。',
    92685: u'我说越血淋淋越好，你还真听进去了。很好，说明你让他们吃了苦头。$B$B说正经的，谢谢你做的一切。这几个星期我在农场里浑浑噩噩，像在等死。现在我又开始有盼头了。$B$B费劳随时会到，剩下的就是出去面对他们。你愿意陪我走到最后吗？',
    92693: u'我……不敢相信结束了。让我缓一缓，心都快跳出来了。',
    92698: u'那台构造体？它在田里晃了几十年了，大概从风元素离开我们那时起。阿尔瓦里昂猜它以前是往集市运收成的，或者在这里还不是果园的时候照看牲口。$B$B从前这些构造体由塑风者维护。我们说过要请他们来看看，可一直不算急事，如今也就随它去了。',
    92703: u'<你讲完果园里发生的一切，阿尔瓦里昂的眼里涌出了泪水。>$B$B朋友，我不知道该怎么谢你。我来瓦拉纳尔找希望，本以为多半是徒劳，却找到了一位英雄——真正的英雄，就像来天空之墙之前那些故事里讲的一样。$B$B我永远不会忘记你为我们做的事。风野家永远欢迎你。'}
COMPLETE = {93461: u'这地方不大，但它是家。', 92596: u'这片土地正在改变，也许最后会带来好事。', 93948: u'你给我带了什么？哦……不。', 92701: u'阿翁达的信？那个精明的高地人又在忙什么？',
            92679: u'什么？阿尔瓦里昂还活着？', 92682: u'这些强盗互相算计、偷自己人东西的本事，比偷老百姓还大。', 92684: u'我都想不起上一顿正经肉是什么时候吃的了。', 92693: u'天空之墙里的风暴苹果全给你，也还不清这份情。'}
CHOICE = {92470: [9598, 2817, 9599], 92517: [4939, 4947, 3446], 92550: [5459, 15397, 15396], 93927: [15399, 6084, 10549], 93318: [5617, 6085, 10549], 92693: [7229, 15335, 5587]}
XP = {i: int(qt[i]['RewardXPDifficulty'] or 1) for i in QUESTS}
items_ = stock_ids('item_template')
assert all(x in items_ for v in CHOICE.values() for x in v) and all(i in items_ for p in PLAN.values() for i, n in p[6])
for t in ('quest_template', 'quest_template_addon', 'quest_offer_reward', 'quest_request_items'):
    sql.append('DELETE FROM `%s` WHERE `ID` IN (%s);' % (t, qids))
for t in ('quest_template_locale', 'quest_offer_reward_locale', 'quest_request_items_locale'):
    sql.append("DELETE FROM `%s` WHERE `ID` IN (%s) AND `locale` = 'zhCN';" % (t, qids))
qrows, lrows, orw, orwz, req, reqz = [], [], [], [], [], []
for i, (giver, ender, prev, level, money, objs, need) in PLAN.items():
    r, z = qt[i], zq.get(i, {})
    en_title, title = r['LogTitle'], z.get('LogTitle') or r['LogTitle']
    desc = DESC.get(i) or clean(z.get('QuestDescription')) or clean(r['QuestDescription'])
    en_desc = clean(r['QuestDescription'])
    log = LOG.get(i) or z.get('LogDescription') or r['LogDescription']
    assert log and '$1oa' not in log, i
    reward = REWARD.get(i) or clean(rz.get(i)) or clean(ren.get(i))
    assert reward and any(u'一' <= ch <= u'鿿' for ch in reward), ('reward not Chinese', i)
    text = TEXT.get(i, [u''] * len(objs))
    assert len(text) >= len(objs), i
    row = collections.OrderedDict(ID=i, QuestType=2, QuestLevel=level, MinLevel=1, QuestSortID=SORT, RewardNextQuest=0, RewardXPDifficulty=XP[i], RewardMoney=money, Flags=0,
                                  AllowableRaces=0, LogTitle=u'%s %s' % (en_title, title), LogDescription=log, QuestDescription=desc + (u'$B$B' + en_desc if en_desc and en_desc != desc else u''),
                                  QuestCompletionLog='', StartItem=0)
    lrow = collections.OrderedDict(ID=i, locale='zhCN', Title=title, Details=desc, Objectives=log)
    for k in range(1, 5):
        o = objs[k - 1] if k <= len(objs) else (0, 0)
        s = text[k - 1] if k <= len(objs) else ''
        row['RequiredNpcOrGo%d' % k], row['RequiredNpcOrGoCount%d' % k], row['ObjectiveText%d' % k] = o[0], o[1], s
        lrow['ObjectiveText%d' % k] = s
    for k in range(1, 3):
        row['RequiredItemId%d' % k], row['RequiredItemCount%d' % k] = need[k - 1] if k <= len(need) else (0, 0)
    choice = CHOICE.get(i, [])
    for k in range(1, 4):
        row['RewardChoiceItemID%d' % k] = choice[k - 1] if k <= len(choice) else 0
        row['RewardChoiceItemQuantity%d' % k] = 1 if k <= len(choice) else 0
    qrows.append(row)
    lrows.append(lrow)
    en_reward = clean(ren.get(i))
    orw.append(collections.OrderedDict(ID=i, Emote1=1, RewardText=reward + (u'$B$B' + en_reward if en_reward and en_reward != reward else u'')))
    orwz.append(collections.OrderedDict(ID=i, locale='zhCN', RewardText=reward))
    c = COMPLETE.get(i) or clean(cz.get(i))
    if c and c != 'None':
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
ends = sorted((p[1], i) for i, p in PLAN.items())
for t in ('creature_queststarter', 'creature_questender', 'gameobject_queststarter'):
    sql.append('DELETE FROM `%s` WHERE `quest` IN (%s);' % (t, qids))
insert('creature_queststarter', [collections.OrderedDict(id=e, quest=i) for e, i in starts])
insert('gameobject_queststarter', [collections.OrderedDict(id=e, quest=i) for e, i in gostarts])
insert('creature_questender', [collections.OrderedDict(id=e, quest=i) for e, i in ends])
# ---------------- map marks
at_ = {}
for s in B1['spawns'] + spawns:
    at_.setdefault(s['entry'], []).append((s['x'], s['y']))
for e, x, y, z, o in gos:
    at_.setdefault(-e, []).append((x, y))
at_[EAVES_Q] = at_[252076]
at_[STONES_Q] = at_[251918]
at_[252863] = at_[AAMELIA_Q]


def box(p):
    cx, cy = sum(a for a, _ in p) / len(p), sum(b_ for _, b_ in p) / len(p)
    #   drop stragglers far from the middle so the mark stays on the quest's place
    d = sorted(math.hypot(a - cx, b_ - cy) for a, b_ in p)
    near = [(a, b_) for a, b_ in p if math.hypot(a - cx, b_ - cy) <= max(30.0, d[int(len(d) * 0.85) if len(d) > 4 else len(d) - 1])]
    lo_x, hi_x = min(a for a, _ in near), max(a for a, _ in near)
    lo_y, hi_y = min(b_ for _, b_ in near), max(b_ for _, b_ in near)
    c = {(round(lo_x), round(lo_y)), (round(hi_x), round(lo_y)), (round(hi_x), round(hi_y)), (round(lo_x), round(hi_y))}
    return sorted(c, key=lambda t: math.atan2(t[1] - cy, t[0] - cx))


ITEM_FROM = {6889: (251291, 251284, 251261), 5469: (251661,), 2674: (254588,)}
sql.append('DELETE FROM `quest_poi` WHERE `QuestID` IN (%s);' % qids)
sql.append('DELETE FROM `quest_poi_points` WHERE `QuestID` IN (%s);' % qids)
poi, pts = [], []
for i, p in PLAN.items():
    marks = [(-1, [tuple(map(round, at_[p[1]][0]))])]
    for k, (e, n) in enumerate(p[5]):
        marks.append((k, box(at_[e])))
    for k, (item, n) in enumerate(p[6]):
        marks.append((4 + k, box([xy for e in ITEM_FROM[item] for xy in at_[e]])))
    for k, (obj, h) in enumerate(marks):
        poi.append(collections.OrderedDict(QuestID=i, id=k, ObjectiveIndex=obj, MapID=MAP, WorldMapAreaId=WMA, Floor=0, Priority=0, Flags=1))
        pts += [collections.OrderedDict(QuestID=i, Idx1=k, Idx2=n, X=x, Y=y) for n, (x, y) in enumerate(h)]
insert('quest_poi', poi)
insert('quest_poi_points', pts)
