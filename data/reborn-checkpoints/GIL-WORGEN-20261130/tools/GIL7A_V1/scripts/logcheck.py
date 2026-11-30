# -*- coding: utf-8 -*-
"""Read only: lines in the last server run's logs that name any creature, object or quest we ship for map 12654."""
import io, os, re, glob, sys, time, collections

sys.stdout.reconfigure(encoding='utf-8')
S = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend'
ids = collections.defaultdict(set)
for p in glob.glob(r'D:\_zsdc\gil\*\sql\02*.sql') + glob.glob(r'D:\_zsdc\gil\sql\*.sql'):
    s = open(p, encoding='utf-8', errors='replace').read()
    tag = os.path.basename(os.path.dirname(os.path.dirname(p)))
    for table, kind in (('creature_template', 'creature'), ('gameobject_template', 'object'), ('quest_template', 'quest')):
        a = s.find('INSERT INTO `%s` (' % table)
        while a >= 0:
            for e in re.findall(r'^\((\d+), ', s[a:s.find(';\n', a)], re.M):
                ids[int(e)].add('%s %s' % (kind, tag))
            a = s.find('INSERT INTO `%s` (' % table, a + 10)
print('own ids', len(ids))
for name in ('Errors.log', 'Server.log'):
    p = os.path.join(S, 'logs', name)
    lines = open(p, encoding='utf-8', errors='replace').read().splitlines()
    print('\n==', name, time.strftime('%m-%d %H:%M', time.localtime(os.path.getmtime(p))), len(lines), 'lines')
    hits, seen = [], collections.Counter()
    for l in lines:
        nums = {int(n) for n in re.findall(r'(?<![\d.])(\d{4,7})(?![\d.])', l)}
        own = [n for n in nums if n in ids]
        low = l.lower()
        if (own and re.search(r'quest|creature|gameobject|entry|template|display|spawn|guid|loot|equip|faction|model|gossip', low)) or 'gilneas' in low or ('lua' in low and re.search(r'error|attempt', low)):
            key = re.sub(r'\d+', '#', l)[:150]
            seen[key] += 1
            if seen[key] <= 3:
                hits.append(l[:300])
    for h in hits[:80]:
        print(h)
    print('matched lines', sum(seen.values()), 'kinds', len(seen))
