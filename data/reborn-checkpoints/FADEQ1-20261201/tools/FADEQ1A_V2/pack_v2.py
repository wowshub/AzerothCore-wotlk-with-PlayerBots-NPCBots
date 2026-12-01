# -*- coding: utf-8 -*-
"""FADEQ1A V1 package and the handoff note for the race creation page."""
import io, os, sys, pickle, hashlib, shutil

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
J = os.path.join
W = r'D:\_zsdc\fading\q1'
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
DAY = J(WS, '000Ascendupdate', '000Ascendupdate20261201')
NAME = u'claudefix_20261201_阶段FADEQ1A_V2_消逝群岛第一批_营地站位按实测地面_只装SQL_Claude'
PKG = J(DAY, NAME)
assert not os.path.exists(PKG)
D = pickle.load(open(J(W, 'built.pkl'), 'rb'))
sha = lambda b: hashlib.sha256(b).hexdigest()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(text.encode('utf-8') if isinstance(text, str) else text)


for src, dst in (('01_check_fadeq1a.sql', J(u'01_服务端_SQL', '01_check_fadeq1a.sql')), ('02_world_fadeq1a_v2.sql', J(u'01_服务端_SQL', '02_world_fadeq1a_v2.sql')),
                 ('undo_fadeq1a.sql', J(u'02_撤销', 'undo_fadeq1a.sql'))):
    write(J(PKG, dst), open(J(W, 'out', 'sql', src), 'rb').read())
os.makedirs(J(PKG, 'scripts'))
for f in ('build.py', 'floorlib.py', 'quests.py', 'offline.py', 'vfloor.py', 'pack_v2.py'):
    shutil.copyfile(J(W, f), J(PKG, 'scripts', f))
at = {}
for e, x, y, z, o, wd, resp in D['spawns']:
    at.setdefault(e, []).append((x, y, z))


def go(e):
    p = at[e]
    x, y, z = min(p, key=lambda a: sum((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 for b in p))
    return '`.go xyz %.0f %.0f %.1f 907`' % (x, y, z + 1)


HOW = {927001: u'对话', 927002: u'码头旁浅滩杀 6 只寄居蟹', 927003: u'水边点 6 个漂流箱', 927004: u'周围点 5 堆浮木', 927005: u'找导师学技能，去霉运港路上杀 4 只小野猪',
       927006: u'走到霉运港', 927007: u'镇西郊外杀 8 个打手', 927008: u'锯齿海岸杀 8 个鱼人', 927009: u'锯齿海岸点 5 块潮晶；武器六选一', 927010: u'镇里敲三口钟',
       927011: u'海岸南头杀头目；护具四选一', 927012: u'上山到暮谷找瑞卡；给 6 格包'}
names = {e: v[1] for e, v in D['people'].items()}
rows = '\n'.join(u'|%d|%d|%s|%s|%s|%s|' % (n, q['QuestLevel'], q['LogTitle'].split(' ')[-1], names[D['plan'][q['ID']][0]], names[D['plan'][q['ID']][1]], HOW[q['ID']])
                 for n, q in enumerate(D['quests'], 1))
mob = u'|怪物|级|数量|传送|\n|---|---|---|---|\n' + '\n'.join(u'|%s|%s|%d|%s|' % (v[1], '%d' % v[2] if v[2] == v[3] else '%d–%d' % (v[2], v[3]), len(at[e]), go(e)) for e, v in D['mobs'].items())
want = u'、'.join(map(str, D['want']))
write(J(PKG, u'README_覆盖与测试说明.md'), u'''# FADEQ1A V2：消逝群岛第一批——两个营地和前 12 个任务(1–4 级)

|版本|内容|
|---|---|
|V1|第一批完整内容。**不要再装**：港务官等浮空约 1 码，集市警钟悬在水面上方，复活点偏高|
|V2|内容同 V1；营地人物、警钟、邮箱、营火、复活点改按服务端碰撞模型实测的地面摆放。完整包，装没装过 V1 都直接装本包

状态：离线检查通过，**实机未测**。只装服务端数据库，客户端不用动。
前提：`FADE1A V1` + `FADE1B V1`(地图) 和 `TRAINER1A V3`(职业导师) 已装。

## 内容
|部分|内容|
|---|---|
|营地|协和码头(出生营地)：4 个任务人物、5 名流落者、13 个职业导师(各职业只看到自己的)、营火、复活点和灵魂医者|
||霉运港：港务官、旅店、杂货/武器/护甲商(可修理)、3 名护卫、邮箱|
||暮谷营地：斥候瑞卡(下一批的起点)|
|怪物|6 种，单人打法：怪物不呼叫同伴，彼此隔开，没有脚本伏击|
|任务|12 个，中英标题，全部种族、两个阵营可接|

## 安装
1. 停 worldserver。
2. world 库先跑 `01_服务端_SQL/01_check_fadeq1a.sql`，结果应为 **0、0、0、0、13、6**。不是就先别装，把结果发我。
3. 跑 `02_world_fadeq1a_v2.sql`。中间 guid 检查应为 OK，最后一行应为 **%(want)s**。
4. 启动 worldserver。

## 测试(新建一个号，不开 GM 模式)
先用 GM 号或命令传到出生点：`.tele FadingConcord`

|#|级|任务|接|交|怎么做|
|---|---|---|---|---|---|
%(rows)s

%(mob)s

请重点告诉我：
- 人物和物件有没有悬空、陷进地里或站在奇怪的地方。
- 本职业导师能不能右键直接开学习窗口(GM 模式下会看到全部叠在一起，属正常)。
- 漂流箱、浮木、潮晶、警钟能不能点、点了是否计数。
- 同级单人打怪吃不吃力，尤其咸鳍头目和会放电的鱼人先知。
- 做完 12 个任务是几级。

## 和设计稿不同的地方
- 任务 5 改为：学完技能后赶走 4 只小野猪(交给莫拉)，没有让导师收任务。
- 人物外观用原版现成 NPC 替身(斥候瑞卡现在是联盟女军官外形)。
- 建角直接出生在这里还没做(归 Codex，已写交接)；现在靠 GM 传送进岛。
- 结尾离岛的船在第四批。

## 撤销
停服，执行 `02_撤销/undo_fadeq1a.sql`。

## 编号
任务 927001–927012(预留到 927045)；生物 9270001–9270015、9270101–9270106(预留 9270001–9270199)；物体 9270201–9270206(预留到 9270299)；复活点 190706。
''' % dict(want=want, rows=rows, mob=mob))
write(J(PKG, 'CHECKLIST.md'), u'''# 区域清单 FADEQ1A(消逝群岛 907 第一批，2026-12-01；全部新种族可选练级区，两阵营)
|项|状态|
|---|---|
|客户端地图|已验收(FADE1 地图阶段)|
|服务端地面、复活点|地图阶段总体通过；本批加协和码头复活点(候选)|
|任务 1–12、地图标记、中文|候选|
|人物与怪物外观|原版替身(候选)|
|强度|同级单人设计：普通血量、不呼叫同伴、间距大于仇恨范围、先知用 1 级闪电箭、头目血量 1.6 倍(候选)|
|经验、金币、掉落、商人|原版低级掉落表与商人货物；头目带护具几率(候选)；出口等级未模拟，需实测|
|职业导师|复用 TRAINER1A|
|建角出生点、职业任务|归 Codex(交接已写)|
|实机|未测|
|提交/发布|未做|
''')
write(J(PKG, 'memory.md'), u'''# FADEQ1A V2
- V2：V1 营地站位取自寻路多边形，浮空/悬空(同泽风岛护送钻地问题)。改按 vmaps 碰撞模型+地形实测，62 个摆放复查 0 异常。
- 2026-12-01 用户确认设计("还是按照你的设计吧")并要求全部新种族可选练级点。第一批：服务端 SQL，全部原版模型/物品。
- 已读：协作说明末尾、台账末尾、开关文件清单(本批无开关)、port-retail-zone-end-to-end。
- 离线：类型检查 0、两次执行与撤销、任务链与目标数量、怪物间距。实机未测。脚本 D:\\_zsdc\\fading\\q1。
''')
lines = []
for base_, _, fs in os.walk(PKG):
    for f_ in fs:
        full_ = J(base_, f_)
        lines.append('%s  %s' % (sha(open(full_, 'rb').read()), os.path.relpath(full_, PKG).replace('\\', '/')))
write(J(PKG, 'SHA256SUMS.txt'), '\n'.join(sorted(lines, key=lambda s: s[66:])) + '\n')
def append(path, text, tag):
    b = open(path, 'rb').read()
    assert b.strip() and tag.encode('utf-8') not in b
    nl = b'\r\n' if b.count(b'\r\n') > b.count(b'\n') // 2 else b'\n'
    open(path, 'wb').write(b + (b'' if b.endswith(b'\n') else nl) + text.encode('utf-8').replace(b'\n', nl))


append(J(WS, u'协作说明_并行开发.md'), u'| 2026-12-01 | Claude | FADEQ1A V2：营地站位按碰撞模型实测地面重摆(替代 V1) | 候选(实机未测) | 仅 world SQL；编号同 V1 | 62 个摆放复查 0 异常；类型检查、两次执行与撤销通过 | 000Ascendupdate/000Ascendupdate20261201/%s | V1 不要再装 |\n' % NAME, 'FADEQ1A V2')
print(PKG)
