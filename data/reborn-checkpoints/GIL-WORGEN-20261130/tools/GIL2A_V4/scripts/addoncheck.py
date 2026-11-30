# -*- coding: utf-8 -*-
"""Read only: do the retail mount looks and the dress-up spells exist for client and server, and what are they."""
import io, os, sys, struct, re

exec(open(r'D:\_zsdc\gil\b1\client_looks.py', encoding='utf-8').read().split("models = {")[0])
J = os.path.join
S = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend\Data\dbc'


def table(b):
    _, n, nf, rs, ss = struct.unpack_from('<4sIIII', b)
    return {struct.unpack_from('<I', b, 20 + i * rs)[0]: struct.unpack_from('<%dI' % nf, b, 20 + i * rs) for i in range(n)}, b[20 + n * rs:]


scdi = table(open(J(S, 'CreatureDisplayInfo.dbc'), 'rb').read())[0]
for d in (2410, 14582):
    r = cdi.get(d)
    print('mount display', d, 'client', s2(cmd[r[1]][2]) if r else None, '| server', d in scdi)
sp, st = table(open(J(S, 'Spell.dbc'), 'rb').read())
for i in (29266, 52385, 52165):
    r = sp.get(i)
    if r:
        name = st[r[136]:st.find(b'\0', r[136])].decode('utf-8', 'replace')
        alt = next((st[r[k]:st.find(b'\0', r[k])].decode('utf-8', 'replace') for k in range(136, 153) if r[k]), '')
        print('spell', i, name or alt, '| effects', r[71:74], 'aura', r[95:98])
    else:
        print('spell', i, 'missing on the server')
cs = dict(carriers('DBFilesClient' + B + 'Spell.dbc'))
c = cs.get('Patch-XA.mpq') or cs.get('Patch-X.mpq')
if c:
    ids = table(c)[0]
    print('client spells present', {i: i in ids for i in (29266, 52385, 52165)})
base = open(r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendcode\AzerothCore-wotlk-with-PlayerBots-NPCBots\data\sql\base\db_world\creature_model_info.sql', encoding='utf-8', errors='replace').read()
for d in (2410, 14582):
    m = re.search(r'\(%d,([^)]*)\)' % d, base)
    print('creature_model_info', d, m.group(1) if m else 'not in base')
