# -*- coding: utf-8 -*-
"""With the user's own ini (packbuild included) plus the fixed overlay, the engine must hand the client occluder groups
that produce no horizon line."""
import io, os, sys, struct, pickle, shutil, subprocess, glob
import numpy as np

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
exec(open(r'D:\_zsdc\dung\antifix.py', encoding='utf-8').read().split("parts = lambda b")[0].split("setup()\n")[0].split("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)", 1)[1])
src = open(r'D:\_zsdc\dung\antifix.py', encoding='utf-8').read()
exec(src[src.index('def walk'):src.index('parts = lambda b')])
J = os.path.join
D = r'D:\_zsdc\dung'
V = J(D, 'occcheck')
P = pickle.load(open(J(D, 'occfix.pkl'), 'rb'))
shutil.rmtree(V, ignore_errors=True)
for d in ('overlay', 'dump'):
    os.makedirs(J(V, d))
for f in os.listdir(LIVE):
    shutil.copyfile(J(LIVE, f), J(V, 'overlay', f))
for f in os.listdir(OUT):
    shutil.copyfile(J(OUT, f), J(V, 'overlay', f))
# which building and group index names each fixed file
caches = [lambda i: J(V, 'overlay', '%d.bin' % i)]
want = set(P['done'])
where = {}
cached = raw
roots = set()
for f in os.listdir(J(V, 'overlay')):
    roots.add(int(f[:-4]))
for f in os.listdir(CACHE):
    if f.startswith('id-'):
        roots.add(int(f[3:-4]))
for r in roots:
    p = J(V, 'overlay', '%d.bin' % r)
    b = open(p, 'rb').read() if os.path.exists(p) else cached(r)
    if not b or b[12:16] != b'DHOM':
        continue
    c = {t: d for t, d in chunks(b)}
    if b'DIFG' not in c:
        continue
    ids = struct.unpack_from('<%dI' % (len(c[b'DIFG']) // 4), c[b'DIFG'])
    n = struct.unpack_from('<I', c[b'DHOM'], 4)[0]
    for i, g in enumerate(ids[:n]):
        if g in want:
            where[g] = (r, i)
print('fixed groups', len(want), 'named by a building', len(where))
ini = open(u'C:\\000ref\\WarcraftXL试装_client\\Data\\Retail\\RetailCasc.ini', encoding='utf-8', errors='replace').read()
lines = [l for l in ini.splitlines() if l.strip() and not l.lstrip().startswith(';') and l.split('=')[0] not in ('overlay', 'aliases')]
lines += ['overlay=%s' % J(V, 'overlay').replace(chr(92), '/'), 'aliases=aliases_maps.csv']
open(J(V, 'probe.ini'), 'w', newline='\n').write('\n'.join(lines) + '\n')
shutil.copyfile(u'C:\\000ref\\WarcraftXL试装_client\\Data\\Retail\\aliases_maps.csv', J(V, 'aliases_maps.csv'))
names = ['retail/%d.wmo' % g for g in sorted(where)]
open(J(V, 'list.txt'), 'w', newline='\n').write(''.join(n + '\n' for n in names))
res = subprocess.run([PROBE, J(V, 'probe.ini'), '--batch', J(V, 'list.txt')], capture_output=True, cwd=V, env=dict(os.environ, PROBE_DUMP=J(V, 'dump')), timeout=900)
lines = res.stdout.decode('utf-8', 'replace').splitlines()
print('engine opened', sum(l.startswith('ok ') for l in lines), 'of', len(names), [l for l in lines if not l.startswith('ok ')][:3], res.stderr.decode('utf-8', 'replace')[:300])
total = checked = 0
for f in glob.glob(J(V, 'dump', '*.wmo')):
    res_ = occluders(open(f, 'rb').read())
    if res_ is None:
        continue          # a building root, dumped along with its group
    count = res_[0]
    total += count
    checked += 1
print('converted groups checked', checked, '| horizon lines the client would build', total)
assert checked == len(names) == len(want) and total == 0
