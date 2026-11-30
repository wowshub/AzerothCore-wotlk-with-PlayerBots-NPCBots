# -*- coding: utf-8 -*-
"""Read only: the stock rows (base SQL) and every later core update touching the creature / object ids batch 1 writes,
so that nothing stock is overwritten and what was overwritten can be restored."""
import io, os, sys, re, glob, pickle

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
CODE = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendcode\AzerothCore-wotlk-with-PlayerBots-NPCBots'
R = os.path.join(CODE, 'data', 'sql')
S = pickle.load(open(r'D:\_zsdc\gil\b1\sql.pkl', 'rb'))
CRE = sorted(S['names'])
GOS = [195306, 195327, 202591, 195578, 195581]
QUESTS = [14078, 14091, 14093, 14094, 14098, 14099]
TABLES = {'creature_template': ('entry', CRE), 'creature_template_model': ('CreatureID', CRE), 'creature_template_locale': ('entry', CRE), 'creature_template_addon': ('entry', CRE),
          'creature_equip_template': ('CreatureID', CRE), 'creature_loot_template': ('Entry', [34884]), 'gameobject_template': ('entry', GOS), 'gameobject_template_locale': ('entry', GOS),
          'gameobject_loot_template': ('Entry', [195306]), 'quest_template': ('ID', QUESTS), 'creature_queststarter': ('quest', QUESTS), 'creature_questender': ('quest', QUESTS),
          'gameobject_template_addon': ('entry', GOS)}


def tuples(text, start):
    """parse rows following VALUES"""
    out, row, cur, depth, inq, i = [], None, '', 0, False, start
    while i < len(text):
        ch = text[i]
        if inq:
            if ch == '\\':
                cur += text[i:i + 2]
                i += 2
                continue
            if ch == "'":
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
                out.append(row)
            else:
                cur += ch
        elif ch == ',' and depth == 1:
            row.append(cur.strip())
            cur = ''
        elif ch == ';' and depth == 0:
            return out
        elif depth:
            cur += ch
        i += 1
    return out


found = {}
for table, (key, ids) in TABLES.items():
    p = os.path.join(R, 'base', 'db_world', table + '.sql')
    if not os.path.exists(p):
        print('no base file', table)
        continue
    s = open(p, encoding='utf-8', errors='replace').read()
    body = s[s.index('CREATE TABLE `%s`' % table):]
    cols = re.findall(r'^\s+`(\w+)`\s', body[:body.index(') ENGINE')], re.M)
    k = cols.index(key)
    rows, n = [], 0
    for m in re.finditer(r'INSERT INTO `%s`[^;]*?VALUES' % table, s):
        got = tuples(s, m.end())
        n += len(got)
        rows += [r for r in got if r[k].isdigit() and int(r[k]) in ids]
    found[table] = (cols, rows)
    print('%-28s stock rows parsed %6d | ids we write that exist in stock: %s' % (table, n, sorted({int(r[k]) for r in rows})))
# later updates that mention the two stock creatures
print('--- core updates touching 4075 or 6368 in these tables')
for p in sorted(glob.glob(os.path.join(R, 'updates', 'db_world', '*.sql'))) + sorted(glob.glob(os.path.join(CODE, 'modules', '*', 'data', 'sql', '**', '*world*', '*.sql'), recursive=True)):
    s = open(p, encoding='utf-8', errors='replace').read()
    for stmt in s.split(';'):
        if re.search(r'creature_(template(_model|_addon|_locale)?|equip_template)\b', stmt) and re.search(r'(?<![\d.])(4075|6368)(?![\d.])', stmt) and re.search(r'(?i)`?(entry|CreatureID)`?\s*(=|IN)|\(\s*(4075|6368)\s*,', stmt):
            print('  ', os.path.relpath(p, CODE)[-70:], '|', ' '.join(stmt.split())[:260])
for t, (cols, rows) in found.items():
    for r in rows:
        print(t, dict((c, v) for c, v in zip(cols, r) if v not in ('0', "''", 'NULL')))
pickle.dump(found, open(r'D:\_zsdc\gil\gate\stock.pkl', 'wb'))
