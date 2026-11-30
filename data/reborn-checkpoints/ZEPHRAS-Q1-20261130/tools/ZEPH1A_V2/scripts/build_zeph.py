# -*- coding: utf-8 -*-
"""ZEPH1: WoW Forever map 2991 (Zephras Isle) as new map 12991.
python build_zeph.py overlay|rows|verify|stage|vmap|art"""
import struct, io, os, sys, glob, shutil, ctypes, subprocess, pickle, time, collections, hashlib

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
B = chr(92)
F = r'D:\_zsdc\forever'
FW = J(F, 'work')
W = J(FW, 'srv')                    # server staging (vmap step expects W)
V = r'D:\_vm\zeph'
OUT = J(F, 'out')
PROBE = r'D:\_zsdc\fx\build\Release\RetailAssetProbe.exe'
SRV = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend'
DBC = J(SRV, 'Data', 'dbc')
REP = r'D:\000Foreverwow\foreverwow\ForeverRepack\data\dbc\zhCN' + B
MID, DIR, WDT, SRCMAP = 12991, 'ZephrasIsle', 7198644, 2991
OFFSET = 40000                      # Forever area id + OFFSET = our area id
ZONE_SRC = 16593
ZONE = ZONE_SRC + OFFSET
LS_ID, WMA_ZONE, WMA_CONT, CONT_ID, MD_ID = 20991, 20440, 20441, 21, 2630
# retail UiMapAssignment of UiMap 2665: X 1247.92..4956.25, Y -1331.25..4231.25
LEFT, RIGHT, TOP, BOTTOM = 4231.25, -1331.25, 4956.25, 1247.92
C = pickle.load(open(J(FW, 'zephras.closure.pkl'), 'rb'))
S = pickle.load(open(J(FW, 'zephras.survey.pkl'), 'rb'))
os.makedirs(OUT, exist_ok=True)
os.makedirs(W, exist_ok=True)
STEP = sys.argv[1]
t0 = time.time()


def log(*a):
    print('[%5ds]' % (time.time() - t0), *a)


def chunks(d):
    o = 0
    while o + 8 <= len(d):
        t = d[o:o + 4][::-1]
        n = struct.unpack_from('<I', d, o + 4)[0]
        yield t, d[o + 8:o + 8 + n]
        o += 8 + n


def raw(f):
    return open(J(FW, 'raw', '%d.bin' % f), 'rb').read()


def area_chunks(b):
    """(offset of the MCNK payload, (ix, iy), area id) for every terrain chunk of a root tile."""
    o = 0
    while o + 8 <= len(b):
        tag = bytes(b[o:o + 4])[::-1]
        size = struct.unpack_from('<I', b, o + 4)[0]
        if tag == b'MCNK':
            yield o + 8, struct.unpack_from('<II', b, o + 8 + 4), struct.unpack_from('<I', b, o + 8 + 0x34)[0]
        o += 8 + size


if STEP == 'overlay':
    ov = J(OUT, 'overlay')
    shutil.rmtree(ov, ignore_errors=True)
    os.makedirs(ov)
    new = [f for f in C['seen'] if C['state'][f][0] == 'new']
    for f in new:
        shutil.copyfile(J(FW, 'raw', '%d.bin' % f), J(ov, '%d.bin' % f))
    sc = J(FW, 'scaled')
    for f in os.listdir(sc):
        shutil.copyfile(J(sc, f), J(ov, f))
    changed = 0
    for x, y, e in S['tiles']:
        assert e[0] in C['seen'] and C['state'][e[0]][0] == 'new', 'root tile also used by retail'
        b = bytearray(raw(e[0]))
        for at, _, a in area_chunks(b):
            if a:
                struct.pack_into('<I', b, at + 0x34, a + OFFSET)
                changed += 1
        open(J(ov, '%d.bin' % e[0]), 'wb').write(bytes(b))
    log('overlay files', len(os.listdir(ov)), 'new', len(new), 'scaled', len(os.listdir(sc)), 'chunks renumbered', changed,
        'MB %.1f' % (sum(os.path.getsize(J(ov, f)) for f in os.listdir(ov)) / 2 ** 20))

elif STEP == 'verify':
    dump = J(OUT, 'converted')
    shutil.rmtree(dump, ignore_errors=True)
    os.makedirs(dump)
    names = pickle.load(open(J(FW, 'zephras.check.pkl'), 'rb'))['names']
    sc = pickle.load(open(J(FW, 'scaled.pkl'), 'rb'))
    roots = set(sc['need'].values())
    for r in sorted(roots):
        b = open(J(OUT, 'overlay', '%d.bin' % r), 'rb').read()
        ch = dict(chunks(b))
        n = struct.unpack_from('<I', ch[b'MOHD'], 4)[0]
        g = struct.unpack_from('<%dI' % n, ch[b'GFID'])
        names.append('retail/%d.wmo' % r)
        names += ['retail/%d_%03d.wmo' % (r, i) for i, v in enumerate(g) if v]
    ini = J(OUT, 'check.ini')
    open(ini, 'w', newline='\n').write(open(J(FW, 'retail.ini')).read() + 'overlay=overlay\n')
    lst = J(OUT, 'check.lst')
    open(lst, 'w', newline='\n').write(''.join(n + '\n' for n in names))
    r = subprocess.run([PROBE, ini, '--batch', lst], capture_output=True, cwd=OUT, env=dict(os.environ, PROBE_DUMP=dump), timeout=3600)
    lines = r.stdout.decode('utf-8', 'replace').split('\n')
    bad = [x.strip() for x in lines if x.startswith('fail ')]
    ok = sum(x.startswith('ok ') for x in lines)
    log('names', len(names), 'ok', ok, 'fail', len(bad), bad[:5], 'rc', r.returncode)
    assert ok == len(names) and not bad
    wmo = set()
    for p in glob.glob(J(dump, 'retail_%d_*.adt' % WDT)):
        for t, d in chunks(open(p, 'rb').read()):
            if t == b'MWMO':
                wmo.update(x.decode() for x in d.split(b'\0') if x)
    missing = [w for w in wmo if not os.path.exists(J(dump, w.replace(B, '_')))]
    log('buildings named by the converted tiles', len(wmo), 'resized copies among them', sum(int(w.split(B)[-1][:-4]) >= 93000000 for w in wmo), 'not converted', missing)
    assert not missing

elif STEP == 'rows':
    exec(open(J(F, 'rows_zeph.py'), encoding='utf-8').read())

elif STEP == 'stage':
    exec(open(J(F, 'stage_zeph.py'), encoding='utf-8').read())

elif STEP == 'vmap':
    # the stock base archives, on the same drive as V so they can be hard-linked
    CL = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendclient\newrebornWOWli20261122beAscend\Data'
    for sub, pat in (('wmo', 'retail_*.wmo'), ('m2', 'retail_*.m2')):
        shutil.rmtree(J(W, sub), ignore_errors=True)
        os.makedirs(J(W, sub))
        for p in glob.glob(J(OUT, 'converted', pat)):
            shutil.copyfile(p, J(W, sub, os.path.basename(p)[len('retail_'):]))
    exec(open(r'D:\_zsdc\gil\vmap.py', encoding='utf-8').read())
