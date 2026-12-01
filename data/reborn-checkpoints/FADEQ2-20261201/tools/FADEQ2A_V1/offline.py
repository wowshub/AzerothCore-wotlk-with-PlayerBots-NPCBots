# -*- coding: utf-8 -*-
"""Offline checks (executed inside sql.py): column types, double run and undo in sqlite, chain, givers and targets."""
t_ = subprocess.run([sys.executable, r'D:\_zsdc\gil\b1\typecheck.py', J(OUT, 'sql', '02_world_fadeq2a_v1.sql')], capture_output=True, text=True, encoding='utf-8', errors='replace')
assert 'problems 0 distinct 0' in t_.stdout, t_.stdout[-2500:] + t_.stderr[-800:]
tables = sorted(used_tables)
mem = sqlite3.connect(':memory:')
for t in tables:
    mem.execute('create table `%s` (%s)' % (t, ', '.join('`%s` default 0' % c for c in base_cols(t))))
for i_ in range(927001, 927013):
    mem.execute('insert into quest_template (ID) values (%d)' % i_)
mem.execute('insert into creature_template (entry, npcflag, name) values (%d, 3, "rika")' % RIKA)
mem.execute("insert into creature (guid, id1, map, Comment) values (9000, 1, 0, 'stock')")
mem.execute("insert into gameobject (guid, id, map, Comment) values (9000, 1, 0, 'stock')")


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
assert run(check)[0] == (0, 0, 0, 0, 12), run(check)
first = run(install)
once = snapshot()
second = run(install)
assert first == second and list(first[0]) == want, (first, second, want)
assert snapshot() == once
assert run(check)[0] == (0, 0, 0, 0, 12), run(check)
for t, key in (('creature', 'guid'), ('gameobject', 'guid'), ('creature_template', 'entry'), ('gameobject_template', 'entry')):
    assert not mem.execute('select %s, count(*) from %s group by %s having count(*) > 1' % (key, t, key)).fetchall(), t
done, again = {927012}, True
while again:
    again = False
    for i, p in PLAN.items():
        if i not in done and p[2] in done:
            done.add(i)
            again = True
assert set(PLAN) <= done, set(PLAN) - done
count = collections.Counter(s[0] for s in spawns)
count[RIKA] += 1
objects_ = collections.Counter(g[0] for g in gos)
for i, p in PLAN.items():
    for who in (p[0], p[1]):
        assert count[who] >= 1 and mem.execute('select npcflag from creature_template where entry=?', (who,)).fetchone()[0] & 2, (i, who)
    for e, n in p[6]:
        if e < 0:
            assert objects_[-e] >= n and mem.execute('select Data1 from gameobject_template where entry=?', (-e,)).fetchone()[0] == i, (i, e)
        elif e == CREDIT:
            assert str(CREDIT) in lua and str(i) in lua
        else:
            assert count[e] >= n, (i, e, count[e])
        print('  quest %d target %d needs %d, placed %s' % (i, e, n, 'by script' if e == CREDIT else objects_[-e] if e < 0 else count[e]))
run(undo)
after = snapshot()
assert after == before, {t: (len(before[t]), len(after[t])) for t in tables if after[t] != before[t]}
print('sql: typecheck 0, double run and undo ok, chain complete, givers, enders and targets present')
