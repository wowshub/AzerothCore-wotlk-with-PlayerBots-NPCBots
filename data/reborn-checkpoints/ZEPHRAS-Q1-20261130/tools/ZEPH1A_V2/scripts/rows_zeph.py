# -*- coding: utf-8 -*-
"""Step "rows": client and server table rows for map 12991, appended to the live tables."""
import db2

g = {'B': B}
exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0].replace(
    "sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", ''), g)
carriers = g['carriers']
fb = lambda v: struct.unpack('<I', struct.pack('<f', v))[0]


class Dbc:
    def __init__(self, d):
        _, n, nf, rs, ss = struct.unpack_from('<4sIIII', d)
        assert rs == nf * 4
        self.raw, self.nf, self.rs = d, nf, rs
        self.recs = [list(struct.unpack_from('<%dI' % nf, d, 20 + i * rs)) for i in range(n)]
        self.strs = bytearray(d[20 + n * rs:])
        self.before = n

    def get(self, k):
        return next((r for r in self.recs if r[0] == k), None)

    def text(self, o):
        return self.strs[o:self.strs.index(0, o)].decode('utf-8', 'replace')

    def add(self, s):
        o = len(self.strs)
        self.strs += s.encode('utf-8') + b'\0'
        return o

    def append(self, r):
        assert len(r) == self.nf and not self.get(r[0]), r[0]
        self.recs.append(r)

    def blob(self):
        out = struct.pack('<4sIIII', b'WDBC', len(self.recs), self.nf, self.rs, len(self.strs)) + b''.join(struct.pack('<%dI' % self.nf, *r) for r in self.recs) + bytes(self.strs)
        n = self.before
        assert out[20:20 + n * self.rs] == self.raw[20:20 + n * self.rs] and out[20 + len(self.recs) * self.rs:].startswith(self.raw[20 + n * self.rs:])
        return out


NAMES = ('Map.dbc', 'AreaTable.dbc', 'WorldMapArea.dbc', 'LoadingScreens.dbc', 'MapDifficulty.dbc', 'WorldMapContinent.dbc')
client = {}
for n in NAMES:
    c = dict(carriers('DBFilesClient' + B + n))
    later = [a for a in c if a.lower().startswith('patch-') and a.lower() > 'patch-x.mpq']
    assert 'Patch-X.mpq' in c and not later, (n, later)
    client[n] = c['Patch-X.mpq']
server = {n: open(J(DBC, n), 'rb').read() for n in NAMES[:-1]}
tables = {'client': {n: Dbc(client[n]) for n in NAMES}, 'server': {n: Dbc(server[n]) for n in NAMES[:-1]}}

# Forever areas: field 3 = parent, string 1 = Chinese name
forever = db2.rows(REP + 'AreaTable.db2')
areas = {a for a in S['areas'] if a}
todo = set(areas)
while todo:
    p = {forever[a][0][3] for a in todo if forever[a][0][3]} - areas
    areas |= p
    todo = p
assert all(forever[a][0][2] == SRCMAP for a in areas), 'an area of another map is used'
assert ZONE_SRC in areas
used_bits = {r[3] for s in tables.values() for r in s['AreaTable.dbc'].recs}
free = [b for b in range(4095, 0, -1) if b not in used_bits]
bits = {a: free.pop(0) for a in sorted(areas)}
names = {a: forever[a][2](1) for a in areas}
for side, T in tables.items():
    mp, at, wma, ls, md = (T[n] for n in NAMES[:5])
    assert not mp.get(MID) and not ls.get(LS_ID) and not md.get(MD_ID) and not any(wma.get(k) for k in (WMA_ZONE, WMA_CONT)), side
    assert not any(at.get(a + OFFSET) for a in areas), side
    assert not any(r[1] == MID for r in md.recs), side
    r = list(mp.get(12654))
    old = mp.text(r[5])
    r[0] = MID
    r[1] = mp.add(DIR)
    nm = mp.add(u'泽风岛(无限服)')
    for i in range(5, 21):
        if r[i] and mp.text(r[i]) == old:
            r[i] = nm
    r[5] = nm
    r[22], r[57] = ZONE, LS_ID
    assert r[63] == 0
    mp.append(r)
    ls.append([LS_ID, ls.add(DIR), ls.add('Interface' + B + 'Glues' + B + 'LoadingScreens' + B + 'LoadScreenZephrasIsle.blp'), 1])
    zone_tpl, sub_tpl = at.get(141), at.get(188)
    assert zone_tpl and sub_tpl and zone_tpl[2] == 0 and sub_tpl[2] == 141, side
    for a in sorted(areas):
        parent = forever[a][0][3]
        row = list(sub_tpl if parent else zone_tpl)
        row[0], row[1], row[2], row[3] = a + OFFSET, MID, parent + OFFSET if parent else 0, bits[a]
        row[10] = 1
        s = at.add(names[a])
        for i in range(11, 27):
            row[i] = s if i == 11 else 0
        row[28] = 0
        at.append(row)
    zb = [fb(LEFT), fb(RIGHT), fb(TOP), fb(BOTTOM)]
    nz = wma.add(DIR)
    wma.append([WMA_ZONE, MID, ZONE, nz] + zb + [0xFFFFFFFF, 0, WMA_CONT])
    wma.append([WMA_CONT, MID, 0, nz] + zb + [0xFFFFFFFF, 0, 0])
    d = list(md.get(1))
    assert d[1] == 0 and d[2] == 0
    d[0], d[1] = MD_ID, MID
    md.append(d)
    if side == 'client':
        wmc = T['WorldMapContinent.dbc']
        assert not wmc.get(CONT_ID)
        c = list(next(x for x in wmc.recs if x[1] == 12654))
        c[0], c[1] = CONT_ID, MID
        xs, ys = [t[0] for t in S['tiles']], [t[1] for t in S['tiles']]
        c[2], c[3], c[4], c[5] = min(xs), max(xs), min(ys), max(ys)
        wmc.append(c)
    d_ = J(OUT, 'client_X', 'DBFilesClient') if side == 'client' else J(OUT, 'server_dbc')
    u_ = J(OUT, 'undo_client_X', 'DBFilesClient') if side == 'client' else J(OUT, 'undo_server_dbc')
    os.makedirs(d_, exist_ok=True)
    os.makedirs(u_, exist_ok=True)
    for n, t in T.items():
        new = t.blob()
        open(J(d_, n), 'wb').write(new)
        open(J(u_, n), 'wb').write(t.raw)
        log(side, n, 'rows', t.before, '->', len(t.recs), hashlib.sha256(t.raw).hexdigest()[:12], '->', hashlib.sha256(new).hexdigest()[:12])
log('areas', len(areas), 'ids', min(areas) + OFFSET, '-', max(areas) + OFFSET)
for a in sorted(areas):
    log('  ', a + OFFSET, names[a], '(in', forever[a][0][3] + OFFSET if forever[a][0][3] else 0, ') chunks', S['areas'].get(a, 0))
pickle.dump(dict(areas=sorted(areas), bits=bits, names=names), open(J(F, 'rows.pkl'), 'wb'))
