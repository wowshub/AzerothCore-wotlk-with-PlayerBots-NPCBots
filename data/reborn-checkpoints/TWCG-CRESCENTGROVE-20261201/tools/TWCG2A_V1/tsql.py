# Reads mysqldump text into rows with column names.
import re
def table(path, name):
    t = open(path, encoding='utf-8', errors='replace').read()
    cols = re.findall(r'^\s+`(\w+)` ', t[t.index('CREATE TABLE `%s`' % name):].split('ENGINE=')[0], re.M)
    rows, i = [], 0
    while True:
        i = t.find('INSERT INTO `%s`' % name, i)
        if i < 0: break
        i = t.index('VALUES', i) + 6
        row, val, q, depth, quoted = [], [], False, 0, False
        while True:
            c = t[i]
            if q:
                if c == chr(92): val.append({'n':'\n','r':'\r','t':'\t','0':'\0'}.get(t[i+1], t[i+1])); i += 2; continue
                if c == "'":
                    if t[i+1] == "'": val.append("'"); i += 2; continue
                    q = False
                else: val.append(c)
            elif c == "'": q = True; quoted = True
            elif c == '(' and depth == 0: depth = 1; row, val, quoted = [], [], False
            elif c in ',)' and depth == 1:
                s = ''.join(val)
                if not quoted:
                    s = s.strip(); s = None if s == 'NULL' else (float(s) if ('.' in s or 'e' in s.lower()) else int(s))
                row.append(s); val, quoted = [], False
                if c == ')': depth = 0; assert len(row) == len(cols), (len(row), len(cols)); rows.append(dict(zip(cols, row)))
            elif c == ';' and depth == 0: break
            elif depth == 1: val.append(c)
            i += 1
    return cols, rows
