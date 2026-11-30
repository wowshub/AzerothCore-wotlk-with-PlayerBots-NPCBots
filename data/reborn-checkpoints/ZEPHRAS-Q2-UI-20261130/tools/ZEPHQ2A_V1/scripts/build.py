# -*- coding: utf-8 -*-
"""ZEPHQ2 V1: Zephras Isle (map 12991), Alliance: Shen'dar highlands, Falaath, the western watchtower, the Windfield
orchard and Valanaar: models, creatures, townsfolk, objects, 32 quests and three scripted scenes.
python build.py   -> q2/out (client and server files, SQL, Lua), offline tests."""
import io, os, sys, re, math, glob, pickle, sqlite3, struct, shutil, hashlib, collections, subprocess

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
B = chr(92)
W = r'D:\_zsdc\forever\q2'
OUT = J(W, 'out')
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
SRV = J(WS, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend')
CODE = J(WS, 'beascendcode', 'AzerothCore-wotlk-with-PlayerBots-NPCBots', 'data', 'sql', 'base', 'db_world')
CLIENT = u'C:\\000ref\\WarcraftXL试装_client'
CODEX = J(WS, '000Ascendupdate', '000Ascendupdate20261130', u'codexfix_202611300348_阶段SNAGTOOTH1A_中立尖牙族与蘑菇人头像修复')
exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0].replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", ''))
RG = pickle.load(open(J(W, 'region.pkl'), 'rb'))
SEL = pickle.load(open(J(W, 'sel.pkl'), 'rb'))
D = pickle.load(open(J(W, 'data.pkl'), 'rb'))
M = pickle.load(open(J(W, 'models.pkl'), 'rb'))
B1 = pickle.load(open(r'D:\_zsdc\forever\q1\built.pkl', 'rb'))
M1 = pickle.load(open(r'D:\_zsdc\forever\q1\models.pkl', 'rb'))
ST2 = pickle.load(open(J(W, 'stock2.pkl'), 'rb'))
exec(open(J(W, 'names.py'), encoding='utf-8').read())
MAP, ZONE, WMA, SORT = 12991, 56593, 20440, 16593
RMAP = 2991
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
rd = lambda p: open(p, 'rb').read()
sha = lambda b: hashlib.sha256(b).hexdigest()
fb = lambda v: struct.unpack('<I', struct.pack('<f', v))[0]


def write(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'wb').write(d)


class Dbc:
    def __init__(self, d):
        _, n, nf, rs, ss = struct.unpack_from('<4sIIII', d)
        assert rs == nf * 4 and len(d) == 20 + n * rs + ss
        self.raw, self.n, self.nf, self.rs = d, n, nf, rs
        self.recs = [list(struct.unpack_from('<%dI' % nf, d, 20 + i * rs)) for i in range(n)]
        self.index = {r[0]: r for r in self.recs}
        self.strs = bytearray(d[20 + n * rs:])

    def get(self, k):
        return self.index.get(k)

    def text(self, o):
        return self.strs[o:self.strs.index(0, o)].decode('utf-8', 'replace')

    def add(self, s):
        o = len(self.strs)
        self.strs += s.encode('utf-8') + b'\0'
        return o

    def append(self, r):
        assert len(r) == self.nf and r[0] not in self.index, r[0]
        self.recs.append(r)
        self.index[r[0]] = r

    def blob(self):
        out = struct.pack('<4sIIII', b'WDBC', len(self.recs), self.nf, self.rs, len(self.strs)) + b''.join(struct.pack('<%dI' % self.nf, *r) for r in self.recs) + bytes(self.strs)
        assert out[20:20 + self.n * self.rs] == self.raw[20:20 + self.n * self.rs] and out[20 + len(self.recs) * self.rs:].startswith(self.raw[20 + self.n * self.rs:])
        return out


def superset(new, old):
    """Every row of `old` is unchanged in `new` and the old strings are where they were."""
    a, b = Dbc(new), Dbc(old)
    return a.nf == b.nf and all(a.index.get(r[0]) == r for r in b.recs) and bytes(a.strs).startswith(bytes(b.strs))


# ====================================================================== client and server tables
# Codex's SNAGTOOTH1A (same day, built on ZEPHQ1A's output) adds one row to both tables: build on top of it,
# whether it is already installed or not.
TABLES = ('CreatureDisplayInfo.dbc', 'CreatureModelData.dbc')
SOURCES = {'client': (lambda n: dict(carriers('DBFilesClient' + B + n))['Patch-YB.mpq'], J(CODEX, u'01_导入客户端Data的Patch-YB.mpq', 'DBFilesClient'),
                      J(CODEX, u'99_回滚用原始文件_勿直接安装', 'Patch-YB.mpq', 'DBFilesClient')),
           'server': (lambda n: rd(J(SRV, 'Data', 'dbc', n)), J(CODEX, u'05_覆盖到服务端运行根目录', 'Data', 'dbc'), J(CODEX, u'99_回滚用原始文件_勿直接安装', 'server', 'Data', 'dbc')),
           'serverzh': (lambda n: rd(J(SRV, 'Data', 'dbc', 'zhCN', n)), J(CODEX, u'05_覆盖到服务端运行根目录', 'Data', 'dbc', 'zhCN'),
                        J(CODEX, u'99_回滚用原始文件_勿直接安装', 'server', 'Data', 'dbc', 'zhCN'))}
sets, state = {}, {}
for side, (live_of, new_dir, old_dir) in SOURCES.items():
    sets[side] = {}
    for n in TABLES:
        live, new, old = live_of(n), rd(J(new_dir, n)), rd(J(old_dir, n))
        assert superset(new, old), (side, n, 'codex package is not additive')
        assert live in (new, old), (side, n, 'live table is neither before nor after SNAGTOOTH1A', sha(live)[:16])
        state[side, n] = 'installed' if live == new else 'not installed'
        sets[side][n] = Dbc(new)
print('SNAGTOOTH1A on the live tables:', collections.Counter(state.values()))
used_m = {r[0] for s in sets.values() for r in s['CreatureModelData.dbc'].recs}
used_d = {r[0] for s in sets.values() for r in s['CreatureDisplayInfo.dbc'].recs}
FIRST = 712063
fids = list(M['names'])
model_id = {f: FIRST + i for i, f in enumerate(fids)}
q1_model = {f: 712046 + i for i, f in enumerate(M1['names'])}
assert not set(model_id.values()) & used_m, 'model ids taken'
assert all(m in used_m for m in q1_model.values()), 'batch 1 model rows missing'
looks = M['looks']
display_id = {d: FIRST + i for i, d in enumerate(sorted(looks))}
assert not set(display_id.values()) & used_d, 'display ids taken'
TEMPLATE = {'Construct': r'creature\arcanegolem\arcanegolem.', 'Flutterfly': r'creature\silithidwasp\silithidwasp.', 'Skyhopper': r'creature\silithidwasp\silithidwasp.', 'Shriekling': r'creature\carrionbird\carrionbird.',
            'Sprite': r'creature\wisp\wisp.', 'Lightning': r'creature\airelemental\airelemental.', 'GaleSteed': r'creature\tallstrider\tallstrider.',
            'SwiftSteed': r'creature\tallstrider\tallstrider.', 'Prideclaw': r'creature\siberiantiger\siberiantiger.', 'Cloudrunner': r'creature\eagle\eagle.', 'Galestrider': r'creature\tallstrider\tallstrider.',
            'Vortex': r'creature\wisp\wisp.'}


def stock_model(T, part):
    cmd = T['CreatureModelData.dbc']
    for r in sorted(cmd.recs, key=lambda r: r[0]):
        if part in cmd.text(r[2]).lower():
            return r
    raise AssertionError(('no stock model', part))


model_pick = {f: stock_model(sets['client'], TEMPLATE[M['names'][f]])[0] for f in fids}
cdi_client = sets['client']['CreatureDisplayInfo.dbc']
display_pick = {}
for f in fids:
    got = sorted(r[0] for r in cdi_client.recs if r[1] == model_pick[f] and r[3] == 0)
    display_pick[f] = got[0] if got else 1052
    print('template for', M['names'][f], 'model', model_pick[f], sets['client']['CreatureModelData.dbc'].text(sets['client']['CreatureModelData.dbc'].get(model_pick[f])[2]), 'display', display_pick[f])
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
        else:                                        # a new skin of a model batch 1 brought
            model = q1_model[f]
            pick = next(r[0] for r in sorted(cdi.recs, key=lambda r: r[0]) if r[1] == model)
        r = list(cdi.get(pick) or cdi.get(1052))
        r[0], r[1], r[3] = display_id[d], model, 0
        r[4], r[5] = fb(v['scale']), 255
        types = M['info'][f]['types']
        for k, typ in enumerate((11, 12, 13)):
            t = v['tex'][k] if k < len(v['tex']) else 0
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
# ====================================================================== client files: overlay, aliases, slim cache
live = J(CLIENT, 'Data', 'Retail', 'TwoFormsTables')
ovl = sorted(os.listdir(J(W, 'overlay')))
assert not [x for x in ovl if os.path.exists(J(live, x))]
for x in ovl:
    write(J(OUT, 'client_root', 'Data', 'Retail', 'TwoFormsTables', x), rd(J(W, 'overlay', x)))
al = rd(J(CLIENT, 'Data', 'Retail', 'aliases_maps.csv'))
add = rd(J(W, 'aliases.csv'))
for line in add.split(b'\r\n'):
    if line:
        assert not re.search(rb'(^|\n)' + line.split(b';')[0] + b';', al) and line.split(b';')[1] + b'\r' not in al, line
al2 = al + (b'' if al.endswith(b'\n') else b'\r\n') + add
write(J(OUT, 'client_root', 'Data', 'Retail', 'aliases_maps.csv'), al2)
write(J(OUT, 'undo', 'client_root', 'Data', 'Retail', 'aliases_maps.csv'), al)
hashes.append((u'客户端 aliases_maps.csv', al, al2))
BUILD = 'c9fa1a64b0170829cc5c5c98c71025c3'
REL = J('Data', 'Retail', 'CdnCache', 'wow-' + BUILD, '2', 'strict')
cache = J(W, 'stage', 'CdnCache', 'wow-' + BUILD, '2', 'strict')
for f in M['slim']:
    write(J(OUT, 'slim', REL, 'id-%d.bin' % f), rd(J(cache, 'id-%d.bin' % f)))
# ====================================================================== SQL helpers
OD = collections.OrderedDict
base_text = {}


def base(t):
    if t not in base_text:
        base_text[t] = open(J(CODE, t + '.sql'), encoding='utf-8', errors='replace').read()
    return base_text[t]


def base_cols(t):
    s = base(t)
    return re.findall(r'^\s+`(\w+)`\s', s[s.index('CREATE TABLE'):s.index(') ENGINE')], re.M)


def stock_ids(t):
    s = base(t)
    return {int(m) for m in re.findall(r'^\s*\((\d+),', s[s.index('INSERT INTO `%s`' % t):], re.M)}


def q(v):
    if v is None:
        return 'NULL'
    if isinstance(v, str):
        return "'" + v.replace('\\', '\\\\').replace("'", "''") + "'"
    if isinstance(v, float):
        return ('%.5f' % v).rstrip('0').rstrip('.') or '0'
    return str(v)


sql = []
used_tables = set()


def insert(table, rows):
    if not rows:
        return
    cols = list(rows[0])
    unknown = [c for c in cols if c not in base_cols(table)]
    assert not unknown, (table, unknown)
    assert all(list(r) == cols for r in rows), table
    used_tables.add(table)
    sql.append('INSERT INTO `%s` (%s) VALUES\n%s;' % (table, ', '.join('`%s`' % c for c in cols), ',\n'.join('(%s)' % ', '.join(q(r[c]) for c in cols) for r in rows)))


# ====================================================================== creatures
db = sqlite3.connect(r'D:\_zsdc\forever\work\forever_world2.sqlite')
db.row_factory = sqlite3.Row
rrows = lambda s, a=(): [dict(r) for r in db.execute(s, a)]
ct = dict(RG['ct'])
lv = {e: (int(a), int(b_)) for e, (a, b_) in RG['lv'].items()}
md = collections.defaultdict(list, {e: list(v) for e, v in RG['md'].items()})
FERAUU = 252863
ct[FERAUU] = next(r for r in D['creature_template'] if int(r['entry']) == FERAUU)
md[FERAUU] = [(int(r['CreatureDisplayID']), float(r.get('DisplayScale') or 1)) for r in D['creature_template_model'] if int(r['CreatureID']) == FERAUU]
lv[FERAUU] = (8, 8)
here = SEL['keep']
region = sorted(set(here) - set(SEL['own1']))
CREDITS = OD([(9251013, u'偷听密教的计划'), (9251014, u'夺回被偷走的风之石')])
EAVES, STONES = list(CREDITS)
OWN = sorted(set(region) | {FERAUU} | set(CREDITS))
fac_of = lambda e: int(ct[e].get('faction') or 0)
npc_of = lambda e: int(ct[e].get('npcflag') or 0) & 0xFFFFFFFF
sub_of = lambda e: ct[e].get('subname') or ''
#   characters whose repack faction is the cult's but who are quest givers or actors here
FRIENDS = {252076: 35, 252077: 35, 257065: 11, 251904: 11}
BODIES = {252155, 253372, 258458}               # lie dead on the ground
AAMELIA = 252800
GUARDS = {e for e in region if fac_of(e) == 3584 or e in (252477, 254287, 253357)}
FOES = {e for e in region if fac_of(e) in SEL['HOSTILE'] and e not in FRIENDS and e not in BODIES} | {FERAUU}
BEASTS_N = {e for e in region if fac_of(e) in SEL['NEUTRAL']}
CRIT = {e for e in region if fac_of(e) in SEL['CRITTER']}
AMBIENT = {267599, 273458, 251437}
BOSS = {251966: 2.2, 254589: 2.2, 255534: 1.7, 256935: 1.7, 256966: 2.0, FERAUU: 2.6, 252666: 2.0, 250874: 1.3, 255887: 1.6, 259394: 1.6, 253283: 1.8, 251261: 1.5}
CLASS_TRAINER = {'Warrior Trainer': 2, 'Rogue Trainer': 10, 'Druid Trainer': 33, 'Mage Trainer': 17, 'Hunter Trainer': 8, 'Shaman Trainer': 15}
PROF_FROM = {'Blacksmith': 514, 'Cook': 1355, 'Tailor': 1103, 'Leatherworker': 1385, 'Fisherman': 1651, 'Fisher': 1651, 'Skinner': 1292, 'Enchanter': 1317, 'Alchemist': 1215,
             'Herbalist': 812, 'Miner': 1681, 'Mining Trainer': 1681, 'Medic': 2327}
VENDOR_FROM = {'Innkeeper': 295, 'General Goods': 227, 'Trade Supplies': 66, 'Imports': 227, 'Weapon Merchant': 3314, 'Staff Merchant': 3022, 'Artisan Armorsmith': 226,
               'Artisan Clothier': 836, 'Artisan Leather Goods': 74, 'Artisan Weapon Crafter': 981, 'Blacksmith': 1690, 'Tailor': 66, 'Leatherworker': 2697, 'Cook': 1237,
               'Fisherman': 66, 'Fisher': 66, 'Skinner': 66, 'Enchanter': 66, 'Alchemist': 66, 'Herbalist': 66, 'Miner': 66, 'Medic': 66}
trainer_of = {int(m.group(1)): int(m.group(2)) for m in re.finditer(r'^\s*\((\d+),\s*(\d+)\)[,;]', base('creature_default_trainer'), re.M)}
TRAINERS, VENDORS, flags_of = {}, {}, {}
for e in region:
    r, s, n = ct[e], sub_of(e), npc_of(e)
    npc = 0
    if e in FOES or e in BEASTS_N or e in CRIT:
        flags_of[e] = 0
        continue
    if s in CLASS_TRAINER and n & 16:
        npc |= 51
        TRAINERS[e] = CLASS_TRAINER[s]
    if s in PROF_FROM and n & 16:
        npc |= 81
        TRAINERS[e] = trainer_of[PROF_FROM[s]]
    if s in VENDOR_FROM and (n & 128 or s == 'Imports'):
        npc |= 129
        VENDORS[e] = VENDOR_FROM[s]
        npc |= n & 4096
    if s == 'Innkeeper':
        npc |= 65536 | 129
        VENDORS[e] = VENDOR_FROM[s]
    if s == 'Banker':
        npc |= 131073
    if s == 'Auctioneer':
        npc |= 2097152 | 1
    if s == 'Guild Master':
        npc |= 262144 | 524288 | 1
    if s == 'Stablemaster and Riding Trainer':
        npc |= 4194304 | 1
    flags_of[e] = npc
exec(open(J(W, 'quests.py'), encoding='utf-8').read().split('# ---------------- rows')[0])
for p in PLAN.values():
    for who in (p[0], p[1]):
        if who > 0 and who in flags_of:
            flags_of[who] |= 3
# ---------------- looks: imported Forever models, stock displays, or stock stand-ins for humanoid characters
srv_cdi = sets['server']['CreatureDisplayInfo.dbc']
stock_model_of = lambda e: [(int(m.group(1)), 1.0) for m in re.finditer(r'^\s*\(%d,\s*\d+,\s*(\d+),' % e, base('creature_template_model'), re.M)][:1]
SUBLOOK = {139449: [(998, 1.0)], 144905: stock_model_of(620), 136594: stock_model_of(6368)}
POOL = {'town': ([15521, 15519, 15524, 17289, 17290, 15906], [15522, 15518, 15520, 15516, 15924, 17265, 17266]), 'guard': ([15936, 17264], [17265, 17266]),
        'cult': ([19117, 19118, 19448, 19449, 19463], [19115, 19116, 19450, 19451, 19464]), 'bandit': ([19439, 19440], [19441, 19442])}
assert all(srv_cdi.get(d) for pair in POOL.values() for l_ in pair for d in l_)
FEMALE_FILES = {7478494, 1100258, 921844}
counter = collections.Counter()
shown, standins = {}, []
for e in sorted(set(region) | {FERAUU}):
    name = ct[e]['name']
    role = 'bandit' if ('Bandit' in name or e == FERAUU) else 'guard' if e in GUARDS else 'cult' if ("Al'Aketh" in name or fac_of(e) == 3578) else 'town'
    got = []
    for d, sc in md[e][:6]:
        v = RG['looks'].get(d)
        if d in SUBLOOK:
            got += SUBLOOK[d]
        elif d in B1['display']:
            got.append((B1['display'][d], sc))
        elif d in display_id:
            got.append((display_id[d], sc))
        elif v and v['extra']:
            sex = 1 if v['fid'] in FEMALE_FILES else 0
            pool = POOL[role][sex]
            pick = pool[counter[role, sex] % len(pool)]
            counter[role, sex] += 1
            got.append((pick, 1.0))
            if e not in standins:
                standins.append(e)
        elif d <= 32000 and srv_cdi.get(d):
            got.append((d, sc))
        if len(set(g[0] for g in got)) >= 4:
            break
    if e == FERAUU:                     # never spawned by the repack: a bigger bandit boss stand-in
        got = [(19448, 1.2)]
        standins.append(e)
    got = list(OD((g[0], g) for g in got).values())[:4]
    assert got, ('no look', e, name, md[e])
    shown[e] = got
# ---------------- templates
names = {}
for e in OWN:
    if e in CREDITS:
        names[e] = (CREDITS[e], CREDITS[e], '', '')
        continue
    zh = ZH[e]
    s = sub_of(e) if e != FERAUU else ''
    names[e] = (u'%s %s' % (ct[e]['name'], zh), zh, s, TITLE[s] if s else u'')
for t, ids in (('creature_template', OWN), ('quest_template', QUESTS), ('gameobject_template', list(OBJ))):
    assert not set(ids) & stock_ids(t), (t, set(ids) & stock_ids(t))
assert not set(OWN) & set(B1['names'])
others = [p for p in glob.glob(J(WS, '000Ascendupdate', '*', '*', '*', '*.sql')) if 'ZEPH' not in p]
big = {p: open(p, encoding='utf-8', errors='replace').read() for p in others}
for i in OWN + list(OBJ) + QUESTS:
    if i > 200000:
        hit = [p for p, s_ in big.items() if re.search(r'\(%d,' % i, s_)]
        assert not hit, (i, hit[:2])
entries = ', '.join(map(str, OWN))
qids = ', '.join(map(str, QUESTS))
sql.append('SET NAMES utf8mb4;\nSET @spawn_limit := 16777215;')
sql.append('DELETE FROM `creature_model_info` WHERE `DisplayID` BETWEEN %d AND %d;' % (min(display_id.values()), max(display_id.values())))
minfo = {int(r['DisplayID']): r for r in rrows('select * from creature_model_info where cast(DisplayID as integer) in (%s)' % ','.join(map(str, display_id)))} if display_id else {}
insert('creature_model_info', [OD(DisplayID=new, BoundingRadius=round(float(minfo[d]['BoundingRadius']), 3) if d in minfo else 0.4, CombatReach=round(float(minfo[d]['CombatReach']), 3) if d in minfo else 1.5,
                                  Gender=2, DisplayID_Other_Gender=0) for d, new in sorted(display_id.items())])
sql.append('DELETE FROM `creature_template` WHERE `entry` IN (%s);' % entries)
rows = []
gold_types = {7}
lootids = {}
for e in OWN:
    if e in CREDITS:
        rows.append(OD(entry=e, name=names[e][0], subname='', minlevel=1, maxlevel=1, exp=0, faction=35, npcflag=0, speed_walk=1.0, speed_run=1.14286, detection_range=20.0, rank=0,
                       DamageModifier=1.0, BaseAttackTime=2000, RangeAttackTime=2000, unit_class=1, unit_flags=768, unit_flags2=2048, type=10, lootid=0, skinloot=0, mingold=0, maxgold=0,
                       AIName='', MovementType=0, HealthModifier=1.0, ManaModifier=1.0, ArmorModifier=1.0, ExperienceModifier=0.0, RegenHealth=1, flags_extra=0, KillCredit1=0))
        continue
    r = ct[e]
    lo, hi = lv[e]
    typ = int(r.get('type') or 7)
    fac, npc, flags, hp, dmg, det, exp_, loot, skin, gold = 11, flags_of.get(e, 0), 768, 1.0, 1.0, 20.0, 0.0, 0, 0, (0, 0)
    if e in FOES:
        fac, npc, flags, det, exp_, loot = 14, 0, 0, 14.0, 1.0, e
        hp = BOSS.get(e, 1.0)
        dmg = 1.15 if e in BOSS else 1.0
    elif e in BEASTS_N:
        fac, npc, flags, det, exp_, loot = 7, 0, 0, 10.0, 1.0, e
        hp = BOSS.get(e, 1.0)
    elif e in CRIT:
        fac, npc, flags = 31, 0, 0
    elif e in AMBIENT or fac_of(e) == 80:
        fac, npc, flags = 35, 0, 33554432 if e == 267599 else 768
    elif e in GUARDS:
        flags, hp, dmg, lo, hi = 0 if not npc else 768, 4.0, 1.5, max(lo, 12), max(hi, 12)
    if e in FRIENDS:
        fac = FRIENDS[e]
    if e == AAMELIA:
        flags, hp, dmg, lo, hi = 0, 6.0, 1.5, 10, 10
    if e in BODIES:
        flags, fac = 768, 35
    if loot:
        if typ == 1:
            skin = ST2['skin'].get(min(11, max(3, lo)), 0)
        if typ == 7:
            gold = (2 + lo * 2, 5 + hi * 5)
    lootids[e] = (loot, typ, lo)
    rows.append(OD(entry=e, name=names[e][0], subname=names[e][2], minlevel=lo, maxlevel=hi, exp=0, faction=fac, npcflag=npc, speed_walk=1.0, speed_run=1.14286, detection_range=det,
                   rank=0, DamageModifier=dmg, BaseAttackTime=2000, RangeAttackTime=2000, unit_class=1, unit_flags=flags, unit_flags2=2048, type=typ, lootid=loot, skinloot=skin,
                   mingold=gold[0], maxgold=gold[1], AIName='', MovementType=0, HealthModifier=float(hp), ManaModifier=1.0, ArmorModifier=1.0, ExperienceModifier=exp_, RegenHealth=1,
                   flags_extra=0, KillCredit1=251727 if e == 251314 else STONES if e in (251918, 255534) else 0))
insert('creature_template', rows)
sql.append("DELETE FROM `creature_template_locale` WHERE `entry` IN (%s) AND `locale` = 'zhCN';" % entries)
insert('creature_template_locale', [OD(entry=e, locale='zhCN', Name=names[e][1], Title=names[e][3]) for e in OWN])
sql.append('DELETE FROM `creature_template_model` WHERE `CreatureID` IN (%s);' % entries)
mrows = []
for e in OWN:
    for i, (d, sc) in enumerate(shown.get(e, [(11686, 1.0)])):
        mrows.append(OD(CreatureID=e, Idx=i, CreatureDisplayID=d, DisplayScale=float(sc), Probability=1.0))
insert('creature_template_model', mrows)
sql.append('DELETE FROM `creature_template_addon` WHERE `entry` IN (%s);' % entries)
insert('creature_template_addon', [OD(entry=e, bytes1=7) for e in sorted(BODIES) if e in OWN])
sql.append('DELETE FROM `npc_vendor` WHERE `entry` IN (%s);' % ', '.join(map(str, VENDORS)))
vend = []
for e, src in sorted(VENDORS.items()):
    got = []
    for m in re.finditer(r'^\(%d,-?\d+,(\d+),' % src, base('npc_vendor'), re.M):
        i = int(m.group(1))
        if i < 20000 and i not in got:
            got.append(i)
    assert got, ('empty vendor', e, src)
    vend += [OD(entry=e, slot=0, item=i, maxcount=0, incrtime=0, ExtendedCost=0) for i in got]
insert('npc_vendor', vend)
sql.append('DELETE FROM `creature_default_trainer` WHERE `CreatureId` IN (%s);' % ', '.join(map(str, TRAINERS)))
insert('creature_default_trainer', [OD(CreatureId=e, TrainerId=t) for e, t in sorted(TRAINERS.items())])
# ---------------- loot
items_stock = stock_ids('item_template')
loot_rows = []
for e, (loot, typ, lo) in sorted(lootids.items()):
    if not loot:
        continue
    table = [(7073, 30), (7074, 25), (4541, 8), (1179, 8)] + ([(2589, 25)] if typ == 7 else [])
    loot_rows += [(e, i, c, 0) for i, c in table]
    loot_rows += [(e, i, c, 1) for i, c, who in ((6889, 35, (251291, 251284, 251261)), (5469, 60, (251661,)), (2674, 70, (254588,))) if e in who]
assert {i for _, i, _, _ in loot_rows} <= items_stock
for i, e in ((6889, 251291), (5469, 251661), (2674, 254588)):
    assert (e, i) in {(a, b_) for a, b_, c, d in loot_rows if d}
loot_ids = sorted({r[0] for r in loot_rows})
sql.append("DELETE FROM `creature_loot_template` WHERE `Entry` IN (%s) AND `Comment` = 'ZEPHQ2A';" % ', '.join(map(str, loot_ids)))
sql.append("INSERT INTO `creature_loot_template` (`Entry`, `Item`, `Reference`, `Chance`, `QuestRequired`, `LootMode`, `GroupId`, `MinCount`, `MaxCount`, `Comment`) VALUES\n%s;" % ',\n'.join(
    "(%d, %d, 0, %d, %d, 1, 0, 1, 1, 'ZEPHQ2A')" % r for r in loot_rows))
# ====================================================================== ground check and spawns
nav = pickle.load(open(r'D:\_zsdc\forever\work\nav.pkl', 'rb'))
grid = collections.defaultdict(list)
for i, (p, c) in enumerate(nav):
    xs, ys = [v[0] for v in p], [v[1] for v in p]
    for a in range(int(min(xs) // 20), int(max(xs) // 20) + 1):
        for b_ in range(int(min(ys) // 20), int(max(ys) // 20) + 1):
            grid[a, b_].append(i)


def heights(x, y):
    out = []
    for i in grid.get((int(x // 20), int(y // 20)), ()):
        p = nav[i][0]
        a = p[0]
        for b_, c in zip(p[1:], p[2:]):
            den = (b_[1] - c[1]) * (a[0] - c[0]) + (c[0] - b_[0]) * (a[1] - c[1])
            if abs(den) < 1e-6:
                continue
            u = ((b_[1] - c[1]) * (x - c[0]) + (c[0] - b_[0]) * (y - c[1])) / den
            v = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / den
            if u >= -1e-4 and v >= -1e-4 and u + v <= 1 + 1e-4:
                out.append(u * a[2] + v * b_[2] + (1 - u - v) * c[2])
    return out


floor = lambda x, y, z, reach=3.0: min((h for h in heights(x, y) if abs(h - z) <= reach), key=lambda h: abs(h - z), default=None)
wanted = {e: {tuple(p) for p in v} for e, v in here.items()}
spawns, seen = [], set()
for r in sorted(rrows('select * from creature where map=?', (RMAP,)), key=lambda r: int(r['guid'])):
    e = int(r['id'])
    x, y, z = (float(r[k]) for k in ('position_x', 'position_y', 'position_z'))
    if (x, y, z) not in wanted.get(e, ()) or (e, round(x), round(y)) in seen:
        continue
    seen.add((e, round(x), round(y)))
    h = floor(x, y, z)
    air = h is None
    if not air:
        z = max(z, h + 0.05)
    wander = float(r.get('wander_distance') or 0) if int(float(r.get('MovementType') or 0)) == 1 else 0
    if e in BODIES:
        wander = 0
    spawns.append(dict(entry=e, x=x, y=y, z=z, o=float(r.get('orientation') or 0), wander=min(8.0, wander), air=air))
assert {s['entry'] for s in spawns} == set(here), set(here) ^ {s['entry'] for s in spawns}
air_share = {e: sum(s['air'] for s in spawns if s['entry'] == e) / max(1, sum(1 for s in spawns if s['entry'] == e)) for e in region}
flyers = sorted(e for e, v in air_share.items() if v >= 0.5 and e not in VENDORS and e not in TRAINERS and e not in CRIT and e not in BOSS and ('Sprite' in ct[e]['name'] or 'Vortex' in ct[e]['name']))
#   everything else that hangs off the walkable ground is set down: on the floor below, enemies else on the nearest ground
snapped = collections.Counter()
centres = [tuple(sum(v[k] for v in p) / len(p) for k in range(3)) for p, c in nav]
for s in spawns:
    if not s['air'] or s['entry'] in flyers or s['entry'] in B1['flyers']:
        continue
    below = [h for h in heights(s['x'], s['y']) if s['z'] - 60 <= h < s['z']]
    if below:
        s['z'] = max(below) + 0.05
        snapped['floor below'] += 1
    elif s['entry'] in FOES | BEASTS_N:
        c = min((c for c in centres if abs(c[0] - s['x']) < 20 and abs(c[1] - s['y']) < 20 and abs(c[2] - s['z']) < 15), key=lambda c: math.dist(c, (s['x'], s['y'], s['z'])), default=None)
        if c:
            s['x'], s['y'], s['z'] = c[0], c[1], c[2] + 0.05
            snapped['nearest ground'] += 1
        else:
            snapped['left as is'] += 1
    else:
        snapped['left as is'] += 1
print('off the walkable ground:', dict(snapped))
sql.append('DELETE FROM `creature_template_movement` WHERE `CreatureId` IN (%s);' % entries)
insert('creature_template_movement', [OD(CreatureId=e, Ground=0, Swim=1, Flight=1, Rooted=0, Chase=0, Random=0) for e in flyers])
for s in spawns:
    if s['air'] and s['entry'] not in flyers:
        s['wander'] = 0
mine_ = "`map` = %d AND `Comment` LIKE 'ZEPHQ2A %%'" % MAP
sql.append('DELETE FROM `creature` WHERE %s;' % mine_)
sql.append('SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;')
sql.append("SELECT IF(@g + %d + 10000 < @spawn_limit, 'guid base OK', 'ABORT: no guid room') AS guid_check;" % len(spawns))
one = collections.Counter(s['entry'] for s in spawns)
srows = ["(@g + %d, %d, %d, 1, 1, 0, %.3f, %.3f, %.3f, %.4f, %d, %d, %d, 'ZEPHQ2A %d')" % (n, s['entry'], MAP, s['x'], s['y'], s['z'], s['o'],
         (120 if one[s['entry']] <= 2 else 60) if s['entry'] in FOES | BEASTS_N else 120, int(s['wander']), 1 if s['wander'] >= 1 else 0, s['entry'])
         for n, s in enumerate(sorted(spawns, key=lambda s: (s['entry'], s['x'], s['y'])), 1)]
used_tables.add('creature')
for k in range(0, len(srows), 400):
    sql.append('INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`) VALUES\n%s;' % ',\n'.join(srows[k:k + 400]))
# ====================================================================== objects
gobj = Dbc(rd(J(SRV, 'Data', 'dbc', 'GameObjectDisplayInfo.dbc')))
assert all(gobj.get(v[0]) for v in OBJ.values())
#   repack object -> stock object placed at the same spot (gathering, mail and crafting)
STOCKGO = {1617: 1617, 1618: 1618, 1619: 1619, 1620: 1620, 1731: 1731, 652323: 142075, 652324: 142075, 703257: 142075, 652527: 1744, 652529: 1744, 652530: 1744, 652531: 1744,
           652532: 1744, 617856: 1744, 652528: 1685, 652533: 1685, 652541: 1685, 617854: 1685, 638849: 1915, 652589: 1915, 529161: 1915, 673450: 1915}
assert set(STOCKGO.values()) <= stock_ids('gameobject_template'), set(STOCKGO.values()) - stock_ids('gameobject_template')
gos = []
for r in sorted(rrows('select * from gameobject where map=?', (RMAP,)), key=lambda r: int(r['guid'])):
    e = int(r['id'])
    x, y, z = (float(r[k]) for k in ('position_x', 'position_y', 'position_z'))
    if not (RG['box'][0] <= x <= RG['box'][1] and RG['box'][2] <= y <= RG['box'][3]) or (RG['old'][0] <= x <= RG['old'][1] and RG['old'][2] <= y <= RG['old'][3]):
        continue
    new = e if e in OBJ else STOCKGO.get(e)
    if not new or any(g[0] == new and math.hypot(x - g[1], y - g[2]) < 3 for g in gos):
        continue
    h = floor(x, y, z, 1.5)
    gos.append((new, x, y, z if h is None or new not in OBJ else h, float(r.get('orientation') or 0)))
goes = ', '.join(map(str, OBJ))
sql.append('DELETE FROM `gameobject` WHERE %s;' % mine_)
sql.append('DELETE FROM `gameobject_template` WHERE `entry` IN (%s);' % goes)
used_tables.add('gameobject_template')
sql.append("INSERT INTO `gameobject_template` (`entry`, `type`, `displayId`, `name`, `IconName`, `castBarCaption`, `size`, `Data0`, `Data1`, `Data2`, `Data3`, `Data4`, `Data5`, `Data6`, `Data7`, `Data8`) VALUES\n%s;" % ',\n'.join(
    "(%d, %d, %d, %s, '', '', %s, 0, %d, 0, %d, 0, %d, 0, 0, 0)" % (e, v[6], v[0], q(v[1]), q(float(v[2])), v[3] if v[6] == 10 else 0, 1500 if v[6] == 10 else 0, v[4]) for e, v in OBJ.items()))
sql.append('SELECT COALESCE(MAX(`guid`), 0) INTO @o FROM `gameobject` WHERE `guid` < @spawn_limit;')
gorows = ["(@o + %d, %d, %d, 1, 1, %.3f, %.3f, %.3f, %.4f, 0.00000, 0.00000, %.5f, %.5f, %d, 255, 1, 'ZEPHQ2A %d')" % (n, e, MAP, x, y, z, o, math.sin(o / 2), math.cos(o / 2), OBJ[e][5] if e in OBJ else 180, e)
          for n, (e, x, y, z, o) in enumerate(gos, 1)]
used_tables.add('gameobject')
sql.append('INSERT INTO `gameobject` (`guid`, `id`, `map`, `spawnMask`, `phaseMask`, `position_x`, `position_y`, `position_z`, `orientation`, `rotation0`, `rotation1`, `rotation2`, `rotation3`, `spawntimesecs`, `animprogress`, `state`, `Comment`) VALUES\n%s;' % ',\n'.join(gorows))
# ====================================================================== quests
exec('# ---------------- rows' + open(J(W, 'quests.py'), encoding='utf-8').read().split('# ---------------- rows')[1])
checks = [('creature_template', '`entry` IN (%s)' % entries, len(OWN)), ('creature', mine_, len(srows)), ('creature_template_model', '`CreatureID` IN (%s)' % entries, len(mrows)),
          ('npc_vendor', '`entry` IN (%s)' % ', '.join(map(str, VENDORS)), len(vend)), ('creature_default_trainer', '`CreatureId` IN (%s)' % ', '.join(map(str, TRAINERS)), len(TRAINERS)),
          ('gameobject_template', '`entry` IN (%s)' % goes, len(OBJ)), ('gameobject', mine_, len(gorows)), ('quest_template', '`ID` IN (%s)' % qids, len(QUESTS)),
          ('creature_queststarter', '`quest` IN (%s)' % qids, len(starts)), ('gameobject_queststarter', '`quest` IN (%s)' % qids, len(gostarts)),
          ('creature_questender', '`quest` IN (%s)' % qids, len(ends)), ('quest_poi', '`QuestID` IN (%s)' % qids, len(poi))]
sql.append('SELECT ' + ',\n       '.join('(SELECT COUNT(*) FROM `%s` WHERE %s) AS %s_must_be_%d' % (t, w, t, n) for t, w, n in checks) + ';')
install = u'-- ZEPHQ2A V1 (Claude) - 泽风岛第二批：申达尔高地到瓦拉纳尔，联盟 %d 个任务。前提：ZEPHQ1A V1 已装。先跑 01 检查，停 worldserver 后执行本文件(acore_world)。可重复执行。\n' % len(QUESTS) + '\n'.join(sql) + '\n'
check = u'''-- ZEPHQ2A V1 安装前检查(只读，acore_world)。最后一行应为 0、0、0、25。
SET NAMES utf8mb4;
SELECT (SELECT COUNT(*) FROM `creature_template` WHERE `entry` IN (%s) AND `name` NOT IN (%s)) AS foreign_creatures_must_be_0,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` IN (%s) AND `LogTitle` NOT IN (%s)) AS foreign_quests_must_be_0,
       (SELECT COUNT(*) FROM `gameobject_template` WHERE `entry` IN (%s) AND `name` NOT IN (%s)) AS foreign_objects_must_be_0,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` IN (%s)) AS batch1_quests_must_be_25;
''' % (entries, ', '.join(q(names[e][0]) for e in OWN), qids, ', '.join(q(r['LogTitle']) for r in qrows), goes, ', '.join(q(v[1]) for v in OBJ.values()), ', '.join(map(str, B1['plan'])))
undo_lines = ['DELETE FROM `creature` WHERE %s;' % mine_, 'DELETE FROM `gameobject` WHERE %s;' % mine_, 'DELETE FROM `gameobject_template` WHERE `entry` IN (%s);' % goes]
undo_lines += ['DELETE FROM `creature_template` WHERE `entry` IN (%s);' % entries, "DELETE FROM `creature_template_locale` WHERE `entry` IN (%s) AND `locale` = 'zhCN';" % entries,
               'DELETE FROM `creature_template_model` WHERE `CreatureID` IN (%s);' % entries, 'DELETE FROM `creature_template_movement` WHERE `CreatureId` IN (%s);' % entries,
               'DELETE FROM `creature_template_addon` WHERE `entry` IN (%s);' % entries,
               'DELETE FROM `creature_model_info` WHERE `DisplayID` BETWEEN %d AND %d;' % (min(display_id.values()), max(display_id.values())),
               'DELETE FROM `npc_vendor` WHERE `entry` IN (%s);' % ', '.join(map(str, VENDORS)), 'DELETE FROM `creature_default_trainer` WHERE `CreatureId` IN (%s);' % ', '.join(map(str, TRAINERS)),
               "DELETE FROM `creature_loot_template` WHERE `Entry` IN (%s) AND `Comment` = 'ZEPHQ2A';" % ', '.join(map(str, loot_ids))]
undo_lines += ['DELETE FROM `%s` WHERE `ID` IN (%s);' % (t, qids) for t in ('quest_template', 'quest_template_addon', 'quest_offer_reward', 'quest_request_items')]
undo_lines += ["DELETE FROM `%s` WHERE `ID` IN (%s) AND `locale` = 'zhCN';" % (t, qids) for t in ('quest_template_locale', 'quest_offer_reward_locale', 'quest_request_items_locale')]
undo_lines += ['DELETE FROM `%s` WHERE `quest` IN (%s);' % (t, qids) for t in ('creature_queststarter', 'creature_questender', 'gameobject_queststarter')]
undo_lines += ['DELETE FROM `%s` WHERE `QuestID` IN (%s);' % (t, qids) for t in ('quest_poi', 'quest_poi_points')]
undo = u'-- 撤销 ZEPHQ2A (停服执行，acore_world)。\nSET NAMES utf8mb4;\n' + '\n'.join(undo_lines) + '\n'
for n, text in (('01_check_zephq2a.sql', check), ('02_world_zephq2a_v1.sql', install), ('undo_zephq2a.sql', undo)):
    write(J(OUT, 'sql', n), text.encode('utf-8'))
# ====================================================================== Lua: the three scenes and the talk credits
first = {}
for s in spawns:
    first.setdefault(s['entry'], s)
am = first[AAMELIA]
ring = []
for rad in (26, 24, 28, 22, 20):
    for k in range(24):
        a = k * 2 * math.pi / 24
        pts = [(am['x'] + rad * t / 13 * math.cos(a), am['y'] + rad * t / 13 * math.sin(a)) for t in range(1, 14)]
        z, ok = am['z'], True
        for x, y in pts:
            h = floor(x, y, z, 2.0)
            if h is None:
                ok = False
                break
            z = h
        if ok and not ring:
            #   toward the bandits' side of the orchard when possible (south of the house)
            ring.append((pts[-1][0], pts[-1][1], z + 0.2, pts[8][0], pts[8][1], floor(pts[8][0], pts[8][1], z, 4.0) or z, rad, math.cos(a)))
    if ring:
        break
assert ring, 'no walkable approach to Aamelia'
fx, fy, fz, mx, my, mz, rad, _ = ring[0]
inn = first[252076]
lua = open(J(W, 'ZephrasBatch2.lua'), encoding='utf-8').read()
for tag, val in (('--COME--', '%.2f, %.2f, %.2f' % (fx, fy, fz)), ('--MEET--', '%.2f, %.2f, %.2f' % (mx, my, mz + 0.2)), ('--INN--', '%.2f, %.2f, %.2f' % (inn['x'], inn['y'], inn['z']))):
    assert lua.count(tag) == 1, tag
    lua = lua.replace(tag, val)
write(J(OUT, 'lua', 'ZephrasBatch2.lua'), lua.encode('utf-8'))
exec(open(J(W, 'offline.py'), encoding='utf-8').read())
pickle.dump(dict(hashes=hashes, checks=checks, want=[c[2] for c in checks], spawns=spawns, gos=gos, names=names, standins=standins, flyers=flyers, quests=qrows, plan=PLAN,
                 display=display_id, model=model_id, vendors=VENDORS, trainers=TRAINERS, overlay=len(ovl), slim=len(M['slim']), alias=len(add.split(b'\r\n')) - 1,
                 own=OWN, event=(fx, fy, fz, mx, my, mz), inn=(inn['x'], inn['y'], inn['z']), codex=dict(state)), open(J(W, 'built.pkl'), 'wb'))
print('creature templates', len(OWN), 'spawns', len(spawns), 'flyers', len(flyers), 'objects', len(gos), dict(collections.Counter(g[0] for g in gos)))
print('vendors', len(VENDORS), 'vendor rows', len(vend), 'trainers', len(TRAINERS), 'stand-ins', len(standins), 'loot rows', len(loot_rows))
print('event approach', [round(v, 1) for v in (fx, fy, fz)], 'radius', rad, 'inn', [round(v, 1) for v in (inn['x'], inn['y'], inn['z'])])
print('readback', [c[2] for c in checks])
