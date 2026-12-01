# -*- coding: utf-8 -*-
"""Server ground data for map 907 (.map, vmaps, mmaps), extracted with the server's own tools from exactly the files
the client will load. Works under D:/_vm/fade only."""
exec(open(r'D:\_zsdc\fading\common.py', encoding='utf-8').read())
import subprocess, time
V = r'D:\_vm\fade'
C = pickle.load(open(J(W, 'closure.pkl'), 'rb'))
AS = pickle.load(open(J(W, 'assets.pkl'), 'rb'))
A = J(OUT, 'assets')
t0 = time.time()
log = lambda *a: print('[%5ds]' % (time.time() - t0), *a, flush=True)
STEP = sys.argv[1]
SL = ctypes.WinDLL(r'D:\soft\python3.9\Lib\site-packages\pympq\StormLib.dll', use_last_error=True)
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
    assert SL.SFileCreateArchive(path, version, cap, ctypes.byref(h)), (path, ctypes.get_last_error())
    for q, rel in files:
        assert SL.SFileAddFileEx(h, q, rel.encode('latin-1'), 0x80000200, 0x02, 0x02), (rel, ctypes.get_last_error())
    SL.SFileCloseArchive(h)


walk = lambda root: [(J(p, f), os.path.relpath(J(p, f), root)) for p, _, fs in os.walk(root) for f in fs]


def run(cmd, cwd, logf, limit):
    with open(logf, 'wb') as fo:
        return subprocess.run(cmd, cwd=cwd, stdout=fo, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, timeout=limit).returncode


def effective(name):
    """the bytes the client will load for this path after the package is imported"""
    k = name.lower()
    if k in AS['files']:
        return open(J(A, AS['files'][k][0]), 'rb').read()
    return get(ours, name)[1]


stage = J(V, 'stage')
ext = J(V, 'ext')
rd = J(V, 'run')
mm = J(V, 'mm')
if STEP == 'maps':
    shutil.rmtree(V, ignore_errors=True)
    n = 0
    for key, v in C['res'].items():
        if v['kind'] == 'map':
            save(J(stage, v['name']), effective(v['name']))
            n += 1
    full = Dbc(open(J(OUT, 'server_dbc', 'Map.dbc'), 'rb').read())
    row = full.get(MID)
    head = struct.pack('<4sIIII', b'WDBC', 1, full.nf, full.rs, len(full.strs))
    save(J(stage, 'DBFilesClient', 'Map.dbc'), head + struct.pack('<%dI' % full.nf, *row) + bytes(full.strs))
    shutil.copy2(J(DBC, 'LiquidType.dbc'), J(stage, 'DBFilesClient', 'LiquidType.dbc'))
    fake = J(V, 'fakeclient')
    os.makedirs(J(fake, 'Data', 'enUS'))
    save(J(V, 'component.txt'), b'<Component version="12340" />\n')
    pack_mpq(J(fake, 'Data', 'enUS', 'locale-enUS.MPQ'), [(J(V, 'component.txt'), 'component.wow-enUS.txt')] + walk(stage), 0x00300000)
    os.makedirs(ext)
    shutil.copy2(J(SRV, 'map_extractor.exe'), J(ext, 'map_extractor.exe'))
    rc = run([J(ext, 'map_extractor.exe'), '-i', fake, '-o', ext, '-e', '1'], ext, J(V, 'map_extractor.log'), 900)
    made = glob.glob(J(ext, 'maps', '%03d*.map' % MID))
    log('map files', n, 'map_extractor rc', rc, '.map', len(made))
    assert len(made) == len(C['tiles'])

elif STEP == 'vmaps':
    vstage = J(V, 'vstage')
    shutil.rmtree(vstage, ignore_errors=True)
    shutil.copytree(stage, vstage)
    n = flat = miss = 0
    for key, v in C['res'].items():
        if v['kind'] not in ('wmo', 'wmogroup', 'm2', 'skin'):
            continue
        d = effective(v['name'])
        if d is None:
            miss += 1
            continue
        save(J(vstage, v['name']), d)
        n += 1
    # occluder volumes of buildings already in our client must not become walls either
    for key, v in C['res'].items():
        if v['kind'] != 'wmo':
            continue
        d = effective(v['name'])
        if d is None:
            continue
        p = {t: c for t, c, o in chunks(d)}
        names, info = p.get(b'NGOM', b''), p.get(b'IGOM', b'')
        for g in range(len(info) // 32):
            o = struct.unpack_from('<i', info, g * 32 + 28)[0]
            if o < 0 or names[o:names.find(b'\0', o)].lower() != b'antiportal':
                continue
            q = J(vstage, v['name'][:-4] + '_%03d.wmo' % g)
            if not os.path.isfile(q):
                continue
            b = bytearray(open(q, 'rb').read())
            at = b.find(b'TVOM')
            if at > 0:
                size = struct.unpack_from('<I', b, at + 4)[0]
                b[at + 8:at + 8 + size] = bytes(size)
                save(q, bytes(b))
                flat += 1
    log('collision source files', n, 'absent', miss, 'occluder groups flattened', flat)
    gd = open(J(DBC, 'GameObjectDisplayInfo.dbc'), 'rb').read()
    _, rc2, fc2, rs2, ss2 = struct.unpack_from('<4sIIII', gd, 0)
    save(J(vstage, 'DBFilesClient', 'GameObjectDisplayInfo.dbc'), struct.pack('<4sIIII', b'WDBC', 0, fc2, rs2, 1) + b'\0')
    shutil.rmtree(J(V, 'Data'), ignore_errors=True)
    os.makedirs(J(V, 'Data'))
    for s in ['common.MPQ', 'common-2.MPQ', 'expansion.MPQ', 'lichking.MPQ', 'patch.MPQ', 'patch-2.MPQ', 'patch-3.MPQ']:
        os.link(J(CL, s), J(V, 'Data', s))
    pack_mpq(J(V, 'Data', 'patch-4.MPQ'), walk(vstage), 0x01000000)
    log('extraction archive packed')
    shutil.rmtree(rd, ignore_errors=True)
    os.makedirs(J(rd, 'vmaps'))
    shutil.copy2(J(SRV, 'vmap4_extractor.exe'), J(rd, 'vmap4_extractor.exe'))
    d = open(J(SRV, 'vmap4_assembler.exe'), 'rb').read()
    save(J(rd, 'vmap4_assembler_fix.exe'), d.replace(b'VMAP047\0', b'VMAP048\0'))
    log('extract exit', run([J(rd, 'vmap4_extractor.exe'), '-d', J(V, 'Data') + os.sep], rd, J(rd, 'extract.log'), 7200))
    log('assemble exit', run([J(rd, 'vmap4_assembler_fix.exe'), 'Buildings', 'vmaps'], rd, J(rd, 'assemble.log'), 7200))
    out = os.listdir(J(rd, 'vmaps'))
    mine = [q for q in out if q.startswith('%03d' % MID)]
    log('vmaps files', len(out), 'tiles of the new map', len(mine))
    assert mine and os.path.getsize(J(rd, 'vmaps', '%03d.vmtree' % MID)) > 100

elif STEP == 'mmaps':
    shutil.rmtree(mm, ignore_errors=True)
    for s in ('maps', 'vmaps', 'mmaps'):
        os.makedirs(J(mm, s))
    for f in os.listdir(J(rd, 'vmaps')):
        shutil.copy2(J(rd, 'vmaps', f), J(mm, 'vmaps', f))
    for p in glob.glob(J(ext, 'maps', '%03d*.map' % MID)):
        shutil.copy2(p, J(mm, 'maps', os.path.basename(p)))
    shutil.copy2(r'D:\_hlbg_build\mmaps-config.yaml', J(mm, 'mmaps-config.yaml'))
    shutil.copy2(J(SRV, 'mmaps_generator.exe'), J(mm, 'mmaps_generator.exe'))
    log('mmaps exit', run([J(mm, 'mmaps_generator.exe'), str(MID)], mm, J(mm, 'mmaps.log'), 40000))
    out = [f for f in os.listdir(J(mm, 'mmaps')) if f.startswith('%03d' % MID)]
    log('mmaps files', len(out), 'MB %.0f' % (sum(os.path.getsize(J(mm, 'mmaps', f)) for f in out) / 1e6))
