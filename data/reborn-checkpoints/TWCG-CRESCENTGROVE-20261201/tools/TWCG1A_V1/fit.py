import io, os, sys, struct, collections, statistics
sys.path.insert(0, sys.argv[1]); from tsql import table
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
D = sys.argv[2] + '/'
M = r'D:\_vm\tw\ext\maps'
def height(mid, X, Y):
    p = os.path.join(M, '%03d%02d%02d.map' % (mid, int(32 - X / 533.33333), int(32 - Y / 533.33333)))
    if not os.path.exists(p): return None
    d = open(p, 'rb').read(); off = struct.unpack_from('<I', d, 20)[0]
    _, fl, lo, hi = struct.unpack_from('<4sIff', d, off)
    if fl & 1: return lo
    fx = 128 * (32 - X / 533.33333); fy = 128 * (32 - Y / 533.33333); i, j = int(fx) & 127, int(fy) & 127
    if fl & 6:
        t, s, mx = ('H', 2, 65535.0) if fl & 2 else ('B', 1, 255.0)
        return lo + struct.unpack_from('<' + t, d, off + 16 + (i * 129 + j) * s)[0] * (hi - lo) / mx
    return struct.unpack_from('<f', d, off + 16 + (i * 129 + j) * 4)[0]
_, cr = table(D + 'tw_world_creature.sql', 'creature')
diff = []
for r in cr:
    if r['map'] == 802:
        h = height(802, r['position_x'], r['position_y'])
        diff.append(None if h is None else r['position_z'] - h)
ok = [d for d in diff if d is not None]
print('spawns', len(diff), 'with terrain', len(ok), 'median diff %.2f' % statistics.median(ok))
print('within 1.5 yd', sum(abs(d) <= 1.5 for d in ok), 'within 4', sum(abs(d) <= 4 for d in ok), 'below by >4', sum(d < -4 for d in ok), 'above by >4', sum(d > 4 for d in ok))
for n, X, Y, Z in (('arrival', 579.13, 90.7, 276.11), ('exit trigger', 585.62, 96.658, 275.854)):
    print(n, 'terrain', round(height(802, X, Y), 2), 'turtle', Z)
