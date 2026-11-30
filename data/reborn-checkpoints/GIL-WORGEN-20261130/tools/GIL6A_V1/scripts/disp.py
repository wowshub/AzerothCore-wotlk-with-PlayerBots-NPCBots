# -*- coding: utf-8 -*-
"""Read only: check candidate displays (model, race, sex) and find stock stand-ins for missing retail ones."""
import io, os, sys, re, struct, csv

sys.stdout.reconfigure(encoding='utf-8')
exec(open(r'D:\_zsdc\gil\vendors\find.py', encoding='utf-8').read().split("ct = {r['entry']")[0])
S = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend\Data\dbc' + chr(92)


def table(n):
    b = open(S + n, 'rb').read()
    _, c, nf, rs, ss = struct.unpack_from('<4sIIII', b)
    sb = b[20 + c * rs:]
    return {struct.unpack_from('<I', b, 20 + i * rs)[0]: struct.unpack_from('<%dI' % nf, b, 20 + i * rs) for i in range(c)}, lambda o: sb[o:sb.index(b'\0', o)].decode('utf-8', 'replace')


cdi, cs = table('CreatureDisplayInfo.dbc')
md, ms = table('CreatureModelData.dbc')
ex, xs = table('CreatureDisplayInfoExtra.dbc')
god, gs = table('GameObjectDisplayInfo.dbc')


def desc(d):
    r = cdi.get(d)
    if not r:
        return 'MISSING'
    x = ex.get(r[3])
    return '%s | %s | %s' % (ms(md[r[1]][2]).split(chr(92))[-1] if r[1] in md else '?', x and 'race %d sex %d' % (x[1], x[2]), [cs(v) for v in r[6:8] if v])


rows = lambda n: {r['ID']: r for r in csv.DictReader(open(r'D:\_zsdc\wago_ach\data\%s.csv' % n, encoding='utf-8-sig'))}
rcdi = rows('CreatureDisplayInfo')
rmd = rows('CreatureModelData')
for d in (5008, 21956, 955, 22185, 229, 21746, 33450, 30492, 33949, 33315, 30209, 30225, 33224, 30563, 4618, 712001, 712033, 712041, 11686):
    r = rcdi.get(str(d), {})
    print(d, desc(d), '| retail model', r.get('ModelID'), rmd.get(r.get('ModelID'), {}).get('FileDataID'))
for d in (6736, 9095, 317, 6957, 9130, 439, 33, 436, 255):
    print('go', d, gs(god[d][1]) if d in god else 'MISSING')
for w in ('wagon', 'carriage', 'stagecoach', 'cart'):
    hit = [(k, ms(v[2])) for k, v in md.items() if w in ms(v[2]).lower().split(chr(92))[-1]]
    for k, name in hit[:8]:
        print(w, 'model', k, name, 'displays', [d for d, r in cdi.items() if r[1] == k][:5])
for w in ('scroll', 'paper', 'toolbox', 'woodplank', 'lumber', 'planks', 'banner'):
    print(w, [(d, gs(r[1]).split(chr(92))[-1]) for d, r in sorted(god.items()) if w in gs(r[1]).split(chr(92))[-1].lower()][:6])
ct = {r['entry']: r for r in load('creature_template')}
model = {}
for r in load('creature_template_model'):
    model.setdefault(r['CreatureID'], []).append(int(r['CreatureDisplayID']))
for name in ('Crocolisk', 'Young Wetlands Crocolisk', 'Loch Crocolisk', 'Wetlands Crocolisk', 'Mosshide Ogre', 'Boulderfist Ogre', 'Splinter Fist Ogre', 'Crushridge Ogre', 'Lady Katrana Prestor', 'Countess ', 'Lady Beve', 'Duchess', 'Noblewoman', 'Mathrengyl', 'Tyrande', 'Dendrite Starblaze', 'Arch Druid', 'Priestess A\'moora', 'Sentinel Glynda'):
    hit = [(e, r['name']) for e, r in ct.items() if r['name'].startswith(name.replace("'", chr(92) + "'"))][:3]
    for e, n in hit:
        print(n, e, [(d, desc(d)) for d in model.get(e, [])[:2]])
