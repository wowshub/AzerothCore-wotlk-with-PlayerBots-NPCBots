# -*- coding: utf-8 -*-
"""Read only: stock trainers, vendors, objects and reward items from the core's base world SQL -> q2/stock.pkl."""
import io, os, re, sys, pickle, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
CODE = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendcode\AzerothCore-wotlk-with-PlayerBots-NPCBots\data\sql\base\db_world'
VAL = re.compile(r"'(?:\\.|''|[^'\\])*'|[^,]+")


def table(t):
    s = open(os.path.join(CODE, t + '.sql'), encoding='utf-8', errors='replace').read()
    cols = re.findall(r'^\s+`(\w+)`\s', s[s.index('CREATE TABLE'):s.index(') ENGINE')], re.M)
    rows = []
    for m in re.finditer(r'^\s*\((.*)\)[,;]\s*$', s, re.M):
        vals = VAL.findall(m.group(1))
        if len(vals) == len(cols):
            rows.append(dict(zip(cols, [v.strip().strip("'") for v in vals])))
    assert rows, t
    return rows


ct = table('creature_template')
by = {int(r['entry']): r for r in ct}
tr = {int(r['CreatureId']): int(r['TrainerId']) for r in table('creature_default_trainer')}
vc = collections.Counter(int(r['entry']) for r in table('npc_vendor'))
for key in ('Blacksmith', 'Cook', 'Tailor', 'Leatherwork', 'Fish', 'Skinn', 'Enchant', 'Alchem', 'Herbal', 'Mining', 'First Aid', 'Physician'):
    got = [(e, by[e]['name'], by[e]['subname'], tr[e], by[e]['npcflag']) for e in tr if e in by and key.lower() in by[e]['subname'].lower()]
    got.sort(key=lambda g: (not g[2].startswith('Journeyman'), g[0]))
    print(key, got[:3])
for key in ('Innkeeper', 'General Goods', 'Trade Supplies', 'Trade Goods', 'Weapon Merchant', 'Blacksmithing Supplies', 'Staff', 'Food', 'Leatherworking Supplies', 'Armor'):
    got = [(e, by[e]['name'], by[e]['subname'], vc[e]) for e in vc if e in by and key.lower() in by[e]['subname'].lower() and e < 6000]
    print(key, sorted(got)[:4])
gt = table('gameobject_template')
for t, pat in (('19', 'Mailbox'), ('8', 'Anvil'), ('8', 'Forge'), ('8', 'Cook'), ('8', 'Campfire')):
    print(pat, [(r['entry'], r['name'], r['displayId'], r['Data0'], r['Data1']) for r in gt if r['type'] == t and pat.lower() in r['name'].lower()][:5])
for pat in ('Apple', 'Feather', 'Supply Crate', 'Note', 'Scroll', 'Corpse', 'Dead ', 'Wanted', 'Dust', 'Sparkl', 'Stolen', 'Sack'):
    print(pat, [(r['entry'], r['name'], r['type'], r['displayId'], r['size']) for r in gt if pat.lower() in r['name'].lower() and r['type'] in ('2', '3', '5', '10')][:8])
it = table('item_template')
ids = {int(r['entry']): r for r in it}
for i in (6889, 5469, 2674):
    print(i, ids[i]['name'], ids[i]['RequiredLevel'], ids[i]['class'])
q = [r for r in it if r['Quality'] == '2' and r['bonding'] == '1' and r['class'] in ('2', '4') and 9 <= int(r['ItemLevel']) <= 14 and int(r['RequiredLevel']) <= 8
     and int(r['entry']) < 20000 and r['AllowableClass'] == '-1' and not r['name'].startswith(('Monster', 'Test', 'Deprecated', 'OLD'))]
q.sort(key=lambda r: int(r['entry']))
print(len(q))
for r in q[:90]:
    print(r['entry'], r['name'], 'c%s s%s inv%s il%s' % (r['class'], r['subclass'], r['InventoryType'], r['ItemLevel']), end='; ')
pickle.dump(dict(items=ids and {k: v['name'] for k, v in ids.items()}, tr=tr, vc=dict(vc), gos={int(r['entry']): r for r in gt}), open(r'D:\_zsdc\forever\q2\stock.pkl', 'wb'))
