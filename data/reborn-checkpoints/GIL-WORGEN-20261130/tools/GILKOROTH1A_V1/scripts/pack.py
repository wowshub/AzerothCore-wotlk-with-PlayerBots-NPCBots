# -*- coding: utf-8 -*-
"""Package KOROTH1A V1 (spawn Koroth the Hillbreaker at his lair with the retail model, tuned for one player) and
ZEPH1A V2 (same as V1, its aliases file rebased on KOROTH1A so the two install in either order)."""
import io, os, sys, re, glob, shutil, struct, hashlib, sqlite3, subprocess

exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])
J = os.path.join
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
W = r'D:\_zsdc\gil\koroth'
CLIENT = u'C:\\000ref\\WarcraftXL试装_client'
SRV = J(WS, r'beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend')
DAY = J(WS, '000Ascendupdate', '000Ascendupdate20261129')
PKG = J(DAY, u'claudefix_20261129_阶段GILKOROTH1A_V1_吉尔尼斯补刷崩山者克洛斯_单人可打_Claude')
Z1 = J(DAY, u'claudefix_20261129_阶段ZEPH1A_V1_无限服泽风岛_地图和服务端地面数据_Claude')
Z2 = J(DAY, u'claudefix_20261129_阶段ZEPH1A_V2_无限服泽风岛_地图和服务端地面数据_Claude')
BUILD = 'c9fa1a64b0170829cc5c5c98c71025c3'
REL = J('Data', 'Retail', 'CdnCache', 'wow-' + BUILD, '2', 'strict')
ENTRY, DISPLAY, MODEL = 36294, 712045, 3220
assert not os.path.exists(PKG) and not os.path.exists(Z2)


def sha(d):
    return hashlib.sha256(d).hexdigest()


def rd(p):
    return open(p, 'rb').read()


def write(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'wb').write(d)


def put(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8', newline='\n').write(t)


def sums(root):
    lines = []
    for base, _, fs in os.walk(root):
        for f in fs:
            rel = os.path.relpath(J(base, f), root).replace('\\', '/')
            if rel != 'SHA256SUMS.txt':
                lines.append('%s  %s' % (sha(rd(J(base, f))), rel))
    put(J(root, 'SHA256SUMS.txt'), '\n'.join(sorted(lines, key=lambda s: s[66:])) + '\n')
    return len(lines)


class Dbc:
    def __init__(self, d):
        _, n, nf, rs, ss = struct.unpack_from('<4sIIII', d)
        assert rs == nf * 4 and len(d) == 20 + n * rs + ss
        self.raw, self.n, self.nf, self.rs = d, n, nf, rs
        self.recs = [list(struct.unpack_from('<%dI' % nf, d, 20 + i * rs)) for i in range(n)]
        self.strs = bytearray(d[20 + n * rs:])

    def get(self, k):
        return next((r for r in self.recs if r[0] == k), None)

    def add(self, s):
        o = len(self.strs)
        self.strs += s.encode() + b'\0'
        return o

    def blob(self):
        out = struct.pack('<4sIIII', b'WDBC', len(self.recs), self.nf, self.rs, len(self.strs)) + b''.join(struct.pack('<%dI' % self.nf, *r) for r in self.recs) + bytes(self.strs)
        assert out[20:20 + self.n * self.rs] == self.raw[20:20 + self.n * self.rs] and out[20 + len(self.recs) * self.rs:].startswith(self.raw[20 + self.n * self.rs:])
        return out


# ---- appearance rows
eff = lambda name: dict(carriers('DBFilesClient' + B + name))
cdi_all = eff('CreatureDisplayInfo.dbc')
assert 'Patch-YB.mpq' in cdi_all
cmd = Dbc(eff('CreatureModelData.dbc')['Patch-YB.mpq'])
snd = Dbc(eff('CreatureSoundData.dbc')['Patch-X.mpq'])
ogre_model_sound = cmd.get(32)[13]          # the stock ogre: model 32
assert snd.get(ogre_model_sound), 'stock ogre sound missing'
assert cmd.get(MODEL)
tables = {u'客户端 YB CreatureDisplayInfo.dbc': (cdi_all['Patch-YB.mpq'], J(u'01_导入Patch-YB.mpq', 'DBFilesClient', 'CreatureDisplayInfo.dbc'), u'导入Patch-YB.mpq/DBFilesClient/CreatureDisplayInfo.dbc')}
for sub, label in (('', u'服务端 Data/dbc/CreatureDisplayInfo.dbc'), ('zhCN', u'服务端 Data/dbc/zhCN/CreatureDisplayInfo.dbc')):
    rel = J('Data', 'dbc', sub, 'CreatureDisplayInfo.dbc')
    assert Dbc(rd(J(SRV, 'Data', 'dbc', sub, 'CreatureModelData.dbc'))).get(MODEL)
    tables[label] = (rd(J(SRV, rel)), J(u'03_覆盖到服务端根目录', rel), u'覆盖到服务端根目录/' + rel.replace(os.sep, '/'))
hashes = []
for label, (old, dst, undo) in tables.items():
    t = Dbc(old)
    assert not t.get(DISPLAY)
    r = list(t.get(1052))
    r[0], r[1], r[2], r[3] = DISPLAY, MODEL, ogre_model_sound, 0
    r[4] = struct.unpack('<I', struct.pack('<f', 2.0))[0]           # retail CreatureModelScale
    r[6], r[7], r[8], r[9] = t.add('Ettin_Yellow_01'), t.add('Ettin_Yellow_02'), 0, 0
    t.recs.append(r)
    new = t.blob()
    write(J(PKG, dst), new)
    write(J(PKG, u'05_撤销', undo), old)
    hashes.append((label, old, new))
al = rd(J(CLIENT, 'Data', 'Retail', 'aliases_maps.csv'))
lines = [b'329844;Creature\\Ettin\\Ettin.m2', b'329842;Creature\\Ettin\\Ettin_Yellow_01.blp', b'329843;Creature\\Ettin\\Ettin_Yellow_02.blp']
assert not any(x.split(b';')[0] + b';' in al for x in lines) and b'Creature\\Ettin' not in al
al2 = al + (b'' if al.endswith(b'\n') else b'\r\n') + b'\r\n'.join(lines) + b'\r\n'
write(J(PKG, u'02_覆盖到客户端根目录', 'Data', 'Retail', 'aliases_maps.csv'), al2)
write(J(PKG, u'05_撤销', u'覆盖到客户端根目录', 'Data', 'Retail', 'aliases_maps.csv'), al)
hashes.append((u'客户端 aliases_maps.csv', al, al2))
# slim cache of the model
cache = J(W, 'stage', 'CdnCache', 'wow-' + BUILD, '2', 'strict')
slim = sorted(f for f in os.listdir(cache) if f.startswith('id-'))
for f in slim:
    write(J(PKG, u'06_瘦身缓存_覆盖到客户端根目录', REL, f), rd(J(cache, f)))

# ---- SQL
sql = u'''-- GILKOROTH1A V1 (Claude)：吉尔尼斯"先打个招呼"巢穴里的崩山者克洛斯(36294)，原版外形，数值调成单人可打。
-- 停 worldserver，在 acore_world 执行，再启动。可重复执行。
SET NAMES utf8mb4;
SET @spawn_limit := 16777215;
-- 执行前应为 0(不为 0 表示这个编号已被别的内容占用，停下告诉我)
SELECT COUNT(*) AS foreign_entry_must_be_0 FROM `creature_template` WHERE `entry` = 36294 AND `name` NOT LIKE 'Koroth%';
DELETE FROM `creature_template` WHERE `entry` = 36294;
INSERT INTO `creature_template` (`entry`, `name`, `subname`, `minlevel`, `maxlevel`, `exp`, `faction`, `npcflag`, `speed_walk`, `speed_run`, `detection_range`, `rank`, `DamageModifier`, `BaseAttackTime`, `RangeAttackTime`, `unit_class`, `unit_flags`, `unit_flags2`, `type`, `lootid`, `mingold`, `maxgold`, `AIName`, `MovementType`, `HealthModifier`, `ManaModifier`, `ArmorModifier`, `ExperienceModifier`, `RegenHealth`, `flags_extra`, `KillCredit1`) VALUES
(36294, 'Koroth the Hillbreaker 崩山者克洛斯', '', 11, 11, 0, 14, 0, 1, 1.14286, 8, 0, 0.6, 2400, 2000, 1, 512, 2048, 7, 36294, 80, 160, 'SmartAI', 0, 3.5, 1, 1, 2, 1, 100663296, 0);
DELETE FROM `creature_template_locale` WHERE `entry` = 36294 AND `locale` = 'zhCN';
INSERT INTO `creature_template_locale` (`entry`, `locale`, `Name`, `Title`) VALUES (36294, 'zhCN', '崩山者克洛斯', '');
DELETE FROM `creature_template_model` WHERE `CreatureID` = 36294;
INSERT INTO `creature_template_model` (`CreatureID`, `Idx`, `CreatureDisplayID`, `DisplayScale`, `Probability`) VALUES (36294, 0, 712045, 1, 1);
DELETE FROM `creature_model_info` WHERE `DisplayID` = 712045;
INSERT INTO `creature_model_info` (`DisplayID`, `BoundingRadius`, `CombatReach`, `Gender`, `DisplayID_Other_Gender`) VALUES (712045, 2, 8, 0, 0);
DELETE FROM `creature_text` WHERE `CreatureID` = 36294;
INSERT INTO `creature_text` (`CreatureID`, `GroupID`, `ID`, `Text`, `Type`, `Language`, `Probability`, `Emote`, `Duration`, `Sound`, `BroadcastTextId`, `TextRange`, `comment`) VALUES
(36294, 0, 0, '谁敢碰克洛斯的旗帜！？ Who dares to touch Koroth''s banner!?', 14, 0, 100, 0, 0, 0, 0, 0, 'Koroth aggro'),
(36294, 1, 0, '你这个小毛贼！克洛斯要砸烂你的脸！ You puny thief! Koroth smash your face in!', 14, 0, 100, 0, 0, 0, 0, 0, 'Koroth half health');
DELETE FROM `creature_text_locale` WHERE `CreatureID` = 36294 AND `Locale` = 'zhCN';
INSERT INTO `creature_text_locale` (`CreatureID`, `GroupID`, `ID`, `Locale`, `Text`) VALUES
(36294, 0, 0, 'zhCN', '谁敢碰克洛斯的旗帜！？'),
(36294, 1, 0, 'zhCN', '你这个小毛贼！克洛斯要砸烂你的脸！');
DELETE FROM `smart_scripts` WHERE `entryorguid` = 36294 AND `source_type` = 0;
INSERT INTO `smart_scripts` (`entryorguid`, `source_type`, `id`, `link`, `event_type`, `event_phase_mask`, `event_chance`, `event_flags`, `event_param1`, `event_param2`, `event_param3`, `event_param4`, `event_param5`, `event_param6`, `action_type`, `action_param1`, `action_param2`, `action_param3`, `action_param4`, `action_param5`, `action_param6`, `target_type`, `target_param1`, `target_param2`, `target_param3`, `target_param4`, `target_x`, `target_y`, `target_z`, `target_o`, `comment`) VALUES
(36294, 0, 0, 0, 4, 0, 100, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 'Koroth - on aggro - yell'),
(36294, 0, 1, 0, 2, 0, 100, 1, 0, 50, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 'Koroth - half health - yell once');
DELETE FROM `creature_loot_template` WHERE `Entry` = 36294;
INSERT INTO `creature_loot_template` (`Entry`, `Item`, `Reference`, `Chance`, `QuestRequired`, `LootMode`, `GroupId`, `MinCount`, `MaxCount`, `Comment`) VALUES
(36294, 7073, 0, 60, 0, 1, 0, 1, 2, 'GILKOROTH1A'),
(36294, 7074, 0, 50, 0, 1, 0, 1, 2, 'GILKOROTH1A'),
(36294, 4541, 0, 40, 0, 1, 0, 1, 3, 'GILKOROTH1A'),
(36294, 1179, 0, 40, 0, 1, 0, 1, 3, 'GILKOROTH1A');
DELETE FROM `creature` WHERE `map` = 12654 AND `Comment` = 'GILKOROTH1A';
SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;
SELECT IF(@g + 10000 < @spawn_limit, 'guid base OK', 'ABORT: no guid room, do not continue') AS guid_check;
INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`) VALUES
(@g + 1, 36294, 12654, 1, 1, 0, -2253.900, 1964.610, 101.100, 3.1416, 120, 0, 0, 'GILKOROTH1A');
SELECT (SELECT COUNT(*) FROM `creature_template` WHERE `entry` = 36294) AS template_must_be_1,
       (SELECT COUNT(*) FROM `creature_text` WHERE `CreatureID` = 36294) AS texts_must_be_2,
       (SELECT COUNT(*) FROM `smart_scripts` WHERE `entryorguid` = 36294 AND `source_type` = 0) AS scripts_must_be_2,
       (SELECT COUNT(*) FROM `creature_loot_template` WHERE `Entry` = 36294) AS loot_must_be_4,
       (SELECT COUNT(*) FROM `creature` WHERE `map` = 12654 AND `Comment` = 'GILKOROTH1A') AS spawn_must_be_1;
'''
undo = u'''-- 撤销 GILKOROTH1A (acore_world，停服执行)
DELETE FROM `creature` WHERE `map` = 12654 AND `Comment` = 'GILKOROTH1A';
DELETE FROM `creature_loot_template` WHERE `Entry` = 36294;
DELETE FROM `smart_scripts` WHERE `entryorguid` = 36294 AND `source_type` = 0;
DELETE FROM `creature_text_locale` WHERE `CreatureID` = 36294 AND `Locale` = 'zhCN';
DELETE FROM `creature_text` WHERE `CreatureID` = 36294;
DELETE FROM `creature_model_info` WHERE `DisplayID` = 712045;
DELETE FROM `creature_template_model` WHERE `CreatureID` = 36294;
DELETE FROM `creature_template_locale` WHERE `entry` = 36294 AND `locale` = 'zhCN';
DELETE FROM `creature_template` WHERE `entry` = 36294 AND `name` LIKE 'Koroth%';
'''
SQLP = J(PKG, u'04_服务端_SQL', 'world_gilkoroth1a_v1.sql')
put(SQLP, sql)
put(J(PKG, u'05_撤销', 'undo_gilkoroth1a.sql'), undo)
r = subprocess.run([sys.executable, r'D:\_zsdc\gil\b1\typecheck.py', SQLP], capture_output=True)
check = r.stdout.decode('utf-8', 'replace')
print(check)
assert 'problems 0 distinct 0' in check, r.stderr.decode('utf-8', 'replace')[-500:]
put(J(PKG, u'README_覆盖与测试说明.md'), u'''# GILKOROTH1A V1：吉尔尼斯补刷崩山者克洛斯(单人可打)

状态：候选。离线检查通过，实机未测。
任务"先打个招呼"(24472)巢穴里，原版有一只双头食人魔克洛斯(36294)站在旗帜旁，第六批没有放，本包补上。

| 项 | 内容 |
|---|---|
| 位置 | 原版坐标 -2253.9, 1964.6, 101(旗帜东边约 10 码)，朝南，死后 120 秒刷新 |
| 外形 | 原版模型和贴图，原版大小(很大，约 16 码高) |
| 数值 | 11 级普通怪(不是精英)，血量约为普通怪 3.5 倍，伤害系数 0.6(比食人魔爪牙的 0.7 还低)，攻击间隔 2.4 秒 |
| 行为 | 走近 8 码才主动攻击；开打喊话，半血再喊一次 |
| 掉落 | 8 银以内的钱(80–160 铜)和食物、杂物 |

没有加技能，只有普通攻击。

## 覆盖前核对(哈希开头不一致就先别导入，告诉我)
|文件|导入前应为|导入后|
|---|---|---|
%(table)s

## 安装
1. 关闭客户端、worldserver、MPQ 编辑器。
2. `01` 的 `DBFilesClient` 导入 `Data/Patch-YB.mpq`。
3. `02` 的 `Data` 覆盖到客户端根目录(1 个 csv)。
4. `03` 的 `Data` 覆盖到服务端根目录(2 个 dbc)。
5. 对 acore_world 执行 `04` 的 SQL，第一行应为 0，最后一行应为 1、2、2、4、1。
6. 删客户端 Cache，启动服务端和客户端。
7. `06` 瘦身缓存：本机装了 12.x 可以跳过，拷贝客户端给别的电脑才需要。

**和泽风岛包的顺序**：装泽风岛请用 **ZEPH1A V2**(不要用 V1)。V2 的 `aliases_maps.csv` 已包含本包的 3 行，两个包先后都可以；唯一注意：装过 V2 以后如果又重装本包，要再覆盖一次 V2 的 `03`。

## 测试
| 步骤 | 应看到 |
|---|---|
| `.go xyz -2262 1952 101.5 12654` | 旗帜东边站着双头食人魔，贴图正常，有待机动作 |
| 走近 | 喊话并攻击，有挥击动作和声音 |
| 单人打到死 | 打得过；半血时第二句喊话 |
| 拾取 | 有钱和物品 |
| 等 2 分钟 | 重新刷新 |

太强、太弱或太大都告诉我。想先自己改小体型：`UPDATE creature_template_model SET DisplayScale = 0.6 WHERE CreatureID = 36294;` 后重启。

## 撤销
停服执行 `05/undo_gilkoroth1a.sql`；把 `05` 里的原件按原位置放回(YB 表、aliases_maps.csv、服务端 2 个 dbc)。如果之后装过 ZEPH1A V2，不要放回旧的 aliases_maps.csv(多出的 3 行留着没有影响)。
''' % dict(table=u'\n'.join(u'|%s|%s|%s|' % (n, sha(a)[:16], sha(b)[:16]) for n, a, b in hashes)))
put(J(PKG, 'memory.md'), u'# GILKOROTH1A V1\n- 2026-11-29 用户反馈巢穴缺食人魔；补刷 36294(原版坐标)，外观 712045 = 客户端模型行 3220 + 零售 ettin 文件别名。单人调参。实机未测。\n')
os.makedirs(J(PKG, 'scripts'))
for f in ('check_model.py', 'pack.py'):
    shutil.copyfile(J(W, f), J(PKG, 'scripts', f))

# double run + undo on sqlite
db = sqlite3.connect(':memory:')
tabs = {}
for name, body in re.findall(r'INSERT INTO `(\w+)` \(([^)]*)\) VALUES', sql):
    cols = [c.strip().strip('`') for c in body.split(',')]
    tabs[name] = cols
for name, cols in tabs.items():
    key = {'creature_template': 'entry', 'creature': 'guid', 'creature_model_info': 'DisplayID'}.get(name)
    db.execute('CREATE TABLE %s (%s)' % (name, ', '.join(c + (' PRIMARY KEY' if c == key else '') for c in cols)))
db.execute("INSERT INTO creature (guid, id1, map, Comment) VALUES (7000, 1, 0, 'stock')")


def run(text):
    var, out = {}, []
    text = '\n'.join(l for l in text.split('\n') if not l.startswith('--'))
    for st in [x.strip() for x in text.split(';\n') if x.strip()]:
        st = st.rstrip(';')
        if st.startswith('SET NAMES'):
            continue
        m = re.match(r'SET @(\w+) := (\d+)$', st)
        if m:
            var[m.group(1)] = int(m.group(2))
            continue
        into = re.search(r' INTO @(\w+)', st)
        if into:
            st = st.replace(into.group(0), '')
        for k, v in var.items():
            st = re.sub(r'@%s\b' % k, str(v), st)
        rows = db.execute(st.replace('IF(', 'IIF(')).fetchall()
        if into:
            var[into.group(1)] = rows[0][0]
        elif st.startswith('SELECT'):
            out.append(rows[0])
    return out


count = lambda: tuple(db.execute('SELECT COUNT(*) FROM %s' % t).fetchone()[0] for t in sorted(tabs))
before = count()
for i in (1, 2):
    print('sql run', i, run(sql), count())
run(undo)
assert count() == before, (count(), before)
print('undo ok')
print('KOROTH package files', sums(PKG))

# ---- ZEPH1A V2
for line in rd(J(Z1, 'SHA256SUMS.txt')).decode('utf-8').splitlines():
    h, rel = line.split('  ', 1)
    assert sha(rd(J(Z1, rel))) == h, 'ZEPH V1 changed: ' + rel
shutil.copytree(Z1, Z2, ignore=lambda d, names: [n for n in names if d == Z1 and n == 'SHA256SUMS.txt'])
za = J(u'03_覆盖到客户端根目录', 'Data', 'Retail', 'aliases_maps.csv')
v1 = rd(J(Z1, za))
assert v1.startswith(al)
v2 = al2 + v1[len(al):].lstrip(b'\r\n')
assert b'7198644;' in v2 and b'329844;' in v2 and v2.count(b'7198644;') == 1
write(J(Z2, za), v2)
write(J(Z2, u'06_撤销', u'覆盖到客户端根目录', 'Data', 'Retail', 'aliases_maps.csv'), al2)
readme = rd(J(Z1, u'README_覆盖与测试说明.md')).decode('utf-8')
old_row = u'|客户端 aliases_maps.csv|%s|%s|' % (sha(al)[:16], sha(v1)[:16])
assert old_row in readme
readme = readme.replace(old_row, u'|客户端 aliases_maps.csv|%s 或 %s(装过 GILKOROTH1A)|%s|' % (sha(al)[:16], sha(al2)[:16], sha(v2)[:16]))
title = readme.split('\n', 1)[0]
readme = readme.replace(title, u'''# ZEPH1A V2：无限服泽风岛(天裔出生岛) 新地图 12991

| 版本 | 内容 |
|---|---|
| V1 | 首版 |
| V2 | 只改 `03` 的 `aliases_maps.csv`：加入 GILKOROTH1A 的 3 行，两个包先后装都不会互相覆盖掉。其余文件和 V1 相同。**请装 V2** |''', 1)
put(J(Z2, u'README_覆盖与测试说明.md'), readme)
put(J(Z2, 'memory.md'), rd(J(Z1, 'memory.md')).decode('utf-8') + u'- V2：aliases_maps.csv 以 GILKOROTH1A 输出为底，其余同 V1。\n')
print('ZEPH V2 files', sums(Z2))

# ---- records
def append(path, lines_, tag):
    d = rd(path)
    assert d.strip() and tag.encode() not in d, path
    nl = b'\r\n' if d.count(b'\r\n') > d.count(b'\n') // 2 else b'\n'
    out = d + (b'' if d.endswith(b'\n') else nl) + nl.join(x.encode('utf-8') for x in lines_) + nl
    assert out.startswith(d)
    open(path, 'wb').write(out)


row = (u'| 2026-11-29 | Claude | GILKOROTH1A V1：吉尔尼斯补刷崩山者克洛斯(36294，外观 712045)；ZEPH1A V2(仅 aliases 重定底) | 候选(实机未测) '
       u'| 客户端 YB CreatureDisplayInfo、aliases_maps.csv(+3 行 ettin)；服务端 CreatureDisplayInfo(双语)、world SQL | 现场=GIL5B 输出；模型离线读取通过；SQL 类型检查与两次执行/撤销通过；哈希见台账 '
       u'| 000Ascendupdate/000Ascendupdate20261129/claudefix_20261129_阶段GILKOROTH1A_V1_吉尔尼斯补刷崩山者克洛斯_单人可打_Claude；同日 ZEPH1A_V2 | 泽风岛请装 V2；改 YB 生物外观表请以本包输出或现场最新为底，下一个自定义外观号 712046 |')
assert row.count(u' | ') == 7
append(J(WS, u'协作说明_并行开发.md'), [row], u'GILKOROTH1A V1')
led = [u'', u'## 2026-11-29 GILKOROTH1A V1(Claude，待用户安装；输入=GIL5B V1 装后现场)', u'|文件|输入|输出|', u'|---|---|---|']
led += [u'|%s|%s|%s|' % (n, sha(a), sha(b)) for n, a, b in hashes]
led += [u'', u'## 2026-11-29 ZEPH1A V2(Claude，取代 V1；只改下面这一项)', u'|文件|输入|输出|', u'|---|---|---|', u'|客户端 aliases_maps.csv|%s|%s|' % (sha(al2), sha(v2))]
append(J(WS, u'台账_YB_XA共享文件哈希.md'), led, u'GILKOROTH1A V1')
for n, a, b in hashes:
    print(n, sha(a)[:16], '->', sha(b)[:16])
print('zeph aliases', sha(v2)[:16])
