# -*- coding: utf-8 -*-
"""Turtle map (3.3.5 format): every file it needs, where each is found, and the source table rows. Read only."""
import ctypes, glob, io, os, sys, struct, pickle, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("def carriers(")[0].replace(
    "sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", ''))
L.SFileHasFile.argtypes = [P, ctypes.c_char_p]
L.SFileHasFile.restype = ctypes.c_bool
DCDIR = r'D:\000rebornWOW\000rebornRef\000wow255\OneDrive_2026-10-14\Release 0.2'
dc = []
for n in '456789ABCDEF':
    h = P(); p = os.path.join(DCDIR, 'patch-%s.MPQ' % n)
    assert L.SFileOpenArchive(p, 0, 0x100, ctypes.byref(h)), p
    dc.append(('patch-' + n, h, p))
dc.reverse()                                    # later letters win


def ours(name):
    for a, h, p in arch:
        if (h is None and os.path.isfile(os.path.join(p, name))) or (h is not None and L.SFileHasFile(h, name.encode('utf-8'))):
            return a
    return None


def src(name):
    for a, h, p in dc:
        d = read(h, p, name)
        if d is not None:
            return a, d
    return None, None


def chunks(d):
    i = 0
    while i + 8 <= len(d):
        n = struct.unpack_from('<I', d, i + 4)[0]
        yield d[i:i + 4], d[i + 8:i + 8 + n]
        i += 8 + n


names = lambda c: [s.decode('latin-1') for s in c.split(b'\0') if s]
NAME, MID = sys.argv[1], int(sys.argv[2])
tiles = {}
for y in range(64):
    for x in range(64):
        n = B.join(['World', 'Maps', NAME, '%s_%d_%d.adt' % (NAME, x, y)])
        if any(L.SFileHasFile(h, n.encode()) for _, h, _ in dc):
            tiles[x, y] = src(n)
need, kind, who = collections.OrderedDict(), {}, {}


def want(n, k, by):
    n = n.replace('/', B)
    if n.lower().endswith(('.mdx', '.mdl')):
        n = n[:-4] + '.m2'
    if n.lower() not in need:
        need[n.lower()] = n; kind[n.lower()] = k; who[n.lower()] = by


areas = collections.Counter(); water = 0
for ext in ('wdt', 'wdl'):
    want(B.join(['World', 'Maps', NAME, '%s.%s' % (NAME, ext)]), 'map', 'map')
for (x, y), (a, d) in tiles.items():
    want(B.join(['World', 'Maps', NAME, '%s_%d_%d.adt' % (NAME, x, y)]), 'map', 'map')
    for t, c in chunks(d):
        if t == b'KNCM':
            areas[struct.unpack_from('<I', c, 0x34)[0]] += 1
        elif t == b'XDMM':
            [want(s, 'm2', (x, y)) for s in names(c)]
        elif t == b'OMWM':
            [want(s, 'wmo', (x, y)) for s in names(c)]
        elif t == b'XETM':
            for s in names(c):
                want(s, 'blp', (x, y))
        elif t == b'O2HM':
            water += 1
res = {}
queue = list(need)
while queue:
    key = queue.pop(0)
    n = need[key]; k = kind[key]
    have = ours(n)
    a, d = src(n)
    res[key] = dict(name=n, kind=k, ours=have, dc=a, size=len(d) if d else 0, by=who[key])
    body = d if have is None else None
    if body is None and have is not None:
        for aa, h, p in reversed(arch) if False else [t for t in arch if t[0] == have]:
            body = read(h, p, n)
    if body is None:
        continue
    before = len(need)
    if k == 'wmo' and body[:4] == b'REVM':
        p = {t: c for t, c in chunks(body)}
        if b'DHOM' in p:
            ng = struct.unpack_from('<I', p[b'DHOM'], 4)[0]
            for g in range(ng):
                want(n[:-4] + '_%03d.wmo' % g, 'wmogroup', n)
            [want(s, 'blp', n) for s in names(p.get(b'XTOM', b'')) if s.lower().endswith('.blp')]
            [want(s, 'm2', n) for s in names(p.get(b'NDOM', b''))]
            [want(s, 'm2', n) for s in names(p.get(b'BSOM', b''))]
    elif k == 'm2' and body[:4] == b'MD20':
        ver = struct.unpack_from('<I', body, 4)[0]
        res[key]['ver'] = ver
        views = struct.unpack_from('<I', body, 0x44)[0]
        for v in range(views):
            want(n[:-3] + '%02d.skin' % v, 'skin', n)
        cnt, ofs = struct.unpack_from('<II', body, 0x50)
        for i in range(cnt):
            tt, fl, ln, on = struct.unpack_from('<4I', body, ofs + i * 16)
            if tt == 0 and ln > 1:
                want(body[on:on + ln - 1].decode('latin-1'), 'blp', n)
        ns, so = struct.unpack_from('<II', body, 0x1C)
        for i in range(ns):
            sid, sub = struct.unpack_from('<HH', body, so + i * 64)
            flags = struct.unpack_from('<I', body, so + i * 64 + 12)[0]
            if not flags & 0x130:
                want(n[:-3] + '%04d-%02d.anim' % (sid, sub), 'anim', n)
    queue += list(need)[before:]
c = collections.Counter((v['kind'], 'ours' if v['ours'] else ('dc' if v['dc'] else 'MISSING')) for v in res.values())
print('tiles', len(tiles), 'areas', dict(areas), 'water chunks', water)
for k in sorted(c):
    print('  ', k, c[k])
imp = [v for v in res.values() if v['dc'] and not v['ours']]
print('to import', len(imp), 'MB %.1f' % (sum(v['size'] for v in imp) / 1048576), collections.Counter(v['dc'] for v in imp))
for v in res.values():
    if not v['ours'] and not v['dc'] and v['kind'] != 'anim':
        print('  missing', v['kind'], v['name'], 'used by', v['by'])
    if v.get('ver') not in (None, 264):
        print('  m2 version', hex(v['ver']), v['name'], 'ours' if v['ours'] else v['dc'])
    if v['kind'] == 'map' and v['ours']:
        print('  map file already in client', v['name'], v['ours'])
pickle.dump(dict(res=res, tiles=sorted(tiles), areas=areas), open(r'D:\_zsdc\tw\closure%d.pkl' % MID, 'wb'))
