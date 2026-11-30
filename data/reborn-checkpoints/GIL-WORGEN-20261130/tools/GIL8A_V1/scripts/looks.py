# -*- coding: utf-8 -*-
"""Read only: looks that earlier Gilneas batches gave the named people, and a few stock stand-ins."""
import io, sys, re, glob, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
name, model = {}, collections.defaultdict(list)
files = sorted(glob.glob(r'D:\_zsdc\gil\b*\sql\*.sql')) + sorted(glob.glob(r'D:\000rebornWOW\000RebornWOWHighForkPRO\000Ascendupdate\00*\claudefix_*GIL*\*\*.sql'))
for p in files:
    if 'undo' in p.lower() or u'撤销' in p:
        continue
    s = open(p, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r"INSERT INTO `creature_template` \(.*?VALUES\s*\n(.*?);\n", s, re.S):
        for e, n in re.findall(r"^\((\d+), '((?:[^'\\]|''|\\.)*)'", m.group(1), re.M):
            name[e] = n
    for m in re.finditer(r"INSERT INTO `creature_template_model` \(.*?\) VALUES\s*\n(.*?);\n", s, re.S):
        for e, i, d, sc in re.findall(r"^\((\d+), (\d+), (\d+), ([\d.]+)", m.group(1), re.M):
            if (d, sc) not in model[e]:
                model[e].append((d, sc))
for e, n in sorted(name.items(), key=lambda t: t[1]):
    if re.search(u'Liam|Genn|Greymane|Lorna|Krennan|Darius|Tobias|Crowley|Nightwind|Myriam|Almyra|Blake|Invader|Gwen', n):
        print(e, n, model.get(e))
D = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendcode\AzerothCore-wotlk-with-PlayerBots-NPCBots\data\sql\base\db_world' + '\\'
tm = open(D + 'creature_template.sql', encoding='utf-8', errors='replace').read()
mm = open(D + 'creature_template_model.sql', encoding='utf-8', errors='replace').read()
for want in ('Warsong Outrider', 'Orgrimmar Wolf Rider', 'Horde Demolisher', 'Demolisher', 'Siege Engine', 'Darnassus Sentinel', 'Darnassian Banker', 'Priestess A\'moora', 'Teldrassil Sentinel'):
    for e in re.findall(r"^\((\d+),[0-9,]*'%s'" % want.replace("'", "\\\\'"), tm, re.M)[:3]:
        print('stock', want, e, re.findall(r"^\(%s,(\d+),(\d+),([\d.]+)" % e, mm, re.M)[:3])
