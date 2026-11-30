# -*- coding: utf-8 -*-
"""Put GIL5A V1 into today's folder (world SQL and one Lua script, no client files)."""
import io, os, sys, shutil, hashlib, pickle, subprocess

sys.stdout.reconfigure(encoding='utf-8')
J = os.path.join
W = r'D:\_zsdc\gil\b5'
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
SRV = J(WS, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend')
NAME = u'claudefix_20261129_阶段GIL5A_V1_吉尔尼斯第五批_海岸到薇儿外婆15个任务_Claude'
PKG = J(WS, '000Ascendupdate', '000Ascendupdate20261129', NAME)
assert not os.path.exists(PKG), 'package exists'
rd = lambda p: open(p, 'rb').read()
sha = lambda b: hashlib.sha256(b).hexdigest()
S = pickle.load(open(J(W, 'sql.pkl'), 'rb'))
t = subprocess.run([sys.executable, J(W, 'test_lua.py')], capture_output=True, text=True, encoding='utf-8', errors='replace')
assert 'checks passed' in t.stdout, t.stderr
n_lua = t.stdout.strip().split()[-1]
assert not os.path.exists(J(SRV, 'lua_scripts', 'RebornGilneasShore.lua'))


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='\n').write(text)


def copy(src, *dst):
    to = J(PKG, *dst)
    os.makedirs(os.path.dirname(to), exist_ok=True)
    shutil.copyfile(src, to)


for f in ('01_check_gil5a.sql', '02_world_gil5a_v1.sql'):
    copy(J(W, 'sql', f), u'01_服务端_SQL', f)
copy(J(W, 'sql', 'RebornGilneasShore.lua'), u'02_覆盖到服务端lua_scripts', 'RebornGilneasShore.lua')
copy(J(W, 'sql', 'undo_gil5a.sql'), u'03_撤销', 'undo_gil5a.sql')
for f in ('extract.py', 'show.py', 'npcs.py', 'floor.py', 'deck.py', 'texts.py', 'build_sql.py', 'test_lua.py', 'pack.py'):
    copy(J(W, f), 'scripts', f)
want = u'、'.join(str(v) for v in S['want'])
w = S['where']


def go(p, up=1.5):
    return '`.go xyz %.0f %.0f %.1f 12654`' % (p[0], p[1], p[2] + up)


abom = next(s for s in S['spawns'] if s['entry'] == 36231)
soldier = next(s for s in S['spawns'] if s['entry'] == 36236)
watch = next(s for s in S['spawns'] if s['entry'] == 36440)
cata = next(s for s in S['spawns'] if s['entry'] == 36283)
pt = lambda s: (s['x'], s['y'], s['z'])
rows = [
    (u'单枪匹马可打不过', u'暮湾镇外的利亚姆', u'利亚姆', u'站在憎恶旁点火药桶，炸 4 只', go(pt(abom))),
    (u'稳住阵脚', u'利亚姆', u'格温', u'走过去', go(w[34571])),
    (u'艾伦家的地窖', u'格温', u'地窖里的高弗雷', u'走过去', go(w[36290], 0.5)),
    (u'救救孩子们！', u'地窖里的梅琳达', u'梅琳达', u'和 3 个孩子对话', go(w[36287])),
    (u'释放野兽', u'高弗雷', u'高弗雷', u'杀 8 名步兵或水手', go(pt(soldier))),
    (u'海上双雄', u'高弗雷', u'高弗雷', u'点投石车选船，杀两个船长', go(pt(cata))),
    (u'群狼之首', u'高弗雷', u'高弗雷', u'杀黑暗游侠(猎犬助战)', go(w[36312])),
    (u'大地崩裂', u'高弗雷', u'农场的利亚姆', u'走过去', go(w[36451])),
    (u'喘不过气', u'利亚姆', u'利亚姆', u'点倒地哨兵带回来，4 名', go(pt(watch))),
    (u'撤离', u'利亚姆', u'格温', u'走回暮湾镇', go(w[34571])),
    (u'薇儿外婆', u'格温', u'薇儿外婆', u'走过去', go(w[36458])),
    (u'外婆真是糊涂了', u'薇儿外婆', u'薇儿外婆', u'点地上的书', go(w[9196473])),
    (u'这身衣服见不得人', u'薇儿外婆', u'薇儿外婆', u'点挂着的衣服', go(w[9196472], 0.2)),
    (u'外婆的猫', u'薇儿外婆', u'薇儿外婆', u'点小猫，打退偷袭者后再点', go(w[36459])),
    (u'准备出发', u'薇儿外婆', u'格温', u'走回暮湾镇', go(w[34571])),
]
table = u'\n'.join(u'| %d | %s | %s | %s | %s | %s |' % ((n,) + r) for n, r in enumerate(rows, 1))

put(J(PKG, u'README_覆盖与测试说明.md'), u'''# GIL5A V1：吉尔尼斯第五批——海岸、艾伦农场到薇儿外婆，15 个任务

状态：离线检查通过，**实机未测**。**只改服务端**：world SQL 加 1 个 Lua 脚本。客户端不用换补丁，不需要编译程序。

前提：GIL4A V1(上一批)的客户端、服务端文件和 SQL 已装。

## 任务线

《坚守防线》交给利亚姆后，他身上还有《单枪匹马可打不过》。**两个都交了**才会出现《稳住阵脚》。地窖里的高弗雷同时给的《释放野兽》和《海上双雄》也要**两个都交**才出现《群狼之首》。《救救孩子们！》是支线，不影响后面。

| # | 任务 | 接 | 交 | 怎么做 | 传送(测试用) |
|---|---|---|---|---|---|
%s

做完《准备出发》后暂时没有任务了，下一批从《前往格雷迈恩庄园》继续。

## 安装

1. 退出游戏，删除客户端 `Cache` 目录。
2. 对 `acore_world` 执行 `01_服务端_SQL/01_check_gil5a.sql`，应为 **0、0、0、1、1**。不符就停下，把结果发我。
3. 停 worldserver。
4. 把 `02_覆盖到服务端lua_scripts/RebornGilneasShore.lua` 复制到服务端 `lua_scripts`。
5. 执行 `01_服务端_SQL/02_world_gil5a_v1.sql`，读回应为 **%s**。
6. 启动 worldserver。

和 GILFORMS1A(双形态)互不影响，先装哪个都可以。

## 测试重点(关掉 GM 模式)

- 按顺序做，哪一步没有感叹号、交不了、走不过去，告诉我任务名并截图。
- 火药桶：站在憎恶旁边点桶，憎恶应立刻被炸死并计数。
- 投石车：出菜单选船，传送到甲板；能否从甲板走到船舱里的船长身边，打完能否跳海游回岸上。
- 黑暗游侠：开打后有 4 只猎犬帮忙，任务计数是否 +1。
- 倒地哨兵：点了会不会站起来跟着走，带到利亚姆身边是否计数；有没有卡在半路。
- 猫：第一次点出现偷袭者，打死后再点完成。
- 书、衣服、地窖里的两个人：位置有没有悬空或埋进地里。

## 和原版不一样的地方

| 原版 | 本批 |
|---|---|
| 抱起火药桶扔向憎恶 | 站在旁边点桶，直接炸最近的一只(45 码内)；憎恶旁各加了一个桶 |
| 先杀操作员，坐投石车飞过去 | 点投石车选船，直接传送到甲板 |
| 用哨子召唤猎犬 | 开打自动出现 |
| 交《群狼之首》时大地震、地形下沉被海水淹没 | **地形不变**，没有海水 |
| 在水里救溺水的哨兵 | 哨兵倒在原来那片地上，点他跟着走 |
| 拾取书、衣服、猫三件任务物品 | 点物体 / 点猫直接计数，不进背包 |
| 人物随进度出现和消失 | 固定站位；投石车、步兵一直在 |
| 任务奖励装备 | 没做 |

火药桶、书、衣服和部分人物(梅琳达、薇儿外婆、被遗忘者)用客户端自带的外观。中文任务文字是自译的。

## 撤销

1. 停 worldserver，删除 `lua_scripts/RebornGilneasShore.lua`。
2. 执行 `03_撤销/undo_gil5a.sql`(acore_world)，启动 worldserver。

撤销会把《坚守防线》的后续设置改回装本包之前的值。
''' % (table, want))

put(J(PKG, 'CHECKLIST.md'), u'''# GIL5A V1 检查清单(2026-11-29)

| 项目 | 结果 | 证据 |
|---|---|---|
| 零售数据 | 任务、发放交付、目标、场景阶段取自 LoreWalkerTDB；中文为自译 | scripts/extract.py, texts.py |
| 顺序 | 按零售任务链与阶段条件；两处“两个都要交”用负的互斥组 | build_sql.py |
| 链路模拟 | 按服务端可接规则依次走完 15 个，发放与交付者在场且带任务标记 | build_sql.py |
| 服务端地面 | 任务人物、怪、投石车、桶在重建后的寻路网格上有地面；两艘船甲板与船长在同一连通块 | floor.py, deck.py |
| 怪与目标一致 | 步兵/水手记同一计数；憎恶正常击杀和炸桶都计数 | creature_template.KillCredit1 |
| 成群怪 | 按间距去重，主动距离 10 码、不呼叫同伴，任务人物周围清空 | build_sql.py |
| 地形差异 | 原版哨兵位置在本地图地面以下(零售换成淹水地形)，改为躺在地面 | floor.py |
| 编号 | 生物、任务、物体编号不在原版库，也不在已交付包 | build_sql.py |
| SQL | 类型检查 0 问题；前四批之上装两次一致，撤销后所有行还原(sqlite) | typecheck.py, build_sql.py |
| 脚本 | Lua 5.2 模拟 %s 项通过(桶、孩子、投石车、猎犬、哨兵跟随与释放、猫) | test_lua.py |
| 生命周期 | 哨兵跟随定时器在得救、走远、超时 180 秒、下线时移除 | Lua |
| 引擎行为 | 脚本伤害按玩家直接伤害计，满血后足量伤害给击杀计数(读源码确认) | Unit.cpp DealDamage |
| 实机 | **未测** | |
''' % n_lua)

put(J(PKG, 'memory.md'), u'''# GIL5A V1

- 2026-11-29 用户：继续下一批任务。本批 15 个：14366、14348、14367-14369、14382、14386、14396、14395、14397-14402。
- 脚本 RebornGilneasShore.lua；物体 9196403 火药桶、9196472 衣服、9196473 书。只改服务端。
- 零售 14386 后换淹水地形，本图没有做；溺水哨兵改为地面上带回。
- 改了 14347 的 quest_template_addon(ExclusiveGroup -14347, NextQuestID 14366)。
- 下一批：14465《前往格雷迈恩庄园》起。
- 状态：候选，实机未测。
''')

put(J(PKG, 'tutor.md'), u'''# 不加客户端物品的任务做法

- “拾取任务物品”改为 goober 物体：RequiredNpcOrGo 填负的物体号，物体 Data1=任务号，Data3>0 且 Data5=1 点一次就消失。
- “使用道具杀怪”改为点场景物体，脚本用玩家身份造成足量直接伤害，击杀照常计数。
- “两个任务都完成才接下一个”：两个任务同一个负的 ExclusiveGroup，NextQuestID 指向下一个。
- 放刷新点前用重建后的寻路网格查地面；零售换地形的阶段(淹水)要单独说明。
''')

lines = []
for base, _, fs in os.walk(PKG):
    for f in fs:
        full = J(base, f)
        lines.append('%s  %s' % (sha(rd(full)), os.path.relpath(full, PKG).replace('\\', '/')))
put(J(PKG, 'SHA256SUMS.txt'), '\n'.join(sorted(lines, key=lambda x: x[66:])) + '\n')
assert not [l for l in lines if sha(rd(J(PKG, l[66:]))) != l[:64]]


def append(path, body):
    old = rd(path)
    nl = b'\r\n' if b'\r\n' in old else b'\n'
    extra = (b'' if old.endswith(b'\n') else nl) + body.encode('utf-8').replace(b'\n', nl)
    open(path, 'ab').write(extra)
    assert rd(path) == old + extra


append(J(WS, u'协作说明_并行开发.md'),
       u'| 2026-11-29 | Claude | GIL5A V1：吉尔尼斯第五批 15 任务(海岸到薇儿外婆) | 候选(实机未测) | 仅 world SQL(含 14347 addon 一行) + 新增 lua_scripts/RebornGilneasShore.lua；无客户端/DBC/C++ | 前提 GIL4A V1；离线装两次与撤销、Lua %s 项通过 | 000Ascendupdate20261129/%s | 与 Codex RACEBIRTH1A/DREADBIRTH 无交叉 |\n' % (n_lua, NAME))
append(J(WS, 'beascendskills', 'port-retail-zone-end-to-end', 'SKILL.md'), u'''
## 候选：点击物体代替任务物品、船只与淹水阶段(GIL5A V1，2026-11-29，实机未测)
- 不改客户端的做法见包内 `tutor.md`；零售换地形的阶段(任务点在本图地面以下)要改站位并写明。
- 船只是地图里的 WMO：按寻路网格连通块确认甲板能走到船舱目标，再传送玩家。
''')
print(PKG)
print('files', len(lines), 'hashes ok')
