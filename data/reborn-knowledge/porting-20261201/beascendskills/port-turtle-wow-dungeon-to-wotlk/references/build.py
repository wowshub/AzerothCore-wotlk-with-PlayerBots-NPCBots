# -*- coding: utf-8 -*-
"""TWCG1A: Turtle WoW Crescent Grove as map 802. Tables, retagged terrain and server ground data.
Writes only under D:/_zsdc/tw and D:/_vm/tw."""
import ctypes, glob, io, os, sys, struct, shutil, pickle, hashlib, subprocess, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
exec(open(r'D:\_zsdc\tw\closure.py', encoding='utf-8').read().split("def chunks(d):")[0].replace(
    "sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)\n", ''))
J = os.path.join
W = r'D:\_zsdc\tw'
OUT = J(W, 'out')
V = r'D:\_vm\tw'
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
SRV = J(WS, r'beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend')
DBC = J(SRV, 'Data', 'dbc')
CL = J(WS, r'beascendclient\newrebornWOWli20261130beAscend\Data')
MID, DIR, ZONE, SUB, BIT, BIT2 = 802, 'Grove', 16110, 16111, 3003, 3004
LS_ID, WMA_ID, MD_ID, AT_IN, AT_OUT = 641, 1265, 9344, 9402, 9403
GATE = (1707.0, -1258.9, 163.8)
LAND = (1718.8, -1268.3, 159.9)
log = lambda *a: print(*a, flush=True)
fb = lambda v: struct.unpack('<I', struct.pack('<f', v))[0]
S = pickle.load(open(J(W, 'closure823.pkl'), 'rb'))
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
x = [t for t in arch if t[0].lower() == 'patch-x.mpq'][0]


def chunk_at(b):
    i = 0
    while i + 8 <= len(b):
        n = struct.unpack_from('<I', b, i + 4)[0]
        yield bytes(b[i:i + 4]), i
        i += 8 + n


# ---- terrain: area ids that are free on both sides
terr = J(OUT, 'terrain', 'World', 'Maps', DIR)
os.makedirs(terr)
seen = collections.Counter()
for key, v in S['res'].items():
    if v['kind'] != 'map':
        continue
    a, d = src(v['name'])
    assert d, v['name']
    b = bytearray(d)
    if v['name'].lower().endswith('.adt'):
        n = 0
        for t, i in chunk_at(b):
            if t == b'KNCM':
                old = struct.unpack_from('<I', b, i + 8 + 0x34)[0]
                new = {0: ZONE, 16104: ZONE, 16105: SUB}[old]
                struct.pack_into('<I', b, i + 8 + 0x34, new)
                seen[old, new] += 1
                n += 1
        assert n == 256
    open(J(terr, v['name'].split(B)[-1]), 'wb').write(bytes(b))
log('terrain files', len(os.listdir(terr)), 'area chunks', dict(seen))


class Dbc:
    def __init__(self, d):
        _, n, nf, rs, ss = struct.unpack_from('<4sIIII', d)
        assert rs == nf * 4
        self.raw, self.nf, self.rs = d, nf, rs
        self.recs = [list(struct.unpack_from('<%dI' % nf, d, 20 + i * rs)) for i in range(n)]
        self.strs = bytearray(d[20 + n * rs:])
        self.before = n

    def get(self, k):
        return next((r for r in self.recs if r[0] == k), None)

    def text(self, o):
        return self.strs[o:self.strs.index(0, o)].decode('utf-8', 'replace')

    def add(self, s):
        o = len(self.strs)
        self.strs += s.encode('utf-8') + b'\0'
        return o

    def append(self, r):
        assert len(r) == self.nf and not self.get(r[0]), r[0]
        self.recs.append(r)

    def blob(self):
        head = struct.pack('<4sIIII', b'WDBC', len(self.recs), self.nf, self.rs, len(self.strs))
        out = head + b''.join(struct.pack('<%dI' % self.nf, *r) for r in self.recs) + bytes(self.strs)
        n = self.before
        assert out[20:20 + n * self.rs] == self.raw[20:20 + n * self.rs] and out[20 + len(self.recs) * self.rs:].startswith(self.raw[20 + n * self.rs:])
        return out


def dcrow(name, k):
    t = Dbc(src(B.join(['DBFilesClient', name]))[1])
    return list(t.get(k))


NAMES = ('Map.dbc', 'AreaTable.dbc', 'WorldMapArea.dbc', 'LoadingScreens.dbc', 'MapDifficulty.dbc')
CLIENT_ONLY = ('Light.dbc', 'AreaTrigger.dbc')
for side, names in (('client', NAMES + CLIENT_ONLY), ('server', NAMES)):
    T = {}
    for n in names:
        if side == 'client':
            d = read(x[1], x[2], B.join(['DBFilesClient', n]))
            assert d, n
            for a, h, p in arch:           # no later root patch may carry the table
                low = a.lower()
                if low.startswith('patch-') and low > 'patch-x.mpq' and h is not None:
                    assert not L.SFileHasFile(h, B.join(['DBFilesClient', n]).encode()), (a, n)
        else:
            d = open(J(DBC, n), 'rb').read()
        T[n] = Dbc(d)
    mp, at, wma, ls, md = (T[n] for n in NAMES)
    assert not mp.get(MID) and not at.get(ZONE) and not at.get(SUB) and not wma.get(WMA_ID) and not ls.get(LS_ID) and not md.get(MD_ID), side
    assert not any(r[1] == MID for r in md.recs) and not ({BIT, BIT2} & {r[3] for r in at.recs}), side
    r = list(mp.get(43))
    log(side, 'template map 43: type', r[2], 'corpse', r[59], 'expansion', r[63], 'players', r[65])
    assert r[2] == 1
    old = mp.text(r[5])
    r[0], r[1] = MID, mp.add(DIR)
    nm = mp.add(u'新月林地(乌龟服)')
    for i in range(5, 21):
        if r[i] and mp.text(r[i]) == old:
            r[i] = nm
    r[5] = nm
    for i in list(range(23, 39)) + list(range(40, 56)):
        r[i] = 0
    r[22], r[57], r[59], r[60], r[61], r[63], r[65] = ZONE, LS_ID, 1, fb(LAND[0]), fb(LAND[1]), 0, 5
    mp.append(r)
    for new, old_id, parent, bit, title in ((ZONE, 16104, 0, BIT, u'新月林地'), (SUB, 16105, ZONE, BIT2, u'邪藤伤痕')):
        row = dcrow('AreaTable.dbc', old_id)
        row[0], row[1], row[2], row[3], row[10] = new, MID, parent, bit, 32
        s = at.add(title)
        for i in range(11, 27):
            row[i] = s if i == 11 else 0
        at.append(row)
    src_w = dcrow('WorldMapArea.dbc', 1265)
    wma.append([WMA_ID, MID, ZONE, wma.add('CrescentGrove')] + src_w[4:8] + [0xFFFFFFFF, 0, 0])
    ls.append([LS_ID, ls.add('CrescentGrove'), ls.add(B.join(['Interface', 'Glues', 'LoadingScreens', 'LoadScreenTwistedbranchGrove.blp'])), 0])
    d = list(next(q for q in md.recs if q[1] == 43 and q[2] == 0))
    d[0], d[1], d[21] = MD_ID, MID, 5
    md.append(d)
    if side == 'client':
        li, tr = T['Light.dbc'], T['AreaTrigger.dbc']
        base = li.get(208)
        assert base and base[1] == 1
        lid = max(q[0] for q in li.recs) + 1
        li.append([lid, MID, 0, 0, 0, 0, 0] + base[7:15])
        log('light row', lid, 'params', base[7:15])
        for tid, mid, pos, rad in ((AT_IN, 1, (GATE[0], GATE[1], GATE[2] + 1.5), 4.0), (AT_OUT, MID, (585.62, 96.658, 275.854), 3.0)):
            tr.append([tid, mid, fb(pos[0]), fb(pos[1]), fb(pos[2]), fb(rad), 0, 0, 0, 0])
    dst = J(OUT, side + '_dbc')
    und = J(OUT, 'undo_' + side + '_dbc')
    os.makedirs(dst)
    os.makedirs(und)
    for n, t in T.items():
        new = t.blob()
        open(J(dst, n), 'wb').write(new)
        open(J(und, n), 'wb').write(t.raw)
        log(side, n, 'rows', t.before, '->', len(t.recs), hashlib.sha256(t.raw).hexdigest()[:12], '->', hashlib.sha256(new).hexdigest()[:12])

# ---- server .map files
SL = ctypes.WinDLL(r'D:\soft\python3.9\Lib\site-packages\pympq\StormLib.dll')
SL.SFileCreateArchive.argtypes = [ctypes.c_wchar_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.POINTER(ctypes.c_void_p)]
SL.SFileCreateArchive.restype = ctypes.c_bool
SL.SFileAddFileEx.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_char_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_uint32]
SL.SFileAddFileEx.restype = ctypes.c_bool
SL.SFileCloseArchive.argtypes = [ctypes.c_void_p]


def pack_mpq(path, files, version):
    cap = 16
    while cap < len(files) + 64:
        cap *= 2
    h = ctypes.c_void_p()
    assert SL.SFileCreateArchive(path, version, cap, ctypes.byref(h)), path
    for q, rel in files:
        assert SL.SFileAddFileEx(h, q, rel.encode('latin-1'), 0x80000200, 0x02, 0x02), rel
    SL.SFileCloseArchive(h)


def walk(root):
    return [(J(p, f), os.path.relpath(J(p, f), root)) for p, _, fs in os.walk(root) for f in fs]


def run(cmd, cwd, logf, limit=3000):
    with open(logf, 'wb') as fo:
        return subprocess.run(cmd, cwd=cwd, stdout=fo, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, timeout=limit).returncode


stage = J(OUT, 'stage')
shutil.copytree(J(OUT, 'terrain'), stage)
os.makedirs(J(stage, 'DBFilesClient'))
full = Dbc(open(J(OUT, 'server_dbc', 'Map.dbc'), 'rb').read())
row = full.get(MID)
head = struct.pack('<4sIIII', b'WDBC', 1, full.nf, full.rs, len(full.strs))
open(J(stage, 'DBFilesClient', 'Map.dbc'), 'wb').write(head + struct.pack('<%dI' % full.nf, *row) + bytes(full.strs))
shutil.copy2(J(DBC, 'LiquidType.dbc'), J(stage, 'DBFilesClient', 'LiquidType.dbc'))

shutil.rmtree(V, ignore_errors=True)
fake = J(V, 'fakeclient')
os.makedirs(J(fake, 'Data', 'enUS'))
open(J(V, 'component.txt'), 'w').write('<Component version="12340" />\n')
pack_mpq(J(fake, 'Data', 'enUS', 'locale-enUS.MPQ'), [(J(V, 'component.txt'), 'component.wow-enUS.txt')] + walk(stage), 0x00300000)
ext = J(V, 'ext')
os.makedirs(ext)
shutil.copy2(J(SRV, 'map_extractor.exe'), J(ext, 'map_extractor.exe'))
rc = run([J(ext, 'map_extractor.exe'), '-i', fake, '-o', ext, '-e', '1'], ext, J(V, 'map_extractor.log'), 600)
made = glob.glob(J(ext, 'maps', '%03d*.map' % MID))
log('map_extractor rc', rc, '.map files', len(made))
assert len(made) == len(S['tiles'])

# ---- vmaps: the models exactly as this client loads them (custom patches over stock)
vstage = J(V, 'stage')
shutil.copytree(stage, vstage)
stock = ('common.mpq', 'common-2.mpq', 'expansion.mpq', 'lichking.mpq', 'patch.mpq', 'patch-2.mpq', 'patch-3.mpq')
over = 0
for key, v in S['res'].items():
    if v['kind'] not in ('wmo', 'wmogroup', 'm2', 'skin'):
        continue
    got = sorted((a.lower(), a, h, p) for a, h, p in arch if h is not None and B not in a and a.lower() not in stock and L.SFileHasFile(h, v['name'].encode()))
    if not got:
        continue
    _, a, h, p = got[-1]
    q = J(vstage, v['name'])
    os.makedirs(os.path.dirname(q), exist_ok=True)
    open(q, 'wb').write(read(h, p, v['name']))
    over += 1
gd = open(J(DBC, 'GameObjectDisplayInfo.dbc'), 'rb').read()
_, rc2, fc2, rs2, ss2 = struct.unpack_from('<4sIIII', gd, 0)
open(J(vstage, 'DBFilesClient', 'GameObjectDisplayInfo.dbc'), 'wb').write(struct.pack('<4sIIII', b'WDBC', 0, fc2, rs2, 1) + b'\0')
os.makedirs(J(V, 'Data'))
for s in ['common.MPQ', 'common-2.MPQ', 'expansion.MPQ', 'lichking.MPQ', 'patch.MPQ', 'patch-2.MPQ', 'patch-3.MPQ']:
    os.link(J(CL, s), J(V, 'Data', s))
pack_mpq(J(V, 'Data', 'patch-4.MPQ'), walk(vstage), 0x01000000)
log('collision models taken from custom patches', over)
rd = J(V, 'run')
os.makedirs(J(rd, 'vmaps'))
for f in ('vmap4_extractor.exe', 'vmap4_assembler.exe'):
    shutil.copy2(J(SRV, f), J(rd, f))
d = open(J(rd, 'vmap4_assembler.exe'), 'rb').read()
open(J(rd, 'vmap4_assembler_fix.exe'), 'wb').write(d.replace(b'VMAP047\0', b'VMAP048\0'))
log('extract exit', run([J(rd, 'vmap4_extractor.exe'), '-d', J(V, 'Data') + os.sep], rd, J(rd, 'extract.log')))
log('assemble exit', run([J(rd, 'vmap4_assembler_fix.exe'), 'Buildings', 'vmaps'], rd, J(rd, 'assemble.log')))
v = os.listdir(J(rd, 'vmaps'))
mine = [q for q in v if q.startswith('%03d' % MID)]
log('vmaps files', len(v), 'for the new map', len(mine), sorted(mine)[:4])
assert mine
mm = J(V, 'mm')
for s in ('maps', 'vmaps', 'mmaps'):
    os.makedirs(J(mm, s))
for f in v:
    shutil.copy2(J(rd, 'vmaps', f), J(mm, 'vmaps', f))
shutil.copy2(r'D:\_hlbg_build\mmaps-config.yaml', J(mm, 'mmaps-config.yaml'))
shutil.copy2(J(SRV, 'mmaps_generator.exe'), J(mm, 'mmaps_generator.exe'))
for p in made:
    shutil.copy2(p, J(mm, 'maps', os.path.basename(p)))
log('mmaps exit', run([J(mm, 'mmaps_generator.exe'), str(MID)], mm, J(mm, 'mmaps.log'), limit=20000))
out = [f for f in os.listdir(J(mm, 'mmaps')) if f.startswith('%03d' % MID)]
log('mmaps files', len(out), sorted(out)[:4])
