# -*- coding: utf-8 -*-
"""Read only: spell 68996 in the effective client Spell.dbc, and anything on the server bound to it."""
import io, os, sys, struct, glob, re

exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])
c = dict(carriers('DBFilesClient' + B + 'Spell.dbc'))
print('client carriers', [a for a in c if 'enUS' not in a])
for ar_ in [a for a in ('Patch-YB.mpq', 'Patch-YD.mpq', 'Patch-YJ.mpq', 'Patch-XB.mpq', 'Patch-XA.mpq', 'Patch-X.mpq') if a in c][:3]:
    blob = c[ar_]
    _, n, nf, rs, ss = struct.unpack_from('<4sIIII', blob)
    sb = blob[20 + n * rs:]
    for i in range(n):
        off = 20 + i * rs
        sid = struct.unpack_from('<I', blob, off)[0]
        if sid == 68996:
            f = struct.unpack_from('<%dI' % nf, blob, off)
            st = lambda o: sb[o:sb.index(b'\0', o)].decode('utf-8', 'replace')
            names = [st(f[k]) for k in range(136, 152) if f[k]]
            print(ar_, 'has 68996', names[:2], 'attr', hex(f[4]), 'icon', f[133], 'effects', f[71:74])
            break
    else:
        print(ar_, 'no 68996')
W = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
hits = []
for p in glob.glob(os.path.join(W, 'beascendcode', 'AzerothCore-wotlk-with-PlayerBots-NPCBots', 'data', 'sql', '**', 'spell_script_names*.sql'), recursive=True) + glob.glob(os.path.join(W, '000Ascendupdate', '*', '*', '**', '*.sql'), recursive=True)[:0]:
    if re.search(r'\(68996\b', open(p, encoding='utf-8', errors='replace').read()):
        hits.append(p)
print('spell_script_names bindings for 68996:', hits)
for p in glob.glob(os.path.join(W, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend', 'lua_scripts', '**', '*.lua'), recursive=True):
    s = open(p, encoding='utf-8', errors='replace').read()
    if '68996' in s or re.search(r'getRace\(\)\s*==\s*124|GetRace\(\)\s*==\s*124', s):
        print('lua mentions', os.path.basename(p))
