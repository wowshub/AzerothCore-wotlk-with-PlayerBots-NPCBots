# -*- coding: utf-8 -*-
"""World SQL for map 907 (graveyards, spirit healers, teleport names), tested in a private throw-away MySQL."""
exec(open(r'D:\_zsdc\fading\common.py', encoding='utf-8').read())
import re, subprocess, time
V = r'D:\_vm\fade'
MAPS = J(V, 'ext', 'maps')


def terrain(X, Y):
    """ground height and liquid level from the extracted server .map"""
    p = J(MAPS, '%03d%02d%02d.map' % (MID, int(32 - X / 533.333333), int(32 - Y / 533.333333)))
    if not os.path.isfile(p):
        return None, None
    d = open(p, 'rb').read()
    hdr = struct.unpack_from('<10I', d, 0)
    off, liq = hdr[5], hdr[7]
    _, fl, lo, hi = struct.unpack_from('<4sIff', d, off)
    fx = 128 * (32 - X / 533.333333)
    fy = 128 * (32 - Y / 533.333333)
    i, j = int(fx) & 127, int(fy) & 127
    if fl & 1:
        h = lo
    else:
        t, s, mx = ('H', 2, 65535.0) if fl & 2 else (('B', 1, 255.0) if fl & 4 else ('f', 4, 0))
        base = off + 16
        v9 = lambda a, b: struct.unpack_from('<' + t, d, base + (a * 129 + b) * s)[0]
        h = v9(i, j) if t == 'f' else lo + v9(i, j) * (hi - lo) / mx
    water = None
    if liq:
        _, flags_ = struct.unpack_from('<4sB', d, liq)
        level = struct.unpack_from('<4sBBHBBBBf', d, liq)[-1]
        water = level
    return h, water


up = open(r'D:\_zsdc\coamap\up\rev_20261026_00_coa_ascension_zone_teleports.sql', encoding='utf-8').read()
tele = {m.group(5): tuple(float(m.group(i)) for i in range(1, 5)) for m in re.finditer(
    r"\(\d+, (-?[\d.]+), (-?[\d.]+), (-?[\d.]+), (-?[\d.]+), 907, '(\w+)'\)", up)}
TELE = [('FadingIsland', 'Hardluck'), ('FadingConcord', 'Concord'), ('FadingFastfuse', 'FastfuseCompany'), ('FadingFavorTown', 'FavorTown'), ('FadingDuskglen', 'DuskglenForest'),
        ('FadingBurrow', 'DarkandleGrandBurrow'), ('FadingEyirhold', 'Eyirhold'), ('FadingPilgrims', 'PilgrimsCove'), ('FadingSalthillyen', 'OldSalthillyen'),
        ('FadingPeak', 'HelyasRevengeGeneralArea')]
GRAVES = [(190700, 'Hardluck', u'消逝群岛 霉运港'), (190701, 'FavorTown', u'消逝群岛 恩惠镇'), (190702, 'DuskglenForest', u'消逝群岛 暮谷森林'),
          (190703, 'Eyirhold', u'消逝群岛 艾尔霍尔德'), (190704, 'PilgrimsCove', u'消逝群岛 朝圣者湾'), (190705, 'OldSalthillyen', u'消逝群岛 旧萨尔提连')]


SPOTS = pickle.load(open(J(W, 'spots.pkl'), 'rb'))
HEAL = pickle.load(open(J(W, 'healers.pkl'), 'rb'))


def stand(name):
    """standing point checked on the navigation mesh (stand.py)"""
    x, y, z, o, piece = SPOTS[name]
    return x, y, z, o


q = lambda v: u"'%s'" % v.replace(u"'", u"''") if isinstance(v, str) else (u'%g' % v if isinstance(v, float) else u'%d' % v)
row = lambda vals: u'(' + u', '.join(v if isinstance(v, Raw) else q(v) for v in vals) + u')'


class Raw(str):
    pass


tnames = u', '.join(q(n) for n, _ in TELE)
gids = u', '.join(str(g[0]) for g in GRAVES)
lines = [u'-- FADE1A V1 (2026-12-01, Claude) - candidate. Fading Island (map 907): graveyards, spirit healers, teleport names.',
         u'-- Stop worldserver, run on the WORLD database, start again. Safe to run twice.', u'SET NAMES utf8mb4;', u'SET @spawn_limit := 16777215;',
         u"SELECT IF(COUNT(*) = 0, 'graveyard ids OK', 'ABORT: ids used by another map, do not continue') AS graveyard_id_check FROM `game_graveyard` WHERE `ID` IN (%s) AND `Map` <> 907;" % gids,
         u'DELETE FROM `game_graveyard` WHERE `ID` IN (%s);' % gids, u'INSERT INTO `game_graveyard` (`ID`, `Map`, `x`, `y`, `z`, `Comment`) VALUES']
pos = {}
vals = []
for gid, name, label in GRAVES:
    x, y, z, o = stand(name)
    pos[gid] = (x, y, z, o)
    vals.append(row([gid, MID, x, y, z, label]))
lines.append(u',\n'.join(vals) + u';')
lines.append(u'DELETE FROM `graveyard_zone` WHERE `GhostZone` = %d;' % ZONE)
lines.append(u'INSERT INTO `graveyard_zone` (`ID`, `GhostZone`, `Faction`, `Comment`) VALUES')
lines.append(u',\n'.join(row([g[0], ZONE, 0, u'FADE1A %s' % g[1]]) for g in GRAVES) + u';')
lines.append(u'DELETE FROM `creature` WHERE `id1` = 6491 AND `map` = 907;')
lines.append(u'SELECT COALESCE(MAX(`guid`), 0) INTO @c FROM `creature` WHERE `guid` < @spawn_limit;')
lines.append(u"SELECT IF(@c + %d + 10000 < @spawn_limit, 'creature guid base OK', 'ABORT: no guid room, do not continue') AS creature_guid_check, @c AS creature_max;" % len(GRAVES))
lines.append(u'INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `curhealth`, `curmana`, `MovementType`) VALUES')
lines.append(u',\n'.join(row([Raw(u'@c + %d' % k), 6491, MID, 1, 1, 0, HEAL[g[1]][0], HEAL[g[1]][1], HEAL[g[1]][2], pos[g[0]][3], 120, 0.0, 1, 0, 0]) for k, g in enumerate(GRAVES, 1)) + u';')
lines.append(u'DELETE FROM `game_tele` WHERE `name` IN (%s);' % tnames)
lines.append(u'SELECT COALESCE(MAX(`id`), 0) INTO @t FROM `game_tele`;')
lines.append(u'INSERT INTO `game_tele` (`id`, `position_x`, `position_y`, `position_z`, `orientation`, `map`, `name`) VALUES')
vals = []
for k, (n, src_) in enumerate(TELE, 1):
    x, y, z, o = stand(src_)
    vals.append(row([Raw(u'@t + %d' % k), x, y, z, o, MID, n]))
lines.append(u',\n'.join(vals) + u';')
lines.append(u'SELECT (SELECT COUNT(*) FROM `game_graveyard` WHERE `Map` = 907) AS graveyards_must_be_6,\n'
             u'       (SELECT COUNT(*) FROM `graveyard_zone` WHERE `GhostZone` = %d) AS links_must_be_6,\n'
             u'       (SELECT COUNT(*) FROM `creature` WHERE `map` = 907 AND `id1` = 6491) AS healers_must_be_6,\n'
             u'       (SELECT COUNT(*) FROM `game_tele` WHERE `map` = 907 AND `name` LIKE \'Fading%%\') AS teleports_must_be_10;' % ZONE)
sql = u'\n'.join(lines) + u'\n'
undo = u'\n'.join([u'-- undo FADE1A V1', u'DELETE FROM `graveyard_zone` WHERE `GhostZone` = %d;' % ZONE, u'DELETE FROM `game_graveyard` WHERE `ID` IN (%s) AND `Map` = 907;' % gids,
                   u'DELETE FROM `creature` WHERE `id1` = 6491 AND `map` = 907;', u'DELETE FROM `game_tele` WHERE `name` IN (%s) AND `map` = 907;' % tnames]) + u'\n'
save(J(OUT, 'sql', '01_world_fade1a_v1.sql'), sql.encode('utf-8'))
save(J(OUT, 'sql', '02_undo_world_fade1a_v1.sql'), undo.encode('utf-8'))
pickle.dump(dict(pos=pos, tele={n: stand(s) for n, s in TELE}), open(J(W, 'points.pkl'), 'wb'))

# ---- private throw-away MySQL: never the game database
BIN = J(SRV, 'mysql-8.0.31-winx64', 'bin')
CORE = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendcode\AzerothCore-wotlk-with-PlayerBots-NPCBots\data\sql\base\db_world'
ROOTDB = r'D:\_vm\sqltest3'
shutil.rmtree(ROOTDB, ignore_errors=True)
os.makedirs(ROOTDB)
data = J(ROOTDB, 'data')
base = ['--no-defaults', '--datadir=' + data, '--basedir=' + os.path.dirname(BIN)]
r = subprocess.run([J(BIN, 'mysqld.exe')] + base + ['--initialize-insecure'], capture_output=True, timeout=300)
assert r.returncode == 0, r.stderr[-2000:]
server = subprocess.Popen([J(BIN, 'mysqld.exe')] + base + ['--port=3397', '--bind-address=127.0.0.1', '--mysqlx=OFF', '--console'],
                          stdout=open(J(ROOTDB, 'mysqld.log'), 'wb'), stderr=subprocess.STDOUT)
cli = [J(BIN, 'mysql.exe'), '--no-defaults', '-h127.0.0.1', '-P3397', '-uroot', '--default-character-set=utf8mb4']


def run(text, db='w'):
    p = subprocess.run(cli + ([db] if db else []), input=text.encode('utf-8'), capture_output=True, timeout=120)
    assert p.returncode == 0, p.stderr.decode('utf-8', 'replace')[:1500]
    return p.stdout.decode('utf-8', 'replace')


try:
    for _ in range(120):
        if subprocess.run(cli, input=b'SELECT 1;', capture_output=True).returncode == 0:
            break
        time.sleep(1)
    run('CREATE DATABASE w CHARACTER SET utf8mb4;', None)
    for t in ('game_graveyard', 'graveyard_zone', 'game_tele', 'creature'):
        text = open(J(CORE, t + '.sql'), encoding='utf-8', errors='replace').read()
        a = text.index('CREATE TABLE `%s`' % t)
        run(text[a:text.index(';', text.index('\n)', a)) + 1])
    for k in (1, 2):
        try:
            print('apply', k, run(sql).split())
        except AssertionError as e:
            if 'Unknown column' in str(e):
                print('schema differs:', e)
            raise
    state = 'SELECT COUNT(*) FROM creature; SELECT COUNT(*) FROM game_tele; SELECT COUNT(*) FROM game_graveyard; SELECT COUNT(*) FROM graveyard_zone;'
    run(undo)
    assert run(state).split()[1::2] == ['0', '0', '0', '0'], run(state)
    print('undo leaves nothing; apply again', run(sql).split())
finally:
    subprocess.run([J(BIN, 'mysqladmin.exe'), '--no-defaults', '-h127.0.0.1', '-P3397', '-uroot', 'shutdown'], capture_output=True, timeout=120)
    try:
        server.wait(60)
    except Exception:
        server.kill()
    shutil.rmtree(ROOTDB, ignore_errors=True)
    print('private database stopped and removed')
