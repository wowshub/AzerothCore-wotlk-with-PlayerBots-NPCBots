# -*- coding: utf-8 -*-
"""GIL5B: the two captains and Lucius as Forsaken - retail body sheets, client undead heads and body shapes."""
import io, os, sys, csv, struct, hashlib, pickle, shutil, collections
from PIL import Image, ImageDraw, ImageFont

exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])
sys.path.insert(0, r'D:\_zsdc\home64f\w\source\docs\housing\tools\ui')
sys.path.insert(1, r'D:\_zsdc\er_srv')
from make_worldmap import blp
J = os.path.join
W = r'D:\_zsdc\gil\b5b'
OUT, RAW = J(W, 'out'), r'D:\_zsdc\gil\b5\bake'
SRV = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend\Data\dbc'
A = r'D:\_zsdc\wago_ach\data'
sha = lambda b: hashlib.sha256(b).hexdigest()
#        retail display: (new id, client creature, new for entry, body shape donor, head donor, who)
LOOKS = collections.OrderedDict([
    ('30102', (712042, 36397, 14959, 356, u'安森船长')), ('30103', (712043, 36399, 14959, 356, u'莫里斯船长')), ('30056', (712044, 36461, 1167, 1167, u'卢修斯'))])
BODY_DISPLAY = 21956                        # scale and sounds of the client's Forsaken sailor
shutil.rmtree(OUT, ignore_errors=True)
rows = lambda n: {r['ID']: r for r in csv.DictReader(open(J(A, n + '.csv'), encoding='utf-8-sig'))}
rcdi, rex = rows('CreatureDisplayInfo'), rows('CreatureDisplayInfoExtra')
extra = {d: rex[rcdi[d]['ExtendedDisplayInfoID']] for d in LOOKS}
assert all(x.get('DisplaySexID', '0') in ('0', '') and x['DisplayRaceID'] == '5' for x in extra.values()), extra
want = {x['BakeMaterialResourcesID'] for x in extra.values()}
tfd = collections.defaultdict(list)
for r in csv.DictReader(open(J(A, 'TextureFileData.csv'), encoding='utf-8-sig')):
    if r['MaterialResourcesID'] in want:
        tfd[r['MaterialResourcesID']].append(int(r['FileDataID']))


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


tables = {}
for name, which in (('CreatureDisplayInfo.dbc', 'Patch-YB.mpq'), ('CreatureDisplayInfoExtra.dbc', 'Patch-X.mpq')):
    live = dict(carriers('DBFilesClient' + B + name))[which]
    tables['client:' + which[:-4], name] = Dbc(live, name)
    for sub in ('', 'zhCN'):
        tables['server:' + sub, name] = Dbc(open(J(SRV, sub, name), 'rb').read(), name)
for (side, name), t in tables.items():
    assert 712041 in t.ix and not any(712042 <= k < 712100 for k in t.ix), (side, name)       # nothing added since GIL4A
cdi, cdx = tables['client:Patch-YB', 'CreatureDisplayInfo.dbc'], tables['client:Patch-X', 'CreatureDisplayInfoExtra.dbc']
bake_dir = J(OUT, 'zc', 'Textures', 'BakedNpcTextures')
os.makedirs(bake_dir)


def baked(extra_id):
    row = cdx.ix[extra_id]
    name = cdx.text(row[20])
    path = name if B in name else 'Textures' + B + 'BakedNpcTextures' + B + name
    if not path.lower().endswith('.blp'):
        path += '.blp'
    return Image.open(io.BytesIO(carriers(path)[-1][1])).convert('RGBA').resize((512, 512), Image.LANCZOS)


FACE = (0, 320, 256, 512)
made, sheet = {}, []
for retail, (new, entry, shape, head, who) in LOOKS.items():
    x = extra[retail]
    sd = tfd[x['BakeMaterialResourcesID']]
    body = Image.open(J(RAW, '%d.blp' % sd[0])).convert('RGBA').resize((512, 512), Image.LANCZOS)
    body.paste(baked(head).crop(FACE), FACE[:2])
    for donor in (shape, head):
        assert cdx.ix[donor][1] == 5 and cdx.ix[donor][2] == 0, (donor, 'not an undead man')
    tex = 'RebornGil_%s' % retail
    assert not carriers('Textures' + B + 'BakedNpcTextures' + B + tex + '.blp'), tex
    open(J(bake_dir, tex + '.blp'), 'wb').write(blp(body.convert('RGBA'), opaque=True))
    sheet.append((u'%s %s 身形%d 脸%d' % (retail, who, shape, head), body))
    assert float(rcdi[retail].get('CreatureModelScale') or 1) == 1.0
    row = list(cdx.ix[shape])
    row[0] = new
    if shape == head == 1167:
        row[8] = 0                          # no helmet: the retail officer is bare headed
    else:
        row[3:8] = cdx.ix[head][3:8]        # face and hair choices go with the face texture
    for (side, n), t in tables.items():
        if n == 'CreatureDisplayInfoExtra.dbc':
            e2 = list(row)
            e2[20] = t.add_str(tex + '.blp')
            t.add(e2)
        else:
            d = list(cdi.ix[BODY_DISPLAY])
            d[0], d[3] = new, new
            d[6] = d[7] = d[8] = 0
            t.add(d)
    made[retail] = dict(id=new, entry=entry, gender=0, note='retail SD %d, shape %d, head %d' % (sd[0], shape, head), extra=row[1:20])
    print(retail, '->', new, made[retail]['note'])
for (side, n), t in tables.items():
    data = t.blob()
    kind, where = side.split(':', 1)
    d = J(OUT, 'client_' + where, 'DBFilesClient') if kind == 'client' else J(OUT, 'server', 'Data', 'dbc', where)
    os.makedirs(d, exist_ok=True)
    open(J(d, n), 'wb').write(data)
    u = J(OUT, 'undo_client_' + where, 'DBFilesClient') if kind == 'client' else J(OUT, 'undo_server', 'Data', 'dbc', where)
    os.makedirs(u, exist_ok=True)
    open(J(u, n), 'wb').write(t.raw)
    print('%-18s %-30s rows %6d -> %6d | %s -> %s' % (side, n, t.before, len(t.recs), sha(t.raw)[:12], sha(data)[:12]))
font = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 16)
s = Image.new('RGB', (516 * 4, 540), (50, 50, 50))
for i, (lab, im) in enumerate(sheet + [(u'对照：客户端水手 21956', baked(14959))]):
    s.paste(im.convert('RGB'), (i * 516, 26))
    ImageDraw.Draw(s).text((i * 516 + 4, 3), lab, font=font, fill=(255, 255, 0))
s.save(J(W, 'composed.png'))
pickle.dump(dict(made=made), open(J(W, 'looks_built.pkl'), 'wb'))
print('looks', len(made))
