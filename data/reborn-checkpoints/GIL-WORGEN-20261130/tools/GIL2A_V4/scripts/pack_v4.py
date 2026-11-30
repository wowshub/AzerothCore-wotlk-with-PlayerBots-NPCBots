# -*- coding: utf-8 -*-
"""GIL2A V4 = V3 + the two retail city gates + the corrected SQL (stock rat and cat restored and never rewritten)."""
import io, os, sys, glob, shutil, struct, hashlib, pickle, csv

exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])
J = os.path.join
W = r'D:\_zsdc\gil\gate'
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
DAY = J(WS, '000Ascendupdate', '000Ascendupdate20261128')
SRV = J(WS, r'beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend')
CLIENT = u'C:\\000ref\\WarcraftXL试装_client'
BUILD = 'c9fa1a64b0170829cc5c5c98c71025c3'
V3 = J(DAY, u'claudefix_20261128_阶段GIL2A_V3_吉尔尼斯第一批_王子骑马与倒地惊恐状态_含V2全部内容_Claude')
NAME = u'claudefix_20261128_阶段GIL2A_V4_吉尔尼斯第一批_城门与恢复原版老鼠和猫_含V3全部内容_Claude'
V4 = J(DAY, NAME)
assert os.path.isdir(V3) and not os.path.exists(V4)
rd = lambda p: open(p, 'rb').read()
sha = lambda b: hashlib.sha256(b).hexdigest()
old_sums = dict(l.split('  ', 1)[::-1] for l in open(J(V3, 'SHA256SUMS.txt'), encoding='utf-8').read().splitlines())
for rel, h in old_sums.items():
    assert sha(rd(J(V3, rel))) == h, 'V3 changed: ' + rel
GATES = {712002: 9062, 712003: 9063}
MODEL = {9062: ('GilGateA', 310495), 9063: ('GilGateB', 310496)}
retail = {int(r['ID']): r for r in csv.DictReader(open(r'D:\_zsdc\wago_ach\data\GameObjectDisplayInfo.csv', encoding='utf-8-sig'))}
fb = lambda v: struct.unpack('<I', struct.pack('<f', v))[0]


def add_gates(data):
    _, n, nf, rs, ss = struct.unpack_from('<4sIIII', data)
    assert nf == 19
    rows = [list(struct.unpack_from('<19I', data, 20 + i * rs)) for i in range(n)]
    strs = bytearray(data[20 + n * rs:])
    assert any(r[0] == 712001 for r in rows) and not any(r[0] in GATES for r in rows)
    for new, old in GATES.items():
        r = [0] * 19
        r[0] = new
        r[1] = len(strs)
        strs += ('retail\\GilGate\\%s.mdx' % MODEL[old][0]).encode() + b'\0'
        for k in range(6):
            r[12 + k] = fb(float(retail[old]['GeoBox_%d' % k]))
        rows.append(r)
    out = struct.pack('<4sIIII', b'WDBC', len(rows), 19, rs, len(strs)) + b''.join(struct.pack('<19I', *r) for r in rows) + bytes(strs)
    assert out[20:20 + n * rs] == data[20:20 + n * rs] and out[20 + len(rows) * rs:].startswith(data[20 + n * rs:])
    return out


shutil.copytree(V3, V4, ignore=lambda d, names: [x for x in names if os.path.relpath(J(d, x), V3).replace('\\', '/') in
                                                  (u'README_覆盖与测试说明.md', 'SHA256SUMS.txt', 'memory.md', u'07_服务端_SQL/02_world_gil2a_v3.sql', u'07_服务端_SQL/01_check_gil2a.sql', u'08_撤销/undo_gil2a.sql')])
INC = J(V4, u'00_已经装过V3的只用这个文件夹')
UNDO = J(V4, u'08_撤销', u'撤销V4新增')
hashes = []


def place(rel_full, rel_inc, new, old, label):
    for base, rel in ((V4, rel_full), (INC, rel_inc)):
        q = J(base, rel)
        os.makedirs(os.path.dirname(q), exist_ok=True)
        open(q, 'wb').write(new)
    u = J(UNDO, rel_inc)
    os.makedirs(os.path.dirname(u), exist_ok=True)
    open(u, 'wb').write(old)
    hashes.append((label, old, new))


name = 'GameObjectDisplayInfo.dbc'
live = dict(carriers('DBFilesClient' + B + name))['Patch-XA.mpq']
assert live == rd(J(V3, u'03_导入Patch-XA.mpq', 'DBFilesClient', name)), 'client XA ' + name + ' is not the V3 file'
assert dict(carriers('DBFilesClient' + B + 'Item.dbc'))['Patch-XA.mpq'] == rd(J(V3, u'03_导入Patch-XA.mpq', 'DBFilesClient', 'Item.dbc')), 'client XA Item.dbc changed since V3'
place(J(u'03_导入Patch-XA.mpq', 'DBFilesClient', name), J(u'1_导入Patch-XA.mpq', 'DBFilesClient', name), add_gates(live), live, u'客户端 XA ' + name)
alias_path = J(CLIENT, 'Data', 'Retail', 'aliases_maps.csv')
al = rd(alias_path)
assert al == rd(J(V3, u'05_覆盖到客户端根目录', 'Data', 'Retail', 'aliases_maps.csv')) and b'310495;' not in al
al2 = al + (b'' if al.endswith(b'\n') else b'\r\n') + b'310495;retail\\GilGate\\GilGateA.m2\r\n310496;retail\\GilGate\\GilGateB.m2\r\n'
place(J(u'05_覆盖到客户端根目录', 'Data', 'Retail', 'aliases_maps.csv'), J(u'2_覆盖到客户端根目录', 'Data', 'Retail', 'aliases_maps.csv'), al2, al, u'客户端 aliases_maps.csv')
cache = pickle.load(open(J(W, 'assets.pkl'), 'rb'))
newcache = []
for f in cache:
    rel = J('Data', 'Retail', 'CdnCache', 'wow-' + BUILD, '2', 'strict', 'id-%d.bin' % f)
    data = rd(J(W, 'stage', rel))
    for q in (J(V4, u'05_覆盖到客户端根目录', rel), J(INC, u'2_覆盖到客户端根目录', rel)):
        os.makedirs(os.path.dirname(q), exist_ok=True)
        open(q, 'wb').write(data)
    if not os.path.exists(J(CLIENT, rel)):
        newcache.append(rel.replace(os.sep, '/'))
for sub in ('', 'zhCN'):
    rel = J('Data', 'dbc', sub, name)
    cur = rd(J(SRV, rel))
    assert cur == rd(J(V3, u'06_覆盖到服务端根目录', rel)), 'server %s is not the V3 file' % rel
    place(J(u'06_覆盖到服务端根目录', rel), J(u'3_覆盖到服务端根目录', rel), add_gates(cur), cur, u'服务端 ' + rel.replace(os.sep, '/'))
B1 = r'D:\_zsdc\gil\b1\sql'
install = open(J(B1, '02_world_gil2a_v1.sql'), encoding='utf-8').read()
assert install.startswith(u'-- GIL2A V1') and 'restore the stock Rat and Cat' in install
install = u'-- GIL2A V4' + install[len(u'-- GIL2A V1'):]
for q in (J(V4, u'07_服务端_SQL', '02_world_gil2a_v4.sql'), J(INC, u'4_服务端_SQL', '02_world_gil2a_v4.sql')):
    os.makedirs(os.path.dirname(q), exist_ok=True)
    open(q, 'w', encoding='utf-8', newline='\n').write(install)
shutil.copyfile(J(B1, '01_check_gil2a.sql'), J(V4, u'07_服务端_SQL', '01_check_gil2a.sql'))
shutil.copyfile(J(B1, 'undo_gil2a.sql'), J(V4, u'08_撤销', 'undo_gil2a.sql'))
open(J(UNDO, u'删除新增缓存清单.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(newcache) + '\n')
os.makedirs(J(V4, u'预览'), exist_ok=True)
shutil.copyfile(J(W, 'gates.png'), J(V4, u'预览', u'原版城门模型.png'))
for f in ('find.py', 'check.py', 'look.py', 'stock.py', 'scanall.py', 'apply.py', 'pack_v4.py'):
    shutil.copyfile(J(W, f), J(V4, 'scripts', f))
shutil.copyfile(r'D:\_zsdc\gil\b1\build_sql.py', J(V4, 'scripts', 'build_sql.py'))
table = u'\n'.join(u'|%s|%s|%s|' % (n, sha(a)[:16], sha(b)[:16]) for n, a, b in hashes)
readme3 = open(J(V3, u'README_覆盖与测试说明.md'), encoding='utf-8').read()
body = readme3[readme3.index(u'# 完整说明'):].replace(u'`07/02_world_gil2a_v3.sql`', u'`07/02_world_gil2a_v4.sql`').replace(u'读回应依次为 18、164、19、34、6、6、6、3、9、8、34', u'读回应依次为 16、164、19、36、6、6、6、3、9、8、34、7')
assert u'02_world_gil2a_v4.sql' in body and u'34、7' in body
head = u'''# GIL2A V4：吉尔尼斯第一批 —— 城门，并修复原版老鼠和猫

## 版本
| 版本 | 变化 |
|---|---|
| V1 | 首版(SQL 报错 1264) |
| V2 | 修正任务分类区域 |
| V3 | 王子骑马、倒地和惊恐状态 |
| V4 | 加两道原版城门；**修复 V1-V3 改坏原版老鼠和猫的问题** |

## 重要：V1-V3 的错误(请务必执行 V4 的 SQL)
V1-V3 的安装脚本把原版数据库里的 **老鼠(4075)** 和 **猫(6368)** 模板删掉重写了。这两个是全世界通用的生物，重写后数值和移动方式变成了任务怪的设置；V1-V3 的撤销脚本还会把它们直接删掉(**不要再运行旧版撤销脚本**)。
V4 的 SQL 先把这两个生物按 AzerothCore 原版数据恢复(模板、外观、中文名、附加数据)，之后只在吉尔尼斯刷新它们，不再改写。如果你以前自己改过老鼠或猫，需要重新改一次。

## 已经装过 V3 的：只做这四步
关客户端和 worldserver，用 `00_已经装过V3的只用这个文件夹`：
1. `1_导入Patch-XA.mpq` 的 `DBFilesClient` 导入 `Data/Patch-XA.mpq`(1 个文件)，关闭编辑器。
2. `2_覆盖到客户端根目录` 覆盖客户端根目录。
3. `3_覆盖到服务端根目录` 覆盖服务端根目录。
4. 对 acore_world 执行 `4_服务端_SQL/02_world_gil2a_v4.sql`，读回应为 **16、164、19、36、6、6、6、3、9、8、34、7**。启动，删客户端 `Cache` 里的 `WDB`。

任务进度保留。

覆盖前后哈希：

|文件|装前|装后|
|---|---|---|
%(table)s

## 城门
- 原版“吉尔尼斯城门”铁艺大门，位置和朝向取自零售数据：北门在沃登中尉身后，东门在广场东侧。两道门开场和入侵场景都在。
- 门有实体碰撞，不能点开。寻路核对：加门后第一批所有任务目标和军事区仍可步行到达。
- 服务端不为这两道门生成视线和寻路阻挡：机器人、怪物理论上可能穿过(未测)。
- 后续剧情需要从这两个门出去时，我会按任务进度处理。

## 测试
| 步骤 | 应看到 |
|---|---|
| `.go xyz -1403 1440 37 12654` | 面前是铁门，走不出去(`.gm fly off`) |
| `.go xyz -1425 1346 37 12654` | 东侧也有铁门 |
| `.go xyz -1405 1447 37 12654` | 沃登中尉在门内侧，能交接任务 |
| 暴风城或任意下水道看老鼠和猫 | 行为正常 |
| 做《皇家命令》走去军事区 | 路能走通 |

## 撤销本版新增
关客户端和服务端，把 `08_撤销/撤销V4新增` 里的文件按同名位置放回。数据库要整批撤销时只用 V4 的 `08_撤销/undo_gil2a.sql`(它保留原版老鼠和猫)。

---

''' % dict(table=table)
open(J(V4, u'README_覆盖与测试说明.md'), 'w', encoding='utf-8', newline='\n').write(head + body)
open(J(V4, 'memory.md'), 'w', encoding='utf-8', newline='\n').write(open(J(V3, 'memory.md'), encoding='utf-8').read() +
    u'- V4：加零售城门(195578/195581，显示 712002/712003)。发现并修复：V1-V3 改写了原版生物 4075 Rat / 6368 Cat。移植前先查编号是否在 base 库里。\n')
lines = []
for base_, _, fs in os.walk(V4):
    for f in fs:
        full = J(base_, f)
        rel = os.path.relpath(full, V4).replace('\\', '/')
        if rel != 'SHA256SUMS.txt':
            lines.append('%s  %s' % (sha(rd(full)), rel))
open(J(V4, 'SHA256SUMS.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(sorted(lines, key=lambda s: s[66:])) + '\n')


def append(path, text):
    b = open(path, 'rb').read()
    nl = b'\r\n' if b'\r\n' in b else b'\n'
    extra = (b'' if b.endswith(b'\n') else nl) + text.encode('utf-8').replace(b'\n', nl)
    open(path, 'ab').write(extra)
    assert open(path, 'rb').read() == b + extra


append(J(WS, u'台账_YB_XA共享文件哈希.md'), u'\n## 2026-11-28 GIL2A V4(Claude，待用户安装)\n|文件|输入|输出|\n|---|---|---|\n%s\n' % u'\n'.join(u'|%s|%s|%s|' % (n, sha(a), sha(b)) for n, a, b in hashes))
append(J(WS, u'协作说明_并行开发.md'), u'| 2026-11-28 | Claude | GIL2A V4：吉尔尼斯两道原版城门；修复 V1-V3 改写原版生物 4075/6368 | 候选(实机未测) | 客户端 XA GameObjectDisplayInfo +2、aliases_maps +2、缓存；服务端 root+zhCN GameObjectDisplayInfo；world SQL | 现场 V3 文件 | 000Ascendupdate20261128/%s | **V1-V3 的撤销脚本会删除原版老鼠和猫，勿再运行** |\n' % NAME)
SK = J(WS, 'beascendskills', 'port-retail-quest-chain-to-wotlk')
shutil.copyfile(J(W, 'scanall.py'), J(SK, 'references', 'scripts', 'scan_stock_deletes.py'))
append(J(SK, 'SKILL.md'), u'''
## 坑：零售编号撞上原版数据(GIL2A V1-V3，2026-11-28；V4 修复，实机未测)
- 现象：安装脚本对 creature_template 等做 `DELETE ... WHERE entry IN (零售编号)`，其中 4075 老鼠、6368 猫在原版库里，被重写；撤销脚本会删掉它们。
- 原因：假定零售编号在 3.3.5 里都空着；离线 sqlite 是空库查不出；检查脚本的输出没有强制核对。
- 做法：出包前用 `references/scripts/scan_stock_deletes.py` 对照 base 库；原版已有的生物只刷新、不写模板；离线测试要预置原版行并断言撤销后原版行还在。
''')
print(V4)
print(table)
print('cache files', len(cache), 'new', len(newcache))
