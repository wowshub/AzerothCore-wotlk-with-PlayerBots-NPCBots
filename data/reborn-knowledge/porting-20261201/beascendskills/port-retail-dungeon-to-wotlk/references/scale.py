# -*- coding: utf-8 -*-
"""DUNG1A V2: 3.3.5 ignores the size of a placed building. Make a resized copy of every (building, size) pair the
dungeon uses, under new file ids in the overlay folder, and point the tiles' placements at the copies."""
import io, os, sys, struct, pickle, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
exec(open(r'D:\_zsdc\slim\collect.py', encoding='utf-8').read().split('def main():')[0].replace(
    "sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)", ''))
W = r'D:\_zsdc\dung'
STAGE = J(W, 'stage')
CACHE = J(STAGE, REL, '2', 'strict')
OUT = J(W, 'scaled')                      # becomes TwoFormsTables files
C = pickle.load(open(J(W, 'closure2859.pkl'), 'rb'))
FIRST = 91000000


def walk(b, start=0):
    o = start
    while o + 8 <= len(b):
        n = struct.unpack_from('<I', b, o + 4)[0]
        yield bytes(b[o:o + 4]), o + 8, n
        o += 8 + n


def mul(b, off, count, s):
    v = struct.unpack_from('<%df' % count, b, off)
    struct.pack_into('<%df' % count, b, off, *[x * s for x in v])


def scale_root(b, s, groups):
    b = bytearray(b)
    done = set()
    for tag, o, n in walk(b):
        t = tag[::-1]
        done.add(t)
        if t == b'MOHD':
            mul(b, o + 36, 6, s)
        elif t == b'MOGI':
            for i in range(n // 32):
                mul(b, o + i * 32 + 4, 6, s)
        elif t in (b'MOPV', b'MOVV'):
            mul(b, o, n // 4, s)
        elif t == b'MOPT':
            for i in range(n // 20):
                mul(b, o + i * 20 + 16, 1, s)
        elif t == b'MOLT':
            for i in range(n // 48):
                mul(b, o + i * 48 + 8, 3, s)
                mul(b, o + i * 48 + 40, 2, s)
        elif t == b'MODD':
            for i in range(n // 40):
                mul(b, o + i * 40 + 4, 3, s)
                mul(b, o + i * 40 + 32, 1, s)
        elif t == b'MFOG':
            for i in range(n // 48):
                mul(b, o + i * 48 + 4, 5, s)
        elif t == b'MCVP':
            for i in range(n // 16):
                mul(b, o + i * 16 + 12, 1, s)
        elif t == b'GFID':
            for i, g in enumerate(groups):
                struct.pack_into('<I', b, o + 4 * i, g)
        elif t == b'MOVB':
            raise SystemExit('unexpected visible-block chunk')
    assert {b'MOHD', b'MOGI', b'GFID'} <= done
    return bytes(b)


def scale_group(b, s):
    b = bytearray(b)
    found = 0
    for tag, o, n in walk(b):
        if tag[::-1] != b'MOGP':
            continue
        found += 1
        mul(b, o + 12, 6, s)
        for sub, so, sn in walk(b[:o + n], o + 68):
            t = sub[::-1]
            if t == b'MOVT':
                mul(b, so, sn // 4, s)
            elif t == b'MOBN':
                for i in range(sn // 16):
                    mul(b, so + i * 16 + 12, 1, s)
            elif t == b'MOBA':
                for i in range(sn // 24):
                    at = so + i * 24
                    if b[at + 22] & 0x2:          # wide material id lives in the box bytes; the engine rebuilds that box
                        continue
                    v = struct.unpack_from('<6h', b, at)
                    w = [max(-32768, min(32767, int(x * s) + (-1 if k < 3 else 1))) for k, x in enumerate(v)]
                    struct.pack_into('<6h', b, at, *w)
            elif t == b'MLIQ':
                raise SystemExit('scaled building with liquid')
    assert found == 1
    return bytes(b)


parts = lambda b: {t: d for t, d in chunks(b)}
need = {}
inst = 0
for x, y, e in C['tiles']:
    for t, d in chunks(raw(e[1])):
        if t == b'FDOM':
            for i in range(len(d) // 64):
                fid = struct.unpack_from('<I', d, i * 64)[0]
                flags, _, _, sc = struct.unpack_from('<4H', d, i * 64 + 56)
                if flags & 4 and sc != 1024:
                    assert flags & 8
                    key = (fid, round(sc / 1024, 2))
                    need.setdefault(key, None)
                    inst += 1
print('scaled placements (with repeats across tiles)', inst, 'distinct building+size', len(need))
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    os.remove(J(OUT, f))
nxt = FIRST
size = 0
for key in sorted(need):
    fid, s = key
    root = raw(fid)
    c = parts(root)
    n = struct.unpack_from('<I', c[b'DHOM'], 4)[0]
    groups = u32s(c[b'DIFG'])[:n]
    new_root = nxt
    new_groups = []
    nxt += 1
    for g in groups:
        assert g and raw(g)
        data = scale_group(raw(g), s)
        open(J(OUT, '%d.bin' % nxt), 'wb').write(data)
        size += len(data)
        new_groups.append(nxt)
        nxt += 1
    data = scale_root(root, s, new_groups)
    open(J(OUT, '%d.bin' % new_root), 'wb').write(data)
    size += len(data)
    need[key] = new_root
changed = 0
tiles_changed = []
for x, y, e in C['tiles']:
    b = bytearray(raw(e[1]))
    hit = 0
    for tag, o, n in walk(b):
        if tag == b'FDOM':
            for i in range(n // 64):
                at = o + i * 64
                fid = struct.unpack_from('<I', b, at)[0]
                flags, _, _, sc = struct.unpack_from('<4H', b, at + 56)
                if flags & 4 and sc != 1024:
                    struct.pack_into('<I', b, at, need[(fid, round(sc / 1024, 2))])
                    struct.pack_into('<H', b, at + 56, flags & ~4)
                    struct.pack_into('<H', b, at + 62, 1024)
                    hit += 1
    if hit:
        open(J(OUT, '%d.bin' % e[1]), 'wb').write(bytes(b))
        tiles_changed.append(e[1])
        changed += hit
print('resized buildings', len(need), 'files', len(os.listdir(OUT)), 'MB %.1f' % (size / 2 ** 20), '| tiles repointed', len(tiles_changed), 'placements', changed, '| ids', FIRST, '-', nxt - 1)
pickle.dump(dict(need=need, tiles=tiles_changed, first=FIRST, last=nxt - 1), open(J(W, 'scaled.pkl'), 'wb'))
