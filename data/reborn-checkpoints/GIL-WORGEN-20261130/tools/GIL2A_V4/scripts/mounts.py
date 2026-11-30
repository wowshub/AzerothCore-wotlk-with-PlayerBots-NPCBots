# -*- coding: utf-8 -*-
"""Read only: which batch 1 creatures ride, and how else the retail data dresses them (addon rows I did not carry over)."""
import io, sys, pickle, collections, csv

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
D = pickle.load(open(r'D:\_zsdc\gil\b1\data.pkl', 'rb'))
S = pickle.load(open(r'D:\_zsdc\gil\b1\sql.pkl', 'rb'))
U = D['world']
A = pickle.load(open(r'D:\_zsdc\gil\retail654.pkl', 'rb'))
spawns = {r['guid']: r for r in D['spawns'] + [r for r in A['creature'] if r['id'] == '35840']}
ours = {str(e) for e in S['names']}
nz = lambda r: {k: v for k, v in r.items() if v not in ('0', 'NULL', "''", '', None) and k not in ('VerifiedBuild',)}
print('--- creature_template_addon for batch creatures')
for r in U.get('creature_template_addon', []):
    if r['entry'] in ours and (set(nz(r)) - {'entry', 'SheathState'}):
        print('  ', S['names'][int(r['entry'])], nz(r))
print('--- per spawn addon rows with a mount, stand state, emote, aura or path')
for r in U.get('creature_addon', []):
    s = spawns.get(r['guid'])
    if not s or s['id'] not in ours:
        continue
    d = nz(r)
    if set(d) - {'guid', 'SheathState', 'PvPFlags'}:
        print('  ', S['names'][int(s['id'])][:34], 'phase', s['PhaseId'], (round(float(s['position_x'])), round(float(s['position_y']))), {k: v for k, v in d.items() if k != 'guid'})
print('--- every retail 654 spawn of the two princes and the guards')
for e in ('34850', '34913'):
    for r in A['creature']:
        if r['id'] == e:
            print('  ', e, r['guid'], r['PhaseId'], r.get('position_x'), r.get('position_y'), r.get('position_z'), {k: r[k] for k in r if k.lower() in ('modelid', 'equipment_id', 'unit_flags', 'npcflag')})
print('--- creature_addon columns', list(U['creature_addon'][0]))
