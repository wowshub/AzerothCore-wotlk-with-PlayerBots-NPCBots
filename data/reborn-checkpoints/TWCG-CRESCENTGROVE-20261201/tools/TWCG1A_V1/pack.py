# -*- coding: utf-8 -*-
"""Package TWCG1A V1: Turtle WoW Crescent Grove, map stage."""
import io, os, sys, glob, shutil, struct, hashlib, pickle, collections
from PIL import Image, ImageDraw
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
exec(open(r'D:\_zsdc\tw\closure.py', encoding='utf-8').read().split("def chunks(d):")[0].replace(
    "sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)\n", ''))
sys.path.insert(0, sys.argv[1])
from tsql import table
TW = sys.argv[2]
J = os.path.join
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
W = r'D:\_zsdc\tw'
OUT = J(W, 'out')
V = r'D:\_vm\tw'
SRV = J(WS, r'beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend')
NAME = u'claudefix_20261130_阶段TWCG1A_V1_乌龟服新月林地_地图和服务端地面数据_Claude'
PKG = J(WS, '000Ascendupdate', '000Ascendupdate20261130', NAME)
assert not os.path.exists(PKG), 'package already delivered; make a new V folder'
D = {k: J(PKG, v) for k, v in dict(x=u'01_导入Patch-X.mpq_7个表', zc=u'02_导入Patch-ZC.mpq_地形世界地图加载图小地图',
                                   sv=u'03_覆盖到服务端根目录', sql=u'04_服务端_SQL', undo=u'05_撤销', pre=u'预览', scripts='scripts').items()}
sha = lambda d: hashlib.sha256(d).hexdigest()
rd = lambda p: open(p, 'rb').read()


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(data)


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='\n').write(text)


def effective(name):
    """The copy this client loads: the highest root custom patch, otherwise whatever carries it."""
    got = [(a.lower(), a, h, p) for a, h, p in arch if h is not None and B not in a and L.SFileHasFile(h, name.encode())]
    custom = sorted(g for g in got if g[0] not in ('common.mpq', 'common-2.mpq', 'expansion.mpq', 'lichking.mpq', 'patch.mpq', 'patch-2.mpq', 'patch-3.mpq'))
    pick = (custom or sorted(got))
    if not pick:
        return None, None
    _, a, h, p = pick[-1]
    return a, read(h, p, name)


hashes = []
# ---- client tables
CT = ('Map.dbc', 'AreaTable.dbc', 'WorldMapArea.dbc', 'LoadingScreens.dbc', 'MapDifficulty.dbc', 'Light.dbc', 'AreaTrigger.dbc')
for n in CT:
    a, live = effective(B.join(['DBFilesClient', n]))
    assert a == 'Patch-X.mpq', (n, a)
    old = rd(J(OUT, 'undo_client_dbc', n))
    assert live == old, n + ' changed in the client since the rows were built'
    new = rd(J(OUT, 'client_dbc', n))
    write(J(D['x'], 'DBFilesClient', n), new)
    write(J(D['undo'], u'导入Patch-X.mpq', 'DBFilesClient', n), old)
    hashes.append((u'客户端 X %s' % n, old, new))
# ---- terrain, art, loading screen, minimap
added_zc = []


def zc_file(name, data):
    a, have = effective(name)
    assert a is None, ('already in the client', name, a)
    write(J(D['zc'], name), data)
    added_zc.append(name)


for f in sorted(os.listdir(J(OUT, 'terrain', 'World', 'Maps', 'Grove'))):
    zc_file(B.join(['World', 'Maps', 'Grove', f]), rd(J(OUT, 'terrain', 'World', 'Maps', 'Grove', f)))
tiles_art = []
for i in range(1, 13):
    n = B.join(['Interface', 'WorldMap', 'CrescentGrove', 'CrescentGrove%d.blp' % i])
    d = src(n)[1]
    assert d and d[:4] == b'BLP2', n
    zc_file(n, d)
    tiles_art.append(Image.open(io.BytesIO(d)).convert('RGBA'))
ls = B.join(['Interface', 'Glues', 'LoadingScreens', 'LoadScreenTwistedbranchGrove.blp'])
lsd = src(ls)[1]
assert lsd and lsd[:4] == b'BLP2'
zc_file(ls, lsd)
trsname = B.join(['textures', 'Minimap', 'md5translate.trs'])
a, live_trs = effective(trsname)
assert a == 'Patch-ZC.mpq', a
assert b'dir: Grove\r\n' not in live_trs
dctrs = src(trsname)[1].decode('latin-1').split('\r\n')
at = dctrs.index('dir: Grove')
block = [dctrs[at]]
for line in dctrs[at + 1:]:
    if line.startswith('dir: ') or not line:
        break
    block.append(line)
mm_files = 0
for key, h in sorted({tuple(l.split('\t')) for l in block[1:]}):
    n = B.join(['textures', 'Minimap', h])
    d = src(n)[1]
    assert d and d[:4] == b'BLP2', n
    a, have = effective(n)
    if a is None:
        if J(D['zc'], n) and not os.path.exists(J(D['zc'], n)):
            zc_file(n, d)
            mm_files += 1
    else:
        assert have == d, ('different picture under the same name', n)
trs = live_trs + (b'' if live_trs.endswith(b'\n') else b'\r\n') + ('\r\n'.join(block) + '\r\n').encode('latin-1')
write(J(D['zc'], trsname), trs)
write(J(D['undo'], u'导入Patch-ZC.mpq', trsname), live_trs)
hashes.append((u'客户端 ZC md5translate.trs', live_trs, trs))
print('client files for ZC', len(added_zc) + 1, 'minimap pictures', mm_files, 'list entries', len(block) - 1)
# ---- previews
sheet = Image.new('RGBA', (1024, 768))
for i, t in enumerate(tiles_art):
    sheet.paste(t, ((i % 4) * 256, (i // 4) * 256))
opaque_outside = sum(1 for p in list(sheet.crop((1002, 0, 1024, 768)).getdata()) + list(sheet.crop((0, 668, 1002, 768)).getdata()) if p[3] > 0)
print('opaque pixels outside the shown map', opaque_outside)
shown = sheet.crop((0, 0, 1002, 668)).convert('RGB')
draw = ImageDraw.Draw(shown)
_, cr = table(J(TW, 'tw_world_creature.sql'), 'creature')
LEFT, RIGHT, TOP, BOTTOM = 1207.7, -1435.5, 883.0, -868.2
P = lambda x, y: ((LEFT - y) / (LEFT - RIGHT) * 1002, (TOP - x) / (TOP - BOTTOM) * 668)
bosses = {92107: '1', 92105: '2', 92106: '2', 92108: '3', 92109: '4', 92111: '5', 92110: '6', 92133: '7'}
for r in cr:
    if r['map'] == 802:
        u, v = P(r['position_x'], r['position_y'])
        draw.ellipse([u - 2, v - 2, u + 2, v + 2], fill=(255, 210, 60))
for r in cr:
    if r['map'] == 802 and r['id'] in bosses:
        u, v = P(r['position_x'], r['position_y'])
        draw.ellipse([u - 8, v - 8, u + 8, v + 8], fill=(220, 30, 30), outline=(255, 255, 255))
        draw.text((u - 3, v - 6), bosses[r['id']], fill=(255, 255, 255))
u, v = P(579.13, 90.7)
draw.rectangle([u - 8, v - 8, u + 8, v + 8], fill=(30, 200, 60), outline=(255, 255, 255))
os.makedirs(D['pre'])
shown.save(J(D['pre'], u'世界地图_绿=进本落点_红=首领_黄=原版怪物位置(本阶段还没刷).png'))
Image.open(io.BytesIO(lsd)).convert('RGB').resize((960, 600)).save(J(D['pre'], u'加载图.png'))
# ---- server
ST = ('Map.dbc', 'AreaTable.dbc', 'WorldMapArea.dbc', 'LoadingScreens.dbc', 'MapDifficulty.dbc')
for n in ST:
    live = rd(J(SRV, 'Data', 'dbc', n))
    old = rd(J(OUT, 'undo_server_dbc', n))
    assert live == old, 'server ' + n + ' changed since the rows were built'
    new = rd(J(OUT, 'server_dbc', n))
    write(J(D['sv'], 'Data', 'dbc', n), new)
    write(J(D['undo'], u'覆盖到服务端根目录', 'Data', 'dbc', n), old)
    hashes.append((u'服务端 %s' % n, old, new))
added = []
maps = sorted(glob.glob(J(V, 'ext', 'maps', '802*.map')))
mmaps = sorted(glob.glob(J(V, 'mm', 'mmaps', '802*')))
for group, files in (('maps', maps), ('mmaps', mmaps)):
    for p in files:
        rel = J('Data', group, os.path.basename(p))
        assert not os.path.exists(J(SRV, rel)), rel
        added.append(rel)
        write(J(D['sv'], rel), rd(p))
vm = J(V, 'run', 'vmaps')
referenced = b''.join(rd(p) for p in glob.glob(J(vm, '802*'))).lower()
same = differ = vcount = unused = 0
for f in sorted(os.listdir(vm)):
    mine = f.startswith('802')
    if not mine and not f.lower().endswith('.vmo'):
        continue
    if not mine and f[:-4].lower().encode('latin1') not in referenced:
        unused += 1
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
print('server: maps', len(maps), 'mmaps', len(mmaps), 'new vmaps', vcount, '| present identical', same, 'present different(kept)', differ, '| unused', unused)
put(J(D['undo'], u'服务端要删除的新文件.txt'), '\n'.join(a.replace(os.sep, '/') for a in added) + '\n')
put(J(D['undo'], u'Patch-ZC里要删除的新文件.txt'), '\n'.join(added_zc) + '\n')
# ---- SQL
sql = u'''-- TWCG1A V1 (2026-11-30, Claude) - candidate. Turtle WoW Crescent Grove, map 802, map stage (no monsters yet).
-- Stop worldserver, run on the WORLD database, start again. Safe to run twice.
SET NAMES utf8mb4;
SET @spawn_limit := 16777215;
SELECT COUNT(*) AS graveyard_1427_must_be_1 FROM `game_graveyard` WHERE `ID` = 1427;
DELETE FROM `instance_template` WHERE `map` = 802;
INSERT INTO `instance_template` (`map`, `parent`, `script`, `allowMount`) VALUES (802, 1, '', 0);
DELETE FROM `graveyard_zone` WHERE `GhostZone` = 16110;
INSERT INTO `graveyard_zone` (`ID`, `GhostZone`, `Faction`, `Comment`) VALUES (1427, 16110, 0, 'TWCG1A ghosts leave Crescent Grove (Ashenvale, Nightsong)');
DELETE FROM `game_tele` WHERE `name` IN ('CrescentGrove', 'CrescentGroveGate');
SELECT COALESCE(MAX(`id`), 0) INTO @t FROM `game_tele`;
INSERT INTO `game_tele` (`id`, `position_x`, `position_y`, `position_z`, `orientation`, `map`, `name`) VALUES
(@t + 1, 579.13, 90.7, 276.8, 3.4, 802, 'CrescentGrove'),
(@t + 2, 1718.8, -1268.3, 160.4, 2.4, 1, 'CrescentGroveGate');
DELETE FROM `areatrigger` WHERE `entry` IN (9402, 9403);
INSERT INTO `areatrigger` (`entry`, `map`, `x`, `y`, `z`, `radius`, `length`, `width`, `height`, `orientation`) VALUES
(9402, 1, 1707.0, -1258.9, 165.3, 4, 0, 0, 0, 0),
(9403, 802, 585.62, 96.658, 275.854, 3, 0, 0, 0, 0);
DELETE FROM `areatrigger_teleport` WHERE `ID` IN (9402, 9403);
INSERT INTO `areatrigger_teleport` (`ID`, `Name`, `target_map`, `target_position_x`, `target_position_y`, `target_position_z`, `target_orientation`) VALUES
(9402, 'Crescent Grove entrance (TWCG1A)', 802, 579.13, 90.7, 276.8, 3.4),
(9403, 'Crescent Grove exit (TWCG1A)', 1, 1718.8, -1268.3, 160.4, 5.6);
DELETE FROM `gameobject` WHERE `Comment` LIKE 'TWCG1A portal%';
DELETE FROM `gameobject_template` WHERE `entry` IN (9128610, 9128611);
INSERT INTO `gameobject_template` (`entry`, `type`, `displayId`, `name`, `size`) VALUES
(9128610, 5, 672, '新月林地 Crescent Grove', 1.0),
(9128611, 5, 672, '离开新月林地 Leave Crescent Grove', 1.0);
SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `gameobject` WHERE `guid` < @spawn_limit;
SELECT IF(@g + 2 + 10000 < @spawn_limit, 'guid base OK', 'ABORT: no guid room, do not continue') AS guid_check, @g AS gameobject_max;
INSERT INTO `gameobject` (`guid`, `id`, `map`, `spawnMask`, `phaseMask`, `position_x`, `position_y`, `position_z`, `orientation`, `rotation0`, `rotation1`, `rotation2`, `rotation3`, `spawntimesecs`, `animprogress`, `state`, `Comment`) VALUES
(@g + 1, 9128610, 1, 1, 1, 1707.0, -1258.9, 163.9, 5.6, 0, 0, 0.334988, -0.942222, 120, 255, 1, 'TWCG1A portal entrance'),
(@g + 2, 9128611, 802, 1, 1, 585.62, 96.658, 275.9, 3.9, 0, 0, 0.928960, -0.370180, 120, 255, 1, 'TWCG1A portal exit');
SELECT (SELECT COUNT(*) FROM `instance_template` WHERE `map` = 802) AS instance_must_be_1,
       (SELECT COUNT(*) FROM `graveyard_zone` WHERE `GhostZone` = 16110) AS graveyard_link_must_be_1,
       (SELECT COUNT(*) FROM `areatrigger` WHERE `entry` IN (9402, 9403)) AS triggers_must_be_2,
       (SELECT COUNT(*) FROM `areatrigger_teleport` WHERE `ID` IN (9402, 9403)) AS teleports_must_be_2,
       (SELECT COUNT(*) FROM `gameobject` WHERE `Comment` LIKE 'TWCG1A portal%') AS portals_must_be_2;
'''
put(J(D['sql'], '01_world_twcg1a_v1.sql'), sql)
put(J(D['undo'], '02_undo_world_twcg1a_v1.sql'), u'''-- TWCG1A V1 undo. Stop worldserver, run on the WORLD database.
SET NAMES utf8mb4;
DELETE FROM `gameobject` WHERE `Comment` LIKE 'TWCG1A portal%';
DELETE FROM `gameobject_template` WHERE `entry` IN (9128610, 9128611);
DELETE FROM `areatrigger_teleport` WHERE `ID` IN (9402, 9403);
DELETE FROM `areatrigger` WHERE `entry` IN (9402, 9403);
DELETE FROM `game_tele` WHERE `name` IN ('CrescentGrove', 'CrescentGroveGate');
DELETE FROM `graveyard_zone` WHERE `GhostZone` = 16110;
DELETE FROM `instance_template` WHERE `map` = 802;
''')
# ---- scripts and records
os.makedirs(D['scripts'])
for f in ('closure.py', 'build.py', 'pack.py', 'nav.py', 'walk.py', 'gate.py', 'fit.py'):
    shutil.copyfile(J(W, f), J(D['scripts'], f))
shutil.copyfile(J(sys.argv[1], 'tsql.py'), J(D['scripts'], 'tsql.py'))
cnt = collections.Counter()
for r in cr:
    if r['map'] == 802:
        cnt[r['id']] += 1
put(J(PKG, 'README_覆盖与测试说明.md'), u'''# TWCG1A V1：乌龟服新月林地(5 人本)——地图阶段

状态：**候选**，只做过离线检查，**实机未测**。本阶段只有地图、进出口和服务端地面数据，**副本里还没有怪物**。地图验收后做第二阶段(怪物、首领、掉落、任务)。

## 来源
| 内容 | 来源 |
|---|---|
| 地形、世界地图、小地图、加载图 | 你给的 DarkChaos-255 Release 0.2 客户端补丁(patch-4、patch-5)，原始内容是乌龟服 |
| 进出口坐标、怪物位置(下一阶段) | tortoise-wow 公开服务端数据(AGPL-3.0) |
| 地图号 | 用乌龟服原号 802；区域号改为 16110(新月林地)、16111(邪藤伤痕)，因为原号在我们客户端里已被占用 |

乌龟服和暴雪素材只放本地使用，不进公开仓库。

## 离线核对结果
- 地图引用的模型、建筑、贴图(%(deps)d 个)客户端里已经全有，只需要导入地形和地图界面文件。
- 乌龟服数据库里该副本的 459 个怪物位置落在这套地形上：与地面高度差中位数 0.00，420 个在 1.5 码内。
- 服务端寻路：从进本落点能走到全部 459 个位置，包括各首领(最远约 1700 码)。
- 外面入口：从灰谷夜歌林地墓地到传送门寻路可达(约 1000 码)。

## 安装
1. 停 worldserver，关客户端和打开着补丁的 MPQ 编辑器。
2. `01` 里的 `DBFilesClient` 导入 `Data/Patch-X.mpq`(7 个表，覆盖同名)。
3. `02` 里的 `World`、`Interface`、`textures` 三个目录导入 `Data/Patch-ZC.mpq`。
4. `03` 里的 `Data` 覆盖到服务端根目录。
5. world 库执行 `04_服务端_SQL/01_world_twcg1a_v1.sql`。最后一行应为 1、1、2、2、2；开头墓地检查应为 1，guid 检查应为 OK。
6. 启动服务端和客户端。

覆盖前核对见文末哈希表：导入前的文件和“输入”不一致就先别覆盖，告诉我。

## 测试
| 步骤 | 应看到 |
|---|---|
| `.tele CrescentGroveGate`，走进旁边的传送门 | 出现新月林地加载图，进入副本 |
| 进本后看周围 | 暗夜精灵遗迹和林地，地面不掉落，小地图和 M 地图正常 |
| 沿路走到月亮井、熊怪营地、萨特营地、最西边遗迹(见预览图) | 不卡住、不掉下去、没有缺块或黑洞 |
| 走回进本处的传送门 | 回到灰谷入口旁 |
| 在副本里 `.die`，释放灵魂 | 到灰谷墓地，跑回传送门能进本复活 |

请重点告诉我：**入口位置合不合适**(乌龟服改过灰谷这块地形，我们没有改，传送门放在原位置旁边的平地上)，光照颜色是否正常(原包没带光照，我用的是灰谷森林的)。

## 撤销
客户端把 `05_撤销` 里的表和 `md5translate.trs` 导回原补丁，并删除清单里的新文件；服务端覆盖回原表、按清单删新文件、执行撤销 SQL。

## 哈希(SHA256 前 16 位)
|文件|输入|输出|
|---|---|---|
%(rows)s

## 未做
怪物、首领技能、掉落、经验金币、任务、进本等级限制(乌龟服为 32 级)、副本查找器。
''' % dict(deps=sum(1 for v in pickle.load(open(J(W, 'closure823.pkl'), 'rb'))['res'].values() if v['kind'] != 'map'),
           rows=u'\n'.join(u'|%s|%s|%s|' % (n, sha(a)[:16], sha(b)[:16]) for n, a, b in hashes)))
put(J(PKG, 'CHECKLIST.md'), u'''# 副本移植清单：新月林地(乌龟服) 地图号 802　2026-11-30
状态：未做 / 不做 / 候选 / 用户实测通过。

| 项 | 状态 | 说明 |
|---|---|---|
| Map / MapDifficulty / AreaTable 双端 | 候选 | 802；16110/16111；探索位 3003/3004 双端空闲 |
| LiquidType | 不做 | 3.3.5 原生地形，沿用原版液体 |
| 建筑缩放、antiportal、室内拆分分块 | 不做 | 原生 3.3.5 资源(原版暗夜精灵遗迹建筑) |
| maps / vmaps / mmaps | 候选 | 同一批地形；碰撞模型取客户端实际加载版本 |
| 世界地图、小地图、加载图 | 候选 | 来自原包 |
| 光照 | 候选 | 原包无光照行，复制灰谷森林光照 |
| 进出：传送门、触发区、墓地 | 候选 | 实机未测 |
| 目视走查 | 未做 | 需要用户 |
| 怪物与首领、掉落、任务、查找器 | 未做 | 第二阶段 |
''')
put(J(PKG, 'memory.md'), u'''# TWCG1A V1
- 2026-11-30 乌龟服新月林地地图阶段。地图号 802，区域 16110/16111，LoadingScreens 641，WorldMapArea 1265，MapDifficulty 9344，AreaTrigger 9402/9403，物体 9128610/9128611。
- 地形源 DarkChaos-255 Release 0.2 patch-4(目录 Grove)；怪物数据源 tortoise-wow(AGPL-3.0) 地图 802，459 刷新点与地形吻合、寻路全可达。
- 实机未测。
''')
lines = []
for base, _, fs in os.walk(PKG):
    for f in fs:
        full = J(base, f)
        lines.append('%s  %s' % (sha(rd(full)), os.path.relpath(full, PKG).replace('\\', '/')))
put(J(PKG, 'SHA256SUMS.txt'), '\n'.join(sorted(lines, key=lambda s: s[66:])) + '\n')


def append(path, lines_, tag):
    d = rd(path)
    assert d.strip() and tag.encode() not in d, path
    nl = b'\r\n' if d.count(b'\r\n') > d.count(b'\n') // 2 else b'\n'
    open(path, 'wb').write(d + (b'' if d.endswith(b'\n') else nl) + nl.join(x.encode('utf-8') for x in lines_) + nl)


row = (u'| 2026-11-30 | Claude | TWCG1A V1：乌龟服新月林地地图阶段(地图 802，区域 16110/16111) | 候选(实机未测) | 客户端 Patch-X 7 表(Map/AreaTable/WorldMapArea/LoadingScreens/MapDifficulty/Light/AreaTrigger)、Patch-ZC 地形与 md5translate；服务端 5 表、maps/vmaps/mmaps 802、world SQL(areatrigger 9402/9403、物体 9128610/11) '
       u'| 现场=ZEPHQ1A/ZEPHMM1A 之后的表；寻路与高度离线核对 | 000Ascendupdate/000Ascendupdate20261130/%s | 之后改这些表请以本包输出为底；乌龟服素材不入公开仓库 |') % NAME
assert row.count(u' | ') == 7
append(J(WS, u'协作说明_并行开发.md'), [row], 'TWCG1A V1')
append(J(WS, u'台账_YB_XA共享文件哈希.md'), [u'', u'## 2026-11-30 TWCG1A V1(Claude，待用户安装)', u'|文件|输入|输出|', u'|---|---|---|'] +
       [u'|%s|%s|%s|' % (n, sha(a), sha(b)) for n, a, b in hashes], 'TWCG1A V1')
print(PKG)
for n, a, b in hashes:
    print(' ', n, sha(a)[:16], '->', sha(b)[:16])
total = sum(os.path.getsize(J(p, f)) for p, _, fs in os.walk(PKG) for f in fs)
print('package MB %.1f files %d' % (total / 1048576, len(lines) + 1))
