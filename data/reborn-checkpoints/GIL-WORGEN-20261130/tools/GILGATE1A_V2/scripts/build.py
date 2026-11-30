# -*- coding: utf-8 -*-
"""GILGATE1A V2: the iron gate moves to the position the user gave (an arched gatehouse 31 yd nearer the king). Healers as in V1."""
import io, os, sys, re, glob, math, struct, shutil, sqlite3, hashlib, subprocess
from PIL import Image, ImageDraw, ImageFont

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
W = r'D:\_zsdc\gil\gate3'
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
DAY = J(WS, '000Ascendupdate', '000Ascendupdate20261129')
V1 = J(DAY, u'claudefix_20261129_阶段GILGATE1A_V1_吉尔尼斯军事区南桥铁门与灵魂医者_Claude')
NAME = u'claudefix_20261129_阶段GILGATE1A_V2_吉尔尼斯铁门改到军事区拱门洞_含灵魂医者_Claude'
PKG = J(DAY, NAME)
assert not os.path.exists(PKG), 'package exists'
rd = lambda p: open(p, 'rb').read()
sha = lambda b: hashlib.sha256(b).hexdigest()
text = lambda p: open(p, encoding='utf-8').read()
F = (math.cos(math.radians(225)), math.sin(math.radians(225)))
RT = (-F[1], F[0])
O = (-1785.0, 1333.0)
USER = (-1783.63, 1331.31, 19.94, 3.98)
S, T, GZ, SCALE, GORI = 1.0, 2.93, 20.0, 0.65, math.radians(45)
GX, GY = O[0] + F[0] * S + RT[0] * T, O[1] + F[1] * S + RT[1] * T
moved = math.hypot(GX - USER[0], GY - USER[1])
print('gate (%.2f, %.2f, %.2f) | %.2f yd from the given point' % (GX, GY, GZ, moved))
assert moved < 1.5
OLDNAME = u'Gilneas City Gate 吉尔尼斯城门(军事区南桥)'
GNAME = u'Gilneas City Gate 吉尔尼斯城门(军事区)'


def once(s, a, b):
    assert s.count(a) >= 1, a
    return s.replace(a, b)


check = text(glob.glob(J(V1, '*SQL*', '01_check*.sql'))[0])
check = once(check, u"AND `name` <> '%s'" % OLDNAME, u"AND `name` NOT IN ('%s', '%s')" % (OLDNAME, GNAME))
sql = text(glob.glob(J(V1, '*SQL*', '02_world*.sql'))[0])
sql = once(sql, u'GILGATE1A V1 (Claude) - 地图 12654：军事区南桥铁门', u'GILGATE1A V2 (Claude) - 地图 12654：军事区铁门(改到拱门洞)')
sql = once(sql, u'可重复执行。', u'可重复执行；装过 V1 直接执行本文件即可。')
sql = once(sql, OLDNAME, GNAME)
row = re.search(r"\(@o \+ 1, 9195581, 12654, 1, 1, [^\n]*'GILGATE1A gate'\);", sql)[0]
new_row = u"(@o + 1, 9195581, 12654, 1, 1, %.3f, %.3f, %.3f, %.4f, 0.00000, 0.00000, %.5f, %.5f, 120, 255, 1, 'GILGATE1A gate');" % (
    GX, GY, GZ, GORI, math.sin(GORI / 2), math.cos(GORI / 2))
sql = once(sql, row, new_row)
sql += (u"SELECT ROUND(`position_x`, 2) AS gate_x_must_be_%s, ROUND(`position_y`, 2) AS gate_y_must_be_%s FROM `gameobject` WHERE `map` = 12654 AND `Comment` = 'GILGATE1A gate';\n"
        % (('%.2f' % GX).replace('-', 'minus_').replace('.', '_'), ('%.2f' % GY).replace('.', '_')))
undo = text(glob.glob(J(V1, u'02_撤销', '*.sql'))[0])
os.makedirs(J(W, 'sql'), exist_ok=True)
for n, s in (('01_check_gilgate1a.sql', check), ('02_world_gilgate1a_v2.sql', sql), ('undo_gilgate1a.sql', undo)):
    open(J(W, 'sql', n), 'w', encoding='utf-8', newline='\n').write(s)
r = subprocess.run([sys.executable, r'D:\_zsdc\gil\b1\typecheck.py', J(W, 'sql', '02_world_gilgate1a_v2.sql')], capture_output=True, text=True, encoding='utf-8', errors='replace')
print(r.stdout.strip())
assert 'problems 0 distinct 0' in r.stdout, r.stderr
# -------------------------------------------------- offline run: on top of V1, twice, then undo
gil1a = text(glob.glob(J(WS, '000Ascendupdate', '000Ascendupdate20261128', u'*GIL1A_V2*', '05_*', 'world_gil1a_v1.sql'))[0])
v1sql = text(glob.glob(J(V1, '*SQL*', '02_world*.sql'))[0])
db = sqlite3.connect(':memory:')
for t in ('gameobject_template', 'gameobject', 'creature', 'game_graveyard', 'graveyard_zone'):
    cols = set()
    for body in (sql, check, gil1a):
        for m in re.finditer(r'INSERT INTO `%s` \(([^)]*)\)' % t, body):
            cols |= {c.strip().strip('`') for c in m[1].split(',')}
    cols |= {'Comment', 'name', 'map', 'id1', 'entry', 'displayId'} if t != 'game_graveyard' else {'Map'}
    cols = {c.lower(): c for c in sorted(cols)}.values()
    db.execute('create table %s (%s)' % (t, ', '.join('`%s`' % c for c in cols)))
for m in re.finditer(r'INSERT INTO `(game_graveyard|graveyard_zone|creature)` .*?;', gil1a, re.S):
    db.execute(m[0].replace('@g + ', ''))
db.execute("insert into gameobject_template (entry, displayId, name) values (195581, 712003, 'retail')")
before = {t: db.execute('select count(*) from %s' % t).fetchone()[0] for t in ('creature', 'gameobject', 'gameobject_template')}


def run(body):
    var, out = {'spawn_limit': 16777215}, []
    body = '\n'.join(l for l in body.splitlines() if not l.startswith('--'))
    for st in [s.strip() for s in re.split(r';\s*(?:\n|$)', body) if s.strip()]:
        if st.startswith('SET'):
            continue
        m = re.match(r'(?s)SELECT (.*) INTO @(\w+) (FROM .*)', st)
        if m:
            var[m[2]] = db.execute('select %s %s' % (m[1], m[3].replace('@spawn_limit', '16777215'))).fetchone()[0]
            continue
        st = re.sub(r'@(\w+)', lambda m: str(var[m[1]]), st)
        rows = db.execute(st).fetchall()
        if st.startswith('SELECT'):
            out.append(rows)
    return out


for start in ('fresh', 'after V1'):
    if start == 'after V1':
        run(v1sql)
    assert [r[1] for r in run(check)[0]] == [1, 0, 13, 17, 7]
    a = run(sql)
    b = run(sql)
    print(start, 'readback', a[-2:], b[-2:])
    assert a[-2:] == b[-2:] == [[(1, 1, 7, 14)], [(round(GX, 2), round(GY, 2))]]
    assert [r[1] for r in run(check)[0]] == [1, 0, 13, 17, 7]
    run(undo)
    assert before == {t: db.execute('select count(*) from %s' % t).fetchone()[0] for t in before}
print('offline run passed: fresh and over V1, install twice, undo restores the row counts')
# -------------------------------------------------- previews: cross section at the new place
exec(text(r'D:\_zsdc\gil\gate2\cross.py').split("if __name__ == '__main__':")[0].replace(
    "sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", '').replace('F = (math.cos', '_F = (math.cos').replace('RT = (-F[1]', '_RT = (-F[1]').replace('O = (-1785.0', '_O = (-1785.0'))
segs = []
for pos, rot, scale, box, name in spawns():
    if math.hypot(MID - pos[0] - GX, MID - pos[1] - GY) > 140:
        continue
    M = matrix(rot)
    for tri in triangles(name):
        w = []
        for v in tri:
            p = [sum(M[i][k] * v[k] for k in range(3)) * scale + pos[i] for i in range(3)]
            w.append((MID - p[0], MID - p[1], p[2]))
        st = [((p[0] - O[0]) * F[0] + (p[1] - O[1]) * F[1], (p[0] - O[0]) * RT[0] + (p[1] - O[1]) * RT[1], p[2]) for p in w]
        cut = []
        for i in range(3):
            a, c = st[i], st[(i + 1) % 3]
            if (a[0] - S) * (c[0] - S) < 0:
                k = (S - a[0]) / (c[0] - a[0])
                cut.append((a[1] + k * (c[1] - a[1]), a[2] + k * (c[2] - a[2])))
        if len(cut) == 2 and all(abs(p[0] - T) < 16 and 17 < p[1] < 45 for p in cut):
            segs.append(cut)


def walls(h):
    hits = [a[0] + (h - a[1]) / (c[1] - a[1]) * (c[0] - a[0]) for a, c in segs if (a[1] - h) * (c[1] - h) < 0]
    return max([v for v in hits if v < T], default=None), min([v for v in hits if v > T], default=None)


for h in (20.6, 22, 25, 29):
    print('opening at height %.1f: %s' % (h, [round(v - T, 2) for v in walls(h) if v is not None]))
m2 = rd(glob.glob(r'D:\_zsdc\gil\gate\converted\**\GilGateB.m2', recursive=True)[0])
skin = rd(glob.glob(r'D:\_zsdc\gil\gate\converted\**\GilGateB00.skin', recursive=True)[0])
nv, ov = struct.unpack_from('<II', m2, 0x3C)
verts = [struct.unpack_from('<3f', m2, ov + 48 * i) for i in range(nv)]
ni, oi, nt, ot = struct.unpack_from('<4I', skin, 4)
look = struct.unpack_from('<%dH' % ni, skin, oi)
tri = struct.unpack_from('<%dH' % nt, skin, ot)
K = 22
im = Image.new('RGB', (30 * K, 28 * K), (150, 165, 190))
d = ImageDraw.Draw(im)
P = lambda t, z: ((t - T + 15) * K, im.height - (z - 17) * K)
for i in range(0, nt, 3):
    p = [verts[look[j]] for j in tri[i:i + 3]]
    d.polygon([P(T + v[1] * SCALE, GZ + v[2] * SCALE) for v in p], fill=(25, 25, 28))
for a, c in segs:
    d.line([P(*a), P(*c)], fill=(90, 60, 40), width=4)
font = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 18)
d.text((10, 8), u'拱门洞横截面：棕线=墙(服务端碰撞模型)，黑色=铁门(原版模型 x%s)' % SCALE, font=font, fill=(0, 0, 0))
im.save(J(W, 'preview_gate.png'))
# -------------------------------------------------- package
spawn_report = subprocess.run([sys.executable, J(W, 'spawns.py')], capture_output=True, text=True, encoding='utf-8', errors='replace').stdout
assert 'spawns read 373' in spawn_report and len(spawn_report.strip().splitlines()) == 1


def put(path, body):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='\n').write(body)


def copy(src, *dst):
    to = J(PKG, *dst)
    os.makedirs(os.path.dirname(to), exist_ok=True)
    shutil.copyfile(src, to)


for f in ('01_check_gilgate1a.sql', '02_world_gilgate1a_v2.sql'):
    copy(J(W, 'sql', f), u'01_服务端_SQL', f)
copy(J(W, 'sql', 'undo_gilgate1a.sql'), u'02_撤销', 'undo_gilgate1a.sql')
copy(J(W, 'preview_gate.png'), u'预览', u'铁门与拱门洞横截面.png')
copy(J(W, 'top.png'), u'预览', u'新旧位置俯视图_黄线是绕行路线.png')
for f in ('build.py', 'plot.py', 'spawns.py'):
    copy(J(W, f), 'scripts', f)
healer_table = re.search(r'\| 复活点 \| 位置 \|.*?(?=\n\n)', text(J(V1, u'README_覆盖与测试说明.md')), re.S)[0]

put(J(PKG, u'README_覆盖与测试说明.md'), u'''# GILGATE1A V2：铁门改到军事区拱门洞(含灵魂医者)

**只改服务端数据库，没有客户端文件、DBC、脚本或程序。** 状态：离线检查通过，实机未测。装过 V1 直接装本版；没装过 V1 也可以直接装。

前提：GIL1A V2(地图与墓地)和 GIL2A V4(城门模型)已装。

## 与 V1 的区别

- 铁门从南桥石柱之间挪到你给的位置 `.go xyz -1783.63 1331.31 19.94 12654 3.98` 处的拱门洞。桥上原来那道不再保留。
- 实际落点 (%(gx).2f, %(gy).2f, %(gz).1f)，比给的坐标偏约 %(moved).1f 码：左右对中门洞，并向桥的方向让开旁边的火炮。
- 大小不变(缩放 0.65)。门洞下部宽约 17.8 码，门的两端插进墙里。
- 灵魂医者与 V1 相同。

## 安装

1. 对 `acore_world` 执行 `01_服务端_SQL/01_check_gilgate1a.sql`，五行应依次为 **1、0、13、17、7**。任何一行不符就停下，把结果发我。
2. 停 worldserver。
3. 执行 `01_服务端_SQL/02_world_gilgate1a_v2.sql`。最后两个读回应为 **1、1、7、14** 和 **%(gx).2f、%(gy).2f**。
4. 启动 worldserver，进游戏。

## 测试

`.go xyz -1776 1339 21 12654`，面向西南方向的门洞(朝向约 3.93)。

- 门两端是否贴住墙，有没有缝、悬空或陷进地里。
- 火炮是否和门穿插。
- 走、跳能否穿过去。

复活测试同 V1：活着时看不到灵魂医者是正常的。

| 其余新增医者 |
|---|

%(table)s

## 已知限制

- **右侧建筑另一边的街道能绕过这道门**：按寻路网格，从国王处绕约 210 码仍能走到南桥。见 `预览/新旧位置俯视图_黄线是绕行路线.png`。要堵的话，像这次一样给我一个坐标。
- 新旧两个门之间没有前两批的任务 NPC 或物体。

## 撤销

1. 停 worldserver。
2. 执行 `02_撤销/undo_gilgate1a.sql`(删掉铁门和本包医者)。想回到 V1 的位置，则改为重新执行 V1 的安装 SQL。
3. 启动 worldserver。
''' % {'gx': GX, 'gy': GY, 'gz': GZ, 'moved': moved, 'table': healer_table})

put(J(PKG, 'CHECKLIST.md'), u'''# GILGATE1A V2 检查清单(2026-11-29)

| 项目 | 结果 | 证据 |
|---|---|---|
| 位置 | 用户给定坐标，偏移 %.2f 码(对中并避开火炮) | scripts/build.py |
| 门洞量取 | 下部宽约 17.8 码的拱门 | `预览/铁门与拱门洞横截面.png` |
| 绕行 | 门洞被挡；另一条街仍可绕约 210 码 | scripts/plot.py + 俯视图 |
| 被隔开的刷新点 | 前两批 373 个刷新点中，新旧门之间 0 个 | scripts/spawns.py |
| 类型检查 | 0 问题 | typecheck.py |
| 离线执行 | 全新和覆盖 V1 各装两次读回一致，撤销后行数还原(sqlite 模拟) | scripts/build.py |
| 实机 | **未测** | |
| 生命周期 | 无脚本、无定时器；静态刷新 | |
''' % moved)

put(J(PKG, 'memory.md'), u'''# GILGATE1A V2

- 2026-11-29 用户截图(V1 的门已在游戏中显示)并给坐标：铁门放到 -1783.63 1331.31 19.94 12654 3.98。
- 门现在 (%.2f, %.2f, 20.0)，朝向 45 度，缩放 0.65；名称改为“(军事区)”。
- 绕行约 210 码仍在，已告知用户。
- 状态：候选，实机未测。
''' % (GX, GY))

put(J(PKG, 'tutor.md'), u'''# 按玩家给的坐标放门

1. 坐标换算到通道坐标系(沿通道、横向)，切服务端碰撞模型看该处是不是真有门洞。
2. 沿通道前后各切几刀，找出会和门穿插的摆设，必要时前后挪一两码，并告诉玩家挪了多少。
3. 在寻路网格上把新门当墙重新搜路；位置变了，绕行路线也会变。
4. 检查新旧位置之间的刷新点，避免把任务 NPC 隔在外面。
''')

lines = []
for base, _, fs in os.walk(PKG):
    for f in fs:
        full = J(base, f)
        lines.append('%s  %s' % (sha(rd(full)), os.path.relpath(full, PKG).replace('\\', '/')))
put(J(PKG, 'SHA256SUMS.txt'), '\n'.join(sorted(lines, key=lambda x: x[66:])) + '\n')
assert not [l for l in lines if sha(rd(J(PKG, l[66:]))) != l[:64]]
print(PKG)
print('files', len(lines), 'hashes ok')
