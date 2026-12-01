# -*- coding: utf-8 -*-
"""FADET1A V1: the class mentors also stand at the Duskglen camp (the user's spot), at Hardluck and at the forward camp."""
exec(open(r'D:\_zsdc\fading\q2\ground.py', encoding='utf-8').read())
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
W = r'D:\_zsdc\fading\t1'
TAG = 'FADET1A'
B1 = pickle.load(open(r'D:\_zsdc\fading\q1\built.pkl', 'rb'))
B2 = pickle.load(open(r'D:\_zsdc\fading\q2\built.pkl', 'rb'))
MENTORS = [9180201, 9180202, 9180203, 9180204, 9180205, 9180206, 9180207, 9180208, 9180209, 9180211, 9180213, 9180214, 9180215]
USER = (1460.23, -4055.00, 246.62, 6.14)
HARDLUCK, FORWARD = (1202.54, -3616.31, -6.4), (1465.0, -3403.0, 233.2)
others = [(s[1], s[2]) for s in B1['spawns'] + B2['spawns']] + [(g[1], g[2]) for g in B1['gos'] + B2['gos']]
print('collision models:', load_floors([(USER[0], USER[1], 40), (HARDLUCK[0], HARDLUCK[1], 80), (FORWARD[0], FORWARD[1], 60)]))
print('user spot: floors %s, terrain %.2f' % ([round(f, 2) for f in floors_at(USER[0], USER[1]) if abs(f - USER[2]) < 6], terrain(USER[0], USER[1])))
f = floor_near(USER[0], USER[1], USER[2], 1.0)
assert f is not None and abs(f - USER[2]) < 0.5, f
print('nearest existing npc or object to the user spot %.1f yd' % min(math.dist(USER[:2], p) for p in others))


def beside(centre, level, rmin, rmax, clear=4.5):
    """a free, flat spot near a camp on its level, as close to the middle as the others allow; faces the middle"""
    cand = []
    for x, y, h, i in spots(centre[0], centre[1], rmin, rmax, level - 2.5, level + 2.5, seed=31):
        if abs(h - level) <= 1.2 and all(math.hypot(x - a, y - b) >= clear for a, b in others + [centre[:2]]):
            cand.append((math.hypot(x - centre[0], y - centre[1]), x, y, h))
    assert cand, ('no room', centre)
    d, x, y, h = min(cand)
    return (x, y, h + 0.05, math.atan2(centre[1] - y, centre[0] - x) % (2 * math.pi)), d


places = [(u'暮谷营地', (USER[0], USER[1], USER[2] + 0.02, USER[3]))]
for name, centre, level in ((u'霉运港', HARDLUCK, -6.4), (u'速燃前哨', FORWARD, 233.2)):
    spot, d = beside(centre, level, 3.0, 40.0)
    places.append((name, spot))
    print('%s: (%.2f, %.2f, %.2f) %.0f yd from the camp middle, nearest other %.1f yd' % (name, spot[0], spot[1], spot[2], d, min(math.dist(spot[:2], p) for p in others)))
rows = []
for name, (x, y, z, o) in places:
    rows += [(m, x, y, z, o) for m in MENTORS]
ids = ', '.join(map(str, MENTORS))
mine = "`Comment` LIKE '%s %%'" % TAG
values = ',\n'.join("(@g + %d, %d, 907, 1, 1, 0, %.3f, %.3f, %.3f, %.4f, 120, 0, 0, '%s %d')" % (n, m, x, y, z, o, TAG, m) for n, (m, x, y, z, o) in enumerate(rows, 1))
check = u'''-- %s V1 安装前检查(只读，acore_world)。结果应为 13、13。
SET NAMES utf8mb4;
SELECT (SELECT COUNT(*) FROM `creature_template` WHERE `entry` IN (%s)) AS mentors_must_be_13,
       (SELECT COUNT(*) FROM `conditions` WHERE `SourceTypeOrReferenceId` = 30 AND `SourceGroup` = 0 AND `SourceEntry` IN (%s)) AS visibility_rules_must_be_13;
''' % (TAG, ids, ids)
install = u'''-- %s V1 (Claude) - 消逝群岛暮谷营地、霉运港、速燃前哨加职业导师。前提：TRAINER1A V3 已装。停 worldserver 后在 acore_world 执行，可重复执行。最后一行应为 39。
SET NAMES utf8mb4;
SET @spawn_limit := 16777215;
DELETE FROM `creature` WHERE %s;
SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;
SELECT IF(@g + %d + 10000 < @spawn_limit, 'guid base OK', 'ABORT: no guid room') AS guid_check;
INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`) VALUES
%s;
SELECT COUNT(*) AS island_mentors_must_be_39 FROM `creature` WHERE %s;
''' % (TAG, mine, len(rows), values, mine)
undo = u'-- 撤销 %s (停服执行，acore_world)。\nSET NAMES utf8mb4;\nDELETE FROM `creature` WHERE %s;\n' % (TAG, mine)
# offline: run twice on a stand-in table that already holds other spawns, then undo
db = sqlite3.connect(':memory:')
cols = ['guid', 'id1', 'map', 'spawnMask', 'phaseMask', 'equipment_id', 'position_x', 'position_y', 'position_z', 'orientation', 'spawntimesecs', 'wander_distance', 'MovementType', 'Comment']
db.execute('create table creature (%s)' % ', '.join(cols))
db.execute("insert into creature (guid, id1, map, Comment) values (50, 9180201, 907, 'FADEQ1A 9180201')")
db.execute("insert into creature (guid, id1, map, Comment) values (51, 9180201, 12175, 'TRAINER1A 9180201')")
snap = lambda: db.execute('select * from creature order by guid').fetchall()


def run(sql):
    g, last = 0, None
    for s in re.split(r';\s*\n', '\n'.join(l for l in sql.splitlines() if not l.startswith('--'))):
        s = s.strip().rstrip(';')
        if not s or s.startswith('SET ') or s.startswith('SELECT IF('):
            continue
        if s.startswith('SELECT COALESCE'):
            g = db.execute('select coalesce(max(guid), 0) from creature').fetchone()[0]
            continue
        last = db.execute(s.replace('@g', str(g))).fetchall()
    return last


before = snap()
assert run(install) == [(39,)]
once = snap()
assert run(install) == [(39,)] and snap() == once
assert len({r[0] for r in once}) == len(once) == 41
run(undo)
assert snap() == before
print('sql: double run and undo ok, %d spawns, other mentor spawns untouched' % len(rows))
os.makedirs(J(W, 'out'), exist_ok=True)
for n, t in (('01_check_fadet1a.sql', check), ('02_world_fadet1a_v1.sql', install), ('undo_fadet1a.sql', undo)):
    open(J(W, 'out', n), 'wb').write(t.encode('utf-8'))
# ---------------- package
DAY = J(WS, '000Ascendupdate', '000Ascendupdate20261201')
NAME = u'claudefix_20261201_阶段FADET1A_V1_消逝群岛三个营地加职业导师_只装SQL_Claude'
PKG = J(DAY, NAME)
assert not os.path.exists(PKG)
sha = lambda b: hashlib.sha256(b).hexdigest()


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(data.encode('utf-8') if isinstance(data, str) else data)


write(J(PKG, u'01_服务端_SQL', '01_check_fadet1a.sql'), check)
write(J(PKG, u'01_服务端_SQL', '02_world_fadet1a_v1.sql'), install)
write(J(PKG, u'02_撤销', 'undo_fadet1a.sql'), undo)
write(J(PKG, 'scripts', 'build.py'), open(J(W, 'build.py'), 'rb').read())
table = '\n'.join(u'|%s|`.go xyz %.2f %.2f %.2f 907 %.2f`|' % (name, x, y, z, o) for name, (x, y, z, o) in places)
write(J(PKG, u'README_覆盖与测试说明.md'), u'''# FADET1A V1：消逝群岛三个营地加职业导师

状态：离线检查通过，**实机未测**。只装服务端数据库，客户端不用动。前提：`TRAINER1A V3` 和消逝群岛第一、二批已装。

## 内容
13 个职业导师(原版训练师机制，各职业只看到自己的)在下面三处各放一组；出生营地协和码头原有的不变。

|地方|位置|
|---|---|
%s

暮谷营地用的是你给的坐标和朝向。另两处是营地旁实测过地面的空位。

## 安装
1. 停 worldserver。
2. world 库先跑 `01_服务端_SQL/01_check_fadet1a.sql`，结果应为 **13、13**。
3. 跑 `02_world_fadet1a_v1.sql`，guid 检查应为 OK，最后一行应为 **39**。
4. 启动 worldserver。

## 测试
到上面三处，右键导师能直接开学习窗口，且只看到本职业的一个(GM 模式会看到 13 个叠在一起，属正常，用 `.gm off` 看)。

## 撤销
停服执行 `02_撤销/undo_fadet1a.sql`(只删本包放的，出生营地和流放者之岛的导师不受影响)。
''' % table)
write(J(PKG, 'memory.md'), u'# FADET1A V1\n- 2026-12-01 用户要求岛上其他营地也放职业导师(给了暮谷坐标)，免得跑回港口。复用 TRAINER1A 模板和可见性条件，三处共 39 个刷新点。实机未测。以后每个新营地默认带导师。\n')
lines = []
for base_, _, fs in os.walk(PKG):
    for f_ in fs:
        full_ = J(base_, f_)
        lines.append('%s  %s' % (sha(open(full_, 'rb').read()), os.path.relpath(full_, PKG).replace('\\', '/')))
write(J(PKG, 'SHA256SUMS.txt'), '\n'.join(sorted(lines, key=lambda s: s[66:])) + '\n')
row = u'| 2026-12-01 | Claude | FADET1A V1：消逝群岛暮谷营地(用户坐标)、霉运港、速燃前哨加职业导师 | 候选(实机未测) | 仅 world SQL(creature 刷新行，复用 TRAINER1A 模板)，Comment 标记 FADET1A | 两次执行与撤销通过；落点地面实测 | 000Ascendupdate/000Ascendupdate20261201/%s | 仅服务端 |\n' % NAME
p = J(WS, u'协作说明_并行开发.md')
b = open(p, 'rb').read()
assert b.endswith(b'\n') and b'FADET1A' not in b
open(p, 'ab').write(row.replace(u'\n', u'\r\n').encode('utf-8'))
print(PKG)
