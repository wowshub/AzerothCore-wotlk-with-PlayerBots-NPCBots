# -*- coding: utf-8 -*-
"""TWCG1A V4: AreaTrigger.dbc rows grouped by map again, as in the stock table. Only the row order changes."""
import io, os, sys, struct, hashlib, itertools, collections

exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])
J = os.path.join
WS = u'D:\\000rebornWOW\\000RebornWOWHighForkPRO'
PKG = J(WS, u'000Ascendupdate', u'000Ascendupdate20261130',
        u'claudefix_20261130_阶段TWCG1A_V4_传送门触发区表按地图排序_导入Patch-X_Claude')
assert not os.path.exists(PKG), 'package exists, never rewrite a delivered one'


def sha(b):
    return hashlib.sha256(b).hexdigest()


tables = dict(carriers('DBFilesClient' + B + 'AreaTrigger.dbc'))
old = tables['Patch-X.mpq']
assert sha(old)[:16] == '7f8de3ac17dea5a1', 'live table is not the V3 output'
magic, n, nf, rs, ss = struct.unpack_from('<4s4I', old)
assert magic == b'WDBC' and rs == 40 and len(old) == 20 + n * rs + ss
rows = [old[20 + i * rs:20 + (i + 1) * rs] for i in range(n)]
mp = lambda r: struct.unpack_from('<I', r, 4)[0]


def runs(rr):
    return [(m, list(g)) for m, g in itertools.groupby(rr, key=mp)]


stock = tables['enUS' + B + 'patch-enUS-3.MPQ']
sn = struct.unpack_from('<I', stock, 4)[0]
stock_maps = [m for m, _ in runs([stock[20 + i * rs:20 + (i + 1) * rs] for i in range(sn)])]
assert stock_maps == sorted(set(stock_maps)), 'stock table is not grouped in map order'

# rows that sit outside their map's first block today
seen, stray = set(), []
for m, g in runs(rows):
    if m in seen or (seen and m < max(seen)):
        stray += [(struct.unpack_from('<I', r)[0], m) for r in g]
    seen.add(m)
print('rows outside the stock layout today (id, map):', stray)

new_rows = sorted(rows, key=mp)                       # stable: order inside a map is unchanged
new = old[:20] + b''.join(new_rows) + old[20 + n * rs:]
assert collections.Counter(new_rows) == collections.Counter(rows) and len(new) == len(old)
order = [m for m, _ in runs(new_rows)]
assert order == sorted(set(order))
for m in set(map(mp, rows)):
    assert [r for r in rows if mp(r) == m] == [r for r in new_rows if mp(r) == m]
block1 = [struct.unpack_from('<I', r)[0] for r in new_rows if mp(r) == 1]
assert 9402 in block1


def put(rel, data):
    q = J(PKG, rel)
    os.makedirs(os.path.dirname(q), exist_ok=True)
    assert not os.path.exists(q)
    open(q, 'wb').write(data)


put(J(u'01_导入Patch-X.mpq_1个表', 'DBFilesClient', 'AreaTrigger.dbc'), new)
put(J(u'02_撤销', u'导入Patch-X.mpq', 'DBFilesClient', 'AreaTrigger.dbc'), old)
readme = u"""# TWCG1A V4：传送门触发区表按地图排序

状态：**候选**，实机未测。**要先装过 V3**。只改客户端 1 个表，不动服务端和数据库。

## 原因
客户端的 `AreaTrigger.dbc` 原版是按地图号一段一段连续排列的。V1–V3 把新增行追加在表尾，卡利姆多(地图 1)的传送门行落在地图 1 的段落外面，碰到传送门没有反应。
本包只把行重新按地图号排列，每一行内容、同一地图内的先后顺序都不变。

同样落在段外、本次一起归位的行(编号, 地图)：%s

## 安装
1. 关客户端和 MPQ 编辑器。
2. `01` 里的 `DBFilesClient` 导入 `Data/Patch-X.mpq`。
3. 启动客户端(服务端不用动)。

## 测试
`.tele CrescentGroveGate`，向西走进蘑菇洞碰传送门，应进入新月林地；从副本出口出来回到洞外。
如果还没反应：`.debug areatriggers on`(要带 on)后再走进去，看有没有提示。

## 撤销
`02_撤销` 里的表导回 `Patch-X.mpq`。

## 哈希(SHA256 前 16 位)
|文件|输入|输出|
|---|---|---|
|客户端 X AreaTrigger.dbc|%s|%s|
""" % (u'、'.join(u'(%d, %d)' % s for s in stray), sha(old)[:16], sha(new)[:16])
put(u'README_覆盖与测试说明.md', readme.encode('utf-8'))
put(u'memory.md', u"""# TWCG1A V4
日期 2026-11-30，Claude，候选。V3 实机：洞穴地形显示正确(用户截图)，传送门无反应。
只读核对：现场 X 表=V3 输出、客户端占用正常、服务端 21:17 重启。原版表地图段连续且按地图号递增；现场表有段外行。
推断客户端只扫描当前地图的连续段(待用户实测确认)。确认后写入 port-retail-dungeon-to-wotlk 技能。
""".encode('utf-8'))
put(J(u'scripts', 'v4.py'), open(r'D:\_zsdc\tw\v4.py', 'rb').read())
sums = []
for root, dirs, files in os.walk(PKG):
    for f in files:
        p = J(root, f)
        sums.append(u'%s  %s' % (sha(open(p, 'rb').read()), os.path.relpath(p, PKG).replace(os.sep, u'/')))
put(u'SHA256SUMS.txt', (u'\n'.join(sorted(sums)) + u'\n').encode('utf-8'))


def append(path, lines, mark):
    data = open(path, 'rb').read()
    nl = b'\r\n' if b'\r\n' in data[-400:] else b'\n'
    add = nl.join(s.encode('utf-8') for s in lines) + nl
    with open(path, 'ab') as h:
        if not data.endswith(b'\n'):
            h.write(nl)
        h.write(add)
    assert mark.encode('utf-8') in open(path, 'rb').read()[-len(add) - 4:]


rel = u'000Ascendupdate/000Ascendupdate20261130/' + os.path.basename(PKG)
append(J(WS, u'协作说明_并行开发.md'), [u'| 2026-11-30 | Claude | TWCG1A V4：AreaTrigger.dbc 按地图号分段排列(追加在表尾的触发区客户端不触发) | 候选(实机未测) | 客户端 Patch-X AreaTrigger.dbc(只改行序) | 现场=TWCG1A V3 输出；行集合与同图内顺序不变 | %s | 以后改此表必须插进对应地图段，不能追加在表尾 |' % rel], 'TWCG1A V4')
append(J(WS, u'台账_YB_XA共享文件哈希.md'), [u'', u'## 2026-11-30 TWCG1A V4(Claude，待用户安装)', u'|文件|输入|输出|', u'|---|---|---|', u'|客户端 X AreaTrigger.dbc|%s|%s|' % (sha(old), sha(new))], 'TWCG1A V4')
print(PKG)
print(sha(old)[:16], '->', sha(new)[:16])
