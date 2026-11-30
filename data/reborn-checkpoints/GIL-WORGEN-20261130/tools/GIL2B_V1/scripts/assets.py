# -*- coding: utf-8 -*-
"""GIL2B: slim cache files for the King Genn model (for a client without the retail data) and an offline open + texture check."""
import io, os, sys, pickle, struct, subprocess, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
exec(open(r'D:\_zsdc\slim\collect.py', encoding='utf-8').read().split('def main():')[0].replace(
    "sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)", ''))
W = r'D:\_zsdc\gil\b2'
PROBE2 = os.path.join('D:' + os.sep, '_zsdc', 'home64f', 'w', 'build-x64', 'Release', 'RetailAssetProbe.exe')
STAGE = J(W, 'stage')
CACHE = J(STAGE, REL, '2', 'strict')
INI = J(STAGE, 'Data', 'Retail', 'collect.ini')
os.makedirs(CACHE, exist_ok=True)
open(INI, 'w', newline='\n').write('mode=local\npath=D:/wow12/World of Warcraft69587\nproduct=wow\nregion=us\nbuild=%s\nlocale=2\n' % BUILD)
seeds = {1246857: 'm2', 1246792: 'leaf'}
fetch(sorted(seeds), 'lvl')
seen = dict(seeds)
wave = dict(seeds)
while wave:
    nxt = {}
    for f, k in wave.items():
        b = raw(f)
        if b is None or k == 'leaf':
            continue
        for g, gk in refs(f, k, b):
            if g not in seen:
                nxt[g] = gk
    if nxt:
        fetch(sorted(nxt), 'lvl')
    seen.update(nxt)
    wave = nxt
print('files', len(seen), 'unreadable', [f for f in seen if raw(f) is None])
alias = open(J(W, 'out', 'clientroot', 'Data', 'Retail', 'aliases_maps.csv'), 'rb').read()
open(J(STAGE, 'Data', 'Retail', 'aliases_maps.csv'), 'wb').write(alias)
off = J(STAGE, 'Data', 'Retail', 'offline.ini')
open(off, 'w', newline='\n').write('mode=local\npath=D:/_zsdc/gil/no_such_folder\nproduct=wow\nregion=us\nbuild=%s\nlocale=2\naliases=aliases_maps.csv\n' % BUILD)
lst = J(W, 'verify.lst')
names = ['retail/GilGenn/GilGenn.m2', 'retail/GilGenn/GilGennSkin.blp', 'retail/GilGenn/GilGenn00.skin']
open(lst, 'w', newline='\n').write(''.join(n + '\n' for n in names))
out = J(W, 'converted')
os.makedirs(out, exist_ok=True)
r = subprocess.run([PROBE2, off, '--batch', lst], env=dict(os.environ, PROBE_OUT=out), capture_output=True, text=True, errors='replace', cwd=J(STAGE, 'Data', 'Retail'), timeout=300)
print(r.stdout[-2000:])
got = [J(dp, x) for dp, _, fs in os.walk(out) for x in fs]
print('converted', [(os.path.basename(x), os.path.getsize(x)) for x in got])
for x in got:
    b = open(x, 'rb').read()
    if b[:4] == b'MD20':
        nt, ot = struct.unpack_from('<II', b, 0x50)
        for i in range(nt):
            typ, flags, ln, off_ = struct.unpack_from('<4I', b, ot + 16 * i)
            print('  texture', i, 'type', typ, b[off_:off_ + ln].split(b'\0')[0].decode('latin1') if ln else '')
        nv, ov = struct.unpack_from('<II', b, 0x3C)
        vs = [struct.unpack_from('<3f', b, ov + 48 * i) for i in range(nv)]
        print('  version', struct.unpack_from('<I', b, 4)[0], 'vertices', nv, 'height', round(max(v[2] for v in vs), 2))
        na, = struct.unpack_from('<I', b, 0x1C)
        print('  animations', na)
pickle.dump(sorted(seen), open(J(W, 'assets.pkl'), 'wb'))
