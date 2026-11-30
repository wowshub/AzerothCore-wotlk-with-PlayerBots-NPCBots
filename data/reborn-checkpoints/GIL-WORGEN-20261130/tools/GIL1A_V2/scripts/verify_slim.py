# -*- coding: utf-8 -*-
"""GIL slim cache: open every Gilneas tile, building and model with the engine while the retail installation is
unreachable, using only the files that will be shipped."""
import io, os, re, shutil, struct, subprocess, sys, pickle, time

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
W = r'D:\_zsdc\gil'
PROBE = r'D:\_zsdc\fx\build\Release\RetailAssetProbe.exe'
BUILD = 'c9fa1a64b0170829cc5c5c98c71025c3'
RET = J(W, 'stage', 'Data', 'Retail')
CACHE = J(RET, 'CdnCache', 'wow-' + BUILD, '2', 'strict')
CLIENT = u'C:\\000ref\\WarcraftXL试装_client'
C = pickle.load(open(J(W, 'closure654.pkl'), 'rb'))
assert not os.path.exists(r'D:\_zsdc\gil\no_such_folder')
alias = open(J(CLIENT, 'Data', 'Retail', 'aliases_maps.csv'), 'rb').read()
if b'782341;' not in alias:
    alias += b'\r\n782341;World\\Maps\\RetailGilneas\\RetailGilneas.wdt\r\n'
open(J(RET, 'aliases_maps.csv'), 'wb').write(alias)
ini = J(RET, 'offline.ini')
open(ini, 'w', newline='\n').write('mode=local\npath=D:/_zsdc/gil/no_such_folder\nproduct=wow\nregion=us\nbuild=%s\nlocale=2\naliases=aliases_maps.csv\n' % BUILD)
tiles = ['World/Maps/RetailGilneas/RetailGilneas.wdt'] + ['World/Maps/RetailGilneas/RetailGilneas_%d_%d.adt' % (x, y) for x, y, e in C['tiles']]
wmo, m2 = [], []
for fid, kind in sorted(C['seen'].items()):
    if kind == 'wmo':
        b = open(J(CACHE, 'id-%d.bin' % fid), 'rb').read()[16:]
        o, ids = 0, ()
        while o + 8 <= len(b):
            n = struct.unpack_from('<I', b, o + 4)[0]
            if b[o:o + 4] == b'DIFG':
                ids = struct.unpack_from('<%dI' % (n // 4), b, o + 8)
            o += 8 + n
        wmo.append(['retail/%d.wmo' % fid] + ['retail/%d_%03d.wmo' % (fid, i) for i, g in enumerate(ids) if g])
    elif kind == 'm2':
        m2.append('retail/%d.m2' % fid)
groups = [('tiles', tiles)]
cur = []
for g in wmo:
    if len(cur) + len(g) > 120 and cur:
        groups.append(('buildings', cur))
        cur = []
    cur = cur + g
groups.append(('buildings', cur))
groups += [('models', m2[i:i + 150]) for i in range(0, len(m2), 150)]
total = {}
bad = []
for tag, names in groups:
    lst = J(W, 'v_off.lst')
    open(lst, 'w', newline='\n').write(''.join(n + '\n' for n in names))
    r = subprocess.run([PROBE, ini, '--batch', lst], capture_output=True, cwd=RET, timeout=900)
    lines = r.stdout.decode('utf-8', 'replace').splitlines()
    ok = sum(1 for l in lines if l.startswith('ok '))
    fail = [l for l in lines if l.startswith('fail ')]
    if ok + len(fail) < len(names):
        fail.append('no answer for %d names in a %s batch (exit %s) %s' % (len(names) - ok - len(fail), tag, r.returncode, r.stderr.decode('utf-8', 'replace')[:200]))
    t = total.setdefault(tag, [0, 0])
    t[0] += ok
    t[1] += len(names)
    bad += fail
for tag, (ok, n) in total.items():
    print('%-10s opened offline %5d of %5d' % (tag, ok, n))
print('problems', len(bad))
for l in bad[:15]:
    print('   ', l[:220])
pickle.dump(dict(total=total, bad=bad), open(J(W, 'verify_slim.pkl'), 'wb'))
