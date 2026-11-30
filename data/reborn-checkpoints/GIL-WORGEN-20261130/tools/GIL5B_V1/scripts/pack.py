# -*- coding: utf-8 -*-
"""GIL5B V1 package: three officer looks (client + server tables, textures, world SQL)."""
import io, os, re, sys, shutil, hashlib, pickle, sqlite3

exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])
J = os.path.join
W = r'D:\_zsdc\gil\b5b'
OUT = J(W, 'out')
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
SRV_ROOT = J(WS, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend')
CODE = J(WS, 'beascendcode', 'AzerothCore-wotlk-with-PlayerBots-NPCBots')
NAME = u'claudefix_20261129_阶段GIL5B_V1_吉尔尼斯两位船长和卢修斯改回被遗忘者外观_Claude'
PKG = J(WS, '000Ascendupdate', '000Ascendupdate20261129', NAME)
assert not os.path.exists(PKG), 'package exists'
rd = lambda p: open(p, 'rb').read()
sha = lambda b: hashlib.sha256(b).hexdigest()
M = pickle.load(open(J(W, 'looks_built.pkl'), 'rb'))['made']
rel = lambda base: sorted(os.path.relpath(J(a, f), base) for a, _, fs in os.walk(base) for f in fs)
book = open(J(WS, u'台账_YB_XA共享文件哈希.md'), encoding='utf-8', errors='replace').read()
ledger = []
for name, which, folder in (('CreatureDisplayInfo.dbc', 'Patch-YB.mpq', 'Patch-YB'), ('CreatureDisplayInfoExtra.dbc', 'Patch-X.mpq', 'Patch-X')):
    live = dict(carriers('DBFilesClient' + B + name))[which]
    before = rd(J(OUT, 'undo_client_' + folder, 'DBFilesClient', name))
    assert live == before, ('client changed', name)
    assert sha(before) in book, ('input is not a ledger state', name)
    ledger.append((u'客户端 %s %s' % (folder[6:], name), sha(before), sha(rd(J(OUT, 'client_' + folder, 'DBFilesClient', name)))))
for f in rel(J(OUT, 'server')):
    before = rd(J(OUT, 'undo_server', f))
    assert rd(J(SRV_ROOT, f)) == before, ('server changed', f)
    assert sha(before) in book, ('input is not a ledger state', f)
    ledger.append((u'服务端 ' + f.replace('\\', '/'), sha(before), sha(rd(J(OUT, 'server', f)))))
# world rows
info = open(J(CODE, 'data', 'sql', 'base', 'db_world', 'creature_model_info.sql'), encoding='utf-8').read()
cols = re.findall(r'^\s+`(\w+)`\s', info[info.index('CREATE TABLE'):info.index(') ENGINE')], re.M)
base = re.search(r'^\s*\(21956,([^)]*)\)', info, re.M).group(1).split(',')
v = dict(zip(cols[1:], [x.strip() for x in base]))
old = {36397: 1738, 36399: 1737, 36461: 1739}
new = {m['entry']: m['id'] for m in M.values()}
assert set(new) == set(old)
ids = ', '.join(map(str, sorted(new.values())))
entries = ', '.join(map(str, sorted(new)))
sql = [u'-- GIL5B V1 (Claude) - 安森船长、莫里斯船长、卢修斯改回被遗忘者外观。前提：GIL5A V1 已装。', u'-- 停 worldserver，覆盖服务端 DBC 后在 acore_world 执行。可重复执行。',
       'DELETE FROM `creature_model_info` WHERE `DisplayID` IN (%s);' % ids,
       'INSERT INTO `creature_model_info` (`DisplayID`, `BoundingRadius`, `CombatReach`, `Gender`, `DisplayID_Other_Gender`) VALUES\n%s;' % ',\n'.join(
           '(%d, %s, %s, 0, 0)' % (d, v['BoundingRadius'], v['CombatReach']) for d in sorted(new.values()))]
sql += ['UPDATE `creature_template_model` SET `CreatureDisplayID` = %d WHERE `CreatureID` = %d AND `Idx` = 0;' % (new[e], e) for e in sorted(new)]
sql.append('SELECT (SELECT COUNT(*) FROM `creature_model_info` WHERE `DisplayID` IN (%s)) AS model_info_must_be_3,\n       (SELECT COUNT(*) FROM `creature_template_model` WHERE `CreatureID` IN (%s) AND `CreatureDisplayID` IN (%s)) AS new_looks_must_be_3;' % (ids, entries, ids))
install = '\n'.join(sql) + '\n'
undo = u'-- 撤销 GIL5B(停服执行，acore_world)。\n' + '\n'.join(
    ['UPDATE `creature_template_model` SET `CreatureDisplayID` = %d WHERE `CreatureID` = %d AND `Idx` = 0;' % (old[e], e) for e in sorted(old)] +
    ['DELETE FROM `creature_model_info` WHERE `DisplayID` IN (%s);' % ids]) + '\n'
db = sqlite3.connect(':memory:')
db.execute('create table creature_model_info (DisplayID primary key, BoundingRadius, CombatReach, Gender, DisplayID_Other_Gender)')
db.execute('create table creature_template_model (CreatureID, Idx, CreatureDisplayID, DisplayScale, Probability)')
db.executemany('insert into creature_template_model values (?,0,?,1,1)', sorted(old.items()) + [(36396, 21956)])


def run(text):
    last = None
    for s in '\n'.join(l for l in text.splitlines() if not l.startswith('--')).split(';'):
        if s.strip():
            last = db.execute(s).fetchall()
    return last


assert run(install) == [(3, 3)] and run(install) == [(3, 3)]
assert db.execute('select CreatureDisplayID from creature_template_model where CreatureID=36396').fetchone()[0] == 21956
run(undo)
assert sorted(db.execute('select CreatureID, CreatureDisplayID from creature_template_model').fetchall()) == sorted(list(old.items()) + [(36396, 21956)])
assert not db.execute('select * from creature_model_info').fetchall()
new_tex = rel(J(OUT, 'zc'))
assert len(new_tex) == 3
for f in new_tex:
    assert not carriers(f), ('texture name already used', f)


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='\n').write(text)


def copy(src, *dst):
    to = J(PKG, *dst)
    os.makedirs(os.path.dirname(to), exist_ok=True)
    shutil.copyfile(src, to)


def tree(src, *dst):
    for f in rel(src):
        copy(J(src, f), *(dst + (f,)))


tree(J(OUT, 'client_Patch-YB'), u'01_导入Patch-YB.mpq')
tree(J(OUT, 'client_Patch-X'), u'02_导入Patch-X.mpq')
tree(J(OUT, 'zc'), u'03_导入Patch-ZC.mpq_只有新贴图')
tree(J(OUT, 'server'), u'04_覆盖到服务端根目录')
put(J(PKG, u'05_服务端_SQL', '01_world_gil5b_v1.sql'), install)
tree(J(OUT, 'undo_client_Patch-YB'), u'06_撤销', u'导回Patch-YB.mpq')
tree(J(OUT, 'undo_client_Patch-X'), u'06_撤销', u'导回Patch-X.mpq')
tree(J(OUT, 'undo_server'), u'06_撤销', u'覆盖回服务端根目录')
put(J(PKG, u'06_撤销', 'undo_gil5b.sql'), undo)
copy(J(W, 'composed.png'), u'预览', u'三个角色的身体贴图和客户端水手对照.png')
for f in ('look.py', 'pack.py'):
    copy(J(W, f), 'scripts', f)
copy(r'D:\_zsdc\gil\b5\audit_looks.py', 'scripts', 'audit_looks.py')
put(J(PKG, u'README_覆盖与测试说明.md'), u'''# GIL5B V1：安森船长、莫里斯船长、卢修斯改回被遗忘者外观

GIL5A 里这三个角色用错了外观(客户端里名字带“队长”的几个外观其实是人类)。本包按零售版衣服合成被遗忘者外观：
安森白衬衫蓝腰带，莫里斯红衬衫蓝腰带，卢修斯铆钉皮甲。状态：离线检查通过，**实机未测**。

前提：GIL5A V1 已装(客户端和服务端 DBC 是 GIL4A V1 之后的状态)。

## 安装(先退出游戏，关掉 MPQ 编辑器)

1. 客户端：把 `01`、`02`、`03` 三个文件夹里的文件按原路径导入同名补丁。删除客户端 `Cache` 目录(外观编号会缓存)。
2. 停 worldserver。
3. 把 `04_覆盖到服务端根目录` 覆盖到服务端根目录。
4. 对 `acore_world` 执行 `05_服务端_SQL/01_world_gil5b_v1.sql`，读回应为 **3、3**。
5. 启动 worldserver。

## 看什么

- 两艘船上的船长、猫旁边的卢修斯是否是亡灵，衣服和脸有没有花、缺块、露白。
- 已经杀掉的船长 30 秒后重生。

## 撤销

退出游戏、停 worldserver；`06_撤销` 里的两个 DBC 导回补丁、服务端文件覆盖回去，执行 `undo_gil5b.sql`。
如果之后又装过改同一批 DBC 的包，不要用这里的撤销文件覆盖。
''')
put(J(PKG, 'CHECKLIST.md'), u'''# GIL5B V1 检查清单(2026-11-29)

| 项目 | 结果 | 证据 |
|---|---|---|
| 问题 | 用户截图：安森船长显示为活人 | 外观 1738/1737/1739 的种族是人类 |
| 全量核对 | 吉尔尼斯各批生物的外观种族/性别对照零售数据，只有这三个种族错误(黑暗游侠的种族号 14 是本客户端高清补丁对血精灵女性的统一编号) | scripts/audit_looks.py |
| 外观 | 零售身体贴图 + 客户端亡灵脸和身形；新编号 712042-712044 | scripts/look.py，预览图 |
| 共享表 | 现场=台账里的状态，旧行逐字节不变，只追加 3 行 | pack.py |
| SQL | 装两次一致、撤销还原、水手外观不受影响(sqlite) | pack.py |
| 实机 | **未测** | |
| 版权 | 含零售贴图，只在本地包内，不入公开仓库 | |
''')
put(J(PKG, 'memory.md'), u'''# GIL5B V1

- 2026-11-29 用户截图：安森船长是活人。原因：GIL5A 按名字挑了客户端“Captain”外观，没核对种族。
- 新外观 712042(安森 36397)、712043(莫里斯 36399)、712044(卢修斯 36461)。
- 状态：候选，实机未测。
''')
put(J(PKG, 'tutor.md'), u'''# 借用客户端现成外观前

查 CreatureDisplayInfoExtra 的种族、性别、模型，和零售数据对照(audit_looks.py)。名字里的称呼不代表种族。
''')
lines = []
for base_, _, fs in os.walk(PKG):
    for f in fs:
        full = J(base_, f)
        lines.append('%s  %s' % (sha(rd(full)), os.path.relpath(full, PKG).replace('\\', '/')))
put(J(PKG, 'SHA256SUMS.txt'), '\n'.join(sorted(lines, key=lambda x: x[66:])) + '\n')
assert not [l for l in lines if sha(rd(J(PKG, l[66:]))) != l[:64]]


def append(path, body):
    old_ = rd(path)
    nl = b'\r\n' if b'\r\n' in old_ else b'\n'
    extra = (b'' if old_.endswith(b'\n') else nl) + body.encode('utf-8').replace(b'\n', nl)
    open(path, 'ab').write(extra)
    assert rd(path) == old_ + extra


append(J(WS, u'台账_YB_XA共享文件哈希.md'), u'\n## 2026-11-29 GIL5B V1(Claude，待用户安装；输入=GIL4A V1 装后现场)\n|文件|输入|输出|\n|---|---|---|\n' + ''.join(u'|%s|%s|%s|\n' % l for l in ledger))
append(J(WS, u'协作说明_并行开发.md'),
       u'| 2026-11-29 | Claude | GIL5B V1：安森/莫里斯船长、卢修斯改回被遗忘者外观(712042-712044) | 候选(实机未测) | 客户端 YB CreatureDisplayInfo、X CreatureDisplayInfoExtra、ZC 新贴图 3；服务端同两 DBC(双语)、world SQL | 现场=GIL4A 输出，离线装与撤销通过；哈希见台账 | 000Ascendupdate20261129/%s | Codex 再改这两张表请以本包输出或现场最新为底 |\n' % NAME)
append(J(WS, 'beascendskills', 'port-retail-zone-end-to-end', 'SKILL.md'), u'''
## 借用现成外观要核对种族(GIL5B，2026-11-29)
- 按名字挑客户端外观会选错种族(“Captain Perrine”等是人类)。放进 SQL 前用 `audit_looks.py` 把种族、性别、模型和零售对照。
''')
print(PKG)
print('files', len(lines), 'hashes ok | ledger rows', len(ledger))
