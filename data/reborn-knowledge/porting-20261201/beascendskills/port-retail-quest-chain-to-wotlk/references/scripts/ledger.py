import sys
sys.path.insert(0, r'D:\_zsdc\wow12x')
from er_lib import rows, unq
lo, hi = 59926, 60100
qt = {}
for r in rows('quest_template'):
    try: i = int(r['ID'])
    except: continue
    if lo <= i <= hi:
        qt[i] = r
add = {int(r['ID']): r for r in rows('quest_template_addon') if lo <= int(r['ID']) <= hi}
st, en = {}, {}
for t, d in (('creature_queststarter', st), ('creature_questender', en), ('gameobject_queststarter', st), ('gameobject_questender', en)):
    for r in rows(t):
        try: q = int(r['quest'])
        except: continue
        if lo <= q <= hi:
            d.setdefault(q, []).append(('g' if t.startswith('gameobject') else '') + r['id'])
obj = {}
for r in rows('quest_objectives'):
    try: q = int(r['QuestID'])
    except: continue
    if lo <= q <= hi:
        obj.setdefault(q, []).append('%s:%s x%s' % ({'0': 'npc', '1': 'item', '2': 'go', '3': 'currency', '4': 'spell', '5': 'obj'}.get(r['Type'], 'T' + r['Type']), r['ObjectID'], r['Amount']))
nm = {}
need = set()
for d in (st, en):
    for v in d.values():
        need.update(x for x in v if not x.startswith('g'))
for r in rows('creature_template'):
    if r['entry'] in need:
        nm[r['entry']] = unq(r['name'])
print('ID|title|prev|classes|races|start|end|objectives')
for i in sorted(qt):
    r = qt[i]; a = add.get(i, {})
    s = ','.join('%s(%s)' % (x, nm.get(x, '?')) for x in st.get(i, []))
    e = ','.join('%s(%s)' % (x, nm.get(x, '?')) for x in en.get(i, []))
    print('%d|%s|%s|%s|%s|%s|%s|%s' % (i, unq(r['LogTitle']), a.get('PrevQuestID'), a.get('AllowableClasses'), r.get('AllowableRaces'), s, e, '; '.join(obj.get(i, []))))
