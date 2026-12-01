# -*- coding: utf-8 -*-
"""ZEPHQ2A V2: the flutterfly dust becomes something that can be seen and clicked.  World SQL only."""
import io, os, sys, math, struct, glob, collections, re, hashlib, shutil

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
J = os.path.join
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
SRV = J(WS, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend')
DAY = J(WS, '000Ascendupdate', '000Ascendupdate20261201')
NAME = u'claudefix_20261201_阶段ZEPHQ2A_V2_扑翼蝶鳞粉改成看得见点得到_只改数据库_Claude'
PKG = J(DAY, NAME)
assert not os.path.exists(PKG)
MAP, ENTRY, OLD, NEW = 12991, 578959, 250, 6895
_maps = {}
src = open(r'D:\_zsdc\fading\q1\build.py', encoding='utf-8').read()
exec(src[src.index('def terrain(x, y):'):src.index('def around(')])
exec(open(r'D:\_zsdc\fading\q1\floorlib.py', encoding='utf-8').read().replace("'907_*.vmtile'", "'12991_*.vmtile'"))
sql = open(r'D:\_zsdc\forever\q2\out\sql\02_world_zephq2a_v1.sql', encoding='utf-8').read()
rows = [(m[0], m[1], m[2]) for m in re.findall(r"\(@o \+ \d+, %d, %d, 1, 1, ([-\d.]+), ([-\d.]+), ([-\d.]+)," % (ENTRY, MAP), sql)]
assert len(rows) == 22, len(rows)
load_floors([(float(x), float(y), 4) for x, y, z in rows])
moves = []
for x, y, z in rows:
    h = min(floors_at(float(x), float(y)), key=lambda f: abs(f - float(z)))
    assert abs(h - float(z)) < 4, (x, y, z, h)
    if abs(h - float(z)) > 0.1:
        moves.append((x, y, z, '%.3f' % (h + 0.02)))
print('rows', len(rows), 'height fixes', len(moves), 'largest', max(abs(float(a[3]) - float(a[2])) for a in moves))

where = lambda x, y: '`map` = %d AND `id` = %d AND ABS(`position_x` - %s) < 0.01 AND ABS(`position_y` - %s) < 0.01' % (MAP, ENTRY, x, y)
check = u'''-- ZEPHQ2A V2 检查(只读)。应为 1、22。
SELECT
  (SELECT COUNT(*) FROM `gameobject_template` WHERE `entry` = %d AND `type` = 10 AND `Data1` = 92683) AS dust_template_must_be_1,
  (SELECT COUNT(*) FROM `gameobject` WHERE `map` = %d AND `id` = %d AND `Comment` = 'ZEPHQ2A %d') AS dust_piles_must_be_22;
''' % (ENTRY, MAP, ENTRY, ENTRY)
body = [u'-- ZEPHQ2A V2：鳞粉原来用纯粒子模型(看不见也点不到)，换成小布袋；高度按服务端地形校正。可重复执行。',
        'UPDATE `gameobject_template` SET `displayId` = %d WHERE `entry` = %d;' % (NEW, ENTRY)]
body += ['UPDATE `gameobject` SET `position_z` = %s WHERE %s;' % (n, where(x, y)) for x, y, z, n in moves]
body += [u'-- 应为 6895、22',
         'SELECT (SELECT `displayId` FROM `gameobject_template` WHERE `entry` = %d) AS display_must_be_%d, (SELECT COUNT(*) FROM `gameobject` WHERE `map` = %d AND `id` = %d) AS piles_at_least_22;' % (ENTRY, NEW, MAP, ENTRY)]
undo = [u'-- 撤销 ZEPHQ2A V2', 'UPDATE `gameobject_template` SET `displayId` = %d WHERE `entry` = %d;' % (OLD, ENTRY)]
undo += ['UPDATE `gameobject` SET `position_z` = %s WHERE %s;' % (z, where(x, y)) for x, y, z, n in moves]


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(data.encode('utf-8') if isinstance(data, str) else data)


write(J(PKG, u'01_服务端_SQL', '01_check_zephq2a_v2.sql'), check)
write(J(PKG, u'01_服务端_SQL', '02_world_zephq2a_v2.sql'), '\n'.join(body) + '\n')
write(J(PKG, u'02_撤销', 'undo_zephq2a_v2.sql'), '\n'.join(undo) + '\n')
os.makedirs(J(PKG, 'scripts'))
shutil.copyfile(os.path.abspath(__file__), J(PKG, 'scripts', 'pack.py'))
# a few piles to walk to, the ones closest together first
pts = [(float(x), float(y), float(z)) for x, y, z in rows]
fixed = {(x, y): float(n) for x, y, z, n in moves}
best = sorted(rows, key=lambda r: -sum(math.hypot(float(r[0]) - p[0], float(r[1]) - p[1]) < 120 for p in pts))[:1]
x, y, z = best[0]
GO = '.go xyz %.0f %.0f %.1f %d' % (float(x), float(y), fixed.get((x, y), float(z)) + 1, MAP)
write(J(PKG, u'README_覆盖与测试说明.md'), u'''# ZEPHQ2A V2：《扑翼蝶鳞粉》采集不到

状态：离线检查通过，**实机未测**。只改世界数据库，不改客户端。前提：ZEPHQ2A V1 已装。

## 原因
鳞粉物体用的是一个纯粒子模型(DruidWisp01)，没有可见的实体：地上看不到东西，鼠标也点不中。另外 %(n)d 堆的高度偏差超过 0.1 码，最多 %(big).1f 码(埋进地里或悬空)。

## 修改
- 鳞粉换成地上的小布袋(原版模型 6895)，大小不变，仍是右键点击，需要接着任务才能采。
- 按服务端地形校正高度。

## 安装
1. 停 worldserver。
2. world 库跑 `01_服务端_SQL/01_check_zephq2a_v2.sql`，应为 **1、22**。
3. 跑 `02_world_zephq2a_v2.sql`，应为 **6895**，鳞粉数量不少于 22。
4. 启动 worldserver。如果进游戏后仍然看不到布袋，退出客户端，删掉客户端的 `Cache` 文件夹再进。

## 测试
接着《扑翼蝶鳞粉》，传到鳞粉最密的地方：`%(go)s`。点 5 个布袋，目标应变成 5/5；点过的约 30 秒后重新出现。

## 撤销
停服，执行 `02_撤销/undo_zephq2a_v2.sql`。
''' % dict(n=len(moves), big=max(abs(float(a[3]) - float(a[2])) for a in moves), go=GO))
lines = []
for base_, _, fs in os.walk(PKG):
    for f_ in fs:
        full_ = J(base_, f_)
        lines.append('%s  %s' % (hashlib.sha256(open(full_, 'rb').read()).hexdigest(), os.path.relpath(full_, PKG).replace('\\', '/')))
write(J(PKG, 'SHA256SUMS.txt'), '\n'.join(sorted(lines, key=lambda s: s[66:])) + '\n')
row = u'| 2026-12-01 | Claude | ZEPHQ2A V2：扑翼蝶鳞粉(物体 578959)原用纯粒子模型点不到，改显示 6895 并按地形校正高度 | 候选(实机未测) | world SQL：gameobject_template 578959、map 12991 中该物体的 position_z | 用户报告采集不到；DBC 模型路径与服务端地形核对 | 000Ascendupdate/000Ascendupdate20261201/%s | 仅服务端 |\n' % NAME
p = J(WS, u'协作说明_并行开发.md')
b = open(p, 'rb').read()
assert b.endswith(b'\n') and u'ZEPHQ2A V2'.encode('utf-8') not in b
open(p, 'ab').write(row.replace(u'\n', u'\r\n').encode('utf-8'))
print(PKG)
print(GO)
