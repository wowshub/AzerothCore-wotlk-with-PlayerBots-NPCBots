# -*- coding: utf-8 -*-
"""GIL8C V1: make the Endgame gunship visible and reachable - SQL, script, offline tests, package."""
import io, os, sys, re, sqlite3, shutil, hashlib, subprocess
from lupa.lua52 import LuaRuntime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
W = r'D:\_zsdc\gil\b8c'
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
SRV = J(WS, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend')
CODE = J(WS, 'beascendcode', 'AzerothCore-wotlk-with-PlayerBots-NPCBots', 'data', 'sql', 'base', 'db_world')
NAME = u'claudefix_20261130_阶段GIL8C_V1_最后决战炮艇看得见够得着_Claude'
PKG = J(WS, '000Ascendupdate', '000Ascendupdate20261130', NAME)
assert not os.path.exists(PKG)
rd = lambda p: open(p, 'rb').read()
sha = lambda b: hashlib.sha256(b).hexdigest()
SHIP = 9210082
DROP = 79.0


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='\n').write(text)


# the two ship rows exactly as GIL8A inserted them
a = open(r'D:\_zsdc\gil\b8\sql\02_world_gil8a_v1.sql', encoding='utf-8').read()
second = re.search(r"\(@o \+ \d+, 9210082, 12654, 1, 1, -1578\.320, ([^']*)'GIL8A 9210082'\)", a)
assert second
back = "(@o + 1, 9210082, 12654, 1, 1, -1578.320, " + second.group(1) + "'GIL8A 9210082')"
install = u'''-- GIL8C V1 (Claude) - 《最后决战》的部落炮艇：降低到离海面约 80 码、200 码内可见，去掉另一艘没有兽人的装饰炮艇。
-- 前提：GIL8A V1 已装。停 worldserver，在 acore_world 执行，再启动。可重复执行。
SET NAMES utf8mb4;
UPDATE `gameobject_template` SET `Data3` = 1 WHERE `entry` = 9210082;
DELETE FROM `gameobject` WHERE `map` = 12654 AND `id` = 9210082 AND `position_x` < -1500;
UPDATE `gameobject` SET `position_z` = 80.083 WHERE `map` = 12654 AND `id` = 9210082 AND `Comment` = 'GIL8A 9210082';
UPDATE `creature` SET `position_z` = `position_z` - 79 WHERE `map` = 12654 AND `Comment` = 'GIL8A 42141' AND `position_z` > 150;
UPDATE `creature_template_addon` SET `visibilityDistanceType` = 4 WHERE `entry` = 42141;
SELECT (SELECT COUNT(*) FROM `gameobject_template` WHERE `entry` = 9210082 AND `Data3` = 1) AS ship_large_must_be_1,
       (SELECT COUNT(*) FROM `gameobject` WHERE `map` = 12654 AND `id` = 9210082 AND `position_z` < 100) AS ships_must_be_1,
       (SELECT COUNT(*) FROM `creature` WHERE `map` = 12654 AND `Comment` = 'GIL8A 42141' AND `position_z` < 150) AS grunts_must_be_12;
'''
check = u'''-- GIL8C V1 安装前检查(只读，acore_world)。应为 1、12。
SELECT (SELECT COUNT(*) FROM `gameobject_template` WHERE `entry` = 9210082) AS ship_template_must_be_1,
       (SELECT COUNT(*) FROM `creature` WHERE `map` = 12654 AND `Comment` = 'GIL8A 42141') AS grunts_must_be_12;
'''
undo = u'''-- 撤销 GIL8C (停服执行，acore_world)
SET NAMES utf8mb4;
SET @spawn_limit := 16777215;
UPDATE `gameobject_template` SET `Data3` = 0 WHERE `entry` = 9210082;
UPDATE `gameobject` SET `position_z` = 159.083 WHERE `map` = 12654 AND `id` = 9210082 AND `Comment` = 'GIL8A 9210082';
UPDATE `creature` SET `position_z` = `position_z` + 79 WHERE `map` = 12654 AND `Comment` = 'GIL8A 42141' AND `position_z` < 150;
UPDATE `creature_template_addon` SET `visibilityDistanceType` = 3 WHERE `entry` = 42141;
SELECT COALESCE(MAX(`guid`), 0) INTO @o FROM `gameobject` WHERE `guid` < @spawn_limit;
INSERT INTO `gameobject` (`guid`, `id`, `map`, `spawnMask`, `phaseMask`, `position_x`, `position_y`, `position_z`, `orientation`, `rotation0`, `rotation1`, `rotation2`, `rotation3`, `spawntimesecs`, `animprogress`, `state`, `Comment`) VALUES
%s;
''' % back
for n, t in (('01_check_gil8c.sql', check), ('02_world_gil8c_v1.sql', install), ('undo_gil8c.sql', undo)):
    put(J(W, 'sql', n), t)
t = subprocess.run([sys.executable, r'D:\_zsdc\gil\b1\typecheck.py', J(W, 'sql', '02_world_gil8c_v1.sql')], capture_output=True, text=True, encoding='utf-8', errors='replace')
assert 'problems 0 distinct 0' in t.stdout, t.stdout[-800:] + t.stderr[-400:]
# sqlite: seeded from the GIL8A rows
db = sqlite3.connect(':memory:')
cols = lambda tb: re.findall(r'^\s+`(\w+)`\s', (lambda s: s[s.index('CREATE TABLE'):s.index(') ENGINE')])(open(J(CODE, tb + '.sql'), encoding='utf-8', errors='replace').read()), re.M)
for tb in ('gameobject_template', 'gameobject', 'creature', 'creature_template_addon'):
    db.execute('create table `%s` (%s)' % (tb, ', '.join('`%s` default 0' % c for c in cols(tb))))
for stmt in a.split(';\n'):
    s = stmt.strip()
    m = re.match(r'INSERT INTO `(gameobject_template|gameobject|creature|creature_template_addon)` ', s)
    if m:
        s = s.replace('@o + ', '0 + ').replace('@g + ', '0 + ')
        s = re.sub(r"'((?:[^'\\]|\\.|'')*)'", lambda q: "'" + q.group(1).replace("\\'", "''").replace('\\\\', '\\') + "'", s)
        db.execute(s)


def run(text):
    out, var = [], {}
    body = '\n'.join(l for l in text.split('\n') if not l.startswith('--'))
    for st in [x.strip() for x in body.split(';\n') if x.strip()]:
        st = st.rstrip(';')
        if st.startswith('SET '):
            continue
        into = re.search(r' INTO @(\w+)', st)
        if into:
            st = st.replace(into.group(0), '').replace('@spawn_limit', '16777215')
            var[into.group(1)] = db.execute(st).fetchone()[0]
            continue
        for k, v in var.items():
            st = st.replace('@' + k, str(v))
        rows = db.execute(st).fetchall()
        if st.startswith('SELECT'):
            out.append(rows[0])
    return out


def snap():
    out = {}
    for tb in ('gameobject_template', 'gameobject', 'creature', 'creature_template_addon'):
        rows = [list(r) for r in db.execute('select * from `%s`' % tb)]
        c = cols(tb)
        for r in rows:
            if tb == 'gameobject':
                r[c.index('guid')] = 0
            r[:] = [round(v, 2) if isinstance(v, float) else v for v in r]
        out[tb] = sorted(map(repr, rows))
    return out


before = snap()
assert run(check) == [(1, 12)], run(check)
one = run(install)
once = snap()
two = run(install)
assert one == two == [(1, 1, 12)] and snap() == once, (one, two)
z = [r[0] for r in db.execute("select position_z from creature where Comment = 'GIL8A 42141'")]
assert all(110 < v < 125 for v in z), z
run(undo)
assert snap() == before, {k: (len(before[k]), len(snap()[k])) for k in before if before[k] != snap()[k]}
print('sql ok: typecheck 0, double run', one, 'grunt heights %.0f..%.0f' % (min(z), max(z)), 'undo restores')
# script
L = LuaRuntime(unpack_returned_tuples=True)
L.execute('''
T, WORLD = {}, {}
function CreateLuaEvent(f) T[#T+1] = f end
function GetPlayersInWorld() return WORLD end
GRUNTS = 0
function Player()
  local p = {status = 3, veh = false, hippo = true, near = false, credit = 0, said = 0, gone = 0}
  function p:GetMapId() return 12654 end function p:GetQuestStatus(q) assert(q == 26706) return self.status end
  function p:GetGUIDLow() return 1 end function p:IsOnVehicle() return self.veh end
  function p:GetNearestCreature(r, e, h, d)
    if e == 9196503 then return self.hippo and {} or nil end
    assert(e == 42141 and r == 35 and d == 1)
    if not self.near then return nil end
    local who = self
    return {DespawnOrUnsummon = function() who.gone = who.gone + 1 end}
  end
  function p:SendAreaTriggerMessage() self.said = self.said + 1 end function p:SendBroadcastMessage() end
  function p:KilledMonsterCredit(e) assert(e == 42141) self.credit = self.credit + 1 end
  return p
end
function Tick() for _, f in ipairs(T) do f() end end
''')
L.execute(open(J(W, 'RebornGilneasGunship.lua'), encoding='utf-8').read())
L.execute('''
p = Player() WORLD = {p}
p.near = true Tick() A = {p.said, p.credit}
p.veh = true p.near = false Tick() Tick() B = {p.said, p.credit}
p.near = true for i = 1, 10 do Tick() end C = {p.credit, p.gone}
p.veh = false Tick() D = p.credit
p.veh = true p.near = false Tick() E = p.said
p.status = 1 p.near = true for i = 1, 4 do Tick() end F = p.credit
q = Player() q.veh = true q.hippo = false q.near = true WORLD = {q} Tick() G = {q.credit, q.said}
''')
g = L.globals()
assert list(g.A.values()) == [0, 0] and list(g.B.values()) == [1, 0], 'one hint, nothing on foot or far away'
assert list(g.C.values()) == [5, 5] and g.D == 5, 'one bomb every two seconds'
assert g.E == 7 and g.F == 5, 'hint again on a new ride, nothing after the quest is done'
assert list(g.G.values()) == [0, 0], 'only on the hippogryph'
print('script checks passed')
assert not os.path.exists(J(SRV, 'lua_scripts', 'RebornGilneasGunship.lua'))
for n, d in (('01_check_gil8c.sql', u'01_服务端_SQL'), ('02_world_gil8c_v1.sql', u'01_服务端_SQL'), ('undo_gil8c.sql', u'03_撤销')):
    os.makedirs(J(PKG, d), exist_ok=True)
    shutil.copyfile(J(W, 'sql', n), J(PKG, d, n))
os.makedirs(J(PKG, u'02_覆盖到服务端lua_scripts'))
shutil.copyfile(J(W, 'RebornGilneasGunship.lua'), J(PKG, u'02_覆盖到服务端lua_scripts', 'RebornGilneasGunship.lua'))
os.makedirs(J(PKG, 'scripts'))
shutil.copyfile(J(W, 'build.py'), J(PKG, 'scripts', 'build.py'))
put(J(PKG, u'README_覆盖与测试说明.md'), u'''# GIL8C V1：《最后决战》的部落炮艇看得见、够得着

状态：离线检查通过，**实机未测**。只改服务端。前提：GIL8A V1 已装。

## 原因
任务目标是**飞在海面上空的部落炮艇**(原高度约 195 码)。服务端默认只显示 100 码内的物体，在海面上看不到它；海面上看得见的几艘船是地图自带的装饰船，打它们不计数。

## 改动
| 项 | 改后 |
|---|---|
| 炮艇和兽人高度 | 整体降低 79 码，兽人离海面约 115 码(在装饰船桅杆上方) |
| 可见距离 | 炮艇 200 码、兽人约 400 码 |
| 另一艘没有兽人的装饰炮艇 | 删掉，避免打错 |
| 投炸药 | 骑角鹰兽飞到兽人 35 码内，每 2 秒自动炸掉 1 个并计数；用技能射击同样有效 |
| 提示 | 骑上角鹰兽时告诉你方向 |

## 安装
1. 关闭 worldserver。
2. 对 acore_world 执行 `01/01_check_gil8c.sql`，应为 1、12。
3. 执行 `01/02_world_gil8c_v1.sql`，读回 1、1、12。
4. `02` 的 `RebornGilneasGunship.lua` 放进 `lua_scripts`。
5. 删客户端 `Cache`，启动。已接任务不用重接。

## 测试
在龙骨港骑角鹰兽，向**正西**飞(地图黄色标记)，按空格上升到约 100 码高。靠近炮艇应能看到它和兽人，自动投炸药计数，5 个完成后送回港口。

## 撤销
停服执行 `03/undo_gil8c.sql`，删除该 lua。
''')
put(J(PKG, 'memory.md'), u'# GIL8C V1\n- 2026-11-30 用户打海面装饰船不计数：炮艇在 195 码高空、超出 100 码可见距离。降 79 码、大物体可见、删第二艘、靠近自动投弹。实机未测。\n')
lines = []
for base_, _, fs in os.walk(PKG):
    for f in fs:
        full = J(base_, f)
        lines.append('%s  %s' % (sha(rd(full)), os.path.relpath(full, PKG).replace('\\', '/')))
put(J(PKG, 'SHA256SUMS.txt'), '\n'.join(sorted(lines, key=lambda s: s[66:])) + '\n')
log = J(WS, u'协作说明_并行开发.md')
d = rd(log)
assert d.strip() and b'GIL8C' not in d
row = (u'| 2026-11-30 | Claude | GIL8C V1：最后决战炮艇降低、可见距离、靠近投弹 | 候选(实机未测) | 仅 world SQL(9210082 与 GIL8A 42141 刷新点、42141 addon) + 新增 lua_scripts/RebornGilneasGunship.lua '
       u'| 前提 GIL8A V1；离线装两次与撤销、类型检查、脚本通过 | 000Ascendupdate/000Ascendupdate20261130/%s | 与 Codex 无交叉 |' % NAME)
assert row.count(u' | ') == 7
nl = b'\r\n' if d.count(b'\r\n') > d.count(b'\n') // 2 else b'\n'
open(log, 'wb').write(d + (b'' if d.endswith(b'\n') else nl) + row.encode('utf-8') + nl)
print(PKG)
