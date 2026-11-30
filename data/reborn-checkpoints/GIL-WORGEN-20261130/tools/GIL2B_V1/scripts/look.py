# -*- coding: utf-8 -*-
"""GIL2B looks: 14 composed humanoid looks (retail clothes, client faces) and the retail King Genn model.
Builds on the live installed tables. Writes D:\\_zsdc\\gil\\b2\\out and looks_built.pkl."""
import io, os, sys, csv, glob, struct, hashlib, pickle, shutil, subprocess, collections
from PIL import Image, ImageDraw

exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])
sys.path.insert(0, r'D:\_zsdc\home64f\w\source\docs\housing\tools\ui')
sys.path.insert(1, r'D:\_zsdc\er_srv')
from make_worldmap import blp
J = os.path.join
W = r'D:\_zsdc\gil\b2'
OUT = J(W, 'out')
RAW = J(W, 'bake')
A = r'D:\_zsdc\wago_ach\data'
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
SRV = J(WS, r'beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend\Data\dbc')
CLIENT = u'C:\\000ref\\WarcraftXL试装_client'
M = r'D:\_zsdc\gil\m'
PROBE = r'D:\_zsdc\home64f\w\build-x64\Release\RetailAssetProbe.exe'
sha = lambda b: hashlib.sha256(b).hexdigest()
fb = lambda v: struct.unpack('<I', struct.pack('<f', v))[0]
bf = lambda v: struct.unpack('<f', struct.pack('<I', v))[0]
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
os.makedirs(RAW, exist_ok=True)
FIRST_NEW = 712020
GENN_RETAIL, GENN_MODEL, GENN_TEX = '29613', 1246857, 1246792
# retail display -> (client display whose head we keep, take the retail face too?)
HUMAN = collections.OrderedDict([
    ('29935', (400224, False)), ('29959', (400204, False)), ('29960', (400224, False)), ('29675', (400204, False)), ('30215', (400204, False)),
    ('29956', (400186, True)), ('29957', (400186, True)), ('29958', (400186, True)), ('29961', (400186, True)), ('29826', (400186, True)),
    ('36777', (400028, False)), ('36778', (400021, False)), ('36779', (400028, False)), ('36781', (400021, False))])


def rows(n):
    return {r['ID']: r for r in csv.DictReader(open(J(A, n + '.csv'), encoding='utf-8-sig'))}


rex, rcdi = rows('CreatureDisplayInfoExtra'), rows('CreatureDisplayInfo')
extras = {rcdi[d]['ExtendedDisplayInfoID'] for d in HUMAN}
want = {rex[e][k] for e in extras for k in ('BakeMaterialResourcesID', 'HDBakeMaterialResourcesID')}
tfd = collections.defaultdict(list)
for r in csv.DictReader(open(J(A, 'TextureFileData.csv'), encoding='utf-8-sig')):
    if r['MaterialResourcesID'] in want:
        tfd[r['MaterialResourcesID']].append(int(r['FileDataID']))
need = sorted({f for v in tfd.values() for f in v})
lst = J(W, 'bake.lst')
open(lst, 'w', newline='\n').write(''.join('retail/%d.blp\n' % f for f in need if not os.path.exists(J(RAW, '%d.blp' % f))))
if open(lst).read():
    subprocess.run([PROBE, J(M, 'probe.ini'), '--extract-batch', lst, RAW], capture_output=True, cwd=M, timeout=300)
print('retail sheets', len(need), 'missing', [f for f in need if not os.path.exists(J(RAW, '%d.blp' % f))])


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


# ---------------------------------------------------------------- the live tables (must be the batch 1 V4 output)
V4 = glob.glob(J(WS, u'000Ascendupdate', u'000Ascendupdate20261128', u'claudefix_*GIL2A_V4_*'))[0]
tables = {}
for name, arch_ in (('CreatureDisplayInfo.dbc', 'Patch-YB.mpq'), ('CreatureModelData.dbc', 'Patch-YB.mpq'), ('CreatureDisplayInfoExtra.dbc', 'Patch-X.mpq')):
    live = dict(carriers('DBFilesClient' + B + name))[arch_]
    tables['client:' + arch_[:-4], name] = Dbc(live, name)
    for sub in ('', 'zhCN'):
        cur = open(J(SRV, sub, name), 'rb').read()
        tables['server:' + sub, name] = Dbc(cur, name)
for (side, name), t in tables.items():
    if name != 'CreatureModelData.dbc':
        assert 712001 in t.ix and not any(FIRST_NEW <= k < 712100 for k in t.ix), (side, name)


def C(name):
    return next(t for (side, n), t in tables.items() if side.startswith('client') and n == name)


cdi, cmd, cdx = C('CreatureDisplayInfo.dbc'), C('CreatureModelData.dbc'), C('CreatureDisplayInfoExtra.dbc')


def each(name):
    return [t for (side, n), t in tables.items() if n == name]


def retail_img(fid):
    return Image.open(J(RAW, '%d.blp' % fid)).convert('RGBA')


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


FACE = (0, 320, 256, 512)
NEW = FIRST_NEW
made = {}
bake_dir = J(OUT, 'zc', 'Textures', 'BakedNpcTextures')
os.makedirs(bake_dir)
sheet = []
for retail, (donor, own_face) in HUMAN.items():
    x = rex[rcdi[retail]['ExtendedDisplayInfoID']]
    sd, hd = tfd.get(x['BakeMaterialResourcesID'], []), tfd.get(x['HDBakeMaterialResourcesID'], [])
    face, drow, dex = client_bake(donor)
    if sd:
        src = retail_img(sd[0])
        if src.width == 2 * src.height:                         # the worgen sheet is wide: its left half is the body layout
            src = src.crop((0, 0, src.height, src.height))
            own_face = False
        body = src.resize((512, 512), Image.LANCZOS)
        kind = 'retail SD %d' % sd[0]
    else:
        src = retail_img(hd[0])
        body = src.crop((0, 0, src.width // 2, src.height)).resize((512, 512), Image.LANCZOS)
        own_face = False
        kind = 'retail HD body %d' % hd[0]
    if not own_face:
        body.paste(face.crop(FACE), FACE[:2])
    name = 'RebornGil_%s' % retail
    open(J(bake_dir, name + '.blp'), 'wb').write(blp(body.convert('RGBA'), opaque=True))
    sheet.append((retail, body))
    for t in each('CreatureDisplayInfoExtra.dbc'):
        e2 = list(dex)
        e2[0] = NEW
        for k in range(8, 19):                                  # clothes are painted on the sheet: no worn items
            e2[k] = 0
        e2[20] = t.add_str(name + '.blp')
        t.add(e2)
    scale = float(rcdi[retail].get('CreatureModelScale') or 1) or 1.0
    assert 0.2 < scale < 5
    for t in each('CreatureDisplayInfo.dbc'):
        d = list(drow)
        d[0], d[3] = NEW, NEW
        d[4] = fb(bf(drow[4]) * scale)
        d[6] = d[7] = d[8] = 0
        t.add(d)
    worgen = x['DisplayRaceID'] == '22'
    made[retail] = dict(id=NEW, gender=int(x['DisplaySexID']), radius=0.9 if worgen else 0.306, reach=1.5, note=kind + (', own face' if own_face else ', head of client look %d' % donor))
    print('%s -> %d scale %.2f %s' % (retail, NEW, bf(drow[4]) * scale, made[retail]['note']))
    NEW += 1
s = Image.new('RGB', (258 * 7, 258 * 2), (50, 50, 50))
for i, (lab, im) in enumerate(sheet):
    s.paste(im.resize((256, 256)).convert('RGB'), ((i % 7) * 258, (i // 7) * 258))
    ImageDraw.Draw(s).text(((i % 7) * 258 + 2, (i // 7) * 258 + 2), lab, fill=(255, 255, 0))
s.save(J(W, 'composed.png'))
# ---------------------------------------------------------------- King Genn Greymane: the retail creature model itself
rm = rows('CreatureModelData')[rcdi[GENN_RETAIL]['ModelID']]
assert int(rm['FileDataID']) == GENN_MODEL
ALIASES = ['%d;retail\\GilGenn\\GilGenn.m2' % GENN_MODEL, '%d;retail\\GilGenn\\GilGennSkin.blp' % GENN_TEX]
live_alias = open(J(CLIENT, 'Data', 'Retail', 'aliases_maps.csv'), 'rb').read()
assert not any(str(f).encode() + b';' in live_alias for f in (GENN_MODEL, GENN_TEX))
chick = next(r for r in cmd.recs if cmd.text(r[2]).lower().endswith('chicken.mdx'))
human = cmd.ix[cdi.ix[400224][1]]
GENN_CMD = 712002
for t in each('CreatureModelData.dbc'):
    m = list(chick)
    m[0] = GENN_CMD
    m[2] = t.add_str('retail' + B + 'GilGenn' + B + 'GilGenn.mdx')
    for k in (14, 15, 16):                                  # collision width / height / mount height of a human man
        m[k] = human[k]
    for k in range(6):
        m[17 + k] = fb(float(rm['GeoBox_%d' % k]))
    t.add(m)
total = float(rm['ModelScale'] or 1) * float(rcdi[GENN_RETAIL]['CreatureModelScale'] or 1)
for t in each('CreatureDisplayInfo.dbc'):
    d = list(cdi.ix[304])
    d[0], d[1], d[3] = NEW, GENN_CMD, 0
    d[4], d[6] = fb(total), t.add_str('GilGennSkin')
    d[7] = d[8] = 0
    t.add(d)
made[GENN_RETAIL] = dict(id=NEW, gender=0, radius=0.306, reach=1.5, note='retail model %d, scale %.2f' % (GENN_MODEL, total))
print('Genn -> %d scale %.3f' % (NEW, total))
NEW += 1
# ---------------------------------------------------------------- write
for (side, name_), t in tables.items():
    data = t.blob()
    kind, where = side.split(':', 1)
    d = J(OUT, 'client_' + where, 'DBFilesClient') if kind == 'client' else J(OUT, 'server', 'Data', 'dbc', where)
    os.makedirs(d, exist_ok=True)
    open(J(d, name_), 'wb').write(data)
    u = J(OUT, 'undo_client_' + where, 'DBFilesClient') if kind == 'client' else J(OUT, 'undo_server', 'Data', 'dbc', where)
    os.makedirs(u, exist_ok=True)
    open(J(u, name_), 'wb').write(t.raw)
    print('%-18s %-30s rows %6d -> %6d | now %s -> %s' % (side, name_, t.before, len(t.recs), sha(t.raw)[:12], sha(data)[:12]))
al = live_alias + (b'' if live_alias.endswith(b'\n') else b'\r\n') + ''.join(a + '\r\n' for a in ALIASES).encode()
for p, data in ((J(OUT, 'clientroot'), al), (J(OUT, 'undo_clientroot'), live_alias)):
    os.makedirs(J(p, 'Data', 'Retail'))
    open(J(p, 'Data', 'Retail', 'aliases_maps.csv'), 'wb').write(data)
pickle.dump(dict(made=made, genn=(GENN_MODEL, GENN_TEX)), open(J(W, 'looks_built.pkl'), 'wb'))
print('looks', len(made), 'display ids', FIRST_NEW, '-', NEW - 1)
