# -*- coding: utf-8 -*-
"""FADEQ1A V3: put Chief Saltfin on the spot the user chose, with the map mark and quest text to match."""
import io, os, sys, re, math, pickle, hashlib, shutil, sqlite3, subprocess

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
J = os.path.join
W = r'D:\_zsdc\fading\q1'
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
DAY = J(WS, '000Ascendupdate', '000Ascendupdate20261201')
NAME = u'claudefix_20261201_阶段FADEQ1A_V3_咸鳍头目移到破船平台_只装SQL_Claude'
PKG = J(DAY, NAME)
assert not os.path.exists(PKG)
D = pickle.load(open(J(W, 'built.pkl'), 'rb'))                 # as delivered in V2
old = next(s for s in D['spawns'] if s[0] == 9270106)
X, Y, Z, O = 286.11, -3184.94, -6.36, 5.14                     # the user's spot; ground measured -6.41
LOG = u'到锯齿海岸西南头搁浅的破船旁击杀咸鳍头目。'
DESC = u'鱼人不会自己想到去挖石头。有个大个子在领着它们，水手们叫它咸鳍头目。$B$B它守在锯齿海岸西南头，那艘搁浅破船旁边的平地上。这家伙比手下结实得多，带足药水和面包再去。'
row = next(q for q in D['quests'] if q['ID'] == 927011)
q = lambda s: "'" + s.replace("'", "''") + "'"


def sql_for(x, y, z, o, wander, log, desc, point):
    return [
        "UPDATE `creature` SET `position_x` = %.3f, `position_y` = %.3f, `position_z` = %.3f, `orientation` = %.4f, `wander_distance` = %d, `MovementType` = %d WHERE `id1` = 9270106 AND `map` = 907 AND `Comment` = 'FADEQ1A 9270106';" % (x, y, z, o, wander, 1 if wander else 0),
        "UPDATE `quest_poi_points` SET `X` = %d, `Y` = %d WHERE `QuestID` = 927011 AND `Idx1` = 1;" % point,
        "UPDATE `quest_template` SET `LogDescription` = %s, `QuestDescription` = %s WHERE `ID` = 927011;" % (q(log), q(desc)),
        "UPDATE `quest_template_locale` SET `Objectives` = %s, `Details` = %s WHERE `ID` = 927011 AND `locale` = 'zhCN';" % (q(log), q(desc))]


readback = ("SELECT (SELECT COUNT(*) FROM `creature` WHERE `id1` = 9270106 AND `map` = 907 AND ABS(`position_x` - 286.11) < 0.1 AND ABS(`position_y` + 3184.94) < 0.1) AS chief_at_new_spot_must_be_1,\n"
            "       (SELECT COUNT(*) FROM `quest_poi_points` WHERE `QuestID` = 927011 AND `Idx1` = 1 AND `X` = 286 AND `Y` = -3185) AS map_mark_must_be_1,\n"
            "       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` = 927011 AND `LogDescription` = %s) AS quest_text_must_be_1;" % q(LOG))
install = (u'-- FADEQ1A V3 (Claude) - 咸鳍头目移到破船旁的平台。前提：FADEQ1A V2 已装。停 worldserver 后在 acore_world 执行，可重复执行。最后一行应为 1、1、1。\nSET NAMES utf8mb4;\n'
           + '\n'.join(sql_for(X, Y, Z, O, 0, LOG, DESC, (286, -3185))) + '\n' + readback + '\n')
undo = (u'-- 撤销 FADEQ1A V3：回到 V2 的位置和文字 (停服执行，acore_world)。\nSET NAMES utf8mb4;\n'
        + '\n'.join(sql_for(old[1], old[2], old[3], old[4], old[5], row['LogDescription'], row['QuestDescription'], (round(old[1]), round(old[2])))) + '\n')
# offline: run against stand-in rows, twice, then undo
db = sqlite3.connect(':memory:')
db.execute('create table creature (id1, map, Comment, position_x, position_y, position_z, orientation, wander_distance, MovementType)')
db.execute('create table quest_poi_points (QuestID, Idx1, Idx2, X, Y)')
db.execute('create table quest_template (ID, LogDescription, QuestDescription)')
db.execute('create table quest_template_locale (ID, locale, Objectives, Details)')
db.execute("insert into creature values (9270106, 907, 'FADEQ1A 9270106', ?, ?, ?, ?, ?, 1)", old[1:6])
db.execute('insert into quest_poi_points values (927011, 0, 0, 1, 1)')
db.execute('insert into quest_poi_points values (927011, 1, 0, ?, ?)', (round(old[1]), round(old[2])))
db.execute('insert into quest_template values (927011, ?, ?)', (row['LogDescription'], row['QuestDescription']))
db.execute("insert into quest_template_locale values (927011, 'zhCN', ?, ?)", (row['LogDescription'], row['QuestDescription']))
snap = lambda: [db.execute('select * from %s order by 1, 2, 3' % t).fetchall() for t in ('creature', 'quest_poi_points', 'quest_template', 'quest_template_locale')]


def run(text):
    last = None
    for s in re.split(r';\s*\n', '\n'.join(l for l in text.splitlines() if not l.startswith('--'))):
        if s.strip() and not s.strip().startswith('SET '):
            last = db.execute(s.strip().rstrip(';')).fetchall()
    return last


before = snap()
assert run(install) == [(1, 1, 1)]
once = snap()
assert run(install) == [(1, 1, 1)] and snap() == once
assert db.execute('select X from quest_poi_points where Idx1 = 0').fetchone()[0] == 1, 'the turn-in mark must not move'
run(undo)
after = snap()
assert after[1:] == before[1:] and all(abs(a - b) < 0.001 for a, b in zip(after[0][0][3:8], before[0][0][3:8])), (before, after)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(text.encode('utf-8') if isinstance(text, str) else text)


write(J(PKG, u'01_服务端_SQL', '01_world_fadeq1a_v3.sql'), install)
write(J(PKG, u'02_撤销', 'undo_fadeq1a_v3.sql'), undo)
os.makedirs(J(PKG, 'scripts'))
for f in ('v3.py', 'coast.py'):
    shutil.copyfile(J(W, f), J(PKG, 'scripts', f))
write(J(PKG, u'README_覆盖与测试说明.md'), u'''# FADEQ1A V3：咸鳍头目移到破船旁的平台

状态：离线检查通过，**实机未测**。只改服务端数据库。前提：FADEQ1A V2 已装。

## 版本
|版本|内容|
|---|---|
|V2|第一批完整内容|
|V3|只改任务 11：头目位置、地图标记、任务文字|

## 改动
- 头目放到你给的位置 `.go xyz 286.11 -3184.94 -6.41 907 5.14`，原地站着不乱走。实测该点地面高度 -6.41。
- 原来的刷新点在水边(离水面不到 0.3 码)，不好找。
- 任务地图标记移过去；任务文字改为"西南头搁浅的破船旁的平地上"。
- 附近最近的其他怪物在 70 码外。

## 安装
1. 停 worldserver。
2. world 库执行 `01_服务端_SQL/01_world_fadeq1a_v3.sql`，最后一行应为 **1、1、1**。
3. 启动 worldserver，删客户端 `Cache`(任务文字有缓存)。

## 测试
`.go xyz 286.11 -3184.94 -6.41 907 5.14`：头目应站在平台上；按 M 任务 11 的标记应在这里；击杀后计数。

## 撤销
停服执行 `02_撤销/undo_fadeq1a_v3.sql`。
''')
write(J(PKG, 'memory.md'), u'# FADEQ1A V3\n- 2026-12-01 用户给坐标要求挪咸鳍头目(原点在水边找不到)。仅 UPDATE 任务 11 相关行；离线两次执行与撤销通过；实机未测。生成源 build.py 已同步该位置。\n')
sha = lambda b: hashlib.sha256(b).hexdigest()
lines = []
for base_, _, fs in os.walk(PKG):
    for f_ in fs:
        full_ = J(base_, f_)
        lines.append('%s  %s' % (sha(open(full_, 'rb').read()), os.path.relpath(full_, PKG).replace('\\', '/')))
write(J(PKG, 'SHA256SUMS.txt'), '\n'.join(sorted(lines, key=lambda s: s[66:])) + '\n')
line = u'| 2026-12-01 | Claude | FADEQ1A V3：咸鳍头目移到用户指定的破船平台(地图标记与任务文字同步) | 候选(实机未测) | 仅 world SQL(任务 927011 与其头目刷新行) | 离线两次执行与撤销通过；落点地面实测一致 | 000Ascendupdate/000Ascendupdate20261201/%s | 前提 V2 |\n' % NAME
p = J(WS, u'协作说明_并行开发.md')
b = open(p, 'rb').read()
assert b.endswith(b'\n') and u'FADEQ1A V3'.encode('utf-8') not in b
open(p, 'ab').write(line.replace(u'\n', u'\r\n').encode('utf-8'))
# keep the generator in step, so later batches keep this spot and wording
s = io.open(J(W, 'build.py'), encoding='utf-8').read()
mark = 'GRAVE = camp('
assert s.count(mark) == 1 and 'user-chosen spot' not in s
s = s.replace(mark, "spawns[:] = [(e, %.2f, %.2f, %.2f, %.2f, 0, r) if e == CHIEF else (e, x, y, z, o, w, r) for e, x, y, z, o, w, r in spawns]      # user-chosen spot\n" % (X, Y, Z, O) + mark)
io.open(J(W, 'build.py'), 'w', encoding='utf-8').write(s)
t = io.open(J(W, 'quests.py'), encoding='utf-8').read()
a_ = t.index(u'    927011: (u')
b_ = t.index(u'    927012: (u')
seg = t[a_:b_]
seg = seg.replace(u'到锯齿海岸击杀咸鳍头目。', LOG).replace(u'它待在锯齿海岸最南头靠水的地方。', u'它守在锯齿海岸西南头，那艘搁浅破船旁边的平地上。')
assert LOG in seg and u'破船旁边的平地上' in seg
io.open(J(W, 'quests.py'), 'w', encoding='utf-8').write(t[:a_] + seg + t[b_:])
print(PKG)
