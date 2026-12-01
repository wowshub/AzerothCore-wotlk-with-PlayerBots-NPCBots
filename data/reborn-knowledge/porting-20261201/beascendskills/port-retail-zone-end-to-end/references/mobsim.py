# -*- coding: utf-8 -*-
"""Estimate health and melee damage of the island monsters with the core formula, next to the stock creature of the same level."""
import io, sys, json, os, glob, re, statistics
exec(open(r'D:\_zsdc\cls\classq.py', encoding='utf-8').read().split("cls = {}")[0])
D = json.load(open(r'D:\_zsdc\cls\xp.json'))
st = {(int(r['level']), int(r['class'])): r for r in rows('creature_classlevelstats')}
stock = {}
for r in rows('creature_template'):
    lv = int(r['minlevel'])
    if lv <= 12 and int(r['maxlevel']) == lv and int(r['rank']) in (0, 1) and int(r['type']) in (1, 6, 7) and int(r['entry']) < 20000 and int(r['faction']) in (14, 16, 17, 7, 15, 38, 48):
        stock.setdefault((lv, int(r['rank'])), []).append((float(r['HealthModifier']), float(r['DamageModifier'])))
# our creature templates, with every column the SQL sets
unq = lambda v: v.strip().strip("'").replace("''", "'")
ours = {}
exec(open(r'D:\_zsdc\cls\xpsim.py', encoding='utf-8').read().split("def inserts(s, table):")[0].split("quests, mobs = {}, {}")[0].replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')\n", ''))
src = open(r'D:\_zsdc\cls\xpsim.py', encoding='utf-8').read()
exec(src[src.index('def inserts(s, table):'):src.index('for f in files:')])
for f in sorted(glob.glob(os.path.join(REL, 'customfixsql', 'world', 'exiles-reach', '*.sql'))):
    s = open(f, encoding='utf-8').read()
    for r in inserts(s, 'creature_template'):
        ours[int(r['entry'])] = r
HOSTILE = [150228, 150229, 160737, 161130, 165150, 151091, 150238, 162817, 152843, 153964, 160433, 160394, 156900, 153239, 9159801, 9159802, 9159803, 153581, 153266, 157300, 156814, 156501]


def numbers(level, ucls, hp, dmg):
    r = st[(level, ucls)]
    health = int(float(r['basehp0']) * hp + 0.5)
    base, ap = float(r['damage_base']), float(r['attackpower'])
    lo = (base + ap / 14) * dmg * 2.0
    hi = (base * 1.5 + ap / 14) * dmg * 2.0
    return health, lo, hi


for e in HOSTILE:
    r = ours.get(e)
    if not r:
        continue
    lv, uc, rank = int(r['minlevel']), int(r.get('unit_class', 1)), int(r.get('rank', 0))
    hp, dmg = float(r.get('HealthModifier', 1)), float(r.get('DamageModifier', 1))
    h, lo, hi = numbers(lv, uc, hp, dmg)
    s = stock.get((lv, rank)) or stock.get((lv, 0))
    sh, sd = statistics.median(a for a, _ in s), statistics.median(b for _, b in s)
    h2, lo2, hi2 = numbers(lv, uc, sh, sd)
    print('%7d L%-2d rank%d class%d hpmod %-5s dmgmod %-4s -> hp %5d hit %3.0f-%-3.0f per 2s | stock same level: hp %5d hit %3.0f-%-3.0f | %s' % (e, lv, rank, uc, hp, dmg, h, lo, hi, h2, lo2, hi2, unq(r['name'])[:26]))
pc = {}
try:
    for r in rows('player_class_stats'):
        if int(r['Class']) in (1, 8) and int(r['Level']) in (1, 4, 6, 8, 10):
            pc[(int(r['Class']), int(r['Level']))] = (r.get('BaseHP'), r.get('Stamina'))
    print('player base hp / stamina (warrior, mage):', sorted(pc.items()))
except Exception as ex:
    print('player stats not read', ex)
