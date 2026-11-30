# -*- coding: utf-8 -*-
"""GIL8D V1: put the Endgame grunts on the decks of the ships at sea (the ones the player sees), remove the airborne
gunship. SQL, script, offline tests, package."""
import io, os, sys, re, math, pickle, sqlite3, shutil, hashlib, subprocess
from lupa.lua52 import LuaRuntime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
W = r'D:\_zsdc\gil\b8d'
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
SRV = J(WS, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend')
CODE = J(WS, 'beascendcode', 'AzerothCore-wotlk-with-PlayerBots-NPCBots', 'data', 'sql', 'base', 'db_world')
NAME = u'claudefix_20261130_阶段GIL8D_V1_最后决战兽人站到海上敌船甲板_Claude'
PKG = J(WS, '000Ascendupdate', '000Ascendupdate20261130', NAME)
assert not os.path.exists(PKG)
rd = lambda p: open(p, 'rb').read()
sha = lambda b: hashlib.sha256(b).hexdigest()
decks = pickle.load(open(r'D:\_zsdc\gil\b8c\decks.pkl', 'rb'))


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='\n').write(text)


a = open(r'D:\_zsdc\gil\b8\sql\02_world_gil8a_v1.sql', encoding='utf-8').read()
old_grunts = re.findall(r"\(@g \+ \d+, 42141, 12654, 1, 1, (\d+), (-?[\d.]+), (-?[\d.]+), (-?[\d.]+), (-?[\d.]+), (\d+), (\d+), (\d+), 'GIL8A 42141'\)", a)
assert len(old_grunts) == 12
old_ship = re.search(r"\(@o \+ \d+, 9210082, 12654, 1, 1, -1369\.110, ([^']*)'GIL8A 9210082'\)", a).group(1)
old_poi = re.findall(r"\(26706, 1, (\d+), (-?\d+), (-?\d+)\)", a)
assert old_poi
old_log = re.search(r"\(26706, 2, 15, 1, 4714, [^\n]*?'Endgame 最后决战', '([^']*)'", a).group(1)
new_log = u'在龙骨港右键点击角鹰兽骑上去，向正西飞到海上的敌船，轰击甲板上的兽人(飞近了会自动投炸药)，消灭5名。完成后自动送回龙骨港。'
n = 0
grunt_rows, pts = [], []
for k in sorted(decks):
    for x, y, z in decks[k][:5]:
        n += 1
        o = math.atan2(2150 - y, -1300 - x) % (2 * math.pi)
        grunt_rows.append("(@g + %d, 42141, 12654, 1, 1, 1, %.3f, %.3f, %.3f, %.4f, 15, 0, 0, 'GIL8D 42141')" % (n, x, y, z + 0.25, o))
    pts.append((round(decks[k][0][0]), round(decks[k][0][1])))
assert len(grunt_rows) == 20
cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
pts.sort(key=lambda p: math.atan2(p[1] - cy, p[0] - cx))
GCOLS = '`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`'
install = u'''-- GIL8D V1 (Claude) - 《最后决战》：兽人站到海上敌船的甲板上(4 艘，每艘 5 名)，撤掉空中看不见的炮艇。
-- 前提：GIL8A V1 已装(装没装过 GIL8C 都可以)。停 worldserver，在 acore_world 执行，再启动。可重复执行。
SET NAMES utf8mb4;
SET @spawn_limit := 16777215;
DELETE FROM `creature` WHERE `map` = 12654 AND `Comment` IN ('GIL8A 42141', 'GIL8D 42141');
DELETE FROM `gameobject` WHERE `map` = 12654 AND `id` = 9210082;
SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;
INSERT INTO `creature` (%s) VALUES
%s;
DELETE FROM `creature_template_movement` WHERE `CreatureId` = 42141;
INSERT INTO `creature_template_movement` (`CreatureId`, `Ground`, `Swim`, `Flight`, `Rooted`, `Chase`, `Random`) VALUES (42141, 0, 1, 1, 1, 0, 0);
UPDATE `creature_template` SET `HealthModifier` = 0.1 WHERE `entry` = 42141;
UPDATE `creature_template_addon` SET `visibilityDistanceType` = 4 WHERE `entry` = 42141;
UPDATE `quest_template` SET `LogDescription` = '%s' WHERE `ID` = 26706;
UPDATE `quest_template_locale` SET `Objectives` = '%s' WHERE `ID` = 26706 AND `locale` = 'zhCN';
DELETE FROM `quest_poi_points` WHERE `QuestID` = 26706 AND `Idx1` = 1;
INSERT INTO `quest_poi_points` (`QuestID`, `Idx1`, `Idx2`, `X`, `Y`) VALUES
%s;
SELECT (SELECT COUNT(*) FROM `creature` WHERE `map` = 12654 AND `Comment` = 'GIL8D 42141') AS grunts_must_be_20,
       (SELECT COUNT(*) FROM `gameobject` WHERE `map` = 12654 AND `id` = 9210082) AS ships_must_be_0,
       (SELECT COUNT(*) FROM `creature_template_movement` WHERE `CreatureId` = 42141 AND `Rooted` = 1) AS rooted_must_be_1,
       (SELECT COUNT(*) FROM `quest_poi_points` WHERE `QuestID` = 26706 AND `Idx1` = 1) AS marks_must_be_4;
''' % (GCOLS, ',\n'.join(grunt_rows), new_log, new_log, ',\n'.join('(26706, 1, %d, %d, %d)' % (i, x, y) for i, (x, y) in enumerate(pts)))
check = u'''-- GIL8D V1 安装前检查(只读，acore_world)。应为 1、1。
SELECT (SELECT COUNT(*) FROM `creature_template` WHERE `entry` = 42141) AS grunt_template_must_be_1,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` = 26706) AS quest_must_be_1;
'''
# undo: back to what GIL8C leaves
back_g = ["(@g + %d, 42141, 12654, 1, 1, %s, %s, %s, %.3f, %s, %s, %s, %s, 'GIL8A 42141')" % (i + 1, g[0], g[1], g[2], float(g[3]) - 79, g[4], g[5], g[6], g[7]) for i, g in enumerate(old_grunts)]
undo = u'''-- 撤销 GIL8D (停服执行，acore_world)，回到 GIL8C 装完的状态
SET NAMES utf8mb4;
SET @spawn_limit := 16777215;
DELETE FROM `creature` WHERE `map` = 12654 AND `Comment` IN ('GIL8A 42141', 'GIL8D 42141');
SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;
INSERT INTO `creature` (%s) VALUES
%s;
DELETE FROM `gameobject` WHERE `map` = 12654 AND `id` = 9210082;
SELECT COALESCE(MAX(`guid`), 0) INTO @o FROM `gameobject` WHERE `guid` < @spawn_limit;
INSERT INTO `gameobject` (`guid`, `id`, `map`, `spawnMask`, `phaseMask`, `position_x`, `position_y`, `position_z`, `orientation`, `rotation0`, `rotation1`, `rotation2`, `rotation3`, `spawntimesecs`, `animprogress`, `state`, `Comment`) VALUES
(@o + 1, 9210082, 12654, 1, 1, -1369.110, %s'GIL8A 9210082');
UPDATE `gameobject` SET `position_z` = 80.083 WHERE `map` = 12654 AND `id` = 9210082;
DELETE FROM `creature_template_movement` WHERE `CreatureId` = 42141;
INSERT INTO `creature_template_movement` (`CreatureId`, `Ground`, `Swim`, `Flight`, `Rooted`, `Chase`, `Random`) VALUES (42141, 0, 1, 1, 1, 0, 0);
UPDATE `creature_template` SET `HealthModifier` = 0.7 WHERE `entry` = 42141;
UPDATE `quest_template` SET `LogDescription` = '%s' WHERE `ID` = 26706;
UPDATE `quest_template_locale` SET `Objectives` = '%s' WHERE `ID` = 26706 AND `locale` = 'zhCN';
DELETE FROM `quest_poi_points` WHERE `QuestID` = 26706 AND `Idx1` = 1;
INSERT INTO `quest_poi_points` (`QuestID`, `Idx1`, `Idx2`, `X`, `Y`) VALUES
%s;
''' % (GCOLS, ',\n'.join(back_g), old_ship, old_log, old_log, ',\n'.join('(26706, 1, %s, %s, %s)' % p for p in old_poi))
for fn, t in (('01_check_gil8d.sql', check), ('02_world_gil8d_v1.sql', install), ('undo_gil8d.sql', undo)):
    put(J(W, 'sql', fn), t)
t = subprocess.run([sys.executable, r'D:\_zsdc\gil\b1\typecheck.py', J(W, 'sql', '02_world_gil8d_v1.sql')], capture_output=True, text=True, encoding='utf-8', errors='replace')
assert 'problems 0 distinct 0' in t.stdout, t.stdout[-900:] + t.stderr[-400:]
# sqlite: GIL8A then GIL8C, then this
db = sqlite3.connect(':memory:')
TABLES = ('creature', 'gameobject', 'creature_template', 'creature_template_movement', 'creature_template_addon', 'quest_template', 'quest_template_locale', 'quest_poi_points', 'gameobject_template')
cols = lambda tb: re.findall(r'^\s+`(\w+)`\s', (lambda s: s[s.index('CREATE TABLE'):s.index(') ENGINE')])(open(J(CODE, tb + '.sql'), encoding='utf-8', errors='replace').read()), re.M)
for tb in TABLES:
    db.execute('create table `%s` (%s)' % (tb, ', '.join('`%s` default 0' % c for c in cols(tb))))


def statements(text):
    body = '\n'.join(l for l in text.split('\n') if not l.startswith('--'))
    return [x.strip().rstrip(';') for x in body.split(';\n') if x.strip()]


def run(text, only=None):
    out, var = [], {}
    for st in statements(text):
        if st.startswith('SET '):
            continue
        if only and not re.match(r'(INSERT INTO|DELETE FROM|UPDATE) `(%s)`' % '|'.join(only), st) and not st.startswith('SELECT'):
            continue
        st = re.sub(r"'((?:[^'\\]|\\.|'')*)'", lambda q: "'" + q.group(1).replace("\\'", "''").replace('\\\\', '\\') + "'", st)
        into = re.search(r' INTO @(\w+)', st)
        if into:
            st = st.replace(into.group(0), '').replace('@spawn_limit', '16777215')
            var[into.group(1)] = db.execute(st).fetchone()[0]
            continue
        for k, v in var.items():
            st = re.sub(r'@%s\b' % k, str(v), st)
        st = re.sub(r'@[go]\b', '0', st) if only else st
        if only and st.startswith('SELECT'):
            continue
        rows = db.execute(st).fetchall()
        if st.startswith('SELECT'):
            out.append(rows[0])
    return out


run(a, only=TABLES)
run(open(r'D:\_zsdc\gil\b8c\sql\02_world_gil8c_v1.sql', encoding='utf-8').read())


def snap():
    out = {}
    for tb in TABLES:
        c = cols(tb)
        rows = [list(r) for r in db.execute('select * from `%s`' % tb)]
        for r in rows:
            if tb in ('creature', 'gameobject'):
                r[c.index('guid')] = 0
            r[:] = [round(v, 1) if isinstance(v, float) else v for v in r]
        out[tb] = sorted(map(repr, rows))
    return out


before = snap()
assert run(check) == [(1, 1)], run(check)
one = run(install)
once = snap()
two = run(install)
assert one[-1] == two[-1] == (20, 0, 1, 4) and snap() == once, (one, two)
assert db.execute("select count(distinct guid) from creature where Comment = 'GIL8D 42141'").fetchone()[0] == 20
others = lambda s: [r for r in s['creature'] if '42141' not in r]
assert others(once) == others(before)
run(undo)
after = snap()
assert after == before, {k: (len(before[k]), len(after[k]), [x for x in after[k] if x not in before[k]][:2]) for k in before if before[k] != after[k]}
print('sql ok: typecheck 0, double run', one[-1], 'undo returns to the GIL8C state')
# script
lua = open(r'D:\_zsdc\gil\b8c\RebornGilneasGunship.lua', encoding='utf-8').read()
old_msg = u'部落炮艇在正西方向的海面上空(打开地图看黄色标记)。离海面约100码高，飞到它旁边就会投下炸药。'
assert old_msg in lua and 'local REACH = 35' in lua
lua = lua.replace(old_msg, u'敌船在正西方向的海面上(打开地图看黄色标记)。飞到甲板上方就会投下炸药，用技能轰击也可以。').replace('local REACH = 35', 'local REACH = 40')
lua = lua.replace('-- GIL8C (Claude)', '-- GIL8C / GIL8D (Claude)')
put(J(W, 'RebornGilneasGunship.lua'), lua)
L = LuaRuntime(unpack_returned_tuples=True)
L.execute('''T, WORLD = {}, {}
function CreateLuaEvent(f) T[#T+1] = f end function GetPlayersInWorld() return WORLD end''')
L.execute(lua)
L.execute('''
p = {c = 0, near = true}
function p:GetMapId() return 12654 end function p:GetQuestStatus() return 3 end function p:GetGUIDLow() return 1 end function p:IsOnVehicle() return true end
function p:GetNearestCreature(r, e) if e == 9196503 then return {} end assert(r == 40) return {DespawnOrUnsummon = function() end} end
function p:SendAreaTriggerMessage() end function p:SendBroadcastMessage() end function p:KilledMonsterCredit() self.c = self.c + 1 end
WORLD = {p}
for i = 1, 11 do for _, f in ipairs(T) do f() end end
''')
assert L.globals().p.c >= 5
print('script check passed, credits in 11 s:', L.globals().p.c)
for fn, d in (('01_check_gil8d.sql', u'01_服务端_SQL'), ('02_world_gil8d_v1.sql', u'01_服务端_SQL'), ('undo_gil8d.sql', u'03_撤销')):
    os.makedirs(J(PKG, d), exist_ok=True)
    shutil.copyfile(J(W, 'sql', fn), J(PKG, d, fn))
os.makedirs(J(PKG, u'02_覆盖到服务端lua_scripts'))
shutil.copyfile(J(W, 'RebornGilneasGunship.lua'), J(PKG, u'02_覆盖到服务端lua_scripts', 'RebornGilneasGunship.lua'))
os.makedirs(J(PKG, u'03_撤销', u'覆盖到服务端lua_scripts'))
shutil.copyfile(r'D:\_zsdc\gil\b8c\RebornGilneasGunship.lua', J(PKG, u'03_撤销', u'覆盖到服务端lua_scripts', 'RebornGilneasGunship.lua'))
os.makedirs(J(PKG, 'scripts'))
shutil.copyfile(J(W, 'build.py'), J(PKG, 'scripts', 'build.py'))
shutil.copyfile(r'D:\_zsdc\gil\b8c\decks.py', J(PKG, 'scripts', 'decks.py'))
spot = decks[0][0]
put(J(PKG, u'README_覆盖与测试说明.md'), u'''# GIL8D V1：《最后决战》兽人站到海上敌船甲板

状态：离线检查通过，**实机未测**。只改服务端。前提：GIL8A V1 已装(GIL8C 装没装过都可以)。

## 改动
- 龙骨港正西海面上你看得见的 4 艘敌船，每艘甲板上放 5 名兽人(原地不动，血很少)。
- 撤掉空中那艘看不见的炮艇和原来悬空的兽人。
- 骑角鹰兽飞到兽人 40 码内自动投炸药，每 2 秒 1 个；用技能轰击也有效。
- 任务说明和地图标记改到这 4 艘船。打一艘船就够 5 个。

## 安装
1. 关闭 worldserver。
2. 对 acore_world 执行 `01/01_check_gil8d.sql`，应为 1、1。
3. 执行 `01/02_world_gil8d_v1.sql`，读回 20、0、1、4。
4. `02` 的 `RebornGilneasGunship.lua` **覆盖** `lua_scripts` 里的同名文件。
5. 删客户端 `Cache`，启动。已接任务不用重接。

## 测试
龙骨港骑角鹰兽向正西飞到敌船，甲板上应看到兽人；飞到上方自动计数，5 个后送回港口。
直接看甲板(GM)：`.go xyz %.0f %.0f %.0f 12654`

## 撤销
停服执行 `03/undo_gil8d.sql`，把 `03/覆盖到服务端lua_scripts` 里的旧脚本放回。
''' % (spot[0], spot[1], spot[2] + 12))
put(J(PKG, 'memory.md'), u'# GIL8D V1\n- 2026-11-30 用户建议直接在看得见的船上放兽人：4 艘装饰船(249066)甲板各 5 名(vmaps 求甲板高度)，撤空中炮艇。实机未测。\n')
lines = []
for base_, _, fs in os.walk(PKG):
    for f in fs:
        full = J(base_, f)
        lines.append('%s  %s' % (sha(rd(full)), os.path.relpath(full, PKG).replace('\\', '/')))
put(J(PKG, 'SHA256SUMS.txt'), '\n'.join(sorted(lines, key=lambda s: s[66:])) + '\n')
log = J(WS, u'协作说明_并行开发.md')
d = rd(log)
assert d.strip() and b'GIL8D' not in d
row = (u'| 2026-11-30 | Claude | GIL8D V1：最后决战兽人移到海上敌船甲板 | 候选(实机未测) | 仅 world SQL(42141 刷新点/模板、删 9210082 刷新点、26706 文本与标记) + 覆盖 lua_scripts/RebornGilneasGunship.lua '
       u'| 前提 GIL8A V1；离线装两次与撤销、类型检查、脚本通过 | 000Ascendupdate/000Ascendupdate20261130/%s | 与 Codex 无交叉 |' % NAME)
assert row.count(u' | ') == 7
nl = b'\r\n' if d.count(b'\r\n') > d.count(b'\n') // 2 else b'\n'
open(log, 'wb').write(d + (b'' if d.endswith(b'\n') else nl) + row.encode('utf-8') + nl)
print(PKG)
print('first deck spot', [round(v) for v in spot])
