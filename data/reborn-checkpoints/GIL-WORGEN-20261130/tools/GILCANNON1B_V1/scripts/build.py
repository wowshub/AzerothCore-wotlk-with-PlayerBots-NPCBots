# -*- coding: utf-8 -*-
"""GILCANNON1B: the guns can aim higher (new Vehicle row), the impact is judged by script too, the quest asks for 25."""
import io, os, sys, re, math, glob, struct, hashlib, shutil, sqlite3, subprocess

exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])
J = os.path.join
W = r'D:\_zsdc\gil\cannon2'
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
DAY = J(WS, '000Ascendupdate', '000Ascendupdate20261129')
SRV_ROOT = J(WS, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend')
CODE = J(WS, 'beascendcode', 'AzerothCore-wotlk-with-PlayerBots-NPCBots', 'data', 'sql', 'base', 'db_world')
NAME = u'claudefix_20261129_阶段GILCANNON1B_V1_吉尔尼斯火炮可抬高仰角_落点补判_血与灰烬25只_Claude'
PKG = J(DAY, NAME)
assert not os.path.exists(PKG), 'package exists'
rd = lambda p: open(p, 'rb').read()
sha = lambda b: hashlib.sha256(b).hexdigest()
text = lambda p: open(p, encoding='utf-8').read()
CANNON, QUEST, OLDV, NEWV, KILLS = 9196400, 14218, 139, 976, 25
LOW, HIGH = -0.60, 0.96                       # radians: about -34 and +55 degrees (stock: +-25)
GRAV, SPEED = 19.29, 35.0
reach = lambda a: SPEED * SPEED * math.sin(2 * min(a, math.pi / 4)) / GRAV
print('level ground reach: before %.0f yd, after %.0f yd' % (reach(0.436), reach(HIGH)))


def add_row(d):
    magic, n, nf, rs, ss = struct.unpack_from('<4sIIII', d)
    assert magic == b'WDBC' and rs == nf * 4 == 160
    recs = [d[20 + i * rs:20 + (i + 1) * rs] for i in range(n)]
    ids = [struct.unpack_from('<I', r)[0] for r in recs]
    assert NEWV not in ids and max(ids) < NEWV
    base = bytearray(recs[ids.index(OLDV)])
    turn, pspeed, pmin, pmax = struct.unpack_from('<4f', base, 8)
    assert abs(pmin + 0.436) < 0.01 and abs(pmax - 0.436) < 0.01, (pmin, pmax)
    struct.pack_into('<I', base, 0, NEWV)
    struct.pack_into('<2f', base, 16, LOW, HIGH)
    out = struct.pack('<4sIIII', magic, n + 1, nf, rs, ss) + b''.join(recs) + bytes(base) + d[20 + n * rs:]
    assert out[20:20 + n * rs] == d[20:20 + n * rs] and out[20 + (n + 1) * rs:] == d[20 + n * rs:]
    return out


OUT = J(W, 'out')
shutil.rmtree(OUT, ignore_errors=True)
book = text(J(WS, u'台账_YB_XA共享文件哈希.md'))
ledger = []
live = dict(carriers('DBFilesClient' + B + 'Vehicle.dbc'))['Patch-X.mpq']
targets = [(u'客户端 X Vehicle.dbc', live, J('client', 'DBFilesClient', 'Vehicle.dbc'))]
for sub in ('', 'zhCN'):
    p = J(SRV_ROOT, 'Data', 'dbc', sub, 'Vehicle.dbc')
    if os.path.exists(p):
        targets.append((u'服务端 Data/dbc/%sVehicle.dbc' % (sub + '/' if sub else ''), rd(p), J('server', 'Data', 'dbc', sub, 'Vehicle.dbc')))
for label, before, path in targets:
    after = add_row(before)
    for root, data in (('', after), ('undo', before)):
        full = J(OUT, root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        open(full, 'wb').write(data)
    ledger.append((label, sha(before), sha(after)))
    print(label, sha(before)[:12], '->', sha(after)[:12])
# ------------------------------------------------------------------ SQL on top of GILCANNON1A
old = text(glob.glob(J(DAY, u'claudefix_*GILCANNON1A_V1_*', '01_*', '02_*.sql'))[0])
oldlog = re.search(r"UPDATE `quest_template` SET `RequiredNpcOrGoCount1` = 80, `LogDescription` = '((?:[^']|'')*)' WHERE `ID` = 14218;", old)[1]
newlog = oldlog.replace(u'消灭80只血牙猎手', u'消灭%d只血牙猎手' % KILLS).replace(u'开炮(技能栏第1个)', u'开炮(技能栏第1个，抬高炮口可打更远)')
assert newlog.count(u'25只') == 1 and u'抬高' in newlog
upd = lambda n, log, veh: (u"UPDATE `creature_template` SET `VehicleId` = %d WHERE `entry` = %d;\n"
                           u"UPDATE `quest_template` SET `RequiredNpcOrGoCount1` = %d, `LogDescription` = '%s' WHERE `ID` = %d;\n"
                           u"UPDATE `quest_template_locale` SET `Objectives` = '%s' WHERE `ID` = %d AND `locale` = 'zhCN';\n") % (veh, CANNON, n, log, QUEST, log, QUEST)
read = (u"SELECT (SELECT `VehicleId` FROM `creature_template` WHERE `entry` = %d) AS vehicle_must_be_%d,\n"
        u"       (SELECT `RequiredNpcOrGoCount1` FROM `quest_template` WHERE `ID` = %d) AS kills_must_be_%d;\n") % (CANNON, NEWV, QUEST, KILLS)
sql = (u'-- GILCANNON1B V1 (Claude) - 火炮换用可抬高仰角的载具设定，《血与灰烬》改为 25 只。前提：GILCANNON1A 已装。停 worldserver，在 acore_world 执行，再启动。可重复执行。\n'
       u'-- 必须先放好服务端 Data/dbc 的新 Vehicle.dbc，否则服务器认不出载具 976。\nSET NAMES utf8mb4;\n') + upd(KILLS, newlog, NEWV) + read
check = u'''-- GILCANNON1B 安装前检查(只读，acore_world)。应为 1、1。
SET NAMES utf8mb4;
SELECT (SELECT COUNT(*) FROM `creature_template` WHERE `entry` = %d AND `VehicleId` IN (%d, %d)) AS cannon_from_1a_must_be_1,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` = %d) AS quest_must_be_1;
''' % (CANNON, OLDV, NEWV, QUEST)
undo = u'-- 撤销 GILCANNON1B：回到 GILCANNON1A(上下 25 度，80 只)。\nSET NAMES utf8mb4;\n' + upd(80, oldlog, OLDV)
os.makedirs(J(W, 'sql'), exist_ok=True)
for n, s in (('01_check_gilcannon1b.sql', check), ('02_world_gilcannon1b_v1.sql', sql), ('undo_gilcannon1b.sql', undo)):
    open(J(W, 'sql', n), 'w', encoding='utf-8', newline='\n').write(s)
db = sqlite3.connect(':memory:')
db.execute('create table creature_template (entry, VehicleId)')
db.execute('create table quest_template (ID, RequiredNpcOrGoCount1, LogDescription)')
db.execute('create table quest_template_locale (ID, locale, Objectives)')
db.execute('insert into creature_template values (?, ?)', (CANNON, OLDV))
db.execute('insert into quest_template values (?, 80, ?)', (QUEST, oldlog.replace("''", "'")))
db.execute("insert into quest_template_locale values (?, 'zhCN', ?)", (QUEST, oldlog.replace("''", "'")))
snap = lambda: [db.execute('select * from %s' % t).fetchall() for t in ('creature_template', 'quest_template', 'quest_template_locale')]


def run(body):
    out = None
    for s in re.split(r';\s*\n', '\n'.join(l for l in body.splitlines() if not l.startswith('--'))):
        if s.strip() and not s.strip().startswith('SET NAMES'):
            out = db.execute(s).fetchall()
    return out


before = snap()
assert run(check) == [(1, 1)]
assert run(sql) == run(sql) == [(NEWV, KILLS)] and run(check) == [(1, 1)]
run(undo)
assert snap() == before
print('SQL offline checks passed')
t = subprocess.run([sys.executable, J(W, 'test_lua.py')], capture_output=True, text=True, encoding='utf-8', errors='replace')
print(t.stdout.strip())
assert 'checks passed' in t.stdout, t.stderr
assert not os.path.exists(J(SRV_ROOT, 'lua_scripts', 'RebornGilneasCannon.lua'))
hits = [p for p in glob.glob(J(SRV_ROOT, 'lua_scripts', '**', '*.lua'), recursive=True) if '52435' in open(p, encoding='utf-8', errors='replace').read()]
assert not hits, hits


def put(path, body):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='\n').write(body)


def copy(src, *dst):
    to = J(PKG, *dst)
    os.makedirs(os.path.dirname(to), exist_ok=True)
    shutil.copyfile(src, to)


rel = lambda base: sorted(os.path.relpath(J(a, f), base) for a, _, fs in os.walk(base) for f in fs)
for f in rel(J(OUT, 'client')):
    copy(J(OUT, 'client', f), u'01_导入Patch-X.mpq', f)
for f in rel(J(OUT, 'server')):
    copy(J(OUT, 'server', f), u'02_覆盖到服务端根目录', f)
copy(J(W, 'RebornGilneasCannon.lua'), u'02_覆盖到服务端根目录', 'lua_scripts', 'RebornGilneasCannon.lua')
for f in ('01_check_gilcannon1b.sql', '02_world_gilcannon1b_v1.sql'):
    copy(J(W, 'sql', f), u'03_服务端_SQL', f)
for f in rel(J(OUT, 'undo', 'client')):
    copy(J(OUT, 'undo', 'client', f), u'04_撤销', u'导回Patch-X.mpq', f)
for f in rel(J(OUT, 'undo', 'server')):
    copy(J(OUT, 'undo', 'server', f), u'04_撤销', u'覆盖回服务端根目录', f)
copy(J(W, 'sql', 'undo_gilcannon1b.sql'), u'04_撤销', 'undo_gilcannon1b.sql')
for f in ('build.py', 'test_lua.py', 'look.py'):
    copy(J(W, f), 'scripts', f)
put(J(PKG, u'README_覆盖与测试说明.md'), u'''# GILCANNON1B V1：火炮能抬高炮口，落点补判，《血与灰烬》25 只

状态：离线检查通过，**实机未测**。客户端 1 个 DBC；服务端 DBC、1 个新 Lua、world SQL。不需要编译程序。

前提：GILCANNON1A V1 已装。

## 改动

| 问题 | 处理 |
|---|---|
| 炮口抬不高 | 原版这门炮限制在上下 25 度，平地最远约 50 码。改为向下 34 度、向上 55 度，最远约 63 码 |
| 打在狼人旁边不计数 | 加落点补判：炮弹落地后，落点 14 码内还活着的血牙猎手一并击倒并计入任务 |
| 数量太多 | 80 只改为 **25 只** |

不计数的确切原因我没有在游戏里复现。按服务器代码，爆炸要从落点能“看到”狼人才算命中，本服地面模型可能让它落空；补判绕开了这一点。原版炮弹的伤害照常。

炮前现有的刷新点：正前方 50 码内约 15 个，66 码内约 40 个，刷新 15 秒。

## 安装(先退出游戏，关掉 MPQ 编辑器)

1. 客户端：把 `01_导入Patch-X.mpq` 里的 `DBFilesClient/Vehicle.dbc` 导入 Patch-X，删除客户端 `Cache` 目录。
2. 对 `acore_world` 执行 `03_服务端_SQL/01_check_gilcannon1b.sql`，应为 **1、1**。
3. 停 worldserver。
4. 把 `02_覆盖到服务端根目录` 覆盖到服务端根目录。
5. 执行 `03_服务端_SQL/02_world_gilcannon1b_v1.sql`，读回应为 **%(v)d、%(k)d**。
6. 启动 worldserver。

客户端和服务端的 Vehicle.dbc 要一起换，只换一边会坐不上炮或角度不生效。

## 测试

`.go xyz -1514 1586 27 12654`，坐上炮。

- 炮口能否明显抬高，最远打到哪里。
- 打在狼人身上、打在狼人旁边几码，任务数字是否都增加。
- 出现“炮弹落点又放倒了 N 只”时，说明是补判在起作用，告诉我出现得多不多。
- 打到 25 只后任务是否完成。

## 撤销

1. 退出游戏，停 worldserver。
2. 导回 `04_撤销/导回Patch-X.mpq`，覆盖回 `04_撤销/覆盖回服务端根目录`，删除 `lua_scripts/RebornGilneasCannon.lua`。
3. 执行 `04_撤销/undo_gilcannon1b.sql`，启动 worldserver。

以后重装 GIL4A 或 GILCANNON1A 的 SQL 后，需要再执行本包第 5 步。
''' % dict(v=NEWV, k=KILLS))
put(J(PKG, 'CHECKLIST.md'), u'''# GILCANNON1B 检查清单(2026-11-29)

| 项目 | 结果 | 证据 |
|---|---|---|
| 仰角限制 | Vehicle 139：pitch ±0.436 | Vehicle.dbc |
| 改法 | 追加 976(复制 139，pitch -0.60..0.96)，旧行不动 | build.py |
| 计数原因 | 击杀奖励路径对载具有效；面积伤害要求落点到目标有视线(CheckEffectTarget)。实机未复现，属推断 | Spell.cpp |
| 补判 | ALE 法术事件 52435(只认生物 9196400)；原版击杀过的不重复计(只处理仍活着的；脚本击杀本身不给奖励) | Lua、测试 |
| 脚本测试 | Lua 5.2 模拟通过 | test_lua.py |
| SQL | 装两次与撤销通过(sqlite) | build.py |
| 共享文件 | Patch-X 新增 Vehicle.dbc；打包时读现场为输入 | 台账 |
| 实机 | **未测** | |
''')
put(J(PKG, 'memory.md'), u'''# GILCANNON1B V1

- 2026-11-29 用户：能上下炮；仰角抬不高；打狼人旁边不计数；周围狼人顶多 20-30。
- Vehicle 976(pitch -0.60..0.96)，RebornGilneasCannon.lua 落点补判(14 码)，14218 改 25。
- 状态：候选，实机未测。
''')
put(J(PKG, 'tutor.md'), u'''# 载具炮的手感

- 仰角在 Vehicle.dbc(字段：转速、俯仰速度、俯角、仰角)，射程约 v²·sin2θ/g。要更远就加一个自建行，双端一起换。
- 自制地图上面积伤害可能因视线判定落空，可用 ALE `RegisterSpellEvent(法术, 2)` 读 `GetTargetDest` 做落点补判。
- 定任务数量前先数射界里实际有几个刷新点。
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


append(J(WS, u'台账_YB_XA共享文件哈希.md'), u'\n## 2026-11-29 GILCANNON1B V1(Claude，待用户安装；输入=现场 Vehicle.dbc)\n|文件|输入|输出|\n|---|---|---|\n' + ''.join(u'|%s|%s|%s|\n' % l for l in ledger))
append(J(WS, u'协作说明_并行开发.md'),
       u'| 2026-11-29 | Claude | GILCANNON1B V1：吉尔尼斯火炮仰角(Vehicle 976)、落点补判脚本、14218 改 25 只 | 候选(实机未测) | 客户端 X Vehicle.dbc；服务端 Vehicle.dbc、lua_scripts/RebornGilneasCannon.lua、world 三条 UPDATE | 前提 GILCANNON1A；哈希见台账；离线通过 | 000Ascendupdate20261129/%s | 他人改 Vehicle.dbc 请以本包输出或现场最新为底 |\n' % NAME)
append(J(WS, 'beascendskills', 'port-retail-zone-end-to-end', 'SKILL.md'), u'''
## 候选：火炮仰角与落点补判(GILCANNON1B，2026-11-29，实机未测)
- 用户实机：血色大炮能上下，但仰角限 25 度、打在怪旁边不计数。改 Vehicle 自建行并加 ALE 法术事件补判，见包内 `scripts/`。
''')
print(PKG)
print('files', len(lines), 'hashes ok')
