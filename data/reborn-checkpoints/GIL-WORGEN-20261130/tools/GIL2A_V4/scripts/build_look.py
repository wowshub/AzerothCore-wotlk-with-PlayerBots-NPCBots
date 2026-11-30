# -*- coding: utf-8 -*-
"""GIL2A looks: new display rows for the Merchant Square creatures, composed baked textures, the retail crow and door.
Writes D:\\_zsdc\\gil\\b1\\out (client and server tables, textures, aliases) and looks_built.pkl."""
import io, os, sys, csv, glob, struct, hashlib, pickle, shutil, subprocess, collections
from PIL import Image, ImageDraw

exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])
sys.path.insert(0, r'D:\_zsdc\home64f\w\source\docs\housing\tools\ui')
sys.path.insert(1, r'D:\_zsdc\er_srv')
from make_worldmap import blp
J = os.path.join
W = r'D:\_zsdc\gil\b1'
OUT = J(W, 'out')
RAW = J(W, 'bake')
A = r'D:\_zsdc\wago_ach\data'
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
SRV = J(WS, r'beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend\Data\dbc')
CLIENT = u'C:\\000ref\\WarcraftXL试装_client'
CODEX = glob.glob(J(WS, u'000Ascendupdate', u'000Ascendupdate20261128', u'codexfix_202611281914_*[!pz6]'))[0]
PROBE = r'D:\_zsdc\home64f\w\build-x64\Release\RetailAssetProbe.exe'
sha = lambda b: hashlib.sha256(b).hexdigest()
fb = lambda v: struct.unpack('<I', struct.pack('<f', v))[0]
bf = lambda v: struct.unpack('<f', struct.pack('<I', v))[0]
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)


class Dbc:
    def __init__(self, d, name):
        magic, n, nf, rs, ss = struct.unpack_from('<4sIIII', d)
        assert magic == b'WDBC' and rs == nf * 4, name
        self.name, self.raw, self.nf, self.rs, self.before = name, d, nf, rs, n
        self.recs = [list(struct.unpack_from('<%dI' % nf, d, 20 + i * rs)) for i in range(n)]
        self.ix = {r[0]: r for r in self.recs}
        self.strs = bytearray(d[20 + n * rs:])

    def text(self, o):
        return self.strs[o:self.strs.index(0, o)].decode('latin1')

    def add_str(self, s):
        o = len(self.strs)
        self.strs += s.encode('utf-8') + b'\0'
        return o

    def add(self, r):
        assert len(r) == self.nf and r[0] not in self.ix, (self.name, r[0])
        self.recs.append(r)
        self.ix[r[0]] = r

    def blob(self):
        out = struct.pack('<4sIIII', b'WDBC', len(self.recs), self.nf, self.rs, len(self.strs)) + b''.join(struct.pack('<%dI' % self.nf, *r) for r in self.recs) + bytes(self.strs)
        n = self.before
        assert out[20:20 + n * self.rs] == self.raw[20:20 + n * self.rs] and out[20 + len(self.recs) * self.rs:].startswith(self.raw[20 + n * self.rs:])
        return out


def winner(name, order):
    c = dict(carriers('DBFilesClient' + B + name))
    for a in order:
        if a in c:
            return a, c[a]
    raise SystemExit((name, list(c)))


# ---------------------------------------------------------------- table bases
tables = {}          # (side, file) -> Dbc ; side: 'client:<archive>' or 'server:<sub>'
for name in ('CreatureDisplayInfo.dbc', 'CreatureModelData.dbc'):
    arch_, live = winner(name, ('Patch-YB.mpq',))
    codex_new = open(J(CODEX, u'04_导入现有Patch-YB.mpq', 'DBFilesClient', name), 'rb').read()
    codex_old = open(J(CODEX, u'backup_原文件', 'Patch-YB.mpq', 'DBFilesClient', name), 'rb').read()
    assert live in (codex_new, codex_old), name + ' in Patch-YB is neither the file before nor after ALPHAWORGEN1A V2'
    tables['client:Patch-YB', name] = Dbc(codex_new, name)
    tables['client:Patch-YB', name].installed = live
    for sub in ('', 'zhCN'):
        cur = open(J(SRV, sub, name), 'rb').read()
        new = open(J(CODEX, u'02_覆盖到服务端根目录', 'Data', 'dbc', sub, name), 'rb').read()
        old = open(J(CODEX, u'backup_原文件', 'server', 'Data', 'dbc', sub, name), 'rb').read()
        assert cur in (new, old), ('server', sub, name, 'neither before nor after ALPHAWORGEN1A V2')
        tables['server:' + sub, name] = Dbc(new, name)
        tables['server:' + sub, name].installed = cur
arch_, ex_live = winner('CreatureDisplayInfoExtra.dbc', ('Patch-X.mpq',))
tables['client:Patch-X', 'CreatureDisplayInfoExtra.dbc'] = Dbc(ex_live, 'CreatureDisplayInfoExtra.dbc')
for sub in ('', 'zhCN'):
    tables['server:' + sub, 'CreatureDisplayInfoExtra.dbc'] = Dbc(open(J(SRV, sub, 'CreatureDisplayInfoExtra.dbc'), 'rb').read(), 'CreatureDisplayInfoExtra.dbc')
GODI_ARCH, godi_live = winner('GameObjectDisplayInfo.dbc', ('Patch-ZC.mpq', 'Patch-YB.mpq', 'Patch-XA.mpq', 'Patch-X.mpq'))
ITEM_ARCH, item_live = winner('Item.dbc', ('Patch-ZC.mpq', 'Patch-YB.mpq', 'Patch-XA.mpq', 'Patch-X.mpq'))
tables['client:' + GODI_ARCH[:-4], 'GameObjectDisplayInfo.dbc'] = Dbc(godi_live, 'GameObjectDisplayInfo.dbc')
tables['client:' + ITEM_ARCH[:-4], 'Item.dbc'] = Dbc(item_live, 'Item.dbc')
for name in ('GameObjectDisplayInfo.dbc', 'Item.dbc'):
    for sub in ('', 'zhCN'):
        p = J(SRV, sub, name)
        if os.path.exists(p):
            tables['server:' + sub, name] = Dbc(open(p, 'rb').read(), name)
for t in tables.values():
    if not hasattr(t, 'installed'):
        t.installed = t.raw
print('GameObjectDisplayInfo from', GODI_ARCH, '| Item from', ITEM_ARCH, '| server files', sorted(k for k in tables if k[0].startswith('server')))
C = lambda name: next(t for (side, n), t in tables.items() if side.startswith('client') and n == name)
cdi, cmd, cdx = C('CreatureDisplayInfo.dbc'), C('CreatureModelData.dbc'), C('CreatureDisplayInfoExtra.dbc')

# ---------------------------------------------------------------- retail inputs
looks = pickle.load(open(J(W, 'looks.pkl'), 'rb'))
rex = {r['ID']: r for r in csv.DictReader(open(J(A, 'CreatureDisplayInfoExtra.csv'), encoding='utf-8-sig'))}
rcdi = {r['ID']: r for r in csv.DictReader(open(J(A, 'CreatureDisplayInfo.csv'), encoding='utf-8-sig'))}
tfd = collections.defaultdict(list)
want_res = {rex[e][k] for e in rex for k in ('BakeMaterialResourcesID', 'HDBakeMaterialResourcesID') if e in {l['extra'] for l in looks}}
for r in csv.DictReader(open(J(A, 'TextureFileData.csv'), encoding='utf-8-sig')):
    if r['MaterialResourcesID'] in want_res:
        tfd[r['MaterialResourcesID']].append(int(r['FileDataID']))


def retail_img(fid):
    p = J(RAW, '%d.blp' % fid)
    assert os.path.exists(p), fid
    return Image.open(p).convert('RGBA')


def client_bake(display):
    r = cdi.ix[display]
    ex = cdx.ix[r[3]]
    name = cdx.text(ex[20])
    path = name if B in name else 'Textures' + B + 'BakedNpcTextures' + B + name
    if not path.lower().endswith('.blp'):
        path += '.blp'
    c = carriers(path)
    assert c, path
    return Image.open(io.BytesIO(c[-1][1])).convert('RGBA').resize((512, 512), Image.LANCZOS), r, ex


FACE = (0, 320, 256, 512)              # the face squares of the classic body layout, in a 512 sheet
# retail display -> (client display whose head we keep, take the retail face too?)
HUMAN = {'29463': (400224, False), '29476': (400224, False), '29466': (400224, False), '29467': (400204, False), '29619': (400224, False), '38602': (400204, False),
         '30214': (400204, False), '30216': (400204, False), '29290': (400186, False), '30217': (400186, True), '30218': (400186, True),
         '36770': (400028, False), '36771': (400021, False), '36772': (400028, False)}
NEW = 712001
made = {}
bake_dir = J(OUT, 'zc', 'Textures', 'BakedNpcTextures')
os.makedirs(bake_dir)
sheet = []
for retail in sorted(HUMAN, key=int):
    donor, own_face = HUMAN[retail]
    x = rex[rcdi[retail]['ExtendedDisplayInfoID']]
    sd = tfd.get(x['BakeMaterialResourcesID'], [])
    hd = tfd.get(x['HDBakeMaterialResourcesID'], [])
    face, drow, dex = client_bake(donor)
    if sd:
        src = retail_img(sd[0])
        if src.width == 2 * src.height:                         # the worgen sheet is wide: its left half is the body layout
            src = src.crop((0, 0, src.height, src.height))
            own_face_ = False
        else:
            own_face_ = own_face
        body = src.resize((512, 512), Image.LANCZOS)
        kind = 'retail SD %d' % sd[0]
    else:
        src = retail_img(hd[0])
        body = src.crop((0, 0, src.width // 2, src.height)).resize((512, 512), Image.LANCZOS)
        own_face_ = False
        kind = 'retail HD body %d' % hd[0]
    if retail == '29290':               # only an HD sheet exists: take the pale dark haired head of the retail citizen 30218
        other = tfd[rex[rcdi['30218']['ExtendedDisplayInfoID']]['BakeMaterialResourcesID']][0]
        body.paste(retail_img(other).resize((512, 512), Image.LANCZOS).crop(FACE), FACE[:2])
        kind += ', head of retail citizen'
    elif not own_face_:
        body.paste(face.crop(FACE), FACE[:2])
    name = 'RebornGil_%s' % retail
    open(J(bake_dir, name + '.blp'), 'wb').write(blp(body.convert('RGBA'), opaque=True))
    sheet.append((retail, body))
    ex = list(dex)
    ex[0] = NEW
    for k in range(8, 19):                                      # clothes are painted on the sheet: no worn items
        ex[k] = 0
    for (side, n), t in tables.items():
        if n == 'CreatureDisplayInfoExtra.dbc':
            e2 = list(ex)
            e2[20] = t.add_str(name + '.blp')
            t.add(e2)
    d = list(drow)
    d[0], d[3] = NEW, NEW
    scale = float(rcdi[retail].get('CreatureModelScale') or 1) or 1.0
    d[4] = fb(bf(drow[4]) * scale) if 0.2 < scale < 5 else drow[4]
    for (side, n), t in tables.items():
        if n == 'CreatureDisplayInfo.dbc':
            d2 = list(d)
            d2[6] = d2[7] = d2[8] = 0
            t.add(d2)
    worgen = x['DisplayRaceID'] == '22'
    made[retail] = dict(id=NEW, gender=int(x['DisplaySexID']), radius=0.9 if worgen else 0.306, reach=1.5, note=kind + (', own face' if own_face_ else ', head of client look %d' % donor))
    print('%s -> %d %s' % (retail, NEW, made[retail]['note']))
    NEW += 1
s = Image.new('RGB', (258 * 7, 258 * ((len(sheet) + 6) // 7)), (50, 50, 50))
for i, (lab, im) in enumerate(sheet):
    s.paste(im.resize((256, 256)).convert('RGB'), ((i % 7) * 258, (i // 7) * 258))
    ImageDraw.Draw(s).text(((i % 7) * 258 + 2, (i // 7) * 258 + 2), lab, fill=(255, 255, 0))
s.save(J(W, 'composed.png'))

# ---------------------------------------------------------------- mastiffs: retail coats on the client's own model
mast = J(OUT, 'zc', 'Creature', 'mastiff')
os.makedirs(mast)
base_row = cdi.ix[400131]
for n, retail in enumerate(('30210', '30211', '30212', '30213'), 1):
    fid = int(rcdi[retail]['TextureVariationFileDataID_0'])
    shutil.copyfile(J(RAW, '%d.blp' % fid), J(mast, 'RetailMastiff%d.blp' % n))
    for (side, name_), t in tables.items():
        if name_ == 'CreatureDisplayInfo.dbc':
            d = list(base_row if base_row[0] in t.ix else cdi.ix[400131])
            d[0] = NEW
            d[6] = t.add_str('RetailMastiff%d' % n)
            d[7] = d[8] = 0
            d[1] = cdi.ix[400131][1]
            t.add(d)
    made[retail] = dict(id=NEW, gender=0, radius=0.6, reach=1.0, note='client mastiff model, retail coat %d' % fid)
    NEW += 1
for (side, name_), t in tables.items():
    if name_ == 'CreatureModelData.dbc' and cdi.ix[400131][1] not in t.ix:
        t.add(list(cmd.ix[cdi.ix[400131][1]][:1]) + list(cmd.ix[cdi.ix[400131][1]][1:2]) + [t.add_str(cmd.text(cmd.ix[cdi.ix[400131][1]][2]))] + list(cmd.ix[cdi.ix[400131][1]][3:]))
        print('mastiff model row copied to', side)

# ---------------------------------------------------------------- the retail crow and the market door model
CROW_M, CROW_T, DOOR_M = 1733731, 1733743, 310681
ALIASES = ['%d;retail\\GilCrow\\GilCrow.m2' % CROW_M, '%d;retail\\GilCrow\\GilCrowSkin.blp' % CROW_T, '%d;retail\\GilDoor\\Worgen_Door_01.m2' % DOOR_M]
live_alias = open(J(CLIENT, 'Data', 'Retail', 'aliases_maps.csv'), 'rb').read()
assert not any(str(f).encode() + b';' in live_alias for f in (CROW_M, CROW_T, DOOR_M))
chick = next(r for r in cmd.recs if cmd.text(r[2]).lower().endswith('chicken.mdx'))
for (side, name_), t in tables.items():
    if name_ == 'CreatureModelData.dbc':
        m = list(chick)
        m[0] = 712001
        m[2] = t.add_str('retail' + B + 'GilCrow' + B + 'GilCrow.mdx')
        t.add(m)
crow_donor = cdi.ix[304]
for (side, name_), t in tables.items():
    if name_ == 'CreatureDisplayInfo.dbc':
        d = list(crow_donor)
        d[0], d[1], d[3] = NEW, 712001, 0
        d[4], d[6] = fb(1.0), t.add_str('GilCrowSkin')
        d[7] = d[8] = 0
        t.add(d)
made['36743'] = dict(id=NEW, gender=0, radius=0.2, reach=0.5, note='retail crow model %d' % CROW_M)
NEW += 1
# door object look
rg = next(r for r in csv.DictReader(open(J(A, 'GameObjectDisplayInfo.csv'), encoding='utf-8-sig')) if r['ID'] == '9023')
DOOR_DISPLAY = 712001
for (side, name_), t in tables.items():
    if name_ == 'GameObjectDisplayInfo.dbc':
        r = [0] * t.nf
        assert t.nf == 19
        r[0] = DOOR_DISPLAY
        r[1] = t.add_str('retail' + B + 'GilDoor' + B + 'Worgen_Door_01.mdx')
        for k in range(6):
            r[12 + k] = fb(float(rg['GeoBox_%d' % k]))
        t.add(r)
godi = C('GameObjectDisplayInfo.dbc')
mail = sorted(r[0] for r in godi.recs if 'mailbox' in godi.text(r[1]).lower() and 'human' in godi.text(r[1]).lower())
mail = mail or sorted(r[0] for r in godi.recs if 'mailbox' in godi.text(r[1]).lower())
print('mailbox look', mail[0], godi.text(godi.ix[mail[0]][1]))
# quest item and rewards
ITEMS = {9246896: (11422, 12, 0), 9255004: (2570, 4, 1), 9252040: (4496, 1, 0)}
item = C('Item.dbc')
for new_id, (donor, cls, sub) in ITEMS.items():
    assert donor in item.ix, donor
    for (side, name_), t in tables.items():
        if name_ == 'Item.dbc':
            r = list(t.ix[donor])
            r[0], r[1], r[2] = new_id, cls, sub
            if new_id == 9255004:
                r[6], r[7] = 16, 0
            if new_id == 9246896:
                r[6], r[7] = 0, 0
            t.add(r)
item_disp = {i: item.ix[i][5] for i in ITEMS}

# ---------------------------------------------------------------- write
for (side, name_), t in tables.items():
    data = t.blob()
    kind, where = side.split(':', 1)
    d = J(OUT, 'client_' + where, 'DBFilesClient') if kind == 'client' else J(OUT, 'server', 'Data', 'dbc', where)
    os.makedirs(d, exist_ok=True)
    open(J(d, name_), 'wb').write(data)
    u = J(OUT, 'undo_client_' + where, 'DBFilesClient') if kind == 'client' else J(OUT, 'undo_server', 'Data', 'dbc', where)
    os.makedirs(u, exist_ok=True)
    open(J(u, name_), 'wb').write(t.installed)
    print('%-18s %-30s rows %6d -> %6d | now %s -> %s' % (side, name_, struct.unpack_from('<I', t.installed, 4)[0], len(t.recs), sha(t.installed)[:12], sha(data)[:12]))
al = live_alias + (b'' if live_alias.endswith(b'\n') else b'\r\n') + ''.join(a + '\r\n' for a in ALIASES).encode()
os.makedirs(J(OUT, 'clientroot', 'Data', 'Retail'))
open(J(OUT, 'clientroot', 'Data', 'Retail', 'aliases_maps.csv'), 'wb').write(al)
os.makedirs(J(OUT, 'undo_clientroot', 'Data', 'Retail'))
open(J(OUT, 'undo_clientroot', 'Data', 'Retail', 'aliases_maps.csv'), 'wb').write(live_alias)
pickle.dump(dict(made=made, door=DOOR_DISPLAY, mail=mail[0], items=ITEMS, item_disp=item_disp, files=(CROW_M, CROW_T, DOOR_M), godi_arch=GODI_ARCH, item_arch=ITEM_ARCH,
                 codex_installed={n: tables['client:Patch-YB', n].installed == tables['client:Patch-YB', n].raw for n in ('CreatureDisplayInfo.dbc', 'CreatureModelData.dbc')}),
            open(J(W, 'looks_built.pkl'), 'wb'))
print('looks', len(made), 'new display ids', 712001, '-', NEW - 1)
