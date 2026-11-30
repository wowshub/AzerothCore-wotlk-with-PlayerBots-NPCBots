# -*- coding: utf-8 -*-
"""Put GIL6A V1 into today's folder (world SQL and two Lua scripts, no client files)."""
import io, os, sys, shutil, hashlib, pickle, subprocess

sys.stdout.reconfigure(encoding='utf-8')
J = os.path.join
W = r'D:\_zsdc\gil\b6'
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
SRV = J(WS, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend')
NAME = u'claudefix_20261129_阶段GIL6A_V1_吉尔尼斯第六批_海沃德渔场到塔多伦20个任务_Claude'
PKG = J(WS, '000Ascendupdate', '000Ascendupdate20261129', NAME)
assert not os.path.exists(PKG), 'package exists'
rd = lambda p: open(p, 'rb').read()
sha = lambda b: hashlib.sha256(b).hexdigest()
S = pickle.load(open(J(W, 'sql.pkl'), 'rb'))
counts = []
for t in ('test_lua.py', 'test_forms.py'):
    r = subprocess.run([sys.executable, J(W, t)], capture_output=True, text=True, encoding='utf-8', errors='replace')
    assert 'checks passed' in r.stdout, r.stderr
    counts.append(r.stdout.strip().split()[-1])
assert not os.path.exists(J(SRV, 'lua_scripts', 'RebornGilneasMarsh.lua'))
old_forms = J(WS, '000Ascendupdate', '000Ascendupdate20261129', u'claudefix_20261129_阶段GILFORMS1A_V1_初代狼人124剧情外观与双形态_Claude', u'02_覆盖到服务端lua_scripts', 'RebornWorgenForms.lua')
assert rd(J(SRV, 'lua_scripts', 'RebornWorgenForms.lua')) == rd(old_forms), 'installed forms script changed'
t = subprocess.run([sys.executable, r'D:\_zsdc\gil\b1\typecheck.py', J(W, 'sql', '02_world_gil6a_v1.sql')], capture_output=True, text=True, encoding='utf-8', errors='replace')
assert 'problems 0 distinct 0' in t.stdout


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='\n').write(text)


def copy(src, *dst):
    to = J(PKG, *dst)
    os.makedirs(os.path.dirname(to), exist_ok=True)
    shutil.copyfile(src, to)


for f in ('01_check_gil6a.sql', '02_world_gil6a_v1.sql'):
    copy(J(W, 'sql', f), u'01_服务端_SQL', f)
copy(J(W, 'sql', 'RebornGilneasMarsh.lua'), u'02_覆盖到服务端lua_scripts', 'RebornGilneasMarsh.lua')
copy(J(W, 'RebornWorgenForms.lua'), u'02_覆盖到服务端lua_scripts', 'RebornWorgenForms.lua')
copy(J(W, 'sql', 'undo_gil6a.sql'), u'03_撤销', 'undo_gil6a.sql')
copy(old_forms, u'03_撤销', u'覆盖回lua_scripts', 'RebornWorgenForms.lua')
for f in ('extract.py', 'show.py', 'npcs.py', 'floor.py', 'disp.py', 'texts.py', 'transform.py', 'build_sql.py', 'test_lua.py', 'test_forms.py', 'pack.py'):
    copy(J(W, f), 'scripts', f)
want = u'、'.join(str(v) for v in S['want'])
w = S['where']


def go(p, up=1.5):
    return '`.go xyz %.0f %.0f %.1f 12654`' % (p[0], p[1], p[2] + up)


first = lambda e: next((s['x'], s['y'], s['z']) for s in S['spawns'] if s['entry'] == e)
rows = [
    (u'海沃德兄弟', u'暮湾镇格温', u'渔场的塞巴斯蒂安', u'走过去', go(w[36456])),
    (u'冲上岸来', u'塞巴斯蒂安', u'塞巴斯蒂安', u'杀 6 名流窜的被遗忘者', go(first(36488))),
    (u'破船难行', u'塞巴斯蒂安', u'塞巴斯蒂安', u'点木板、煤焦油桶、工具箱', go(w[9196809])),
    (u'从海上走', u'塞巴斯蒂安', u'格温', u'走回暮湾镇', go(w[34571])),
    (u'克罗雷果园', u'格温', u'果园的罗娜', u'走过去', go(w[36457])),
    (u'饥饿的双头巨人', u'罗娜', u'罗娜', u'点马，带到罗娜身边，5 匹', go(first(51589))),
    (u'给暮湾镇送马', u'罗娜', u'格温', u'走回暮湾镇', go(w[34571])),
    (u'前往格雷迈恩庄园', u'格温', u'庄园里的王后', u'走上庄园', go(w[36606])),
    (u'国王的观星台', u'王后', u'观星台的国王', u'上到顶层', go(w[36743])),
    (u'别了，吉尔尼斯！', u'国王', u'国王', u'接下直接交', go(w[36743])),
    (u'大迁徙', u'国王', u'沼泽边的利亚姆', u'到马厩点驿站马车', go(w[44928])),
    (u'困在沼泽', u'利亚姆', u'利亚姆', u'杀 5 只沼泽鳄鱼', go(first(37078))),
    (u'先打个招呼', u'利亚姆', u'利亚姆', u'杀 4 个食人魔爪牙，点虎皮旗帜', go(w[9201594])),
    (u'风暴谷', u'利亚姆', u'风暴谷的格温', u'走过去', go(w[37102])),
    (u'除害', u'风暴谷格温', u'风暴谷格温', u'杀 6 只邪巢诱捕蛛', go(first(36813))),
    (u'蛛后之患', u'风暴谷格温', u'风暴谷格温', u'杀雷格纳', go(w[37045])),
    (u'往事的残页', u'风暴谷的罗娜', u'罗娜', u'点 6 张残页', go(w[9201607])),
    (u'黑瘴林', u'罗娜', u'贝瑞莎', u'走过去', go(w[37822])),
    (u'甩掉尾巴', u'贝瑞莎', u'贝瑞莎', u'杀黑暗斥候', go(w[37953])),
    (u'野性之家塔多伦', u'贝瑞莎', u'塔多伦的达利乌斯', u'走过去', go(w[37195])),
]
table = u'\n'.join(u'| %d | %s | %s | %s | %s | %s |' % ((n,) + r) for n, r in enumerate(rows, 1))

put(J(PKG, u'README_覆盖与测试说明.md'), u'''# GIL6A V1：吉尔尼斯第六批——海沃德渔场到塔多伦，20 个任务

状态：离线检查通过，**实机未测**。**只改服务端**：world SQL、新增 1 个 Lua、覆盖 1 个 Lua。客户端不用换补丁，不需要编译程序。

前提：GIL5A V1 已装；GILFORMS1A V1 已装(本包覆盖它的脚本)。

## 任务线

做完第五批《准备出发》后，暮湾镇的格温身上有两条新支线：**渔场线(1-4)** 和**果园线(5-7)**。
**这两条都做完，才会出现《前往格雷迈恩庄园》(8)。** 渔场线里《冲上岸来》和《破船难行》两个都交了才出现《从海上走》。

| # | 任务 | 接 | 交 | 怎么做 | 传送(测试用) |
|---|---|---|---|---|---|
%s

《往事的残页》和《除害》同时开放。做完《野性之家塔多伦》后暂时没有任务了，下一批从塔多伦继续。

## 安装

1. 退出游戏，删除客户端 `Cache` 目录。
2. 对 `acore_world` 执行 `01_服务端_SQL/01_check_gil6a.sql`，应为 **0、0、0、1、1**。不符就停下，把结果发我。
3. 停 worldserver。
4. 把 `02_覆盖到服务端lua_scripts` 里的两个文件复制到服务端 `lua_scripts`(覆盖同名文件)。
5. 执行 `01_服务端_SQL/02_world_gil6a_v1.sql`，读回应为 **%s**。
6. 启动 worldserver。

## 测试重点(关掉 GM 模式)

- 按顺序做，哪一步没有感叹号、交不了、走不过去，告诉我任务名并截图。
- 高山马：点了会不会跟着走，能否一路带到罗娜身边(会不会卡在坡上)。
- 庄园：能否从外面一路走进大厅、再走上观星台；室内地面、墙是否正常。
- 驿站马车：模型是否显示(不显示或是个方块请截图)，点它能否传送到翻车地点。
- 风暴谷到塔多伦这一段的地形和人物位置。

## 和原版不一样的地方

| 原版 | 本批 |
|---|---|
| 拾取木板、煤焦油、工具、旗帜、日记页 | 点地上的物件直接计数，不进背包 |
| 骑上马用套索赶马群 | 点一匹马，它跟着你走 |
| 《别了，吉尔尼斯！》播放过场 | 接下后直接交 |
| 坐马车一路过场到沼泽 | 点马车直接传送 |
| 用贝瑞莎的护符挣脱陷阱 | 斥候就在北边路上，直接打 |
| 海水淹没、人物按进度出现消失、双头巨人追击 | 没做 |
| 任务奖励装备 | 没做 |

王后、贝瑞莎、两个罗娜、鳄鱼、食人魔用客户端自带外观(种族和性别已核对)；达利乌斯用本地图的狼人外观。中文任务文字是自译的。

## 附带改动

`RebornWorgenForms.lua`：学会“双形态”和被咬变身时，聊天框里也显示一条提示。

## 撤销

1. 停 worldserver。
2. 删除 `lua_scripts/RebornGilneasMarsh.lua`，把 `03_撤销/覆盖回lua_scripts` 里的文件覆盖回去。
3. 执行 `03_撤销/undo_gil6a.sql`，启动 worldserver。

撤销后马车外观的一行模型数据会留下，不影响游戏。
''' % (table, want))

put(J(PKG, 'CHECKLIST.md'), u'''# GIL6A V1 检查清单(2026-11-29)

| 项目 | 结果 | 证据 |
|---|---|---|
| 零售数据 | 任务、发放交付、目标、刷新点取自 LoreWalkerTDB；中文为自译 | scripts/extract.py, texts.py |
| 顺序 | 按零售任务链：渔场线与果园线并行，三个任务都交了才开庄园 | build_sql.py PAIRS |
| 链路模拟 | 按服务端可接规则依次走完 20 个，缺任一支线时庄园任务不可接 | build_sql.py |
| 服务端地面 | 人物、怪、物件在寻路网格主连通块上，庄园大厅与观星台可走到 | floor.py |
| 外观 | 借用的自带外观核对了模型、种族、性别 | disp.py |
| 编号 | 生物、任务、物件编号不在原版库，也不在已交付包 | build_sql.py |
| SQL | 类型检查 0 问题；前五批之上装两次一致，撤销后任务相关行还原(sqlite) | typecheck.py, build_sql.py |
| 脚本 | Lua 5.2 模拟：马与马车 %s 项，双形态 %s 项 | test_lua.py, test_forms.py |
| 生命周期 | 马跟随定时器在到达、走远、超时 240 秒、离开地图、下线时移除 | Lua |
| 未核实 | 驿站马车模型(客户端有文件，未实机看过)；坡地跟随；庄园室内显示 | |
| 实机 | **未测** | |
''' % tuple(counts))

put(J(PKG, 'memory.md'), u'''# GIL6A V1

- 2026-11-29 用户：继续修复下一批。20 个任务：14403..14463(两条支线)、14465-14467、24438、24468、24472、24483、24484、24501、24495、24578、24616、24617。
- 发现：14465 需要 14402、14405、14463 三个都交(负互斥组 -14402)，所以支线必须同批。
- 脚本 RebornGilneasMarsh.lua(马、马车)；RebornWorgenForms.lua 增加聊天框提示。只改服务端。
- 下一批：24627 起(塔多伦、黑瘴林)。
- 状态：候选，实机未测。
''')

put(J(PKG, 'tutor.md'), u'''# 移植任务批次前先看“解锁条件”

下一个任务的前置可能是几个任务一起(ExclusiveGroup 为负)。漏掉支线，主线就断了。先把整个区域的任务链列出来(PrevQuestID、NextQuestID、ExclusiveGroup)，再定批次范围。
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
       u'| 2026-11-29 | Claude | GIL6A V1：吉尔尼斯第六批 20 任务(渔场/果园到塔多伦) | 候选(实机未测) | 仅 world SQL(含 14402 addon 一行、400185 模型数据) + 新增 lua_scripts/RebornGilneasMarsh.lua、覆盖 RebornWorgenForms.lua(聊天提示)；无客户端/DBC/C++ | 前提 GIL5A V1、GILFORMS1A；离线装两次与撤销、Lua %s+%s 项通过 | 000Ascendupdate20261129/%s | 与 Codex 当日项目无交叉 |\n' % (counts[0], counts[1], NAME))
append(J(WS, 'beascendskills', 'port-retail-zone-end-to-end', 'SKILL.md'), u'''
## 定任务批次前先列全链路(GIL6A，2026-11-29)
- 用 PrevQuestID / NextQuestID / ExclusiveGroup 列出区域全部任务；并行支线是解锁条件时必须同批交付。
''')
print(PKG)
print('files', len(lines), 'hashes ok')
