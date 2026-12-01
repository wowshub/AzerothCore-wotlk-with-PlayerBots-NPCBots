# -*- coding: utf-8 -*-
"""FADEQ2A V1 package."""
import io, os, sys, pickle, hashlib, shutil

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
J = os.path.join
W = r'D:\_zsdc\fading\q2'
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
DAY = J(WS, '000Ascendupdate', '000Ascendupdate20261201')
NAME = u'claudefix_20261201_阶段FADEQ2A_V1_消逝群岛第二批_速燃公司和暮谷11个任务_Claude'
PKG = J(DAY, NAME)
assert not os.path.exists(PKG)
D = pickle.load(open(J(W, 'built.pkl'), 'rb'))
live = J(WS, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend', 'lua_scripts', 'RebornFadingIsle.lua')
assert not os.path.exists(live)
sha = lambda b: hashlib.sha256(b).hexdigest()


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(data.encode('utf-8') if isinstance(data, str) else data)


for src, dst in (('01_check_fadeq2a.sql', J(u'01_服务端_SQL', '01_check_fadeq2a.sql')), ('02_world_fadeq2a_v1.sql', J(u'01_服务端_SQL', '02_world_fadeq2a_v1.sql')),
                 ('undo_fadeq2a.sql', J(u'03_撤销', 'undo_fadeq2a.sql'))):
    write(J(PKG, dst), open(J(W, 'out', 'sql', src), 'rb').read())
write(J(PKG, u'02_覆盖到服务端lua_scripts', 'RebornFadingIsle.lua'), open(J(W, 'out', 'lua', 'RebornFadingIsle.lua'), 'rb').read())
os.makedirs(J(PKG, 'scripts'))
for f in ('ground.py', 'build.py', 'quests.py', 'sql.py', 'offline.py', 'verify.py', 'test_escort.py', 'RebornFadingIsle.lua', 'pack.py'):
    shutil.copyfile(J(W, f), J(PKG, 'scripts', f))
at = {}
for e, x, y, z, o, wd, resp in D['spawns']:
    at.setdefault(e, []).append((x, y, z))
for e, x, y, z, o, resp in D['gos']:
    at.setdefault(-e, []).append((x, y, z))


def go(e):
    p = at[e]
    x, y, z = min(p, key=lambda a: sum((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 for b in p))
    return '`.go xyz %.0f %.0f %.1f 907`' % (x, y, z + 1)


names = {e: v[1] for e, v in D['people'].items()}
names[9270009] = u'斥候瑞卡'
HOW = {927013: u'往西走到前哨', 927014: u'点 6 处引信', 927015: u'杀 10 个打手', 927016: u'沿路往里找到笼子边的工人', 927017: u'接任务即开始护送，路上两个追兵一个一个来',
       927018: u'总监工脚边点账本；给一个小包', 927019: u'毁 3 台伐木机', 927020: u'杀总监工；护具四选一', 927021: u'往东回暮谷', 927022: u'暮谷杀 8 只幼豹', 927023: u'杀 8 个树人；武器四选一'}
rows = '\n'.join(u'|%d|%d|%s|%s|%s|%s|' % (n, q['QuestLevel'], q['LogTitle'].split(' ')[-1], names[D['plan'][q['ID']][0]], names[D['plan'][q['ID']][1]], HOW[q['ID']])
                 for n, q in zip(range(13, 24), D['quests']))
places = [(u'前哨营地(斥候老锅、军需官、复活点)', 9270020), (u'被关的工人', 9270022), (u'总监工', 9270114), (u'爆破引信', -9270210), (u'失控伐木机', 9270113), (u'猎户阿木(暮谷营地)', 9270023), (u'暮谷幼豹', 9270115)]
spots_ = u'|地方|传送|\n|---|---|\n' + '\n'.join(u'|%s|%s|' % (n, go(e)) for n, e in places)
mob = u'|怪物|级|数量|\n|---|---|---|\n' + '\n'.join(u'|%s|%s|%d|' % (v[1], '%d' % v[2] if v[2] == v[3] else '%d–%d' % (v[2], v[3]), len(at[e])) for e, v in D['mobs'].items())
want = u'、'.join(map(str, D['want']))
write(J(PKG, u'README_覆盖与测试说明.md'), u'''# FADEQ2A V1：消逝群岛第二批——速燃公司与暮谷森林，任务 13–23(5–7 级)

状态：离线检查通过，**实机未测**。装服务端数据库和一个服务端脚本，客户端不用动。
前提：FADEQ1A V2(第一批)已装。

## 内容
|部分|内容|
|---|---|
|前哨营地(新)|在公司地盘外的平地：斥候老锅、军需官(补给与修理)、营火、复活点和灵魂医者|
|暮谷营地|加猎户阿木、营地厨子|
|怪物|7 种，含总监工首领；怪物不呼叫同伴|
|任务|11 个，其中一段护送|

## 安装
1. 停 worldserver。
2. world 库先跑 `01_服务端_SQL/01_check_fadeq2a.sql`，结果应为 **0、0、0、0、12**。
3. 跑 `02_world_fadeq2a_v1.sql`。guid 检查应为 OK，最后一行应为 **%(want)s**。
4. 把 `02_覆盖到服务端lua_scripts` 里的 `RebornFadingIsle.lua` 放进服务端 `lua_scripts`。
5. 启动 worldserver。

## 测试(从任务 12 交给瑞卡之后接着做)
|#|级|任务|接|交|怎么做|
|---|---|---|---|---|---|
%(rows)s

%(spots)s

%(mob)s

护送：接《带他出去》后工人自己动身。他有 700 血、会近战和火球术，追兵分两次各来一个且血量减到六成。走远超过 70 码或他倒下算失败，回笼子边和他对话重来。他走到公司地盘外就算完成(离前哨还有一段路，你自己回去交任务)。

请重点告诉我：
- 人物、引信、账本有没有悬空、陷进去或被建筑挡住点不到(附 `.go xyz`)。
- 护送全程他是否走在地面上、打完是否继续走、终点是否计数。
- 单人打总监工和伐木机吃不吃力。
- 做完是几级(第三批按这个定等级)。

## 和设计稿不同的地方
- 第一批做完已经 5 级，本批等级从 3–5 上调到 5–7。
- 加了公司外围的前哨营地，任务 13 改为"去前哨报到"，公司任务不用反复跑暮谷。
- 护送只走公司地盘内外约 90 码，不一直走回前哨。
- 引信、账本用点击物体；皮货改为猎杀计数。人物为原版外观替身。

## 撤销
停服，执行 `03_撤销/undo_fadeq2a.sql`，删除 `lua_scripts/RebornFadingIsle.lua`。

## 编号
任务 927013–927023；生物 9270020–9270024、9270111–9270117、9270121；物体 9270210–9270212；复活点 190707。
''' % dict(want=want, rows=rows, spots=spots_, mob=mob))
write(J(PKG, 'CHECKLIST.md'), u'''# 区域清单 FADEQ2A(消逝群岛第二批，2026-12-01)
|项|状态|
|---|---|
|任务 13–23、地图标记、中文|候选|
|人物与怪物外观|原版替身(候选)|
|站位高度|107 个摆放点和护送路点按地形+碰撞模型复查，0 异常|
|强度|单人：不呼叫同伴；护送一次一个追兵削血、同伴参战；首领 1 级火球术(候选)|
|经验、金币、掉落、商人|原版同级掉落表；首领护具几率(候选)；出口等级未模拟|
|复活点|前哨新增 190707|
|实机|未测|
|提交/发布|未做|
''')
write(J(PKG, 'memory.md'), u'''# FADEQ2A V1
- 2026-12-01 用户："这个修复好之后 继续下一批的任务我都测试完了"。第二批 11 任务 + 护送脚本 RebornFadingIsle.lua。
- 已读：协作说明末尾、台账末尾、开关清单(无开关)、port-retail-zone-end-to-end(含当天高度与护送教训)。
- 离线：类型检查 0、两次执行与撤销、链路目标、护送场景、107 点高度复查。实机未测。脚本 D:\\_zsdc\\fading\\q2。
''')
lines = []
for base_, _, fs in os.walk(PKG):
    for f_ in fs:
        full_ = J(base_, f_)
        lines.append('%s  %s' % (sha(open(full_, 'rb').read()), os.path.relpath(full_, PKG).replace('\\', '/')))
write(J(PKG, 'SHA256SUMS.txt'), '\n'.join(sorted(lines, key=lambda s: s[66:])) + '\n')
row = u'| 2026-12-01 | Claude | FADEQ2A V1：消逝群岛第二批(速燃前哨、公司与暮谷、任务 927013–927023、护送脚本) | 候选(实机未测) | world SQL、lua_scripts/RebornFadingIsle.lua；任务 927013–927023、生物 9270020–9270024/9270111–9270121、物体 9270210–9270212、复活点 190707 | 类型检查、两次执行与撤销、护送场景、107 点高度复查通过 | 000Ascendupdate/000Ascendupdate20261201/%s | 仅服务端 |\n' % NAME
p = J(WS, u'协作说明_并行开发.md')
b = open(p, 'rb').read()
assert b.endswith(b'\n') and u'FADEQ2A V1'.encode('utf-8') not in b
open(p, 'ab').write(row.replace(u'\n', u'\r\n').encode('utf-8'))
print(PKG)
