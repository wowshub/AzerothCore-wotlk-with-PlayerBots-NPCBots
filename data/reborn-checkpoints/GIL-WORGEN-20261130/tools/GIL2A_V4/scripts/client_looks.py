# -*- coding: utf-8 -*-
"""Read only: what the client can already draw for Gilneas people and worgen (models, humanoid looks with baked textures)."""
import io, os, sys, struct, pickle, collections, csv

exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])


def table(name, pref=('Patch-YB.mpq', 'Patch-XA.mpq', 'Patch-X.mpq')):
    c = dict(carriers('DBFilesClient' + B + name))
    for a in pref:
        if a in c:
            b = c[a]
            _, n, nf, rs, ss = struct.unpack_from('<4sIIII', b)
            rows = {struct.unpack_from('<I', b, 20 + i * rs)[0]: struct.unpack_from('<%dI' % nf, b, 20 + i * rs) for i in range(n)}
            st = b[20 + n * rs:]
            return rows, (lambda o: st[o:st.find(b'\0', o)].decode('latin1') if 0 < o < len(st) else '')


cdi, s1 = table('CreatureDisplayInfo.dbc')
cmd, s2 = table('CreatureModelData.dbc')
cdx, s3 = table('CreatureDisplayInfoExtra.dbc')
models = {k: s2(v[2]) for k, v in cmd.items()}
use = collections.defaultdict(list)
for d, r in cdi.items():
    use[r[1]].append(d)
print('--- client models with worgen / gilnea / mastiff / crow in the path')
for k, p in sorted(models.items()):
    l = p.lower()
    if any(w in l for w in ('worgen', 'gilnea', 'mastiff', 'crow\\', 'crowboar', 'crow.', 'hound')):
        ds = use.get(k, [])
        ex = sum(1 for d in ds if cdi[d][3])
        print('  model %6d %-62s displays %4d (humanoid %d) e.g. %s' % (k, p, len(ds), ex, ds[:5]))
print('--- humanoid looks whose baked texture name mentions gilne / worgen')
hits = []
for k, r in cdx.items():
    t = s3(r[-1])
    if any(w in t.lower() for w in ('gilne', 'worgen')):
        hits.append((k, r[1], r[2], t))
print(len(hits), hits[:6])
# displays 29200..31200 / 36000..39000 present in the client (Cataclysm era ids)
for lo, hi in ((29250, 29650), (30200, 30220), (36700, 36800)):
    got = [d for d in range(lo, hi) if d in cdi]
    print('client display ids in', lo, hi, len(got), got[:6], [models.get(cdi[d][1], '')[-30:] for d in got[:3]])
pickle.dump((cdi.keys() and None), open(r'D:\_zsdc\gil\b1\x.pkl', 'wb'))
