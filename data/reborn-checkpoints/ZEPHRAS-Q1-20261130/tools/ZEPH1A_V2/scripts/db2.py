# -*- coding: utf-8 -*-
"""Small WDC5 reader (non-sparse tables). rows(path) -> {id: (values, parent, string_at(field, element))}."""
import struct


def rows(path):
    d = open(path, 'rb').read()
    assert d[:4] == b'WDC5', d[:4]
    rec, nf, rsz = struct.unpack_from('<III', d, 136)
    totf, bpo, lcc, fsi, cds, pds, nsec = struct.unpack_from('<7I', d, 176)
    secs = [struct.unpack_from('<Q8I', d, 204 + 40 * i) for i in range(nsec)]
    at = 204 + 40 * nsec
    info_at = at + 4 * totf
    info = [struct.unpack_from('<HHIIIII', d, info_at + 24 * i) for i in range(fsi // 24)]
    id_index = struct.unpack_from('<H', d, 136 + 34)[0]
    p, c = info_at + fsi, info_at + fsi + pds
    pal, com = [], []
    for off, size, add, st, a, b, cc in info:
        if st in (3, 4):
            pal.append(struct.unpack_from('<%dI' % (add // 4), d, p)); p += add
        else:
            pal.append(None)
        if st == 2:
            com.append(dict(struct.unpack_from('<II', d, c + 8 * k) for k in range(add // 8))); c += add
        else:
            com.append(None)
    blob = b''.join(d[s[1] + s[2] * rsz:s[1] + s[2] * rsz + s[3]] for s in secs)
    total = sum(s[2] for s in secs)
    out = {}
    before = 0
    copies = []
    for tact, fo, rc, sts, ore, idl, rel, omc, ctc in secs:
        ids = struct.unpack_from('<%dI' % (idl // 4), d, fo + rc * rsz + sts)
        cp = fo + rc * rsz + sts + idl
        copies += [struct.unpack_from('<II', d, cp + 8 * k) for k in range(ctc)]
        relmap = {}
        if rel:
            r_at = cp + ctc * 8
            n = struct.unpack_from('<I', d, r_at)[0]
            for k in range(n):
                fk, ri = struct.unpack_from('<II', d, r_at + 12 + 8 * k)
                relmap[ri] = fk
        for r in range(rc):
            raw = int.from_bytes(d[fo + r * rsz:fo + (r + 1) * rsz], 'little')
            vals = []
            rid = ids[r] if r < len(ids) else None
            for k, (off, size, add, st, a, b, cc) in enumerate(info):
                v = (raw >> off) & ((1 << size) - 1) if size else 0
                if rid is None and k == id_index:
                    rid = v
                if st == 0:
                    if size > 32:
                        v = [(raw >> (off + 32 * j)) & 0xFFFFFFFF for j in range(size // 32)]
                elif st == 2:
                    v = com[k].get(rid, a)
                elif st == 3:
                    v = pal[k][v]
                elif st == 4:
                    v = list(pal[k][v * cc:v * cc + cc])
                vals.append(v)

            def string(field, element=0, vals=vals, index=before + r):
                v = vals[field]
                v = v[element] if isinstance(v, list) else v
                if not v:
                    return ''
                s = index * rsz + info[field][0] // 8 + 4 * element + v - total * rsz
                if not 0 <= s < len(blob):
                    return None
                return blob[s:blob.find(b'\0', s)].decode('utf-8', 'replace')

            out[rid] = (vals, relmap.get(r), string)
        before += rc
    for new, old in copies:
        if old in out:
            out[new] = out[old]
    return out


def f32(v):
    return struct.unpack('<f', struct.pack('<I', v & 0xFFFFFFFF))[0]
