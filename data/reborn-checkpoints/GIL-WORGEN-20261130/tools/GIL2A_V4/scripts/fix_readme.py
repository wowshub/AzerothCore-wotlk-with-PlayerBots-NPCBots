# -*- coding: utf-8 -*-
"""Before hand-over: make the full-install part of the V4 readme match V4, check every table V3 wrote rat/cat rows into is restored."""
import io, os, sys, re, glob, hashlib

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
V4 = glob.glob(J(WS, '000Ascendupdate', '000Ascendupdate20261128', u'claudefix_*GIL2A_V4_*'))[0]
rd = lambda p: open(p, 'rb').read()
sha = lambda b: hashlib.sha256(b).hexdigest()


def tables_with_stock(path):
    t, out = None, set()
    for line in open(path, encoding='utf-8'):
        m = re.match(r'INSERT INTO `(\w+)`', line)
        if m:
            t = m.group(1)
        if t and re.match(r'\((4075|6368),', line):
            out.add(t)
        if line.rstrip().endswith(';'):
            t = None
    return out


old = tables_with_stock(r'D:\_zsdc\gil\b1\sql\v3_installed.sql')
new = tables_with_stock(J(V4, u'07_服务端_SQL', '02_world_gil2a_v4.sql'))
print('V3 wrote rat/cat rows into', sorted(old))
print('V4 restores', sorted(new))
assert old <= new, old - new

p = J(V4, u'README_覆盖与测试说明.md')
s = open(p, encoding='utf-8').read()
pairs = {u'客户端 XA GameObjectDisplayInfo.dbc': J(u'03_导入Patch-XA.mpq', 'DBFilesClient', 'GameObjectDisplayInfo.dbc'),
         u'客户端 aliases_maps.csv': J(u'05_覆盖到客户端根目录', 'Data', 'Retail', 'aliases_maps.csv'),
         u'服务端 Data/dbc/GameObjectDisplayInfo.dbc': J(u'06_覆盖到服务端根目录', 'Data', 'dbc', 'GameObjectDisplayInfo.dbc'),
         u'服务端 Data/dbc/zhCN/GameObjectDisplayInfo.dbc': J(u'06_覆盖到服务端根目录', 'Data', 'dbc', 'zhCN', 'GameObjectDisplayInfo.dbc')}
head, body = s.split(u'# 完整说明', 1)
for label, rel in pairs.items():
    h = sha(rd(J(V4, rel)))[:16]
    body, n = re.subn(r'(\|%s\|[0-9a-f]{16}\|)[0-9a-f]{16}\|' % re.escape(label), lambda m: m.group(1) + h + '|', body)
    assert n == 1, label
caches = len(glob.glob(J(V4, u'05_覆盖到客户端根目录', 'Data', 'Retail', 'CdnCache', '*', '2', 'strict', '*.bin')))
body, n = re.subn(u'1 个 csv \\+ \\d+ 个瘦身缓存文件', u'1 个 csv + %d 个瘦身缓存文件' % caches, body)
assert n == 1
body = body.replace(u'| `.tele RetailGilneas` | 商人广场 | 市民、卫兵、利亚姆王子；没有狼人 |', u'| `.tele RetailGilneas` | 商人广场 | 市民、卫兵、利亚姆王子；没有狼人；北侧和东侧有铁门 |')
body = body.replace(u'关客户端和服务端；执行 `08/undo_gil2a.sql`；', u'(整批撤销)关客户端和服务端；执行 `08/undo_gil2a.sql`；')
open(p, 'w', encoding='utf-8', newline='\n').write(head + u'# 完整说明(没装过 GIL2A 的按这里装)' + body)
c = J(V4, u'07_服务端_SQL', '01_check_gil2a.sql')
t = open(c, encoding='utf-8').read()
assert t.startswith(u'-- GIL2A V1')
open(c, 'w', encoding='utf-8', newline='\n').write(u'-- GIL2A V4' + t[len(u'-- GIL2A V1'):])
import shutil
shutil.copyfile(__file__, J(V4, 'scripts', 'fix_readme.py'))
lines = []
for base, _, fs in os.walk(V4):
    for f in fs:
        full = J(base, f)
        rel = os.path.relpath(full, V4).replace('\\', '/')
        if rel != 'SHA256SUMS.txt':
            lines.append('%s  %s' % (sha(rd(full)), rel))
open(J(V4, 'SHA256SUMS.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(sorted(lines, key=lambda x: x[66:])) + '\n')
# the live files must still be what the incremental part expects
CLIENT = u'C:\\000ref\\WarcraftXL试装_client'
assert rd(J(CLIENT, 'Data', 'Retail', 'aliases_maps.csv')) == rd(J(V4, u'08_撤销', u'撤销V4新增', u'2_覆盖到客户端根目录', 'Data', 'Retail', 'aliases_maps.csv'))
print('readme fixed, files', len(lines), 'cache files', caches)
# crows (seen oversized in the user screenshot): read the scales we shipped
sql = open(J(V4, u'07_服务端_SQL', '02_world_gil2a_v4.sql'), encoding='utf-8').read()
for m in re.finditer(r"^\((\d+), \d+, (712019|712018|712017), ([^)]*)\)", sql, re.M):
    print('template_model', m.group(0))
for line in sql.splitlines():
    if line.startswith('(712019,'):
        print('model_info', line)
import struct
for label, dbc in (('CreatureDisplayInfo', J(V4, u'06_覆盖到服务端根目录', 'Data', 'dbc', 'CreatureDisplayInfo.dbc')), ('CreatureModelData', J(V4, u'06_覆盖到服务端根目录', 'Data', 'dbc', 'CreatureModelData.dbc'))):
    d = rd(dbc)
    _, n, nf, rs, ss = struct.unpack_from('<4sIIII', d)
    rows = {struct.unpack_from('<I', d, 20 + i * rs)[0]: struct.unpack_from('<%dI' % nf, d, 20 + i * rs) for i in range(n)}
    f = lambda v: struct.unpack('<f', struct.pack('<I', v))[0]
    if label == 'CreatureDisplayInfo':
        r = rows[712019]
        model = r[1]
        print('CDI 712019 model', model, 'scale', f(r[4]))
    else:
        r = rows[model]
        txt = d[20 + n * rs + r[2]:].split(b'\0')[0]
        print('CMD', model, txt, 'scale', f(r[4]), 'collision w/h', f(r[15]), f(r[16]), 'geobox', [round(f(r[k]), 2) for k in range(17, 23)])
