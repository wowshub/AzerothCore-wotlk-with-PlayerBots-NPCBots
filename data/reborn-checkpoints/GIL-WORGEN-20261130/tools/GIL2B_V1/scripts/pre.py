# -*- coding: utf-8 -*-
"""Read only: equipment, poses and auras of the batch 2 creatures, which of those items and spells this server knows,
and whether the core can teach a spell from SmartAI."""
import io, os, sys, re, pickle, collections, struct

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
D = pickle.load(open(r'D:\_zsdc\gil\b2\data.pkl', 'rb'))
U = D['world']
unq = lambda s: '' if s in (None, 'NULL') else s.strip()[1:-1] if s.strip().startswith("'") else s.strip()
OWN = ['35112', '35115', '35118', '35232', '35233', '35456', '35457', '35504', '35509', '35839', '35869', '35870', '35871', '35872', '35873', '35874', '35912', '35914', '35915', '35916', '47091', '50474', '51947']
SPAWN_ONLY = ['4075', '4076', '14881', '39095', '50260']
CODE = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendcode\AzerothCore-wotlk-with-PlayerBots-NPCBots'
base = lambda t: open(J(CODE, 'data', 'sql', 'base', 'db_world', t + '.sql'), encoding='utf-8', errors='replace').read()


def ids(t):
    s = base(t)
    return {int(m) for m in re.findall(r'^\s*\((\d+),', s[s.index('INSERT INTO `%s`' % t):], re.M)}


stock_c, stock_i, stock_m = ids('creature_template'), ids('item_template'), ids('creature_model_info')
print('own entries that exist in stock (must be empty):', [e for e in OWN + ['44175'] if int(e) in stock_c])
print('spawn-only entries in stock:', [e for e in SPAWN_ONLY if int(e) in stock_c])
print('model info in stock for client displays 23960, 27770, 11686:', [d in stock_m for d in (23960, 27770, 11686)])
print('--- equipment')
for r in U['creature_equip_template']:
    if r['CreatureID'] in OWN:
        it = [r.get('ItemID%d' % i) for i in (1, 2, 3)]
        print(r['CreatureID'], r.get('ID'), it, 'known', [int(x) in stock_i if x != '0' else '-' for x in it])
here = [r for r in D['near'] if r['id'] in OWN + SPAWN_ONLY and r['_area'] in (34757, 34755)] + [r for r in D['mine'] if r['id'] in OWN]
guids = {r['guid']: r['id'] for r in here}
au = collections.Counter()
print('--- template addon')
for r in U['creature_template_addon']:
    if r['entry'] in OWN:
        v = {k: r.get(k) for k in ('mount', 'StandState', 'emote', 'auras', 'bytes1') if r.get(k) not in (None, '0', "''", 'NULL')}
        if v:
            print(r['entry'], v)
            au.update(unq(r.get('auras') or '').split())
print('--- spawn addon (entry, values) counts')
c = collections.Counter()
for r in U['creature_addon']:
    if r['guid'] in guids and guids[r['guid']] in OWN + ['39095']:
        v = tuple((k, r.get(k)) for k in ('mount', 'StandState', 'emote', 'auras') if r.get(k) not in (None, '0', "''", 'NULL'))
        if v:
            c[guids[r['guid']], v] += 1
            au.update(unq(r.get('auras') or '').split())
for k, n in sorted(c.items()):
    print(k, n)
sp = open(r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend\Data\dbc\Spell.dbc', 'rb').read()
_, n, nf, rs, ss = struct.unpack_from('<4sIIII', sp)
have = {struct.unpack_from('<I', sp, 20 + i * rs)[0] for i in range(n)}
print('auras', dict(au), '| known to server', {a: int(a) in have for a in au})
print('lesson spells known', {s: s in have for s in (100, 6178, 2098, 6760, 172, 6222, 1978, 13549, 122, 865, 589, 594, 8921, 8924)})
h = open(J(CODE, 'src', 'server', 'game', 'AI', 'SmartScripts', 'SmartScriptMgr.h'), encoding='utf-8', errors='replace').read()
print('smart actions mentioning learn/teach:', re.findall(r'(SMART_ACTION_\w*(?:LEARN|TEACH)\w*)\s*=\s*(\d+)', h))
print('smart event accepted quest:', re.findall(r'(SMART_EVENT_ACCEPTED_QUEST)\s*=\s*(\d+)', h))
s = base('smart_scripts')
print('smart_scripts columns', re.findall(r'^\s+`(\w+)`\s', s[s.index('CREATE TABLE'):s.index(') ENGINE')], re.M))
