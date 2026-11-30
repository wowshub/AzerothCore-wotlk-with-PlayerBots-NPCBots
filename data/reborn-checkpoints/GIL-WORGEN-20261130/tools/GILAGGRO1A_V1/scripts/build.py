# -*- coding: utf-8 -*-
"""GILAGGRO1A: fewer stacked worgen, short aggro range, no calling for help. Builds SQL, checks it offline, packs it."""
import io, os, sys, re, glob, math, shutil, hashlib, sqlite3, subprocess, collections
from PIL import Image, ImageDraw, ImageFont

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
W = r'D:\_zsdc\gil\aggro'
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
OLD = J(WS, '000Ascendupdate', '000Ascendupdate20261128')
NAME = u'claudefix_20261129_阶段GILAGGRO1A_V1_吉尔尼斯狼人不再成群扑人_Claude'
PKG = J(WS, '000Ascendupdate', '000Ascendupdate20261129', NAME)
assert not os.path.exists(PKG)
F = {'GIL2A': glob.glob(J(OLD, u'claudefix_*GIL2A_V4*', u'*SQL*', '02*.sql'))[0], 'GIL2B': glob.glob(J(OLD, u'claudefix_*GIL2B_V1*', u'*SQL*', '02*.sql'))[0]}
ROW = re.compile(r"^\(@g \+ (\d+), (\d+), 12654, (\d+), (\d+), (-?\d+), (-?[\d.]+), (-?[\d.]+), (-?[\d.]+), (-?[\d.]+), (\d+), (-?[\d.]+), (\d+), '([^']*)'\)", re.M)
ENTRIES = (34884, 35118, 35456, 35457, 35916)
GAP = {'GIL2A': 10.0, 'GIL2B': 8.0}
DETECT, WANDER, FLAGS = 8, 3.0, 0x02000000 | 0x04000000
rows = []
for stage, path in F.items():
    s = open(path, encoding='utf-8').read()
    addon = {}
    block = re.search(r'INSERT INTO `creature_addon` \(`guid`, `path_id`, `mount`, `bytes1`, `bytes2`, `emote`, `auras`\) VALUES\n(.*?);\n', s, re.S)
    assert block, stage
    for m in re.finditer(r'^\(@g \+ (\d+), (.*)\),?$', block[1] + '', re.M):
        addon[int(m[1])] = m[2].rstrip('),')
    for m in ROW.finditer(s):
        if int(m[2]) in ENTRIES:
            rows.append(dict(stage=stage, n=int(m[1]), e=int(m[2]), spawnMask=int(m[3]), phase=int(m[4]), equip=int(m[5]), x=m[6], y=m[7], z=m[8], o=m[9], resp=int(m[10]),
                             wander=float(m[11]), mv=int(m[12]), comment=m[13], addon=addon.get(int(m[1]))))
count = collections.Counter(r['stage'] for r in rows)
print('worgen spawns', dict(count))
assert count == {'GIL2A': 54, 'GIL2B': 22}, count
xyz = lambda r: (float(r['x']), float(r['y']), float(r['z']))
keep, drop = [], []
for r in sorted(rows, key=lambda r: (r['mv'], r['stage'], r['n'])):          # standing ones first, so groups lose their duplicates
    ground = float(r['z']) < 50
    clash = ground and any(float(k['z']) < 50 and k['phase'] == r['phase'] and math.dist(xyz(k), xyz(r)) < GAP[r['stage']] for k in keep)
    (drop if clash else keep).append(r)
kept = collections.Counter(r['e'] for r in keep)
print('keep', dict(kept), '| remove', dict(collections.Counter(r['e'] for r in drop)))
assert kept[34884] >= 24 and kept[35118] >= 6 and kept[35916] >= 3


def crowd(L):
    g = [r for r in L if float(r['z']) < 50]
    n = [sum(1 for q in g if q is not r and q['phase'] == r['phase'] and math.dist(xyz(q), xyz(r)) <= 20) for r in g]
    m = [sum(1 for q in g if q is not r and q['phase'] == r['phase'] and math.dist(xyz(q), xyz(r)) <= DETECT) for r in g]
    return sum(n) / len(n), max(n), sum(m) / len(m), max(m)


b34 = [r for r in rows if r['e'] == 34884]
a34 = [r for r in keep if r['e'] == 34884]
before, after = crowd(b34), crowd(a34)
print('34884 before: others within 20 yd mean %.1f max %d (within 8 yd max %d) | after: within 8 yd mean %.2f max %d' % (before[0], before[1], before[3], after[2], after[3]))
assert after[3] == 0 or after[3] <= 1


def match(r):
    return u"`map` = 12654 AND `id1` = %d AND `Comment` = '%s' AND ABS(`position_x` - (%s)) < 0.02 AND ABS(`position_y` - (%s)) < 0.02 AND ABS(`position_z` - (%s)) < 0.02" % (r['e'], r['comment'], r['x'], r['y'], r['z'])


ids = ', '.join(map(str, ENTRIES))
comments = ', '.join("'%s'" % c for c in sorted({r['comment'] for r in rows}))
check = u'''-- GILAGGRO1A：安装前检查(只读)。在 acore_world 执行。
SET NAMES utf8mb4;
SELECT '1 第一批狼人刷新点(GIL2A)，应为 54' AS item, COUNT(*) AS result FROM `creature` WHERE `map` = 12654 AND `Comment` = 'GIL2A 34884'
UNION ALL SELECT '2 第二批狼人刷新点(GIL2B)，应为 22', COUNT(*) FROM `creature` WHERE `map` = 12654 AND `Comment` IN ('GIL2B 35118', 'GIL2B 35456', 'GIL2B 35457', 'GIL2B 35916')
UNION ALL SELECT '3 狼人模板，应为 5', COUNT(*) FROM `creature_template` WHERE `entry` IN (%s);
''' % ids
sql = [u'-- GILAGGRO1A V1 (Claude) - 地图 12654 的狼人：去掉叠在一起的刷新点、缩短主动攻击距离、不呼叫同伴。',
       u'-- 停 worldserver，在 acore_world 执行，再启动。可重复执行。', u'SET NAMES utf8mb4;',
       u'UPDATE `creature_template` SET `detection_range` = %d, `flags_extra` = `flags_extra` | %d WHERE `entry` IN (%s);' % (DETECT, FLAGS, ids)]
for r in drop:
    sql.append(u'DELETE FROM `creature_addon` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE %s);' % match(r))
    sql.append(u'DELETE FROM `creature` WHERE %s;' % match(r))
sql.append(u'UPDATE `creature` SET `wander_distance` = %d WHERE `map` = 12654 AND `Comment` IN (%s) AND `MovementType` = 1;' % (WANDER, comments))
left = {s: sum(1 for r in keep if r['stage'] == s) for s in F}
sql.append(u"SELECT (SELECT COUNT(*) FROM `creature` WHERE `map` = 12654 AND `Comment` = 'GIL2A 34884') AS batch1_worgen_must_be_%d,\n"
           u"       (SELECT COUNT(*) FROM `creature` WHERE `map` = 12654 AND `Comment` IN ('GIL2B 35118', 'GIL2B 35456', 'GIL2B 35457', 'GIL2B 35916')) AS batch2_worgen_must_be_%d,\n"
           u"       (SELECT COUNT(*) FROM `creature_template` WHERE `entry` IN (%s) AND `detection_range` = %d AND (`flags_extra` & %d) = %d) AS templates_must_be_5;" % (left['GIL2A'], left['GIL2B'], ids, DETECT, FLAGS, FLAGS))
sql = u'\n'.join(sql) + u'\n'
# undo: defaults back, removed rows re-inserted with new guids
undo = [u'-- 撤销 GILAGGRO1A：停 worldserver，在 acore_world 执行。恢复主动攻击距离 20、呼救、原游走范围和删掉的刷新点。',
        u'SET NAMES utf8mb4;', u'SET @spawn_limit := 16777215;',
        u'UPDATE `creature_template` SET `detection_range` = 20, `flags_extra` = `flags_extra` & ~%d WHERE `entry` IN (%s);' % (FLAGS, ids)]
origw = collections.defaultdict(list)
for r in keep:
    if r['mv'] == 1:
        origw[r['wander']].append(r)
for wd, L in sorted(origw.items()):
    for r in L:
        undo.append(u'UPDATE `creature` SET `wander_distance` = %g WHERE %s;' % (wd, match(r)))
for r in drop:
    undo.append(u'DELETE FROM `creature_addon` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE %s);' % match(r))
    undo.append(u'DELETE FROM `creature` WHERE %s;' % match(r))
undo.append(u'SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;')
undo.append(u'INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`) VALUES\n'
            + u',\n'.join(u"(@g + %d, %d, 12654, %d, %d, %d, %s, %s, %s, %s, %d, %g, %d, '%s')" % (i, r['e'], r['spawnMask'], r['phase'], r['equip'], r['x'], r['y'], r['z'], r['o'], r['resp'], r['wander'], r['mv'], r['comment']) for i, r in enumerate(drop, 1)) + u';')
ad = [(i, r) for i, r in enumerate(drop, 1) if r['addon'] is not None]
if ad:
    undo.append(u'INSERT INTO `creature_addon` (`guid`, `path_id`, `mount`, `bytes1`, `bytes2`, `emote`, `auras`) VALUES\n' + u',\n'.join(u'(@g + %d, %s)' % (i, r['addon']) for i, r in ad) + u';')
undo = u'\n'.join(undo) + u'\n'


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='\n').write(text)


for n, t in (('01_check_gilaggro1a.sql', check), ('02_world_gilaggro1a_v1.sql', sql), ('undo_gilaggro1a.sql', undo)):
    put(J(W, 'sql', n), t)
r = subprocess.run([sys.executable, r'D:\_zsdc\gil\b1\typecheck.py', J(W, 'sql', 'undo_gilaggro1a.sql')], capture_output=True, text=True, encoding='utf-8', errors='replace')
print(r.stdout)
assert 'problems 0 distinct 0' in r.stdout, r.stderr
# ---------------- offline run
db = sqlite3.connect(':memory:')
C = ['guid', 'id1', 'map', 'spawnMask', 'phaseMask', 'equipment_id', 'position_x', 'position_y', 'position_z', 'orientation', 'spawntimesecs', 'wander_distance', 'MovementType', 'Comment']
db.execute('create table creature (%s)' % ', '.join(C))
db.execute('create table creature_addon (guid, path_id, mount, bytes1, bytes2, emote, auras)')
db.execute('create table creature_template (entry, detection_range, flags_extra)')
for i, r in enumerate(rows, 1):
    db.execute('insert into creature values (?,?,?,?,?,?,?,?,?,?,?,?,?,?)', (i, r['e'], 12654, r['spawnMask'], r['phase'], r['equip'], float(r['x']), float(r['y']), float(r['z']), float(r['o']), r['resp'], r['wander'], r['mv'], r['comment']))
    if r['addon'] is not None:
        db.execute('insert into creature_addon values (%d, %s)' % (i, r['addon']))
for e in ENTRIES:
    db.execute('insert into creature_template values (?, 20, 0)', (e,))


def snapshot():
    q = 'select ' + ', '.join('c.%s' % c for c in C[1:]) + ', a.path_id, a.mount, a.bytes1, a.bytes2, a.emote, a.auras from creature c left join creature_addon a on a.guid = c.guid'
    norm = lambda row: repr(tuple(float(v) if isinstance(v, (int, float)) else v for v in row))   # 10 and 10.0 are the same value
    return (sorted(map(norm, db.execute(q).fetchall())), db.execute('select * from creature_template order by entry').fetchall(),
            db.execute('select count(*) from creature_addon').fetchone()[0])


def run(text):
    var, out = {'spawn_limit': 16777215}, []
    text = '\n'.join(l for l in text.splitlines() if not l.startswith('--'))
    for st in [s.strip() for s in re.split(r';\s*(?:\n|$)', text) if s.strip()]:
        if st.startswith('SET'):
            continue
        m = re.match(r'(?s)SELECT (.*) INTO @(\w+) (FROM .*)', st)
        if m:
            var[m[2]] = db.execute('select %s %s' % (m[1], m[3].replace('@spawn_limit', '16777215'))).fetchone()[0]
            continue
        st = re.sub(r'@(\w+)', lambda m: str(var[m[1]]), st)
        got = db.execute(st).fetchall()
        if st.startswith('SELECT'):
            out.append(got)
    return out


orig = snapshot()
assert [x[1] for x in run(check)[0]] == [54, 22, 5]
a = run(sql)[-1]
state = snapshot()
b = run(sql)[-1]
print('install readback', a, b)
assert a == b == [(left['GIL2A'], left['GIL2B'], 5)] and snapshot() == state
assert db.execute('select count(*) from creature_addon where guid not in (select guid from creature)').fetchone()[0] == 0
run(undo)
assert snapshot() == orig, 'undo differs'
run(undo)
assert snapshot() == orig, 'second undo differs'
print('offline run passed: install twice, undo (twice) restores every spawn, addon and template value')
# ---------------- preview
font = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 18)
im = Image.new('RGB', (1500, 560), (20, 22, 28))
d = ImageDraw.Draw(im)
for ox, L, title in ((0, b34, u'现在：地面 %d 只' % sum(1 for r in b34 if float(r['z']) < 50)), (750, a34, u'安装后：地面 %d 只' % sum(1 for r in a34 if float(r['z']) < 50))):
    P = lambda x, y: (ox + (1480 - (y - 0)) * 0 + (-y - (-1480)) * 4.6 + 10, (-1360 - x) * 2.6 + 40)
    xs = [float(r['x']) for r in b34 if float(r['z']) < 50]
    ys = [float(r['y']) for r in b34 if float(r['z']) < 50]
    k = min(710 / (max(ys) - min(ys) + 10), 500 / (max(xs) - min(xs) + 10))
    P = lambda x, y: (ox + 20 + (max(ys) + 5 - y) * k, 40 + (max(xs) + 5 - x) * k)
    for r in L:
        if float(r['z']) < 50:
            u, v = P(float(r['x']), float(r['y']))
            rad = (20 if L is b34 else DETECT) * k
            d.ellipse([u - rad, v - rad, u + rad, v + rad], outline=(120, 60, 60) if L is b34 else (60, 120, 80))
    for r in L:
        if float(r['z']) < 50:
            u, v = P(float(r['x']), float(r['y']))
            d.ellipse([u - 4, v - 4, u + 4, v + 4], fill=(255, 90, 90) if L is b34 else (110, 230, 140))
    d.text((ox + 10, 8), title + (u'(圈=主动攻击距离 %d 码)' % (20 if L is b34 else DETECT)), font=font, fill=(255, 255, 255))
im.save(J(W, 'preview.png'))
# ---------------- package
for n in ('01_check_gilaggro1a.sql', '02_world_gilaggro1a_v1.sql'):
    os.makedirs(J(PKG, u'01_服务端_SQL'), exist_ok=True)
    shutil.copyfile(J(W, 'sql', n), J(PKG, u'01_服务端_SQL', n))
for src, dst in ((J(W, 'sql', 'undo_gilaggro1a.sql'), J(PKG, u'02_撤销', 'undo_gilaggro1a.sql')), (J(W, 'preview.png'), J(PKG, u'预览', u'商人广场狼人分布对比.png')),
                 (J(W, 'build.py'), J(PKG, 'scripts', 'build.py')), (J(W, 'stat.py'), J(PKG, 'scripts', 'stat.py'))):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)
ground = lambda L, e: sum(1 for r in L if r['e'] == e and float(r['z']) < 50)
put(J(PKG, 'README_覆盖与测试说明.md'), u'''# GILAGGRO1A V1：吉尔尼斯狼人不再成群扑人

**只改服务端数据库，没有客户端文件。** 状态：离线检查通过，实机未测。前提：GIL2A V4 和 GIL2B V1 的 SQL 已执行。

## 原因

1. 第一批导入时照搬了零售数据里叠在一起的刷新点(零售用脚本分波出场，本服是同时出现)。商人广场有一处 5 只叠在 3 码内。
2. 主动攻击距离是默认的 20 码，广场上一只狼人 20 码内平均还有 %.1f 只，最多 %d 只。
3. 一只开打后会呼叫周围 10 码的同类。

## 改动

| 项目 | 原来 | 现在 |
|---|---|---|
| 暴怒的狼人(地面) | %d 只 | %d 只，彼此至少 10 码 |
| 军事区血牙狼人(地面) | %d 只 | %d 只，彼此至少 8 码 |
| 军事区血牙撕裂者(地面) | %d 只 | %d 只 |
| 主动攻击距离(同级) | 20 码 | %d 码；角色等级高时更短，最少 5 码 |
| 呼叫同伴 / 响应呼叫 | 会 | 都不会 |
| 游走范围 | 10 码 | %d 码 |

伤害、生命、经验、掉落、刷新时间没有改。屋顶上的狼人保留。

## 安装

1. 对 `acore_world` 执行 `01_服务端_SQL/01_check_gilaggro1a.sql`，应依次为 **54、22、5**。不符就停下发我(已装过本包时前两行会是 %d、%d)。
2. 停 worldserver。
3. 执行 `01_服务端_SQL/02_world_gilaggro1a_v1.sql`，读回应为 **%d、%d、5**。
4. 启动 worldserver。

## 测试

- `.go xyz -1451 1403 37 12654`(商人广场)，关掉 GM 模式，走进狼群。应当是一只一只地打，不再一拥而上。
- 任务 14093(杀 6 只)能做完，不用长时间等刷新。
- 军事区 `.go xyz -1730 1390 24 12654`：职业练习任务仍能完成。
- 看看是否偏少或偏多、攻击距离是否合适。

用范围技能打到多只时，它们仍会一起过来。

## 注意

重装 GIL2A 或 GIL2B 的安装 SQL 会恢复密集刷新，需要再执行一次本包的 02。

## 撤销

1. 停 worldserver。
2. 执行 `02_撤销/undo_gilaggro1a.sql`。
3. 启动 worldserver。
''' % (before[0], before[1], ground(rows, 34884), ground(keep, 34884), ground(rows, 35118), ground(keep, 35118), ground(rows, 35916), ground(keep, 35916), DETECT, WANDER,
       left['GIL2A'], left['GIL2B'], left['GIL2A'], left['GIL2B']))
put(J(PKG, 'CHECKLIST.md'), u'''# GILAGGRO1A 检查清单(2026-11-29)

| 项目 | 结果 | 证据 |
|---|---|---|
| 原因 | 叠放刷新 + 默认 20 码 + 呼救 10 码 | scripts/stat.py；Unit.cpp/Creature.cpp；worldserver.conf CreatureFamilyAssistanceRadius=10 |
| 攻击距离公式 | detection_range 减等级差，最少 5 码 | Creature::GetAggroRange |
| 呼救标志 | 0x02000000 不呼叫，0x04000000 不响应 | CreatureData.h |
| 任务数量 | 14093 需 6 只，保留 %d 只 | build.py |
| 类型检查 | 撤销 SQL 插入值 0 问题 | typecheck.py |
| 离线执行 | 装两次一致；撤销两次都还原全部刷新点、附加数据、模板值(sqlite 模拟) | build.py |
| 实机 | **未测** | |
''' % kept[34884])
put(J(PKG, 'memory.md'), u'''# GILAGGRO1A V1
- 2026-11-29 用户截图：暴怒的狼人成群扑人。
- 仅 world SQL：5 个狼人模板 detection_range=8、flags_extra|=0x06000000；删叠放刷新点 %d 行；游走 3。
- 状态：候选，实机未测。
- 重装 GIL2A/GIL2B SQL 后需重跑。
- 已读：协作说明末尾、port-retail-zone-end-to-end。开关文件清单不涉及。
''' % len(drop))
put(J(PKG, 'tutor.md'), u'''# 移植区域的怪物密度
1. 零售数据里同一位置多个刷新点常是脚本分波，本服会同时出现：导入时按最小间距去重(战斗怪 8-10 码)。
2. 检查每只怪主动攻击距离内还有几只；新手区用 detection_range 8 左右。
3. 新手怪设 flags_extra 0x02000000|0x04000000，避免呼救连锁。
4. 任务击杀数要仍然够刷。
''')
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
lines = []
for base, _, fs in os.walk(PKG):
    for f in fs:
        full = J(base, f)
        lines.append('%s  %s' % (sha(full), os.path.relpath(full, PKG).replace('\\', '/')))
put(J(PKG, 'SHA256SUMS.txt'), '\n'.join(sorted(lines, key=lambda x: x[66:])) + '\n')
assert all(sha(J(PKG, l[66:])) == l[:64] for l in lines)


def append(path, text):
    old = open(path, 'rb').read()
    nl = b'\r\n' if b'\r\n' in old else b'\n'
    extra = (b'' if old.endswith(b'\n') else nl) + text.encode('utf-8').replace(b'\n', nl)
    open(path, 'ab').write(extra)
    assert open(path, 'rb').read() == old + extra


append(J(WS, u'协作说明_并行开发.md'),
       u'| 2026-11-29 | Claude | GILAGGRO1A V1：吉尔尼斯(12654)狼人去叠放、攻击距离 8、不呼救 | 候选(实机未测) | 仅 world：creature_template 34884/35118/35456/35457/35916、creature/creature_addon 删 %d 行、游走 3；无客户端/DBC/Lua/EXE | 前提 GIL2A V4 + GIL2B V1；离线装两次与撤销通过 | 000Ascendupdate20261129/%s | 与 Codex 当日项目无交叉 |\n' % (len(drop), NAME))
append(J(WS, 'beascendskills', 'port-retail-zone-end-to-end', 'SKILL.md'), u'''
## 候选：移植区域怪物成群扑人(GILAGGRO1A V1，2026-11-29，实机未测)
- 零售叠放刷新点(脚本分波)照搬会同时出现；导入时按最小间距去重。
- 新手怪：detection_range 8、flags_extra 加 0x02000000|0x04000000(不呼叫、不响应同伴)。
- 周围友方 NPC 若带免疫标志(unit_flags 770)，怪只会打玩家，密度问题更明显。
''')
print('PACKAGED', PKG, '| files', len(lines), '| removed', len(drop), '| left', left)
