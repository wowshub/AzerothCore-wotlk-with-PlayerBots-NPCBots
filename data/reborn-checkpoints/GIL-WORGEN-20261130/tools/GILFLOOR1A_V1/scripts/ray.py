# -*- coding: utf-8 -*-
"""Read only: vertical ray through the source building at the user's spot - every surface with its material flags and BSP use."""
import io, sys, math, struct, collections
sys.stdout.reconfigure(encoding='utf-8')

J = None


def chunks(x):
    k = 0
    while k + 8 <= len(x):
        n = struct.unpack_from('<I', x, k + 4)[0]
        yield x[k:k + 4][::-1], x[k + 8:k + 8 + n]
        k += 8 + n


pts = [(-2.5, 5.4)]
for dx, dy in ((4, 0), (-4, 0), (0, 4), (0, -4), (12, 0), (0, 12), (-12, 0), (0, -12)):
    pts.append((-2.5 + dx, 5.4 + dy))
for g in (1, 2):
    x = open(r'D:\_zsdc\gil\m\wmo\304162_%03d.wmo' % g, 'rb').read()
    mogp = dict(chunks(x))[b'MOGP']
    sub = dict(chunks(mogp[68:]))
    mopy, movi, movt = sub[b'MOPY'], sub[b'MOVI'], sub[b'MOVT']
    V3 = [struct.unpack_from('<3f', movt, 12 * i) for i in range(len(movt) // 12)]
    I = struct.unpack('<%dH' % (len(movi) // 2), movi)
    bsp = set(struct.unpack('<%dH' % (len(sub.get(b'MOBR', b'')) // 2), sub.get(b'MOBR', b'')))
    batches = struct.unpack_from('<I', mogp, 44)[0]
    print('group', g, 'triangles', len(I) // 3, 'vertices', len(V3), 'max index', max(I), '| in BSP', len(bsp))
    for n, (px, py) in enumerate(pts):
        hits = []
        for t in range(len(I) // 3):
            a, b, c = V3[I[3 * t]], V3[I[3 * t + 1]], V3[I[3 * t + 2]]
            den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(den) < 1e-9:
                continue
            u = ((b[1] - c[1]) * (px - c[0]) + (c[0] - b[0]) * (py - c[1])) / den
            v = ((c[1] - a[1]) * (px - c[0]) + (a[0] - c[0]) * (py - c[1])) / den
            if u >= -1e-5 and v >= -1e-5 and u + v <= 1 + 1e-5:
                z = u * a[2] + v * b[2] + (1 - u - v) * c[2]
                if -5 < z < 40:
                    hits.append((round(z, 1), hex(mopy[2 * t]), mopy[2 * t + 1], t in bsp))
        if n == 0 or any(abs(h[0] - 9.8) < 3 for h in hits):
            print('  point', n, (px, py), sorted(set(hits))[:14])
