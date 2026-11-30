# -*- coding: utf-8 -*-
"""Check the block layout against the client's arithmetic, fetch the pictures, and compare their format with a stock
indoor minimap picture of this client. Reads only."""
import io, os, sys, struct, math, pickle, subprocess, collections
from PIL import Image

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
M = r'D:\_zsdc\forever\mm'
exec(open(os.path.join(M, 'tiles.py'), encoding='utf-8').read().split('table = db2.rows(')[0].replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", ''))
T = pickle.load(open(J(M, 'tiles.pkl'), 'rb'))
log = lambda v: math.log10(v) / math.log10(2.0)


def texels(size):
    p = 1 << max(0, int(math.ceil(log(size / 128.0 * 256.0))))
    return 32 if p < 32 else p if p < 256 else 256


bad = []
want = {}
for m, v in T.items():
    seen = collections.defaultdict(set)
    for g, a, b, fid in v['rows']:
        assert b >= 256, (m, g, a, b)
        seen[g].add((a, b - 256))
        want[m, g, a, b - 256] = fid
    for g, got in seen.items():
        r = v['groups'][g] if g < len(v['groups']) else None
        if r is None:
            bad.append((m, g, 'group out of range', v['ngroups']))
            continue
        nx, ny = math.ceil((r[4] - r[1]) / 128.0), math.ceil((r[5] - r[2]) / 128.0)
        if any(x >= nx or y >= ny for x, y in got):
            bad.append((m, g, sorted(got), (nx, ny)))
print('pictures wanted', len(want), 'distinct files', len(set(want.values())), 'layout mismatches', len(bad), bad[:8])
st = fetch(sorted(set(want.values())))
print('fetched', collections.Counter(st.values()))
formats, sizes, wrong = collections.Counter(), collections.Counter(), []
for (m, g, x, y), fid in sorted(want.items()):
    d = body(fid)
    if d is None:
        wrong.append((m, g, x, y, fid, 'missing'))
        continue
    assert d[:4] == b'BLP2', (fid, d[:4])
    comp, depth, atype, mips = d[8], d[9], d[10], d[11]
    w, h = struct.unpack_from('<II', d, 12)
    formats[comp, depth, atype, mips] += 1
    sizes[w, h] += 1
    r = T[m]['groups'][g]
    sx, sy = r[4] - r[1], r[5] - r[2]
    #   the client's picture size for this block: the first and last block share one size per axis
    exp = (texels(sx), texels(sy))
    nx, ny = math.ceil(sx / 128.0), math.ceil(sy / 128.0)
    if nx == 1 and ny == 1 and (w, h) != exp:
        wrong.append((m, g, fid, (w, h), 'client expects', exp, round(sx), round(sy)))
print('formats (compression, alpha bits, alpha type, mips)', formats)
print('sizes', sizes.most_common(12))
print('single-block size differences', len(wrong), wrong[:10])
# a stock indoor picture of this client, for the format
c = carriers_ = None
exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0].replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", ''))
BS = chr(92)
trs = carriers('textures' + BS + 'Minimap' + BS + 'md5translate.trs')
print('minimap list carriers', [a for a, _ in trs])
lines = trs[-1][1].decode('latin-1').split('\r\n')
stock = [l for l in lines if l.startswith('WMO' + BS) and '\t' in l]
print('stock WMO lines', len(stock), stock[:3])
for l in stock[:400:50]:
    k, n = l.split('\t')
    got = carriers('textures' + BS + 'Minimap' + BS + n)
    if got:
        d = got[-1][1]
        print('  stock', k.split(BS)[-1], d[:4], (d[8], d[9], d[10], d[11]), struct.unpack_from('<II', d, 12))
cave = [l for l in lines if 'cave' in l.lower() and ('\t' in l)][:3]
print(cave)
pickle.dump(want, open(J(M, 'want.pkl'), 'wb'))
