# -*- coding: utf-8 -*-
"""Read only: for every look batch 1 needs: what the retail game draws, and what the client already has under that id."""
import io, os, sys, csv, struct, pickle, collections

exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])
J = os.path.join
D = pickle.load(open(r'D:\_zsdc\gil\b1\data.pkl', 'rb'))
U = D['world']
A = r'D:\_zsdc\wago_ach\data'
rd = lambda n: {r['ID']: r for r in csv.DictReader(open(J(A, n), encoding='utf-8-sig'))}
rdi, rmd, rex = rd('CreatureDisplayInfo.csv'), rd('CreatureModelData.csv'), rd('CreatureDisplayInfoExtra.csv')
cn = {r['entry']: r.get('Name', '').strip("'") for r in U['creature_template_locale'] if r.get('locale') in ("'zhCN'", 'zhCN')}
ce = {r['entry']: r['name'].strip("'") for r in U['creature_template']}
# entries of batch 1: everything in the square in the base phase and the two story phases, plus givers
WANT_PHASE = {'0', '40364', '40365'}
entries = {r['id'] for r in D['spawns'] if r['PhaseId'] in WANT_PHASE} | D['obj_npc'] | {'34850', '34863', '34913', '34936', '35840'}
disp = collections.defaultdict(list)
for m in U['creature_template_model']:
    if m['CreatureID'] in entries:
        disp[m['CreatureID']].append((m['CreatureDisplayID'], float(m['DisplayScale'] or 1)))


def table(name, arch_pref):
    c = dict(carriers('DBFilesClient' + B + name))
    for a in arch_pref:
        if a in c:
            b = c[a]
            _, n, nf, rs, ss = struct.unpack_from('<4sIIII', b)
            rows = {struct.unpack_from('<I', b, 20 + i * rs)[0]: struct.unpack_from('<%dI' % nf, b, 20 + i * rs) for i in range(n)}
            st = b[20 + n * rs:]
            return a, rows, (lambda o: st[o:st.find(b'\0', o)].decode('latin1') if 0 < o < len(st) else ''), nf
    raise SystemExit((name, list(c)))


ad, cdi, s1, nf1 = table('CreatureDisplayInfo.dbc', ('Patch-YB.mpq', 'Patch-XA.mpq', 'Patch-X.mpq'))
am, cmd, s2, nf2 = table('CreatureModelData.dbc', ('Patch-YB.mpq', 'Patch-XA.mpq', 'Patch-X.mpq'))
ax, cdx, s3, nf3 = table('CreatureDisplayInfoExtra.dbc', ('Patch-YB.mpq', 'Patch-XA.mpq', 'Patch-X.mpq'))
print('client tables: CDI', ad, len(cdi), '| CMD', am, len(cmd), '| Extra', ax, len(cdx))
rows = []
for e in sorted(entries, key=int):
    for d, scale in disp.get(e, []):
        r = rdi.get(d, {})
        model = rmd.get(r.get('ModelID'), {}).get('FileDataID')
        extra = r.get('ExtendedDisplayInfoID', '0')
        tv = [r.get('TextureVariationFileDataID_%d' % i, r.get('TextureVariationFileDataID[%d]' % i, '0')) for i in range(4)]
        c = cdi.get(int(d))
        cm = cmd.get(c[1]) if c else None
        path = s2(cm[2]) if cm else ''
        cex = c[3] if c else 0
        rows.append(dict(entry=e, name=ce.get(e), zh=cn.get(e), display=d, scale=scale, model=model, extra=extra, textures=tv, client=bool(c), client_model=path, client_extra=cex))
        print('%-6s %-26s display %-6s | retail model %-8s %s | client %s %s' % (e, (cn.get(e) or ce.get(e, ''))[:20], d, model, 'humanoid-extra ' + extra if extra != '0' else 'creature tex %s' % [t for t in tv if t != '0'],
                                                                          path if c else '(not in client)', 'extra %d' % cex if cex else ''))
pickle.dump(rows, open(r'D:\_zsdc\gil\b1\looks.pkl', 'wb'))
print('entries', len(entries), 'looks', len(rows), '| retail creature-type', sum(r['extra'] == '0' for r in rows), 'humanoid', sum(r['extra'] != '0' for r in rows), '| id already in client', sum(r['client'] for r in rows))
print('retail columns', list(next(iter(rdi.values())))[:40])
