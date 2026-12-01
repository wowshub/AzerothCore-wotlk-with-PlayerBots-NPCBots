BS = chr(92)


def split_rows(s):
    # s: text after 'VALUES ', yields one list of raw field strings per (...) row (quotes kept)
    i = 0
    n = len(s)
    while i < n:
        if s[i] != '(':
            i += 1
            continue
        i += 1
        fields = []
        cur = []
        inq = False
        while i < n:
            c = s[i]
            if inq:
                if c == BS:
                    cur.append(s[i:i + 2])
                    i += 2
                    continue
                if c == "'":
                    if i + 1 < n and s[i + 1] == "'":
                        cur.append("''")
                        i += 2
                        continue
                    inq = False
                    cur.append(c)
                    i += 1
                    continue
                cur.append(c)
                i += 1
                continue
            if c == "'":
                inq = True
                cur.append(c)
                i += 1
                continue
            if c == ',':
                fields.append(''.join(cur))
                cur = []
                i += 1
                continue
            if c == ')':
                fields.append(''.join(cur))
                i += 1
                break
            cur.append(c)
            i += 1
        yield fields


def table_rows(path, table):
    pre = 'INSERT INTO `%s` VALUES ' % table
    with open(path, 'r', encoding='utf8', errors='replace') as f:
        for line in f:
            if line.startswith(pre):
                body = line[len(pre):].rstrip()
                if body.endswith(';'):
                    body = body[:-1]
                for r in split_rows(body):
                    yield r
