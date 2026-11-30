# -*- coding: utf-8 -*-
"""Read only: the two forms spells in server and client Spell.dbc, race 124 data, and candidate human looks."""
import io, os, sys, struct

sys.stdout.reconfigure(encoding='utf-8')
D = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend\Data\dbc' + '\\'


def table(n):
    b = open(D + n, 'rb').read()
    _, c, nf, rs, ss = struct.unpack_from('<4sIIII', b)
    sb = b[20 + c * rs:]
    return {struct.unpack_from('<I', b, 20 + i * rs)[0]: struct.unpack_from('<%dI' % nf, b, 20 + i * rs) for i in range(c)}, lambda o: sb[o:sb.index(b'\0', o)].decode('utf-8', 'replace')


P, st = table('Spell.dbc')
for sid in (97709, 97710, 68996, 9001999, 68975, 68978, 87840):
    r = P.get(sid)
    if not r:
        print(sid, 'missing on server')
        continue
    print(sid, st(r[136]) or st(r[140]), '| attr %#x ex %#x ex2 %#x ex3 %#x' % (r[4], r[5], r[6], r[7]), 'cast', r[28], 'cd', r[29], r[30], 'effects', list(r[71:74]), 'targets', list(r[86:89]), 'aura', list(r[95:98]), 'misc', list(r[110:113]), 'icon', r[133], 'reqStance', r[12], r[14])
R, rst = table('ChrRaces.dbc')
for race in (1, 16, 124):
    r = R.get(race)
    print('race', race, r and (r[4], r[5]), r and rst(r[14]))
SL, _ = table('SkillLineAbility.dbc')
for r in SL.values():
    if r[2] in (97709, 97710):
        print('skill line ability spell', r[2], 'skill', r[1], 'racemask', r[3], 'classmask', r[4])
cdi, ds = table('CreatureDisplayInfo.dbc')
cdx, xs = table('CreatureDisplayInfoExtra.dbc')
for d in (712007, 712008, 712023, 712020, 712036, 4618, 4840, 1, 49, 50):
    r = cdi.get(d)
    x = r and cdx.get(r[3])
    print('display', d, r and ('model', r[1]), x and ('race', x[1], 'sex', x[2], 'items', list(x[8:19]), xs(x[20])))
