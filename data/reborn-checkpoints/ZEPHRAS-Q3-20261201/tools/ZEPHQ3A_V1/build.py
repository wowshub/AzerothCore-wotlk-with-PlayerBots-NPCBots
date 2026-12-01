# -*- coding: utf-8 -*-
"""ZEPHQ3A V1: Zephras Isle (map 12991), Alliance: the last main line - the scholar, the watchtower, the turncoat, the
assault on the Shrine of Akir, the spires, and the skycutter to Stormwind.
python build.py   -> q3/out (client and server files, SQL, Lua), offline tests."""
import io, os, sys, re, math, glob, pickle, sqlite3, struct, shutil, hashlib, collections, subprocess

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
B = chr(92)
W = r'D:\_zsdc\forever\q3'
OUT = J(W, 'out')
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
SRV = J(WS, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend')
CODE = J(WS, 'beascendcode', 'AzerothCore-wotlk-with-PlayerBots-NPCBots', 'data', 'sql', 'base', 'db_world')
CLIENT = u'C:\\000ref\\WarcraftXL试装_client'
Q2SRC = open(r'D:\_zsdc\forever\q2\build.py', encoding='utf-8').read()
exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0].replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", ''))
RG = pickle.load(open(J(W, 'region.pkl'), 'rb'))
SEL = pickle.load(open(J(W, 'sel.pkl'), 'rb'))
D = pickle.load(open(J(W, 'data.pkl'), 'rb'))
M = pickle.load(open(J(W, 'models.pkl'), 'rb'))
B1 = pickle.load(open(r'D:\_zsdc\forever\q1\built.pkl', 'rb'))
B2 = pickle.load(open(r'D:\_zsdc\forever\q2\built.pkl', 'rb'))
M2 = pickle.load(open(r'D:\_zsdc\forever\q2\models.pkl', 'rb'))
MAP, ZONE, WMA, SORT = 12991, 56593, 20440, 16593
SW = (-8828.5, 625.5, 94.45, 3.9)                 # Stormwind: beside the stock .tele spot
SW_ARRIVE = (-8833.4, 628.6, 94.65, 1.07)
CAPTAIN_AT = (2000.3, 557.7, 658.9, 3.9)          # outside the lodge in Valanaar
SPIRE_ARRIVE = (3072.9, 290.7, 1204.6, 6.2)
STONE_DISPLAY = 2971
TAG = 'ZEPHQ3A'
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
rd = lambda p: open(p, 'rb').read()
sha = lambda b: hashlib.sha256(b).hexdigest()
fb = lambda v: struct.unpack('<I', struct.pack('<f', v))[0]


def write(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'wb').write(d)


exec(Q2SRC[Q2SRC.index('class Dbc:'):Q2SRC.index('# ====================================================================== client and server tables')])
# ====================================================================== tables: new model and display rows on top of batch two
TABLES = ('CreatureDisplayInfo.dbc', 'CreatureModelData.dbc')
LIVE = {'client': lambda n: dict(carriers('DBFilesClient' + B + n))['Patch-YB.mpq'], 'server': lambda n: rd(J(SRV, 'Data', 'dbc', n)),
        'serverzh': lambda n: rd(J(SRV, 'Data', 'dbc', 'zhCN', n))}
Q2OUT = {'client': J(r'D:\_zsdc\forever\q2\out\client\Patch-YB\DBFilesClient'), 'server': J(r'D:\_zsdc\forever\q2\out\server\Data\dbc'),
         'serverzh': J(r'D:\_zsdc\forever\q2\out\server\Data\dbc\zhCN')}
sets, state = {}, collections.Counter()
for side, live_of in LIVE.items():
    sets[side] = {}
    for n in TABLES:
        live, old = live_of(n), rd(J(Q2OUT[side], n))
        assert superset(live, old), (side, n, 'batch two rows are missing from the live table')
        state['same as batch two' if live == old else 'batch two plus later rows'] += 1
        sets[side][n] = Dbc(live)
print('live creature tables:', dict(state))
used_m = {r[0] for s in sets.values() for r in s['CreatureModelData.dbc'].recs}
used_d = {r[0] for s in sets.values() for r in s['CreatureDisplayInfo.dbc'].recs}
FIRST = 712094
fids = list(M['names'])
model_id = {f: FIRST + i for i, f in enumerate(fids)}
prev_model = dict(B2['model'])
prev_model.update({f: 712046 + i for i, f in enumerate(pickle.load(open(r'D:\_zsdc\forever\q1\models.pkl', 'rb'))['names'])})
assert not set(model_id.values()) & used_m, 'model ids taken'
looks = M['looks']
display_id = {d: FIRST + i for i, d in enumerate(sorted(looks))}
assert not set(display_id.values()) & used_d, 'display ids taken'
TEMPLATE = {'Shrieker': r'creature\carrionbird\carrionbird.', 'WindHollow': r'creature\airelemental\airelemental.', 'DruidCat': r'creature\siberiantiger\siberiantiger.',
            'DruidBear': r'creature\bear\bear.', 'DruidCrow': r'creature\eagle\eagle.', 'UrsaSpirit': r'creature\bear\bear.'}


def stock_model(T, part):
    cmd = T['CreatureModelData.dbc']
    for r in sorted(cmd.recs, key=lambda r: r[0]):
        if part in cmd.text(r[2]).lower():
            return r
    raise AssertionError(('no stock model', part))


model_pick = {f: stock_model(sets['client'], TEMPLATE[M['names'][f]])[0] for f in fids}
cdi_client = sets['client']['CreatureDisplayInfo.dbc']
display_pick = {f: (sorted(r[0] for r in cdi_client.recs if r[1] == model_pick[f] and r[3] == 0) or [1052])[0] for f in fids}
for side, T in sets.items():
    cmd, cdi = T['CreatureModelData.dbc'], T['CreatureDisplayInfo.dbc']
    for f in fids:
        name = M['names'][f]
        lo, hi = M['info'][f]['box']
        r = list(cmd.get(model_pick[f]))
        r[0] = model_id[f]
        r[2] = cmd.add('Creature%sZephras%s%sZephras%s.mdx' % (B, name, B, name))
        r[4] = fb(1.0)
        r[14] = fb(round(min(2.0, max(0.2, (hi[1] - lo[1]) / 3)), 3))
        r[15] = fb(round(max(0.4, hi[2] - max(0.0, lo[2])), 3))
        for k, v in enumerate(list(lo) + list(hi)):
            r[17 + k] = fb(v)
        cmd.append(r)
    for d, v in sorted(looks.items()):
        f = v['fid']
        if f in model_id:
            model, pick = model_id[f], display_pick[f]
        else:
            model = prev_model[f]
            pick = next(r[0] for r in sorted(cdi.recs, key=lambda r: r[0]) if r[1] == model)
        r = list(cdi.get(pick) or cdi.get(1052))
        r[0], r[1], r[3] = display_id[d], model, 0
        r[4], r[5] = fb(v['scale']), 255
        types = M['info'][f]['types']
        for k, typ in enumerate((11, 12, 13)):
            t = v['tex'][k] if isinstance(v['tex'], (list, tuple)) and k < len(v['tex']) else 0
            r[6 + k] = cdi.add(M['texname'][t]) if typ in types and t else 0
        r[9] = 0
        if len(r) > 14:
            r[14] = 0
        cdi.append(r)
hashes = []
for side, T in sets.items():
    for n, t in T.items():
        new = t.blob()
        if side == 'client':
            write(J(OUT, 'client', 'Patch-YB', 'DBFilesClient', n), new)
            write(J(OUT, 'undo', 'client', 'Patch-YB', 'DBFilesClient', n), t.raw)
            hashes.append((u'客户端 YB %s' % n, t.raw, new))
        else:
            sub = 'zhCN' if side == 'serverzh' else ''
            write(J(OUT, 'server', 'Data', 'dbc', sub, n), new)
            write(J(OUT, 'undo', 'server', 'Data', 'dbc', sub, n), t.raw)
            hashes.append((u'服务端 Data/dbc/%s%s' % (sub + '/' if sub else '', n), t.raw, new))
print('model rows', len(model_id), 'display rows', len(display_id), 'ids', FIRST, '..', FIRST + max(len(model_id), len(display_id)) - 1)
# ====================================================================== client files, SQL helpers
exec(Q2SRC[Q2SRC.index('# ====================================================================== client files: overlay'):Q2SRC.index('# ====================================================================== creatures')])
# ====================================================================== creatures
db = sqlite3.connect(r'D:\_zsdc\forever\work\forever_world2.sqlite')
db.row_factory = sqlite3.Row
rrows = lambda s, a=(): [dict(r) for r in db.execute(s, a)]
ct, lv, md = dict(RG['ct']), dict(RG['lv']), collections.defaultdict(list, {e: list(v) for e, v in RG['md'].items()})
here = SEL['keep']
LORTHUNA, CAPTAIN, DENAARIS = 264712, 9251025, 259084
exec(open(J(W, 'quests.py'), encoding='utf-8').read().split('# ---------------- rows')[0])
EXTRA = [LORTHUNA, CAPTAIN, DENAARIS, 253812, 253813]
CREDITS = OD(CREDIT_NAMES)
for e in (LORTHUNA, DENAARIS, 253812, 253813):
    if e not in ct:
        ct[e] = next(r for r in rrows('select * from creature_template where cast(entry as integer)=?', (e,)))
        md[e] = [(int(r['CreatureDisplayID']), float(r.get('DisplayScale') or 1)) for r in rrows('select * from creature_template_model where cast(CreatureID as integer)=?', (e,))]
    lv.setdefault(e, (13, 13))
zh_names = {int(r['entry']): (r.get('Name') or '', r.get('Title') or '') for r in rrows("select * from creature_template_locale where locale='zhCN' and cast(entry as integer) in (%s)" % ','.join(map(str, set(here) | set(EXTRA))))}
MANUAL = {LORTHUNA: u'大祭司洛苏娜', CAPTAIN: u'破天船船长', DENAARIS: u'德纳里斯·星风', 252762: u'奥拉凯斯守卫', 252763: u'奥拉凯斯唤灵者', 252765: u'奥拉凯斯剑圣'}
DEFINED = set(B1['names']) | set(B2['own'])
region = sorted((set(here) | set(EXTRA) - {CAPTAIN}) - DEFINED)
OWN = sorted(set(region) | set(CREDITS) | {CAPTAIN})
assert not set(OWN) & DEFINED
fac_of = lambda e: int(ct.get(e, {}).get('faction') or 0)
npc_of = lambda e: int(ct.get(e, {}).get('npcflag') or 0) & 0xFFFFFFFF
FOES = {e for e in region if e in ct and fac_of(e) in SEL['HOSTILE']} | {LORTHUNA}
BEASTS_N = {e for e in region if e in ct and fac_of(e) in SEL['NEUTRAL']}
CRIT = {e for e in region if e in ct and fac_of(e) in SEL['CRITTER']}
BOSS = {LORTHUNA: 3.2, 252666: 2.0, 259385: 1.8, 259388: 1.6, 250936: 1.6, 253622: 1.8, 257196: 1.8, 259398: 1.5, 268602: 1.5}
GIVERS = set()
for p in PLAN.values():
    GIVERS |= {w for w in p[:2] if w > 0}
SPEAKERS = {252475, 251968, 252383, 252476, 253284, 253590, 256635, CAPTAIN, DENAARIS}
names, shown, standins, lootids = {}, {}, [], {}
POOL = {'town': ([15521, 15519, 15524, 17289, 17290, 15906], [15522, 15518, 15520, 15516, 15924, 17265, 17266]), 'cult': ([19117, 19118, 19448, 19449, 19463], [19115, 19116, 19450, 19451, 19464])}
srv_cdi = sets['server']['CreatureDisplayInfo.dbc']
assert all(srv_cdi.get(d) for pair in POOL.values() for l_ in pair for d in l_)
assert srv_cdi.get(998)
FEMALE_FILES = {7478494, 1100258, 921844}
counter = collections.Counter()
SUBLOOK = {139449: [(998, 1.0)]}
for e in region + [CAPTAIN]:
    if e == CAPTAIN:
        shown[e] = [(15522, 1.0)]
        standins.append(e)
        continue
    name = ct[e]['name']
    role = 'cult' if ("Al'Aketh" in name or fac_of(e) == 3578) else 'town'
    got = []
    for d, sc in md[e][:6]:
        v = RG['looks'].get(d)
        if d in SUBLOOK:
            got += SUBLOOK[d]
        elif d in B1['display']:
            got.append((B1['display'][d], sc))
        elif d in B2['display']:
            got.append((B2['display'][d], sc))
        elif d in display_id:
            got.append((display_id[d], sc))
        elif v and v['extra']:
            sex = 1 if v['fid'] in FEMALE_FILES else 0
            pool = POOL[role][sex]
            got.append((pool[counter[role, sex] % len(pool)], 1.0))
            counter[role, sex] += 1
            if e not in standins:
                standins.append(e)
        elif d <= 32000 and srv_cdi.get(d):
            got.append((d, sc))
        if len(set(g[0] for g in got)) >= 4:
            break
    got = list(OD((g[0], g) for g in got).values())[:4]
    if not got:
        got = [(POOL[role][0][0], 1.0)]
        standins.append(e)
    shown[e] = got
for e in OWN:
    if e in CREDITS:
        names[e] = (CREDITS[e], CREDITS[e])
        continue
    en = ct[e]['name'] if e in ct else 'Skycutter Captain'
    zh = MANUAL.get(e) or zh_names.get(e, ('', ''))[0] or en
    names[e] = (u'%s %s' % (en, zh) if zh != en else en, zh)
entries = ', '.join(map(str, OWN))
qids = ', '.join(map(str, QUESTS))
for t, ids in (('creature_template', OWN), ('quest_template', QUESTS), ('gameobject_template', list(OBJ))):
    assert not set(ids) & stock_ids(t), (t, set(ids) & stock_ids(t))
others = [p for p in glob.glob(J(WS, '000Ascendupdate', '*', '*', '*', '*.sql')) if 'ZEPH' not in p]
big = {p: open(p, encoding='utf-8', errors='replace').read() for p in others}
clash = [(i, p) for i in OWN + list(OBJ) + QUESTS if i > 200000 for p, s_ in big.items() if re.search(r'\(%d,' % i, s_)]
assert not clash, clash[:3]
sql.append('SET NAMES utf8mb4;\nSET @spawn_limit := 16777215;')
sql.append('DELETE FROM `creature_model_info` WHERE `DisplayID` BETWEEN %d AND %d;' % (min(display_id.values()), max(display_id.values())))
minfo = {int(r['DisplayID']): r for r in rrows('select * from creature_model_info where cast(DisplayID as integer) in (%s)' % ','.join(map(str, display_id)))}
insert('creature_model_info', [OD(DisplayID=new, BoundingRadius=round(float(minfo[d]['BoundingRadius']), 3) if d in minfo else 0.4, CombatReach=round(float(minfo[d]['CombatReach']), 3) if d in minfo else 1.5,
                                  Gender=2, DisplayID_Other_Gender=0) for d, new in sorted(display_id.items())])
sql.append('DELETE FROM `creature_template` WHERE `entry` IN (%s);' % entries)
rows = []
for e in OWN:
    if e in CREDITS:
        rows.append(OD(entry=e, name=names[e][0], subname='', minlevel=1, maxlevel=1, exp=0, faction=35, npcflag=0, speed_walk=1.0, speed_run=1.14286, detection_range=20.0, rank=0,
                       DamageModifier=1.0, BaseAttackTime=2000, RangeAttackTime=2000, unit_class=1, unit_flags=768, unit_flags2=2048, type=10, lootid=0, skinloot=0, mingold=0, maxgold=0,
                       AIName='', MovementType=0, HealthModifier=1.0, ManaModifier=1.0, ArmorModifier=1.0, ExperienceModifier=0.0, RegenHealth=1, flags_extra=0))
        continue
    r = ct.get(e, {})
    lo, hi = lv.get(e, (12, 12))
    typ = int(r.get('type') or 7)
    fac, npc, flags, hp, dmg, det, exp_, loot, gold = 35, 0, 768, 1.0, 1.0, 20.0, 0.0, 0, (0, 0)
    if e in FOES:
        lo, hi = max(1, min(lo, 13)), max(1, min(hi, 13))
        fac, flags, det, exp_, loot = 14, 0, 14.0, 1.0, e
        hp = BOSS.get(e, 1.0)
        dmg = 1.2 if e in BOSS else 1.0
        gold = (2 + lo * 2, 5 + hi * 5) if typ == 7 else (0, 0)
    elif e in BEASTS_N:
        fac, flags, det, exp_, loot = 7, 0, 10.0, 1.0, e
        hp = BOSS.get(e, 1.0)
    elif e in CRIT:
        fac, flags = 31, 0
    elif e in ct and fac_of(e) == 80:
        fac, flags = 35, 768
    else:
        npc = npc_of(e) & 1
        if e in GIVERS:
            npc |= 3
        if e in SPEAKERS:
            npc |= 1
        lo, hi = max(lo, 10), max(hi, 10)
        hp = 4.0
    lootids[e] = (loot, typ, lo)
    rows.append(OD(entry=e, name=names[e][0], subname='', minlevel=lo, maxlevel=hi, exp=0, faction=fac, npcflag=npc, speed_walk=1.0, speed_run=1.14286, detection_range=det,
                   rank=0, DamageModifier=dmg, BaseAttackTime=2000, RangeAttackTime=2000, unit_class=1, unit_flags=flags, unit_flags2=2048, type=typ, lootid=loot, skinloot=0,
                   mingold=gold[0], maxgold=gold[1], AIName='', MovementType=0, HealthModifier=float(hp), ManaModifier=1.0, ArmorModifier=1.0, ExperienceModifier=exp_, RegenHealth=1, flags_extra=0))
insert('creature_template', rows)
sql.append("DELETE FROM `creature_template_locale` WHERE `entry` IN (%s) AND `locale` = 'zhCN';" % entries)
insert('creature_template_locale', [OD(entry=e, locale='zhCN', Name=names[e][1], Title='') for e in OWN])
sql.append('DELETE FROM `creature_template_model` WHERE `CreatureID` IN (%s);' % entries)
mrows = []
for e in OWN:
    for i, (d, sc) in enumerate(shown.get(e, [(11686, 1.0)])):
        mrows.append(OD(CreatureID=e, Idx=i, CreatureDisplayID=d, DisplayScale=float(sc), Probability=1.0))
insert('creature_template_model', mrows)
#   characters of earlier batches that now give or take quests, or can be talked to
old_talk = sorted((GIVERS | SPEAKERS) & DEFINED)
sql.append('UPDATE `creature_template` SET `npcflag` = `npcflag` | 3 WHERE `entry` IN (%s);' % ', '.join(map(str, old_talk)))
# ---------------- loot
items_stock = stock_ids('item_template')
loot_rows = []
for e, (loot, typ, lo) in sorted(lootids.items()):
    if loot:
        table = [(7073, 30), (7074, 25), (4541, 8), (1179, 8)] + ([(2589, 25), (2592, 8)] if typ == 7 else [])
        loot_rows += [(e, i, c) for i, c in table]
assert {i for _, i, _ in loot_rows} <= items_stock
loot_ids = sorted({r[0] for r in loot_rows})
sql.append("DELETE FROM `creature_loot_template` WHERE `Entry` IN (%s) AND `Comment` = '%s';" % (', '.join(map(str, loot_ids)), TAG))
sql.append("INSERT INTO `creature_loot_template` (`Entry`, `Item`, `Reference`, `Chance`, `QuestRequired`, `LootMode`, `GroupId`, `MinCount`, `MaxCount`, `Comment`) VALUES\n%s;" % ',\n'.join(
    "(%d, %d, 0, %d, 0, 1, 0, 1, 1, '%s')" % (e, i, c, TAG) for e, i, c in loot_rows))
# ====================================================================== ground check and spawns
exec(Q2SRC[Q2SRC.index("nav = pickle.load(open(r'D:\\_zsdc\\forever\\work\\nav.pkl', 'rb'))"):Q2SRC.index('wanted = {e: {tuple(p) for p in v}')])
spawns, seen = [], set()
for e in sorted(here):
    for x, y, z, o, wd, mt in here[e]:
        if (e, round(x), round(y)) in seen:
            continue
        seen.add((e, round(x), round(y)))
        h = floor(x, y, z)
        air = h is None
        if not air:
            z = max(z, h + 0.05)
        spawns.append(dict(entry=e, x=x, y=y, z=z, o=o, wander=min(8.0, wd) if mt == 1 else 0, air=air, map=MAP))
heights_of = floor
for e, pos in ((LORTHUNA, (3120.6, 278.1, 1202.9, 3.0)), (CAPTAIN, CAPTAIN_AT)):
    x, y, z, o = pos
    h = floor(x, y, z, 6.0)
    assert h is not None, ('no ground', e, pos)
    spawns.append(dict(entry=e, x=x, y=y, z=h + 0.05, o=o, wander=0, air=False, map=MAP))
spawns.append(dict(entry=DENAARIS, x=SW[0], y=SW[1], z=SW[2], o=SW[3], wander=0, air=False, map=0))
snapped = collections.Counter()
centres = [tuple(sum(v[k] for v in p) / len(p) for k in range(3)) for p, c in nav]
for s in spawns:
    if not s['air'] or 'Sprite' in ct.get(s['entry'], {}).get('name', '') or s['entry'] in B1['flyers']:
        continue
    below = [h for h in heights(s['x'], s['y']) if s['z'] - 60 <= h < s['z']]
    if below:
        s['z'] = max(below) + 0.05
        s['air'] = False
        snapped['floor below'] += 1
    else:
        c = min((c for c in centres if abs(c[0] - s['x']) < 20 and abs(c[1] - s['y']) < 20 and abs(c[2] - s['z']) < 15), key=lambda c: math.dist(c, (s['x'], s['y'], s['z'])), default=None)
        if c and s['entry'] in FOES | BEASTS_N:
            s['x'], s['y'], s['z'] = c[0], c[1], c[2] + 0.05
            s['air'] = False
            snapped['nearest ground'] += 1
        else:
            s['wander'] = 0
            snapped['left as is'] += 1
print('off the walkable ground:', dict(snapped))
mine_ = "`Comment` LIKE '%s %%'" % TAG
sql.append('DELETE FROM `creature` WHERE %s;' % mine_)
sql.append('SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;')
sql.append("SELECT IF(@g + %d + 10000 < @spawn_limit, 'guid base OK', 'ABORT: no guid room') AS guid_check;" % len(spawns))
one = collections.Counter(s['entry'] for s in spawns)
srows = ["(@g + %d, %d, %d, 1, 1, 0, %.3f, %.3f, %.3f, %.4f, %d, %d, %d, '%s %d')" % (n, s['entry'], s['map'], s['x'], s['y'], s['z'], s['o'],
         (90 if one[s['entry']] <= 2 else 60) if s['entry'] in FOES | BEASTS_N | {253283, 254626} else 120, int(s['wander']), 1 if s['wander'] >= 1 else 0, TAG, s['entry'])
         for n, s in enumerate(sorted(spawns, key=lambda s: (s['entry'], s['x'], s['y'])), 1)]
used_tables.add('creature')
for k in range(0, len(srows), 400):
    sql.append('INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`) VALUES\n%s;' % ',\n'.join(srows[k:k + 400]))
# ====================================================================== objects
gobj = Dbc(rd(J(SRV, 'Data', 'dbc', 'GameObjectDisplayInfo.dbc')))
assert all(gobj.get(v[0]) for v in OBJ.values())
STOCKGO = {1617: 1617, 1618: 1618, 1619: 1619, 1620: 1620, 1731: 1731}
assert set(STOCKGO.values()) <= stock_ids('gameobject_template')
gos = []
placed_before = [(g[1], g[2]) for g in B1.get('gos', []) + B2.get('gos', [])]
for r in sorted(rrows('select * from gameobject where map=2991'), key=lambda r: int(r['guid'])):
    e = int(r['id'])
    x, y, z = (float(r[k]) for k in ('position_x', 'position_y', 'position_z'))
    if e == WINDSTONE:
        if math.hypot(x - 2398, y - 1561) > 460:
            continue
    elif e == SATCHEL:
        pass
    elif e not in STOCKGO or not (2300 <= x <= 4000 and 150 <= y <= 1420):
        continue
    new = e if e in OBJ else STOCKGO[e]
    if any(g[0] == new and math.hypot(x - g[1], y - g[2]) < 3 for g in gos) or (new != WINDSTONE and any(math.hypot(x - a, y - b_) < 1.5 for a, b_ in placed_before)):
        continue
    h = floor(x, y, z, 2.5)
    gos.append((new, x, y, z if h is None or new not in OBJ else h, float(r.get('orientation') or 0)))
assert sum(g[0] == WINDSTONE for g in gos) >= 6 and sum(g[0] == SATCHEL for g in gos) == 1, collections.Counter(g[0] for g in gos)
goes = ', '.join(map(str, OBJ))
sql.append('DELETE FROM `gameobject` WHERE %s;' % mine_)
sql.append('DELETE FROM `gameobject_template` WHERE `entry` IN (%s);' % goes)
used_tables.add('gameobject_template')
sql.append("INSERT INTO `gameobject_template` (`entry`, `type`, `displayId`, `name`, `IconName`, `castBarCaption`, `size`, `Data0`, `Data1`, `Data2`, `Data3`, `Data4`, `Data5`, `Data6`, `Data7`, `Data8`) VALUES\n%s;" % ',\n'.join(
    "(%d, %d, %d, %s, '', '', %s, 0, %d, 0, %d, 0, %d, 0, 0, 0)" % (e, v[6], v[0], q(v[1]), q(float(v[2])), v[3] if v[6] == 10 else 0, 1500 if v[6] == 10 else 0, v[4]) for e, v in OBJ.items()))
sql.append('SELECT COALESCE(MAX(`guid`), 0) INTO @o FROM `gameobject` WHERE `guid` < @spawn_limit;')
gorows = ["(@o + %d, %d, %d, 1, 1, %.3f, %.3f, %.3f, %.4f, 0.00000, 0.00000, %.5f, %.5f, %d, 255, 1, '%s %d')" % (n, e, MAP, x, y, z, o, math.sin(o / 2), math.cos(o / 2), OBJ[e][5] if e in OBJ else 180, TAG, e)
          for n, (e, x, y, z, o) in enumerate(gos, 1)]
used_tables.add('gameobject')
sql.append('INSERT INTO `gameobject` (`guid`, `id`, `map`, `spawnMask`, `phaseMask`, `position_x`, `position_y`, `position_z`, `orientation`, `rotation0`, `rotation1`, `rotation2`, `rotation3`, `spawntimesecs`, `animprogress`, `state`, `Comment`) VALUES\n%s;' % ',\n'.join(gorows))
# ====================================================================== quests
exec('# ---------------- rows' + open(J(W, 'quests.py'), encoding='utf-8').read().split('# ---------------- rows')[1])
checks = [('creature_template', '`entry` IN (%s)' % entries, len(OWN)), ('creature', mine_, len(srows)), ('creature_template_model', '`CreatureID` IN (%s)' % entries, len(mrows)),
          ('gameobject_template', '`entry` IN (%s)' % goes, len(OBJ)), ('gameobject', mine_, len(gorows)), ('quest_template', '`ID` IN (%s)' % qids, len(QUESTS)),
          ('creature_queststarter', '`quest` IN (%s)' % qids, len(starts)), ('gameobject_queststarter', '`quest` IN (%s)' % qids, len(gostarts)),
          ('creature_questender', '`quest` IN (%s)' % qids, len(ends)), ('gameobject_questender', '`quest` IN (%s)' % qids, len(goends)), ('quest_poi', '`QuestID` IN (%s)' % qids, len(poi))]
sql.append('SELECT ' + ',\n       '.join('(SELECT COUNT(*) FROM `%s` WHERE %s) AS %s_must_be_%d' % (t, w, t, n) for t, w, n in checks) + ';')
install = u'-- %s V1 (Claude) - 泽风岛第三批：学者、瞭望塔、叛徒、神殿、尖塔、离岛去暴风城，%d 个任务。前提：ZEPHQ2A 已装。先跑 01 检查，停 worldserver 后执行本文件(acore_world)。可重复执行。\n' % (TAG, len(QUESTS)) + '\n'.join(sql) + '\n'
check = u'''-- %s V1 安装前检查(只读，acore_world)。最后一行应为 0、0、0、32。
SET NAMES utf8mb4;
SELECT (SELECT COUNT(*) FROM `creature_template` WHERE `entry` IN (%s) AND `name` NOT IN (%s)) AS foreign_creatures_must_be_0,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` IN (%s) AND `LogTitle` NOT IN (%s)) AS foreign_quests_must_be_0,
       (SELECT COUNT(*) FROM `gameobject_template` WHERE `entry` IN (%s) AND `name` NOT IN (%s)) AS foreign_objects_must_be_0,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` IN (%s)) AS batch2_quests_must_be_32;
''' % (TAG, entries, ', '.join(q(names[e][0]) for e in OWN), qids, ', '.join(q(r['LogTitle']) for r in qrows), goes, ', '.join(q(v[1]) for v in OBJ.values()), ', '.join(map(str, B2['plan'])))
undo_lines = ['DELETE FROM `creature` WHERE %s;' % mine_, 'DELETE FROM `gameobject` WHERE %s;' % mine_, 'DELETE FROM `gameobject_template` WHERE `entry` IN (%s);' % goes,
              'DELETE FROM `creature_template` WHERE `entry` IN (%s);' % entries, "DELETE FROM `creature_template_locale` WHERE `entry` IN (%s) AND `locale` = 'zhCN';" % entries,
              'DELETE FROM `creature_template_model` WHERE `CreatureID` IN (%s);' % entries,
              'DELETE FROM `creature_model_info` WHERE `DisplayID` BETWEEN %d AND %d;' % (min(display_id.values()), max(display_id.values())),
              "DELETE FROM `creature_loot_template` WHERE `Entry` IN (%s) AND `Comment` = '%s';" % (', '.join(map(str, loot_ids)), TAG)]
undo_lines += ['DELETE FROM `%s` WHERE `ID` IN (%s);' % (t, qids) for t in ('quest_template', 'quest_template_addon', 'quest_offer_reward', 'quest_request_items')]
undo_lines += ["DELETE FROM `%s` WHERE `ID` IN (%s) AND `locale` = 'zhCN';" % (t, qids) for t in ('quest_template_locale', 'quest_offer_reward_locale', 'quest_request_items_locale')]
undo_lines += ['DELETE FROM `%s` WHERE `quest` IN (%s);' % (t, qids) for t in ('creature_queststarter', 'creature_questender', 'gameobject_queststarter', 'gameobject_questender')]
undo_lines += ['DELETE FROM `%s` WHERE `QuestID` IN (%s);' % (t, qids) for t in ('quest_poi', 'quest_poi_points')]
undo = u'-- 撤销 %s (停服执行，acore_world)。给第一、二批人物加的对话标记保留(无害)。\nSET NAMES utf8mb4;\n' % TAG + '\n'.join(undo_lines) + '\n'
for n, text in (('01_check_zephq3a.sql', check), ('02_world_zephq3a_v1.sql', install), ('undo_zephq3a.sql', undo)):
    write(J(OUT, 'sql', n), text.encode('utf-8'))
exec(open(J(W, 'scenes.py'), encoding='utf-8').read())
exec(open(J(W, 'offline.py'), encoding='utf-8').read())
pickle.dump(dict(hashes=hashes, checks=checks, want=[c[2] for c in checks], spawns=spawns, gos=gos, names=names, standins=standins, quests=qrows, plan=PLAN, own=OWN,
                 display=display_id, model=model_id, overlay=len(ovl), slim=len(M['slim']), alias=len(add.split(b'\r\n')) - 1, lua=POINTS), open(J(W, 'built.pkl'), 'wb'))
print('creature templates', len(OWN), 'spawns', len(spawns), 'objects', len(gos), dict(collections.Counter(g[0] for g in gos)), 'stand-ins', len(standins), 'loot rows', len(loot_rows))
print('readback', [c[2] for c in checks])
