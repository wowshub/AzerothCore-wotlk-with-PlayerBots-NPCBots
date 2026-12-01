# -*- coding: utf-8 -*-
"""TWCG1A V3 package: Turtle's cave entrance grafted into Ashenvale, portal at Turtle's own coordinates."""
import io, os, sys, struct, math, glob, hashlib, shutil

exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])
J = os.path.join
WS = u'D:\\000rebornWOW\\000RebornWOWHighForkPRO'
SRV = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend'
DAY = J(WS, u'000Ascendupdate', u'000Ascendupdate20261130')
V1 = J(DAY, u'claudefix_20261130_阶段TWCG1A_V1_乌龟服新月林地_地图和服务端地面数据_Claude')
PKG = J(DAY, u'claudefix_20261130_阶段TWCG1A_V3_新月林地洞穴入口_导入Patch-Y和X_覆盖服务端_Claude')
assert not os.path.exists(PKG), 'package exists, never rewrite a delivered one'
W = r'D:\_vm\tw3'
ADT = B.join(['World', 'Maps', 'Kalimdor', 'Kalimdor_34_28.adt'])
# Turtle's own entrance data (tortoise-wow areatrigger 5004 / 5012, gameobject 112911)
GATE = (1689.78, -1272.15, 161.678)
RADIUS = 3.5
O, R2, R3 = 2.96471, 0.996092, 0.088326
OUTSIDE = (1722.0, -1272.6, 161.6)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def rb(p):
    return open(p, 'rb').read()


def put(rel, data):
    q = J(PKG, rel)
    os.makedirs(os.path.dirname(q), exist_ok=True)
    assert not os.path.exists(q), q
    open(q, 'wb').write(data)


# ---- client terrain
have = dict(carriers(ADT))
assert set(have) == {'common-2.MPQ', 'Patch-Y.mpq', 'patch.MPQ'}, list(have)
old_adt = have['Patch-Y.mpq']
new_adt = rb(r'D:\_zsdc\tw\out3\Kalimdor_34_28.adt')
assert rb(r'D:\_zsdc\tw\out3\Kalimdor_34_28.adt.base') == old_adt, 'live tile changed since the graft'
# ---- client trigger table
tables = dict(carriers('DBFilesClient' + B + 'AreaTrigger.dbc'))
old_dbc = tables['Patch-X.mpq']
assert sha(old_dbc)[:16] in ('690602201dc9794f', '8ada36826c2189fe'), 'live trigger table is neither V1 nor V2'
_, n, nf, rs, ss = struct.unpack_from('<4s4I', old_dbc)
new_dbc = bytearray(old_dbc)
hit = 0
for i in range(n):
    off = 20 + i * rs
    if struct.unpack_from('<I', old_dbc, off)[0] == 9402:
        struct.pack_into('<4f', new_dbc, off + 8, GATE[0], GATE[1], GATE[2], RADIUS)
        hit += 1
new_dbc = bytes(new_dbc)
assert hit == 1 and sum(old_dbc[20 + i * rs:20 + (i + 1) * rs] != new_dbc[20 + i * rs:20 + (i + 1) * rs] for i in range(n)) == 1

# ---- server files: (relative path under Data, new bytes, current server bytes)
server = [(J('maps', '0012834.map'), rb(J(W, 'out', '0012834.map')), rb(J(SRV, 'Data', 'maps', '0012834.map'))),
          (J('mmaps', '0012834.mmtile'), rb(J(W, 'mmnew', 'mmaps', '0012834.mmtile')), rb(J(SRV, 'Data', 'mmaps', '0012834.mmtile')))]
for p in sorted(glob.glob(J(W, 'final', 'vmaps', '001*'))):
    f = os.path.basename(p)
    a, b = rb(p), rb(J(SRV, 'Data', 'vmaps', f))
    if a != b:
        server.append((J('vmaps', f), a, b))
assert len(server) == 2 + 728, len(server)

put(J(u'01_导入Patch-Y.mpq_入口地形1个文件', ADT), new_adt)
put(J(u'02_导入Patch-X.mpq_1个表', 'DBFilesClient', 'AreaTrigger.dbc'), new_dbc)
put(J(u'05_撤销', u'导入Patch-Y.mpq', ADT), old_adt)
put(J(u'05_撤销', u'导入Patch-X.mpq', 'DBFilesClient', 'AreaTrigger.dbc'), old_dbc)
for rel, a, b in server:
    put(J(u'03_覆盖到服务端根目录', 'Data', rel), a)
    put(J(u'05_撤销', u'覆盖到服务端根目录', 'Data', rel), b)

# ---- SQL: the V1 file with the new coordinates, so it is complete even if an earlier run did not take
v1 = rb(J(V1, u'04_服务端_SQL', '01_world_twcg1a_v1.sql')).decode('utf-8')
swaps = [
    ("-- TWCG1A V1 (2026-11-30, Claude) - candidate. Turtle WoW Crescent Grove, map 802, map stage (no monsters yet).",
     "-- TWCG1A V3 (2026-11-30, Claude) - candidate. Complete SQL for Crescent Grove, entrance inside Turtle's cave. Replaces V1/V2 SQL."),
    ("(@t + 2, 1718.8, -1268.3, 160.4, 2.4, 1, 'CrescentGroveGate');",
     "(@t + 2, %s, %s, %s, 3.14, 1, 'CrescentGroveGate');" % OUTSIDE),
    ("(9402, 1, 1707.0, -1258.9, 165.3, 4, 0, 0, 0, 0),", "(9402, 1, %s, %s, %s, %s, 0, 0, 0, 0)," % (GATE + (RADIUS,))),
    ("(9402, 'Crescent Grove entrance (TWCG1A)', 802,", "(9402, 'Crescent Grove entrance (TWCG1A)', 802,"),
    ("(9403, 'Crescent Grove exit (TWCG1A)', 1, 1718.8, -1268.3, 160.4, 5.6);",
     "(9403, 'Crescent Grove exit (TWCG1A)', 1, %s, %s, %s, 5.8);" % OUTSIDE),
    ("(@g + 1, 9128610, 1, 1, 1, 1707.0, -1258.9, 163.9, 5.6, 0, 0, 0.334988, -0.942222,",
     "(@g + 1, 9128610, 1, 1, 1, %s, %s, %s, %s, 0, 0, %s, %s," % (GATE + (O, R2, R3))),
]
sql = v1
for a, b in swaps:
    assert sql.count(a) == 1, a
    sql = sql.replace(a, b)
put(J(u'04_服务端_SQL', '01_world_twcg1a_v3.sql'), sql.encode('utf-8'))
undo = v1.replace("-- TWCG1A V1 (2026-11-30, Claude) - candidate. Turtle WoW Crescent Grove, map 802, map stage (no monsters yet).",
                  "-- TWCG1A V3 undo: back to the V1 rows. Run the V2 SQL afterwards if you want the V2 entrance position.")
put(J(u'05_撤销', '02_undo_world_twcg1a_v3.sql'), undo.encode('utf-8'))

hashes = [(u'客户端 Y Kalimdor_34_28.adt', old_adt, new_adt), (u'客户端 X AreaTrigger.dbc', old_dbc, new_dbc),
          (u'服务端 maps/0012834.map', server[0][2], server[0][1]), (u'服务端 mmaps/0012834.mmtile', server[1][2], server[1][1])]
tree = [s for s in server if s[0].endswith('001.vmtree')][0]
hashes.append((u'服务端 vmaps/001.vmtree', tree[2], tree[1]))
tiles = sum(1 for s in server if s[0].endswith('.vmtile'))
readme = u"""# TWCG1A V3：新月林地入口(乌龟服的洞穴入口)

状态：**候选**，只做过离线检查，实机未测。**要先装过 V1**；装没装 V2 都可以。

## 原因
乌龟服在灰谷这个位置挖过一个洞：改了 8 个地块的地形、开了地洞、放了一座蘑菇洞穴建筑，两边插火把和暗夜精灵警示图腾，传送门在洞里。
我们的灰谷是原版地形，那个位置在山体里，所以 V1、V2 只能把门放在洞外的树边，这个做法不对。

## 改动
| 内容 | 说明 |
|---|---|
| 灰谷地形 1 个地块(Kalimdor_34_28) | 只移植 8 个地块的高度、法线、地洞，增 23 删 5 个摆件，加 1 座洞穴建筑；地表贴图、水面和其余地方保持原样 |
| 传送门 | 乌龟服原坐标 1689.8, -1272.2, 161.7，半径 3.5 |
| 出本落点、`.tele CrescentGroveGate` | 洞外 1722, -1272.6 |
| 服务端地面数据 | 高度 1 个、寻路 1 个、碰撞 728 个(其中只有入口这一格的物件有增减，其余仅内部编号变化) |

## 安装
1. 停 worldserver；关客户端和所有 MPQ 编辑器。
2. `01` 里的 `World` 目录导入 `Data/Patch-Y.mpq`(覆盖同名的 1 个文件)。
3. `02` 里的 `DBFilesClient` 导入 `Data/Patch-X.mpq`。
4. `03` 里的 `Data` 覆盖到服务端根目录(共 730 个文件)。
5. world 库执行 `04_服务端_SQL/01_world_twcg1a_v3.sql`。最后一行应为 1、1、2、2、2。
6. 启动服务端和客户端。

## 测试
| 步骤 | 应看到 |
|---|---|
| `.tele CrescentGroveGate` | 站在火把和图腾旁，西面是蘑菇洞口 |
| 向西走进洞里碰传送门 | 进入新月林地 |
| 看洞口周围 | 没有缺口、黑洞、悬空物件或接缝 |
| 副本里走出口传送门 | 回到洞外，不会立刻又被传进去 |
| 带机器人或 NPCBot 走到洞里 | 能跟上，不穿山 |

走到传送门仍没反应时：输入 `.debug areatriggers on` 再走进去。聊天框出现触发区 9402 的提示，说明客户端发出了请求，把提示和第 5 步的结果发给我；没有任何提示，说明客户端没读到新表。

洞穴区域的小地图仍是原来的画面。

## 离线核对
- 移植的地块与周围的高度接缝最大 0.036 码；引用的模型客户端里都有。
- 用服务器现有碰撞数据不做改动重建一次，结果与现有文件逐字节一致；加入改动后只有 001_34_28 的物件有增减(增 75、减 5)。
- 高度文件只替换高度段并加地洞标记，区域和水面数据保持服务器原样。
- 新寻路网格上，从夜歌林地墓地能走到洞外落点和传送门(约 1030 码)。

## 撤销
`05_撤销`：地形导回 `Patch-Y.mpq`，表导回 `Patch-X.mpq`，`覆盖到服务端根目录` 覆盖回服务端，执行撤销 SQL。

## 哈希(SHA256 前 16 位)
|文件|输入|输出|
|---|---|---|
%s
另有 %d 个 .vmtile，覆盖前的原件在 `05_撤销`。
""" % (u'\n'.join(u'|%s|%s|%s|' % (a, sha(b)[:16], sha(c)[:16]) for a, b, c in hashes), tiles)
put(u'README_覆盖与测试说明.md', readme.encode('utf-8'))
put(u'memory.md', u"""# TWCG1A V3
日期 2026-11-30，Claude，候选(实机未测)。起因：用户反馈 V2 仍进不去，并推测乌龟服这块地形与 3.3.5 不同——核对属实。
## 核对清单(port-retail-dungeon-to-wotlk 入口部分)
- 来源地形：乌龟服 3.3.5 转换补丁 patch-4 的 Kalimdor_34_28；与原版相比仅 8 个地块改形。通过
- 本服客户端地块来自 Patch-Y，服务端 maps/area/height 与之一致。通过
- 客户端地形移植、传送门坐标、触发区表、服务端 maps/vmaps/mmaps、SQL。离线通过
- 实机进出、碰撞、机器人跟随。未测
- 小地图。未做
- 服务端数据库未读取；V1/V2 SQL 是否生效未核实，V3 SQL 为完整重写。
- V2 仍进不去的直接原因未确认。
""".encode('utf-8'))
for f in ('graft.py', 'srv.py', 'rebuild.py', 'v3.py'):
    put(J(u'scripts', f), rb(J(r'D:\_zsdc\tw', f)))
sums = []
for root, dirs, files in os.walk(PKG):
    for f in files:
        p = J(root, f)
        sums.append(u'%s  %s' % (sha(rb(p)), os.path.relpath(p, PKG).replace(os.sep, u'/')))
put(u'SHA256SUMS.txt', (u'\n'.join(sorted(sums)) + u'\n').encode('utf-8'))


def append(path, lines, mark):
    data = rb(path)
    nl = b'\r\n' if b'\r\n' in data[-400:] else b'\n'
    add = nl.join(s.encode('utf-8') for s in lines) + nl
    with open(path, 'ab') as h:
        if not data.endswith(b'\n'):
            h.write(nl)
        h.write(add)
    assert mark.encode('utf-8') in rb(path)[-len(add) - 4:]


rel = u'000Ascendupdate/000Ascendupdate20261130/' + os.path.basename(PKG)
append(J(WS, u'协作说明_并行开发.md'), [u'| 2026-11-30 | Claude | TWCG1A V3：新月林地入口移植乌龟服洞穴(改灰谷 1 个地块)，传送门改回乌龟服原坐标 | 候选(实机未测) | 客户端 Patch-Y World/Maps/Kalimdor/Kalimdor_34_28.adt、Patch-X AreaTrigger.dbc；服务端 maps/0012834.map、mmaps/0012834.mmtile、vmaps/001.vmtree 与 727 个 001 瓦片；world SQL(完整重写 V1) | 碰撞原样重建逐字节一致后只改入口；寻路离线可达 | %s | 之后改卡利姆多 vmaps 请以本包输出为底 |' % rel], 'TWCG1A V3')
append(J(WS, u'台账_YB_XA共享文件哈希.md'),
       [u'', u'## 2026-11-30 TWCG1A V3(Claude，待用户安装)', u'|文件|输入|输出|', u'|---|---|---|'] +
       [u'|%s|%s|%s|' % (a, sha(b), sha(c)) for a, b, c in hashes], 'TWCG1A V3')
print(PKG)
for a, b, c in hashes:
    print(a, sha(b)[:16], '->', sha(c)[:16])
print('files', len(sums))
