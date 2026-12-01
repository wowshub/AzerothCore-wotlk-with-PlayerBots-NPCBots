# -*- coding: utf-8 -*-
"""Read only: effective creature appearance tables in the client against the server, and displays whose model row is missing."""
import io, sys, struct, hashlib

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
src = open(r'D:\_zsdc\dung\tables.py', encoding='utf-8').read()
src = src[:src.index('pickle = __import__')].replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", '')
src = src.replace("NAMES = ['Map.dbc', 'AreaTable.dbc', 'LiquidType.dbc', 'MapDifficulty.dbc']", "NAMES = ['CreatureModelData.dbc', 'CreatureDisplayInfo.dbc', 'CreatureDisplayInfoExtra.dbc']")
exec(src)


def rows(b):
    _, n, nf, rs, ss = struct.unpack_from('<4sIIII', b)
    st = b[20 + n * rs:]
    out = {}
    for i in range(n):
        r = struct.unpack_from('<%dI' % (rs // 4), b, 20 + i * rs)
        out[r[0]] = r
    return out, st


def key(name):
    n = name.lower().split(chr(92))[-1]
    return ('enus' in name.lower(), n)


eff = {}
for n, v in found.items():
    print(n)
    for name, d in sorted(v, key=lambda t: key(t[0])):
        print('   %-34s rows %6d sha %s' % (name, struct.unpack_from('<I', d, 4)[0], hashlib.sha256(d).hexdigest()[:12]))
    s = open(SRV + n, 'rb').read()
    print('   server %27s rows %6d sha %s' % ('', struct.unpack_from('<I', s, 4)[0], hashlib.sha256(s).hexdigest()[:12]))
for mn, mv in found['CreatureModelData.dbc']:
    pass
models = {name: rows(d)[0] for name, d in found['CreatureModelData.dbc']}
smodels = rows(open(SRV + 'CreatureModelData.dbc', 'rb').read())[0]
sdisp = rows(open(SRV + 'CreatureDisplayInfo.dbc', 'rb').read())[0]
for dname, d in found['CreatureDisplayInfo.dbc']:
    disp = rows(d)[0]
    for mname, m in models.items():
        if mname.split('.')[0].lower() != dname.split('.')[0].lower():
            continue
        bad = sorted((i, r[1]) for i, r in disp.items() if r[1] not in m)
        print(dname.split(chr(92))[-1], ': displays', len(disp), '| displays pointing to a missing model row', len(bad), bad[:12])
        print('   server displays absent from this client table', len(set(sdisp) - set(disp)), sorted(set(sdisp) - set(disp))[:12],
              '| server models absent', len(set(smodels) - set(m)), sorted(set(smodels) - set(m))[:12])
