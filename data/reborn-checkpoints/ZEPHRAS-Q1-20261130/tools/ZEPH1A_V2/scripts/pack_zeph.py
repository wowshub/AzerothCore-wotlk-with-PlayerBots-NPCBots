# -*- coding: utf-8 -*-
"""Package ZEPH1A V1: new map 12991 (WoW Forever Zephras Isle): client tables, art, overlay, slim cache,
server data, SQL, undo, records."""
import io, os, sys, glob, shutil, struct, hashlib, pickle, collections

exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])
J = os.path.join
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
F = r'D:\_zsdc\forever'
OUT = J(F, 'out')
CLIENT = u'C:\\000ref\\WarcraftXL试装_client'
SRV = J(WS, r'beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend')
NAME = u'claudefix_20261129_阶段ZEPH1A_V1_无限服泽风岛_地图和服务端地面数据_Claude'
PKG = J(WS, '000Ascendupdate', '000Ascendupdate20261129', NAME)
MID, ZONE, DIR, WDT = 12991, 56593, 'ZephrasIsle', 7198644
BUILD = 'c9fa1a64b0170829cc5c5c98c71025c3'
assert not os.path.exists(PKG), 'package already delivered; make a new V folder'
D = {k: J(PKG, v) for k, v in dict(x=u'01_导入Patch-X.mpq_6个表', zc=u'02_导入Patch-ZC.mpq_世界地图加载图小地图', cl=u'03_覆盖到客户端根目录',
                                   sv=u'04_覆盖到服务端根目录', sql=u'05_服务端_SQL', undo=u'06_撤销', slim=u'07_瘦身缓存_覆盖到客户端根目录',
                                   scripts='scripts', pre=u'预览').items()}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def rd(p):
    return open(p, 'rb').read()


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(data)


def put(path, text, nl='\n'):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline=nl).write(text)


hashes = []
# ---- client tables
CT = ('Map.dbc', 'AreaTable.dbc', 'WorldMapArea.dbc', 'LoadingScreens.dbc', 'MapDifficulty.dbc', 'WorldMapContinent.dbc')
for n in CT:
    live = dict(carriers('DBFilesClient' + B + n))['Patch-X.mpq']
    old = rd(J(OUT, 'undo_client_X', 'DBFilesClient', n))
    assert live == old, n + ' changed in the client since the rows were built'
    new = rd(J(OUT, 'client_X', 'DBFilesClient', n))
    write(J(D['x'], 'DBFilesClient', n), new)
    write(J(D['undo'], u'导入Patch-X.mpq', 'DBFilesClient', n), old)
    hashes.append((u'客户端 X %s' % n, old, new))
# ---- art + minimap list
art = J(OUT, 'art')
nart = 0
for dp, _dn, fn in os.walk(art):
    for f in fn:
        rel = os.path.relpath(J(dp, f), art)
        assert not carriers(rel), 'already in the client: ' + rel
        write(J(D['zc'], rel), rd(J(dp, f)))
        nart += 1
trsname = B.join(['textures', 'Minimap', 'md5translate.trs'])
c = carriers(trsname)
zc = dict(c)['Patch-ZC.mpq']
later = [a for a, _ in c if a.lower().startswith('patch-') and a.lower() > 'patch-zc.mpq']
assert not later and ('dir: ' + DIR).encode() not in zc, later
trs = zc + (b'' if zc.endswith(b'\n') else b'\r\n') + rd(J(OUT, 'md5translate_add.trs'))
write(J(D['zc'], trsname), trs)
write(J(D['undo'], u'导入Patch-ZC.mpq', trsname), zc)
hashes.append((u'客户端 ZC md5translate.trs', zc, trs))
# ---- retail overlay + alias
live_tables = J(CLIENT, 'Data', 'Retail', 'TwoFormsTables')
new_overlay = sorted(os.listdir(J(OUT, 'overlay')))
clash = [f for f in new_overlay if os.path.exists(J(live_tables, f))]
assert not clash, clash[:10]
for f in new_overlay:
    write(J(D['cl'], 'Data', 'Retail', 'TwoFormsTables', f), rd(J(OUT, 'overlay', f)))
al = rd(J(CLIENT, 'Data', 'Retail', 'aliases_maps.csv'))
assert str(WDT).encode() + b';' not in al and DIR.encode() not in al
al2 = al + (b'' if al.endswith(b'\n') else b'\r\n') + (u'%d;World\\Maps\\%s\\%s.wdt' % (WDT, DIR, DIR)).encode() + b'\r\n'
write(J(D['cl'], 'Data', 'Retail', 'aliases_maps.csv'), al2)
write(J(D['undo'], u'覆盖到客户端根目录', 'Data', 'Retail', 'aliases_maps.csv'), al)
hashes.append((u'客户端 aliases_maps.csv', al, al2))
# ---- slim cache
REL = J('Data', 'Retail', 'CdnCache', 'wow-' + BUILD, '2', 'strict')
cache = J(OUT, 'slim', 'CdnCache', 'wow-' + BUILD, '2', 'strict')
slim = sorted(f for f in os.listdir(cache) if f.startswith('id-') and f.endswith('.bin'))
slim_new = [f for f in slim if not os.path.exists(J(CLIENT, REL, f))]
for f in slim:
    write(J(D['slim'], REL, f), rd(J(cache, f)))
slim_mb = sum(os.path.getsize(J(cache, f)) for f in slim) // 1048576
put(J(D['undo'], u'瘦身缓存新增文件清单.txt'), '\n'.join(J(REL, f).replace(os.sep, '/') for f in slim_new) + '\n')
# ---- server
for n in CT[:-1]:
    live = rd(J(SRV, 'Data', 'dbc', n))
    old = rd(J(OUT, 'undo_server_dbc', n))
    assert live == old, 'server ' + n + ' changed since the rows were built'
    new = rd(J(OUT, 'server_dbc', n))
    write(J(D['sv'], 'Data', 'dbc', n), new)
    write(J(D['undo'], u'覆盖到服务端根目录', 'Data', 'dbc', n), old)
    hashes.append((u'服务端 %s' % n, old, new))
added = []
maps = sorted(glob.glob(J(F, 'work', 'srv', 'ext', 'maps', '%d*.map' % MID)))
mmaps = sorted(glob.glob(r'D:\_vm\zeph\mm\mmaps\%d*' % MID))
for group, files in (('maps', maps), ('mmaps', mmaps)):
    for p in files:
        rel = J('Data', group, os.path.basename(p))
        assert not os.path.exists(J(SRV, rel)), rel
        added.append(rel)
        write(J(D['sv'], rel), rd(p))
vm = r'D:\_vm\zeph\run\vmaps'
same = differ = vcount = 0
referenced = b''.join(rd(p) for p in glob.glob(J(vm, '%d*' % MID))).lower()
unused = []
for f in sorted(os.listdir(vm)):
    mine = f.startswith('%d' % MID)
    if not mine and not f.lower().endswith('.vmo'):
        continue
    if not mine and f[:-4].lower().encode('latin1') not in referenced:
        unused.append(f)
        continue
    rel = J('Data', 'vmaps', f)
    data = rd(J(vm, f))
    if os.path.exists(J(SRV, rel)):
        assert not mine, rel
        if rd(J(SRV, rel)) == data:
            same += 1
        else:
            differ += 1
        continue
    added.append(rel)
    write(J(D['sv'], rel), data)
    vcount += 1
print('server files: maps', len(maps), 'mmaps', len(mmaps), 'vmaps new', vcount, '| already there: identical', same, 'different (kept the server copy)', differ, '| unused left out', len(unused))
put(J(D['undo'], u'服务端要删除的新文件.txt'), '\n'.join(a.replace(os.sep, '/') for a in added) + '\n')
put(J(D['undo'], u'客户端要删除的新文件.txt'), '\n'.join('Data/Retail/TwoFormsTables/' + f for f in new_overlay) + '\n')

# ---- SQL
Q = pickle.load(open(J(F, 'work', 'zephras_sql.pkl'), 'rb'))
safe = {r['id']: r for r in Q['world_safe_locs'] if r['_file'] == 'world.sql'}
G0 = 127100
order = [('11031', u'出生村'), ('10912', u'北岛西路'), ('11033', u'中部'), ('11032', u'南部')]
gy, links = [], []
for i, (k, zh) in enumerate(order):
    s = safe[k]
    gid = G0 + i
    note = u'泽风岛·%s (ZEPH1A)' % zh
    gy.append(u"(%d, %d, %.2f, %.2f, %.2f, '%s')" % (gid, MID, float(s['locx']), float(s['locy']), float(s['locz']), note))
    links.append(u"(%d, %d, 0, '%s')" % (gid, ZONE, note))
healers = sorted({(round(float(r['position_x']), 2), round(float(r['position_y']), 2), round(float(r['position_z']), 2), round(float(r.get('orientation') or 0), 4))
                  for r in Q['creature'] if r['id'] == '6491' and r['_file'] == 'world.sql'})
assert len(healers) == 4, healers
rows = [u"(@g + %d, 6491, %d, 1, 1, 0, %.2f, %.2f, %.2f, %.4f, 30, 0, 0, 'ZEPH1A healer')" % ((n + 1, MID) + h) for n, h in enumerate(healers)]
START = (4098.12, 1849.69, 975.55, 2.527)
SOUTH = (2264.0, 771.375, 678.0, 0.0)
teles = [('ZephrasIsle', START), ('ZephrasSouth', SOUTH)]
last = G0 + len(order) - 1
par = dict(g0=G0, g1=last, map=MID, gy=u',\n'.join(gy), links=u',\n'.join(links), healers=u',\n'.join(rows), nh=len(rows), ng=len(gy), nl=len(links))
tele_sql = u''.join(u'SELECT COALESCE(MAX(`id`), 0) + 1 INTO @t FROM `game_tele`;\n'
                    u"INSERT INTO `game_tele` (`id`, `position_x`, `position_y`, `position_z`, `orientation`, `map`, `name`) VALUES (@t, %.2f, %.2f, %.2f, %.4f, %d, '%s');\n"
                    % (p + (MID, name)) for name, p in teles)
sql = u'''-- ZEPH1A V1 (Claude) - 新地图 12991(无限服泽风岛)：复活点、灵魂医者、传送名。停 worldserver，在 acore_world 执行，再启动。可重复执行。
SET NAMES utf8mb4;
SET @spawn_limit := 16777215;
-- 执行前：第一个应为 1；第二个应为 0(不为 0 表示编号被别人占用，停下告诉我)
SELECT COUNT(*) AS healer_template_must_be_1 FROM `creature_template` WHERE `entry` = 6491;
SELECT COUNT(*) AS foreign_graveyards_must_be_0 FROM `game_graveyard` WHERE `ID` BETWEEN %(g0)d AND %(g1)d AND `Comment` NOT LIKE '%%(ZEPH1A)';
DELETE FROM `creature` WHERE `map` = %(map)d AND `Comment` = 'ZEPH1A healer';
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
DELETE FROM `game_tele` WHERE `name` IN ('ZephrasIsle', 'ZephrasSouth');
''' % par + tele_sql + u'''SELECT (SELECT COUNT(*) FROM `game_graveyard` WHERE `ID` BETWEEN %(g0)d AND %(g1)d AND `Map` = %(map)d) AS graveyards_must_be_%(ng)d,
       (SELECT COUNT(*) FROM `graveyard_zone` WHERE `ID` BETWEEN %(g0)d AND %(g1)d) AS zone_links_must_be_%(nl)d,
       (SELECT COUNT(*) FROM `creature` WHERE `map` = %(map)d AND `Comment` = 'ZEPH1A healer') AS healers_must_be_%(nh)d,
       (SELECT COUNT(*) FROM `game_tele` WHERE `name` IN ('ZephrasIsle', 'ZephrasSouth')) AS tele_must_be_2;
''' % par
put(J(D['sql'], 'world_zeph1a_v1.sql'), sql)
put(J(D['undo'], 'undo_zeph1a.sql'), u'''-- 撤销 ZEPH1A (acore_world，停服执行)
DELETE FROM `creature` WHERE `map` = %(map)d AND `Comment` = 'ZEPH1A healer';
DELETE FROM `graveyard_zone` WHERE `ID` BETWEEN %(g0)d AND %(g1)d;
DELETE FROM `game_graveyard` WHERE `ID` BETWEEN %(g0)d AND %(g1)d AND `Map` = %(map)d;
DELETE FROM `game_tele` WHERE `name` IN ('ZephrasIsle', 'ZephrasSouth');
''' % par)
# ---- previews, scripts
os.makedirs(D['pre'])
for f in ('preview_worldmap.png', 'preview_loadingWide.png', 'preview_minimap.png', 'zephras_height.png'):
    shutil.copyfile(J(F, 'work', f), J(D['pre'], f))
os.makedirs(D['scripts'])
for f in ('closure.py', 'validate.py', 'survey.py', 'scale_zeph.py', 'build_zeph.py', 'rows_zeph.py', 'stage_zeph.py', 'art_zeph.py', 'terrain.py',
          'revive.py', 'check_zeph.py', 'slim_zeph.py', 'pack_zeph.py', 'db2.py'):
    shutil.copyfile(J(F, f), J(D['scripts'], f))
shutil.copyfile(J(F, 'tool', 'fprobe.cpp'), J(D['scripts'], 'fprobe.cpp'))
sql_ok = dict(par, ov=len(new_overlay), nart=nart + 1, vm=vcount, maps=len(maps), mmaps=len(mmaps), slim=len(slim), slim_mb=slim_mb, slim_new=len(slim_new))
sql_ok['ovmb'] = sum(os.path.getsize(J(OUT, 'overlay', f)) for f in new_overlay) // 1048576
sql_ok['table'] = u'\n'.join(u'|%s|%s|%s|' % (n, sha(a)[:16], sha(b)[:16]) for n, a, b in hashes)

put(J(PKG, u'README_覆盖与测试说明.md'), u'''# ZEPH1A V1：无限服泽风岛(天裔出生岛) 新地图 12991

状态：候选。离线检查通过，**实机未测**。本包只做地图和服务端地面数据：**还没有 NPC、怪物和任务**。天裔种族本身不在本包(种族归 Codex)。
素材来源：你本机的无限服客户端 1.60.1.70205；复活点坐标来自本机的无限服服务端数据。不需要重编任何程序，也不需要新增客户端设置文件。

## 内容
| 部分 | 内容 |
|---|---|
| 地图 | 无限服 2991 号图的 72 个地块：地形、水面、建筑、装饰 |
| 区域名 | 24 个中文区域，使用独立编号(原编号 +40000) |
| 世界地图 | 原版泽风岛地图(原图是正方形，两侧补了过渡底色)、加载图、小地图 72 块 |
| 画面修复 | 10 处带缩放的建筑做了缩放版(不修会缺块、穿插) |
| 客户端文件 | %(ov)d 个(约 %(ovmb)d MB)放进 Data/Retail/TwoFormsTables：现在的 12.1 客户端里没有的部分 |
| 瘦身缓存 | %(slim)d 个(约 %(slim_mb)d MB)：地图还要从 12.1 客户端读的部分，供没装 D:\\wow12 的电脑使用 |
| 服务端 | 地面 %(maps)d、建筑碰撞 %(vm)d 个新文件、寻路 %(mmaps)d |
| 复活 | 原版复活点 %(ng)d 个、灵魂医者 %(nh)d 个，传送名 ZephrasIsle、ZephrasSouth |

## 覆盖前核对(哈希开头不一致就先别导入，告诉我)
|文件|导入前应为|导入后|
|---|---|---|
%(table)s

## 安装(你操作)
1. 关闭客户端、worldserver、MPQ 编辑器。
2. `01` 的 `DBFilesClient` 导入 `Data/Patch-X.mpq`。
3. `02` 里的 `Interface` 和 `textures` 两个文件夹导入 `Data/Patch-ZC.mpq`(共 %(nart)d 个文件)。提示文件数量上限时先在编辑器里扩大。保存并关闭编辑器。
4. `03` 的 `Data` 覆盖到客户端根目录。
5. `07` 的 `Data` 覆盖到客户端根目录(本机装了 12.x 的话这步可以跳过，只有拷贝客户端给别的电脑才需要)。
6. `04` 的内容覆盖到服务端根目录(Data/dbc、maps、vmaps、mmaps)。
7. 对 acore_world 执行 `05` 的 SQL，最后一行读回应为 %(ng)d、%(nl)d、%(nh)d、2。
8. 删客户端 Cache 里的 WDB，启动服务端和客户端。

## 测试(先 `.gm fly on`)
| 步骤 | 应看到 |
|---|---|
| `.tele ZephrasIsle` | 加载图 → 岛北端出生村，地面和房屋可见，左上角中文地名 |
| `.gm fly off` 走动 | 不掉进地下，不穿墙 |
| 按 M | 泽风岛地图，箭头位置和实际一致 |
| 小地图 | 有图像，随走动变化 |
| 原地转 360 度、靠近水边 | 场景不闪烁消失，不崩溃 |
| `.go xyz 3354 1839 828 12991` | 中部旅店一带建筑齐全 |
| `.tele ZephrasSouth` | 南部村子建筑齐全 |
| `.go xyz 3290 1151 760 12991` | 灵魂医者和复活点 |
| 往岛边缘走 | 记下掉下去时的情况 |
| `.die` 后释放灵魂 | 在附近复活点出现，有灵魂医者，能复活 |

重点告诉我：哪里缺模型或贴图(绿块、方块、隐形)、哪里掉下去、哪里崩溃、地图箭头准不准、天空和光线看起来怎么样。

## 撤销
1. 关闭客户端和服务端；执行 `06/undo_zeph1a.sql`。
2. 把 `06` 里的原件按原位置放回(Patch-X 6 个表、ZC md5translate.trs、aliases_maps.csv、服务端 5 个表)。
3. 按两个“要删除的新文件.txt”和“瘦身缓存新增文件清单.txt”删除新增文件。ZC 里新增的图片留着不影响。

## 离线检查结果
- 地图用到的 2852 个文件全部读出；客户端同款读取代码打开地块、建筑及分组、模型、贴图 1687 项，0 失败。
- 让读取程序找不到 12.x 客户端、只用本包文件，同样 1687 项全部打开。
- 原版数据里的 2618 个生物点：2311 个落在寻路网格上、104 个落在地面上，其余 203 个多数高于地面(原因未逐个核对)。
- 4 个复活点从出生村步行可达。

## 已知和还没做
- NPC、怪物、任务、掉落、职业训练师(原版数据约 2600 个生物点，下一批)。
- 天空光照、音乐、天气：没有做，进图看到的是默认效果。
- 世界地图两侧是补出来的底色；没有“探索后点亮”的分层。
- 岛外是低处的平地或空洞，掉出岛外的处理没有做。
- 101 个和 12.1 客户端同编号但内容不同的文件沿用 12.1 的版本(覆盖会连带影响其他地图)；如果某个装饰看起来和原版不一样，告诉我位置。
''' % sql_ok)
put(J(PKG, 'CHECKLIST.md'), u'''# 高版本区域移植清单 ZEPH1A
区域：泽风岛(无限服 2991)　地图编号：12991　阵营：中立(天裔 95/96)　目标出口等级：待定　开工日期：2026-11-29
| 项 | 状态 | 证据/包 |
|---|---|---|
| Map / AreaTable / WorldMapArea / MapDifficulty 行(双端) | 候选 | 本包 |
| LiquidType | 不做(转换后只有 1 号水，客户端已有) | 转换后地块统计 |
| 传送、地形建筑、转视角、靠近水 | 候选 | 待实测 |
| 建筑缩放 / 遮挡体块 / 室内拆分 | 缩放已做(10 处)；遮挡体块 0、拆分分块 0 | survey.py |
| 小地图、世界地图、加载图 | 候选 | 本包 |
| 天空光照、音乐 | 未做 | |
| .map / vmaps / mmaps | 候选 | check_zeph.py |
| 墓地、灵魂医者、复活点 | 候选 | 本包 SQL |
| 出界缺口封堵 | 未做 | |
| 任务、阵营相位、过场、载具 | 未做 | 下一阶段 |
| NPC/怪物原版模型、数值、经验、金币、掉落、训练师 | 未做 | 下一阶段(同批做) |
| 天裔种族、建角出生点、职业任务 | 未做(归 Codex) | |
| 提交 / Release | 未做 | 用户实测后；素材和地面数据不进公开仓库 |
''')
put(J(PKG, 'memory.md'), u'# ZEPH1A V1\n- 2026-11-29 无限服 2991 → 12991(ZephrasIsle)，区域 +40000(主区 56593)，复活点 127100-127103。无限服文件走 TwoFormsTables overlay，未改引擎。实机未测；NPC/任务未做。\n- 当前天裔出生点(无限服 10_05 嗅探版)：4098.12, 1849.69, 975.55。\n')
lines = []
for base_, _, fs in os.walk(PKG):
    for f in fs:
        full = J(base_, f)
        rel = os.path.relpath(full, PKG).replace('\\', '/')
        lines.append('%s  %s' % (sha(rd(full)), rel))
put(J(PKG, 'SHA256SUMS.txt'), '\n'.join(sorted(lines, key=lambda s: s[66:])) + '\n')
pickle.dump([(n, sha(a), sha(b)) for n, a, b in hashes], open(J(OUT, 'hashes.pkl'), 'wb'))
print('package', PKG)
print('files', len(lines), 'overlay', len(new_overlay), 'art', nart + 1, 'slim', len(slim), 'new to client', len(slim_new), 'healers', len(rows))
for n, a, b in hashes:
    print(n, sha(a)[:16], '->', sha(b)[:16])
