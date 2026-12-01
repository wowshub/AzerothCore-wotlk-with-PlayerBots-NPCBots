# -*- coding: utf-8 -*-
"""Read only: for every client table my recent packages delivered, are my rows still in the copy the client loads?"""
import io, sys, struct, glob, os, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
UP = r'D:\000rebornWOW\000RebornWOWHighForkPRO\000Ascendupdate'
mine = collections.defaultdict(list)
for p in glob.glob(os.path.join(UP, '000Ascendupdate2026112[2-8]', 'claudefix*', '**', 'DBFilesClient', '*.dbc'), recursive=True):
    rel = os.path.relpath(p, UP)
    if any(w in rel for w in (u'撤销', u'服务端', u'备份')) or 'undo' in rel.lower() or 'backup' in rel.lower():
        continue
    mine[os.path.basename(p)].append(p)
names = sorted(mine)
src = open(r'D:\_zsdc\dung\tables.py', encoding='utf-8').read()
src = src[:src.index('pickle = __import__')].replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", '')
src = src.replace("NAMES = ['Map.dbc', 'AreaTable.dbc', 'LiquidType.dbc', 'MapDifficulty.dbc']", 'NAMES = %r' % [str(n) for n in names])
src = src.replace("files = glob.glob(ROOT + '*') + glob.glob(ROOT + 'enUS' + B + '*')", "files = glob.glob(ROOT + 'Patch-*.mpq')")
exec(src)


def table(b):
    _, n, nf, rs, ss = struct.unpack_from('<4sIIII', b)
    st = b[20 + n * rs:]
    return {struct.unpack_from('<I', b, 20 + i * rs)[0]: b[20 + i * rs:20 + (i + 1) * rs] for i in range(n)}, st, rs


for n in names:
    if not found[n]:
        print(n, ': no copy in the client patches')
        continue
    eff_name, eff = sorted(found[n], key=lambda t: t[0].lower())[-1]
    cur = table(eff)[0]
    # ids each of my packages added relative to nothing newer: union over packages, judged against the oldest copy of that table I shipped
    packs = sorted(mine[n], key=os.path.getmtime)
    first = table(open(packs[0], 'rb').read())[0]
    union = {}
    for p in packs:
        for i in table(open(p, 'rb').read())[0]:
            union[i] = os.path.relpath(p, UP).split(os.sep)[1]
    gone = sorted(set(union) - set(cur))
    owners = collections.Counter(union[i].split(u'阶段')[-1].split('_V')[0] for i in gone)
    print('%-26s effective %-14s rows %6d | rows my packages carried but missing now %4d %s' % (n, eff_name, len(cur), len(gone), dict(owners) if gone else ''))
    if gone:
        print('      ids', gone[:20])
