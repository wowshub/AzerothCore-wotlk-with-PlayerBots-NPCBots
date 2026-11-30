# -*- coding: utf-8 -*-
"""GILTOWN1A: stock vendors, class trainers, weapon masters and a stable master around the spot the user gave in Duskhaven."""
import io, os, sys, re, math, glob, struct, pickle, collections, sqlite3, shutil, hashlib

exec(open(r'D:\_zsdc\gil\vendors\find.py', encoding='utf-8').read().split("friendly = {")[0])
sys.stdout.reconfigure(line_buffering=True)
J = os.path.join
W = r'D:\_zsdc\gil\vendors'
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
q = collections.Counter(r['id'] for t in ('creature_queststarter', 'creature_questender') for r in load(t))
dt = {r['CreatureId']: r['TrainerId'] for r in load('creature_default_trainer')}
tr = {r['Id']: r for r in load('trainer')}
spells = collections.Counter(r['TrainerId'] for r in load('trainer_spell'))
equip = {r['CreatureID'] for r in load('creature_equip_template') if r['ID'] == '1'}
smart = collections.Counter(r['entryorguid'] for r in load('smart_scripts') if r['source_type'] == '0')
dk = sorted((int(e) for e, t in dt.items() if t in tr and tr[t]['Type'] == '0' and tr[t]['Requirement'] == '6' and e in ct and ct[e]['faction'] in ('11', '12', '35', '55', '80') and not q[e]), )
print('death knight trainer candidates', [(e, ct[str(e)]['name'], ct[str(e)]['faction'], spells[dt[str(e)]]) for e in dk][:8])
#         entry: (job shown in the readme, class requirement or None)
TRAINERS = collections.OrderedDict([
    (914, (u'战士训练师', '1')), (5492, (u'圣骑士训练师', '2')), (5517, (u'猎人训练师', '3')), (26329, (u'潜行者训练师', '4')), (5484, (u'牧师训练师', '5')),
    (26330, (u'萨满训练师', '7')), (331, (u'法师训练师', '8')), (906, (u'术士训练师', '9')), (5506, (u'德鲁伊训练师', '11')),
    (11867, (u'武器大师(剑、长柄、法杖、弩、匕首)', None)), (11865, (u'武器大师(枪、斧、锤、拳套)', None)), (11866, (u'武器大师(弓等)', None)), (11069, (u'兽栏管理员', None))])
if True:
    TRAINERS[29194] = (u'死亡骑士训练师', '6')
VENDORS = collections.OrderedDict([
    (1198, u'弓箭商(低级弓、箭、箭袋)'), (1668, u'弓箭商(10 级以上弓、箭)'), (5510, u'枪械商(枪、子弹、弹药袋)'), (4231, u'武器商(近战武器 1-16 级)'),
    (1291, u'布甲商'), (1295, u'皮甲商'), (1294, u'锁甲商'), (1213, u'护甲和盾牌商'), (791, u'杂货商(食物、水、背包、弹药、飞刀)')])
ALL = list(TRAINERS) + list(VENDORS)
for e in ALL:
    r = ct[str(e)]
    zhn = zh.get(str(e), ('', ''))[0]
    if e in TRAINERS and TRAINERS[e][1]:
        t = dt[str(e)]
        assert tr[t]['Requirement'] == TRAINERS[e][1] and spells[t] >= 80, (e, t, spells[t])
    if e in VENDORS:
        assert int(r['npcflag']) & 128 and vend[str(e)], e
    print(e, r['name'], zhn, 'faction', r['faction'], 'flags', r['npcflag'], 'quests', q[str(e)], 'AI', r.get('AIName'), r.get('ScriptName'), 'smart', smart[str(e)])
# ------------------------------------------------------------------ places
C = (-1866.53, 2285.67, 42.18)
exec(open(r'D:\_zsdc\gil\b5\floor.py', encoding='utf-8').read().split("if __name__ == '__main__':")[0]
     .replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)", '').replace("D = pickle.load(open(r'D:\\_zsdc\\gil\\b5\\data.pkl', 'rb'))", ''))
taken = []
for p in glob.glob(J(WS, '000Ascendupdate', '0*2026112*', '*GIL*', '*', '*.sql')):
    if re.search(r'undo|撤销|check|GILTOWN', p):
        continue
    s = open(p, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'12654, [^()\n]*?(-1[789]\d\d\.\d+), (2[123]\d\d\.\d+), (\d+\.\d+)', s):
        x, y, z = map(float, m.groups())
        if math.hypot(x - C[0], y - C[1]) < 40:
            taken.append((x, y))
taken += [(-1862.0, 2263.0)]
print('existing things within 40 yd', len(set(taken)))


def level(x, y, z0, reach):
    near = [h for h, c in walk(x, y) if c == 'M' and abs(h - z0) <= reach]
    return min(near, key=lambda h: abs(h - z0)) if near else None


def open_spot(x, y):
    h = level(x, y, C[2], 3.0)
    if h is None:
        return None
    for radius in (1.0, 2.0):
        for k in range(8):
            v = level(x + radius * math.cos(k * math.pi / 4), y + radius * math.sin(k * math.pi / 4), h, 0.7)
            if v is None:
                return None
    g = ground(x, y)
    if g is not None and h - g < -0.5:
        return None
    # the straight walk from the given spot must stay on the floor, so nobody ends up behind a wall
    last = C[2]
    n = int(math.hypot(x - C[0], y - C[1]) / 0.7) + 1
    for i in range(1, n + 1):
        t = i / n
        last = level(C[0] + (x - C[0]) * t, C[1] + (y - C[1]) * t, last, 0.9)
        if last is None:
            return None
    return h


cand = []
for radius in [r / 2 for r in range(11, 61)]:
    for k in range(120):
        a = k * math.pi / 60
        x, y = C[0] + radius * math.cos(a), C[1] + radius * math.sin(a)
        if all(math.hypot(x - tx, y - ty) >= 4 for tx, ty in taken):
            h = open_spot(x, y)
            if h is not None:
                cand.append((radius, a, x, y, h))
print('open spots', len(cand))
chosen = {}


def pick(entries, side):
    for e in entries:
        used = [(v[0], v[1]) for v in chosen.values()]
        opts = [c for c in cand if all(math.hypot(c[2] - x, c[3] - y) >= 3.8 for x, y in used) and math.hypot(c[2] - C[0], c[3] - C[1]) >= 6]
        mine = [(chosen[o][0], chosen[o][1]) for o in entries if o in chosen]
        # keep a group together: near the previous one of the same group, on its side of the given spot
        pref = [c for c in opts if side(c)] or opts
        assert pref, ('no room', e)
        if mine:
            best = min(pref, key=lambda c: (round(min(math.hypot(c[2] - x, c[3] - y) for x, y in mine[-1:]) / 2), c[0]))
        else:
            best = min(pref, key=lambda c: (c[0], c[1]))
        chosen[e] = (best[2], best[3], best[4], math.atan2(C[1] - best[3], C[0] - best[2]) % (2 * math.pi))


def street(theta):
    """Two market rows facing each other across the given spot: vendors on one side, trainers on the other."""
    ux, uy = math.cos(theta), math.sin(theta)
    sides = []
    for sign, count in ((1, len(VENDORS)), (-1, len(TRAINERS))):
        slots = []
        for row, off in enumerate((4.5, 9.0)):
            for k in range(-6, 7):
                along = k * 4.2 + row * 2.1
                x, y = C[0] + ux * along - uy * off * sign, C[1] + uy * along + ux * off * sign
                if all(math.hypot(x - tx, y - ty) >= 3.5 for tx, ty in taken):
                    h = open_spot(x, y)
                    if h is not None:
                        face = math.atan2(-ux * sign, uy * sign) % (2 * math.pi)
                        slots.append(((abs(along) + row * 7), along, row, x, y, h, face))
        if len(slots) < count:
            return None
        best = sorted(slots)[:count]
        sides.append(sorted(best, key=lambda v: (v[2], v[1])))
    return sides


options = []
for k in range(36):
    got = street(k * math.pi / 36)
    if got:
        options.append((sum(v[0] for side in got for v in side), k, got))
assert options, 'no straight street fits'
_, k, sides = min(options, key=lambda v: v[:2])
print('street direction', round(k * 5), 'degrees; options', len(options))
for group, slots in zip((VENDORS, TRAINERS), sides):
    for e, v in zip(group, slots):
        chosen[e] = (v[3], v[4], v[5], v[6])
for e, v in chosen.items():
    assert all(math.hypot(v[0] - o[0], v[1] - o[1]) >= 3.8 for f, o in chosen.items() if f != e)
print('distance from the spot: vendors', [round(math.hypot(chosen[e][0] - C[0], chosen[e][1] - C[1])) for e in VENDORS], 'trainers', [round(math.hypot(chosen[e][0] - C[0], chosen[e][1] - C[1])) for e in TRAINERS])
# ------------------------------------------------------------------ SQL
mine_ = "`map` = 12654 AND `Comment` LIKE 'GILTOWN1A %'"
entries = ', '.join(map(str, ALL))
rows = ["(@g + %d, %d, 12654, 1, 1, %d, %.3f, %.3f, %.3f, %.4f, 120, 0, 0, %d, 'GILTOWN1A %d')" % (n, e, 1 if str(e) in equip else 0, chosen[e][0], chosen[e][1], chosen[e][2] + 0.05, chosen[e][3], 770 if e == 29194 else 0, e) for n, e in enumerate(ALL, 1)]
N = len(ALL)
install = (u'-- GILTOWN1A V1 (Claude) - 暮湾镇商人和职业训练师(全部是客户端/世界库自带的 NPC，只增加刷新点)。停 worldserver 后在 acore_world 执行。可重复执行。\n'
           'SET NAMES utf8mb4;\nSET @spawn_limit := 16777215;\n'
           "DELETE FROM `creature` WHERE %s;\n" % mine_ +
           'SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;\n'
           "SELECT IF(@g + %d + 10000 < @spawn_limit, 'guid base OK', 'ABORT: no guid room') AS guid_check;\n" % N +
           'INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `unit_flags`, `Comment`) VALUES\n%s;\n' % ',\n'.join(rows) +
           'SELECT (SELECT COUNT(*) FROM `creature` WHERE %s) AS spawns_must_be_%d;\n' % (mine_, N))
check = (u'-- GILTOWN1A 安装前检查(只读，acore_world)。结果应为 %d、%d。\n' % (N, len(VENDORS)) +
         'SELECT (SELECT COUNT(*) FROM `creature_template` WHERE `entry` IN (%s)) AS npcs_found_must_be_%d,\n' % (entries, N) +
         '       (SELECT COUNT(DISTINCT `entry`) FROM `npc_vendor` WHERE `entry` IN (%s)) AS vendors_with_goods_must_be_%d;\n' % (', '.join(map(str, VENDORS)), len(VENDORS)))
undo = u'-- 撤销 GILTOWN1A(停服执行，acore_world)。\nDELETE FROM `creature` WHERE %s;\n' % mine_
db = sqlite3.connect(':memory:')
db.execute('create table creature (guid primary key, id1, map, spawnMask, phaseMask, equipment_id, position_x, position_y, position_z, orientation, spawntimesecs, wander_distance, MovementType, unit_flags, Comment)')
db.execute("insert into creature (guid, id1, map, Comment) values (77, 34571, 12654, 'GIL4A 34571')")


def run(text):
    var, last = 0, None
    for s in '\n'.join(l for l in text.splitlines() if not l.startswith('--')).split(';\n'):
        s = s.strip().rstrip(';')
        if not s or s.startswith('SET ') or s.startswith('SELECT IF('):
            continue
        if 'INTO @g' in s:
            var = db.execute('select coalesce(max(guid),0) from creature').fetchone()[0]
            continue
        last = db.execute(re.sub(r'@g\b', str(var), s)).fetchall()
    return last


assert run(install) == [(N,)] and run(install) == [(N,)]
assert db.execute('select min(guid), max(guid) from creature where guid > 77').fetchone() == (78, 77 + N)
run(undo)
assert db.execute('select count(*) from creature').fetchone() == (1,)
os.makedirs(J(W, 'sql'), exist_ok=True)
for n_, text in (('01_check_giltown1a.sql', check), ('02_world_giltown1a_v1.sql', install), ('undo_giltown1a.sql', undo)):
    open(J(W, 'sql', n_), 'w', encoding='utf-8', newline='\n').write(text)
pickle.dump(dict(chosen=chosen, TRAINERS=TRAINERS, VENDORS=VENDORS, names={e: zh.get(str(e), (ct[str(e)]['name'], ''))[0] or ct[str(e)]['name'] for e in ALL}), open(J(W, 'sql.pkl'), 'wb'))
print('npcs', N, '| vendors', len(VENDORS), '| trainers etc', len(TRAINERS))
