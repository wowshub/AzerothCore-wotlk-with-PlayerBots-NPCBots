# -*- coding: utf-8 -*-
"""Every file of the Fading Island closure, as the installed client resolves it now: can the 3.3.5 readers take it?"""
import sys, pickle, struct, collections
sys.argv = ['x']
exec(open(r'D:\_zsdc\fading\common.py', encoding='utf-8').read())
C = pickle.load(open(J(W, 'closure.pkl'), 'rb'))
res = C['res']
ROOT_OK = 'MVER MOHD MOTX MOMT MOGN MOGI MOSB MOPV MOPT MOPR MOVV MOVB MOLT MODS MODN MODD MFOG'.split()
SUB_OK = {'MOPY', 'MOVI', 'MOVT', 'MONR', 'MOTV', 'MOBA', 'MOLR', 'MODR', 'MOBN', 'MOBR', 'MOCV', 'MLIQ', 'MORI', 'MORB',
          'MPBV', 'MPBP', 'MPBI', 'MPBG', 'MOC2'}


def tags(d, o=0):
    out = []
    while o + 8 <= len(d):
        n = struct.unpack_from('<I', d, o + 4)[0]
        out.append((d[o:o + 4][::-1].decode('latin1'), o, n))
        o += 8 + n
    return out, o


def problem(name, kind, d):
    low = name.lower()
    if low.endswith('.wmo') and kind != 'wmogroup':
        t, end = tags(d)
        have = [a for a, _, _ in t]
        if have[:17] != ROOT_OK or end != len(d) or any(x != 'MCVP' for x in have[17:]):
            return 'wmo root ' + ' '.join(have)
    elif low.endswith('.wmo'):
        t, end = tags(d)
        if [a for a, _, _ in t][:2] != ['MVER', 'MOGP']:
            return 'wmo group top ' + ' '.join(a for a, _, _ in t)
        sub, end = tags(d, t[1][1] + 8 + 0x44)
        have = [a for a, _, _ in sub]
        odd = [a for a in have if a not in SUB_OK]
        if odd or have[:6] != ['MOPY', 'MOVI', 'MOVT', 'MONR', 'MOTV', 'MOBA'] or end != len(d):
            return 'wmo group ' + ' '.join(have)
    elif low.endswith('.m2'):
        if d[:4] != b'MD20' or struct.unpack_from('<I', d, 4)[0] != 264:
            return 'm2 ' + repr(d[:4]) + (' %d' % struct.unpack_from('<I', d, 4)[0])
    elif low.endswith('.skin'):
        if d[:4] != b'SKIN':
            return 'skin ' + repr(d[:4])
    elif low.endswith('.blp'):
        if d[:4] != b'BLP2':
            return 'blp ' + repr(d[:4])


bad, count, missing = [], 0, []
for key, v in res.items():
    if v['kind'] == 'map':
        continue
    a, d = get(ours, v['name'])
    if d is None:
        if v['kind'] not in ('anim', 'blp_spec'):
            missing.append(v)
        continue
    count += 1
    why = problem(v['name'], v['kind'], d)
    if why:
        good = None
        for tag, body in [('community', read(pk, v['name']) if L.SFileHasFile(pk, v['name'].encode('latin1')) else None)] + \
                [('coa ' + c, read(h, v['name'])) for c, h in coa if L.SFileHasFile(h, v['name'].encode('latin1'))]:
            if body is not None and not problem(v['name'], v['kind'], body):
                good = tag
                break
        bad.append(dict(name=v['name'], kind=v['kind'], patch=a, why=why, donor=good, by=v['by']))
print('files checked', count, '| missing now', len(missing), collections.Counter(v['kind'] for v in missing))
for v in missing[:30]:
    print('   missing', v['kind'], v['name'], '<-', v['by'].split(B)[-1])
print('bad', len(bad), collections.Counter((b['kind'], b['patch'], bool(b['donor'])) for b in bad))
for b in bad[:80]:
    print('  ', b['patch'], b['name'], '| donor', b['donor'], '|', b['why'][:130], '<-', b['by'].split(B)[-1])
pickle.dump(dict(bad=bad, missing=missing), open(r'fmt.pkl', 'wb'))
