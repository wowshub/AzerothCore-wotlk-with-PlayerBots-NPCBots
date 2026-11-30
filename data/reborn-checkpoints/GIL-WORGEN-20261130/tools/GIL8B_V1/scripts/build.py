# -*- coding: utf-8 -*-
"""GIL8B V1: the assault on Gilneas City - SQL, the march script filled with the route, offline tests, package."""
import io, os, sys, re, math, glob, pickle, sqlite3, shutil, hashlib, subprocess

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
W = r'D:\_zsdc\gil\b8b'
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
SRV = J(WS, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend')
CODE = J(WS, 'beascendcode', 'AzerothCore-wotlk-with-PlayerBots-NPCBots', 'data', 'sql', 'base', 'db_world')
NAME = u'claudefix_20261130_阶段GIL8B_V1_吉尔尼斯城之战_利亚姆开门带队进攻_Claude'
PKG = J(WS, '000Ascendupdate', '000Ascendupdate20261130', NAME)
assert not os.path.exists(PKG), 'package exists'
R = pickle.load(open(J(W, 'route.pkl'), 'rb'))
route, boss = R['route'], R['boss']
ENEMY, SOLDIER = 9196511, 9196512
GATE = 195578
for t in ('creature_template', 'creature_template_model'):
    s = open(J(CODE, t + '.sql'), encoding='utf-8', errors='replace').read()
    assert not re.search(r'^\((%d|%d),' % (ENEMY, SOLDIER), s, re.M)
for p in glob.glob(J(WS, '000Ascendupdate', '*', '*', '*', '*.sql')):
    assert not re.search(r'\b(%d|%d)\b' % (ENEMY, SOLDIER), open(p, encoding='utf-8', errors='replace').read()), p
rd = lambda p: open(p, 'rb').read()
sha = lambda b: hashlib.sha256(b).hexdigest()


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='\n').write(text)


old_log = u'找城门边的克雷南·阿朗纳斯进入战场(或自己走过去)。在军事区击败腐血怪，然后赶到大教堂广场。'
a = open(r'D:\_zsdc\gil\b8\sql\02_world_gil8a_v1.sql', encoding='utf-8').read()
assert old_log in a
new_log = u'和城门前的利亚姆王子对话，打开城门，跟着大军一路进攻：在军事区击败腐血怪，打到大教堂广场。(掉队了也可以找克雷南直接进战场)'
cols = '`entry`, `name`, `subname`, `minlevel`, `maxlevel`, `exp`, `faction`, `npcflag`, `speed_walk`, `speed_run`, `detection_range`, `rank`, `DamageModifier`, `BaseAttackTime`, `RangeAttackTime`, `unit_class`, `unit_flags`, `unit_flags2`, `type`, `lootid`, `mingold`, `maxgold`, `AIName`, `MovementType`, `HealthModifier`, `ManaModifier`, `ArmorModifier`, `ExperienceModifier`, `RegenHealth`, `flags_extra`'
own = '%d, %d' % (ENEMY, SOLDIER)
install = u'''-- GIL8B V1 (Claude) - 吉尔尼斯城之战：利亚姆开城门带队进攻。前提：GIL8A V1 已装。停 worldserver，在 acore_world 执行，再启动。可重复执行。
SET NAMES utf8mb4;
DELETE FROM `creature_template` WHERE `entry` IN (%(own)s);
INSERT INTO `creature_template` (%(cols)s) VALUES
(%(enemy)d, 'Forsaken Defender 被遗忘者守军', '', 14, 14, 0, 14, 0, 1, 1.14286, 16, 0, 0.35, 2000, 2000, 1, 0, 2048, 6, 0, 5, 15, '', 0, 0.6, 1, 1, 0.5, 1, 100663296),
(%(soldier)d, 'Gilneas Militia 吉尔尼斯民兵', '', 15, 15, 0, 11, 0, 1, 1.14286, 20, 0, 0.7, 2000, 2000, 1, 0, 2048, 7, 0, 0, 0, '', 0, 8, 1, 1, 0, 1, 0);
DELETE FROM `creature_template_locale` WHERE `entry` IN (%(own)s) AND `locale` = 'zhCN';
INSERT INTO `creature_template_locale` (`entry`, `locale`, `Name`, `Title`) VALUES
(%(enemy)d, 'zhCN', '被遗忘者守军', ''),
(%(soldier)d, 'zhCN', '吉尔尼斯民兵', '');
DELETE FROM `creature_template_model` WHERE `CreatureID` IN (%(own)s);
INSERT INTO `creature_template_model` (`CreatureID`, `Idx`, `CreatureDisplayID`, `DisplayScale`, `Probability`) VALUES
(%(enemy)d, 0, 22532, 1, 1),
(%(enemy)d, 1, 22533, 1, 1),
(%(enemy)d, 2, 22534, 1, 1),
(%(soldier)d, 0, 712003, 1, 1),
(%(soldier)d, 1, 712004, 1, 1),
(%(soldier)d, 2, 712029, 1, 1);
DELETE FROM `creature_equip_template` WHERE `CreatureID` IN (%(own)s);
INSERT INTO `creature_equip_template` (`CreatureID`, `ID`, `ItemID1`, `ItemID2`, `ItemID3`) VALUES
(%(enemy)d, 1, 1895, 0, 0),
(%(soldier)d, 1, 5305, 1984, 2552);
UPDATE `creature_template` SET `minlevel` = 20, `maxlevel` = 20, `faction` = 11, `npcflag` = 1, `unit_flags` = 0, `DamageModifier` = 1.5, `HealthModifier` = 60 WHERE `entry` = 38218;
UPDATE `creature_template` SET `unit_flags` = 0 WHERE `entry` IN (38331, 38420);
UPDATE `gameobject_template` SET `type` = 0, `Data0` = 0, `Data1` = 0, `Data2` = 0, `Data3` = 0 WHERE `entry` = %(gate)d;
DELETE FROM `gameobject_template_addon` WHERE `entry` = %(gate)d;
INSERT INTO `gameobject_template_addon` (`entry`, `faction`, `flags`) VALUES (%(gate)d, 0, 16);
UPDATE `quest_template` SET `LogDescription` = '%(new)s' WHERE `ID` = 24904;
UPDATE `quest_template_locale` SET `Objectives` = '%(new)s' WHERE `ID` = 24904 AND `locale` = 'zhCN';
SELECT (SELECT COUNT(*) FROM `creature_template` WHERE `entry` IN (%(own)s)) AS new_creatures_must_be_2,
       (SELECT COUNT(*) FROM `creature_template_model` WHERE `CreatureID` IN (%(own)s)) AS models_must_be_6,
       (SELECT COUNT(*) FROM `creature_template` WHERE `entry` = 38218 AND `npcflag` = 1 AND `unit_flags` = 0) AS liam_must_be_1,
       (SELECT COUNT(*) FROM `gameobject_template` WHERE `entry` = %(gate)d AND `type` = 0) AS gate_must_be_1,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` = 24904 AND `LogDescription` = '%(new)s') AS quest_must_be_1;
''' % dict(own=own, cols=cols, enemy=ENEMY, soldier=SOLDIER, gate=GATE, new=new_log)
check = u'''-- GIL8B V1 安装前检查(只读，acore_world)。最后一行应为 0、1、1、1。
SET NAMES utf8mb4;
SELECT (SELECT COUNT(*) FROM `creature_template` WHERE `entry` IN (%(own)s) AND `name` NOT IN ('Forsaken Defender 被遗忘者守军', 'Gilneas Militia 吉尔尼斯民兵')) AS foreign_creatures_must_be_0,
       (SELECT COUNT(*) FROM `creature_template` WHERE `entry` = 38218) AS liam_must_be_1,
       (SELECT COUNT(*) FROM `gameobject_template` WHERE `entry` = %(gate)d) AS gate_must_be_1,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` = 24904) AS quest_must_be_1;
''' % dict(own=own, gate=GATE)
undo = u'''-- 撤销 GIL8B (停服执行，acore_world)
SET NAMES utf8mb4;
DELETE FROM `creature_template` WHERE `entry` IN (%(own)s);
DELETE FROM `creature_template_locale` WHERE `entry` IN (%(own)s) AND `locale` = 'zhCN';
DELETE FROM `creature_template_model` WHERE `CreatureID` IN (%(own)s);
DELETE FROM `creature_equip_template` WHERE `CreatureID` IN (%(own)s);
UPDATE `creature_template` SET `minlevel` = 15, `maxlevel` = 15, `faction` = 11, `npcflag` = 0, `unit_flags` = 770, `DamageModifier` = 1, `HealthModifier` = 1 WHERE `entry` = 38218;
UPDATE `creature_template` SET `unit_flags` = 512 WHERE `entry` IN (38331, 38420);
UPDATE `gameobject_template` SET `type` = 5 WHERE `entry` = %(gate)d;
DELETE FROM `gameobject_template_addon` WHERE `entry` = %(gate)d;
UPDATE `quest_template` SET `LogDescription` = '%(old)s' WHERE `ID` = 24904;
UPDATE `quest_template_locale` SET `Objectives` = '%(old)s' WHERE `ID` = 24904 AND `locale` = 'zhCN';
''' % dict(own=own, gate=GATE, old=old_log)
os.makedirs(J(W, 'sql'), exist_ok=True)
for n, t in (('01_check_gil8b.sql', check), ('02_world_gil8b_v1.sql', install), ('undo_gil8b.sql', undo)):
    put(J(W, 'sql', n), t)
t = subprocess.run([sys.executable, r'D:\_zsdc\gil\b1\typecheck.py', J(W, 'sql', '02_world_gil8b_v1.sql')], capture_output=True, text=True, encoding='utf-8', errors='replace')
assert 'problems 0 distinct 0' in t.stdout, t.stdout[-1500:] + t.stderr[-500:]
# sqlite: seeded with the rows GIL8A / GIL2A leave, install twice, undo restores them
db = sqlite3.connect(':memory:')
base = lambda tb: re.findall(r'^\s+`(\w+)`\s', (lambda s: s[s.index('CREATE TABLE'):s.index(') ENGINE')])(open(J(CODE, tb + '.sql'), encoding='utf-8', errors='replace').read()), re.M)
TABLES = ('creature_template', 'creature_template_locale', 'creature_template_model', 'creature_equip_template', 'gameobject_template', 'gameobject_template_addon', 'quest_template', 'quest_template_locale')
for tb in TABLES:
    db.execute('create table `%s` (%s)' % (tb, ', '.join('`%s` default 0' % c for c in base(tb))))
for e, flags in ((38218, 770), (38331, 512), (38420, 512)):
    db.execute('insert into creature_template (entry, minlevel, maxlevel, faction, npcflag, unit_flags, DamageModifier, HealthModifier) values (?, 15, 15, ?, 0, ?, 1, 1)', (e, 11 if e == 38218 else 14, flags))
db.execute('insert into gameobject_template (entry, type) values (?, 5)', (GATE,))
db.execute('insert into quest_template (ID, LogDescription) values (24904, ?)', (old_log,))
db.execute("insert into quest_template_locale (ID, locale, Objectives) values (24904, 'zhCN', ?)", (old_log,))


def run(text):
    out = []
    body = '\n'.join(l for l in text.split('\n') if not l.startswith('--'))
    for st in [x.strip() for x in body.split(';\n') if x.strip()]:
        st = st.rstrip(';')
        if st.startswith('SET '):
            continue
        rows = db.execute(st).fetchall()
        if st.startswith('SELECT'):
            out.append(rows[0])
    return out


snap = lambda: {tb: sorted(map(repr, db.execute('select * from `%s`' % tb).fetchall())) for tb in TABLES}
before = snap()
assert run(check) == [(0, 1, 1, 1)]
one = run(install)
once = snap()
two = run(install)
assert one == two == [(2, 6, 1, 1, 1)] and snap() == once, (one, two)
run(undo)
assert snap() == before, {k: (before[k], snap()[k]) for k in before if before[k] != snap()[k]}
print('sql: typecheck 0 problems, double run', one, 'undo restores')
# the script with the route
lua = open(J(W, 'RebornGilneasAssault.lua'), encoding='utf-8').read()
facing = 1.8
fill = {'--ROUTE--': ',\n'.join('    { %.2f, %.2f, %.2f }' % (p[0], p[1], p[2] + 0.2) for p in route), '--BOSS--': str(boss + 1), '--FACING--': '%.3f' % facing}
for k, v in fill.items():
    assert lua.count(k) == 1, k
    lua = lua.replace(k, v)
put(J(W, 'sql', 'RebornGilneasAssault.lua'), lua)
r = subprocess.run([sys.executable, J(W, 'test_lua.py')], capture_output=True, text=True, encoding='utf-8', errors='replace')
assert 'checks passed' in r.stdout, r.stdout[-800:] + r.stderr[-1500:]
n_lua = r.stdout.strip().split('\n')[-1].split()[0]
print(r.stdout.strip())
assert not os.path.exists(J(SRV, 'lua_scripts', 'RebornGilneasAssault.lua'))
# package
for n, d in (('01_check_gil8b.sql', u'01_服务端_SQL'), ('02_world_gil8b_v1.sql', u'01_服务端_SQL'), ('RebornGilneasAssault.lua', u'02_覆盖到服务端lua_scripts'), ('undo_gil8b.sql', u'03_撤销')):
    os.makedirs(J(PKG, d), exist_ok=True)
    shutil.copyfile(J(W, 'sql', n), J(PKG, d, n))
os.makedirs(J(PKG, 'scripts'))
for f in ('route.py', 'build.py', 'test_lua.py'):
    shutil.copyfile(J(W, f), J(PKG, 'scripts', f))
length = sum(math.dist(route[i], route[i - 1]) for i in range(1, len(route)))
put(J(PKG, u'README_覆盖与测试说明.md'), u'''# GIL8B V1：吉尔尼斯城之战——利亚姆开城门，带队一路打进城

状态：离线检查通过，**实机未测**。**只改服务端**：world SQL、新增 1 个 Lua。客户端不用换补丁。

前提：GIL8A V1 已装。

## 效果
1. 接了《吉尔尼斯城之战》后，和城门前的**利亚姆王子**对话，选"王子殿下，打开城门，进攻！"。
2. 桥那头的城门打开，王子喊话，身边出现 10 名吉尔尼斯民兵。
3. 王子带队穿过城门 → 商人广场 → 军事区 → 大教堂广场，全程约 %(len)d 码。途中 9 处有被遗忘者守军，军事区有憎恶和腐血怪。
4. 打仗时队伍停下来打；你落后超过 45 码，王子会等你并喊"跟上"。
5. 到广场后触发原来的剧情对话，任务完成。约 2 分半钟后队伍撤走、城门关上，王子在城门口重新出现。

腐血怪即使是民兵打死的，附近有任务的玩家也算击杀。

## 安装
1. 关闭 worldserver。
2. 对 acore_world 执行 `01/01_check_gil8b.sql`，应为 0、1、1、1。
3. 执行 `01/02_world_gil8b_v1.sql`，最后一行读回应为 2、6、1、1、1。
4. 把 `02` 里的 `RebornGilneasAssault.lua` 放进服务端 `lua_scripts`。
5. 删客户端 `Cache`(城门类型改了，不删可能打不开)，启动服务端和客户端。
6. 测试时**不要开 GM 模式**。

已经接了任务的角色不用重接。

## 测试重点
| 步骤 | 应看到 |
|---|---|
| 点利亚姆王子 | 有进攻选项；选了之后城门有开门动作，人能走过去 |
| 跟着走 | 队伍沿街前进，遇敌停下打，打完继续；不穿墙、不卡住 |
| 故意落后 | 王子停下等并喊话 |
| 军事区 | 腐血怪被打倒，目标"击败腐血怪"完成 |
| 广场 | 希尔瓦娜斯剧情播放，任务可交 |
| 结束后 | 城门关上，王子回到城门口(约 2 分钟后) |

重点告诉我：**门开了能不能过去**、队伍**卡在哪里**(发 `.gps`)、敌人强度合不合适。

## 撤销
停服执行 `03/undo_gil8b.sql`，删除 `lua_scripts/RebornGilneasAssault.lua`。

## 离线检查
SQL 类型检查 0 问题，执行两次再撤销复原；脚本用模拟对象跑完整条路线，%(n)s 项通过。路线按服务端寻路网格计算(%(pts)d 个路点)。开门动画、行军和战斗没有在游戏里跑过。
''' % dict(len=int(round(length, -1)), n=n_lua, pts=len(route)))
put(J(PKG, 'memory.md'), u'# GIL8B V1\n- 2026-11-30 用户反馈城战任务城门不开、王子不带队。GIL8B：城门 195578 改为门类型(不可点)，利亚姆 38218 对话发动进攻，民兵 9196512、守军 9196511，路线 %d 点。实机未测。\n' % len(route))
lines = []
for base_, _, fs in os.walk(PKG):
    for f in fs:
        full = J(base_, f)
        lines.append('%s  %s' % (sha(rd(full)), os.path.relpath(full, PKG).replace('\\', '/')))
put(J(PKG, 'SHA256SUMS.txt'), '\n'.join(sorted(lines, key=lambda s: s[66:])) + '\n')
log = J(WS, u'协作说明_并行开发.md')
d = rd(log)
assert d.strip() and b'GIL8B' not in d
row = (u'| 2026-11-30 | Claude | GIL8B V1：吉尔尼斯城之战利亚姆开门带队进攻 | 候选(实机未测) | 仅 world SQL(38218/38331/38420 模板、城门 195578 改门类型、24904 文本、新增 9196511/9196512) + 新增 lua_scripts/RebornGilneasAssault.lua '
       u'| 前提 GIL8A V1；离线装两次与撤销、类型检查、Lua %s 项通过 | 000Ascendupdate/000Ascendupdate20261130/%s | 与 Codex 当日项目无交叉 |' % (n_lua, NAME))
assert row.count(u' | ') == 7
nl = b'\r\n' if d.count(b'\r\n') > d.count(b'\n') // 2 else b'\n'
open(log, 'wb').write(d + (b'' if d.endswith(b'\n') else nl) + row.encode('utf-8') + nl)
print(PKG)
