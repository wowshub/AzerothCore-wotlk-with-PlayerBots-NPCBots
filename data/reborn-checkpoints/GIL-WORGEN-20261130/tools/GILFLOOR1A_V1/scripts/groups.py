# -*- coding: utf-8 -*-
"""Read only: the cathedral building (304162) - groups in the source files against groups in the server collision model."""
import io, os, sys, math, struct, glob, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
J = os.path.join
exec(open(r'D:\_zsdc\gil\gate2\cross.py', encoding='utf-8').read().split("if __name__ == '__main__':")[0].replace(
    "sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", ''))
P = (-1590.99, 1518.62, 29.24)
NAME = '304162.wmo'
place = [s for s in spawns() if s[4] == NAME]
print('placements', len(place), [(p[0], p[1], p[2]) for p in place])
pos, rot, scale, box, _ = place[0]
M = matrix(rot)
w = (MID - P[0], MID - P[1], P[2])
d = [(w[i] - pos[i]) / scale for i in range(3)]
local = [sum(M[k][i] * d[k] for k in range(3)) for i in range(3)]
print('point in model space', [round(v, 1) for v in local], 'scale', scale)
# server model: group bounds and triangle counts
b = open(J(V, NAME + '.vmo'), 'rb').read()
o = 8 + 12
count, o = struct.unpack_from('<I', b, o + 4)[0], o + 8
server = []


def bih(o):
    o += 24
    n = struct.unpack_from('<I', b, o)[0]
    o += 4 + 4 * n
    m = struct.unpack_from('<I', b, o)[0]
    return o + 4 + 4 * m


for g in range(count):
    lo = struct.unpack_from('<3f', b, o)
    hi = struct.unpack_from('<3f', b, o + 12)
    flags, gid = struct.unpack_from('<II', b, o + 24)
    o += 32
    nv = struct.unpack_from('<I', b, o + 8)[0]
    o += 12 + 12 * nv
    nt = 0
    if nv:
        nt = struct.unpack_from('<I', b, o + 8)[0]
        o += 12 + 12 * nt
        o = bih(o + 4)
        sz = struct.unpack_from('<I', b, o + 4)[0]
        o += 8
        if sz > 0:
            tx, ty = struct.unpack_from('<II', b, o)
            o += 8 + 16
            o += (4 * (tx + 1) * (ty + 1) + tx * ty) if tx and ty else 4
    server.append((lo, hi, flags, gid, nv, nt))
print('server groups', len(server), 'with triangles', sum(1 for s in server if s[5]))
inside = lambda lo, hi, m=1.0: all(lo[i] - m <= local[i] <= hi[i] + m for i in range(3))
print('server groups containing the point:', [(i, s[2], s[4], s[5]) for i, s in enumerate(server) if inside(s[0], s[1])])
# source files used for the collision build
roots = glob.glob(r'D:\_zsdc\gil\**\304162.wmo', recursive=True) + glob.glob(r'D:\_zsdc\gil\**\*304162.wmo', recursive=True)
print('source roots', roots[:6])


def chunks(x):
    k = 0
    while k + 8 <= len(x):
        n = struct.unpack_from('<I', x, k + 4)[0]
        yield x[k:k + 4][::-1], x[k + 8:k + 8 + n]
        k += 8 + n


for root in sorted(set(roots))[:4]:
    d_ = open(root, 'rb').read()
    ch = dict(chunks(d_))
    if b'MOHD' not in ch:
        print(root, 'no MOHD', list(ch)[:6])
        continue
    ng = struct.unpack_from('<I', ch[b'MOHD'], 4)[0]
    info = ch.get(b'MOGI', b'')
    files = [f for f in glob.glob(root[:-4] + '_*.wmo')]
    print(root, 'groups', ng, 'group files', len(files), 'chunks', list(ch))
    hits = []
    for g in range(len(info) // 32):
        flags = struct.unpack_from('<I', info, 32 * g)[0]
        lo = struct.unpack_from('<3f', info, 32 * g + 4)
        hi = struct.unpack_from('<3f', info, 32 * g + 16)
        if inside(lo, hi):
            hits.append((g, flags))
    print('  source groups containing the point:', [(g, hex(f)) for g, f in hits])
    for g, f in hits[:8]:
        gp = '%s_%03d.wmo' % (root[:-4], g)
        if not os.path.exists(gp):
            print('   group', g, 'file missing')
            continue
        x = open(gp, 'rb').read()
        top = dict(chunks(x))
        mogp = top.get(b'MOGP', b'')
        sub_ = dict(chunks(mogp[68:])) if mogp else {}
        info_ = {k.decode('latin1'): len(v) for k, v in sub_.items()}
        mopy = sub_.get(b'MOPY') or sub_.get(b'MPY2') or b''
        step = 2 if b'MOPY' in sub_ else 4
        fl = collections.Counter(mopy[i] for i in range(0, len(mopy), step))
        print('   group', g, 'flags', hex(struct.unpack_from('<I', mogp, 8)[0]), 'size', len(x), 'chunks', info_, 'triangle flags', fl.most_common(6))
    sg = [(i, s[4], s[5]) for i, s in enumerate(server)]
    print('  server triangle counts for those groups:', [(g, sg[g][1], sg[g][2]) for g, f in hits[:8] if g < len(sg)])
