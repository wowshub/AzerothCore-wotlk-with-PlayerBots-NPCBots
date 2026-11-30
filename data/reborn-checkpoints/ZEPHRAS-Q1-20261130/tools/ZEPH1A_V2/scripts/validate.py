# -*- coding: utf-8 -*-
"""ZEPH1: stage the files the retail install does not have as an overlay folder, then let the client's own
Retail reader (RetailAssetProbe, same conversion code) open the WDT, every tile, building, building group,
model, skin and texture of the closure. Converted tiles are dumped for later steps.

  python validate.py <name>
"""
import io, os, sys, struct, subprocess, pickle, shutil, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
W = r'D:\_zsdc\forever\work'
RAW, OVL, DUMP = J(W, 'raw'), J(W, 'overlay'), J(W, 'converted')
PROBE = r'D:\_zsdc\fx\build\Release\RetailAssetProbe.exe'
NAME = sys.argv[1]
C = pickle.load(open(J(W, NAME + '.closure.pkl'), 'rb'))
seen, state, WDT = C['seen'], C['state'], C['wdt']
for d in (OVL, DUMP):
    os.makedirs(d, exist_ok=True)
new = [f for f in seen if state[f][0] == 'new']
for f in new:
    shutil.copyfile(J(RAW, '%d.bin' % f), J(OVL, '%d.bin' % f))
print('overlay files', len(new))
open(J(W, 'check.ini'), 'w', newline='\n').write(open(J(W, 'retail.ini')).read() + 'overlay=overlay\n')


def body(f):
    try:
        return open(J(RAW, '%d.bin' % f), 'rb').read()
    except OSError:
        return None


def chunks(b):
    o = 0
    while o + 8 <= len(b):
        n = struct.unpack_from('<I', b, o + 4)[0]
        yield b[o:o + 4], b[o + 8:o + 8 + n]
        o += 8 + n


tiles = []
for t, d in chunks(body(WDT)):
    if t == b'DIAM':
        tiles = [(i % 64, i // 64) for i in range(4096) if struct.unpack_from('<I', d, i * 32)[0]]
names = ['retail/%d.wdt' % WDT] + ['retail/%d_%d_%d.adt' % (WDT, x, y) for x, y in tiles]
for f, k in seen.items():
    if k == 'wmo':
        b = body(f) or b''
        p = dict(chunks(b))
        names.append('retail/%d.wmo' % f)
        if b'DHOM' in p and b'DIFG' in p:
            n = struct.unpack_from('<I', p[b'DHOM'], 4)[0]
            g = struct.unpack_from('<%dI' % (len(p[b'DIFG']) // 4), p[b'DIFG'])[:n]
            names += ['retail/%d_%03d.wmo' % (f, i) for i, v in enumerate(g) if v]
for f, k in seen.items():
    if k == 'm2':
        names.append('retail/%d.m2' % f)
        b = body(f) or b''
        p = dict(chunks(b))
        if b'DIFS' in p or b'SFID' in p:
            sf = p.get(b'SFID', b'')
            md = p.get(b'MD21', b'')
            views = struct.unpack_from('<I', md, 0x44)[0] if len(md) > 0x48 else 1
            names += ['retail/%d%02d.skin' % (f, i) for i in range(min(views, 4, len(sf) // 4))]
blp = [f for f, k in seen.items() if k == 'leaf' and (body(f) or b'')[:4] == b'BLP2']
names += ['retail/%d.blp' % f for f in blp]
print('tiles', len(tiles), 'names', len(names), 'textures', len(blp))
lst = J(W, NAME + '.check.lst')
open(lst, 'w', newline='\n').write(''.join(n + '\n' for n in names))
env = dict(os.environ, PROBE_DUMP=DUMP)
r = subprocess.run([PROBE, 'check.ini', '--batch', lst], capture_output=True, cwd=W, timeout=3600, env=env)
out = r.stdout.decode('utf-8', 'replace').split('\n')
ok = [l for l in out if l.startswith('ok ')]
fail = [l.strip() for l in out if l.startswith('fail ')]
print('exit', r.returncode, 'ok', len(ok), 'fail', len(fail), 'stderr', r.stderr.decode('utf-8', 'replace')[-800:])
why = collections.Counter(l.split(': ', 1)[1] if ': ' in l else '' for l in fail)
for w, n in why.most_common():
    ex = [l.split()[1].rstrip(':') for l in fail if l.endswith(w)][:6]
    print(' %5d  %s  e.g. %s' % (n, w, ex))
pickle.dump(dict(names=names, fail=fail, tiles=tiles), open(J(W, NAME + '.check.pkl'), 'wb'))
