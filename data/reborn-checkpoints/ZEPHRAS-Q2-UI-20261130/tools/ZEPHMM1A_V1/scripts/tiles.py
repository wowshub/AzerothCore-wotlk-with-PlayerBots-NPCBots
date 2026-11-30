# -*- coding: utf-8 -*-
"""Which indoor minimap pictures Forever has for the isle's buildings, and whether their block layout matches what
this client computes from the model's group boxes. Reads only; writes mm/tiles.pkl."""
import io, os, sys, struct, math, pickle, subprocess, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
J = os.path.join
F = r'D:\_zsdc\forever'
FW = J(F, 'work')
M = J(F, 'mm')
sys.path.insert(0, F)
import db2

OVL = u'C:\\000ref\\WarcraftXL试装_client\\Data\\Retail\\TwoFormsTables'
placed = pickle.load(open(J(M, 'wmos.pkl'), 'rb'))
models = sorted({v['fdid'] for v in placed.values()})


def fetch(ids):
    todo = [i for i in ids if not os.path.exists(J(OVL, '%d.bin' % i)) and not os.path.exists(J(FW, 'raw', '%d.bin' % i))]
    state = {}
    if todo:
        open(J(FW, 'list_mm.txt'), 'w', newline='\n').write(''.join('%d\n' % i for i in todo))
        r = subprocess.run([J(F, 'tool', 'fprobe.exe'), 'forever.ini', 'retail.ini', 'list_mm.txt', 'raw'], capture_output=True, cwd=FW, timeout=900)
        for line in r.stdout.decode('ascii', 'replace').split('\n'):
            p = line.split()
            if len(p) == 4:
                state[int(p[0])] = p[1]
    return state


def body(i):
    for p in (J(OVL, '%d.bin' % i), J(FW, 'raw', '%d.bin' % i)):
        if os.path.exists(p):
            return open(p, 'rb').read()
    return None


def chunks(d):
    o = 0
    while o + 8 <= len(d):
        n = struct.unpack_from('<I', d, o + 4)[0]
        yield d[o:o + 4][::-1], d[o + 8:o + 8 + n]
        o += 8 + n


table = db2.rows(J(FW, 'raw', '1323241.bin'))
sample = list(table.items())[:3]
print('minimap rows', len(table), 'sample', [(k, v[0], v[1]) for k, v in sample])
by_wmo = collections.defaultdict(list)
for rid, (vals, parent, _) in table.items():
    by_wmo[parent].append(vals)
fetch(models)
out = {}
for m in models:
    d = body(m)
    assert d, ('no model', m)
    ch = collections.OrderedDict()
    for t, b in chunks(d):
        ch[t] = b
    assert b'MOHD' in ch, (m, list(ch))
    h = ch[b'MOHD']
    ngroups = struct.unpack_from('<I', h, 4)[0]
    wmoid = struct.unpack_from('<I', h, 32)[0]
    mogi = ch[b'MOGI']
    groups = [struct.unpack_from('<I3f3fi', mogi, 32 * k) for k in range(len(mogi) // 32)]
    box = struct.unpack_from('<3f3f', h, 36)
    out[m] = dict(wmoid=wmoid, ngroups=ngroups, groups=groups, box=box, rows=by_wmo.get(wmoid, []))
# how the rows are laid out: which column is the group and the blocks, checked against the client's own arithmetic
cols = list(zip(*[r for v in out.values() for r in v['rows']]))
print('columns', len(cols), [(min(c) if not isinstance(c[0], list) else '?', max(c) if not isinstance(c[0], list) else '?') for c in cols])
have = sum(1 for v in out.values() if v['rows'])
print('models', len(out), 'with indoor pictures', have, 'without', [(m, v['wmoid'], v['ngroups']) for m, v in out.items() if not v['rows']])
for m in (111221, 111137, 7704156, 7704163):
    v = out[m]
    print(m, 'wmo id', v['wmoid'], 'groups', v['ngroups'], 'rows', len(v['rows']), v['rows'][:6])
    for k, g in enumerate(v['groups'][:12]):
        sx, sy = (g[4] - g[1]) / 128.0, (g[5] - g[2]) / 128.0
        mine = sorted((r) for r in v['rows'] if r[0] == k) if v['rows'] else []
        print('    group %d flags %x size %.0f x %.0f -> client blocks %d x %d' % (k, g[0], g[4] - g[1], g[5] - g[2], math.ceil(sx), math.ceil(sy)))
pickle.dump(out, open(J(M, 'tiles.pkl'), 'wb'))
