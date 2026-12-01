# -*- coding: utf-8 -*-
"""Stock 3.3.5 class quests (level 8-20) in the base database: who gives them, where, and which races may take them."""
import io, sys, os
sys.path.insert(0, r'D:\_zsdc\wow12x')
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from sqlrows import split_rows
B = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendcode\claude-release-20261126\data\sql\base\db_world'


def rows(table):
    on, c = False, []
    for line in open(os.path.join(B, table + '.sql'), encoding='utf-8', errors='replace'):
        if line.startswith('CREATE TABLE `%s`' % table):
            on = True
        elif on and line.startswith(')'):
            on = False
        elif on and line.strip().startswith('`'):
            c.append(line.strip().split('`')[1])
        elif line.startswith('('):
            for r in split_rows(line):
                yield dict(zip(c, r))


unq = lambda v: v.strip("'").replace("\\'", "'")
cls = {}
for r in rows('quest_template_addon'):
    if int(r['AllowableClasses']):
        cls[int(r['ID'])] = (int(r['AllowableClasses']), int(r['PrevQuestID']))
q = {}
for r in rows('quest_template'):
    i = int(r['ID'])
    if i in cls and 8 <= int(r['MinLevel']) <= 20:
        q[i] = dict(title=unq(r['LogTitle']), min=int(r['MinLevel']), races=int(r['AllowableRaces']), spell=int(r.get('RewardSpell') or 0), dsp=int(r.get('RewardDisplaySpell') or 0))
disabled = {int(r['entry']) for r in rows('disables') if r['sourceType'] == '1'}
starters = {}
for r in rows('creature_queststarter'):
    if int(r['quest']) in q:
        starters.setdefault(int(r['quest']), []).append(int(r['id']))
need = {e for v in starters.values() for e in v}
names = {int(r['entry']): unq(r['name']) for r in rows('creature_template') if int(r['entry']) in need}
where = {}
for r in rows('creature'):
    e = int(r.get('id1') or r.get('id'))
    if e in need:
        m, x, y = int(r['map']), float(r['position_x']), float(r['position_y'])
        city = 'SW' if m == 0 and -9200 < x < -8200 and 200 < y < 1400 else 'ORG' if m == 1 and 1300 < x < 2400 and -4900 < y < -3900 else None
        where.setdefault(e, set()).add(city or 'map%d' % m)
CL = {1: 'Warrior', 2: 'Paladin', 4: 'Hunter', 8: 'Rogue', 16: 'Priest', 32: 'DK', 64: 'Shaman', 128: 'Mage', 256: 'Warlock', 1024: 'Druid'}
for mask, name in CL.items():
    mine = [(i, v) for i, v in q.items() if cls[i][0] == mask and i not in disabled and i in starters]
    city = [(i, v) for i, v in mine if any(where.get(e, set()) & {'SW', 'ORG'} for e in starters[i])]
    print('=====', name, 'quests lv8-20:', len(mine), '| started in SW/Org:', len(city))
    for i, v in sorted(city, key=lambda x: (x[1]['min'], x[0])):
        e = starters[i][0]
        spots = ','.join(sorted(set().union(*(where.get(x, set()) for x in starters[i])) & {'SW', 'ORG'}))
        print('  %5d L%d %-34s races %d spell %d | %s @%s prev %d' % (i, v['min'], v['title'][:34], v['races'], v['spell'] or v['dsp'], names.get(e, e)[:22], spots, cls[i][1]))
    other = sorted({(v['min'], v['title'][:30]) for i, v in mine if (i, v) not in city and (v['spell'] or v['dsp'])})
    if other:
        print('  elsewhere, with a spell reward:', other[:8])
