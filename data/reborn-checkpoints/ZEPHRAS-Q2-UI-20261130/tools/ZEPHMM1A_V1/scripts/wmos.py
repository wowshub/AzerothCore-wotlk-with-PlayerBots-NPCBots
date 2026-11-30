# -*- coding: utf-8 -*-
"""Read only: every building model (WMO) placed on Zephras Isle, with world boxes -> mm/wmos.pkl."""
import io, os, sys, struct, pickle, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
J = os.path.join
F = r'D:\_zsdc\forever'
S = pickle.load(open(J(F, 'work', 'zephras.survey.pkl'), 'rb'))
OVL = u'C:\\000ref\\WarcraftXL试装_client\\Data\\Retail\\TwoFormsTables'
MID = 32 * 1600.0 / 3


def body(fid):
    for p in (J(OVL, '%d.bin' % fid), J(F, 'work', 'raw', '%d.bin' % fid)):
        if os.path.exists(p):
            return open(p, 'rb').read(), p
    return None, None


placed, src, lost = {}, collections.Counter(), []
for x, y, e in S['tiles']:
    obj0 = e[1]
    if not obj0:
        continue
    d, p = body(obj0)
    if d is None:
        lost.append((x, y, obj0))
        continue
    src['overlay' if p.startswith(OVL) else 'raw'] += 1
    o = 0
    while o + 8 <= len(d):
        tag, n = d[o:o + 4][::-1], struct.unpack_from('<I', d, o + 4)[0]
        if tag == b'MODF':
            for k in range(n // 64):
                r = struct.unpack_from('<II3f3f6fHHHH', d, o + 8 + k * 64)
                name_id, uid, pos, rot, ext, flags, scale = r[0], r[1], r[2:5], r[5:8], r[8:14], r[14], r[17]
                lo = (MID - ext[5], MID - ext[3], ext[1])
                hi = (MID - ext[2], MID - ext[0], ext[4])
                placed[uid] = dict(fdid=name_id if flags & 8 else None, name=name_id, flags=flags, pos=(MID - pos[2], MID - pos[0], pos[1]), rot=rot, lo=lo, hi=hi, scale=scale, tile=(x, y))
        o += 8 + n
print('tiles read', dict(src), 'unread', lost[:5], len(lost))
print('placements', len(placed), 'distinct models', len({v['fdid'] for v in placed.values()}), 'without file id', sum(1 for v in placed.values() if v['fdid'] is None))
pickle.dump(placed, open(J(F, 'mm', 'wmos.pkl'), 'wb'))
if __name__ == '__main__':
    for title, pt in (('ursera cave', (3986.0, 2190.0, 1000.0)), ('bandit cave', (3685.0, 1412.0, 826.0)), ('Falaath inn', (2950.0, 1512.0, 781.0)), ('shendar lodge', (3237.0, 1729.0, 827.0))):
        print('\n##', title, pt)
        for uid, v in sorted(placed.items(), key=lambda t: t[1]['fdid'] or 0):
            if all(v['lo'][i] - 5 <= pt[i] <= v['hi'][i] + 5 for i in range(2)):
                print('  wmo', v['fdid'], 'box x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f' % (v['lo'][0], v['hi'][0], v['lo'][1], v['hi'][1], v['lo'][2], v['hi'][2]), 'scale', v['scale'], 'flags', v['flags'])
