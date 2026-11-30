# -*- coding: utf-8 -*-
"""GILCANNON1C: Frenzied Stalkers in front of the guns count for By Blood and Ash too; re-assert the 1B values."""
import io, os, sys, re, glob, hashlib, shutil, sqlite3, subprocess

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
W = r'D:\_zsdc\gil\cannon3'
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
DAY = J(WS, '000Ascendupdate', '000Ascendupdate20261129')
SRV = J(WS, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend')
NAME = u'claudefix_20261129_阶段GILCANNON1C_V1_吉尔尼斯火炮前的狂暴猎手也计入血与灰烬_Claude'
PKG = J(DAY, NAME)
assert not os.path.exists(PKG), 'package exists'
rd = lambda p: open(p, 'rb').read()
sha = lambda b: hashlib.sha256(b).hexdigest()
text = lambda p: open(p, encoding='utf-8').read()
P1B = glob.glob(J(DAY, u'claudefix_*GILCANNON1B_V1_*'))[0]
STALKER, FRENZIED, CANNON, QUEST = 35229, 35627, 9196400, 14218
for f in ('Data/dbc/Vehicle.dbc', 'Data/dbc/zhCN/Vehicle.dbc', 'lua_scripts/RebornGilneasCannon.lua'):
    assert rd(J(SRV, f)) == rd(J(P1B, u'02_覆盖到服务端根目录', f)), ('1B file not in place', f)
sql1b = text(glob.glob(J(P1B, '03_*', '02_*.sql'))[0])
updates = [l for l in sql1b.splitlines() if l.startswith('UPDATE ')]
assert len(updates) == 3 and 'VehicleId` = 976' in updates[0] and 'RequiredNpcOrGoCount1` = 25' in updates[1], updates
check = u'''-- GILCANNON1C 安装前查看(只读，acore_world)。把这一行结果发给我：它能看出上一包的 SQL 有没有执行。
-- 上一包已执行时应为 976、25、0。
SET NAMES utf8mb4;
SELECT (SELECT `VehicleId` FROM `creature_template` WHERE `entry` = %d) AS cannon_vehicle,
       (SELECT `RequiredNpcOrGoCount1` FROM `quest_template` WHERE `ID` = %d) AS kills_needed,
       (SELECT `KillCredit1` FROM `creature_template` WHERE `entry` = %d) AS frenzied_credit;
''' % (CANNON, QUEST, FRENZIED)
sql = (u'-- GILCANNON1C V1 (Claude) - 打死狂暴猎手也计入《血与灰烬》；同时补一次上一包的三条设置(可炮口抬高、25 只)。\n-- 停 worldserver，在 acore_world 执行，再启动。可重复执行。前提：GILCANNON1B 的客户端和服务端文件已放好。\nSET NAMES utf8mb4;\n'
       u'UPDATE `creature_template` SET `KillCredit1` = %d WHERE `entry` = %d;\n' % (STALKER, FRENZIED) + u'\n'.join(updates) + u'\n'
       u'SELECT (SELECT `VehicleId` FROM `creature_template` WHERE `entry` = %d) AS vehicle_must_be_976,\n'
       u'       (SELECT `RequiredNpcOrGoCount1` FROM `quest_template` WHERE `ID` = %d) AS kills_must_be_25,\n'
       u'       (SELECT `KillCredit1` FROM `creature_template` WHERE `entry` = %d) AS frenzied_credit_must_be_%d;\n' % (CANNON, QUEST, FRENZIED, STALKER))
undo = u'-- 撤销 GILCANNON1C：只取消狂暴猎手的计数(角度和数量保留 GILCANNON1B 的设置)。另把撤销目录里的 Lua 覆盖回去。\nSET NAMES utf8mb4;\nUPDATE `creature_template` SET `KillCredit1` = 0 WHERE `entry` = %d;\n' % FRENZIED
old_lua = text(J(P1B, u'02_覆盖到服务端根目录', 'lua_scripts', 'RebornGilneasCannon.lua'))
lua = old_lua


def sub(a, b):
    global lua
    assert lua.count(a) == 1, a
    lua = lua.replace(a, b)


sub(u'local QUEST, STALKER = 14218, 35229\n', u'local QUEST, STALKER = 14218, 35229\nlocal TARGETS = { 35229, 35627 }       -- 血牙猎手和炮前的狂暴猎手，都记到本任务上\n')
a = lua.index(u'    for _, worgen in pairs(cannon:GetCreaturesInRange(SEARCH, STALKER)) do')
b = lua.index(u'    if hit > 0 then')
block = u'''    for _, entry in ipairs(TARGETS) do
        for _, worgen in pairs(cannon:GetCreaturesInRange(SEARCH, entry)) do
            if player:GetQuestStatus(QUEST) ~= INCOMPLETE then
                break
            end
            local dx, dy = worgen:GetX() - x, worgen:GetY() - y
            if worgen:IsAlive() and dx * dx + dy * dy <= RADIUS * RADIUS and math.abs(worgen:GetZ() - z) <= HEIGHT then
                player:Kill(worgen, false)
                player:KilledMonsterCredit(STALKER)
                hit = hit + 1
            end
        end
    end
'''
lua = lua[:a] + block + lua[b:]
sub(u'只血牙猎手。")', u'只狼人。")')
sub(u'补掉，并记到开炮玩家的任务上。', u'补掉，并记到开炮玩家的任务上(狂暴猎手同样记)。')
os.makedirs(J(W, 'sql'), exist_ok=True)
for n, s in (('01_check_gilcannon1c.sql', check), ('02_world_gilcannon1c_v1.sql', sql), ('undo_gilcannon1c.sql', undo), ('RebornGilneasCannon.lua', lua)):
    open(J(W, 'sql', n), 'w', encoding='utf-8', newline='\n').write(s)
# ------------------------------------------------------------------ tests
t = text(r'D:\_zsdc\gil\cannon2\test_lua.py')
t = t.replace(r"D:\_zsdc\gil\cannon2\RebornGilneasCannon.lua", r"D:\_zsdc\gil\cannon3\sql\RebornGilneasCannon.lua")
a_ = "  function c:GetCreaturesInRange(r, e) assert(r == 200 and e == 35229) local t = {} for i, v in ipairs(self.list) do t[i] = v end return t end"
assert t.count(a_) == 1
t = t.replace(a_, "  function c:GetCreaturesInRange(r, e) assert(r == 200 and (e == 35229 or e == 35627)) local t = {} for i, v in ipairs(self.list) do if (v.entry or 35229) == e then t[#t + 1] = v end end return t end")
t = t.replace("print('Lua 5.2 checks passed:', len(passed))", u'''f = g.Player(25)
g.PLAYERS['f'] = f
near_ = g.Worgen(7, 12, 0, 22)
near_.entry = 35627
c6 = g.Cannon(9196400, 'f', L.table(g.Worgen(8, 10, 0, 22), near_))
fire(2, c6, g.Spell(10, 0, 22), False)
c6.timers[1][1](1, 0, 1, c6)
check('a Frenzied Stalker near the impact counts as well', sorted(f.killed.values()) == [7, 8] and f.credit == 2)
print('Lua 5.2 checks passed:', len(passed))''')
open(J(W, 'test_lua.py'), 'w', encoding='utf-8', newline='\n').write(t)
r = subprocess.run([sys.executable, J(W, 'test_lua.py')], capture_output=True, text=True, encoding='utf-8', errors='replace')
print(r.stdout.strip())
assert 'checks passed' in r.stdout, r.stderr
db = sqlite3.connect(':memory:')
db.execute('create table creature_template (entry, VehicleId, KillCredit1)')
db.execute('create table quest_template (ID, RequiredNpcOrGoCount1, LogDescription)')
db.execute('create table quest_template_locale (ID, locale, Objectives)')
db.executemany('insert into creature_template values (?, ?, 0)', [(CANNON, 139), (FRENZIED, 0)])
db.execute("insert into quest_template values (?, 80, 'x')", (QUEST,))
db.execute("insert into quest_template_locale values (?, 'zhCN', 'x')", (QUEST,))


def run(body):
    out = None
    for s in re.split(r';\s*\n', '\n'.join(l for l in body.splitlines() if not l.startswith('--'))):
        if s.strip() and not s.strip().startswith('SET NAMES'):
            out = db.execute(s).fetchall()
    return out


assert run(sql) == run(sql) == [(976, 25, STALKER)]
run(undo)
assert run(check) == [(976, 25, 0)]
print('SQL offline checks passed')
# no other quest asks for the frenzied stalker's credit target in a way this would disturb: 35627 keeps its own entry


def put(path, body):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='\n').write(body)


def copy(src, *dst):
    to = J(PKG, *dst)
    os.makedirs(os.path.dirname(to), exist_ok=True)
    shutil.copyfile(src, to)


for f in ('01_check_gilcannon1c.sql', '02_world_gilcannon1c_v1.sql'):
    copy(J(W, 'sql', f), u'01_服务端_SQL', f)
copy(J(W, 'sql', 'RebornGilneasCannon.lua'), u'02_覆盖到服务端lua_scripts', 'RebornGilneasCannon.lua')
copy(J(W, 'sql', 'undo_gilcannon1c.sql'), u'03_撤销', 'undo_gilcannon1c.sql')
copy(J(P1B, u'02_覆盖到服务端根目录', 'lua_scripts', 'RebornGilneasCannon.lua'), u'03_撤销', u'覆盖回lua_scripts', 'RebornGilneasCannon.lua')
for f in ('build.py', 'test_lua.py'):
    copy(J(W, f), 'scripts', f)
copy(r'D:\_zsdc\gil\cannon2\who.py', 'scripts', 'who.py')
put(J(PKG, u'README_覆盖与测试说明.md'), u'''# GILCANNON1C V1：炮前的狂暴猎手也计入《血与灰烬》

**服务端：world 数据库 + 覆盖 1 个 Lua。没有客户端文件。** 状态：离线检查通过，实机未测。

前提：GILCANNON1B 的客户端、服务端文件已放好(现场已核对：服务端 Vehicle.dbc、Lua 和客户端 Patch-X 都是 1B 的)。

## 为什么杀了不计数

炮前最近的几只(13 到 26 码)是我在上一批放到广场上的**狂暴猎手**，给后面《最后的防线》用的。任务只认**血牙猎手**，打死狂暴猎手不加数。炮口又抬得不高时，炮弹多半落在它们身上。

现在打死狂暴猎手同样计入本任务，后面《最后的防线》照常计数。

## 炮口和数量

安装 SQL 里把上一包的三条设置又执行了一遍(可抬高的载具、25 只)，万一上次没执行到，这次补上。

任务栏现在还显示 0/20，是客户端缓存的旧内容，**需要删除客户端 `Cache` 目录**。

## 安装

1. 对 `acore_world` 执行 `01_服务端_SQL/01_check_gilcannon1c.sql`，把结果发我(上一包执行过时是 **976、25、0**；不是也可以继续装)。
2. 停 worldserver。
3. 执行 `01_服务端_SQL/02_world_gilcannon1c_v1.sql`，读回应为 **976、25、35229**。
4. 把 `02_覆盖到服务端lua_scripts/RebornGilneasCannon.lua` 覆盖到服务端 `lua_scripts`。
5. 退出游戏，删除 `C:\\000ref\\WarcraftXL试装_client\\Cache` 目录。
6. 启动 worldserver 和游戏。

## 测试

- 任务栏应显示 x/25。
- 打任意一种狼人，数字都应增加。
- 坐上炮后抬高炮口：按住鼠标右键向上移动。若仍抬不高，把第 1 步和第 3 步的结果一起发我。

## 撤销

停 worldserver，执行 `03_撤销/undo_gilcannon1c.sql`，把 `03_撤销/覆盖回lua_scripts` 里的文件覆盖回去，启动。
''')
put(J(PKG, 'CHECKLIST.md'), u'''# GILCANNON1C 检查清单(2026-11-29)

| 项目 | 结果 | 证据 |
|---|---|---|
| 原因 | 炮前最近 4 只是 35627；任务目标是 35229 | scripts/who.py(按已交付 SQL 计算) |
| 现场 | 服务端 Vehicle.dbc、Lua、客户端 Patch-X 均为 1B | build.py、state 查询 |
| 任务栏 20 | 客户端 questcache 里仍是旧记录(20 只、旧文字) | Cache/WDB 读取 |
| 计数 | creature_template 35627 KillCredit1=35229；补判脚本同时处理两种 | SQL、Lua |
| 脚本测试 | Lua 5.2 模拟通过 | test_lua.py |
| 仰角 | **未确认**：数据库是否已是 976 无法读取，请用户回报读数 | |
| 实机 | **未测** | |
''')
put(J(PKG, 'memory.md'), u'''# GILCANNON1C V1

- 2026-11-29 用户截图：杀了 2 只仍 0/20，炮口抬不高。
- 原因：打到的是 35627 狂暴猎手(我在 GIL4A 放在炮前广场)。
- 改法：KillCredit1、补判脚本、重放 1B 三条 UPDATE；要求删 Cache。
- 仰角是否生效待用户回报 976 读数。
''')
put(J(PKG, 'tutor.md'), u'''# “杀了不计数”先查打的是谁

按已交付的刷新点算每个射界里各生物编号的数量。外观一样的两种怪，任务只认其中一种时，用 KillCredit 并到一起或分开摆放。
任务栏数量不变时看客户端 Cache/WDB 里的记录。
''')
lines = []
for base_, _, fs in os.walk(PKG):
    for f in fs:
        full = J(base_, f)
        lines.append('%s  %s' % (sha(rd(full)), os.path.relpath(full, PKG).replace('\\', '/')))
put(J(PKG, 'SHA256SUMS.txt'), '\n'.join(sorted(lines, key=lambda x: x[66:])) + '\n')
assert not [l for l in lines if sha(rd(J(PKG, l[66:]))) != l[:64]]


def append(path, body):
    prev = rd(path)
    nl = b'\r\n' if b'\r\n' in prev else b'\n'
    more = (b'' if prev.endswith(b'\n') else nl) + body.encode('utf-8').replace(b'\n', nl)
    open(path, 'ab').write(more)
    assert rd(path) == prev + more


append(J(WS, u'协作说明_并行开发.md'),
       u'| 2026-11-29 | Claude | GILCANNON1C V1：狂暴猎手 35627 计入 14218，重放 1B 设置 | 候选(实机未测) | 仅 world 四条 UPDATE + 覆盖 lua_scripts/RebornGilneasCannon.lua | 前提 GILCANNON1B 文件；离线通过 | 000Ascendupdate20261129/%s | 与 Codex 当日项目无交叉 |\n' % NAME)
append(J(WS, 'beascendskills', 'port-retail-zone-end-to-end', 'SKILL.md'), u'''
## 教训：外观相同的两种怪(GILCANNON1C，2026-11-29)
- 用户实机“杀了不计数”：炮前混放了另一个任务的同外观狼人。放怪后按射界统计各编号；需要时用 KillCredit 合并。
''')
print(PKG)
print('files', len(lines), 'hashes ok')
