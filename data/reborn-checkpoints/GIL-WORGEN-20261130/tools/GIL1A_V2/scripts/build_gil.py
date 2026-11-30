# -*- coding: utf-8 -*-
"""GIL1A: retail map 654 (Gilneas) as new map 12654.
python build_gil.py adt|assets|rows|vmap|mmap"""
import struct, io, os, sys, glob, shutil, ctypes, subprocess, pickle, time, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
B = chr(92)
W = r'D:\_zsdc\gil\m'
V = r'D:\_vm\gil'
PROBE = r'D:\_zsdc\home64f\w\build-x64\Release\RetailAssetProbe.exe'
SRV = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend'
DBC = J(SRV, 'Data', 'dbc')
CL = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendclient\newrebornWOWli20261122beAscend\Data'
MID, DIR, WDT = 12654, 'RetailGilneas', 782341
OFFSET = 30000                      # retail area id + OFFSET = our area id
ZONE = 4714 + OFFSET
C = pickle.load(open(r'D:\_zsdc\gil\closure654.pkl', 'rb'))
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


def batch(names, outdir, tag, header=(), size=60):
    os.makedirs(outdir, exist_ok=True)
    bad = []
    for i in range(0, len(names), size):
        part = list(header) + names[i:i + size]
        lst = J(W, tag + '.lst')
        open(lst, 'w', newline='\n').write('\n'.join(part) + '\n')
        r = subprocess.run([PROBE, J(W, 'probe.ini'), '--batch', lst], env=dict(os.environ, PROBE_OUT=outdir), capture_output=True, text=True, errors='replace', cwd=W)
        lines = (r.stdout + r.stderr).splitlines()
        bad += [x for x in lines if x and not x.startswith('ok ')]
        done = sum(1 for x in lines if x.startswith(('ok ', 'fail ')))
        if done < len(part):
            bad.append('batch stopped: %d of %d, rc %d, next %s' % (done, len(part), r.returncode, part[done]))
        if (i // size) % 8 == 0:
            log(tag, min(i + size, len(names)), 'of', len(names), 'problems', len(bad))
    return bad


if STEP == 'adt':
    open(J(W, 'probe.ini'), 'w', newline='\n').write('mode=local\npath=D:/wow12/World of Warcraft69587\nproduct=wow\nregion=us\nbuild=c9fa1a64b0170829cc5c5c98c71025c3\nlocale=2\naliases=aliases_maps.csv\n')
    alias = ['%d;World%sMaps%s%s%s%s.wdt' % (WDT, B, B, DIR, B, DIR)]
    names = ['World/Maps/%s/%s.wdt' % (DIR, DIR)]
    for x, y, e in C['tiles']:
        for idx, s in ((0, ''), (1, '_obj0'), (2, '_obj1'), (3, '_tex0')):
            if e[idx]:
                alias.append('%d;World%sMaps%s%s%s%s_%d_%d%s.adt' % (e[idx], B, B, DIR, B, DIR, x, y, s))
        names.append('World/Maps/%s/%s_%d_%d.adt' % (DIR, DIR, x, y))
    open(J(W, 'aliases_maps.csv'), 'wb').write(('\r\n'.join(alias) + '\r\n').encode())
    bad = batch(names[1:], J(W, 'adt'), 'adt', header=[names[0]], size=20)
    got = len(glob.glob(J(W, 'adt', DIR + '_*.adt')))
    log('tiles converted', got, 'of', len(C['tiles']), 'wdt', os.path.exists(J(W, 'adt', DIR + '.wdt')), 'problems', len(bad), bad[:5])
    assert got == len(C['tiles'])
    liq = collections.Counter()
    for p in glob.glob(J(W, 'adt', DIR + '_*.adt')):
        d = open(p, 'rb').read()
        for t, b in chunks(d):
            if t == b'MH2O':
                for i in range(256):
                    ofs, layers = struct.unpack_from('<II', b, i * 12)
                    for k in range(layers):
                        liq[struct.unpack_from('<H', b, ofs + k * 24)[0]] += 1
    log('water types in the converted tiles', dict(liq))

elif STEP == 'assets':
    wmo, m2 = set(), set()
    for p in glob.glob(J(W, 'adt', '*.adt')):
        ch = {}
        for t, b in chunks(open(p, 'rb').read()):
            ch.setdefault(t, b)
        for key, dest in ((b'MWMO', wmo), (b'MMDX', m2)):
            dest.update(x.decode('latin1').replace(B, '/').lower() for x in ch.get(key, b'').split(b'\0') if x)
    wmo = sorted(wmo)
    log('building roots', len(wmo), 'tile models', len(m2))
    wdir = J(W, 'wmo')
    bad = batch(wmo, wdir, 'wmo_roots', size=30)
    log('root problems', len(bad), bad[:4])
    packs, cur, names = [], [], []
    for n in wmo:
        f = J(wdir, n.split('/')[-1])
        if not os.path.exists(f):
            log('root missing', n)
            continue
        ch = dict(chunks(open(f, 'rb').read()))
        ng = struct.unpack_from('<I', ch[b'MOHD'], 4)[0]
        m2.update(x.decode('latin1').replace(B, '/').lower() for x in ch.get(b'MODN', b'').split(b'\0') if x)
        names.append((n, ['%s_%03d.wmo' % (n[:-4], g) for g in range(ng)]))
    for root, groups in names:                      # a root and its groups must go through one process
        if len(cur) + len(groups) + 1 > 120 and cur:
            packs.append(cur)
            cur = []
        cur += [root] + groups
    if cur:
        packs.append(cur)
    bad = []
    for p in packs:
        bad += batch(p, wdir, 'wmo_all', size=len(p))
    wrong = [g for _, gs in names for g in gs if not os.path.exists(J(wdir, g.split('/')[-1])) or b'MOGP' not in dict(chunks(open(J(wdir, g.split('/')[-1]), 'rb').read()))]
    clash = [k for k, v in collections.Counter(n.split('/')[-1] for n, _ in names).items() if v > 1]
    log('groups', sum(len(g) for _, g in names), 'problems', len(bad), bad[:4], 'missing', len(wrong), wrong[:4], 'same file name twice', clash)
    m2n = sorted({x[:-4] + '.m2' if x.endswith(('.mdx', '.mdl')) else x for x in m2})
    bad = batch(m2n, J(W, 'm2'), 'm2', size=100)
    clash = [k for k, v in collections.Counter(n.split('/')[-1] for n in m2n).items() if v > 1]
    log('models', len(glob.glob(J(W, 'm2', '*.m2'))), 'of', len(m2n), 'problems', len(bad), bad[:4], 'same file name twice', len(clash), clash[:4])

elif STEP == 'rows':
    exec(open(r'D:\_zsdc\gil\rows.py', encoding='utf-8').read())

elif STEP == 'vmap':
    exec(open(r'D:\_zsdc\gil\vmap.py', encoding='utf-8').read())
