# -*- coding: utf-8 -*-
"""Read only: total model scale of every batch 1 display, retail against what we shipped."""
import io, sys, csv, glob, pickle, struct, os, re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
J = os.path.join
A = r'D:\_zsdc\wago_ach\data'
V4 = glob.glob(r'D:\000rebornWOW\000RebornWOWHighForkPRO\000Ascendupdate\000Ascendupdate20261128\claudefix_*GIL2A_V4_*')[0]
L = pickle.load(open(r'D:\_zsdc\gil\b1\looks_built.pkl', 'rb'))
made = L['made'] if 'made' in L else L
rows = lambda n: {r['ID']: r for r in csv.DictReader(open(J(A, n + '.csv'), encoding='utf-8-sig'))}
rcdi, rcmd = rows('CreatureDisplayInfo'), rows('CreatureModelData')


def dbc(name):
    d = open(J(V4, u'06_覆盖到服务端根目录', 'Data', 'dbc', name), 'rb').read()
    _, n, nf, rs, ss = struct.unpack_from('<4sIIII', d)
    out = {struct.unpack_from('<I', d, 20 + i * rs)[0]: struct.unpack_from('<%dI' % nf, d, 20 + i * rs) for i in range(n)}
    return out, d[20 + n * rs:]


cdi, _ = dbc('CreatureDisplayInfo.dbc')
cmd, s = dbc('CreatureModelData.dbc')
f = lambda v: struct.unpack('<f', struct.pack('<I', v))[0]
sql = open(J(V4, u'07_服务端_SQL', '02_world_gil2a_v4.sql'), encoding='utf-8').read()
i = sql.index('INSERT INTO `creature_template_model`', sql.index('DELETE FROM `creature_template` WHERE', sql.index('restore the stock') + 900))
print('retail display | ours | retail scale (model x display) | our dbc scale | model')
for old, v in sorted(made.items(), key=lambda kv: kv[1]['id']):
    r = rcdi.get(old)
    if not r:
        print(old, 'not in retail csv')
        continue
    m = rcmd[r['ModelID']]
    o = cdi[v['id']]
    om = cmd[o[1]]
    print(old, v['id'], '%.2f x %.2f' % (float(m['ModelScale']), float(r['CreatureModelScale'])), '| %.2f x %.2f' % (f(om[4]), f(o[4])), s[om[2]:].split(b'\0')[0].decode(), '|', v.get('note', ''))
for line in re.findall(r'^\(\d+, \d+, \d+, [\d.]+, [\d.]+(?:, \d+)?\)[,;]', sql, re.M):
    parts = line.strip('(),;').split(', ')
    if parts[3] not in ('1', '1.0'):
        print('non-1 DisplayScale in SQL:', line)
print('--- hound geometry')
rm = rcmd[rcdi['30210']['ModelID']]
print('retail model file', rm['FileDataID'], 'geobox', [round(float(rm['GeoBox_%d' % k]), 2) for k in range(6)])
om = cmd[cdi[712015][1]]
print('client model row', cdi[712015][1], 'geobox', [round(f(om[k]), 2) for k in range(17, 23)])
exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])
import glob as _g
for name in ('Creature\mastiff\mastiff.m2',):
    got = carriers(name)
    for arch_, b in got[-1:]:
        base = b.find(b'MD21') + 8 if b[:4] == b'MD21' else 0
        nv, ov = struct.unpack_from('<II', b, base + 0x3C)
        vs = [struct.unpack_from('<3f', b, base + ov + 48 * i) for i in range(nv)]
        print('client mastiff', arch_, 'vertex box', [round(min(v[k] for v in vs), 2) for k in range(3)], [round(max(v[k] for v in vs), 2) for k in range(3)])
for p in _g.glob(r'C:\000ref\WarcraftXL试装_client\Data\Retail\CdnCache\*\2\strict\id-%s.bin' % rm['FileDataID']) + _g.glob(r'D:\_zsdc\gil\**\id-%s.bin' % rm['FileDataID'], recursive=True):
    b = open(p, 'rb').read()
    base = b.find(b'MD21') + 8
    nv, ov = struct.unpack_from('<II', b, base + 0x3C)
    vs = [struct.unpack_from('<3f', b, base + ov + 48 * i) for i in range(nv)]
    print('retail mastiff vertex box', [round(min(v[k] for v in vs), 2) for k in range(3)], [round(max(v[k] for v in vs), 2) for k in range(3)])
    break
