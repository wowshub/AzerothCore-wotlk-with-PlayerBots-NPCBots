# -*- coding: utf-8 -*-
"""GILFLOOR1A: rebuild vmaps and mmaps of map 12654, emptying only the real antiportal groups."""
import struct, io, os, sys, glob, shutil, ctypes, subprocess, pickle, time, collections
base = open(r'D:\_zsdc\gil\build_gil.py', encoding='utf-8').read()
exec(base.split("if STEP == 'adt':")[0].replace("STEP = sys.argv[1]", "STEP = 'vmap'"))
V = r'D:\_vm\gil2'
# -*- coding: utf-8 -*-
"""Step "vmap" of build_gil.py: server collision (vmaps) and path finding (mmaps) for the new map."""
V_ = V
shutil.rmtree(V_, ignore_errors=True)
stage = J(V_, 'stage')
shutil.copytree(J(W, 'stage'), stage)
os.makedirs(J(stage, 'retail'))
n = 0
for sub in ('wmo', 'm2'):
    for p in glob.glob(J(W, sub, '*.*')):
        shutil.copy2(p, J(stage, 'retail', os.path.basename(p)))
        n += 1
# retail occluder volumes must not become walls
flat = 0
emptied = []
for p in glob.glob(J(stage, 'retail', '*.wmo')):
    d = open(p, 'rb').read()
    ch = dict(chunks(d))
    if b'MOHD' not in ch:
        continue
    names = ch.get(b'MOGN', b'')
    info = ch.get(b'MOGI', b'')
    for g in range(len(info) // 32):
        gp = '%s_%03d.wmo' % (p[:-4], g)
        mogp = dict(chunks(open(gp, 'rb').read()))[b'MOGP']
        flags = struct.unpack_from('<I', mogp, 8)[0]
        own = struct.unpack_from('<I', mogp, 0)[0]
        own_name = names[own:names.find(b'\0', own)] if own < len(names) else b''
        if flags & 0x4000000 or own_name == b'antiportal':       # the group's own flags and name, not the root's list order
            b = bytearray(open(gp, 'rb').read())
            at = b.find(b'TVOM')
            assert at > 0
            size = struct.unpack_from('<I', b, at + 4)[0]
            b[at + 8:at + 8 + size] = bytes(size)
            open(gp, 'wb').write(bytes(b))
            emptied.append((os.path.basename(gp), own_name.decode('latin1')))
            flat += 1
log('occluder groups flattened for collision', flat)
gd = open(J(DBC, 'GameObjectDisplayInfo.dbc'), 'rb').read()
_, rc2, fc2, rs2, ss2 = struct.unpack_from('<4sIIII', gd, 0)
open(J(stage, 'DBFilesClient', 'GameObjectDisplayInfo.dbc'), 'wb').write(struct.pack('<4sIIII', b'WDBC', 0, fc2, rs2, 1) + b'\0')
os.makedirs(J(V_, 'Data'))
for s in ['common.MPQ', 'common-2.MPQ', 'expansion.MPQ', 'lichking.MPQ', 'patch.MPQ', 'patch-2.MPQ', 'patch-3.MPQ']:
    os.link(J(CL, s), J(V_, 'Data', s))
files = []
for dp, _dn, fn in os.walk(stage):
    files += [(J(dp, f), os.path.relpath(J(dp, f), stage)) for f in fn]
cap = 1
while cap < len(files) + 64:
    cap *= 2
L = ctypes.CDLL(r'D:\_zsdc\pkg\StormLib.dll')
h = ctypes.c_void_p()
mp_ = J(V_, 'Data', 'patch-4.MPQ')
assert L.SFileCreateArchive(mp_, 0x01000000, cap, ctypes.byref(h)), ctypes.GetLastError()
failed = sum(0 if L.SFileAddFileEx(h, q, rel.encode(), 0x80000200, 0x02, 0x02) else 1 for q, rel in files)
L.SFileCloseArchive(h)
log('patch-4.MPQ files', len(files), 'failed', failed, 'assets', n)


def run(cmd, cwd, logf, limit=3000):
    with open(logf, 'wb') as fo:
        return subprocess.run(cmd, cwd=cwd, stdout=fo, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, timeout=limit).returncode


rd = J(V_, 'run')
os.makedirs(J(rd, 'vmaps'))
for f in ('vmap4_extractor.exe', 'vmap4_assembler.exe'):
    shutil.copy2(J(SRV, f), J(rd, f))
d = open(J(rd, 'vmap4_assembler.exe'), 'rb').read()
open(J(rd, 'vmap4_assembler_fix.exe'), 'wb').write(d.replace(b'VMAP047\0', b'VMAP048\0'))
log('extract exit', run([J(rd, 'vmap4_extractor.exe'), '-d', J(V_, 'Data') + os.sep], rd, J(rd, 'extract.log')))
log('assemble exit', run([J(rd, 'vmap4_assembler_fix.exe'), 'Buildings', 'vmaps'], rd, J(rd, 'assemble.log')))
v = os.listdir(J(rd, 'vmaps'))
mine = [x for x in v if x.startswith('%d' % MID)]
log('vmaps files', len(v), 'for the new map', len(mine))
assert mine
mm = J(V_, 'mm')
for s in ('maps', 'vmaps', 'mmaps'):
    os.makedirs(J(mm, s))
for f in v:
    shutil.copy2(J(rd, 'vmaps', f), J(mm, 'vmaps', f))
shutil.copy2(r'D:\_hlbg_build\mmaps-config.yaml', J(mm, 'mmaps-config.yaml'))
shutil.copy2(J(SRV, 'mmaps_generator.exe'), J(mm, 'mmaps_generator.exe'))
for p in glob.glob(J(W, 'ext', 'maps', '%d*.map' % MID)):
    shutil.copy2(p, J(mm, 'maps', os.path.basename(p)))
log('mmaps exit', run([J(mm, 'mmaps_generator.exe'), str(MID)], mm, J(mm, 'mmaps.log'), limit=20000))
log('mmaps files', len([f for f in os.listdir(J(mm, 'mmaps')) if f.startswith(str(MID))]))

log('emptied', emptied)
assert os.path.exists(J(mm, 'mmaps'))
