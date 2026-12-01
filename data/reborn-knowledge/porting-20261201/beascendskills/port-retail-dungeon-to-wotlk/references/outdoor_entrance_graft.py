# -*- coding: utf-8 -*-
"""Graft Turtle WoW's Crescent Grove cave entrance onto the Ashenvale tile this client really uses (Patch-Y).
Only the 8 chunks Turtle reshaped and the objects inside that box change; textures and water stay ours.
usage: graft.py <output adt>"""
import io, os, sys, struct, math, glob

exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])
NAME = B.join(['World', 'Maps', 'Kalimdor', 'Kalimdor_34_28.adt'])
CHUNKS = {(5, 11), (5, 12), (5, 13), (5, 14), (6, 11), (6, 12), (6, 13), (7, 12)}
BOX = (1625.0, 1775.0, -1342.0, -1225.0)          # X lo/hi, Y lo/hi: objects Turtle moved around the entrance
TW = sorted(glob.glob(u'D:/000rebornWOW/000rebornRef/乌龟服导入到3.3.5资源/patch-*.MPQ'))


def arc(p):
    h = P()
    assert L.SFileOpenArchive(p, 0, 0x100 | 0x200 | 0x10000 | 0x20000, ctypes.byref(h)), p
    return h


have = dict(carriers(NAME))
assert 'Patch-ZC.mpq' not in have, 'ZC already carries this tile, start from that copy instead: %s' % list(have)
ours_raw, stock_raw = have['Patch-Y.mpq'], have['patch.MPQ']
turtle_raw = [d for d in (read(arc(p), p, NAME) for p in TW) if d][-1]


def parse(d):
    p, chunks = 0, []
    while p + 8 <= len(d):
        tag = d[p:p + 4][::-1].decode('latin-1')
        n = struct.unpack_from('<I', d, p + 4)[0]
        chunks.append([tag, p, d[p + 8:p + 8 + n]])
        p += 8 + n
    assert p == len(d), 'trailing bytes'
    one = {}
    for tag, pos, body in chunks:
        if tag != 'MCNK':
            assert tag not in one, tag
            one[tag] = body
    mc = [bytes(d[pos:pos + 8 + len(body)]) for tag, pos, body in chunks if tag == 'MCNK']
    assert len(mc) == 256
    return chunks, one, mc


OC, O, Om = parse(ours_raw)
_, S, Sm = parse(stock_raw)
_, T, Tm = parse(turtle_raw)


def u32(b, o):
    return struct.unpack_from('<I', b, o)[0]


def subchunk(m, ofs_field):
    """offset (relative to the MCNK tag) and payload size of the subchunk named by a header field"""
    o = u32(m, 8 + ofs_field)
    if not o:
        return None, 0
    return o, u32(m, o + 4)


def index(mc):
    return {(u32(m, 8 + 4), u32(m, 8 + 8)): i for i, m in enumerate(mc)}


Oi, Si, Ti = index(Om), index(Sm), index(Tm)


def heights(m):
    base = struct.unpack_from('<f', m, 8 + 0x70)[0]
    o, _ = subchunk(m, 0x14)
    assert m[o:o + 4] == b'TVCM'
    return [base + v for v in struct.unpack_from('<145f', m, o + 8)]


# ---- which chunks Turtle really changed, and that ours still equals stock there
changed = {k for k in Ti if max(abs(a - b) for a, b in zip(heights(Tm[Ti[k]]), heights(Sm[Si[k]]))) > 0.1}
assert changed == CHUNKS, changed
for k in CHUNKS:
    worst = max(abs(a - b) for a, b in zip(heights(Om[Oi[k]]), heights(Sm[Si[k]])))
    assert worst < 0.05, ('ours differs from stock here', k, worst)


# ---- placements
def names(one, kind):
    tn, ti = ('MMDX', 'MMID') if kind == 'MDDF' else ('MWMO', 'MWID')
    off = struct.unpack_from('<%dI' % (len(one[ti]) // 4), one[ti])
    return [one[tn][o:one[tn].index(b'\0', o)] for o in off]


def entries(one, kind):
    rs = 36 if kind == 'MDDF' else 64
    return [bytes(one[kind][i * rs:(i + 1) * rs]) for i in range(len(one[kind]) // rs)]


def world(e):
    x, y, z = struct.unpack_from('<3f', e, 8)
    return 17066.666 - z, 17066.666 - x, y


def inside(e):
    X, Y, _ = world(e)
    return BOX[0] <= X <= BOX[1] and BOX[2] <= Y <= BOX[3]


def short(n):
    return n.decode('latin-1').split(B)[-1].lower().rsplit('.', 1)[0]


def same(a, na, b, nb):
    return short(na) == short(nb) and max(abs(p - q) for p, q in zip(world(a), world(b))) < 0.15


out_one = dict(O)
maps = {}                     # kind -> (old index -> new index, turtle index -> new index)
log = []
used_uid = {u32(e, 4) for k in ('MDDF', 'MODF') for e in entries(O, k)}
for kind, id_field, tn, ti in (('MDDF', 0, 'MMDX', 'MMID'), ('MODF', 0, 'MWMO', 'MWID')):
    oe, se, te = entries(O, kind), entries(S, kind), entries(T, kind)
    on, sn, tnm = names(O, kind), names(S, kind), names(T, kind)
    nm = lambda e, tab: tab[u32(e, 0)]
    gone = [e for e in se if inside(e) and not any(same(e, nm(e, sn), f, nm(f, tnm)) for f in te)]
    new = [i for i, e in enumerate(te) if inside(e) and not any(same(e, nm(e, tnm), f, nm(f, sn)) for f in se)]
    drop = set()
    for g in gone:
        hit = [i for i, e in enumerate(oe) if same(e, nm(e, on), g, nm(g, sn))]
        assert len(hit) == 1, (kind, short(nm(g, sn)), world(g), hit)
        drop.add(hit[0])
    old_to_new, kept = {}, []
    for i, e in enumerate(oe):
        if i not in drop:
            old_to_new[i] = len(kept)
            kept.append(e)
    name_blob = bytearray(O[tn])
    name_ids = list(struct.unpack_from('<%dI' % (len(O[ti]) // 4), O[ti]))
    turtle_to_new = {}
    for i in new:
        e = bytearray(te[i])
        path = nm(te[i], tnm)
        found = [j for j, n in enumerate(names(O, kind)) if n.lower() == path.lower()]
        if found:
            nid = found[0]
        else:
            extra = [j for j in range(len(on), len(name_ids)) if name_blob[name_ids[j]:name_blob.index(0, name_ids[j])].lower() == path.lower()]
            if extra:
                nid = extra[0]
            else:
                nid = len(name_ids)
                name_ids.append(len(name_blob))
                name_blob += path + b'\0'
        struct.pack_into('<I', e, 0, nid)
        uid = u32(e, 4)
        assert uid not in used_uid, ('unique id clash', uid)
        used_uid.add(uid)
        turtle_to_new[i] = len(kept)
        kept.append(bytes(e))
        log.append('add %s %s at %.1f %.1f %.1f' % ((kind, short(path)) + world(e)))
    for i in sorted(drop):
        log.append('remove %s %s at %.1f %.1f %.1f' % ((kind, short(nm(oe[i], on))) + world(oe[i])))
    out_one[kind] = b''.join(kept)
    out_one[tn] = bytes(name_blob)
    out_one[ti] = struct.pack('<%dI' % len(name_ids), *name_ids)
    maps[kind] = (old_to_new, turtle_to_new)

# every model must exist in the client
for kind in ('MDDF', 'MODF'):
    tab = names(out_one, kind)
    for e in entries(out_one, kind):
        if inside(e):
            path = tab[u32(e, 0)].decode('latin-1')
            q = path[:-4] + '.m2' if path.lower().endswith(('.mdx', '.mdl')) else path
            assert carriers(q), ('model missing in client', q)


# ---- chunks
def refs(m):
    nd, nw = u32(m, 8 + 0x10), u32(m, 8 + 0x38)
    o, size = subchunk(m, 0x20)
    assert m[o:o + 4] == b'FRCM' and size == (nd + nw) * 4, (size, nd, nw)
    r = struct.unpack_from('<%dI' % (nd + nw), m, o + 8)
    return list(r[:nd]), list(r[nd:]), o, size


OFFSETS = (0x14, 0x18, 0x1C, 0x20, 0x24, 0x2C, 0x58, 0x60, 0x74, 0x78)
new_mc = []
for i, m in enumerate(Om):
    k = (u32(m, 12), u32(m, 16))
    t = Tm[Ti[k]]
    b = bytearray(m)
    if k in CHUNKS:
        # ground shape: base height, vertex heights, normals, holes, baked shadow
        b[8 + 0x70:8 + 0x74] = t[8 + 0x70:8 + 0x74]
        for field, tag, n in ((0x14, b'TVCM', 580), (0x18, b'RNCM', 448)):
            a, c = subchunk(b, field)[0], subchunk(t, field)[0]
            assert b[a:a + 4] == tag and t[c:c + 4] == tag
            b[a + 8:a + 8 + n] = t[c + 8:c + 8 + n]
        b[8 + 0x3C:8 + 0x40] = t[8 + 0x3C:8 + 0x40]
        a, an = subchunk(b, 0x2C)
        c, cn = subchunk(t, 0x2C)
        if a and c and an == cn == 512 and b[a:a + 4] == t[c:c + 4] == b'HSCM' and u32(t, 8) & 1:
            b[a + 8:a + 520] = t[c + 8:c + 520]
            struct.pack_into('<I', b, 8, u32(b, 8) | 1)
        log.append('chunk %s holes %#x' % (k, u32(b, 8 + 0x3C)))
    dd, ww, o, size = refs(m)
    td, tw_, _, _ = refs(t)
    nd = [maps['MDDF'][0][r] for r in dd if r in maps['MDDF'][0]] + [maps['MDDF'][1][r] for r in td if r in maps['MDDF'][1]]
    nw = [maps['MODF'][0][r] for r in ww if r in maps['MODF'][0]] + [maps['MODF'][1][r] for r in tw_ if r in maps['MODF'][1]]
    if nd != dd or nw != ww:
        block = b'FRCM' + struct.pack('<I', (len(nd) + len(nw)) * 4) + struct.pack('<%dI' % (len(nd) + len(nw)), *(nd + nw))
        delta = len(block) - (8 + size)
        for field in OFFSETS:
            v = u32(b, 8 + field)
            if v > o:
                struct.pack_into('<I', b, 8 + field, v + delta)
        b[o:o + 8 + size] = block
        struct.pack_into('<I', b, 8 + 0x10, len(nd))
        struct.pack_into('<I', b, 8 + 0x38, len(nw))
        struct.pack_into('<I', b, 4, len(b) - 8)
    new_mc.append(bytes(b))

# every added object is referenced by at least one chunk
for kind, field in (('MDDF', 0), ('MODF', 1)):
    seen = {r for m in new_mc for r in refs(m)[field]}
    missing = [j for j in maps[kind][1].values() if j not in seen]
    assert not missing, (kind, 'added but never referenced', missing)
    assert max(seen) < len(entries(out_one, kind))

# ---- write the file back in the original order, then fix MHDR and MCIN
out, where, mc_at, k = bytearray(), {}, [], 0
for tag, pos, body in OC:
    if tag == 'MCNK':
        mc_at.append((len(out), len(new_mc[k])))
        out += new_mc[k]
        k += 1
    else:
        data = out_one[tag]
        where[tag] = len(out)
        out += tag.encode()[::-1] + struct.pack('<I', len(data)) + data
base = where['MHDR'] + 8
FIELDS = {1: 'MCIN', 2: 'MTEX', 3: 'MMDX', 4: 'MMID', 5: 'MWMO', 6: 'MWID', 7: 'MDDF', 8: 'MODF', 9: 'MFBO', 10: 'MH2O', 11: 'MTXF'}
old_base = [pos for tag, pos, _ in OC if tag == 'MHDR'][0] + 8
for i, tag in FIELDS.items():
    old = u32(ours_raw, old_base + i * 4)
    if old:
        assert ours_raw[old_base + old:old_base + old + 4] == tag.encode()[::-1], (tag, old)
        struct.pack_into('<I', out, base + i * 4, where[tag] - base)
mcin = where['MCIN'] + 8
for i, (at, size) in enumerate(mc_at):
    old_at, old_size = struct.unpack_from('<II', ours_raw, [p for t_, p, _ in OC if t_ == 'MCIN'][0] + 8 + i * 16)
    assert ours_raw[old_at:old_at + 4] == b'KNCM', 'MCIN order'
    assert old_size in (len(Om[i]), len(Om[i]) - 8), (old_size, len(Om[i]))
    struct.pack_into('<II', out, mcin + i * 16, at, size - (len(Om[i]) - old_size))
out = bytes(out)

# ---- read back and check
_, R, Rm = parse(out)
Ri = index(Rm)
assert R['MH2O'] == O['MH2O'] and R['MTEX'] == O['MTEX']
for k in Ri:
    h = heights(Rm[Ri[k]])
    ref = heights(Tm[Ti[k]]) if k in CHUNKS else heights(Om[Oi[k]])
    assert max(abs(a - b) for a, b in zip(h, ref)) < 1e-3, k
    for field in (0x14, 0x18, 0x1C, 0x20):
        o = u32(Rm[Ri[k]], 8 + field)
        assert Rm[Ri[k]][o:o + 4] in (b'TVCM', b'RNCM', b'YLCM', b'FRCM'), (k, field)
seam = 0.0
for (ix, iy), i in Ri.items():
    a = heights(Rm[i])
    if (ix + 1, iy) in Ri:
        b = heights(Rm[Ri[ix + 1, iy]])
        if (ix, iy) in CHUNKS or (ix + 1, iy) in CHUNKS:
            seam = max(seam, max(abs(a[r * 17 + 8] - b[r * 17]) for r in range(9)))
    if (ix, iy + 1) in Ri:
        b = heights(Rm[Ri[ix, iy + 1]])
        if (ix, iy) in CHUNKS or (ix, iy + 1) in CHUNKS:
            seam = max(seam, max(abs(a[8 * 17 + c] - b[c]) for c in range(9)))
print('\n'.join(log))
print('largest step along the edges of the changed chunks: %.3f yd' % seam)
assert seam < 0.2, 'visible crack'
open(sys.argv[1], 'wb').write(out)
import hashlib
print('ours %s  grafted %s  size %d -> %d' % (hashlib.sha256(ours_raw).hexdigest()[:16], hashlib.sha256(out).hexdigest()[:16], len(ours_raw), len(out)))
open(sys.argv[1] + '.base', 'wb').write(ours_raw)
