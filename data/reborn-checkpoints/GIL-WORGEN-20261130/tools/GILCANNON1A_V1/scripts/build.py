# -*- coding: utf-8 -*-
"""GILCANNON1A: the Rebel Cannons become rideable vehicles, quest 14218 asks for 80 kills, more worgen in the field of fire."""
import io, os, sys, re, math, glob, pickle, sqlite3, struct, hashlib, shutil, subprocess

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
W = r'D:\_zsdc\gil\cannon'
B4 = r'D:\_zsdc\gil\b4'
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
DAY = J(WS, '000Ascendupdate', '000Ascendupdate20261129')
NAME = u'claudefix_20261129_阶段GILCANNON1A_V1_吉尔尼斯叛军火炮改为可乘坐开炮_血与灰烬80只_Claude'
PKG = J(DAY, NAME)
assert not os.path.exists(PKG), 'package exists'
OLD = glob.glob(J(DAY, u'claudefix_*GIL4A_V1_*'))[0]
rd = lambda p: open(p, 'rb').read()
sha = lambda b: hashlib.sha256(b).hexdigest()
text = lambda p: open(p, encoding='utf-8').read()
CODE = J(WS, 'beascendcode', 'AzerothCore-wotlk-with-PlayerBots-NPCBots', 'data', 'sql', 'base', 'db_world')
MAP, QUEST, STALKER, NEW, OLDGO, STOCK, KILLS = 12654, 14218, 35229, 9196400, 9196400, 28833, 80
old = text(glob.glob(J(OLD, '05_*', '02_world_gil4a_v1.sql'))[0])
S = pickle.load(open(J(B4, 'sql.pkl'), 'rb'))
D = pickle.load(open(J(B4, 'data.pkl'), 'rb'))
assert not [p for p in glob.glob(J(WS, '000Ascendupdate', '*', '*', '*', '*.sql')) if 'GILCANNON' not in p and re.search(r'creature_template`[^;]*\(%d,' % NEW, text(p) if os.path.getsize(p) < 3000000 else '', re.S)]
assert '\n(%d,' % NEW not in text(J(CODE, 'creature_template.sql'))
# ------------------------------------------------------------------ the old objects tell where the cannons stand
guns = [(float(m[1]), float(m[2]), float(m[3]), float(m[4])) for m in re.finditer(r"\(@o \+ \d+, %d, 12654, 1, 1, (-?[\d.]+), (-?[\d.]+), (-?[\d.]+), ([\d.]+)," % OLDGO, old)]
assert len(guns) == 3, guns
lib = {'__name__': 'cross_lib'}
exec(text(r'D:\_zsdc\gil\gate2\cross.py').split("if __name__ == '__main__':")[0].replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", ''), lib)
floor = [None] * 3
for pos, rot, scale, box, name in lib['spawns']():
    if math.hypot(lib['MID'] - pos[0] - guns[0][0], lib['MID'] - pos[1] - guns[0][1]) > 200:
        continue
    M = lib['matrix'](rot)
    for tri in lib['triangles'](name):
        w = []
        for v in tri:
            p = [sum(M[i][k] * v[k] for k in range(3)) * scale + pos[i] for i in range(3)]
            w.append((lib['MID'] - p[0], lib['MID'] - p[1], p[2]))
        a, b, c = w
        for n, (x, y, z, _) in enumerate(guns):
            den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(den) < 1e-9:
                continue
            u = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / den
            v = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / den
            if u >= -1e-5 and v >= -1e-5 and u + v <= 1 + 1e-5:
                h = u * a[2] + v * b[2] + (1 - u - v) * c[2]
                if abs(h - z) < 1.5 and (floor[n] is None or h > floor[n]):
                    floor[n] = h
print('cannon floor (navmesh -> collision):', [(round(g[2], 2), f and round(f, 2)) for g, f in zip(guns, floor)])
spots = [(x, y, (f if f is not None else z) + 0.05, o) for (x, y, z, o), f in zip(guns, floor)]
# ------------------------------------------------------------------ more worgen in front of the guns
have = [(int(m[1]), (float(m[2]), float(m[3]), float(m[4]))) for m in re.finditer(r"\(@g \+ \d+, (\d+), 12654, 1, 1, \d, (-?[\d.]+), (-?[\d.]+), (-?[\d.]+),", old)]
stalkers = [p for e, p in have if e == STALKER]
others = [(p, 20 if e in (35618, 35566) else 14 if e == 35627 else 18) for e, p in have if e != STALKER]
pos = lambda r: (float(r['position_x']), float(r['position_y']), float(r['position_z']))
retail = {r['guid']: r for r in D['mine'] + D['near'] if r['id'] == str(STALKER) and r['PhaseId'] in ('0', '40379') and float(r['position_z']) < 60}
field = [pos(r) for r in retail.values() if min(math.dist(pos(r)[:2], g[:2]) for g in spots) <= 90]
cx = sum(p[0] for p in field) / len(field)
cy = sum(p[1] for p in field) / len(field)
gx = sum(g[0] for g in spots) / 3
gy = sum(g[1] for g in spots) / 3
face = (cx - gx, cy - gy)
extra = []
for r in sorted(retail.values(), key=lambda r: (min(math.dist(pos(r)[:2], g[:2]) for g in spots), r['guid'])):
    p = pos(r)
    near = min(math.dist(p[:2], g[:2]) for g in spots)
    if not 24 <= near <= 90 or (p[0] - gx) * face[0] + (p[1] - gy) * face[1] <= 0 or not -1760 < p[0] < -1440:
        continue
    if any(math.dist(p, o) < d for o, d in others) or any(math.dist(p, o) < 7 for o in stalkers + [pos(e) for e in extra]):
        continue
    extra.append(r)
    if len(extra) == 40:
        break
total = sum(1 for p in stalkers + [pos(e) for e in extra] if min(math.dist(p[:2], g[:2]) for g in spots) <= 90)
print('field centre', (round(cx), round(cy)), '| existing stalkers', len(stalkers), '| added', len(extra), '| within 90 yd of the guns', total)
assert len(extra) >= 15 and total >= 40, (len(extra), total)
# ------------------------------------------------------------------ SQL
q = lambda s: "'" + s.replace("'", "''") + "'"
GNAME = u'Rebel Cannon 叛军火炮'
LOG_ZH = u'点击广场上的叛军火炮坐上去开炮(技能栏第1个)，消灭80只血牙猎手。也可以亲自动手。'
OBJ = u'消灭血牙猎手'
oldlog = re.search(r"\(%d, 2, [^\n]*" % QUEST, old)[0]
oldzh = re.search(r"\(%d, 'zhCN', '[^']*', '((?:[^']|'')*)', '((?:[^']|'')*)'" % QUEST, old)
assert oldzh and u'消灭20只血牙猎手' in oldzh[2], oldzh and oldzh[2]
old_log_zh = oldzh[2]
cols = ('entry', 'name', 'subname', 'IconName', 'minlevel', 'maxlevel', 'exp', 'faction', 'npcflag', 'speed_walk', 'speed_run', 'rank', 'DamageModifier', 'BaseAttackTime', 'RangeAttackTime', 'unit_class', 'unit_flags',
        'unit_flags2', 'type', 'VehicleId', 'AIName', 'MovementType', 'HealthModifier', 'ManaModifier', 'ArmorModifier', 'ExperienceModifier', 'RegenHealth', 'flags_extra', 'ScriptName')
base = text(J(CODE, 'creature_template.sql'))
bcols = re.findall(r'^\s+`(\w+)`\s', base[base.index('CREATE TABLE'):base.index(') ENGINE')], re.M)
brow = re.findall(r"'(?:[^'\\]|\\.|'')*'|[^,]+", re.search(r'^\(%d,.*$' % STOCK, base, re.M)[0].rstrip(',;')[1:-1])
stock = dict(zip(bcols, brow))
assert stock['VehicleId'] == '139' and not set(cols) - set(bcols), set(cols) - set(bcols)
mine = dict(entry=NEW, name=q(GNAME), subname="''", IconName="'vehichleCursor'", minlevel=20, maxlevel=20, faction=35, npcflag=16777216, HealthModifier=30, ExperienceModifier=0, ScriptName="''", AIName="''")
row = ', '.join(str(mine.get(c, stock[c])) for c in cols)
sql = [u'-- GILCANNON1A V1 (Claude) - 叛军火炮改为可乘坐的载具，《血与灰烬》80 只，炮前加怪。前提：GIL4A V1 已装。停 worldserver，在 acore_world 执行，再启动。可重复执行。',
       u'-- 重装 GIL4A 的 SQL 会换回点击式火炮，需要再执行本文件。',
       u'SET NAMES utf8mb4;', u'SET @spawn_limit := 16777215;',
       u"DELETE FROM `gameobject` WHERE `map` = %d AND `id` = %d;" % (MAP, OLDGO),
       u'DELETE FROM `gameobject_template` WHERE `entry` = %d;' % OLDGO,
       u'DELETE FROM `creature_template` WHERE `entry` = %d;' % NEW,
       u'INSERT INTO `creature_template` (%s) VALUES\n(%s);' % (', '.join('`%s`' % c for c in cols), row),
       u"DELETE FROM `creature_template_locale` WHERE `entry` = %d AND `locale` = 'zhCN';" % NEW,
       u"INSERT INTO `creature_template_locale` (`entry`, `locale`, `Name`, `Title`) VALUES\n(%d, 'zhCN', '叛军火炮', '');" % NEW,
       u'DELETE FROM `creature_template_model` WHERE `CreatureID` = %d;' % NEW,
       u'INSERT INTO `creature_template_model` (`CreatureID`, `Idx`, `CreatureDisplayID`, `DisplayScale`, `Probability`) VALUES\n(%d, 0, 25723, 1, 1);' % NEW,
       u'DELETE FROM `creature_template_movement` WHERE `CreatureId` = %d;' % NEW,
       u'INSERT INTO `creature_template_movement` (`CreatureId`, `Ground`, `Swim`, `Flight`, `Rooted`, `Chase`, `Random`, `InteractionPauseTimer`) VALUES\n(%d, 1, 1, 0, 1, 0, 0, 0);' % NEW,
       u'DELETE FROM `creature_template_spell` WHERE `CreatureID` = %d;' % NEW,
       u'INSERT INTO `creature_template_spell` (`CreatureID`, `Index`, `Spell`) VALUES\n(%d, 0, 52435);' % NEW,
       u'DELETE FROM `npc_spellclick_spells` WHERE `npc_entry` = %d;' % NEW,
       u'INSERT INTO `npc_spellclick_spells` (`npc_entry`, `spell_id`, `cast_flags`, `user_type`) VALUES\n(%d, 46598, 1, 0);' % NEW,
       u'DELETE FROM `conditions` WHERE `SourceTypeOrReferenceId` = 18 AND `SourceGroup` = %d;' % NEW,
       u"INSERT INTO `conditions` (`SourceTypeOrReferenceId`, `SourceGroup`, `SourceEntry`, `SourceId`, `ElseGroup`, `ConditionTypeOrReference`, `ConditionTarget`, `ConditionValue1`, `ConditionValue2`, `ConditionValue3`, `NegativeCondition`, `ErrorType`, `ErrorTextId`, `ScriptName`, `Comment`) VALUES\n"
       u"(18, %d, 46598, 0, 0, 9, 0, %d, 0, 0, 0, 0, 0, '', 'GILCANNON1A board while By Blood and Ash is open');" % (NEW, QUEST),
       u"DELETE FROM `creature` WHERE `map` = %d AND `Comment` LIKE 'GILCANNON1A %%';" % MAP,
       u'SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;']
srows = [u"(@g + %d, %d, %d, 1, 1, 0, %.3f, %.3f, %.3f, %.4f, 30, 0, 0, 'GILCANNON1A gun')" % (n + 1, NEW, MAP, g[0], g[1], g[2], g[3]) for n, g in enumerate(spots)]
for r in extra:
    p = pos(r)
    wander = int(r.get('MovementType') or 0) == 1 and float(r.get('wander_distance') or 0) > 0
    srows.append(u"(@g + %d, %d, %d, 1, 1, 0, %.3f, %.3f, %.3f, %.4f, 15, %d, %d, 'GILCANNON1A worgen')" % (len(srows) + 1, STALKER, MAP, p[0], p[1], p[2], float(r['orientation']), 3 if wander else 0, 1 if wander else 0))
sql.append(u'INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`) VALUES\n%s;' % u',\n'.join(srows))
sql.append(u"UPDATE `creature` SET `spawntimesecs` = 15 WHERE `map` = %d AND `id1` = %d AND `Comment` = 'GIL4A %d';" % (MAP, STALKER, STALKER))
sql.append(u"UPDATE `quest_template` SET `RequiredNpcOrGoCount1` = %d, `LogDescription` = %s WHERE `ID` = %d;" % (KILLS, q(LOG_ZH), QUEST))
sql.append(u"UPDATE `quest_template_locale` SET `Objectives` = %s WHERE `ID` = %d AND `locale` = 'zhCN';" % (q(LOG_ZH), QUEST))
sql.append(u"SELECT (SELECT COUNT(*) FROM `creature_template` WHERE `entry` = %(n)d) AS cannon_template_must_be_1,\n"
           u"       (SELECT COUNT(*) FROM `creature` WHERE `map` = %(m)d AND `Comment` = 'GILCANNON1A gun') AS cannons_must_be_3,\n"
           u"       (SELECT COUNT(*) FROM `creature` WHERE `map` = %(m)d AND `Comment` = 'GILCANNON1A worgen') AS added_worgen_must_be_%(w)d,\n"
           u"       (SELECT COUNT(*) FROM `npc_spellclick_spells` WHERE `npc_entry` = %(n)d) AS boarding_must_be_1,\n"
           u"       (SELECT COUNT(*) FROM `gameobject` WHERE `map` = %(m)d AND `id` = %(n)d) AS old_objects_must_be_0,\n"
           u"       (SELECT `RequiredNpcOrGoCount1` FROM `quest_template` WHERE `ID` = %(q)d) AS kills_must_be_%(k)d;" % dict(n=NEW, m=MAP, w=len(extra), q=QUEST, k=KILLS))
sql = u'\n'.join(sql) + u'\n'
check = u'''-- GILCANNON1A 安装前检查(只读，acore_world)。应为 1、0、1。不符就先别安装，把结果发给我。
SET NAMES utf8mb4;
SELECT (SELECT COUNT(*) FROM `quest_template` WHERE `ID` = %d AND `RequiredNpcOrGo1` = %d) AS quest_from_gil4a_must_be_1,
       (SELECT COUNT(*) FROM `creature_template` WHERE `entry` = %d AND `name` <> %s) AS foreign_creature_must_be_0,
       (SELECT COUNT(*) FROM `creature_template` WHERE `entry` = %d) AS stalker_must_be_1;
''' % (QUEST, STALKER, NEW, q(GNAME), STALKER)
# undo: back to the GIL4A state
old_go_tpl = re.search(r"\(%d, 10, 245, [^\n]*?\)(?=[;,])" % OLDGO, old)[0]
go_cols = re.search(r'INSERT INTO `gameobject_template` \(([^)]*)\)', old)[1]
go_rows = re.findall(r"\(@o \+ \d+, %d, 12654, [^\n]*?'GIL4A %d'\)" % (OLDGO, OLDGO), old)
go_ins_cols = re.search(r'INSERT INTO `gameobject` \(([^)]*)\)', old)[1]
undo = u'\n'.join([u'-- 撤销 GILCANNON1A：停 worldserver，在 acore_world 执行。回到 GIL4A 的点击式火炮和 20 只。另需把 GIL4A 包里的 RebornGilneasDusk.lua 覆盖回 lua_scripts。', u'SET NAMES utf8mb4;', u'SET @spawn_limit := 16777215;',
                   u"DELETE FROM `creature` WHERE `map` = %d AND `Comment` LIKE 'GILCANNON1A %%';" % MAP] +
                  [u'DELETE FROM `%s` WHERE `%s` = %d;' % (t, k, NEW) for t, k in (('creature_template', 'entry'), ('creature_template_model', 'CreatureID'), ('creature_template_movement', 'CreatureId'),
                                                                                  ('creature_template_spell', 'CreatureID'), ('npc_spellclick_spells', 'npc_entry'))] +
                  [u"DELETE FROM `creature_template_locale` WHERE `entry` = %d AND `locale` = 'zhCN';" % NEW,
                   u'DELETE FROM `conditions` WHERE `SourceTypeOrReferenceId` = 18 AND `SourceGroup` = %d;' % NEW,
                   u"UPDATE `creature` SET `spawntimesecs` = 30 WHERE `map` = %d AND `id1` = %d AND `Comment` = 'GIL4A %d';" % (MAP, STALKER, STALKER),
                   u"UPDATE `quest_template` SET `RequiredNpcOrGoCount1` = 20, `LogDescription` = '%s' WHERE `ID` = %d;" % (old_log_zh, QUEST),
                   u"UPDATE `quest_template_locale` SET `Objectives` = '%s' WHERE `ID` = %d AND `locale` = 'zhCN';" % (old_log_zh, QUEST),
                   u'DELETE FROM `gameobject_template` WHERE `entry` = %d;' % OLDGO,
                   u'INSERT INTO `gameobject_template` (%s) VALUES\n%s;' % (go_cols, old_go_tpl),
                   u"DELETE FROM `gameobject` WHERE `map` = %d AND `id` = %d;" % (MAP, OLDGO),
                   u'SELECT COALESCE(MAX(`guid`), 0) INTO @o FROM `gameobject` WHERE `guid` < @spawn_limit;',
                   u'INSERT INTO `gameobject` (%s) VALUES\n%s;' % (go_ins_cols, u',\n'.join(go_rows))]) + u'\n'
os.makedirs(J(W, 'sql'), exist_ok=True)
for n, s in (('01_check_gilcannon1a.sql', check), ('02_world_gilcannon1a_v1.sql', sql), ('undo_gilcannon1a.sql', undo)):
    open(J(W, 'sql', n), 'w', encoding='utf-8', newline='\n').write(s)
for n in ('02_world_gilcannon1a_v1.sql', 'undo_gilcannon1a.sql'):
    r = subprocess.run([sys.executable, r'D:\_zsdc\gil\b1\typecheck.py', J(W, 'sql', n)], capture_output=True, text=True, encoding='utf-8', errors='replace')
    print(r.stdout.strip().splitlines()[-1])
    assert 'problems 0 distinct 0' in r.stdout, r.stdout + r.stderr
# ------------------------------------------------------------------ Lua: the batch script without the clickable cannon
lua = text(glob.glob(J(OLD, '04_*', 'lua_scripts', 'RebornGilneasDusk.lua'))[0])
a, b = lua.index('RegisterGameObjectEvent(CANNON'), len(lua)
lua = lua[:a].rstrip() + '\n'
for dead in ('local CANNON, ASSAULT, STALKER = 9196400, 14218, 35229\n', 'local RANGE, SHOTS, RELOAD = 45, 5, 10      -- 火炮射程(码)、每炮最多击杀、装填秒数\n',
             'local ready = {}                            -- 火炮编号 -> 可再次开火的时间\n'):
    assert lua.count(dead) == 1, dead
    lua = lua.replace(dead, '')
head = u'--  2. 14218《血与灰烬》：点击叛军火炮，轰杀附近的血牙猎手。\n'
assert lua.count(head) == 1
lua = lua.replace(head, u'--  2. 14218《血与灰烬》：火炮是数据库里的载具，不需要脚本(GILCANNON1A)。\n')
assert 'CANNON,' not in lua and 'ready[' not in lua
open(J(W, 'sql', 'RebornGilneasDusk.lua'), 'w', encoding='utf-8', newline='\n').write(lua)
t = text(J(B4, 'test_lua.py'))
t = t.replace(r"D:\_zsdc\gil\b4\sql\RebornGilneasDusk.lua", r"D:\_zsdc\gil\cannon\sql\RebornGilneasDusk.lua")
t = t.replace("check('three hooks', g.GOSSIP[35753][1] == 1 and g.CREATURE[35566][1] == 31 and g.OBJECT[9196400][1] == 14)",
              "check('two hooks, no object hook left', g.GOSSIP[35753][1] == 1 and g.CREATURE[35566][1] == 31 and g.OBJECT[9196400] is None)")
t = t.replace("hello, accept, use = g.GOSSIP[35753][2], g.CREATURE[35566][2], g.OBJECT[9196400][2]", "hello, accept = g.GOSSIP[35753][2], g.CREATURE[35566][2]")
t = t[:t.index("c = g.Cannon(1,")] + "print('Lua 5.2 checks passed:', len(passed))\n"
open(J(W, 'test_lua.py'), 'w', encoding='utf-8', newline='\n').write(t)
r = subprocess.run([sys.executable, J(W, 'test_lua.py')], capture_output=True, text=True, encoding='utf-8', errors='replace')
print(r.stdout.strip())
assert 'checks passed' in r.stdout, r.stderr
# ------------------------------------------------------------------ offline run on top of GIL4A: install twice, undo
COLS = pickle.load(open(r'D:\_zsdc\gil\b1\cols.pkl', 'rb'))
db = sqlite3.connect(':memory:')
tables = sorted(set(re.findall(r'(?:INTO|FROM|UPDATE) `(\w+)`', old + sql + check)))
for t_ in tables:
    s = text(J(CODE, t_ + '.sql'))
    c = re.findall(r'^\s+`(\w+)`\s', s[s.index('CREATE TABLE'):s.index(') ENGINE')], re.M)
    db.execute('create table `%s` (%s)' % (t_, ', '.join('`%s` default 0' % x for x in c)))


def statements(body):
    body = '\n'.join(l for l in body.splitlines() if not l.startswith('--'))
    out, cur, inq, i = [], '', False, 0
    while i < len(body):
        ch = body[i]
        if inq:
            if ch == '\\':
                cur += body[i:i + 2]
                i += 2
                continue
            if ch == "'":
                inq = False
        elif ch == "'":
            inq = True
        elif ch == ';':
            out.append(cur)
            cur = ''
            i += 1
            continue
        cur += ch
        i += 1
    return [s.strip() for s in out if s.strip()]


def run(body):
    var, last = {'@spawn_limit': 16777215, '@g': 0, '@o': 0}, None
    for s in statements(body):
        if s.startswith('SET '):
            continue
        m = re.match(r'SELECT COALESCE\(MAX\(`guid`\), 0\) INTO (@\w+) FROM `(\w+)` WHERE `guid` < @spawn_limit', s)
        if m:
            var[m.group(1)] = db.execute('select coalesce(max(guid),0) from %s' % m.group(2)).fetchone()[0]
            continue
        if s.startswith('SELECT IF('):
            continue
        for k in ('@spawn_limit', '@g', '@o'):
            s = re.sub(re.escape(k) + r'\b', str(var[k]), s)
        s = re.sub(r"'((?:[^'\\]|\\.|'')*)'", lambda m: "'" + m.group(1).replace("\\'", "''").replace('\\\\', '\\') + "'", s)
        last = db.execute(s).fetchall()
    return last


run(old)


def snap():
    out = {}
    for t_ in tables:
        c = [x[1] for x in db.execute('pragma table_info(`%s`)' % t_)]
        keep = [i for i, x in enumerate(c) if not (t_ in ('creature', 'gameobject') and x == 'guid')]
        out[t_] = sorted(repr(tuple(float(r[i]) if isinstance(r[i], (int, float)) else r[i] for i in keep)) for r in db.execute('select * from `%s`' % t_))
    return out


before = snap()
assert run(check)[0] == (1, 0, 1), run(check)
first = run(sql)
once = snap()
second = run(sql)
want = (1, 3, len(extra), 1, 0, KILLS)
print('install readback', first[0], second[0])
assert first == second and first[0] == want and snap() == once, (first, second, want)
assert not db.execute('select guid, count(*) from creature group by guid having count(*) > 1').fetchall()
run(undo)
after = snap()
assert after == before, {t_: (len(before[t_]), len(after[t_]), [x for x in after[t_] if x not in before[t_]][:1]) for t_ in tables if after[t_] != before[t_]}
print('offline run passed: install twice over GIL4A, undo gives the GIL4A rows back')


# ------------------------------------------------------------------ package
def put(path, body):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='\n').write(body)


def copy(src, *dst):
    to = J(PKG, *dst)
    os.makedirs(os.path.dirname(to), exist_ok=True)
    shutil.copyfile(src, to)


for f in ('01_check_gilcannon1a.sql', '02_world_gilcannon1a_v1.sql'):
    copy(J(W, 'sql', f), u'01_服务端_SQL', f)
copy(J(W, 'sql', 'RebornGilneasDusk.lua'), u'02_覆盖到服务端lua_scripts', 'RebornGilneasDusk.lua')
copy(J(W, 'sql', 'undo_gilcannon1a.sql'), u'03_撤销', 'undo_gilcannon1a.sql')
copy(glob.glob(J(OLD, '04_*', 'lua_scripts', 'RebornGilneasDusk.lua'))[0], u'03_撤销', u'覆盖回lua_scripts', 'RebornGilneasDusk.lua')
for f in ('build.py', 'test_lua.py'):
    copy(J(W, f), 'scripts', f)
put(J(PKG, u'README_覆盖与测试说明.md'), u'''# GILCANNON1A V1：叛军火炮坐上去开炮，《血与灰烬》改为 80 只

**服务端：world 数据库 + 覆盖 1 个 Lua。没有客户端文件、DBC 或程序。** 状态：离线检查通过，实机未测。

前提：GIL4A V1 已装。

## 为什么杀了不计数

上一版点火炮是脚本直接把狼人杀掉，服务器不把这种击杀算在你头上。现在炮弹是你开的，击杀正常计数。

## 改动

| 项目 | 现在 |
|---|---|
| 火炮 | 3 门改成可乘坐的炮(用客户端现成的血色大炮)。接着任务时点它就坐上去 |
| 开炮 | 技能栏第 1 个。鼠标调整朝向和仰角，射程约 135 码，爆炸半径 12 码，间隔 0.5 秒，一炮能放倒范围内的狼人 |
| 下炮 | 点界面上的离开载具按钮 |
| 任务数量 | 20 只改为原版的 **80 只** |
| 怪物 | 炮前加 %(w)d 只血牙猎手；这一带的猎手刷新时间改为 15 秒 |

只有《血与灰烬》进行中才能上炮；做完后坐不上去是正常的。

## 安装

1. 对 `acore_world` 执行 `01_服务端_SQL/01_check_gilcannon1a.sql`，应为 **1、0、1**。不符就停下，把结果发我。
2. 停 worldserver。
3. 执行 `01_服务端_SQL/02_world_gilcannon1a_v1.sql`，读回应为 **1、3、%(w)d、1、0、80**。
4. 把 `02_覆盖到服务端lua_scripts/RebornGilneasDusk.lua` 覆盖到服务端 `lua_scripts` 目录。
5. 删除客户端 `Cache` 目录(刷新任务数量和说明)，启动 worldserver。

已经接着任务的角色不用放弃重接。

## 测试(关掉 GM 模式)

`.go xyz %(x).0f %(y).0f %(z).0f 12654`

- 鼠标移到炮上是否是乘坐光标，点击能否坐上去，炮有没有悬空或陷进地里。
- 技能栏是否出现开炮技能；炮弹能否越过前面的石栏打到广场。
- 击杀是否计入 0/80；能否下炮。
- 80 只用时是否合适。嫌多或嫌少告诉我，改一个数字即可。

## 撤销

1. 停 worldserver。
2. 执行 `03_撤销/undo_gilcannon1a.sql`。
3. 把 `03_撤销/覆盖回lua_scripts` 里的文件覆盖回去。
4. 删除客户端 `Cache`，启动 worldserver。

以后重装 GIL4A 的 SQL 会换回点击式火炮，需要再执行本包。
''' % dict(w=len(extra), x=spots[0][0] + 4, y=spots[0][1] - 3, z=spots[0][2] + 3))
put(J(PKG, 'CHECKLIST.md'), u'''# GILCANNON1A 检查清单(2026-11-29)

| 项目 | 结果 | 证据 |
|---|---|---|
| 不计数原因 | 脚本 Unit::Kill 不满足击杀奖励的玩家伤害要求 | 用户实机截图 0/20 + 核心击杀流程 |
| 参照 | 原版任务 12701 的血色大炮 28833：载具 139、技能 52435(触发 52436，伤害+减速，无目标限制) | base SQL、Spell.dbc |
| 下炮 | 座位 1876 带可进出标志 | VehicleSeat.dbc |
| 上炮条件 | 任务 14218 进行中(条件类型 18/9) | SQL |
| 落点 | 用服务端碰撞模型校正高度 | build.py |
| SQL | 类型检查 0 问题；GIL4A 之上装两次一致，撤销后还原到 GIL4A(sqlite) | build.py |
| 脚本 | Lua 5.2 模拟通过，物体事件已移除 | test_lua.py |
| 实机 | **未测**：乘坐光标、开炮技能、弹道过石栏、击杀计数、下炮 | |
''')
put(J(PKG, 'memory.md'), u'''# GILCANNON1A V1

- 2026-11-29 用户截图：点炮提示杀了但任务 0/20；要求能坐上去攻击并增加数量。
- 改法：生物 9196400(载具 139，技能 52435)，删除同号物体；14218 改 80；炮前加怪。
- 教训：脚本 Unit:Kill 不给任务计数；要算在玩家头上就让玩家或其载具造成伤害。
- 状态：候选，实机未测。
''')
put(J(PKG, 'tutor.md'), u'''# “操纵火炮”类任务

照原版任务 12701：复制血色大炮模板(VehicleId 139、npcflag 16777216)，creature_template_spell 放 52435，npc_spellclick_spells 用 46598，
conditions 18 限定任务进行中，creature_template_movement 设 Rooted。击杀由核心正常计数，不要用脚本秒杀。
''')
lines = []
for base_, _, fs in os.walk(PKG):
    for f in fs:
        full = J(base_, f)
        lines.append('%s  %s' % (sha(rd(full)), os.path.relpath(full, PKG).replace('\\', '/')))
put(J(PKG, 'SHA256SUMS.txt'), '\n'.join(sorted(lines, key=lambda x: x[66:])) + '\n')
assert not [l for l in lines if sha(rd(J(PKG, l[66:]))) != l[:64]]


def append(path, body):
    prev = rd(path)
    nl = b'\r\n' if b'\r\n' in prev else b'\n'
    more = (b'' if prev.endswith(b'\n') else nl) + body.encode('utf-8').replace(b'\n', nl)
    open(path, 'ab').write(more)
    assert rd(path) == prev + more


append(J(WS, u'协作说明_并行开发.md'),
       u'| 2026-11-29 | Claude | GILCANNON1A V1：叛军火炮改可乘坐载具、14218 改 80 只、炮前加怪 | 候选(实机未测) | 仅 world(creature_template 9196400 等、删除同号 gameobject)+覆盖 lua_scripts/RebornGilneasDusk.lua；无客户端/DBC/EXE | 前提 GIL4A V1；离线装两次与撤销通过 | 000Ascendupdate20261129/%s | 与 Codex 当日项目无交叉 |\n' % NAME)
append(J(WS, 'beascendskills', 'port-retail-zone-end-to-end', 'SKILL.md'), u'''
## 候选：操纵火炮类任务(GILCANNON1A，2026-11-29，实机未测)
- 脚本 `Unit:Kill` 不给任务击杀计数(用户实机 0/20)。改用血色大炮载具(28833 的 VehicleId 139 + 技能 52435)，见包内 `scripts/build.py`。
''')
print(PKG)
print('files', len(lines), 'hashes ok')
