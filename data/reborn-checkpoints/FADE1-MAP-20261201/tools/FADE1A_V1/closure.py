# -*- coding: utf-8 -*-
"""Read only: every file Fading Island needs, where it comes from (our client, community patch, CoA client) and engine risks."""
exec(open(r'D:\_zsdc\fading\survey.py', encoding='utf-8').read().split("PACK = u'")[0])
PACK = u'D:\\game\\ascend\\coa新地图\\fading-island\\patch-ZZZZZB.MPQ'
pk = mpq(PACK)
coa_root = r'D:\game\ascend\coaWOW\coawowClinet20260925OFFICIAL\Data'
coa = sorted(((os.path.basename(p), mpq(p)) for p in glob.glob(coa_root + B + '*') if p.lower().endswith('.mpq') and os.path.isfile(p)), key=lambda x: (x[0].lower().startswith('patch'), x[0].lower()), reverse=True)
ROOT = r'C:\000ref\WarcraftXL试装_client\Data'
ours = [(p[len(ROOT) + 1:], mpq(p)) for p in sorted(glob.glob(ROOT + B + '*') + glob.glob(ROOT + B + 'enUS' + B + '*')) if p.lower().endswith('.mpq') and os.path.isfile(p)]


def rank(a):
    n = os.path.basename(a).lower()
    return (0 if a.lower().startswith('enus') else 1 if not n.startswith('patch') else 2, len(n.split('.')[0]) > 7, n)


ours.sort(key=lambda x: rank(x[0]), reverse=True)


def find(archives, name):
    nb = name.encode('latin1')
    for a, h in archives:
        if L.SFileHasFile(h, nb):
            return a, h
    return None, None


def source(name):
    if L.SFileHasFile(pk, name.encode('latin1')):
        return 'community', read(pk, name)
    a, h = find(coa, name)
    if a:
        return 'coa ' + a, read(h, name)
    return None, None


def chunks(d):
    i = 0
    while i + 8 <= len(d):
        n = struct.unpack_from('<I', d, i + 4)[0]
        yield d[i:i + 4], d[i + 8:i + 8 + n], i
        i += 8 + n


names_ = lambda c: [s.decode('latin-1') for s in c.split(b'\0') if s]
NAME = 'AzzarArchipelago'
base = B.join(['World', 'Maps', NAME, NAME])
wdt = source(base + '.wdt')[1]
mp = wdt.find(b'NIAM') + 8
tiles = [(k % 64, k // 64) for k in range(4096) if struct.unpack_from('<I', wdt, mp + k * 8)[0] & 1]
need, kind, who = collections.OrderedDict(), {}, {}


def want(n, k, by):
    n = n.replace('/', B)
    if n.lower().endswith(('.mdx', '.mdl')):
        n = n[:-4] + '.m2'
    if n and n.lower() not in need:
        need[n.lower()] = n
        kind[n.lower()] = k
        who[n.lower()] = by


want(base + '.wdt', 'map', 'map')
want(base + '.wdl', 'map', 'map')
for x, y in tiles:
    want(base + '_%d_%d.adt' % (x, y), 'map', 'map')
areas, liquids, scaled = collections.Counter(), collections.Counter(), collections.Counter()
groundfx = set()
res = {}
queue = list(need)
wmo_liquid = collections.Counter()
anti = collections.Counter()
while queue:
    key = queue.pop(0)
    n, k = need[key], kind[key]
    a, h = find(ours, n)
    have = a
    src_name, body = (None, None)
    if have:
        body = read(h, n)
    if k == 'map':
        src_name, body = source(n)
    else:
        src_name = source(n)[0]
        if not have:
            body = source(n)[1]
    res[key] = dict(name=n, kind=k, ours=have, src=src_name, size=len(body) if body else 0, by=who[key])
    if body is None:
        continue
    before = len(need)
    if n.lower().endswith('.adt'):
        for t, c, o in chunks(body):
            if t == b'KNCM':
                areas[struct.unpack_from('<I', c, 0x34)[0]] += 1
                nlayers = struct.unpack_from('<I', c, 0x0C)[0]
                ofs = struct.unpack_from('<I', c, 0x1C)[0]
                for i in range(nlayers):
                    eff = struct.unpack_from('<I', body, o + ofs + 8 + i * 16 + 12)[0]
                    if eff != 0xFFFFFFFF:
                        groundfx.add(eff)
            elif t == b'XDMM':
                [want(s, 'm2', n) for s in names_(c)]
            elif t == b'OMWM':
                [want(s, 'wmo', n) for s in names_(c)]
            elif t == b'XETM':
                for s in names_(c):
                    want(s, 'blp', n)
                    want(s[:-4] + '_s.blp', 'blp_spec', n)
            elif t == b'FDOM':
                for i in range(len(c) // 64):
                    flags, ds, ns, scale = struct.unpack_from('<4H', c, i * 64 + 56)
                    if scale not in (0, 1024):
                        scaled['flag4' if flags & 4 else 'noflag'] += 1
            elif t == b'O2HM':
                start = o + 8
                for i in range(256):
                    off, layers, attr = struct.unpack_from('<III', body, start + i * 12)
                    for j in range(layers):
                        liquids[struct.unpack_from('<H', body, start + off + j * 24)[0]] += 1
    elif n.lower().endswith('.wmo') and body[:4] == b'REVM':
        p = {}
        for t, c, o in chunks(body):
            p[t] = c
        if b'DHOM' in p:
            ng = struct.unpack_from('<I', p[b'DHOM'], 4)[0]
            for g in range(ng):
                want(n[:-4] + '_%03d.wmo' % g, 'wmogroup', n)
            [want(s, 'blp', n) for s in names_(p.get(b'XTOM', b'')) if s.lower().endswith('.blp')]
            [want(s, 'm2', n) for s in names_(p.get(b'NDOM', b''))]
            [want(s, 'm2', n) for s in names_(p.get(b'BSOM', b''))]
            c = sum(1 for s in names_(p.get(b'NGOM', b'')) if s.lower() == 'antiportal')
            if c:
                anti[n.lower(), 'ours' if have else 'new'] = c
        elif b'PGOM' in p:
            g = p[b'PGOM']
            liq = struct.unpack_from('<I', g, 0x34)[0]
            if liq:
                wmo_liquid[liq, struct.unpack_from('<I', g, 8)[0] & 0x1000 != 0] += 1
    elif n.lower().endswith('.m2') and body[:4] == b'MD20':
        res[key]['ver'] = struct.unpack_from('<I', body, 4)[0]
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
    elif n.lower().endswith('.m2'):
        res[key]['ver'] = body[:4]
    queue += list(need)[before:]
c = collections.Counter((v['kind'], 'ours' if v['ours'] and v['kind'] != 'map' else (v['src'].split()[0] if v['src'] else 'MISSING')) for v in res.values())
print('tiles', len(tiles), '| areas', dict(areas))
for key in sorted(c):
    print('  ', key, c[key])
imp = [v for v in res.values() if v['src'] and (v['kind'] == 'map' or not v['ours'])]
print('to import', len(imp), 'MB %.0f' % (sum(v['size'] for v in imp) / 1e6), collections.Counter(v['src'].split()[0] for v in imp))
print('liquid types ADT', dict(liquids), '| WMO group liquid', dict(wmo_liquid))
print('scaled WMO placements', dict(scaled), '| antiportal wmos', sum(anti.values()), len(anti), list(anti.items())[:6])
print('ground effect texture ids', len(groundfx), sorted(groundfx)[:8], max(groundfx or [0]))
bad = [v for v in res.values() if v['kind'] not in ('anim', 'blp_spec') and not v['ours'] and not v['src']]
print('missing everywhere', len(bad), collections.Counter(v['kind'] for v in bad))
for v in bad[:25]:
    print('     ', v['kind'], v['name'], '<-', v['by'].split(B)[-1])
odd = [(v['name'], v['ver'], v['ours']) for v in res.values() if v.get('ver') not in (None, 264)]
print('m2 not version 264:', len(odd), odd[:8])
pickle.dump(dict(res=res, tiles=tiles, areas=areas, liquids=liquids, wmo_liquid=wmo_liquid, groundfx=groundfx, anti=anti), open(r'D:\_zsdc\fading\closure.pkl', 'wb'))
