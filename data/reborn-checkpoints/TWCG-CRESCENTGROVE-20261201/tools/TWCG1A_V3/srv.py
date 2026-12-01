# -*- coding: utf-8 -*-
"""Server ground data for Ashenvale tile 28/34 and Kalimdor collision, from the unchanged client ('base') and with
the grafted cave tile ('graft'). usage: srv.py base|graft"""
import io, os, sys, struct, shutil, subprocess, hashlib, glob

mode = sys.argv[1]
assert mode in ('base', 'graft')
exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])
J = os.path.join
SRV = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend'
CL = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendclient\newrebornWOWli20261130beAscend\Data'
V = J(r'D:\_vm\tw3', mode)
NAME = B.join(['World', 'Maps', 'Kalimdor', 'Kalimdor_34_28.adt'])
have = dict(carriers(NAME))
base_adt = have['Patch-Y.mpq']
adt = base_adt if mode == 'base' else open(r'D:\_zsdc\tw\out3\Kalimdor_34_28.adt', 'rb').read()
assert open(r'D:\_zsdc\tw\out3\Kalimdor_34_28.adt.base', 'rb').read() == base_adt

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


def put(root, rel, data):
    q = J(root, rel)
    os.makedirs(os.path.dirname(q), exist_ok=True)
    open(q, 'wb').write(data)


# the D: copy of the terrain patch must be the same terrain the running client has
ph = P()
assert L.SFileOpenArchive(J(CL, 'Patch-Y.mpq'), 0, 0x100 | 0x200 | 0x10000 | 0x20000, ctypes.byref(ph))
assert read(ph, J(CL, 'Patch-Y.mpq'), NAME) == base_adt, 'D: Patch-Y differs from the live one'

shutil.rmtree(V, ignore_errors=True)
stage = J(V, 'stage')
d = open(J(SRV, 'Data', 'dbc', 'Map.dbc'), 'rb').read()
_, n, nf, rs, ss = struct.unpack_from('<4sIIII', d)
row = [d[20 + i * rs:20 + (i + 1) * rs] for i in range(n) if struct.unpack_from('<I', d, 20 + i * rs)[0] == 1]
assert len(row) == 1
put(stage, J('DBFilesClient', 'Map.dbc'), struct.pack('<4sIIII', b'WDBC', 1, nf, rs, ss) + row[0] + d[20 + n * rs:])
put(stage, J('DBFilesClient', 'LiquidType.dbc'), open(J(SRV, 'Data', 'dbc', 'LiquidType.dbc'), 'rb').read())

# ---- height file: a one-tile Kalimdor so the map extractor only has to do that tile
mstage = J(V, 'mstage')
shutil.copytree(stage, mstage)
put(mstage, NAME, adt)
wdt = bytearray([x for a, x in carriers(B.join(['World', 'Maps', 'Kalimdor', 'Kalimdor.wdt']))][-1])
at = wdt.find(b'NIAM') + 8
for j in range(4096):
    if j != 28 * 64 + 34:
        struct.pack_into('<II', wdt, at + j * 8, 0, 0)
assert struct.unpack_from('<I', wdt, at + (28 * 64 + 34) * 8)[0] & 1
put(mstage, B.join(['World', 'Maps', 'Kalimdor', 'Kalimdor.wdt']), bytes(wdt))
open(J(V, 'component.txt'), 'w').write('<Component version="12340" />\n')
fake = J(V, 'fakeclient')
os.makedirs(J(fake, 'Data', 'enUS'))
pack_mpq(J(fake, 'Data', 'enUS', 'locale-enUS.MPQ'), [(J(V, 'component.txt'), 'component.wow-enUS.txt')] + walk(mstage), 0x00300000)
ext = J(V, 'ext')
os.makedirs(ext)
shutil.copy2(J(SRV, 'map_extractor.exe'), J(ext, 'map_extractor.exe'))
rc = run([J(ext, 'map_extractor.exe'), '-i', fake, '-o', ext, '-e', '1'], ext, J(V, 'map_extractor.log'), 600)
made = glob.glob(J(ext, 'maps', '*.map'))
print(mode, 'map_extractor rc', rc, [os.path.basename(p) for p in made], flush=True)
assert [os.path.basename(p) for p in made] == ['0012834.map']
a, b = open(made[0], 'rb').read(), open(J(SRV, 'Data', 'maps', '0012834.map'), 'rb').read()
print(mode, '.map identical to server' if a == b else '.map differs from server (%d vs %d bytes, %d bytes differ)' % (len(a), len(b), sum(x != y for x, y in zip(a, b))), flush=True)

# ---- collision: all of Kalimdor
data = J(V, 'Data')
os.makedirs(J(data, 'enUS'))
pack_mpq(J(data, 'enUS', 'locale-enUS.MPQ'), [(J(V, 'component.txt'), 'component.wow-enUS.txt')], 0x00300000)
for s in ['common.MPQ', 'common-2.MPQ', 'expansion.MPQ', 'lichking.MPQ', 'patch.MPQ', 'patch-2.MPQ', 'patch-3.MPQ']:
    os.link(J(CL, s), J(data, s))
os.link(J(CL, 'Patch-Y.mpq'), J(data, 'patch-4.MPQ'))
vstage = J(V, 'vstage')
shutil.copytree(stage, vstage)
put(vstage, J('DBFilesClient', 'GameObjectDisplayInfo.dbc'), struct.pack('<4sIIII', b'WDBC', 0, 19, 76, 1) + b'\0')
if mode == 'graft':
    put(vstage, NAME, adt)
pack_mpq(J(data, 'patch-5.MPQ'), walk(vstage), 0x01000000)
rd = J(V, 'run')
os.makedirs(J(rd, 'vmaps'))
for f in ('vmap4_extractor.exe', 'vmap4_assembler.exe'):
    shutil.copy2(J(SRV, f), J(rd, f))
raw = open(J(rd, 'vmap4_assembler.exe'), 'rb').read()
open(J(rd, 'vmap4_assembler_fix.exe'), 'wb').write(raw.replace(b'VMAP047\0', b'VMAP048\0'))
head = open(J(SRV, 'Data', 'vmaps', '001.vmtree'), 'rb').read(8)
exe = 'vmap4_assembler_fix.exe'          # this extractor writes VMAP048 parts; the output stays VMAP_4.7
print(mode, 'server vmtree header', head, flush=True)
print(mode, 'extract exit', run([J(rd, 'vmap4_extractor.exe'), '-d', data + os.sep], rd, J(rd, 'extract.log'), 5400), flush=True)
print(mode, 'assemble exit', run([J(rd, exe), 'Buildings', 'vmaps'], rd, J(rd, 'assemble.log'), 5400), flush=True)
made = sorted(os.listdir(J(rd, 'vmaps')))
sv = J(SRV, 'Data', 'vmaps')
k = [f for f in made if f.startswith('001')]
eq = [f for f in k if os.path.isfile(J(sv, f)) and open(J(sv, f), 'rb').read() == open(J(rd, 'vmaps', f), 'rb').read()]
srvk = [f for f in os.listdir(sv) if f.startswith('001')]
print(mode, 'Kalimdor files made', len(k), 'server has', len(srvk), 'identical', len(eq), 'only made', sorted(set(k) - set(srvk))[:5], 'only server', sorted(set(srvk) - set(k))[:5])
for f in ('001.vmtree', '001_28_34.vmtile', '001_34_28.vmtile'):
    if f in made:
        a, b = open(J(rd, 'vmaps', f), 'rb').read(), open(J(sv, f), 'rb').read()
        print(mode, f, len(a), 'server', len(b), 'identical' if a == b else 'differs')
