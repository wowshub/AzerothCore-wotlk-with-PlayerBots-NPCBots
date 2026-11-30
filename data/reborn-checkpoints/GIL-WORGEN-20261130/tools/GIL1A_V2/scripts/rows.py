# -*- coding: utf-8 -*-
"""Step "rows" of build_gil.py: client and server table rows, client area-id overlay, server tiles and .map files."""
import csv

exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0].replace(
    "sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", ''))
J = os.path.join
LS_ID, WMA_ZONE, WMA_CITY, WMA_CONT, CONT_ID = 20654, 20430, 20431, 20432, 20
CITY = 4755 + OFFSET
OUT = J(r'D:\_zsdc\gil', 'out')
shutil.rmtree(OUT, ignore_errors=True)
fb = lambda v: struct.unpack('<I', struct.pack('<f', v))[0]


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
        out = struct.pack('<4sIIII', b'WDBC', len(self.recs), self.nf, self.rs, len(self.strs)) + b''.join(struct.pack('<%dI' % self.nf, *r) for r in self.recs) + bytes(self.strs)
        n = self.before
        assert out[20:20 + n * self.rs] == self.raw[20:20 + n * self.rs] and out[20 + len(self.recs) * self.rs:].startswith(self.raw[20 + n * self.rs:])
        return out


NAMES = ('Map.dbc', 'AreaTable.dbc', 'WorldMapArea.dbc', 'LoadingScreens.dbc', 'WorldMapContinent.dbc')
client = {}
for n in NAMES:
    c = dict(carriers('DBFilesClient' + B + n))
    later = [a for a in c if a.lower().startswith('patch-') and a.lower() > 'patch-x.mpq']
    assert 'Patch-X.mpq' in c and not later, (n, later)
    client[n] = c['Patch-X.mpq']
server = {n: open(J(DBC, n), 'rb').read() for n in NAMES}
retail_areas = {a for a in C['areas'] if a}
tables = {s: {n: Dbc(src[n]) for n in NAMES} for s, src in (('client', client), ('server', server))}
# parents of used areas must exist too
at0 = tables['client']['AreaTable.dbc']
frontier = set(retail_areas)
while frontier:
    p = {at0.get(a)[2] for a in frontier if at0.get(a)[2]} - retail_areas
    retail_areas |= p
    frontier = p
used_bits = {r[3] for s in tables.values() for r in s['AreaTable.dbc'].recs}
free = [b for b in range(4095, 0, -1) if b not in used_bits]
bits = {a: free.pop(0) for a in sorted(retail_areas)}
for side, T in tables.items():
    mp, at, wma, ls, wmc = (T[n] for n in NAMES)
    assert not mp.get(MID) and not ls.get(LS_ID) and not any(wma.get(k) for k in (WMA_ZONE, WMA_CITY, WMA_CONT)) and not wmc.get(CONT_ID), side
    assert not any(at.get(a + OFFSET) for a in retail_areas), side
    tpl = mp.get(12694)
    r = list(tpl)
    r[0] = MID
    r[1] = mp.add(DIR)
    nm = mp.add(u'吉尔尼斯(正式服)')
    old_name = tpl[5] or tpl[9]
    changed = 0
    for i in range(5, 21):
        if tpl[i] and mp.text(tpl[i]) == mp.text(old_name):
            r[i] = nm
            changed += 1
    assert changed
    r[5] = nm
    r[22], r[57] = ZONE, LS_ID
    assert r[63] == 0
    mp.append(r)
    ls.append([LS_ID, ls.add(DIR), ls.add('Interface' + B + 'Glues' + B + 'LoadingScreens' + B + 'LoadScreenRetailGilneas.blp'), 1])
    for a in sorted(retail_areas):
        row = list(at.get(a))
        row[0], row[1], row[3] = a + OFFSET, MID, bits[a]
        row[2] = row[2] + OFFSET if row[2] else 0
        at.append(row)
    # retail UiMapAssignment: 179 zone X -2631.2..-533.3, Y 293.8..3439.6; 202 city X -1900..-1306.2, Y 1043.8..1933.3
    zone_b = [fb(3439.6), fb(293.8), fb(-533.3), fb(-2631.2)]
    city_b = [fb(1933.3), fb(1043.8), fb(-1306.2), fb(-1900.0)]
    nz, nc = wma.add(DIR), wma.add(DIR + 'City')
    wma.append([WMA_ZONE, MID, ZONE, nz] + zone_b + [0xFFFFFFFF, 0, WMA_CONT])
    wma.append([WMA_CITY, MID, CITY, nc] + city_b + [0xFFFFFFFF, 0, WMA_CONT])
    wma.append([WMA_CONT, MID, 0, nz] + zone_b + [0xFFFFFFFF, 0, 0])
    if side == 'client':                    # the server does not read the continent table
        c = list(next(x for x in wmc.recs if x[1] == 12694))
        c[0], c[1] = CONT_ID, MID
        xs, ys = [t[0] for t in C['tiles']], [t[1] for t in C['tiles']]
        c[2], c[3], c[4], c[5] = min(xs), max(xs), min(ys), max(ys)
        wmc.append(c)
    d = J(OUT, 'client_X' if side == 'client' else 'server_dbc', 'DBFilesClient' if side == 'client' else '')
    u = J(OUT, 'undo_client_X' if side == 'client' else 'undo_server_dbc', 'DBFilesClient' if side == 'client' else '')
    os.makedirs(d, exist_ok=True)
    os.makedirs(u, exist_ok=True)
    for n in (NAMES if side == 'client' else NAMES[:-1]):
        new = T[n].blob()
        open(J(d, n), 'wb').write(new)
        open(J(u, n), 'wb').write(T[n].raw)
        log(side, n, 'rows', T[n].before, '->', len(T[n].recs), hashlib.sha256(T[n].raw).hexdigest()[:12], '->', hashlib.sha256(new).hexdigest()[:12])
log('areas', len(retail_areas), 'new ids', min(retail_areas) + OFFSET, '-', max(retail_areas) + OFFSET)

# client overlay: the retail root tiles with our area ids, so nothing is shared with the old Gilneas on map 0
exec(open(r'D:\_zsdc\slim\collect.py', encoding='utf-8').read().split('def main():')[0].split('setup')[0] if False else '')
CACHE = r'D:\_zsdc\gil\stage\Data\Retail\CdnCache\wow-c9fa1a64b0170829cc5c5c98c71025c3\2\strict\id-%d.bin'
ov = J(OUT, 'overlay')
os.makedirs(ov)
area_of = {}
changed_chunks = 0
for x, y, e in C['tiles']:
    blob = open(CACHE % e[0], 'rb').read()
    assert blob[:4] == b'WDC1' and struct.unpack_from('<I', blob, 4)[0] == len(blob) - 16
    b = bytearray(blob[16:])
    o = 0
    while o + 8 <= len(b):
        tag = bytes(b[o:o + 4])[::-1]
        size = struct.unpack_from('<I', b, o + 4)[0]
        if tag == b'MCNK':
            key = (x, y) + struct.unpack_from('<II', b, o + 8 + 4)
            a = struct.unpack_from('<I', b, o + 8 + 0x34)[0]
            area_of[key] = a
            if a:
                struct.pack_into('<I', b, o + 8 + 0x34, a + OFFSET)
                changed_chunks += 1
        o += 8 + size
    assert len(b) == len(blob) - 16
    open(J(ov, '%d.bin' % e[0]), 'wb').write(bytes(b))
occ = r'D:\_zsdc\gil\occfix'
for f in os.listdir(occ):
    shutil.copyfile(J(occ, f), J(ov, f))
log('overlay files', len(os.listdir(ov)), 'chunks renumbered', changed_chunks, 'occluder groups', len(os.listdir(occ)))
assert len(area_of) == 256 * len(C['tiles'])

# server stage: converted tiles with the same ids; chunks without an area (open sea) belong to the zone
stage = J(W, 'stage')
shutil.rmtree(stage, ignore_errors=True)
od = J(stage, 'World', 'Maps', DIR)
os.makedirs(od)
os.makedirs(J(stage, 'DBFilesClient'))
shutil.copy2(J(W, 'adt', DIR + '.wdt'), J(od, DIR + '.wdt'))
sea = 0
for p in glob.glob(J(W, 'adt', DIR + '_*.adt')):
    tx, ty = [int(v) for v in os.path.basename(p)[:-4].split('_')[-2:]]
    b = bytearray(open(p, 'rb').read())
    o = 0
    while o + 8 <= len(b):
        tag = bytes(b[o:o + 4])[::-1]
        size = struct.unpack_from('<I', b, o + 4)[0]
        if tag == b'MCNK':
            a = area_of[(tx, ty) + struct.unpack_from('<II', b, o + 8 + 4)]
            sea += a == 0
            struct.pack_into('<I', b, o + 8 + 0x34, a + OFFSET if a else ZONE)
        o += 8 + size
    open(J(od, os.path.basename(p)), 'wb').write(bytes(b))
mp = tables['server']['Map.dbc']
row = mp.get(MID)
open(J(stage, 'DBFilesClient', 'Map.dbc'), 'wb').write(struct.pack('<4sIIII', b'WDBC', 1, mp.nf, mp.rs, len(mp.strs)) + struct.pack('<%dI' % mp.nf, *row) + bytes(mp.strs))
shutil.copy2(J(DBC, 'LiquidType.dbc'), J(stage, 'DBFilesClient', 'LiquidType.dbc'))
log('server stage tiles', len(glob.glob(J(od, '*.adt'))), 'sea chunks given the zone id', sea)
# fake client with only this map for the server's own map extractor
SL = ctypes.WinDLL(r'D:\soft\python3.9\Lib\site-packages\pympq\StormLib.dll')
SL.SFileCreateArchive.argtypes = [ctypes.c_wchar_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.POINTER(ctypes.c_void_p)]
SL.SFileAddFileEx.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_char_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_uint32]
SL.SFileCloseArchive.argtypes = [ctypes.c_void_p]
fake = J(W, 'fakeclient')
shutil.rmtree(fake, ignore_errors=True)
os.makedirs(J(fake, 'Data', 'enUS'))
h = ctypes.c_void_p()
assert SL.SFileCreateArchive(J(fake, 'Data', 'enUS', 'locale-enUS.MPQ'), 0x00300000, 4096, ctypes.byref(h))
open(J(W, 'component.txt'), 'w').write('<Component version="12340" />\n')
files = [(J(W, 'component.txt'), 'component.wow-enUS.txt')]
for dp, _dn, fn in os.walk(stage):
    files += [(J(dp, f), os.path.relpath(J(dp, f), stage)) for f in fn]
for src_, name_ in files:
    assert SL.SFileAddFileEx(h, src_, name_.encode(), 0x80000200, 0x02, 0x02), name_
SL.SFileCloseArchive(h)
ext = J(W, 'ext')
shutil.rmtree(ext, ignore_errors=True)
os.makedirs(ext)
shutil.copy2(J(SRV, 'map_extractor.exe'), J(ext, 'map_extractor.exe'))
with open(J(W, 'map_extractor.log'), 'wb') as lf:
    rc = subprocess.run([J(ext, 'map_extractor.exe'), '-i', fake, '-o', ext, '-e', '1'], cwd=ext, stdout=lf, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, timeout=500).returncode
made = glob.glob(J(ext, 'maps', '%d*.map' % MID))
log('map_extractor rc', rc, '.map files', len(made))
assert len(made) == len(C['tiles'])
pickle.dump(dict(areas=sorted(retail_areas), bits=bits), open(r'D:\_zsdc\gil\rows.pkl', 'wb'))
