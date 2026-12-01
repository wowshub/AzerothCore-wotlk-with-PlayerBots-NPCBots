# -*- coding: utf-8 -*-
"""Candidate starter equipment in the base database: plain armour and weapons any class/race may use, required level 1-10."""
import io, sys, os, json, re
exec(open(r'D:\_zsdc\cls\classq.py', encoding='utf-8').read().split("cls = {}")[0])
out = []
for r in rows('item_template'):
    i = int(r['entry'])
    q, cls, sub, inv = int(r['Quality']), int(r['class']), int(r['subclass']), int(r['InventoryType'])
    req, ilvl = int(r['RequiredLevel']), int(r['ItemLevel'])
    if i > 25000 or q not in (0, 1) or cls not in (2, 4) or not inv or req > 10 or ilvl > 15 or ilvl < 2:
        continue
    if int(r['AllowableClass']) not in (-1, 32767, 262143, 1535) or int(r['AllowableRace']) not in (-1, 32767, 262143, 2147483647):
        continue
    if int(r['SellPrice']) <= 0 or not int(r['displayid']) or int(r['bonding']) not in (0, 2) or int(r['RequiredSkill']) or int(r['startquest']):
        continue
    name = r['name'].strip("'").replace("\\'", "'")
    if re.search(r'(?i)test|deprecated|monster|old|\bqa\b|unused|\[|zz', name):
        continue
    out.append(dict(i=i, q=q, cls=cls, sub=sub, inv=inv, req=req, ilvl=ilvl, name=name, armor=int(r['armor']), dmg=float(r['dmg_max1'])))
json.dump(out, open(r'D:\_zsdc\cls\gear.json', 'w', encoding='utf-8'), ensure_ascii=False)
print(len(out))
from collections import defaultdict
fam = defaultdict(list)
for o in out:
    if o['cls'] == 4:
        key = o['name'].rsplit(' ', 1)[0]
        fam[key].append(o)
for k, v in sorted(fam.items(), key=lambda x: (min(a['req'] for a in x[1]), x[0])):
    if len(v) >= 4:
        print('ARMOUR %-24s sub %s q %s req %d-%d ilvl %d-%d :' % (k, sorted({a['sub'] for a in v}), sorted({a['q'] for a in v}), min(a['req'] for a in v), max(a['req'] for a in v), min(a['ilvl'] for a in v), max(a['ilvl'] for a in v)),
              [(a['i'], a['inv']) for a in sorted(v, key=lambda a: a['inv'])])
w = [o for o in out if o['cls'] == 2 and o['req'] <= 5]
for o in sorted(w, key=lambda o: (o['sub'], o['req'], o['i']))[:90]:
    print('WEAPON', o['i'], o['name'][:30], 'sub', o['sub'], 'q', o['q'], 'req', o['req'], 'ilvl', o['ilvl'])
