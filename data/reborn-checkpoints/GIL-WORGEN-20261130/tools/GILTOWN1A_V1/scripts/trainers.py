# -*- coding: utf-8 -*-
"""Read only: full class trainers, weapon masters and stable masters in the base world, and the classes race 124 can play."""
import struct, sys

exec(open(r'D:\_zsdc\gil\vendors\find.py', encoding='utf-8').read().split("friendly = {")[0])
q = collections.Counter(r['id'] for t in ('creature_queststarter', 'creature_questender') for r in load(t))
model = {}
for r in load('creature_template_model'):
    model.setdefault(r['CreatureID'], r['CreatureDisplayID'])


def dbc(n):
    b = open(r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend\Data\dbc' + chr(92) + n, 'rb').read()
    _, c, nf, rs, ss = struct.unpack_from('<4sIIII', b)
    return b, c, nf, rs


b, c, nf, rs = dbc('CharBaseInfo.dbc')
print('classes of race 124', sorted(b[20 + i * rs + 1] for i in range(c) if b[20 + i * rs] == 124), '| race 16', sorted(b[20 + i * rs + 1] for i in range(c) if b[20 + i * rs] == 16))
tr = {r['Id']: r for r in load('trainer')}
spells = collections.Counter(r['TrainerId'] for r in load('trainer_spell'))
dt = {r['CreatureId']: r['TrainerId'] for r in load('creature_default_trainer')}
count = collections.Counter(r['id1'] for r in load('creature'))
where = {}
for r in load('creature'):
    where.setdefault(r['id1'], r['map'])
alliance = {'11', '12', '35', '55', '57', '64', '79', '80', '84', '875', '1076', '1097', '1594', '1638', '1639', '1640', '123', '371', '1575'}
by = collections.defaultdict(list)
for e, t in dt.items():
    r, x = ct.get(e), tr.get(t)
    if not r or not x or r['faction'] not in alliance or not count[e]:
        continue
    kind = x['Type']
    key = ('class', x['Requirement']) if kind == '0' else ('type%s' % kind, x['Requirement'])
    by[key].append((q[e], -spells[t], int(e), r['name'], zh.get(e, ('', ''))[0], r['faction'], r['npcflag'], where.get(e), model.get(e), t, spells[t]))
for cl in ('1', '2', '3', '4', '5', '7', '8', '9', '11'):
    got = sorted(by[('class', cl)], key=lambda v: (v[1], v[0], v[7] != '0', v[2]))
    print('class', cl, 'quests/spells/entry/name/faction/map')
    for v in got[:5]:
        print('    q%d spells %d  %d %s %s faction %s npcflag %s map %s trainer %s' % (v[0], v[10], v[2], v[3], v[4], v[5], v[6], v[7], v[9]))
for e in ('11865', '11867', '11866', '13084', '1198', '2810', '6749', '9985', '11069', '10052', '1213'):
    r = ct.get(e)
    if r:
        t = dt.get(e)
        print(e, r['name'], zh.get(e), 'faction', r['faction'], 'npcflag', r['npcflag'], 'quests', q[e], 'trainer', t, t and spells[t], 'goods', [items[i]['name'] for i in vend.get(e, [])][:8], 'map', where.get(e))
print('stable masters', [(r['entry'], r['name'], r['faction']) for r in ct.values() if int(r['npcflag']) & 4194304 and r['faction'] in ('12', '11') and not q[r['entry']] and where.get(r['entry']) == '0'][:6])
