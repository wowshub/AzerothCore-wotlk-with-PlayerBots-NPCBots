# -*- coding: utf-8 -*-
"""Read only: are the shared tables on disk still carrying batch 1, and what has Codex added since."""
import io, os, sys, struct, glob, hashlib

exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])
J = os.path.join
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
SRV = J(WS, r'beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend\Data\dbc')
sha = lambda b: hashlib.sha256(b).hexdigest()[:12]


def ids(b):
    _, n, nf, rs, ss = struct.unpack_from('<4sIIII', b)
    return {struct.unpack_from('<I', b, 20 + i * rs)[0] for i in range(n)}


V4 = glob.glob(J(WS, '000Ascendupdate', '000Ascendupdate20261128', u'claudefix_*GIL2A_V4_*'))[0]
for name in ('CreatureDisplayInfo.dbc', 'CreatureModelData.dbc', 'CreatureDisplayInfoExtra.dbc', 'GameObjectDisplayInfo.dbc'):
    for a, b in carriers('DBFilesClient' + B + name):
        i = ids(b)
        print('client %-30s %-14s %s rows %6d | 712001 %s | 1001240 %s | 712020+ %s' % (name, a, sha(b), len(i), 712001 in i, 1001240 in i, sorted(x for x in i if 712020 <= x < 712100)[:5]))
    for sub in ('', 'zhCN'):
        b = open(J(SRV, sub, name), 'rb').read()
        i = ids(b)
        print('server %-30s %-14s %s rows %6d | 712001 %s | 1001240 %s | 712020+ %s' % (name, sub or 'root', sha(b), len(i), 712001 in i, 1001240 in i, sorted(x for x in i if 712020 <= x < 712100)[:5]))
CLIENT = u'C:\\000ref\\WarcraftXL试装_client'
al = open(J(CLIENT, 'Data', 'Retail', 'aliases_maps.csv'), 'rb').read()
print('aliases', sha(al), 'gate lines', b'310495;' in al, '| greymane line', b'1246857;' in al)
print('server lua RebornGilneas', os.path.exists(J(os.path.dirname(os.path.dirname(SRV)), 'lua_scripts', 'RebornGilneas.lua')))
