# -*- coding: utf-8 -*-
"""GILCROW1A: Gilnean crows perch with folded wings and fly off when a player comes near."""
import io, os, sys, re, glob, shutil, sqlite3, hashlib, subprocess

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
W = r'D:\_zsdc\gil\crow'
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
UPD = J(WS, '000Ascendupdate')
NAME = u'claudefix_20261129_阶段GILCROW1A_V1_吉尔尼斯乌鸦蹲地并受惊飞走_Claude'
PKG = J(UPD, '000Ascendupdate20261129', NAME)
assert not os.path.exists(PKG), 'package exists'
rd = lambda p: open(p, 'rb').read()
sha = lambda b: hashlib.sha256(b).hexdigest()
text = lambda p: open(p, encoding='utf-8').read()
CROWS = u"SELECT `guid` FROM `creature` WHERE `map` = 12654 AND `id1` = 50260"
check = u'''-- GILCROW1A：安装前检查(只读)。在 acore_world 执行。
SET NAMES utf8mb4;
SELECT '1 乌鸦模板(GIL2A)，应为 1' AS item, COUNT(*) AS result FROM `creature_template` WHERE `entry` = 50260 AND `type` = 1
UNION ALL SELECT '2 地图 12654 的乌鸦刷新(GIL2A + GIL2B)，应为 40', COUNT(*) FROM `creature` WHERE `map` = 12654 AND `id1` = 50260
UNION ALL SELECT '3 这些乌鸦的单体附加数据，应为 40', COUNT(*) FROM `creature_addon` WHERE `guid` IN (%(c)s)
UNION ALL SELECT '4 别的来源写过飞行设置，应为 0', COUNT(*) FROM `creature_template_movement` WHERE `CreatureId` = 50260 AND `Flight` <> 1;
''' % {'c': CROWS}
sql = u'''-- GILCROW1A V1 (Claude) - 地图 12654 的吉尔尼斯乌鸦：收翅蹲地、允许离地飞行。停 worldserver，在 acore_world 执行，再启动。可重复执行。
-- 重装 GIL2A 或 GIL2B 的安装 SQL 会改回扑翅动作，需要再执行本文件。
SET NAMES utf8mb4;
UPDATE `creature_template_addon` SET `bytes1` = 1, `emote` = 0 WHERE `entry` = 50260;
UPDATE `creature_addon` SET `bytes1` = 1, `emote` = 0 WHERE `guid` IN (%(c)s);
DELETE FROM `creature_template_movement` WHERE `CreatureId` = 50260;
INSERT INTO `creature_template_movement` (`CreatureId`, `Ground`, `Swim`, `Flight`, `Rooted`, `Chase`, `Random`, `InteractionPauseTimer`) VALUES
(50260, 1, 1, 1, 0, 0, 0, 0);
SELECT (SELECT COUNT(*) FROM `creature_template_addon` WHERE `entry` = 50260 AND `bytes1` = 1 AND `emote` = 0) AS template_pose_must_be_1,
       (SELECT COUNT(*) FROM `creature_addon` WHERE `bytes1` = 1 AND `emote` = 0 AND `guid` IN (%(c)s)) AS spawn_pose_must_be_40,
       (SELECT COUNT(*) FROM `creature_template_movement` WHERE `CreatureId` = 50260 AND `Flight` = 1) AS flight_row_must_be_1;
''' % {'c': CROWS}
undo = u'''-- 撤销 GILCROW1A：停 worldserver，删除 lua_scripts/RebornGilneasCrows.lua，在 acore_world 执行本文件，再启动。
SET NAMES utf8mb4;
UPDATE `creature_template_addon` SET `bytes1` = 1, `emote` = 455 WHERE `entry` = 50260;
UPDATE `creature_addon` SET `bytes1` = 0, `emote` = 455 WHERE `guid` IN (%(c)s);
DELETE FROM `creature_template_movement` WHERE `CreatureId` = 50260;
''' % {'c': CROWS}
os.makedirs(J(W, 'sql'), exist_ok=True)
for n, s in (('01_check_gilcrow1a.sql', check), ('02_world_gilcrow1a_v1.sql', sql), ('undo_gilcrow1a.sql', undo)):
    open(J(W, 'sql', n), 'w', encoding='utf-8', newline='\n').write(s)
r = subprocess.run([sys.executable, r'D:\_zsdc\gil\b1\typecheck.py', J(W, 'sql', '02_world_gilcrow1a_v1.sql')], capture_output=True, text=True, encoding='utf-8', errors='replace')
print(r.stdout.strip())
assert 'problems 0 distinct 0' in r.stdout, r.stderr
# -------------------------------------------------- offline run on the delivered rows of both batches
db = sqlite3.connect(':memory:')
db.execute('create table creature_template (entry, type)')
db.execute('create table creature (guid, id1, map)')
db.execute('create table creature_addon (guid, path_id, mount, bytes1, bytes2, emote, auras)')
db.execute('create table creature_template_addon (entry, path_id, mount, bytes1, bytes2, emote, auras)')
db.execute('create table creature_template_movement (CreatureId, Ground, Swim, Flight, Rooted, Chase, Random, InteractionPauseTimer)')
db.execute('insert into creature_template values (50260, 1)')
db.execute("insert into creature_template_addon values (50260, 0, 0, 1, 1, 455, '')")
for base, pat in ((0, u'*GIL2A_V4*/07_*/02*.sql'), (1000, u'*GIL2B_V1*/06_*/02*.sql')):
    s = text(glob.glob(J(UPD, '000Ascendupdate20261128', pat))[0])
    ids = [int(a) for a in re.findall(r'^\(@g \+ (\d+), 50260, 12654,', s, re.M)]
    block = re.search(r'INSERT INTO `creature_addon` \([^)]*\) VALUES\n(.*?);\n', s, re.S)[1]
    addon = {int(m[1]): [v.strip() for v in m[2].split(',')] for m in re.finditer(r'^\(@g \+ (\d+), ([^\n]*?)\)[,;]?$', block, re.M)}
    for i in ids:
        db.execute('insert into creature values (?, 50260, 12654)', (base + i,))
        a = addon[i]
        db.execute('insert into creature_addon values (?, ?, ?, ?, ?, ?, ?)', [base + i] + [int(v) for v in a[:5]] + [''])
db.execute('insert into creature_addon values (999999, 0, 0, 0, 1, 455, "")')       # somebody else's row: must not change


def run(body):
    out = []
    body = '\n'.join(l for l in body.splitlines() if not l.startswith('--'))
    for st in [s.strip() for s in re.split(r';\s*(?:\n|$)', body) if s.strip()]:
        if st.startswith('SET'):
            continue
        rows = db.execute(st).fetchall()
        if st.startswith('SELECT'):
            out.append(rows)
    return out


snap = lambda: [db.execute('select * from %s order by 1' % t).fetchall() for t in ('creature_addon', 'creature_template_addon', 'creature_template_movement', 'creature')]
before = snap()
pre = [r[1] for r in run(check)[0]]
print('pre-check', pre)
assert pre == [1, 40, 40, 0]
a, b = run(sql)[-1], run(sql)[-1]
print('install readback', a, b)
assert a == b == [(1, 40, 1)]
assert [r[1] for r in run(check)[0]] == [1, 40, 40, 0]
assert db.execute('select bytes1, emote from creature_addon where guid = 999999').fetchone() == (0, 455)
run(undo)
run(undo)
assert snap() == before
print('offline run passed: install twice, undo twice restores every row')
t = subprocess.run([sys.executable, J(W, 'test_lua.py')], capture_output=True, text=True, encoding='utf-8', errors='replace')
print(t.stdout.strip())
assert 'checks passed' in t.stdout, t.stderr
checks = t.stdout.strip().split()[-1]
# nothing else registers this creature in the live script folder (read only)
live = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend\lua_scripts'
hits = [p for p in glob.glob(J(live, '**', '*.lua'), recursive=True) if '50260' in open(p, encoding='utf-8', errors='replace').read()]
assert not hits, hits


def put(path, body):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='\n').write(body)


def copy(src, *dst):
    to = J(PKG, *dst)
    os.makedirs(os.path.dirname(to), exist_ok=True)
    shutil.copyfile(src, to)


for f in ('01_check_gilcrow1a.sql', '02_world_gilcrow1a_v1.sql'):
    copy(J(W, 'sql', f), u'01_服务端_SQL', f)
copy(J(W, 'RebornGilneasCrows.lua'), u'02_服务端_放进lua_scripts', 'RebornGilneasCrows.lua')
copy(J(W, 'sql', 'undo_gilcrow1a.sql'), u'03_撤销', 'undo_gilcrow1a.sql')
copy(J(W, 'preview_pose.png'), u'预览', u'乌鸦姿势_改前改后.png')
for f in ('build.py', 'test_lua.py', 'preview.py'):
    copy(J(W, f), 'scripts', f)

put(J(PKG, u'README_覆盖与测试说明.md'), u'''# GILCROW1A V1：吉尔尼斯乌鸦收翅蹲地，走近就飞走

**服务端：1 个 Lua 脚本 + world 数据库。没有客户端文件、DBC 或程序。** 状态：离线检查通过，实机未测。

前提：GIL2A V4 和 GIL2B V1 的 SQL 已装。

## 效果

| | 内容 |
|---|---|
| 平时 | 乌鸦收翅蹲在地上(现在是离地扑翅，见 `预览/乌鸦姿势_改前改后.png`) |
| 玩家走到约 10 码内 | 背向玩家起飞，附近 8 码内的同伴错开零点几秒跟着飞 |
| 飞行 | 约 3 秒后消失；前方被墙挡住会换方向，全挡住就直着往上 |
| 回来 | 原处重新出现，按现有刷新时间约 3 分钟 |

两批地图数据里的 40 只乌鸦(起始街区门口和军事区)全部生效。

零售版这些乌鸦的数据里没有服务端脚本，飞走的距离、速度和触发范围是本服按手感定的。

## 安装

1. 对 `acore_world` 执行 `01_服务端_SQL/01_check_gilcrow1a.sql`，四行应依次为 **1、40、40、0**。任何一行不符就停下，把结果发我。
2. 停 worldserver。
3. 执行 `01_服务端_SQL/02_world_gilcrow1a_v1.sql`，读回应为 **1、40、1**。
4. 把 `02_服务端_放进lua_scripts/RebornGilneasCrows.lua` 复制到服务端 `lua_scripts` 目录。
5. 启动 worldserver(要完整重启，只重载脚本对已刷出的乌鸦无效)。

## 测试(关掉 GM 模式)

起始处：`.go xyz -1425 1430 37 12654`，朝乌鸦群走过去。军事区：`.go xyz -1632 1300 21 12654`。

- 靠近前是否收翅蹲在地上，有没有陷进地里或悬空。
- 走近时是否起飞、扑翅，飞得是否自然(太近才飞、太快或太慢都告诉我)。
- 有没有穿墙、原地打转或落回地上滑行。
- 离开几分钟后回来，乌鸦是否重新蹲在原处，且能再次惊飞。

机器人队友走近也会惊飞乌鸦。

## 已知限制

- 起飞判断依赖玩家移动：乌鸦在静止的玩家身边重新出现时，要玩家动一下才飞。
- 只检查起点到终点的直线视线，个别屋檐或细杆处翅膀可能擦过模型。
- 重装 GIL2A 或 GIL2B 的安装 SQL 会恢复扑翅动作，需要再执行一次本包第 3 步。

## 撤销

1. 停 worldserver。
2. 删除服务端 `lua_scripts/RebornGilneasCrows.lua`。
3. 执行 `03_撤销/undo_gilcrow1a.sql`。
4. 启动 worldserver。
''')

put(J(PKG, 'CHECKLIST.md'), u'''# GILCROW1A 检查清单(2026-11-29)

| 项目 | 结果 | 证据 |
|---|---|---|
| 上游行为 | 零售库 50260：无生物脚本(AIName SmartAI 但只有任务类脚本行)；刷新附加数据为动作 455 | LoreWalkerTDB 查询 |
| 现状原因 | 动作 455 → 模型动作 326，在本客户端用的转换模型里落到扑翅站立动作；模型只有蹲地(96/97/98)是收翅 | 模型动作表 + 蒙皮渲染 |
| 姿势修正 | bytes1=1(坐下→蹲地)，emote=0 | SQL |
| 通知到脚本 | 类型 1、无平民标记，玩家移动时核心调用 MoveInLineOfSight；ALE 事件 27 | GridNotifiers.cpp、CreatureHooks.cpp |
| 飞行不被打断 | 位置更新会刷新飞行标记，需 creature_template_movement.Flight=1 | Unit.cpp / Creature.cpp UpdateMovementFlags |
| 脚本接口 | 所用方法在本服 ALE 中存在 | LuaFunctions.cpp |
| Lua 测试 | %(n)s 项通过(Lua 5.2，模拟对象) | scripts/test_lua.py |
| 类型检查 | 0 问题 | typecheck.py |
| 离线执行 | 装两次读回一致，撤销两次所有行还原，别的生物行不变(sqlite 模拟) | scripts/build.py |
| 重复注册 | 现服 lua_scripts 无其他脚本引用 50260 | scripts/build.py |
| 生命周期 | 起飞后 3 秒消失，按刷新时间重生并由核心还原姿势和飞行标记；脚本表最多按编号记时间戳 | Creature.cpp |
| 视觉资源 | 沿用 GIL2A 的零售乌鸦模型，本包不带资源 | |
| 实机 | **未测** | |
''' % {'n': checks})

put(J(PKG, 'memory.md'), u'''# GILCROW1A V1

- 2026-11-29 用户截图：地上和起始门口的乌鸦张着翅膀，靠近应飞走。
- 原因：GIL2A/GIL2B 导入的 emote 455 + bytes1 0，在本客户端显示为离地扑翅。
- 改法：bytes1 1、emote 0、movement Flight 1、RebornGilneasCrows.lua(10 码惊飞，同伴 8 码，3 秒消失)。
- 状态：候选，实机未测。
- 已读：协作说明末尾(至 Codex LOGINDETAIL1A)、交接_Codex给Claude_联盟新出生地图选择与124剧情_20261129、port-retail-zone-end-to-end。
''')

put(J(PKG, 'tutor.md'), u'''# 让移植的小动物受惊飞走

1. 先看现在播的是哪个动作：生物附加数据里的 emote 和 bytes1，单体行会盖过模板行。
2. 读模型动作表并蒙皮画出来，别按动作编号名字猜；零售的 Fly* 动作在转换后可能落到别的动作。
3. 触发用 ALE 事件 27；先确认生物没有平民/小动物类型，否则核心不通知。
4. 飞行要在 creature_template_movement 打开 Flight，不然位置更新时服务器把离地状态清掉。
5. MoveTo 关闭寻路(最后一个参数 false)，否则路径会贴地；目标先做视线检查。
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
       u'| 2026-11-29 | Claude | GILCROW1A V1：吉尔尼斯(12654)乌鸦收翅蹲地、玩家靠近惊飞 | 候选(实机未测) | world：creature_template_addon/creature_addon(40 行)/creature_template_movement 50260；新增 lua_scripts/RebornGilneasCrows.lua；无客户端/DBC/EXE | 前提 GIL2A V4 + GIL2B V1；离线装与撤销、Lua 5.2 模拟 %s 项通过 | 000Ascendupdate20261129/%s | 与 Codex 当日项目无交叉 |\n' % (checks, NAME))
append(J(WS, 'beascendskills', 'port-retail-zone-end-to-end', 'SKILL.md'), u'''
## 候选：小动物姿势与受惊飞走(GILCROW1A，2026-11-29，实机未测)
- 零售刷新附加数据的动作(如乌鸦 455)在本客户端可能显示成别的姿势：蒙皮渲染模型各动作后再定 bytes1/emote。
- 受惊飞走：ALE 事件 27 + `creature_template_movement.Flight=1` + `MoveTo(..., false)`；脚本见包内 `RebornGilneasCrows.lua`。
''')
print(PKG)
print('files', len(lines), 'hashes ok')
