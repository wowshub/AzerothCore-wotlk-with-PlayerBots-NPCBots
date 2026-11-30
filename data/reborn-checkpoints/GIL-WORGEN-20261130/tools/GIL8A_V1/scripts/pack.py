# -*- coding: utf-8 -*-
"""Put GIL8A V1 into today's folder (world SQL and one Lua script, no client files)."""
import io, os, sys, shutil, hashlib, pickle, subprocess

sys.stdout.reconfigure(encoding='utf-8')
J = os.path.join
W = r'D:\_zsdc\gil\b8'
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
SRV = J(WS, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend')
NAME = u'claudefix_20261130_阶段GIL8A_V1_吉尔尼斯第八批收尾_城战到鲁瑟兰村11个任务_Claude'
PKG = J(WS, '000Ascendupdate', '000Ascendupdate20261130', NAME)
assert not os.path.exists(PKG), 'package exists'
rd = lambda p: open(p, 'rb').read()
sha = lambda b: hashlib.sha256(b).hexdigest()
S = pickle.load(open(J(W, 'sql.pkl'), 'rb'))
r = subprocess.run([sys.executable, J(W, 'test_lua.py')], capture_output=True, text=True, encoding='utf-8', errors='replace')
assert 'checks passed' in r.stdout, r.stderr[-800:]
n_lua = r.stdout.strip().split('\n')[-1].split()[0]
assert not os.path.exists(J(SRV, 'lua_scripts', 'RebornGilneasFinale.lua'))
t = subprocess.run([sys.executable, r'D:\_zsdc\gil\b1\typecheck.py', J(W, 'sql', '02_world_gil8a_v1.sql')], capture_output=True, text=True, encoding='utf-8', errors='replace')
assert 'problems 0 distinct 0' in t.stdout, t.stdout[-1500:] + t.stderr[-500:]


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='\n').write(text)


def copy(src, *dst):
    to = J(PKG, *dst)
    os.makedirs(os.path.dirname(to), exist_ok=True)
    shutil.copyfile(src, to)


for f in ('01_check_gil8a.sql', '02_world_gil8a_v1.sql'):
    copy(J(W, 'sql', f), u'01_服务端_SQL', f)
copy(J(W, 'sql', 'RebornGilneasFinale.lua'), u'02_覆盖到服务端lua_scripts', 'RebornGilneasFinale.lua')
copy(J(W, 'sql', 'undo_gil8a.sql'), u'03_撤销', 'undo_gil8a.sql')
for f in ('extract.py', 'show.py', 'floor.py', 'look.py', 'looks.py', 'find.py', 'stock.py', 'spells.py', 'm2att.py', 'reach.py', 'texts.py', 'build_sql.py', 'test_lua.py', 'pack.py'):
    copy(J(W, f), 'scripts', f)
want = u'、'.join(str(v) for v in S['want'])
w = S['where']


def go(p, up=1.5, m=12654):
    return '`.go xyz %.0f %.0f %.1f %d`' % (p[0], p[1], p[2] + up, m)


rows = [
    (u'吉尔尼斯城之战', u'城西门的罗娜', u'广场的罗娜', u'找克雷南进战场 → 杀腐血怪 → 到大教堂广场看剧情', go(w[37783])),
    (u'追踪希尔瓦娜斯', u'广场的罗娜', u'同左', u'到东南高处(托比亚斯旁)偷听', go(S['over'])),
    (u'复仇还是求生', u'罗娜', u'广场的国王', u'对话', go(w[38539])),
    (u'拖延时间', u'国王', u'国王', u'骑蝙蝠轰炸：4 投石车、25 入侵者', go(w[9196501])),
    (u'没膝深的暗道', u'国王', u'地道另一头的克雷南', u'走地道(约 350 码)', go(w[38144])),
    (u'入土为安', u'克雷南', u'克雷南', u'点 5 个土堆', go(w[9201871])),
    (u'先祖的祝福', u'克雷南', u'克雷南', u'点墓前祭坛', go(w[9201964])),
    (u'龙骨港', u'克雷南', u'港口的达利乌斯', u'走过去', go(w[38149])),
    (u'他们有盟友，我们也有', u'达利乌斯', u'达利乌斯', u'开投刃车：25 掠夺者、5 护卫、3 战争机器', go(w[9196502])),
    (u'最后决战', u'港口的罗娜', u'罗娜', u'骑角鹰兽飞到炮艇，炸 5 个步兵', go(w[43727])),
    (u'鲁瑟兰村', u'港口的夜风将军', u'鲁瑟兰村的夜风将军', u'对话选"登船"', go(w[36616])),
]
table = u'\n'.join(u'| %d | %s | %s | %s | %s | %s |' % ((n,) + row) for n, row in enumerate(rows, 1))

put(J(PKG, u'README_覆盖与测试说明.md'), u'''# GIL8A V1：吉尔尼斯第八批(收尾)——吉尔尼斯城之战到鲁瑟兰村，11 个任务

状态：离线检查通过，**实机未测**。**只改服务端**：world SQL、新增 1 个 Lua。客户端不用换补丁，不需要编译程序。

前提：GIL7A V1 已装。第一个任务要求《最后一餐》(第七批猎鹿支线)已交。

做完本批，吉尔尼斯主线走完：从出生到坐船去泰达希尔。

## 任务线

| # | 任务 | 接 | 交 | 怎么做 | 传送(测试用) |
|---|---|---|---|---|---|
%(table)s

## 和原版不一样的地方
| 原版 | 本服做法 |
|---|---|
| 城战是一大段自动推进的剧情战斗 | 自己打：克雷南送你进军事区，杀腐血怪，再到广场播一段对话(希尔瓦娜斯放箭、利亚姆倒下用文字和喊话表现) |
| 跟随托比亚斯潜行 | 走到偷听点，自动播对话 |
| 专用的轰炸蝙蝠和角鹰兽 | 用客户端自带的飞行载具：技能是同一个冰霜轰击(蓝色弹丸)，外形是蝙蝠、角鹰兽 |
| 投刃车 | 客户端自带的征服之岛投刃车，两个技能 |
| 炸毁炮艇 | 炸死甲板上 5 个兽人就算完成，船不会爆炸 |
| 数量 40/6、40/8/4 | 减为 25/4、25/5/3 |
| 地道里用火把赶虫子 | 只需走过去，没有放虫子和火把 |

## 安装
1. 关闭 worldserver。
2. 对 acore_world 执行 `01/01_check_gil8a.sql`，应为 0、0、0、1、1。不符先别装，把结果发我。
3. 执行 `01/02_world_gil8a_v1.sql`，最后一行读回应为 %(want)s。
4. 把 `02` 里的 `RebornGilneasFinale.lua` 放进服务端 `lua_scripts`。
5. 删客户端 `Cache`，启动服务端和客户端。
6. 测试时**不要开 GM 模式**(`.gm off`)，剧情和载具辅助只对普通状态生效。

## 测试重点
| 步骤 | 应看到 |
|---|---|
| 城战 | 克雷南有两个选项(杀掉腐血怪后出现第二个)；广场出现希尔瓦娜斯并喊话，约 13 秒后目标完成 |
| 偷听 | 希尔瓦娜斯和将军出现对话，约 17 秒后目标完成 |
| 蝙蝠 | 能骑上、能飞、技能能炸死目标并计数；完成后 5 秒送回国王身边；中途下来缓慢落地 |
| 地道 | 能一路走通，不掉出地面 |
| 投刃车 | 能开、能打、能计数；右上角按钮下车，车稍后回原位 |
| 炮艇 | 能看到炮艇，步兵站在甲板上；骑角鹰兽能飞过去并炸死 |
| 鲁瑟兰村 | 传到泰达希尔的码头，夜风将军能交任务 |

最可能出问题、请重点告诉我的：**三个载具**(能不能骑、坐的位置对不对、技能打不打得中、计不计数)和**炮艇**(看不看得见、步兵位置)。

## 撤销
停服执行 `03/undo_gil8a.sql`，删除 `lua_scripts/RebornGilneasFinale.lua`。

## 离线检查
SQL 在第 1–7 批基础上执行两次、撤销后复原，列类型检查 0 问题；11 个任务按前置顺序可接、发放和交付 NPC 都有刷新点；脚本 %(lua)s 项通过。载具、飞行、地图标记、剧情节奏都没有在游戏里跑过。
''' % dict(table=table, want=want, lua=n_lua))
put(J(PKG, 'CHECKLIST.md'), u'''# 高版本区域移植清单 GIL8A
区域：吉尔尼斯(12654)　阵营：联盟(狼人)　日期：2026-11-30
| 项 | 状态 | 证据/包 |
|---|---|---|
| 任务台账(剩余 11 个) | 候选 | 本包 |
| 载具、飞行、点击物体、剧情对话 | 候选 | 离线检查；实机未测 |
| 任务地图标记、双语文本 | 候选 | 城内外分别用两张图的编号 |
| 奖励 | 钱和经验有；装备奖励未做 | |
| NPC/怪物外形 | 沿用前几批和客户端自带外观；狼喉护卫、战争机器、夜风将军用替身 | |
| 数值 | 怪 14–15 级，伤害系数低于 1 | |
| 过场动画(原版结尾) | 未做 | |
| 新种族接任务、出生点 | 归 Codex | |
| 提交 / Release | 未做 | |
''')
put(J(PKG, 'memory.md'), u'# GIL8A V1\n- 2026-11-30 最后 11 个任务(24904..14434)。载具 9196501 蝙蝠 / 9196502 投刃车 / 9196503 角鹰兽(客户端 Vehicle 156、447)，炮艇物体 9210082(显示 9151)，lua RebornGilneasFinale.lua。实机未测。\n')
lines = []
for base_, _, fs in os.walk(PKG):
    for f in fs:
        full = J(base_, f)
        lines.append('%s  %s' % (sha(rd(full)), os.path.relpath(full, PKG).replace('\\', '/')))
put(J(PKG, 'SHA256SUMS.txt'), '\n'.join(sorted(lines, key=lambda s: s[66:])) + '\n')
log = J(WS, u'协作说明_并行开发.md')
d = rd(log)
assert d.strip() and b'GIL8A' not in d
row = (u'| 2026-11-30 | Claude | GIL8A V1：吉尔尼斯第八批收尾 11 任务(24904–26706、14434) | 候选(实机未测) | 仅 world SQL(含 24675 RewardNextQuest 一行、creature_model_info 31001) + 新增 lua_scripts/RebornGilneasFinale.lua；无客户端/DBC/C++ '
       u'| 前提 GIL7A V1(用户 11-30 实测第 6、7 批通过)；离线装两次与撤销、类型检查、Lua %s 项通过 | 000Ascendupdate/000Ascendupdate20261130/%s | 地图 1 鲁瑟兰村新增 1 个夜风将军；与 Codex 项目无交叉 |' % (n_lua, NAME))
assert row.count(u' | ') == 7
nl = b'\r\n' if d.count(b'\r\n') > d.count(b'\n') // 2 else b'\n'
open(log, 'wb').write(d + (b'' if d.endswith(b'\n') else nl) + row.encode('utf-8') + nl)
print(PKG)
print('lua checks', n_lua, '| readback', want, '| files', len(lines))
