# -*- coding: utf-8 -*-
"""Check every value of an install SQL against the running core's column types (base CREATE TABLE plus later changes)."""
import io, os, sys, re, glob

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
R = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendcode\AzerothCore-wotlk-with-PlayerBots-NPCBots\data\sql'
SQL = sys.argv[1]
text = open(SQL, encoding='utf-8').read()
tables = sorted(set(re.findall(r'(?:INSERT INTO|UPDATE) `(\w+)`', text)))
types = {}
COL = re.compile(r'^\s*`(\w+)`\s+([a-z]+)(?:\(([^)]*)\))?\s*(unsigned)?(.*?),?\s*$', re.I)
for t in tables:
    s = open(os.path.join(R, 'base', 'db_world', t + '.sql'), encoding='utf-8', errors='replace').read()
    body = s[s.index('CREATE TABLE `%s`' % t):]
    body = body[:body.index(') ENGINE')]
    for line in body.splitlines()[1:]:
        m = COL.match(line)
        if m:
            types[t, m.group(1)] = (m.group(2).lower(), m.group(3), bool(m.group(4)), 'NOT NULL' in m.group(5).upper())
for p in sorted(glob.glob(os.path.join(R, 'updates', 'db_world', '*.sql'))) + sorted(glob.glob(os.path.join(R, 'updates', 'pending_db_world', '*.sql'))):
    s = open(p, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'ALTER\s+TABLE\s+`?(\w+)`?\s+(.*?);', s, re.S | re.I):
        t = m.group(1)
        if t not in tables:
            continue
        for part in re.split(r',(?![^()]*\))', m.group(2)):
            q = part.strip()
            a = (re.match(r'(?i)(?:modify|add)\s+(?:column\s+)?`(\w+)`\s+([a-z]+)(?:\(([^)]*)\))?\s*(unsigned)?(.*)', q, re.S) or None)
            b = re.match(r'(?i)change\s+(?:column\s+)?`\w+`\s+`(\w+)`\s+([a-z]+)(?:\(([^)]*)\))?\s*(unsigned)?(.*)', q, re.S)
            a = b or a
            if a:
                types[t, a.group(1)] = (a.group(2).lower(), a.group(3), bool(a.group(4)), 'NOT NULL' in a.group(5).upper())
BITS = {'tinyint': 8, 'smallint': 16, 'mediumint': 24, 'int': 32, 'bigint': 64}


def values_of(chunk):
    """rows of a VALUES list: each a list of raw tokens"""
    rows, row, cur, depth, inq, i = [], None, '', 0, False, 0
    while i < len(chunk):
        ch = chunk[i]
        if inq:
            if ch == '\\':
                cur += chunk[i:i + 2]
                i += 2
                continue
            if ch == "'":
                if chunk[i + 1:i + 2] == "'":
                    cur += "''"
                    i += 2
                    continue
                inq = False
            cur += ch
        elif ch == "'":
            inq = True
            cur += ch
        elif ch == '(':
            depth += 1
            if depth == 1:
                row, cur = [], ''
            else:
                cur += ch
        elif ch == ')':
            depth -= 1
            if depth == 0:
                row.append(cur.strip())
                rows.append(row)
                row = None
            else:
                cur += ch
        elif ch == ',' and depth == 1:
            row.append(cur.strip())
            cur = ''
        elif ch == ';' and depth == 0:
            return rows, i
        else:
            if depth:
                cur += ch
        i += 1
    return rows, i


problems, checked = [], 0
for m in re.finditer(r'INSERT INTO `(\w+)` \(([^)]*)\) VALUES', text):
    t = m.group(1)
    cols = [c.strip().strip('`') for c in m.group(2).split(',')]
    rows, _ = values_of(text[m.end():])
    for r in rows:
        if len(r) != len(cols):
            problems.append('%s: %d values for %d columns: %s' % (t, len(r), len(cols), r[:3]))
            continue
        for c, v in zip(cols, r):
            if (t, c) not in types:
                problems.append('%s.%s: unknown column' % (t, c))
                continue
            kind, size, unsigned, notnull = types[t, c]
            checked += 1
            if v == 'NULL':
                if notnull:
                    problems.append('%s.%s: NULL in NOT NULL column' % (t, c))
                continue
            if v.startswith("'"):
                s = v[1:-1].replace("''", "'").replace("\\'", "'")
                if kind in ('varchar', 'char') and len(s) > int(size):
                    problems.append('%s.%s: text of %d characters in %s(%s)' % (t, c, len(s), kind, size))
                if kind in ('tinytext',) and len(s.encode()) > 255 or kind == 'text' and len(s.encode()) > 65535:
                    problems.append('%s.%s: text too long' % (t, c))
                if kind in BITS:
                    problems.append('%s.%s: text in a number column: %s' % (t, c, v[:30]))
                continue
            if re.match(r'^@\w+( \+ \d+)?$', v):
                continue
            try:
                n = float(v)
            except ValueError:
                problems.append('%s.%s: unreadable value %s' % (t, c, v[:40]))
                continue
            if kind in BITS:
                lo, hi = (0, 2 ** BITS[kind] - 1) if unsigned else (-2 ** (BITS[kind] - 1), 2 ** (BITS[kind] - 1) - 1)
                if not lo <= n <= hi:
                    problems.append('%s.%s: %s outside %s%s (%d..%d)' % (t, c, v, kind, ' unsigned' if unsigned else '', lo, hi))
            elif kind in ('float', 'double', 'decimal') and unsigned and n < 0:
                problems.append('%s.%s: negative in unsigned %s' % (t, c, kind))
# primary keys: no duplicate rows inside the file, and every omitted NOT NULL column has a default
for t in tables:
    s = open(os.path.join(R, 'base', 'db_world', t + '.sql'), encoding='utf-8', errors='replace').read()
    body = s[s.index('CREATE TABLE `%s`' % t):]
    body = body[:body.index(') ENGINE')]
    pk = re.search(r'PRIMARY KEY \(([^)]*)\)', body)
    keys = [k.strip().strip('`') for k in pk.group(1).split(',')] if pk else []
    required = [m.group(1) for m in (re.match(r'^\s*`(\w+)`\s+(.*?),?\s*$', l) for l in body.splitlines()[1:]) if m and 'NOT NULL' in m.group(2).upper() and 'DEFAULT' not in m.group(2).upper() and 'AUTO_INCREMENT' not in m.group(2).upper()]
    seen = {}
    for m in re.finditer(r'INSERT INTO `%s` \(([^)]*)\) VALUES' % t, text):
        cols = [c.strip().strip('`') for c in m.group(1).split(',')]
        for c in required:
            if c not in cols and not re.search(r"`%s` ADD `%s`" % (t, c), ''):
                problems.append('%s.%s: NOT NULL column without default is not given' % (t, c))
        rows, _ = values_of(text[m.end():])
        for r in rows:
            if keys and all(k in cols for k in keys):
                key = tuple(r[cols.index(k)] for k in keys)
                if key in seen:
                    problems.append('%s: duplicate primary key %s = %s' % (t, keys, key))
                seen[key] = 1
    if keys:
        print('    %-26s key %s rows %d' % (t, keys, len(seen)))
uniq = sorted(set(problems))
print(os.path.basename(SQL), '| tables', len(tables), '| values checked', checked, '| problems', len(problems), 'distinct', len(uniq))
for p in uniq[:40]:
    print('   ', p)
