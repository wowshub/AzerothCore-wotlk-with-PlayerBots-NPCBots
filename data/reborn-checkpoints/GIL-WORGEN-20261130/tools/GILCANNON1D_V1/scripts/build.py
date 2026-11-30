# -*- coding: utf-8 -*-
"""GILCANNON1D: swap the guns to the stock Wintergrasp tower cannon (vehicle 244, spell 51421, display 27101)."""
import io, os, sys, re, glob, struct, hashlib, shutil, sqlite3, subprocess

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
W = r'D:\_zsdc\gil\cannon4'
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
DAY = J(WS, '000Ascendupdate', '000Ascendupdate20261129')
SRV = J(WS, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend')
CODE = J(WS, 'beascendcode', 'AzerothCore-wotlk-with-PlayerBots-NPCBots', 'data', 'sql', 'base', 'db_world')
NAME = u'claudefix_20261129_阶段GILCANNON1D_V1_吉尔尼斯换用冬拥湖城防炮_仰角60度_Claude'
PKG = J(DAY, NAME)
assert not os.path.exists(PKG), 'package exists'
rd = lambda p: open(p, 'rb').read()
sha = lambda b: hashlib.sha256(b).hexdigest()
text = lambda p: open(p, encoding='utf-8').read()
P1C = glob.glob(J(DAY, u'claudefix_*GILCANNON1C_V1_*'))[0]
CANNON, VEH, SPELL, DISP = 9196400, 244, 51421, 27101
OLD = (976, 52435, 25723)
# ------------------------------------------------------------------ the stock pieces exist on this server
b = rd(J(SRV, 'Data', 'dbc', 'Vehicle.dbc'))
_, n, nf, rs, ss = struct.unpack_from('<4sIIII', b)
row = next(b[20 + i * rs:20 + (i + 1) * rs] for i in range(n) if struct.unpack_from('<I', b, 20 + i * rs)[0] == VEH)
turn, pspeed, pmin, pmax = struct.unpack_from('<4f', row, 8)
print('vehicle %d pitch %.0f..%.0f degrees' % (VEH, pmin * 57.2958, pmax * 57.2958))
assert pmax > 1.0
stock = text(J(CODE, 'creature_template_model.sql'))
assert '(28366,0,27101,' in stock and '(%d,7,' % DISP not in '' and '\n(27101,' in text(J(CODE, 'creature_model_info.sql'))
assert '(28366,0,51421,' in text(J(CODE, 'creature_template_spell.sql'))
assert rd(J(SRV, 'lua_scripts', 'RebornGilneasCannon.lua')) == rd(J(P1C, u'02_覆盖到服务端lua_scripts', 'RebornGilneasCannon.lua')), '1C script not in place'


def upd(veh, spell, disp):
    return (u'UPDATE `creature_template` SET `VehicleId` = %d WHERE `entry` = %d;\n'
            u'UPDATE `creature_template_model` SET `CreatureDisplayID` = %d WHERE `CreatureID` = %d;\n'
            u'UPDATE `creature_template_spell` SET `Spell` = %d WHERE `CreatureID` = %d AND `Index` = 0;\n') % (veh, CANNON, disp, CANNON, spell, CANNON)


read = (u'SELECT (SELECT `VehicleId` FROM `creature_template` WHERE `entry` = %d) AS vehicle_must_be_%d,\n'
        u'       (SELECT `Spell` FROM `creature_template_spell` WHERE `CreatureID` = %d AND `Index` = 0) AS shot_must_be_%d,\n'
        u'       (SELECT `CreatureDisplayID` FROM `creature_template_model` WHERE `CreatureID` = %d) AS look_must_be_%d;\n') % (CANNON, VEH, CANNON, SPELL, CANNON, DISP)
sql = (u'-- GILCANNON1D V1 (Claude) - 叛军火炮换成冬拥湖城防炮(原版载具 244、技能 51421、外观 27101)。前提：GILCANNON1A 到 1C 已装。\n'
       u'-- 停 worldserver，在 acore_world 执行，再启动。可重复执行。重装更早的火炮 SQL 后需要再执行本文件。\nSET NAMES utf8mb4;\n') + upd(VEH, SPELL, DISP) + read
undo = u'-- 撤销 GILCANNON1D：换回上一版的炮。另把撤销目录里的 Lua 覆盖回去。\nSET NAMES utf8mb4;\n' + upd(*OLD)
check = u'''-- GILCANNON1D 安装前检查(只读，acore_world)。应为 1。
SET NAMES utf8mb4;
SELECT COUNT(*) AS cannon_installed_must_be_1 FROM `creature_template` WHERE `entry` = %d;
''' % CANNON
old_lua = text(J(P1C, u'02_覆盖到服务端lua_scripts', 'RebornGilneasCannon.lua'))
lua = old_lua


def sub(a, b_):
    global lua
    assert lua.count(a) == 1, a
    lua = lua.replace(a, b_)


sub(u'local CANNON, SHOT = 9196400, 52435\n', u'local CANNON, SHOT = 9196400, 51421      -- 冬拥湖城防炮的开炮技能\n')
sub(u'local SPEED, SETTLE = 35, 600           -- 炮弹速度(码/秒)、落地后再等多少毫秒\n', u'local SPEED, SETTLE = 10, 800           -- 按最慢的炮弹速度估算，保证在落地之后补判\n')
sub(u'return                              -- 原版死亡骑士任务也用这个技能\n', u'return                              -- 冬拥湖的炮也用这个技能\n')
os.makedirs(J(W, 'sql'), exist_ok=True)
for n_, s in (('01_check_gilcannon1d.sql', check), ('02_world_gilcannon1d_v1.sql', sql), ('undo_gilcannon1d.sql', undo), ('RebornGilneasCannon.lua', lua)):
    open(J(W, 'sql', n_), 'w', encoding='utf-8', newline='\n').write(s)
t = text(r'D:\_zsdc\gil\cannon3\test_lua.py').replace(r"D:\_zsdc\gil\cannon3\sql\RebornGilneasCannon.lua", r"D:\_zsdc\gil\cannon4\sql\RebornGilneasCannon.lua")
for a_, b_ in (("g.HOOK[1][1] == 52435", "g.HOOK[1][1] == 51421"), ("int(40 / 35 * 1000) + 600", "int(40 / 10 * 1000) + 800"),
               ("'judged after the flight time (40 yd at 35 yd/s + 0.6 s)'", "'judged after the slowest possible flight'"), ("g.Cannon(28833, 'a', worgen)", "g.Cannon(28366, 'a', worgen)")):
    assert t.count(a_) == 1, a_
    t = t.replace(a_, b_)
open(J(W, 'test_lua.py'), 'w', encoding='utf-8', newline='\n').write(t)
r = subprocess.run([sys.executable, J(W, 'test_lua.py')], capture_output=True, text=True, encoding='utf-8', errors='replace')
print(r.stdout.strip())
assert 'checks passed' in r.stdout, r.stderr
db = sqlite3.connect(':memory:')
db.execute('create table creature_template (entry, VehicleId)')
db.execute('create table creature_template_model (CreatureID, CreatureDisplayID)')
db.execute('create table creature_template_spell (CreatureID, `Index`, Spell)')
db.execute('insert into creature_template values (?, ?)', (CANNON, OLD[0]))
db.execute('insert into creature_template_model values (?, ?)', (CANNON, OLD[2]))
db.execute('insert into creature_template_spell values (?, 0, ?)', (CANNON, OLD[1]))
snap = lambda: [db.execute('select * from %s' % t_).fetchall() for t_ in ('creature_template', 'creature_template_model', 'creature_template_spell')]


def run(body):
    out = None
    for s in re.split(r';\s*\n', '\n'.join(l for l in body.splitlines() if not l.startswith('--'))):
        if s.strip() and not s.strip().startswith('SET NAMES'):
            out = db.execute(s).fetchall()
    return out


before = snap()
assert run(check) == [(1,)]
assert run(sql) == run(sql) == [(VEH, SPELL, DISP)]
run(undo)
assert snap() == before
print('SQL offline checks passed')


def put(path, body):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='\n').write(body)


def copy(src, *dst):
    to = J(PKG, *dst)
    os.makedirs(os.path.dirname(to), exist_ok=True)
    shutil.copyfile(src, to)


for f in ('01_check_gilcannon1d.sql', '02_world_gilcannon1d_v1.sql'):
    copy(J(W, 'sql', f), u'01_服务端_SQL', f)
copy(J(W, 'sql', 'RebornGilneasCannon.lua'), u'02_覆盖到服务端lua_scripts', 'RebornGilneasCannon.lua')
copy(J(W, 'sql', 'undo_gilcannon1d.sql'), u'03_撤销', 'undo_gilcannon1d.sql')
copy(J(P1C, u'02_覆盖到服务端lua_scripts', 'RebornGilneasCannon.lua'), u'03_撤销', u'覆盖回lua_scripts', 'RebornGilneasCannon.lua')
for f in ('build.py', 'test_lua.py'):
    copy(J(W, f), 'scripts', f)
put(J(PKG, u'README_覆盖与测试说明.md'), u'''# GILCANNON1D V1：换用冬拥湖城防炮

**服务端：world 数据库 + 覆盖 1 个 Lua。没有客户端文件。** 状态：离线检查通过，实机未测。

前提：GILCANNON1A、1B、1C 已装。

## 换了什么

| 项目 | 原来 | 现在 |
|---|---|---|
| 炮 | 血色大炮(死亡骑士任务) | 冬拥湖城防炮，原版战场里给玩家瞄准用的 |
| 仰角 | 上限 25 度(上一版数据里改到 55 度，实机没有生效) | 原版自带 -30 到 60 度 |
| 开炮 | 爆炸半径 12 码 | 爆炸半径 10 码，离落点越远伤害越低；本任务的狼人血少，范围内基本一炮倒 |
| 补判 | 保留 | 保留，改在炮弹落地之后(远距离会晚几秒) |

任务数量(25)和计数方式不变。

## 安装

1. 对 `acore_world` 执行 `01_服务端_SQL/01_check_gilcannon1d.sql`，应为 **1**。
2. 停 worldserver。
3. 执行 `01_服务端_SQL/02_world_gilcannon1d_v1.sql`，读回应为 **244、51421、27101**。
4. 把 `02_覆盖到服务端lua_scripts/RebornGilneasCannon.lua` 覆盖到服务端 `lua_scripts`。
5. 退出游戏，删除 `C:\\000ref\\WarcraftXL试装_client\\Cache` 目录。
6. 启动 worldserver 和游戏。

## 怎么抬炮口

坐上炮后任选一种：

1. 载具动作条左侧的**上下箭头按钮和竖直滑条**。
2. 按住鼠标右键上下移动。
3. 如果前两种看不到或没反应，在聊天框输入下面的指令(每次抬高一点，可做成宏)：

```
/run VehicleAimIncrement(0.15)
```

压低用 `/run VehicleAimDecrement(0.15)`。

## 测试时请告诉我

- 三种方法哪种能抬炮口。
- 动作条左侧有没有箭头按钮和滑条(截图最好带上屏幕底部)。
- 只有指令能抬而按钮没有的话，是界面插件的问题，我给你做两个按钮。

## 撤销

停 worldserver，执行 `03_撤销/undo_gilcannon1d.sql`，把 `03_撤销/覆盖回lua_scripts` 里的文件覆盖回去，启动。
''')
put(J(PKG, 'CHECKLIST.md'), u'''# GILCANNON1D 检查清单(2026-11-29)

| 项目 | 结果 | 证据 |
|---|---|---|
| 原版组合 | 28366 = 载具 244 + 技能 51421 + 外观 27101 | base SQL、Vehicle.dbc |
| 仰角 | -30..60 度 | Vehicle.dbc |
| 爆炸 | 51422：服务端修正半径 10 码，按距离衰减(spell_wg_reduce_damage_by_distance) | zone_wintergrasp.cpp、SpellInfoCorrections.cpp |
| 客户端 | 全部原版资源，无需改动 | |
| 1C 现场 | Lua 与 1C 一致 | build.py |
| 脚本与 SQL | Lua 5.2 模拟、装两次与撤销通过 | test_lua.py、build.py |
| 实机 | **未测**；上一版仰角为何没生效未查明(可能是界面按钮) | |
''')
put(J(PKG, 'memory.md'), u'''# GILCANNON1D V1

- 2026-11-29 用户：计数已通(5/25)，炮口仍抬不起来，要求“换炮”。
- 换为载具 244 / 技能 51421 / 外观 27101。
- DragonUI 的 vehicle.lua 接管了俯仰按钮和滑条；若换炮仍不行，让用户试 /run VehicleAimIncrement。
- 状态：候选，实机未测。
''')
put(J(PKG, 'tutor.md'), u'''# 选载具炮

要玩家瞄准的炮，直接用原版给玩家用的战场炮(冬拥湖 28366、远古海滩 27894、征服之岛 34944)，仰角到 60 度；任务用的固定炮(如血色大炮)仰角很小。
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
       u'| 2026-11-29 | Claude | GILCANNON1D V1：吉尔尼斯火炮换冬拥湖城防炮(载具244/技能51421/外观27101) | 候选(实机未测) | 仅 world 三条 UPDATE + 覆盖 lua_scripts/RebornGilneasCannon.lua；无客户端 | 前提 GILCANNON1A-1C；离线通过 | 000Ascendupdate20261129/%s | GILCANNON1B 的 Vehicle 976 保留未用 |\n' % NAME)
append(J(WS, 'beascendskills', 'port-retail-zone-end-to-end', 'SKILL.md'), u'''
## 候选：换用战场炮(GILCANNON1D，2026-11-29，实机未测)
- 用户实机：血色大炮即使改 Vehicle.dbc 仰角仍抬不起。换原版冬拥湖城防炮(244/51421/27101)；原因未查明，先让用户试按钮和 `/run VehicleAimIncrement`。
''')
print(PKG)
print('files', len(lines), 'hashes ok')
