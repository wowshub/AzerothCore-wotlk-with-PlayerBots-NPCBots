# -*- coding: utf-8 -*-
"""One new look, Lord Darius Crowley (retail 29593): retail body sheet, head of a red haired client man. Built on the live tables."""
import io, os, sys, csv, struct, hashlib, pickle, shutil, collections
from PIL import Image

exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])
sys.path.insert(0, r'D:\_zsdc\home64f\w\source\docs\housing\tools\ui')
sys.path.insert(1, r'D:\_zsdc\er_srv')
from make_worldmap import blp
J = os.path.join
W = r'D:\_zsdc\gil\b3'
OUT = J(W, 'out')
SRV = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend\Data\dbc'
sha = lambda b: hashlib.sha256(b).hexdigest()
fb = lambda v: struct.unpack('<I', struct.pack('<f', v))[0]
bf = lambda v: struct.unpack('<f', struct.pack('<I', v))[0]
RETAIL, DONOR, NEW, SHEET = '29593', 400224, 712035, 308006
shutil.rmtree(OUT, ignore_errors=True)
CHANGED = set()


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
        for i in range(n):                              # every old row is untouched unless this build meant to change it
            old = self.raw[20 + i * self.rs:20 + (i + 1) * self.rs]
            assert out[20 + i * self.rs:20 + (i + 1) * self.rs] == old or struct.unpack_from('<I', old)[0] in CHANGED, struct.unpack_from('<I', old)[0]
        assert out[20 + len(self.recs) * self.rs:].startswith(self.raw[20 + n * self.rs:])
        return out


tables = {}
for name, which in (('CreatureDisplayInfo.dbc', 'Patch-YB.mpq'), ('CreatureDisplayInfoExtra.dbc', 'Patch-X.mpq')):
    live = dict(carriers('DBFilesClient' + B + name))[which]
    tables['client:' + which[:-4], name] = Dbc(live, name)
    for sub in ('', 'zhCN'):
        tables['server:' + sub, name] = Dbc(open(J(SRV, sub, name), 'rb').read(), name)
for (side, name), t in tables.items():
    last = 712033 if name.endswith('Extra.dbc') else 712034          # King Genn (712034) is a creature model: no extra row
    assert last in t.ix and not any(NEW <= k < 712100 for k in t.ix), (side, name)
cdi, cdx = tables['client:Patch-YB', 'CreatureDisplayInfo.dbc'], tables['client:Patch-X', 'CreatureDisplayInfoExtra.dbc']
rows = lambda n: {r['ID']: r for r in csv.DictReader(open(J(r'D:\_zsdc\wago_ach\data', n + '.csv'), encoding='utf-8-sig'))}
rcdi, rex = rows('CreatureDisplayInfo'), rows('CreatureDisplayInfoExtra')
scale = float(rcdi[RETAIL].get('CreatureModelScale') or 1) or 1.0
drow = cdi.ix[DONOR]
dex = cdx.ix[drow[3]]
name = cdx.text(dex[20])
path = name if B in name else 'Textures' + B + 'BakedNpcTextures' + B + name
if not path.lower().endswith('.blp'):
    path += '.blp'
face = Image.open(io.BytesIO(carriers(path)[-1][1])).convert('RGBA').resize((512, 512), Image.LANCZOS)
src = Image.open(J(W, 'bake', '%d.blp' % SHEET)).convert('RGBA')
body = src.resize((512, 512), Image.LANCZOS)
FACE = (0, 320, 256, 512)
body.paste(face.crop(FACE), FACE[:2])
tex = 'RebornGil_%s' % RETAIL
bake_dir = J(OUT, 'zc', 'Textures', 'BakedNpcTextures')
os.makedirs(bake_dir)
open(J(bake_dir, tex + '.blp'), 'wb').write(blp(body.convert('RGBA'), opaque=True))
body.save(J(W, 'composed.png'))
for (side, n), t in tables.items():
    if n == 'CreatureDisplayInfoExtra.dbc':
        e2 = list(dex)
        e2[0] = NEW
        for k in range(8, 19):
            e2[k] = 0
        e2[20] = t.add_str(tex + '.blp')
        t.add(e2)
    else:
        d = list(drow)
        d[0], d[3] = NEW, NEW
        d[4] = fb(bf(drow[4]) * scale)
        d[6] = d[7] = d[8] = 0
        t.add(d)
# ---------------------------------------------------------------- worgen: move our seven looks onto the client's creature model
#            our display: (retail body sheet, hair texture of a client display of the same fur colour)
WORGEN = {712011: (461547, 522), 712012: (461548, 574), 712013: (461549, 522), 712030: (461547, 522), 712031: (461548, 574), 712032: (461549, 522), 712033: (461551, 657)}
CHANGED.update(WORGEN)
FOLDER = 'Creature' + B + 'worgen' + B + 'male' + B
cmd_live = Dbc(dict(carriers('DBFilesClient' + B + 'CreatureModelData.dbc'))['Patch-YB.mpq'], 'CreatureModelData.dbc')
TEMPLATE = list(cdi.ix[202])
MODEL = TEMPLATE[1]
assert cmd_live.text(cmd_live.ix[MODEL][2]).lower().endswith('worgenmale2.mdx')
for sub in ('', 'zhCN'):
    sm = Dbc(open(J(SRV, sub, 'CreatureModelData.dbc'), 'rb').read(), 'CreatureModelData.dbc')
    assert MODEL in sm.ix, ('server model row missing', sub, MODEL)
old_total = {d: bf(cdi.ix[d][4]) * bf(cmd_live.ix[cdi.ix[d][1]][4]) for d in WORGEN}
for sheet_id in sorted({v[0] for v in WORGEN.values()}):
    src_ = next(p for p in (J(r'D:\_zsdc\gil\b2\bake', '%d.blp' % sheet_id), J(r'D:\_zsdc\gil\b1\bake', '%d.blp' % sheet_id)) if os.path.exists(p))
    im = Image.open(src_).convert('RGBA')
    assert im.size == (512, 256), im.size
    os.makedirs(J(OUT, 'zc', *FOLDER.strip(B).split(B)), exist_ok=True)
    open(J(OUT, 'zc', *FOLDER.strip(B).split(B), 'RebornGilWorgen_%d.blp' % sheet_id), 'wb').write(blp(im, opaque=True))
for (side, n), t in tables.items():
    if n != 'CreatureDisplayInfo.dbc':
        continue
    for d, (sheet_id, hair) in sorted(WORGEN.items()):
        names_ = ('RebornGilWorgen_%d' % sheet_id, 'hair_display_id_%d' % hair, 'eyes_display_id_522')
        for extra_file in names_[1:]:
            assert carriers(FOLDER + extra_file + '.blp'), extra_file
        r = t.ix[d]
        new = list(TEMPLATE)
        new[0], new[3] = d, 0
        new[2], new[12] = r[2] or new[2], r[12] or new[12]          # keep the voice the creature already had
        new[4] = fb(old_total[d] / bf(cmd_live.ix[MODEL][4]))
        new[14] = 0x333303          # the template's parts without the chin beard
        for k in range(3):
            new[6 + k] = t.add_str(names_[k])
        r[:] = new
    print(side, 'worgen rows rewritten', len(WORGEN), 'model', MODEL, 'scale', sorted({round(bf(t.ix[d][4]), 3) for d in WORGEN}))
print('template display 202: sound %d, other fields %s' % (TEMPLATE[2], TEMPLATE[9:]))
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
made = {RETAIL: dict(id=NEW, gender=0, radius=0.306, reach=1.5, note='retail SD %d, head of client look %d' % (SHEET, DONOR))}
pickle.dump(dict(made=made, hashes={(side, n): (sha(t.raw), sha(t.blob())) for (side, n), t in tables.items()}), open(J(W, 'looks_built.pkl'), 'wb'))
print(made)
