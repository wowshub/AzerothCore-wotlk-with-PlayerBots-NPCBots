# -*- coding: utf-8 -*-
"""GIL2A: cache files for the crow and door models (for a client without the retail data) and an offline open check."""
import io, os, sys, pickle, struct, subprocess, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
exec(open(r'D:\_zsdc\slim\collect.py', encoding='utf-8').read().split('def main():')[0].replace(
    "sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)", ''))
W = r'D:\_zsdc\gil\b1'
STAGE = J(W, 'stage')
CACHE = J(STAGE, REL, '2', 'strict')
INI = J(STAGE, 'Data', 'Retail', 'collect.ini')
os.makedirs(CACHE, exist_ok=True)
open(INI, 'w', newline='\n').write('mode=local\npath=D:/wow12/World of Warcraft69587\nproduct=wow\nregion=us\nbuild=%s\nlocale=2\n' % BUILD)
seeds = {1733731: 'm2', 310681: 'm2', 1733743: 'leaf'}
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
missing = [f for f in seen if raw(f) is None]
print('files', len(seen), 'unreadable', missing)
alias = open(J(W, 'out', 'clientroot', 'Data', 'Retail', 'aliases_maps.csv'), 'rb').read()
open(J(STAGE, 'Data', 'Retail', 'aliases_maps.csv'), 'wb').write(alias)
off = J(STAGE, 'Data', 'Retail', 'offline.ini')
open(off, 'w', newline='\n').write('mode=local\npath=D:/_zsdc/gil/no_such_folder\nproduct=wow\nregion=us\nbuild=%s\nlocale=2\naliases=aliases_maps.csv\n' % BUILD)
lst = J(W, 'verify.lst')
names = ['retail\\GilCrow\\GilCrow.m2', 'retail\\GilCrow\\GilCrowSkin.blp', 'retail\\GilDoor\\Worgen_Door_01.m2', 'retail\\GilCrow\\GilCrow00.skin', 'retail\\GilDoor\\Worgen_Door_0100.skin']
open(lst, 'w', newline='\n').write(''.join(n + '\n' for n in names))
out = J(W, 'converted')
os.makedirs(out, exist_ok=True)
r = subprocess.run([PROBE, off, '--batch', lst], env=dict(os.environ, PROBE_OUT=out), capture_output=True, text=True, errors='replace', cwd=J(STAGE, 'Data', 'Retail'), timeout=300)
print(r.stdout[-1500:], r.stderr[-300:])
for n in os.listdir(out):
    if n.lower().endswith('.m2'):
        b = open(J(out, n), 'rb').read()
        ntex, otex = struct.unpack_from('<II', b, 0x50)
        nanim = struct.unpack_from('<I', b, 0x1c)[0]
        tex = []
        for i in range(ntex):
            t, fl, ln, of = struct.unpack_from('<4I', b, otex + 16 * i)
            tex.append((t, b[of:of + ln].split(b'\0')[0].decode('latin1')))
        print(n, 'version', struct.unpack_from('<I', b, 4)[0], 'animations', nanim, 'textures', tex)
pickle.dump(sorted(seen), open(J(W, 'assets.pkl'), 'wb'))
