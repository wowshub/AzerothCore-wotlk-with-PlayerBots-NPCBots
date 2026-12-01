# -*- coding: utf-8 -*-
"""Which archives carry the four map tables, which copy the client loads, and how it compares with the server's."""
import ctypes, glob, io, os, sys, struct, hashlib, re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
B = chr(92)
ROOT = u'C:\\000ref\\WarcraftXL试装_client\\Data' + B
SRV = u'D:/000rebornWOW/000RebornWOWHighForkPRO/beascendserver/wowshub_playerbot_npcbot_newrace20261122Ascend/Data/dbc/'
L = ctypes.WinDLL(r'D:\soft\python3.9\Lib\site-packages\pympq\StormLib.dll')
P = ctypes.c_void_p
L.SFileOpenArchive.argtypes = [ctypes.c_wchar_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.POINTER(P)]
L.SFileOpenArchive.restype = ctypes.c_bool
L.SFileOpenFileEx.argtypes = [P, ctypes.c_char_p, ctypes.c_uint32, ctypes.POINTER(P)]
L.SFileOpenFileEx.restype = ctypes.c_bool
L.SFileGetFileSize.argtypes = [P, ctypes.POINTER(ctypes.c_uint32)]
L.SFileGetFileSize.restype = ctypes.c_uint32
L.SFileReadFile.argtypes = [P, ctypes.c_void_p, ctypes.c_uint32, ctypes.POINTER(ctypes.c_uint32), ctypes.c_void_p]
L.SFileReadFile.restype = ctypes.c_bool
L.SFileCloseFile.argtypes = [P]
L.SFileCloseArchive.argtypes = [P]
NAMES = ['Map.dbc', 'AreaTable.dbc', 'LiquidType.dbc', 'MapDifficulty.dbc']
found = {n: [] for n in NAMES}
files = glob.glob(ROOT + '*') + glob.glob(ROOT + 'enUS' + B + '*')
for p in files:
    if not p.lower().endswith('.mpq') or not os.path.isfile(p):
        continue
    h = P()
    if not L.SFileOpenArchive(p, 0, 0x100 | 0x200 | 0x10000 | 0x20000, ctypes.byref(h)):
        print('cannot open', os.path.basename(p))
        continue
    for n in NAMES:
        f = P()
        if L.SFileOpenFileEx(h, ('DBFilesClient' + B + n).encode(), 0, ctypes.byref(f)):
            size = L.SFileGetFileSize(f, None)
            buf = ctypes.create_string_buffer(size)
            got = ctypes.c_uint32()
            L.SFileReadFile(f, buf, size, ctypes.byref(got), None)
            if got.value == size:
                found[n].append((p[len(ROOT):], buf.raw[:size]))
            L.SFileCloseFile(f)
    L.SFileCloseArchive(h)
pickle = __import__('pickle')
pickle.dump(found, open(r'D:\_zsdc\dung\client_tables.pkl', 'wb'))
for n, v in found.items():
    s = open(SRV + n, 'rb').read()
    print(n, 'server rows', struct.unpack_from('<I', s, 4)[0], hashlib.sha256(s).hexdigest()[:12])
    for name, d in sorted(v, key=lambda t: t[0].lower()):
        c = struct.unpack_from('<I', d, 4)[0]
        ids = {struct.unpack_from('<I', d, 20 + i * struct.unpack_from('<I', d, 12)[0])[0] for i in range(c)}
        extra = ''
        if n == 'Map.dbc':
            extra = 'has ' + str([k for k in (12175, 12570, 12694, 12859) if k in ids])
        print('   %-34s rows %5d sha %s %s' % (name, c, hashlib.sha256(d).hexdigest()[:12], extra))
s = open(SRV + 'MapDifficulty.dbc', 'rb').read()
c, nf, rs, ss = struct.unpack_from('<4I', s, 4)
rows = [struct.unpack_from('<%dI' % nf, s, 20 + i * rs) for i in range(c)]
print('MapDifficulty fields', nf, 'max id', max(r[0] for r in rows))
for r in rows:
    if r[1] in (574, 575):
        print('  ', r)
m = open(SRV + 'Map.dbc', 'rb').read()
c, nf, rs, ss = struct.unpack_from('<4I', m, 4)
for i in range(c):
    r = struct.unpack_from('<%dI' % nf, m, 20 + i * rs)
    if r[0] in (574, 12694):
        print('Map row', r[0], [(k, v) for k, v in enumerate(r) if v and not 5 <= k <= 21])
print('li20261122 stock', os.path.isdir(r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendclient\newrebornWOWli20261122beAscend\Data'))
