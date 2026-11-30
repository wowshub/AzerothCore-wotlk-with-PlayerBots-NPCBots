# -*- coding: utf-8 -*-
"""Offline checks of ZEPHQ1 (executed inside build.py): column types, double run and undo in sqlite, the quest chain,
and the Lua script against stand-ins."""
t_ = subprocess.run([sys.executable, r'D:\_zsdc\gil\b1\typecheck.py', J(OUT, 'sql', '02_world_zephq1a_v1.sql')], capture_output=True, text=True, encoding='utf-8', errors='replace')
assert 'problems 0 distinct 0' in t_.stdout, t_.stdout[-2000:] + t_.stderr[-800:]
tables = sorted(used_tables | {'creature_loot_template', 'quest_request_items', 'quest_request_items_locale', 'game_graveyard'})
db = sqlite3.connect(':memory:')
for t in tables:
    db.execute('create table `%s` (%s)' % (t, ', '.join('`%s` default 0' % c for c in base_cols(t))))
db.execute('insert into game_graveyard (ID) values (127100)')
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
assert run(check)[0] == (0, 0, 0, 1)
want = [c[2] for c in checks]
first = run(install)
once = snapshot()
second = run(install)
assert first == second and list(first[0]) == want, (first, second, want)
assert snapshot() == once
assert run(check)[0] == (0, 0, 0, 1)
for t, key in (('creature', 'guid'), ('gameobject', 'guid'), ('creature_template', 'entry'), ('gameobject_template', 'entry')):
    assert not db.execute('select %s, count(*) from %s group by %s having count(*) > 1' % (key, t, key)).fetchall(), t
# every quest reachable, for every class the quest admits
for cls in (1, 2, 3, 4, 5, 7, 8, 9, 11):
    mask = 1 << (cls - 1)
    done, again = set(), True
    while again:
        again = False
        for i, p in PLAN.items():
            if i not in done and (not p[4] or p[4] & mask) and (not p[2] or p[2] in done):
                done.add(i)
                again = True
    blocked = [i for i, p in PLAN.items() if (not p[4] or p[4] & mask) and i not in done]
    assert not blocked, (cls, blocked)
    assert sum(1 for i, p in PLAN.items() if p[4] & mask) >= 1, ('class without a class quest', cls)
for i, p in PLAN.items():
    for who in (p[0], p[1]):
        assert db.execute('select count(*) from creature where id1=?', (who,)).fetchone()[0] >= 1 and db.execute('select npcflag from creature_template where entry=?', (who,)).fetchone()[0] & 2, (i, who)
    for e, n in p[6]:
        if e < 0:
            assert db.execute('select count(*) from gameobject where id=?', (-e,)).fetchone()[0] >= min(n, 8) and db.execute('select Data1 from gameobject_template where entry=?', (-e,)).fetchone()[0] == i, (i, e)
        elif e not in CREDITS:
            have = db.execute('select count(*) from creature where id1=?', (e,)).fetchone()[0]
            assert have >= min(n, 3), (i, e, have)
run(undo)
after = snapshot()
assert after == before, {t: (len(before[t]), len(after[t])) for t in tables if after[t] != before[t]}
print('sql: typecheck 0, double run and undo ok, chain reachable for 9 classes')
