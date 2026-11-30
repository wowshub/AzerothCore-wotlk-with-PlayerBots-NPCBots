# -*- coding: utf-8 -*-
"""Read only: key fields of the stock vehicle spells in the server Spell.dbc, and the seats of the vehicles."""
import io, sys, struct

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
SRV = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend\Data\dbc' + '\\'


def tab(name):
    b = open(SRV + name, 'rb').read()
    _, n, nf, rs, ss = struct.unpack_from('<4sIIII', b)
    st = b[20 + n * rs:]
    return {struct.unpack_from('<I', b, 20 + i * rs)[0]: struct.unpack_from('<%di' % (rs // 4), b, 20 + i * rs) for i in range(n)}, (lambda o: st[o:st.find(b'\0', o)].decode('utf-8', 'replace')), nf


sp, s, nf = tab('Spell.dbc')
rng, _, _ = tab('SpellRange.dbc')
flt = lambda v: struct.unpack('<f', struct.pack('<i', v))[0]
print('spell fields', nf)
for i in (53114, 53110, 53112, 66456, 67195, 68503, 46598, 52435, 53173):
    r = sp.get(i)
    if not r:
        print(i, 'missing')
        continue
    ri = r[46]
    print(i, s(r[136]) or s(r[140]), '| effects', r[71:74], 'base', r[80:83], 'targetsA', r[86:89], 'targetsB', r[89:92], 'radius', r[92:95], 'aura', r[95:98], 'trigger', r[116:119],
          '| cast', r[28], 'cd', r[29], r[30], 'power', r[41], r[42], 'range', (flt(rng[ri][1]), flt(rng[ri][3])) if ri in rng else ri, 'speed', round(flt(r[47]), 1), 'attr', hex(r[4] & 0xFFFFFFFF), 'visual', r[131])
veh, _, vf = tab('Vehicle.dbc')
seat, _, sf = tab('VehicleSeat.dbc')
for v in (139, 156, 447, 976):
    r = veh.get(v)
    if r:
        seats = [x for x in r[6:14] if x]
        print('vehicle', v, 'flags', hex(r[1]), 'pitch', round(flt(r[3]), 2), round(flt(r[4]), 2), 'seats', seats)
        for x in seats[:2]:
            q = seat[x]
            print('   seat', x, 'flags', hex(q[1] & 0xFFFFFFFF), 'attachment', q[2], 'offset', [round(flt(a), 1) for a in q[3:6]])
