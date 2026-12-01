import re, sys, os, json, pickle
sys.path.insert(0, r'D:\_zsdc\wow12x')
from sqlrows import table_rows

W = r'D:\wow12\LoreWalkerTDB\world.sql'
H = r'D:\wow12\LoreWalkerTDB\hotfixes.sql'
_cols = {}


def cols(table, path=W):
    key = (table, path)
    if key in _cols:
        return _cols[key]
    on = False
    c = []
    for line in open(path, encoding='utf8', errors='replace'):
        if line.startswith('CREATE TABLE `%s` ' % table):
            on = True
            continue
        if on:
            if line.startswith(')'):
                break
            m = re.match(r'\s+`([^`]+)`', line)
            if m:
                c.append(m.group(1))
    _cols[key] = c
    return c


def rows(table, path=W):
    c = cols(table, path)
    for r in table_rows(path, table):
        if len(r) == len(c):
            yield dict(zip(c, r))


def unq(v):
    if v is None:
        return None
    if v == 'NULL':
        return None
    if len(v) >= 2 and v[0] == "'" and v[-1] == "'":
        s = v[1:-1]
        s = s.replace("''", "'")
        out = []
        i = 0
        while i < len(s):
            if s[i] == chr(92) and i + 1 < len(s):
                n = s[i + 1]
                out.append({'n': '\n', 'r': '\r', 't': '\t', '0': '\0', 'Z': '\x1a'}.get(n, n))
                i += 2
            else:
                out.append(s[i])
                i += 1
        return ''.join(out)
    return v


def sqlq(v):
    """re-quote a raw value for an INSERT (v is raw text as in the dump)."""
    return v
