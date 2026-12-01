# -*- coding: utf-8 -*-
"""Read only: occluder ("antiportal") groups in the buildings placed on retail maps we ported. python antip.py <wdt>..."""
import io, os, sys, struct, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
exec(open(r'D:\_zsdc\slim\collect.py', encoding='utf-8').read().split('def main():')[0].replace(
    "sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)", ''))
LIVE = u'C:\\000ref\\WarcraftXL试装_client\\Data\\Retail\\TwoFormsTables'
cached = raw


def read(fid):
    p = os.path.join(LIVE, '%d.bin' % fid)
    return open(p, 'rb').read() if os.path.exists(p) else cached(fid)


parts = lambda b: {t: d for t, d in chunks(b)}
for wdt in map(int, sys.argv[1:]):
    w = read(wdt)
    if not w:
        print('wdt', wdt, 'not readable here')
        continue
    a = parts(w)[b'DIAM']
    place, unread = {}, 0
    for i in range(4096):
        e = struct.unpack_from('<8I', a, i * 32)
        if not e[1]:
            continue
        b = read(e[1])
        if not b:
            unread += 1
            continue
        for t, d in chunks(b):
            if t == b'FDOM':
                for k in range(len(d) // 64):
                    fid, uid = struct.unpack_from('<2I', d, k * 64)
                    place[uid] = fid
    use = collections.Counter(place.values())
    names, hit, other = collections.Counter(), {}, 0
    bats = collections.Counter()
    for fid in use:
        root = read(fid)
        if not root:
            other += 1
            continue
        c = parts(root)
        n = struct.unpack_from('<I', c[b'DHOM'], 4)[0]
        mogn = c.get(b'NGOM', b'')
        for g in struct.unpack_from('<%dI' % n, c[b'DIFG']):
            gb = read(g)
            if not gb:
                continue
            m = parts(gb)[b'PGOM']
            o, fl = struct.unpack_from('<I', m, 0)[0], struct.unpack_from('<I', m, 8)[0]
            nm = mogn[o:mogn.find(b'\0', o)].decode('latin1') if o < len(mogn) else ''
            if fl & 0x4000000 or 'antiportal' in nm.lower():
                names[nm, bool(fl & 0x4000000)] += 1
                sub = {}
                for t, d in chunks(m, 68):
                    sub.setdefault(t[::-1], d)
                bats[len(sub.get(b'MOBA', b'')) // 24, len(sub.get(b'MOVT', b'')) // 12 > 0, b'MOBN' in sub] += 1
                hit.setdefault(fid, []).append(g)
    print('wdt', wdt, 'buildings', len(use), 'placements', len(place), '| tiles unreadable', unread, 'roots unreadable', other)
    print('   with occluder groups: buildings', len(hit), 'groups', sum(map(len, hit.values())), 'placements', sum(use[f] for f in hit))
    print('   (name, flag 0x4000000):', dict(names))
    print('   (draw batches, has vertices, has collision tree):', dict(bats))
