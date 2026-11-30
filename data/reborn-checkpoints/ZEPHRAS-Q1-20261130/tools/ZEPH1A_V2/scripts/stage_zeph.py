# -*- coding: utf-8 -*-
"""Step "stage": server copy of the converted tiles (our area ids restored from the originals) and .map files."""
conv = J(OUT, 'converted')
area_of = {}
for x, y, e in S['tiles']:
    for _, key, a in area_chunks(raw(e[0])):
        area_of[(x, y) + key] = a
assert len(area_of) == 256 * len(S['tiles'])
stage = J(W, 'stage')
shutil.rmtree(stage, ignore_errors=True)
od = J(stage, 'World', 'Maps', DIR)
os.makedirs(od)
os.makedirs(J(stage, 'DBFilesClient'))
shutil.copyfile(J(conv, 'retail_%d.wdt' % WDT), J(od, DIR + '.wdt'))
sea = 0
for x, y, e in S['tiles']:
    b = bytearray(open(J(conv, 'retail_%d_%d_%d.adt' % (WDT, x, y)), 'rb').read())
    n = 0
    for at, key, _ in area_chunks(b):
        a = area_of[(x, y) + key]
        sea += a == 0
        struct.pack_into('<I', b, at + 0x34, a + OFFSET if a else ZONE)
        n += 1
    assert n == 256
    open(J(od, '%s_%d_%d.adt' % (DIR, x, y)), 'wb').write(bytes(b))


def dbc(path):
    d = open(path, 'rb').read()
    _, n, nf, rs, ss = struct.unpack_from('<4sIIII', d)
    return [d[20 + i * rs:20 + (i + 1) * rs] for i in range(n)], nf, rs, d[20 + n * rs:]


recs, nf, rs, strs = dbc(J(OUT, 'server_dbc', 'Map.dbc'))
row = next(r for r in recs if struct.unpack_from('<I', r)[0] == MID)
open(J(stage, 'DBFilesClient', 'Map.dbc'), 'wb').write(struct.pack('<4sIIII', b'WDBC', 1, nf, rs, len(strs)) + row + strs)
shutil.copy2(J(DBC, 'LiquidType.dbc'), J(stage, 'DBFilesClient', 'LiquidType.dbc'))
log('server stage tiles', len(glob.glob(J(od, '*.adt'))), 'chunks without area given the zone id', sea)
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
assert len(made) == len(S['tiles'])
