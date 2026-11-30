# -*- coding: utf-8 -*-
"""Package GIL1A V1: new map 12654 (retail 654), client tables, art, overlay, server data, SQL, undo, records."""
import csv, io, os, sys, glob, shutil, struct, hashlib, pickle, collections

exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])
J = os.path.join
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
W = r'D:\_zsdc\gil'
OUT = J(W, 'out')
CLIENT = u'C:\\000ref\\WarcraftXL试装_client'
SRV = J(WS, r'beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend')
NAME = u'claudefix_20261128_阶段GIL1A_V1_高版本狼人出生地吉尔尼斯_地图和服务端地面数据_Claude'
PKG = J(WS, '000Ascendupdate', '000Ascendupdate20261128', NAME)
MID, ZONE, CITY = 12654, 34714, 34755
assert not os.path.exists(PKG), 'package already delivered; make a new V folder'
D = {k: J(PKG, v) for k, v in dict(x=u'01_导入Patch-X.mpq_5个表', zc=u'02_导入Patch-ZC.mpq_世界地图加载图小地图', cl=u'03_覆盖到客户端根目录',
                                   sv=u'04_覆盖到服务端根目录', sql=u'05_服务端_SQL', undo=u'06_撤销', scripts='scripts', pre=u'预览').items()}


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(data)


def put(path, text, nl='\n'):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline=nl).write(text)


hashes = []
# ---- client tables
for n in ('Map.dbc', 'AreaTable.dbc', 'WorldMapArea.dbc', 'LoadingScreens.dbc', 'WorldMapContinent.dbc'):
    live = dict(carriers('DBFilesClient' + B + n))['Patch-X.mpq']
    old = open(J(OUT, 'undo_client_X', 'DBFilesClient', n), 'rb').read()
    assert live == old, n + ' changed in the client since the rows were built'
    new = open(J(OUT, 'client_X', 'DBFilesClient', n), 'rb').read()
    write(J(D['x'], 'DBFilesClient', n), new)
    write(J(D['undo'], u'导入Patch-X.mpq', 'DBFilesClient', n), old)
    hashes.append((u'客户端 X %s' % n, old, new))
# ---- art + minimap list
art = J(W, 'art')
for dp, _dn, fn in os.walk(art):
    for f in fn:
        rel = os.path.relpath(J(dp, f), art)
        if f != 'md5translate.trs':
            assert not carriers(rel), 'already in the client: ' + rel
        write(J(D['zc'], rel), open(J(dp, f), 'rb').read())
trsname = B.join(['textures', 'Minimap', 'md5translate.trs'])
c = carriers(trsname)
zc = dict(c)['Patch-ZC.mpq']
later = [a for a, _ in c if a.lower().startswith('patch-') and a.lower() > 'patch-zc.mpq']
assert not later and b'dir: RetailGilneas' not in zc
add = open(J(W, 'md5translate_add.trs'), 'rb').read()
trs = zc + (b'' if zc.endswith(b'\n') else b'\r\n') + add
write(J(D['zc'], trsname), trs)
write(J(D['undo'], u'导入Patch-ZC.mpq', trsname), zc)
hashes.append((u'客户端 ZC md5translate.trs', zc, trs))
# ---- retail overlay + alias
live_tables = J(CLIENT, 'Data', 'Retail', 'TwoFormsTables')
new_overlay = sorted(os.listdir(J(OUT, 'overlay')))
clash = [f for f in new_overlay if os.path.exists(J(live_tables, f))]
assert not clash, clash
for f in new_overlay:
    write(J(D['cl'], 'Data', 'Retail', 'TwoFormsTables', f), open(J(OUT, 'overlay', f), 'rb').read())
al = open(J(CLIENT, 'Data', 'Retail', 'aliases_maps.csv'), 'rb').read()
assert b'782341;' not in al and b'RetailGilneas' not in al
line = b'782341;World\\Maps\\RetailGilneas\\RetailGilneas.wdt'
al2 = al + (b'' if al.endswith(b'\n') else b'\r\n') + line + b'\r\n'
write(J(D['cl'], 'Data', 'Retail', 'aliases_maps.csv'), al2)
write(J(D['undo'], u'覆盖到客户端根目录', 'Data', 'Retail', 'aliases_maps.csv'), al)
hashes.append((u'客户端 aliases_maps.csv', al, al2))
# ---- server
for n in ('Map.dbc', 'AreaTable.dbc', 'WorldMapArea.dbc', 'LoadingScreens.dbc'):
    live = open(J(SRV, 'Data', 'dbc', n), 'rb').read()
    old = open(J(OUT, 'undo_server_dbc', n), 'rb').read()
    assert live == old, 'server ' + n + ' changed since the rows were built'
    new = open(J(OUT, 'server_dbc', n), 'rb').read()
    write(J(D['sv'], 'Data', 'dbc', n), new)
    write(J(D['undo'], u'覆盖到服务端根目录', 'Data', 'dbc', n), old)
    hashes.append((u'服务端 %s' % n, old, new))
added = []
maps = glob.glob(J(W, 'm', 'ext', 'maps', '%d*.map' % MID))
mmaps = glob.glob(r'D:\_vm\gil\mm\mmaps\%d*' % MID)
for p in maps:
    added.append(J('Data', 'maps', os.path.basename(p)))
    assert not os.path.exists(J(SRV, added[-1]))
    write(J(D['sv'], added[-1]), open(p, 'rb').read())
for p in mmaps:
    added.append(J('Data', 'mmaps', os.path.basename(p)))
    assert not os.path.exists(J(SRV, added[-1]))
    write(J(D['sv'], added[-1]), open(p, 'rb').read())
vm = r'D:\_vm\gil\run\vmaps'
same = differ = 0
vcount = 0
referenced = b''.join(open(p, 'rb').read() for p in glob.glob(J(vm, '%d*' % MID))).lower()
unused = []
for f in sorted(os.listdir(vm)):
    mine = f.startswith('%d' % MID)
    if not mine and not f.lower().endswith('.vmo'):
        continue
    if not mine and f[:-4].lower().encode('latin1') not in referenced:
        unused.append(f)
        continue
    rel = J('Data', 'vmaps', f)
    data = open(J(vm, f), 'rb').read()
    if os.path.exists(J(SRV, rel)):
        assert not mine, rel
        if open(J(SRV, rel), 'rb').read() == data:
            same += 1
        else:
            differ += 1
        continue
    added.append(rel)
    write(J(D['sv'], rel), data)
    vcount += 1
print('server files: maps', len(maps), 'mmaps', len(mmaps), 'vmaps new', vcount, '| models already there: identical', same, 'different (kept the server copy)', differ, '| unused models left out', len(unused))
put(J(D['undo'], u'服务端要删除的新文件.txt'), '\n'.join(a.replace(os.sep, '/') for a in added) + '\n')
put(J(D['undo'], u'客户端要删除的新文件.txt'), '\n'.join('Data/Retail/TwoFormsTables/' + f for f in new_overlay) + '\n')

# ---- SQL
A = pickle.load(open(J(W, 'retail654.pkl'), 'rb'))
safe = {r['ID']: r for r in A['world_safe_locs']}
order = ['1692', '1693', '1694', '1695', '20044', '1699', '20045', '1698', '1697', '1696', '1866', '1494', '1495']
city = {'1692', '1693', '1694', '1695'}
zh = {'1692': u'吉尔尼斯城·商人区', '1693': u'吉尔尼斯城·军事区', '1694': u'吉尔尼斯城·格雷迈恩广场', '1695': u'吉尔尼斯城·教堂区', '20044': u'城南', '1699': u'埃德里奇的安息地',
      '20045': u'覆舟海湾', '1698': u'风暴海崖', '1697': u'黑瘴林', '1696': u'风谷村', '1866': u'马车事故现场', '1494': u'暮湾镇', '1495': u'农场'}
G0 = 127000
gy, links = [], []
for i, k in enumerate(order):
    s = safe[k]
    gid = G0 + i
    note = u'%s (GIL1A)' % zh[k]
    gy.append(u"(%d, %d, %.2f, %.2f, %.2f, '%s')" % (gid, MID, float(s['LocX']), float(s['LocY']), float(s['LocZ']), note))
    links.append(u"(%d, %d, 0, '%s')" % (gid, ZONE, note))
    if k in city:
        links.append(u"(%d, %d, 0, '%s')" % (gid, CITY, note))
healers = [r for r in A['creature'] if r['id'] in ('6491', '65183')]
rows = [u"(@g + %d, 6491, %d, 1, 1, 0, %.2f, %.2f, %.2f, %.4f, 30, 0, 0, 'GIL1A healer')" % (n + 1, MID, float(r['position_x']), float(r['position_y']), float(r['position_z']), float(r.get('orientation') or 0)) for n, r in enumerate(healers)]
last = G0 + len(order) - 1
sql = u'''-- GIL1A V1 (Claude) - 新地图 12654(正式服吉尔尼斯)：复活点、灵魂医者、传送名。停 worldserver，在 acore_world 执行，再启动。可重复执行。
SET NAMES utf8mb4;
SET @spawn_limit := 16777215;
-- 执行前：第一个应为 1；第二个应为 0(不为 0 表示编号被别人占用，停下告诉我)
SELECT COUNT(*) AS healer_template_must_be_1 FROM `creature_template` WHERE `entry` = 6491;
SELECT COUNT(*) AS foreign_graveyards_must_be_0 FROM `game_graveyard` WHERE `ID` BETWEEN %(g0)d AND %(g1)d AND `Comment` NOT LIKE '%%(GIL1A)';
DELETE FROM `creature` WHERE `map` = %(map)d AND `Comment` = 'GIL1A healer';
DELETE FROM `graveyard_zone` WHERE `ID` BETWEEN %(g0)d AND %(g1)d;
DELETE FROM `game_graveyard` WHERE `ID` BETWEEN %(g0)d AND %(g1)d AND `Map` = %(map)d;
INSERT INTO `game_graveyard` (`ID`, `Map`, `x`, `y`, `z`, `Comment`) VALUES
%(gy)s;
INSERT INTO `graveyard_zone` (`ID`, `GhostZone`, `Faction`, `Comment`) VALUES
%(links)s;
SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;
SELECT IF(@g + %(nh)d + 10000 < @spawn_limit, 'guid base OK', 'ABORT: no guid room, do not continue') AS guid_check, @g AS creature_max;
INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`) VALUES
%(healers)s;
DELETE FROM `game_tele` WHERE `name` = 'RetailGilneas';
SELECT COALESCE(MAX(`id`), 0) + 1 INTO @t FROM `game_tele`;
INSERT INTO `game_tele` (`id`, `position_x`, `position_y`, `position_z`, `orientation`, `map`, `name`) VALUES (@t, -1451.53, 1403.35, 35.56, 0.33, %(map)d, 'RetailGilneas');
SELECT (SELECT COUNT(*) FROM `game_graveyard` WHERE `ID` BETWEEN %(g0)d AND %(g1)d AND `Map` = %(map)d) AS graveyards_must_be_%(ng)d,
       (SELECT COUNT(*) FROM `graveyard_zone` WHERE `ID` BETWEEN %(g0)d AND %(g1)d) AS zone_links_must_be_%(nl)d,
       (SELECT COUNT(*) FROM `creature` WHERE `map` = %(map)d AND `Comment` = 'GIL1A healer') AS healers_must_be_%(nh)d,
       (SELECT COUNT(*) FROM `game_tele` WHERE `name` = 'RetailGilneas') AS tele_must_be_1;
''' % dict(g0=G0, g1=last, map=MID, gy=u',\n'.join(gy), links=u',\n'.join(links), healers=u',\n'.join(rows), nh=len(rows), ng=len(gy), nl=len(links))
put(J(D['sql'], 'world_gil1a_v1.sql'), sql)
put(J(D['undo'], 'undo_gil1a.sql'), u'''-- 撤销 GIL1A (acore_world，停服执行)
DELETE FROM `creature` WHERE `map` = %(map)d AND `Comment` = 'GIL1A healer';
DELETE FROM `graveyard_zone` WHERE `ID` BETWEEN %(g0)d AND %(g1)d;
DELETE FROM `game_graveyard` WHERE `ID` BETWEEN %(g0)d AND %(g1)d AND `Map` = %(map)d;
DELETE FROM `game_tele` WHERE `name` = 'RetailGilneas';
''' % dict(g0=G0, g1=last, map=MID))
# ---- previews, scripts
os.makedirs(D['pre'])
for f in ('preview_RetailGilneas.png', 'preview_RetailGilneasCity.png', 'preview_loadingWide.png'):
    shutil.copyfile(J(W, f), J(D['pre'], f))
os.makedirs(D['scripts'])
for f in ('closure.py', 'antifix.py', 'info.py', 'survey654.py', 'check_rows.py', 'build_gil.py', 'rows.py', 'vmap.py', 'art.py', 'm2check.py', 'srvcheck.py', 'walk.py', 'pack_gil.py'):
    shutil.copyfile(J(W, f), J(D['scripts'], f))
table = u'\n'.join(u'|%s|%s|%s|' % (n, hashlib.sha256(a).hexdigest()[:16], hashlib.sha256(b).hexdigest()[:16]) for n, a, b in hashes)
counts = dict(maps=len(maps), mmaps=len(mmaps), vm=vcount, ov=len(new_overlay), ng=len(gy), nl=len(links), nh=len(rows))

put(J(PKG, u'README_覆盖与测试说明.md'), u'''# GIL1A V1：高版本狼人出生地(正式服吉尔尼斯) 新地图 12654

状态：候选。离线检查通过，实机未测。本包只做地图和服务端地面数据：**还没有 NPC、怪物和任务**，狼人建号出生点也还没改。
旧的两张吉尔尼斯(东部王国里的、地图 10003)一个字节没动。

## 内容
| 部分 | 内容 |
|---|---|
| 地图 | 正式服 654 号图的 60 个地块原样移植：地形、水面、建筑、装饰 |
| 区域名 | 37 个中文区域，使用独立编号(原编号 +30000)，不和旧图串 |
| 世界地图 | 吉尔尼斯全图(带全部探索区域)、吉尔尼斯城地图、加载图、小地图 60 块 |
| 画面修复 | 14 个零售遮挡体块归零(夺目谷同类闪烁问题) |
| 服务端 | 地面 %(maps)d、建筑碰撞 %(vm)d 个新文件、寻路 %(mmaps)d |
| 复活 | 原版复活点 %(ng)d 个、灵魂医者 %(nh)d 个，传送名 RetailGilneas |

## 覆盖前核对(哈希开头不一致就先别导入，告诉我)
|文件|导入前应为|导入后|
|---|---|---|
%(table)s

## 安装(你操作)
1. 关闭客户端、worldserver、MPQ 编辑器。
2. `01` 的 `DBFilesClient` 导入 `Data/Patch-X.mpq`。
3. `02` 里的 `Interface` 和 `textures` 两个文件夹导入 `Data/Patch-ZC.mpq`。提示文件数量上限时先在编辑器里扩大。保存并关闭编辑器。
4. `03` 的内容覆盖到客户端根目录(1 个 csv + %(ov)d 个文件放进 Data/Retail/TwoFormsTables)。
5. `04` 的内容覆盖到服务端根目录(Data/dbc、maps、vmaps、mmaps)。
6. 对 acore_world 执行 `05` 的 SQL，最后一行读回应为 %(ng)d、%(nl)d、%(nh)d、1。
7. 删客户端 Cache 里的 WDB，启动服务端和客户端。

成就包 ACHV1A 也改 Patch-X(成就表)，两者改的文件不重叠，先后都可以。

## 测试(先 `.gm fly on`)
| 步骤 | 应看到 |
|---|---|
| `.tele RetailGilneas` | 加载图 → 吉尔尼斯城商人广场，地面、房屋可见，左上角中文地名 |
| `.gm fly off` 走动 | 不掉进地下，不穿墙 |
| 按 M | 吉尔尼斯城地图；缩小一级是吉尔尼斯全图；箭头位置正确 |
| 小地图 | 有图像，随走动变化 |
| 原地转 360 度、走到城墙和水边 | 场景不闪烁消失，不崩溃 |
| `.go xyz -2497 1468 17 12654`(风谷村) | 村子房屋齐全 |
| `.go xyz -1891 2322 40 12654`(暮湾镇) | 村子房屋齐全 |
| `.die` 后释放灵魂 | 在附近复活点出现，有灵魂医者，能复活 |
| 对照旧图 `.go xyz -1447 1408 36 0` | 旧图和以前一样 |

重点告诉我：哪里看不见地面或掉下去、哪里崩溃、地图箭头准不准。

## 撤销
1. 关闭客户端和服务端；执行 `06/undo_gil1a.sql`。
2. 把 `06` 里的原件按原位置放回(Patch-X 5 个表、ZC md5translate.trs、aliases_maps.csv、服务端 4 个表)。
3. 按两个“要删除的新文件.txt”删除新增文件。ZC 里新增的图片留着不影响。

## 还没做
- NPC、怪物、任务(原版数据里有 3807 个生物刷新点、478 个物体，下一批)。
- 原版剧情的场景变化(战前/战后、地震后的暮湾镇)：本包是基础场景。
- 天空光照、音乐、天气。
- 狼人建号出生点切换和狼人职业任务：按分工归 Codex，本图验收后写交接。
''' % dict(counts, table=table))
put(J(PKG, 'CHECKLIST.md'), u'''# 高版本区域移植清单 GIL1A
区域：吉尔尼斯(正式服 654)　地图编号：12654　阵营：联盟(狼人)　目标出口等级：待定　开工日期：2026-11-28
| 项 | 状态 | 证据/包 |
|---|---|---|
| Map / AreaTable / WorldMapArea 行(双端) | 候选 | 本包 |
| LiquidType | 不做(转换后只有 1、2 号水，客户端已有) | build_gil.py adt 输出 |
| 传送、地形建筑、转视角、靠近水 | 候选 | 待实测 |
| 小地图 | 候选 | 本包 |
| 天空光照、音乐 | 未做 | |
| .map / vmaps / mmaps | 候选 | 出生点高度与原版一致；13 个复活点在寻路网格且步行可达 |
| 墓地、灵魂医者、复活点 | 候选 | 本包 SQL |
| 出界缺口封堵 | 未做 | 四周为海 |
| 任务、阵营相位、过场、载具 | 未做 | 下一阶段 |
| NPC/怪物原版模型、数值、经验、金币、掉落 | 未做 | 下一阶段 |
| 建角出生点、新种族职业任务 | 未做(归 Codex) | |
| 提交 / Release | 未做 | 用户实测后 |
''')
put(J(PKG, 'memory.md'), u'# GIL1A V1\n- 2026-11-28 正式服 654 → 12654(RetailGilneas)，区域 +30000(34714 城 34755)，复活点 127000-%d。实机未测；NPC/任务未做。\n' % last)
put(J(PKG, 'tutor.md'), u'''# 移植与旧图重叠的高版本地图
1. 零售区域编号若已被本服别的地图使用，给新图用独立编号：改零售根地块的区域号做覆盖文件(Data/Retail/TwoFormsTables)，服务端地块同步。
2. 世界地图底图是“未探索”状态，要按 WorldMapOverlay 把探索区域叠上去(scripts/art.py)。
3. 打包前核对：出生点地面高度、复活点是否在寻路网格且可达(scripts/srvcheck.py、walk.py)。
''')
lines = []
for base, _, files in os.walk(PKG):
    for f in files:
        full = J(base, f)
        lines.append('%s  %s' % (sha(full), os.path.relpath(full, PKG).replace('\\', '/')))
put(J(PKG, 'SHA256SUMS.txt'), '\n'.join(sorted(lines, key=lambda s: s[66:])) + '\n')


def append(path, text):
    b = open(path, 'rb').read()
    nl = b'\r\n' if b'\r\n' in b else b'\n'
    extra = (b'' if b.endswith(b'\n') else nl) + text.encode('utf-8').replace(b'\n', nl)
    assert u'GIL1A'.encode() not in b, path
    open(path, 'ab').write(extra)
    assert open(path, 'rb').read() == b + extra


append(J(WS, u'台账_YB_XA共享文件哈希.md'), u'\n## 2026-11-28 GIL1A V1(Claude，待用户安装)\n|文件|输入|输出|\n|---|---|---|\n%s\n' % u'\n'.join(u'|%s|%s|%s|' % (n, hashlib.sha256(a).hexdigest(), hashlib.sha256(b).hexdigest()) for n, a, b in hashes))
append(J(WS, u'协作说明_并行开发.md'), u'| 2026-11-28 | Claude | GIL1A V1：高版本狼人出生地(正式服吉尔尼斯)新地图 12654，地图与服务端地面数据 | 候选(实机未测) | 客户端 Patch-X Map/AreaTable/WorldMapArea/LoadingScreens/WorldMapContinent、Patch-ZC 图与 md5translate、aliases_maps.csv、TwoFormsTables 74 个新文件；服务端 4 个 dbc、maps/vmaps/mmaps 12654；world game_graveyard 127000-%d、game_tele RetailGilneas | 现场生效版(哈希见台账 GIL1A) | 000Ascendupdate20261128/%s | 旧 Gilneas(map 0、10003)未动；出生点切换与职业任务待交 Codex；Codex 改这些表请以本包装后版本为底 |\n' % (last, NAME))
print(PKG)
print(counts)
print(table)
