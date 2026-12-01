# -*- coding: utf-8 -*-
"""TWCG1A V2: move the Crescent Grove entrance off the two trees. Reads the live client, writes a new package."""
import io, os, sys, struct, math, hashlib

exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])
WS = u'D:\\000rebornWOW\\000RebornWOWHighForkPRO'
PKG = os.path.join(WS, u'000Ascendupdate', u'000Ascendupdate20261130',
                   u'claudefix_20261130_阶段TWCG1A_V2_乌龟服新月林地_入口位置修正_导入Patch-X_Claude')
assert not os.path.exists(PKG), 'package exists, never rewrite a delivered one'
V1_OUT = '690602201dc9794f'
NEW = (1710.5, -1264.0)
OBJ_Z, TRIG_Z, RADIUS, O = 163.7, 165.2, 4.5, 5.8
LAND = (1718.8, -1268.3, 160.4)


def sha(b):
    return hashlib.sha256(b).hexdigest()


got = carriers(u'DBFilesClient' + B + u'AreaTrigger.dbc')
print('AreaTrigger.dbc carriers', [(a, sha(d)[:16]) for a, d in got])
# enUS locale archives also carry the stock table; Patch-X overrides them here (same as Map.dbc)
old = [d for a, d in got if a.lower() == 'patch-x.mpq'][0]
assert sha(old).startswith(V1_OUT), 'live table is not the V1 output'
magic, n, nf, rs, ss = struct.unpack_from('<4s4I', old)
assert magic == b'WDBC' and nf == 10 and rs == 40
new = bytearray(old)
hit = 0
for i in range(n):
    off = 20 + i * rs
    if struct.unpack_from('<I', old, off)[0] == 9402:
        assert struct.unpack_from('<I', old, off + 4)[0] == 1
        struct.pack_into('<4f', new, off + 8, NEW[0], NEW[1], TRIG_Z, RADIUS)
        hit += 1
assert hit == 1
new = bytes(new)
changed = [i for i in range(n) if old[20 + i * rs:60 + i * rs] != new[20 + i * rs:60 + i * rs]]
assert len(changed) == 1 and len(new) == len(old)
assert math.dist(LAND, (NEW[0], NEW[1], TRIG_Z)) > RADIUS + 2, 'exit landing too close to the trigger'

# the exit portal inside the dungeon must not stand in a trunk either (read only report)
adt = os.path.join(WS, u'000Ascendupdate', u'000Ascendupdate20261130',
                   u'claudefix_20261130_阶段TWCG1A_V1_乌龟服新月林地_地图和服务端地面数据_Claude')
for root, dirs, files in os.walk(adt):
    for f in files:
        if f.lower() == 'grove_31_30.adt':
            d = open(os.path.join(root, f), 'rb').read()
            p, ch = 0, {}
            while p + 8 <= len(d):
                tag = d[p:p + 4][::-1].decode('latin-1'); size = struct.unpack_from('<I', d, p + 4)[0]
                ch.setdefault(tag, d[p + 8:p + 8 + size]); p += 8 + size
            offs = struct.unpack_from('<%dI' % (len(ch['MMID']) // 4), ch['MMID'])
            names = [ch['MMDX'][o:ch['MMDX'].index(b'\0', o)].decode('latin-1') for o in offs]
            near = []
            for i in range(len(ch['MDDF']) // 36):
                nid, uid, x, y, z = struct.unpack_from('<II3f', ch['MDDF'], i * 36)
                X, Y = 17066.666 - z, 17066.666 - x
                near.append((round(math.hypot(X - 585.62, Y - 96.658), 1), names[nid].split(B)[-1]))
            print('doodads near the inside exit', sorted(near)[:5])

os.makedirs(os.path.join(PKG, u'01_导入Patch-X.mpq_1个表', u'DBFilesClient'))
os.makedirs(os.path.join(PKG, u'02_服务端_SQL'))
os.makedirs(os.path.join(PKG, u'03_撤销', u'导入Patch-X.mpq', u'DBFilesClient'))
os.makedirs(os.path.join(PKG, u'scripts'))


def put(rel, data):
    open(os.path.join(PKG, rel), 'wb').write(data)


put(os.path.join(u'01_导入Patch-X.mpq_1个表', u'DBFilesClient', u'AreaTrigger.dbc'), new)
put(os.path.join(u'03_撤销', u'导入Patch-X.mpq', u'DBFilesClient', u'AreaTrigger.dbc'), old)

TEMPLATE = u"""-- TWCG1A V2%(title)s
-- Stop worldserver, run on the WORLD database, start again. Needs V1 SQL first. Safe to run twice.
SET NAMES utf8mb4;
UPDATE `areatrigger` SET `x` = %(x)s, `y` = %(y)s, `z` = %(tz)s, `radius` = %(r)s WHERE `entry` = 9402 AND `map` = 1;
UPDATE `gameobject` SET `position_x` = %(x)s, `position_y` = %(y)s, `position_z` = %(oz)s, `orientation` = %(o)s,
       `rotation2` = %(r2).6f, `rotation3` = %(r3).6f WHERE `Comment` = 'TWCG1A portal entrance' AND `id` = 9128610;
SELECT (SELECT COUNT(*) FROM `areatrigger` WHERE `entry` = 9402 AND ABS(`x` - %(x)s) < 0.1) AS trigger_must_be_1,
       (SELECT COUNT(*) FROM `areatrigger_teleport` WHERE `ID` IN (9402, 9403)) AS teleports_must_be_2,
       (SELECT COUNT(*) FROM `gameobject` WHERE `Comment` = 'TWCG1A portal entrance' AND ABS(`position_x` - %(x)s) < 0.1) AS portal_must_be_1;
"""


def sql(title, x, y, tz, r, oz, o, r2, r3):
    return (TEMPLATE % dict(title=title, x=x, y=y, tz=tz, r=r, oz=oz, o=o, r2=r2, r3=r3)).encode('utf-8')


put(os.path.join(u'02_服务端_SQL', u'01_world_twcg1a_v2.sql'),
    sql(u' (2026-11-30, Claude): entrance moved off two trees', NEW[0], NEW[1], TRIG_Z, RADIUS, OBJ_Z, O,
        math.sin(O / 2), math.cos(O / 2)))
put(os.path.join(u'03_撤销', u'02_undo_world_twcg1a_v2.sql'),
    sql(u' undo: back to the V1 entrance', 1707.0, -1258.9, 165.3, 4, 163.9, 5.6, 0.334988, -0.942222))

readme = u"""# TWCG1A V2：新月林地入口位置修正

状态：**候选**，实机未测。**要先装过 V1**，本包只改入口。

## 原因
V1 把传送门放在了两棵树上(树干离门心只有 1.5 和 2.1 码)，门的光雾裹着树，看不出入口，也走不到门心。当时只核对了寻路可达，没有核对门口的树。

## 改动
| 项目 | V1 | V2 |
|---|---|---|
| 位置 | 1707.0, -1258.9 | 1710.5, -1264.0(树前的空地，离最近的树约 7.5 码) |
| 触发半径 | 4 | 4.5 |
| 传送门朝向 | 5.6 | 5.8(正对走上来的方向) |

出本落点、`.tele CrescentGroveGate`、副本内部都不变。

## 安装
1. 停 worldserver，关客户端和 MPQ 编辑器。
2. `01` 里的 `DBFilesClient` 导入 `Data/Patch-X.mpq`(1 个表)。
3. world 库执行 `02_服务端_SQL/01_world_twcg1a_v2.sql`，结果应为 1、2、1。
4. 启动服务端和客户端。

客户端和 SQL 两边都要做：只做一边，走进门不会传送。

## 测试
`.tele CrescentGroveGate`，往上坡走几步就是传送门，走进去应进入新月林地。

如果结果不是 1、2、1(例如 teleports 是 0)，说明 V1 的 SQL 没有执行成功，请把结果发给我。

## 撤销
`03_撤销` 里的表导回 `Patch-X.mpq`，执行撤销 SQL，回到 V1。

## 哈希(SHA256 前 16 位)
|文件|输入|输出|
|---|---|---|
|客户端 X AreaTrigger.dbc|%s|%s|
""" % (sha(old)[:16], sha(new)[:16])
put(u'README_覆盖与测试说明.md', readme.encode('utf-8'))
put(u'memory.md', (u'# TWCG1A V2\n日期 2026-11-30，Claude，候选(实机未测)。\n用户反馈 V1 入口进不去。只读核对：现场 Patch-X 的 AreaTrigger.dbc 即 V1 输出且只有该补丁带此表，客户端占用正常；'
                   u'Patch-Y 的 Kalimdor_34_28.adt 在 V1 门心 1.5/2.1 码处有 KalidarBush02、KalidarTree05。服务端数据库未读取。\n').encode('utf-8'))
put(os.path.join(u'scripts', u'v2.py'), open(__file__, 'rb').read())
sums = []
for root, dirs, files in os.walk(PKG):
    for f in files:
        p = os.path.join(root, f)
        sums.append(u'%s  %s' % (sha(open(p, 'rb').read()), os.path.relpath(p, PKG).replace(os.sep, u'/')))
put(u'SHA256SUMS.txt', (u'\n'.join(sorted(sums)) + u'\n').encode('utf-8'))


def append(path, lines, mark):
    data = open(path, 'rb').read()
    nl = b'\r\n' if b'\r\n' in data[-400:] else b'\n'
    add = nl.join(s.encode('utf-8') for s in lines) + nl
    with open(path, 'ab') as h:
        if not data.endswith(b'\n'):
            h.write(nl)
        h.write(add)
    assert mark.encode('utf-8') in open(path, 'rb').read()[-len(add) - 4:]


row = u'| 2026-11-30 | Claude | TWCG1A V2：新月林地入口位置修正(原位置压在两棵树上) | 候选(实机未测) | 客户端 Patch-X AreaTrigger.dbc(仅 9402 行)；world SQL 更新 areatrigger 9402 与入口传送门位置 | 现场=TWCG1A V1 输出；只改一行 | %s | 需先装 V1 |' % (
    u'000Ascendupdate/000Ascendupdate20261130/' + os.path.basename(PKG))
append(os.path.join(WS, u'协作说明_并行开发.md'), [row], 'TWCG1A V2')
append(os.path.join(WS, u'台账_YB_XA共享文件哈希.md'),
       [u'', u'## 2026-11-30 TWCG1A V2(Claude，待用户安装)', u'|文件|输入|输出|', u'|---|---|---|',
        u'|客户端 X AreaTrigger.dbc|%s|%s|' % (sha(old), sha(new))], 'TWCG1A V2')
print(PKG)
print(sha(old)[:16], '->', sha(new)[:16])
