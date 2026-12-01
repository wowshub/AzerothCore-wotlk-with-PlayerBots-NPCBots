# helpers executed inside pairs.py and fix.py
def wchunks(d, o=0):
    out = {}
    while o + 8 <= len(d):
        n = struct.unpack_from('<I', d, o + 4)[0]
        out.setdefault(d[o:o + 4][::-1].decode('latin1'), []).append(d[o + 8:o + 8 + n])
        o += 8 + n
    return out


def check_pair(name, d, group):
    t = wchunks(d)
    hd = t['MOHD'][0]
    ntex, ngrp, nportal, nlight, nmodel, ndood, nset = struct.unpack_from('<7I', hd, 0)
    nmat = len(t['MOMT'][0]) // 64
    errs = []
    if ndood > len(t['MODD'][0]) // 40:
        errs.append('MODD fewer than header')
    for g in range(ngrp):
        gd = group(name[:-4] + '_%03d.wmo' % g)
        if gd is None:
            errs.append('group %d missing' % g)
            continue
        if gd[12:16] != b'PGOM':
            errs.append('group %d no MOGP' % g)
            continue
        sub = wchunks(gd, 20 + 0x44)
        moba = sub.get('MOBA', [b''])[0]
        for i in range(len(moba) // 24):
            m = moba[i * 24 + 23]
            if m >= nmat:
                errs.append('group %d batch material %d of %d' % (g, m, nmat))
                break
        mopy = sub.get('MOPY', [b''])[0]
        m = [x for x in mopy[1::2] if x != 255 and x >= nmat]
        if m:
            errs.append('group %d triangle material %d of %d' % (g, max(m), nmat))
        modr = sub.get('MODR', [b''])[0]
        if modr and max(struct.unpack('<%dH' % (len(modr) // 2), modr)) >= ndood:
            errs.append('group %d doodad ref %d of %d' % (g, max(struct.unpack('<%dH' % (len(modr) // 2), modr)), ndood))
        molr = sub.get('MOLR', [b''])[0]
        if molr and max(struct.unpack('<%dH' % (len(molr) // 2), molr)) >= nlight:
            errs.append('group %d light ref of %d' % (g, nlight))
    return errs
