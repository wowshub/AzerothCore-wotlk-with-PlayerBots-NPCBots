# -*- coding: utf-8 -*-
"""Read only: did any delivered install SQL delete or rewrite stock template rows? Compare every package SQL with the base ids."""
import io, os, sys, re, glob, pickle, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
R = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendcode\AzerothCore-wotlk-with-PlayerBots-NPCBots\data\sql\base\db_world'
KEYS = {'creature_template': 'entry', 'creature_template_model': 'CreatureID', 'creature_template_addon': 'entry', 'creature_equip_template': 'CreatureID', 'gameobject_template': 'entry',
        'quest_template': 'ID', 'item_template': 'entry', 'creature_loot_template': 'Entry', 'gameobject_loot_template': 'Entry'}
stock = {}
for t, k in KEYS.items():
    s = open(os.path.join(R, t + '.sql'), encoding='utf-8', errors='replace').read()
    body = s[s.index('CREATE TABLE `%s`' % t):]
    cols = re.findall(r'^\s+`(\w+)`\s', body[:body.index(') ENGINE')], re.M)
    assert cols[0].lower() == k.lower(), (t, cols[0])
    data = s[s.index('INSERT INTO `%s`' % t):]
    stock[t] = {int(m) for m in re.findall(r'^\s*\((\d+),', data, re.M)}
    print('%-26s stock ids %6d' % (t, len(stock[t])))
files = glob.glob(r'D:\000rebornWOW\000RebornWOWHighForkPRO\000Ascendupdate\000Ascendupdate202611*\claudefix_*\*SQL*\*.sql')
files = [f for f in files if '撤销' not in f and 'undo' not in os.path.basename(f).lower()]
hits = collections.defaultdict(set)
for f in files:
    text = open(f, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'DELETE\s+FROM\s+`?(\w+)`?\s+WHERE\s+`?(\w+)`?\s+(?:IN\s*\(([\d,\s]+)\)|=\s*(\d+))([^;]*);', text, re.I):
        t, col, many, one, rest = m.groups()
        if t not in KEYS or col.lower() != KEYS[t].lower() or re.search(r'\bAND\b', rest, re.I):
            continue
        ids = {int(x) for x in re.findall(r'\d+', many or one)}
        bad = ids & stock[t]
        if bad:
            hits[f.split(os.sep)[-3], os.path.basename(f), t] |= bad
print('scripts scanned', len(files))
print('unconditional DELETEs that hit stock rows:')
for (pkg, name, t), ids in sorted(hits.items()):
    print('  ', pkg[10:70], '|', name, '|', t, sorted(ids)[:14], 'total', len(ids))
if not hits:
    print('   none')
