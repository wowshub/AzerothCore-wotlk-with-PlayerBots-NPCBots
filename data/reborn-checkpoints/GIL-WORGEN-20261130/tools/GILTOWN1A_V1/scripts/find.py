# -*- coding: utf-8 -*-
"""Read only: stock vendors in the base world database that sell low level ammunition, weapons and armour."""
import io, re, sys, collections

sys.stdout.reconfigure(encoding='utf-8')
CODE = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendcode\AzerothCore-wotlk-with-PlayerBots-NPCBots\data\sql\base\db_world' + chr(92)


def load(t):
    s = open(CODE + t + '.sql', encoding='utf-8', errors='replace').read()
    cols = re.findall(r'^\s+`(\w+)`\s', s[s.index('CREATE TABLE'):s.index(') ENGINE')], re.M)
    out = []
    for m in re.finditer(r"^\s*\(((?:[^'()]|'(?:[^'\\]|\\.|'')*'|\([^()]*\))*)\)[,;]", s, re.M):
        vals = re.findall(r"'(?:[^'\\]|\\.|'')*'|[^,]+", m.group(1))
        if len(vals) == len(cols):
            out.append(dict(zip(cols, (v.strip().strip("'") for v in vals))))
    return out


ct = {r['entry']: r for r in load('creature_template')}
items = {r['entry']: r for r in load('item_template')}
vend = collections.defaultdict(list)
for r in load('npc_vendor'):
    if r['item'] in items:
        vend[r['entry']].append(r['item'])
spawn = collections.defaultdict(set)
for r in load('creature'):
    spawn[r['id1']].add((r['map'], r['zoneId'] if 'zoneId' in r else '0'))
zh = {}
for r in load('creature_template_locale'):
    if r['locale'] == 'zhCN':
        zh[r['entry']] = (r['Name'], r['Title'])
print('loaded', len(ct), len(items), len(vend))
friendly = {'11', '12', '35', '55', '57', '79', '80', '84', '123', '875', '534'}
cand = []
for e, lst in vend.items():
    r = ct.get(e)
    if not r or r['faction'] not in friendly or not int(r['npcflag']) & 128:
        continue
    c = collections.Counter()
    lv = []
    for i in lst:
        it = items[i]
        cls, sub = int(it['class']), int(it['subclass'])
        req = int(it['RequiredLevel'])
        lv.append(req)
        if cls == 6 and sub in (2, 3):
            c['arrow' if sub == 2 else 'bullet'] += 1
        elif cls == 2:
            c['ranged' if sub in (2, 3, 18) else 'melee'] += 1
        elif cls == 4 and sub in (1, 2, 3):
            c[{1: 'cloth', 2: 'leather', 3: 'mail'}[sub]] += 1
        elif cls == 4 and sub == 6:
            c['shield'] += 1
        elif cls == 11:
            c['quiver'] += 1
        elif cls == 1:
            c['bag'] += 1
        elif cls == 0:
            c['food'] += 1
        else:
            c['other'] += 1
    cand.append((e, r['name'], zh.get(e, ('', '')), c, max(lv), int(r['npcflag']), r['maxlevel'], len(lst)))
for kind, need in (('arrow', ('arrow', 'bullet')), ('ranged', ('ranged',)), ('melee', ('melee',)), ('cloth', ('cloth',)), ('leather', ('leather',)), ('mail', ('mail',)), ('food', ('food', 'bag'))):
    print('\n---', kind)
    got = [x for x in cand if all(x[3][k] for k in need[:1]) and x[4] <= 20]
    got.sort(key=lambda x: (-sum(1 for k in need if x[3][k]), -(x[5] & 4096 > 0), -x[3][need[0]], int(x[0])))
    for x in got[:9]:
        print(x[0], x[1], x[2][0], x[2][1], dict(x[3]), 'maxReq', x[4], 'repair' if x[5] & 4096 else '', 'maps', sorted(spawn[x[0]])[:2])
