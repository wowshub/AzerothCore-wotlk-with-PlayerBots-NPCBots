# -*- coding: utf-8 -*-
"""ZEPH1 slim cache: the decoded retail files the isle still reads from the retail install (everything that is not
in the overlay), so a copied client works without D:\\wow12. Then proves it: the client reader, pointed at a
non-existent install, must open the whole map with only the overlay and this cache."""
import io, os, sys, struct, shutil, subprocess, pickle

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
F = r'D:\_zsdc\forever'
FW, OUT = J(F, 'work'), J(F, 'out')
PROBE = r'D:\_zsdc\fx\build\Release\RetailAssetProbe.exe'
BUILD = 'c9fa1a64b0170829cc5c5c98c71025c3'
STAGE = J(OUT, 'slim')
CACHE = J(STAGE, 'CdnCache', 'wow-' + BUILD, '2', 'strict')
C = pickle.load(open(J(FW, 'zephras.closure.pkl'), 'rb'))
shutil.rmtree(STAGE, ignore_errors=True)
os.makedirs(STAGE)
shutil.copytree(J(OUT, 'overlay'), J(STAGE, 'overlay'))
rest = sorted(f for f in C['seen'] if C['state'][f][0] != 'new')
ini = J(STAGE, 'collect.ini')
base = 'mode=local\npath=%s\nproduct=wow\nregion=us\nbuild=' + BUILD + '\nlocale=2\n'
open(ini, 'w', newline='\n').write(base % 'D:/wow12/World of Warcraft69587')
lst = J(STAGE, 'collect.lst')
open(lst, 'w', newline='\n').write(''.join('retail/%d.bin\n' % f for f in rest))
subprocess.run([PROBE, ini, '--batch', lst], capture_output=True, cwd=STAGE, timeout=3600)
have = {int(n[3:-4]) for n in os.listdir(CACHE) if n.startswith('id-') and n.endswith('.bin')}
lost = [f for f in rest if f not in have]
size = sum(os.path.getsize(J(CACHE, 'id-%d.bin' % f)) for f in have)
print('retail files needed', len(rest), 'cached', len(have), 'MB %.1f' % (size / 2 ** 20), 'unreadable', lost[:10], len(lost))
# proof: no install
off = J(STAGE, 'offline.ini')
open(off, 'w', newline='\n').write(base % 'D:/_zsdc/forever/no-such-install' + 'overlay=overlay\n')
names = open(J(OUT, 'check.lst')).read().split()
r = subprocess.run([PROBE, off, '--batch', J(OUT, 'check.lst')], capture_output=True, cwd=STAGE, timeout=3600)
lines = r.stdout.decode('utf-8', 'replace').split('\n')
ok = sum(x.startswith('ok ') for x in lines)
bad = [x.strip() for x in lines if x.startswith('fail ')]
print('without the retail install: names', len(names), 'ok', ok, 'fail', len(bad), bad[:6])
pickle.dump(dict(files=sorted(have), lost=lost, ok=ok, fail=bad), open(J(OUT, 'slim.pkl'), 'wb'))
