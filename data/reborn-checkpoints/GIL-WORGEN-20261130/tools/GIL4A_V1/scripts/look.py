# -*- coding: utf-8 -*-
"""Six new looks (retail body sheets, heads of client men) on top of the installed GIL3A tables."""
import io, os, sys, csv, struct, hashlib, pickle, shutil, subprocess, collections
from PIL import Image, ImageDraw

exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])
sys.path.insert(0, r'D:\_zsdc\home64f\w\source\docs\housing\tools\ui')
sys.path.insert(1, r'D:\_zsdc\er_srv')
from make_worldmap import blp
J = os.path.join
W = r'D:\_zsdc\gil\b4'
OUT, RAW = J(W, 'out'), J(W, 'bake')
SRV = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend\Data\dbc'
A = r'D:\_zsdc\wago_ach\data'
M = r'D:\_zsdc\gil\m'
PROBE = r'D:\_zsdc\home64f\w\build-x64\Release\RetailAssetProbe.exe'
sha = lambda b: hashlib.sha256(b).hexdigest()
fb = lambda v: struct.unpack('<I', struct.pack('<f', v))[0]
bf = lambda v: struct.unpack('<f', struct.pack('<I', v))[0]
#        retail display: (new id, client display whose head we keep, who)
HUMAN = collections.OrderedDict([
    ('36784', (712036, 1356, u'阿维利')), ('29906', (712037, 1430, u'克雷南(城内)')), ('29301', (712038, 1430, u'克雷南(暮湾镇)')),
    ('31161', (712039, 1424, u'托比亚斯')), ('29694', (712040, 400224, u'克罗雷(教堂)')), ('30052', (712041, 400224, u'利亚姆(暮湾镇)'))])
BODY_DISPLAY = 400224                       # scale and sounds of an ordinary client man
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(RAW, exist_ok=True)
rows = lambda n: {r['ID']: r for r in csv.DictReader(open(J(A, n + '.csv'), encoding='utf-8-sig'))}
rcdi, rex = rows('CreatureDisplayInfo'), rows('CreatureDisplayInfoExtra')
extra = {d: rex[rcdi[d]['ExtendedDisplayInfoID']] for d in HUMAN}
assert all(x['DisplaySexID'] == '0' and x['DisplayRaceID'] == '1' for x in extra.values())
want = {x[k] for x in extra.values() for k in ('BakeMaterialResourcesID', 'HDBakeMaterialResourcesID')}
tfd = collections.defaultdict(list)
for r in csv.DictReader(open(J(A, 'TextureFileData.csv'), encoding='utf-8-sig')):
    if r['MaterialResourcesID'] in want:
        tfd[r['MaterialResourcesID']].append(int(r['FileDataID']))
need = sorted(f for v in tfd.values() for f in v)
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


tables = {}
for name, which in (('CreatureDisplayInfo.dbc', 'Patch-YB.mpq'), ('CreatureDisplayInfoExtra.dbc', 'Patch-X.mpq')):
    live = dict(carriers('DBFilesClient' + B + name))[which]
    tables['client:' + which[:-4], name] = Dbc(live, name)
    for sub in ('', 'zhCN'):
        tables['server:' + sub, name] = Dbc(open(J(SRV, sub, name), 'rb').read(), name)
for (side, name), t in tables.items():
    assert 712035 in t.ix and not any(712036 <= k < 712100 for k in t.ix), (side, name)       # exactly the GIL3A state
cdi, cdx = tables['client:Patch-YB', 'CreatureDisplayInfo.dbc'], tables['client:Patch-X', 'CreatureDisplayInfoExtra.dbc']
bake_dir = J(OUT, 'zc', 'Textures', 'BakedNpcTextures')
os.makedirs(bake_dir)
made, sheet = {}, []
FACE = (0, 320, 256, 512)
for retail, (new, donor, who) in HUMAN.items():
    x = extra[retail]
    sd, hd = tfd.get(x['BakeMaterialResourcesID'], []), tfd.get(x['HDBakeMaterialResourcesID'], [])
    if sd:
        body = Image.open(J(RAW, '%d.blp' % sd[0])).convert('RGBA').resize((512, 512), Image.LANCZOS)
        kind = 'retail SD %d' % sd[0]
    else:
        src = Image.open(J(RAW, '%d.blp' % hd[0])).convert('RGBA')
        body = src.crop((0, 0, src.width // 2, src.height)).resize((512, 512), Image.LANCZOS)
        kind = 'retail HD body %d' % hd[0]
    dex = cdx.ix[cdi.ix[donor][3]]
    assert dex[1] == 1 and dex[2] == 0, (donor, 'not a human man')
    name = cdx.text(dex[20])
    path = name if B in name else 'Textures' + B + 'BakedNpcTextures' + B + name
    if not path.lower().endswith('.blp'):
        path += '.blp'
    face = Image.open(io.BytesIO(carriers(path)[-1][1])).convert('RGBA').resize((512, 512), Image.LANCZOS)
    body.paste(face.crop(FACE), FACE[:2])
    tex = 'RebornGil_%s' % retail
    assert not carriers('Textures' + B + 'BakedNpcTextures' + B + tex + '.blp'), tex
    open(J(bake_dir, tex + '.blp'), 'wb').write(blp(body.convert('RGBA'), opaque=True))
    sheet.append((u'%s %s 头%d' % (retail, who, donor), body))
    scale = float(rcdi[retail].get('CreatureModelScale') or 1) or 1.0
    assert 0.5 < scale < 2
    extra_row = list(dex)
    for (side, n), t in tables.items():
        if n == 'CreatureDisplayInfoExtra.dbc':
            e2 = list(extra_row)
            e2[0] = new
            for k in range(8, 19):
                e2[k] = 0
            e2[20] = t.add_str(tex + '.blp')
            t.add(e2)
        else:
            d = list(cdi.ix[BODY_DISPLAY])
            d[0], d[3] = new, new
            d[4] = fb(bf(cdi.ix[BODY_DISPLAY][4]) * scale)
            d[6] = d[7] = d[8] = 0
            t.add(d)
    made[retail] = dict(id=new, gender=0, radius=0.306, reach=1.5, note='%s, head of client look %d' % (kind, donor))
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
from PIL import ImageFont
font = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 16)
s = Image.new('RGB', (516 * 3, 540 * 2), (50, 50, 50))
for i, (lab, im) in enumerate(sheet):
    s.paste(im.convert('RGB'), ((i % 3) * 516, (i // 3) * 540 + 26))
    ImageDraw.Draw(s).text(((i % 3) * 516 + 4, (i // 3) * 540 + 3), lab, font=font, fill=(255, 255, 0))
s.save(J(W, 'composed.png'))
pickle.dump(dict(made=made), open(J(W, 'looks_built.pkl'), 'wb'))
print('looks', len(made))
