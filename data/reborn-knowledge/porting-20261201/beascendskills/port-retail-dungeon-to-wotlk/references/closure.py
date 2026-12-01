# -*- coding: utf-8 -*-
"""DUNG: collect every client file of map 2859 and report tiles, buildings, liquids, area ids and split groups."""
import io, os, sys, pickle, struct, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
exec(open(r'D:\_zsdc\slim\collect.py', encoding='utf-8').read().split('def main():')[0].replace(
    "sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)", ''))
W = r'D:\_zsdc\dung'
STAGE = J(W, 'stage')
CACHE = J(STAGE, REL, '2', 'strict')
INI = J(STAGE, 'Data', 'Retail', 'collect.ini')
os.makedirs(CACHE, exist_ok=True)
open(INI, 'w', newline='\n').write('mode=local\npath=D:/wow12/World of Warcraft69587\nproduct=wow\nregion=us\nbuild=%s\nlocale=2\n' % BUILD)
WDT = 6380645
fetch([WDT], 'wdt')
parts = {t: d for t, d in chunks(raw(WDT))}
flags = struct.unpack_from('<I', parts[b'DHPM'], 0)[0]
a = parts[b'DIAM']
tiles = [(i % 64, i // 64, struct.unpack_from('<8I', a, i * 32)) for i in range(4096) if struct.unpack_from('<I', a, i * 32)[0]]
print('flags', hex(flags), 'tiles', len(tiles), 'x', min(t[0] for t in tiles), max(t[0] for t in tiles), 'y', min(t[1] for t in tiles), max(t[1] for t in tiles))
seen = {WDT: 'leaf'}
wave = {}
for x, y, e in tiles:
    for f, k in zip(e, ('leaf', 'obj', 'leaf', 'tex', 'leaf', 'leaf', 'leaf', 'leaf')):
        if f and wave.get(f, 'leaf') == 'leaf':
            wave[f] = k
while wave:
    fetch(sorted(wave), 'lvl')
    seen.update(wave)
    nxt = {}
    for f, k in wave.items():
        b = raw(f)
        if b is None or k == 'leaf':
            continue
        for g, gk in refs(f, k, b):
            if g not in seen and nxt.get(g, 'leaf') == 'leaf':
                nxt[g] = gk
    wave = nxt
missing = [f for f in seen if raw(f) is None]
size = sum(os.path.getsize(path_of(f)) for f in seen if os.path.exists(path_of(f)))
kinds = collections.Counter(seen.values())
print('closure files', len(seen), dict(kinds), 'GB %.2f' % (size / 2 ** 30), 'unreadable', len(missing))
areas = collections.Counter()
liq = collections.Counter()
for x, y, e in tiles:
    for t, d in chunks(raw(e[0])):
        if t == b'KNCM':
            areas[struct.unpack_from('<I', d, 0x34)[0]] += 1
        if t == b'O2HM':
            for i in range(256):
                ofs, layers = struct.unpack_from('<II', d, i * 12)
                for k in range(layers):
                    liq['terrain %d' % struct.unpack_from('<H', d, ofs + k * 24)[0]] += 1
split, wl = [], collections.Counter()
for f, k in seen.items():
    if k != 'wmo':
        continue
    p = {t: d for t, d in chunks(raw(f))}
    n = struct.unpack_from('<I', p[b'DHOM'], 4)[0]
    for g in u32s(p.get(b'DIFG', b''))[:n]:
        b = raw(g) if g else None
        if not b:
            continue
        m = {t: d for t, d in chunks(b)}[b'PGOM']
        fl = struct.unpack_from('<I', m, 8)[0]
        if struct.unpack_from('<I', m, 60)[0] & 0xC0 and fl & 0x2000:
            split.append((f, g))
        gl = struct.unpack_from('<I', m, 52)[0]
        if gl:
            wl[gl] += 1
print('terrain area ids', dict(areas))
print('terrain liquids', dict(liq))
print('building group liquids', dict(wl))
print('indoor split groups', len(split), sorted({s[0] for s in split}))
pickle.dump(dict(seen=seen, tiles=tiles, areas=areas, liq=liq, wmoliq=wl, split=split, missing=missing), open(J(W, 'closure2859.pkl'), 'wb'))
