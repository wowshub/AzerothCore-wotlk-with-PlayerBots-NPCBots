# -*- coding: utf-8 -*-
"""Offline checks of ZEPHQ2 (executed inside build.py): column types, double run and undo in sqlite, the quest chain,
and the Lua script against stand-ins."""
t_ = subprocess.run([sys.executable, r'D:\_zsdc\gil\b1\typecheck.py', J(OUT, 'sql', '02_world_zephq2a_v1.sql')], capture_output=True, text=True, encoding='utf-8', errors='replace')
assert 'problems 0 distinct 0' in t_.stdout, t_.stdout[-2000:] + t_.stderr[-800:]
tables = sorted(used_tables | {'creature_loot_template', 'quest_request_items', 'quest_request_items_locale', 'gameobject_queststarter', 'creature_template_movement', 'creature_template_addon', 'creature_model_info'})
db = sqlite3.connect(':memory:')
for t in tables:
    db.execute('create table `%s` (%s)' % (t, ', '.join('`%s` default 0' % c for c in base_cols(t))))
for i_ in B1['plan']:
    db.execute('insert into quest_template (ID) values (%d)' % i_)
db.execute("insert into creature (guid, id1, map, Comment) values (9000, 1, 0, 'stock')")


def statements(text):
    body = '\n'.join(l for l in text.splitlines() if not l.startswith('--'))
    out, cur, inq, i = [], '', False, 0
    while i < len(body):
        ch = body[i]
        if inq:
            if ch == '\\':
                cur += body[i:i + 2]
                i += 2
                continue
            if ch == "'":
                inq = False
        elif ch == "'":
            inq = True
        elif ch == ';':
            out.append(cur)
            cur = ''
            i += 1
            continue
        cur += ch
        i += 1
    return [s.strip() for s in out if s.strip()]


def run(text):
    var = {'@spawn_limit': 16777215, '@g': 0, '@o': 0}
    last = None
    for s in statements(text):
        if s.startswith('SET '):
            continue
        m = re.match(r'SELECT COALESCE\(MAX\(`guid`\), 0\) INTO (@\w+) FROM `(\w+)` WHERE `guid` < @spawn_limit', s)
        if m:
            var[m.group(1)] = db.execute('select coalesce(max(guid),0) from %s' % m.group(2)).fetchone()[0]
            continue
        if s.startswith('SELECT IF('):
            continue
        for k in ('@spawn_limit', '@g', '@o'):
            s = re.sub(re.escape(k) + r'\b', str(var[k]), s)
        s = re.sub(r"'((?:[^'\\]|\\.|'')*)'", lambda m: "'" + m.group(1).replace("\\'", "''").replace('\\\\', '\\') + "'", s)
        last = db.execute(s).fetchall()
    return last


snapshot = lambda: {t: sorted(map(repr, db.execute('select * from `%s`' % t).fetchall())) for t in tables}
before = snapshot()
assert run(check)[0] == (0, 0, 0, 25)
want = [c[2] for c in checks]
first = run(install)
once = snapshot()
second = run(install)
assert first == second and list(first[0]) == want, (first, second, want)
assert snapshot() == once
assert run(check)[0] == (0, 0, 0, 25)
for t, key in (('creature', 'guid'), ('gameobject', 'guid'), ('creature_template', 'entry'), ('gameobject_template', 'entry')):
    assert not db.execute('select %s, count(*) from %s group by %s having count(*) > 1' % (key, t, key)).fetchall(), t
# the chain: everything reachable from what batch 1 left done
done, again = set(B1['plan']), True
while again:
    again = False
    for i, p in PLAN.items():
        if i not in done and (not p[2] or p[2] in done):
            done.add(i)
            again = True
assert not set(PLAN) - done, set(PLAN) - done
one = lambda sql_, *a: db.execute(sql_, a).fetchone()[0]
all_spawned = {s_['entry'] for s_ in spawns} | {s_['entry'] for s_ in B1['spawns']}
for i, p in PLAN.items():
    for who in (p[0], p[1]):
        if who < 0:
            assert one('select count(*) from gameobject where id=?', -who) == 1 and one('select count(*) from gameobject_queststarter where id=? and quest=?', -who, i) == 1, (i, who)
        elif who in all_spawned and who in OWN:
            assert one('select npcflag from creature_template where entry=?', who) & 2, (i, who)
        else:
            assert who == 251366, (i, who)           # Aetheen, placed and flagged by batch 1
    for e, n in p[5]:
        if e < 0:
            assert one('select count(*) from gameobject where id=?', -e) >= min(n, 8) and one('select Data1 from gameobject_template where entry=?', -e) == i, (i, e, one('select count(*) from gameobject where id=?', -e))
        elif e == EAVES:
            assert i == 92528
        elif e == STONES:
            assert one('select count(*) from creature c join creature_template t on t.entry=c.id1 where t.KillCredit1=?', e) >= n, (i, e)
        elif e == FERAUU:
            assert one('select count(*) from creature_template where entry=? and faction=14', e) == 1
        elif i in (93461, 92596):
            assert e in (251903, 254089) and e in all_spawned
        else:
            have = sum(1 for s_ in spawns + B1['spawns'] if s_['entry'] == e) + (one('select count(*) from creature c join creature_template t on t.entry=c.id1 where t.KillCredit1=?', e))
            hostile = one('select faction from creature_template where entry=?', e) if e in OWN else 14
            assert have >= min(n, 3) and hostile in (14, 7), (i, e, have, hostile)
    for item, n in p[6]:
        assert one('select count(*) from creature_loot_template l join creature c on c.id1=l.Entry where l.Item=? and l.QuestRequired=1', item) >= n, (i, item)
run(undo)
after = snapshot()
assert after == before, {t: (len(before[t]), len(after[t])) for t in tables if after[t] != before[t]}
print('sql: typecheck 0, double run and undo ok, chain complete, every giver, ender, target and item source present')
