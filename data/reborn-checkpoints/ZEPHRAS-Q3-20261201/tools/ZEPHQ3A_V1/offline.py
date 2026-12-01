# -*- coding: utf-8 -*-
"""Offline checks of ZEPHQ3A (executed inside build.py): column types, double run and undo in sqlite, the quest chain,
givers, enders and targets."""
t_ = subprocess.run([sys.executable, r'D:\_zsdc\gil\b1\typecheck.py', J(OUT, 'sql', '02_world_zephq3a_v1.sql')], capture_output=True, text=True, encoding='utf-8', errors='replace')
assert 'problems 0 distinct 0' in t_.stdout, t_.stdout[-2000:] + t_.stderr[-800:]
tables = sorted(used_tables | {'creature_loot_template', 'quest_request_items', 'quest_request_items_locale', 'gameobject_queststarter', 'gameobject_questender', 'creature_model_info'})
mem = sqlite3.connect(':memory:')
for t in tables:
    mem.execute('create table `%s` (%s)' % (t, ', '.join('`%s` default 0' % c for c in base_cols(t))))
for i_ in B2['plan']:
    mem.execute('insert into quest_template (ID) values (%d)' % i_)
for e in old_talk:
    mem.execute('insert into creature_template (entry, npcflag, name) values (%d, 3, "earlier")' % e)
mem.execute("insert into creature (guid, id1, map, Comment) values (9000, 1, 0, 'stock')")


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
            var[m.group(1)] = mem.execute('select coalesce(max(guid),0) from %s' % m.group(2)).fetchone()[0]
            continue
        if s.startswith('SELECT IF('):
            continue
        for k in ('@spawn_limit', '@g', '@o'):
            s = re.sub(re.escape(k) + r'\b', str(var[k]), s)
        s = re.sub(r"'((?:[^'\\]|\\.|'')*)'", lambda m: "'" + m.group(1).replace("\\'", "''").replace('\\\\', '\\') + "'", s)
        last = mem.execute(s).fetchall()
    return last


snapshot = lambda: {t: sorted(map(repr, mem.execute('select * from `%s`' % t).fetchall())) for t in tables}
before = snapshot()
assert run(check)[0] == (0, 0, 0, 32), run(check)
want = [c[2] for c in checks]
first_ = run(install)
once = snapshot()
second = run(install)
assert first_ == second and list(first_[0]) == want, (first_, second, want)
assert snapshot() == once
assert run(check)[0] == (0, 0, 0, 32)
for t, key in (('creature', 'guid'), ('gameobject', 'guid'), ('creature_template', 'entry'), ('gameobject_template', 'entry')):
    assert not mem.execute('select %s, count(*) from %s group by %s having count(*) > 1' % (key, t, key)).fetchall(), t
done, again = set(B2['plan']), True
while again:
    again = False
    for i, p in PLAN.items():
        if i not in done and (not p[2] or p[2] in done):
            done.add(i)
            again = True
assert not set(PLAN) - done, set(PLAN) - done
everyone = collections.Counter(s_['entry'] for s_ in spawns + B1['spawns'] + B2['spawns'])
objects_ = collections.Counter(g[0] for g in gos)
for i, p in PLAN.items():
    for who in (p[0], p[1]):
        if who < 0:
            assert objects_[-who] >= 1, (i, who)
        else:
            assert everyone[who] >= 1, ('not on the map', i, who)
            if who in OWN:
                assert mem.execute('select npcflag from creature_template where entry=?', (who,)).fetchone()[0] & 2, ('no quest flag', i, who)
            else:
                assert who in old_talk, ('earlier giver without flag update', i, who)
    for e, n in p[5]:
        if e < 0:
            assert objects_[-e] >= n and mem.execute('select Data1 from gameobject_template where entry=?', (-e,)).fetchone()[0] == i, (i, e, objects_[-e])
        elif e in CREDITS:
            assert open(J(W, 'ZephrasBatch3.lua'), encoding='utf-8').read().count(str(e)), ('no script gives credit', i, e)
        else:
            row = mem.execute('select faction from creature_template where entry=?', (e,)).fetchone()
            hostile = row[0] if row else 14
            assert everyone[e] >= min(n, 2) and hostile in (14, 7), ('target', i, e, everyone[e], hostile)
            print('  target %d needs %d, spawned %d' % (e, n, everyone[e]))
run(undo)
after = snapshot()
assert after == before, {t: (len(before[t]), len(after[t])) for t in tables if after[t] != before[t]}
print('sql: typecheck 0, double run and undo ok, chain complete, every giver, ender and target present')
