# -*- coding: utf-8 -*-
"""GILFORMS1A package: story look and Two Forms for race 124 (characters table + one Lua script)."""
import io, os, sys, re, glob, shutil, sqlite3, hashlib, subprocess

sys.stdout.reconfigure(encoding='utf-8')
J = os.path.join
W = r'D:\_zsdc\gil\forms'
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
DAY = J(WS, '000Ascendupdate', '000Ascendupdate20261129')
SRV = J(WS, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend')
NAME = u'claudefix_20261129_阶段GILFORMS1A_V1_初代狼人124剧情外观与双形态_Claude'
PKG = J(DAY, NAME)
assert not os.path.exists(PKG), 'package exists'
rd = lambda p: open(p, 'rb').read()
sha = lambda b: hashlib.sha256(b).hexdigest()
create = u'''-- GILFORMS1A：记录初代狼人选择的外貌。在 acore_characters 执行(不是 world)。可重复执行。
SET NAMES utf8mb4;
CREATE TABLE IF NOT EXISTS `reborn_worgen_forms` (
  `guid` int unsigned NOT NULL COMMENT '角色编号',
  `human` tinyint unsigned NOT NULL DEFAULT 0 COMMENT '1=当前选择人类外貌',
  PRIMARY KEY (`guid`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='GILFORMS1A 初代狼人双形态';
SELECT COUNT(*) AS table_must_be_1 FROM information_schema.tables WHERE table_schema = DATABASE() AND table_name = 'reborn_worgen_forms';
'''
undo = u'''-- 撤销 GILFORMS1A(在 acore_characters 执行)。先删除 lua_scripts/RebornWorgenForms.lua 并停服。
-- 第一句收回种族 124 角色学到的“双形态”，第二句删掉记录表。
DELETE `s` FROM `character_spell` AS `s` JOIN `characters` AS `c` ON `c`.`guid` = `s`.`guid` WHERE `c`.`race` = 124 AND `s`.`spell` = 68996;
DROP TABLE IF EXISTS `reborn_worgen_forms`;
'''
db = sqlite3.connect(':memory:')
body = re.sub(r"COMMENT\s*=?\s*'[^']*'", '', create.split('SELECT')[0].replace('SET NAMES utf8mb4;', '')).replace('ENGINE=InnoDB DEFAULT CHARSET=utf8mb4', '').replace('int unsigned', 'int').replace('tinyint unsigned', 'int')
body = '\n'.join(l for l in body.splitlines() if not l.startswith('--'))
db.execute(body)
db.execute(body)
db.execute('REPLACE INTO `reborn_worgen_forms` (`guid`, `human`) VALUES (1, 1)')
db.execute('REPLACE INTO `reborn_worgen_forms` (`guid`, `human`) VALUES (1, 0)')
assert db.execute('select * from reborn_worgen_forms').fetchall() == [(1, 0)]
t = subprocess.run([sys.executable, J(W, 'test_lua.py')], capture_output=True, text=True, encoding='utf-8', errors='replace')
assert 'checks passed' in t.stdout, t.stderr
n = t.stdout.strip().split()[-1]
assert not os.path.exists(J(SRV, 'lua_scripts', 'RebornWorgenForms.lua'))
hits = [p for p in glob.glob(J(SRV, 'lua_scripts', '**', '*.lua'), recursive=True) if '68996' in open(p, encoding='utf-8', errors='replace').read()]
assert not hits, hits


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='\n').write(text)


def copy(src, *dst):
    to = J(PKG, *dst)
    os.makedirs(os.path.dirname(to), exist_ok=True)
    shutil.copyfile(src, to)


put(J(PKG, u'01_角色库_SQL', u'01_characters_gilforms1a.sql'), create)
copy(J(W, 'RebornWorgenForms.lua'), u'02_覆盖到服务端lua_scripts', 'RebornWorgenForms.lua')
put(J(PKG, u'03_撤销', 'undo_gilforms1a_characters.sql'), undo)
for f in ('test_lua.py', 'pack.py', 'spells.py', 'client.py'):
    copy(J(W, f), 'scripts', f)
put(J(PKG, u'README_覆盖与测试说明.md'), u'''# GILFORMS1A V1：初代狼人(种族 124)的剧情外观和“双形态”

**服务端：角色库 1 张小表 + 1 个 Lua 脚本。客户端不用改，不需要编译程序。** 状态：离线检查通过，**实机未测**。

## 怎么得到双形态

| 阶段 | 外貌 | 能否切换 |
|---|---|---|
| 刚出生、在吉尔尼斯(15 级以内) | 人类 | 不能 |
| 被咬后(交《最后的防线》/《人性的最后机会》) | 狼人 | 不能 |
| 交任务《重归人类》后 | 自选 | **学会“双形态”**，脱战时人类 ⇄ 狼人 |
| 进入战斗 | 自动变回狼人 | 战斗中不能切换；打完保持狼人，想变人类再按一次 |

- 已经交过《重归人类》的角色，登录后会自动学会，法术书“综合”页里有“双形态”(拖到动作条)。
- 选择的外貌会记住，下线、死亡、换地图后保持。
- 零售里这个法术就是《重归人类》的奖励(法术 68996)，客户端自带。

## 和原版不一样的地方

- **人类外貌是一套固定装束**(男：黑色礼服；女：皮甲装束)，不显示你身上的装备，也不能自定义脸型发型。要做成带装备、可捏脸的人类形态需要改程序，如果需要我再做。
- 只影响种族 124。种族 16 的狼人沿用原来出生就会的双形态，没有改动。
- 原来已经建好、在别处或超过 15 级的 124 角色，外貌不受影响；不做吉尔尼斯任务就不会得到双形态。

## 安装

1. 停 worldserver。
2. 对 **acore_characters** 执行 `01_角色库_SQL/01_characters_gilforms1a.sql`，结果应为 **1**。
3. 把 `02_覆盖到服务端lua_scripts/RebornWorgenForms.lua` 复制到服务端 `lua_scripts`。
4. 启动 worldserver。

## 测试

- 现在的角色：如果交过《重归人类》，登录几秒后应提示学会“双形态”。还没交就先做到那一步；想直接试可以用 `.learn 68996`。
- 脱战时按“双形态”：人类和狼人来回切换，武器和动作是否正常。
- 人类外貌时打怪：应立刻变回狼人；战斗中按不动。
- 重登、死亡复活、坐坐骑、德鲁伊变形后，外貌是否回到你选的那个。
- 有条件的话新建一个 124 角色(出生地选吉尔尼斯)：开场应是人类。

## 撤销

停服，删除 `lua_scripts/RebornWorgenForms.lua`，对 acore_characters 执行 `03_撤销/undo_gilforms1a_characters.sql`，启动。
''')
put(J(PKG, 'CHECKLIST.md'), u'''# GILFORMS1A 检查清单(2026-11-29)

| 项目 | 结果 | 证据 |
|---|---|---|
| 剧情约定 | 用户确认(经 Codex 交接)：开场人类 → 14222 前后变狼 → 14375/14313 后自由切换；出生不发能力 | 交接_Codex给Claude_联盟新出生地图选择与124剧情 |
| 法术 | 68996 双端存在，脱战属性，哑效果；无脚本绑定 | scripts/spells.py、client.py |
| 现有程序双形态 | C++ 版只支持零售外观引擎的 16/27/109，不含 124，本包不改程序 | RebornTwoFormsPolicy.h |
| 生命周期 | 登录重读选择；每秒核对外观；进战斗强制狼人并保存；变形等其他外观不覆盖 | Lua |
| 数据 | 角色库新表，按角色编号一行；撤销脚本收回法术并删表 | SQL |
| 测试 | Lua 5.2 模拟 %s 项通过；建表与写入在 sqlite 模拟 | test_lua.py |
| 未测 | 实机外观、武器显示、法术书位置、坐骑与变形、机器人 | |
''' % n)
put(J(PKG, 'memory.md'), u'''# GILFORMS1A V1

- 2026-11-29 用户问何时给狼人双形态。
- lua_scripts/RebornWorgenForms.lua + acore_characters.reborn_worgen_forms；法术 68996；人类外观 712007 / 4618。
- 人类形态不显示装备(固定装束)；完整版需 C++/客户端。
- 状态：候选，实机未测。
''')
put(J(PKG, 'tutor.md'), u'''# 不改程序的双形态

零售奖励法术 68996 客户端自带且限脱战。ALE：事件 5 抓施法后 SetDisplayId / DeMorph；事件 33 进战斗强制切回；
每秒核对，只在本来外貌与人类外貌之间切，别覆盖变形外观。选择存角色库小表。限制：用生物外观时看不到装备。
''')
lines = []
for base, _, fs in os.walk(PKG):
    for f in fs:
        full = J(base, f)
        lines.append('%s  %s' % (sha(rd(full)), os.path.relpath(full, PKG).replace('\\', '/')))
put(J(PKG, 'SHA256SUMS.txt'), '\n'.join(sorted(lines, key=lambda x: x[66:])) + '\n')
assert not [l for l in lines if sha(rd(J(PKG, l[66:]))) != l[:64]]


def append(path, text):
    old = rd(path)
    nl = b'\r\n' if b'\r\n' in old else b'\n'
    extra = (b'' if old.endswith(b'\n') else nl) + text.encode('utf-8').replace(b'\n', nl)
    open(path, 'ab').write(extra)
    assert rd(path) == old + extra


append(J(WS, u'协作说明_并行开发.md'),
       u'| 2026-11-29 | Claude | GILFORMS1A V1：初代狼人 124 剧情外观与双形态(法术 68996) | 候选(实机未测) | acore_characters 新表 reborn_worgen_forms；新增 lua_scripts/RebornWorgenForms.lua；无客户端/DBC/C++ | 按 Codex 交接的剧情约定；Lua 模拟 %s 项通过 | 000Ascendupdate20261129/%s | 人类形态不显示装备；Codex 如改 124 外观请知会 |\n' % (n, NAME))
append(J(WS, 'beascendskills', 'port-retail-zone-end-to-end', 'SKILL.md'), u'''
## 候选：剧情外观与双形态(GILFORMS1A，2026-11-29，实机未测)
- 不改程序的做法：法术 68996 + ALE 切换显示外观，见包内脚本。限制是人类形态为固定装束。
''')
print(PKG)
print('files', len(lines), 'hashes ok')
