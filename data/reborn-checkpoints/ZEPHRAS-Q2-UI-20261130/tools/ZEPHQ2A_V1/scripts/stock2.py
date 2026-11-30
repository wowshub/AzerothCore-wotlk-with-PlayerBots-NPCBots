# -*- coding: utf-8 -*-
"""Read only: stock blood-elf looks for cultists, bandits and bandit bosses; skinning tables by level; object displays."""
import io, os, re, sys, pickle, struct, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
exec(open(r'D:\_zsdc\forever\q2\stock.py', encoding='utf-8').read().split('ct = table(')[0].replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", ''))
SRV = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend\Data\dbc'


def dbc(n):
    d = open(os.path.join(SRV, n), 'rb').read()
    _, c, nf, rs, ss = struct.unpack_from('<4sIIII', d)
    recs = {struct.unpack_from('<I', d, 20 + i * rs)[0]: struct.unpack_from('<%dI' % nf, d, 20 + i * rs) for i in range(c)}
    s = d[20 + c * rs:]
    return recs, lambda o: s[o:s.index(0, o)].decode('utf-8', 'replace')


cdi, _ = dbc('CreatureDisplayInfo.dbc')
extra, es = dbc('CreatureDisplayInfoExtra.dbc')
cmd, cs = dbc('CreatureModelData.dbc')
godi, _ = dbc('GameObjectDisplayInfo.dbc')
ct = table('creature_template')
cm = table('creature_template_model')
disp = collections.defaultdict(list)
for r in cm:
    disp[int(r['CreatureID'])].append(int(r['CreatureDisplayID']))
for pat in ('Sunfury Blood Warrior', 'Sunfury Magister', 'Sunfury Bloodwarder', 'Sunfury Archer', 'Sunfury Conjurer', 'Sunfury Warlock', 'Wretched Thug', 'Wretched Hooligan', 'Wretched Urchin',
            'Wretched Captive', 'Eversong', 'Dawnblade', 'Shadowsword'):
    got = collections.OrderedDict()
    for r in ct:
        if r['name'].startswith(pat):
            for d in disp[int(r['entry'])]:
                m = cdi.get(d)
                if m and m[3] and m[3] in extra:
                    got[d] = (r['name'], extra[m[3]][1], extra[m[3]][2])       # race, sex
    print(pat, list(got.items())[:10])
sk = {}
for lvl in range(3, 12):
    c = collections.Counter(int(r['skinloot']) for r in ct if int(r['skinloot'] or 0) and r['type'] == '1' and r['minlevel'] == str(lvl) and int(r['entry']) < 6000)
    sk[lvl] = c.most_common(1)[0][0] if c else 0
print('skinning by level', sk)
print('object displays', [(d, d in godi) for d in (1928, 3651, 250, 323, 220, 211, 17)])
pickle.dump(dict(skin=sk), open(r'D:\_zsdc\forever\q2\stock2.pkl', 'wb'))
