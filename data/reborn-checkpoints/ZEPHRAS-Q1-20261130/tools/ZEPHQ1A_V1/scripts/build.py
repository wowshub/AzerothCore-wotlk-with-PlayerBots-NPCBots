# -*- coding: utf-8 -*-
"""ZEPHQ1 V1: Thendal Grove (Zephras Isle, map 12991), Alliance: models, creatures, quests, vendors, trainers.
python build.py   -> q1/out (client and server files, SQL, Lua), offline tests."""
import io, os, sys, re, math, glob, pickle, sqlite3, struct, shutil, hashlib, collections, subprocess

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
B = chr(92)
W = r'D:\_zsdc\forever\q1'
OUT = J(W, 'out')
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
SRV = J(WS, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend')
CODE = J(WS, 'beascendcode', 'AzerothCore-wotlk-with-PlayerBots-NPCBots', 'data', 'sql', 'base', 'db_world')
CLIENT = u'C:\\000ref\\WarcraftXL试装_client'
exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0].replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", ''))
D = pickle.load(open(J(W, 'data.pkl'), 'rb'))
M = pickle.load(open(J(W, 'models.pkl'), 'rb'))
LK = pickle.load(open(J(W, 'looks.pkl'), 'rb'))
MAP, ZONE, WMA, SORT = 12991, 56593, 20440, 16593
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
rd = lambda p: open(p, 'rb').read()
sha = lambda b: hashlib.sha256(b).hexdigest()
fb = lambda v: struct.unpack('<I', struct.pack('<f', v))[0]
uf = lambda v: struct.unpack('<f', struct.pack('<I', v))[0]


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


# ====================================================================== client and server tables
eff = {n: dict(carriers('DBFilesClient' + B + n))[a] for n, a in (('CreatureDisplayInfo.dbc', 'Patch-YB.mpq'), ('CreatureModelData.dbc', 'Patch-YB.mpq'), ('AreaTable.dbc', 'Patch-X.mpq'))}
for n, a in (('AreaTable.dbc', 'Patch-X.mpq'),):
    c = [x for x, _ in carriers('DBFilesClient' + B + n)]
    assert not [x for x in c if x.lower().startswith('patch-') and x.lower() > a.lower()], c
sets = {}
sets['client'] = {n: Dbc(v) for n, v in eff.items()}
sets['server'] = {n: Dbc(rd(J(SRV, 'Data', 'dbc', n))) for n in eff}
sets['serverzh'] = {n: Dbc(rd(J(SRV, 'Data', 'dbc', 'zhCN', n))) for n in ('CreatureDisplayInfo.dbc', 'CreatureModelData.dbc')}
FIRST = 712046
used_m = {r[0] for s in sets.values() for r in s['CreatureModelData.dbc'].recs}
used_d = {r[0] for s in sets.values() for r in s['CreatureDisplayInfo.dbc'].recs}
fids = list(M['names'])
model_id = {f: FIRST + i for i, f in enumerate(fids)}
assert not set(model_id.values()) & used_m
looks = M['looks']
display_id = {d: FIRST + i for i, d in enumerate(sorted(looks))}
assert not set(display_id.values()) & used_d, 'display ids taken'
TEMPLATE = {'Vuldren': r'creature\wolf\wolf.', 'Ursera': r'creature\bear\bear.', 'Cirrusfly': r'creature\silithidwasp\silithidwasp.', 'RoilingWinds': r'creature\airelemental\airelemental.',
            'Hoarder': r'creature\rat\rat.', 'Wisp': r'creature\wisp\wisp.', 'Fireflies': r'creature\wisp\wisp.', 'Peeps': r'creature\chicken\chicken.', 'Haal': r'creature\wisp\wisp.',
            'Meeri': r'creature\wisp\wisp.'}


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
        name = M['names'][f]
        r = list(cdi.get(display_pick[f]) or cdi.get(1052))
        r[0], r[1], r[3] = display_id[d], model_id[f], 0
        r[4], r[5] = fb(v['scale']), 255
        types = M['info'][f]['types']
        for k, typ in enumerate((11, 12, 13)):
            t = v['tex'][k] if k < len(v['tex']) else 0
            r[6 + k] = cdi.add(M['texname'][t]) if typ in types and t else 0
        r[9] = 0
        if len(r) > 14:
            r[14] = 0
        cdi.append(r)
# the zone row used only to sort the quest log (smallint column)
for side in ('client', 'server'):
    at = sets[side]['AreaTable.dbc']
    assert not at.get(SORT)
    bits = {r[3] for s in ('client', 'server') for r in sets[s]['AreaTable.dbc'].recs}
    bit = next(b for b in range(4095, 0, -1) if b not in bits)
    row = list(at.get(ZONE))
    row[0], row[2], row[3] = SORT, 0, bit if side == 'client' else SORT_BIT
    SORT_BIT = row[3]
    at.append(row)
hashes = []
for side, T in sets.items():
    for n, t in T.items():
        new = t.blob()
        if side == 'client':
            arch = 'Patch-X' if n == 'AreaTable.dbc' else 'Patch-YB'
            write(J(OUT, 'client', arch, 'DBFilesClient', n), new)
            write(J(OUT, 'undo', 'client', arch, 'DBFilesClient', n), t.raw)
            hashes.append((u'客户端 %s %s' % (arch[6:], n), t.raw, new))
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
        assert line.split(b';')[0] + b';' not in al and line.split(b';')[1] not in al, line
al2 = al + (b'' if al.endswith(b'\n') else b'\r\n') + add
write(J(OUT, 'client_root', 'Data', 'Retail', 'aliases_maps.csv'), al2)
write(J(OUT, 'undo', 'client_root', 'Data', 'Retail', 'aliases_maps.csv'), al)
hashes.append((u'客户端 aliases_maps.csv', al, al2))
BUILD = 'c9fa1a64b0170829cc5c5c98c71025c3'
REL = J('Data', 'Retail', 'CdnCache', 'wow-' + BUILD, '2', 'strict')
cache = J(W, 'stage', 'CdnCache', 'wow-' + BUILD, '2', 'strict')
for f in M['slim']:
    write(J(OUT, 'slim', REL, 'id-%d.bin' % f), rd(J(cache, 'id-%d.bin' % f)))
# ====================================================================== SQL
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


ct = {int(r['entry']): r for r in D['creature_template']}
lv = {int(r['entry']): (int(r['level_min']), int(r['level_max'])) for r in D['creature_classic_level']}
zhn = {int(r['entry']): r['Name'] for r in D['creature_template_locale'] if r.get('Name')}
ZH = {250873: u'幼年瓦尔德伦', 251437: u'萤火虫', 250926: u'瘦弱的乌萨拉', 251169: u'烦人的卷云蝇', 251160: u'奥拉凯斯信徒', 273458: u'小精灵', 250937: u'乌萨拉食腐者', 251143: u'翻滚的狂风',
      251402: u'卷云蝇兵蝇', 251306: u'囤积兽', 251559: u'囤积兽', 251428: u'囤积兽', 255979: u'森达尔林地游侠', 251404: u'卷云蝇女王', 251115: u'乌尔萨娜', 249363: u'雅拉·捕风',
      251361: u'逐日者罗里安', 251362: u'艾莉·远心', 251363: u'收藏家达莉亚', 251364: u'德斯汀·三锻', 251365: u'乔莉·明野', 251366: u'烈风之埃瑟恩', 251368: u'埃拉特里尔·轻羽',
      251371: u'法洛恩·落风', 251373: u'锡顿·银风', 251374: u'塑风者波罗', 251376: u'泰丽·远见', 251379: u'多莉·明语', 251389: u'阿克利·暮刃', 251487: u'文塔丽·明愿',
      251537: u'乌阿莉亚·日冠', 251617: u'啾啾', 251964: u'剑圣任', 251965: u'费弗拉斯·天锤', 255002: u'莱夫', 257551: u'瓦蕾亚·谷风', 257554: u'哈兰·鹰眼', 263113: u'米莉亚尔·雾醒',
      273459: u'哈尔', 273460: u'米莉', 251166: u'大地的微型化身'}
SKIP = {6491, 251487}          # spirit healers already placed by ZEPH1A; the Windshaper (Horde) skysight trainer
region = sorted(e for e in LK['region'] if e not in SKIP)
FOES = {250873: (7, 1.0), 251169: (7, 0.8), 250926: (14, 1.0), 250937: (14, 1.0), 251160: (14, 1.0), 251143: (14, 1.0), 251402: (14, 0.9), 251404: (14, 1.8), 251115: (14, 1.6)}
CRITTERS = {251306, 251559, 251428, 251617}
AMBIENT = {251437, 273458, 273459, 273460, 255002}
VENDORS = {251364: (54, 4225), 251365: (152, 129), 251537: (836, 4225), 251965: (1213, 4225)}
TRAINERS = {251964: 2, 251376: 8, 251389: 10, 251379: 17, 251373: 33, 251374: 15, 9251001: 6, 9251002: 12, 9251003: 32}
CUSTOM = OD([(9251001, (u'Lightsworn Aerith', u'誓光者艾瑞丝', 'f', u'圣骑士训练师')), (9251002, (u'Priestess Velana', u'女祭司薇拉娜', 'f', u'牧师训练师')),
             (9251003, (u'Voidcaller Sorin', u'唤虚者索林', 'm', u'术士训练师'))])
CREDITS = OD([(9251010, u'阿基尔印记'), (9251011, u'优雅坠落'), (9251012, u'观察锚点水晶塔')])
# stock stand-ins for the Forever humanoid looks (custom character looks cannot be drawn here)
FEMALE = [15522, 15518, 15520, 15516, 15924, 17265, 17266]
MALE = [15521, 15519, 15524, 17289, 17290, 15906]
GUARD_M, GUARD_F = [15936, 17264], [17265, 17266]
CULTIST = [15513]
srv_cdi = sets['server']['CreatureDisplayInfo.dbc']
assert all(srv_cdi.get(d) for d in FEMALE + MALE + GUARD_M + GUARD_F + CULTIST + [1162])
md = collections.defaultdict(list)
for r in D['creature_template_model']:
    e = int(r['CreatureID'])
    t = (int(r['CreatureDisplayID']), float(r.get('DisplayScale') or 1))
    if t not in md[e]:
        md[e].append(t)
is_female = lambda d: LK['looks'][d]['model'] in (16240, 8103)
counter = collections.Counter()
standins = []
shown = {}
for e in region:
    got = []
    for d, sc in md[e]:
        if d in looks:
            got.append((display_id[d], sc))
        elif d == 1162:
            got.append((1162, 1.0))
        elif d in LK['looks'] and LK['looks'][d]['extra']:
            if e == 251160:
                pick = CULTIST[0]
            elif e == 255979:
                pool = GUARD_F if is_female(d) else GUARD_M
                pick = pool[counter['guard', is_female(d)] % len(pool)]
                counter['guard', is_female(d)] += 1
            else:
                pool = FEMALE if is_female(d) else MALE
                pick = pool[counter[is_female(d)] % len(pool)]
                counter[is_female(d)] += 1
            if (pick, 1.0) not in got:
                got.append((pick, 1.0))
    assert got, ('no look', e, md[e])
    if any(LK['looks'].get(d, {}).get('extra') for d, _ in md[e]):
        standins.append(e)
    shown[e] = got[:4]
for e, (en, zh, sex, sub) in CUSTOM.items():
    shown[e] = [(FEMALE[-1] if sex == 'f' else MALE[-1], 1.0)]
OWN = sorted(set(region) | set(CUSTOM) | set(CREDITS))
for t, ids in (('creature_template', OWN), ('quest_template', D['ids'] + [9250001, 9250002, 9250003]), ('gameobject_template', [613286, 9251101])):
    assert not set(ids) & stock_ids(t), (t, set(ids) & stock_ids(t))
for p in glob.glob(J(WS, '000Ascendupdate', '*', '*', '*', '*.sql')):
    s = open(p, encoding='utf-8', errors='replace').read()
    assert not [e for e in OWN + [613286, 9251101] if re.search(r'\b%d\b' % e, s)] or 'ZEPH' in p, p
QUESTS = [92460, 92461, 92462, 92463, 92474, 92464, 92465, 92469, 92471, 92473, 92597, 94414, 93552, 92481, 92482, 92483, 92484, 92485, 92532, 9250001, 9250002, 9250003, 92466, 92467, 92468]
entries = ', '.join(map(str, OWN))
qids = ', '.join(map(str, QUESTS))
names = {}
for e in OWN:
    if e in CUSTOM:
        names[e] = (u'%s %s' % CUSTOM[e][:2], CUSTOM[e][1], CUSTOM[e][3])
    elif e in CREDITS:
        names[e] = (CREDITS[e], CREDITS[e], '')
    else:
        zh = ZH.get(e) or zhn.get(e) or ct[e]['name']
        names[e] = (u'%s %s' % (ct[e]['name'], zh), zh, u'林地游侠' if e == 255979 else '')
sql.append('SET NAMES utf8mb4;\nSET @spawn_limit := 16777215;')
sql.append('DELETE FROM `creature_model_info` WHERE `DisplayID` BETWEEN %d AND %d;' % (min(display_id.values()), max(display_id.values())))
minfo = {int(r['DisplayID']): r for r in D['creature_model_info']}
insert('creature_model_info', [OD(DisplayID=new, BoundingRadius=round(float(minfo[d]['BoundingRadius']), 3) if d in minfo else 0.4, CombatReach=round(float(minfo[d]['CombatReach']), 3) if d in minfo else 1.5,
                                  Gender=2, DisplayID_Other_Gender=0) for d, new in sorted(display_id.items())])
sql.append('DELETE FROM `creature_template` WHERE `entry` IN (%s);' % entries)
rows = []
for e in OWN:
    t = ct.get(e, {})
    lo, hi = lv.get(e, (1, 1))
    fac, npc, flags, hp, dmg, atype, det, loot, exp_ = 11, int(t.get('npcflag') or 0) & 3, 768, 1.0, 1.0, int(t.get('type') or 7), 20.0, 0, 0.0
    if e in FOES:
        fac, hp = FOES[e]
        npc, flags, det, exp_ = 0, 0, 12.0, 1.0
        loot = e
    elif e in CRITTERS:
        fac, npc, flags = 31, 0, 0
    elif e in AMBIENT:
        fac, npc, flags = 35, 0, 768
    elif e == 255979:
        lo = hi = 10
        fac, npc, flags, hp, dmg = 11, 0, 0, 3.0, 1.0
    elif e in CREDITS:
        lo = hi = 1
        fac, npc, flags, atype = 35, 0, 768, 10
    elif e in CUSTOM:
        lo = hi = 20
        npc, atype = 51, 7
    elif e == 251166:
        fac, npc = 35, 2
    if e in VENDORS:
        npc = VENDORS[e][1]
    if e in TRAINERS:
        npc = 51 if e in (251373, 251374, 251376, 251379, 251389, 251964) or e in CUSTOM else npc
    if e == 257554:
        npc = 3
    if e in (251361, 251362, 251368, 249363, 251366, 257551, 251371, 257554, 251363, 263113, 251379, 251376, 251389, 251374, 251373, 251964, 251166, 9251001, 9251002, 9251003):
        npc |= 3      # quest givers
    rows.append(OD(entry=e, name=names[e][0], subname=names[e][2], minlevel=lo, maxlevel=hi, exp=0, faction=fac, npcflag=npc, speed_walk=1.0, speed_run=1.14286, detection_range=det, rank=0,
                   DamageModifier=dmg, BaseAttackTime=2000, RangeAttackTime=2000, unit_class=1, unit_flags=flags, unit_flags2=2048, type=atype, lootid=loot,
                   mingold=1 + lo if e in FOES and fac == 14 else 0, maxgold=3 + 3 * hi if e in FOES and fac == 14 else 0, AIName='', MovementType=0, HealthModifier=hp, ManaModifier=1.0, ArmorModifier=1.0,
                   ExperienceModifier=exp_, RegenHealth=1, flags_extra=0, KillCredit1=9251010 if e == 251160 else 0))
insert('creature_template', rows)
sql.append("DELETE FROM `creature_template_locale` WHERE `entry` IN (%s) AND `locale` = 'zhCN';" % entries)
insert('creature_template_locale', [OD(entry=e, locale='zhCN', Name=names[e][1], Title=names[e][2]) for e in OWN])
sql.append('DELETE FROM `creature_template_model` WHERE `CreatureID` IN (%s);' % entries)
mrows = []
for e in OWN:
    for i, (d, sc) in enumerate(shown.get(e, [(11686, 1.0)])):
        mrows.append(OD(CreatureID=e, Idx=i, CreatureDisplayID=d, DisplayScale=float(sc), Probability=1.0))
insert('creature_template_model', mrows)
sql.append('DELETE FROM `npc_vendor` WHERE `entry` IN (%s);' % ', '.join(map(str, VENDORS)))
vend = []
for e, (src, _) in sorted(VENDORS.items()):
    items = [int(m) for m in re.findall(r'^\(%d,-?\d+,(\d+),' % src, base('npc_vendor'), re.M)]
    assert items, src
    vend += [OD(entry=e, slot=0, item=i, maxcount=0, incrtime=0, ExtendedCost=0) for i in items if i < 20000]
insert('npc_vendor', vend)
sql.append('DELETE FROM `creature_default_trainer` WHERE `CreatureId` IN (%s);' % ', '.join(map(str, TRAINERS)))
insert('creature_default_trainer', [OD(CreatureId=e, TrainerId=t) for e, t in sorted(TRAINERS.items())])
foes = ', '.join(map(str, sorted(FOES)))
sql.append("DELETE FROM `creature_loot_template` WHERE `Entry` IN (%s) AND `Comment` = 'ZEPHQ1A';" % foes)
sql.append("INSERT INTO `creature_loot_template` (`Entry`, `Item`, `Reference`, `Chance`, `QuestRequired`, `LootMode`, `GroupId`, `MinCount`, `MaxCount`, `Comment`) VALUES\n%s;" % ',\n'.join(
    "(%d, %d, 0, %d, 0, 1, 0, 1, 1, 'ZEPHQ1A')" % (e, i, c) for e in sorted(FOES) for i, c in ((7073, 30), (7074, 25), (4540, 10), (159, 10))))
# ------------------------------------------------------------------ ground check and spawns
S_ = 1600.0 / 3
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
BOX = LK['box']
spawns = []
seen = set()
for r in sorted(D['creature_all'], key=lambda r: int(r['guid'])):
    e = int(r['id'])
    x, y, z = (float(r[k]) for k in ('position_x', 'position_y', 'position_z'))
    if e not in region or not (BOX[0] <= x <= BOX[1] and BOX[2] <= y <= BOX[3]) or (e, round(x), round(y)) in seen:
        continue
    seen.add((e, round(x), round(y)))
    h = floor(x, y, z)
    air = h is None
    if not air:
        z = max(z, h + 0.05)
    wander = float(r.get('wander_distance') or 0) if int(float(r.get('MovementType') or 0)) == 1 else 0
    spawns.append(dict(entry=e, x=x, y=y, z=z, o=float(r.get('orientation') or 0), wander=min(8.0, wander), air=air))
air_share = {e: sum(s['air'] for s in spawns if s['entry'] == e) / max(1, sum(1 for s in spawns if s['entry'] == e)) for e in region}
flyers = sorted(e for e, v in air_share.items() if v >= 0.5 and e not in VENDORS and e not in TRAINERS and e not in CRITTERS)
sql.append('DELETE FROM `creature_template_movement` WHERE `CreatureId` IN (%s);' % entries)
insert('creature_template_movement', [OD(CreatureId=e, Ground=0, Swim=1, Flight=1, Rooted=0, Chase=0, Random=0) for e in flyers])
for s in spawns:
    if s['air'] and s['entry'] not in flyers:
        s['wander'] = 0
rorian = next(s for s in spawns if s['entry'] == 251361)
ring = lambda r, n=24: [(r * math.cos(k * 2 * math.pi / n), r * math.sin(k * 2 * math.pi / n)) for k in range(n)]
for e in CUSTOM:
    for dx, dy in ring(8) + ring(11) + ring(14) + ring(17):
        x, y = rorian['x'] + dx, rorian['y'] + dy
        h = floor(x, y, rorian['z'], 1.2)
        if h is not None and all(math.hypot(x - s['x'], y - s['y']) > 4 for s in spawns):
            spawns.append(dict(entry=e, x=x, y=y, z=h + 0.05, o=math.atan2(rorian['y'] - y, rorian['x'] - x) % (2 * math.pi), wander=0, air=False))
            break
    else:
        raise AssertionError('no room for trainer')
mine_ = "`map` = %d AND `Comment` LIKE 'ZEPHQ1A %%'" % MAP
sql.append('DELETE FROM `creature` WHERE %s;' % mine_)
sql.append('SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;')
sql.append("SELECT IF(@g + %d + 10000 < @spawn_limit, 'guid base OK', 'ABORT: no guid room') AS guid_check;" % len(spawns))
srows = ["(@g + %d, %d, %d, 1, 1, 0, %.3f, %.3f, %.3f, %.4f, %d, %d, %d, 'ZEPHQ1A %d')" % (n, s['entry'], MAP, s['x'], s['y'], s['z'], s['o'], 40 if s['entry'] in FOES else 120,
                                                                                          int(s['wander']), 1 if s['wander'] >= 1 else 0, s['entry']) for n, s in enumerate(sorted(spawns, key=lambda s: (s['entry'], s['x'])), 1)]
used_tables.add('creature')
sql.append('INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`) VALUES\n%s;' % ',\n'.join(srows))
# ------------------------------------------------------------------ objects: windstones, the leyline, gathering nodes
WIND, LEY = 613286, 9251101
god = sets['server']
gobj = Dbc(rd(J(SRV, 'Data', 'dbc', 'GameObjectDisplayInfo.dbc')))
assert gobj.get(6751) and gobj.get(7055)
gos = []
for r in D['gameobject_all']:
    e = int(r['id'])
    x, y, z = (float(r[k]) for k in ('position_x', 'position_y', 'position_z'))
    if not (BOX[0] <= x <= BOX[1] and BOX[2] <= y <= BOX[3]):
        continue
    o = float(r.get('orientation') or 0)
    if e == WIND or e in (1617, 1618, 1619, 1731):
        if all(math.hypot(x - g[1], y - g[2]) > 4 for g in gos):
            h = floor(x, y, z, 4.0)
            gos.append((e, x, y, z if h is None else h, o))
ley = next(r for r in D['gameobject_all'] if int(r['id']) == 613248 or int(r['id']) == 602735 and float(r['position_x']) > 4200) if False else None
LEYPOS = (4294.4775, 1655.9132, 940.292)
hl = floor(LEYPOS[0], LEYPOS[1], LEYPOS[2], 5.0)
gos.append((LEY, LEYPOS[0], LEYPOS[1], LEYPOS[2] if hl is None else hl + 0.3, 0.0))
assert sum(g[0] == WIND for g in gos) >= 8
OBJ = OD([(WIND, (6751, u'Raw Windstone 原生风之石', 0.5, 93552, 30)), (LEY, (7055, u'Thendal Grove Leyline 森达尔林地魔网(点击感应)', 0.5, 92597, 5))])
goes = ', '.join(map(str, OBJ))
sql.append('DELETE FROM `gameobject` WHERE %s;' % mine_)
sql.append('DELETE FROM `gameobject_template` WHERE `entry` IN (%s);' % goes)
used_tables.add('gameobject_template')
sql.append("INSERT INTO `gameobject_template` (`entry`, `type`, `displayId`, `name`, `IconName`, `castBarCaption`, `size`, `Data0`, `Data1`, `Data2`, `Data3`, `Data4`, `Data5`, `Data6`, `Data7`, `Data8`) VALUES\n%s;" % ',\n'.join(
    "(%d, 10, %d, %s, '', '', %s, 0, %d, 0, 1500, 0, %d, 0, 0, 0)" % (e, v[0], q(v[1]), q(v[2]), v[3], 1 if e == WIND else 0) for e, v in OBJ.items()))
sql.append('SELECT COALESCE(MAX(`guid`), 0) INTO @o FROM `gameobject` WHERE `guid` < @spawn_limit;')
gorows = ["(@o + %d, %d, %d, 1, 1, %.3f, %.3f, %.3f, %.4f, 0.00000, 0.00000, %.5f, %.5f, %d, 255, 1, 'ZEPHQ1A %d')" % (n, e, MAP, x, y, z, o, math.sin(o / 2), math.cos(o / 2), OBJ[e][4] if e in OBJ else 180, e)
          for n, (e, x, y, z, o) in enumerate(gos, 1)]
used_tables.add('gameobject')
sql.append('INSERT INTO `gameobject` (`guid`, `id`, `map`, `spawnMask`, `phaseMask`, `position_x`, `position_y`, `position_z`, `orientation`, `rotation0`, `rotation1`, `rotation2`, `rotation3`, `spawntimesecs`, `animprogress`, `state`, `Comment`) VALUES\n%s;' % ',\n'.join(gorows))
# ------------------------------------------------------------------ quests
exec(open(J(W, 'quests.py'), encoding='utf-8').read())
checks = [('creature_template', '`entry` IN (%s)' % entries, len(OWN)), ('creature', mine_, len(srows)), ('creature_template_model', '`CreatureID` IN (%s)' % entries, len(mrows)),
          ('npc_vendor', '`entry` IN (%s)' % ', '.join(map(str, VENDORS)), len(vend)), ('creature_default_trainer', '`CreatureId` IN (%s)' % ', '.join(map(str, TRAINERS)), len(TRAINERS)),
          ('gameobject_template', '`entry` IN (%s)' % goes, len(OBJ)), ('gameobject', mine_, len(gorows)), ('quest_template', '`ID` IN (%s)' % qids, len(QUESTS)),
          ('creature_queststarter', '`quest` IN (%s)' % qids, len(starts)), ('creature_questender', '`quest` IN (%s)' % qids, len(ends)), ('quest_poi', '`QuestID` IN (%s)' % qids, len(poi))]
sql.append('SELECT ' + ',\n       '.join('(SELECT COUNT(*) FROM `%s` WHERE %s) AS %s_must_be_%d' % (t, w, t, n) for t, w, n in checks) + ';')
install = u'-- ZEPHQ1A V1 (Claude) - 泽风岛第一批：森达尔林地，联盟 %d 个任务。前提：ZEPH1A V2 已装。先跑 01 检查，停 worldserver 后执行本文件(acore_world)。可重复执行。\n' % len(QUESTS) + '\n'.join(sql) + '\n'
check = u'''-- ZEPHQ1A V1 安装前检查(只读，acore_world)。最后一行应为 0、0、0、1。
SET NAMES utf8mb4;
SELECT (SELECT COUNT(*) FROM `creature_template` WHERE `entry` IN (%s) AND `name` NOT IN (%s)) AS foreign_creatures_must_be_0,
       (SELECT COUNT(*) FROM `quest_template` WHERE `ID` IN (%s) AND `LogTitle` NOT IN (%s)) AS foreign_quests_must_be_0,
       (SELECT COUNT(*) FROM `gameobject_template` WHERE `entry` IN (%s) AND `name` NOT IN (%s)) AS foreign_objects_must_be_0,
       (SELECT COUNT(*) FROM `game_graveyard` WHERE `ID` = 127100) AS zeph_map_installed_must_be_1;
''' % (entries, ', '.join(q(names[e][0]) for e in OWN), qids, ', '.join(q(r['LogTitle']) for r in qrows), goes, ', '.join(q(v[1]) for v in OBJ.values()))
undo_lines = ['DELETE FROM `creature` WHERE %s;' % mine_, 'DELETE FROM `gameobject` WHERE %s;' % mine_, 'DELETE FROM `gameobject_template` WHERE `entry` IN (%s);' % goes]
undo_lines += ['DELETE FROM `creature_template` WHERE `entry` IN (%s);' % entries, "DELETE FROM `creature_template_locale` WHERE `entry` IN (%s) AND `locale` = 'zhCN';" % entries,
               'DELETE FROM `creature_template_model` WHERE `CreatureID` IN (%s);' % entries, 'DELETE FROM `creature_template_movement` WHERE `CreatureId` IN (%s);' % entries,
               'DELETE FROM `creature_model_info` WHERE `DisplayID` BETWEEN %d AND %d;' % (min(display_id.values()), max(display_id.values())),
               'DELETE FROM `npc_vendor` WHERE `entry` IN (%s);' % ', '.join(map(str, VENDORS)), 'DELETE FROM `creature_default_trainer` WHERE `CreatureId` IN (%s);' % ', '.join(map(str, TRAINERS)),
               "DELETE FROM `creature_loot_template` WHERE `Entry` IN (%s) AND `Comment` = 'ZEPHQ1A';" % foes]
undo_lines += ['DELETE FROM `%s` WHERE `ID` IN (%s);' % (t, qids) for t in ('quest_template', 'quest_template_addon', 'quest_offer_reward', 'quest_request_items')]
undo_lines += ["DELETE FROM `%s` WHERE `ID` IN (%s) AND `locale` = 'zhCN';" % (t, qids) for t in ('quest_template_locale', 'quest_offer_reward_locale', 'quest_request_items_locale')]
undo_lines += ['DELETE FROM `%s` WHERE `quest` IN (%s);' % (t, qids) for t in ('creature_queststarter', 'creature_questender')]
undo_lines += ['DELETE FROM `%s` WHERE `QuestID` IN (%s);' % (t, qids) for t in ('quest_poi', 'quest_poi_points')]
undo = u'-- 撤销 ZEPHQ1A (停服执行，acore_world)。\nSET NAMES utf8mb4;\n' + '\n'.join(undo_lines) + '\n'
for n, text in (('01_check_zephq1a.sql', check), ('02_world_zephq1a_v1.sql', install), ('undo_zephq1a.sql', undo)):
    write(J(OUT, 'sql', n), text.encode('utf-8'))
# ------------------------------------------------------------------ Lua
top = next(s for s in spawns if s['entry'] == 263113)
lua = open(J(W, 'ZephrasStart.lua'), encoding='utf-8').read()
assert lua.count('--TOP--') == 1
write(J(OUT, 'lua', 'ZephrasStart.lua'), lua.replace('--TOP--', '%.2f, %.2f, %.2f' % (top['x'], top['y'], top['z'])).encode('utf-8'))
exec(open(J(W, 'offline.py'), encoding='utf-8').read())
pickle.dump(dict(hashes=hashes, checks=checks, want=[c[2] for c in checks], spawns=spawns, gos=gos, names=names, standins=standins, flyers=flyers, quests=qrows, plan=PLAN, top=top,
                 display=display_id, vendors=len(vend), overlay=len(ovl), slim=len(M['slim']), alias=len(add.split(b'\r\n')) - 1), open(J(W, 'built.pkl'), 'wb'))
print('creature templates', len(OWN), 'spawns', len(spawns), 'flyers', flyers, 'objects', collections.Counter(g[0] for g in gos), 'vendor rows', len(vend))
print('readback', [c[2] for c in checks])
