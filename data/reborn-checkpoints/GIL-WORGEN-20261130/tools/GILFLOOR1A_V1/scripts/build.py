# -*- coding: utf-8 -*-
"""GILFLOOR1A package: three rebuilt building models and navmesh tiles, Crowley and the last stand back inside the cathedral."""
import io, os, sys, re, math, glob, pickle, shutil, struct, sqlite3, hashlib, subprocess, collections

sys.stdout.reconfigure(encoding='utf-8')
J = os.path.join
W = r'D:\_zsdc\gil\floor'
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
DAY = J(WS, '000Ascendupdate', '000Ascendupdate20261129')
SRV = J(WS, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend')
NEW = r'D:\_vm\gil2\mm'
NAME = u'claudefix_20261129_阶段GILFLOOR1A_V1_吉尔尼斯大教堂等室内补服务端地面_任务人物回教堂内_Claude'
PKG = J(DAY, NAME)
assert not os.path.exists(PKG), 'package exists'
rd = lambda p: open(p, 'rb').read()
sha = lambda b: hashlib.sha256(b).hexdigest()
text = lambda p: open(p, encoding='utf-8').read()
FILES = ['vmaps/304162.wmo.vmo', 'vmaps/304704.wmo.vmo', 'vmaps/309592.wmo.vmo', 'mmaps/126543429.mmtile', 'mmaps/126543528.mmtile', 'mmaps/126543529.mmtile']
first = glob.glob(J(WS, '000Ascendupdate', '000Ascendupdate20261128', u'claudefix_*GIL1A_V2_*', '04_*'))[0]
for f in FILES:
    assert rd(J(SRV, 'Data', f)) == rd(J(first, 'Data', f)), ('server file is not the GIL1A one', f)
    assert rd(J(NEW, f)) != rd(J(SRV, 'Data', f)), f
# nothing else differs apart from the object model list, which this rebuild made with an empty object table and must not ship
for d, pat in (('vmaps', '*'), ('mmaps', '12654*')):
    diff = {d + '/' + os.path.basename(p) for p in glob.glob(J(NEW, d, pat)) if not os.path.exists(J(SRV, 'Data', d, os.path.basename(p))) or rd(p) != rd(J(SRV, 'Data', d, os.path.basename(p)))}
    assert diff - {'vmaps/GameObjectModels.dtree'} == {f for f in FILES if f.startswith(d)}, diff
old = text(glob.glob(J(DAY, u'claudefix_*GIL4A_V1_*', '05_*', '02_world_gil4a_v1.sql'))[0])
D = pickle.load(open(r'D:\_zsdc\gil\b4\data.pkl', 'rb'))
every = {}
for r in D['mine'] + D['near']:
    every.setdefault(r['id'], {})[r['guid']] = r
pos = lambda r: (float(r['position_x']), float(r['position_y']), float(r['position_z']))
# ------------------------------------------------------------------ retail places, heights from the rebuilt collision model
boss = next(r for r in every['35566'].values() if r['PhaseId'] == '40380')
cand = []
for r in sorted(every['35627'].values(), key=lambda r: r['guid']):
    if r['PhaseId'] == '40381' and math.dist(pos(r), pos(boss)) >= 20 and all(math.dist(pos(r), pos(o)) >= 7 for o in cand):
        cand.append(r)
lib = {'__name__': 'x'}
exec(text(r'D:\_zsdc\gil\gate2\cross.py').split("if __name__ == '__main__':")[0].replace("sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')", ''), lib)
lib['V'] = J(NEW, 'vmaps')
want = [boss] + cand
floor = [None] * len(want)
for p_, rot, scale, box, name in lib['spawns']():
    if math.hypot(lib['MID'] - p_[0] + 1600, lib['MID'] - p_[1] - 1520) > 330:
        continue
    M = lib['matrix'](rot)
    for tri in lib['triangles'](name):
        w = []
        for v in tri:
            q_ = [sum(M[i][k] * v[k] for k in range(3)) * scale + p_[i] for i in range(3)]
            w.append((lib['MID'] - q_[0], lib['MID'] - q_[1], q_[2]))
        a, b, c = w
        for n, r in enumerate(want):
            x, y, z = pos(r)
            den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(den) < 1e-9:
                continue
            u = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / den
            v_ = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / den
            if u >= -1e-5 and v_ >= -1e-5 and u + v_ <= 1 + 1e-5:
                h = u * a[2] + v_ * b[2] + (1 - u - v_) * c[2]
                if abs(h - z) < 1.6 and (floor[n] is None or abs(h - z) < abs(floor[n] - z)):
                    floor[n] = h
print('heights (retail -> floor):', [(round(pos(r)[2], 2), f and round(f, 2)) for r, f in zip(want, floor)])
assert floor[0] is not None
frenzied = [(r, f) for r, f in zip(cand, floor[1:]) if f is not None]
assert len(frenzied) >= 8, len(frenzied)
rows = re.findall(r"\(@g \+ \d+, (35627|35566), 12654, 1, 1, (\d), (-?[\d.]+), (-?[\d.]+), (-?[\d.]+), ([\d.]+), (\d+), (\d+), (\d+), '(GIL4A \d+)'\)", old)
oldF = [r for r in rows if r[0] == '35627']
oldB = next(r for r in rows if r[0] == '35566')
assert len(oldF) == 11
print('frenzied inside: %d (square had %d)' % (len(frenzied), len(oldF)))


def insert_f(list_):
    return ('SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;\n'
            'INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`) VALUES\n'
            + ',\n'.join("(@g + %d, 35627, 12654, 1, 1, 0, %s, %s, %s, %s, 30, 0, 0, 'GIL4A 35627')" % ((n + 1,) + t) for n, t in enumerate(list_)) + ';\n')


def move_b(t):
    return "UPDATE `creature` SET `position_x` = %s, `position_y` = %s, `position_z` = %s, `orientation` = %s WHERE `map` = 12654 AND `id1` = 35566 AND `Comment` = 'GIL4A 35566';\n" % t


inF = [('%.3f' % pos(r)[0], '%.3f' % pos(r)[1], '%.3f' % (f + 0.05), '%.4f' % float(r['orientation'])) for r, f in frenzied]
inB = ('%.3f' % pos(boss)[0], '%.3f' % pos(boss)[1], '%.3f' % (floor[0] + 0.05), '%.4f' % float(boss['orientation']))
outF = [(r[2], r[3], r[4], r[5]) for r in oldF]
outB = (oldB[2], oldB[3], oldB[4], oldB[5])
SWAPS = [  # table, column, id column, quest, from, to
    ('quest_template', 'LogDescription', 'ID', 14221, u'到光明黎明大教堂门前广场跟达利乌斯·克罗雷领主谈一谈。', u'到光明黎明大教堂里跟达利乌斯·克罗雷领主谈一谈。'),
    ('quest_template_locale', 'Objectives', 'ID', 14221, u'到光明黎明大教堂门前广场跟达利乌斯·克罗雷领主谈一谈。', u'到光明黎明大教堂里跟达利乌斯·克罗雷领主谈一谈。'),
    ('quest_template', 'QuestDescription', 'ID', 14221, u'撤到大教堂门前，向头儿报到。', u'撤进大教堂，向头儿报到。'),
    ('quest_template_locale', 'Details', 'ID', 14221, u'撤到大教堂门前，向头儿报到。', u'撤进大教堂，向头儿报到。'),
    ('quest_offer_reward', 'RewardText', 'ID', 14218, u'该撤到教堂门前重整了。', u'该撤进教堂重整了。'),
    ('quest_offer_reward_locale', 'RewardText', 'ID', 14218, u'该撤到教堂门前重整了。', u'该撤进教堂重整了。')]
for t, c, k, i, a, b in SWAPS:
    assert a in old, a


def swaps(back=False):
    return ''.join(u"UPDATE `%s` SET `%s` = REPLACE(`%s`, '%s', '%s') WHERE `%s` = %d;\n" % (t, c, c, b if back else a, a if back else b, k, i) for t, c, k, i, a, b in SWAPS)


poi_old = re.search(r'INSERT INTO `quest_poi_points` \([^)]*\) VALUES\n(.*?);\n', old, re.S)[1]
pts_old = [tuple(int(v) for v in m) for m in re.findall(r'\((\d+), (\d+), (\d+), (-?\d+), (-?\d+)\)', poi_old) if m[0] in ('14221', '14222')]
bx = (int(round(pos(boss)[0])), int(round(pos(boss)[1])))
xs = [int(round(pos(r)[0])) for r, _ in frenzied]
ys = [int(round(pos(r)[1])) for r, _ in frenzied]
corners = [(min(xs), min(ys)), (max(xs), min(ys)), (max(xs), max(ys)), (min(xs), max(ys))]
pts_new = [(14221, 0, 0) + bx, (14222, 0, 0) + bx] + [(14222, 1, n) + c for n, c in enumerate(corners)]
assert {(p[0], p[1]) for p in pts_old} == {(p[0], p[1]) for p in pts_new}, (pts_old, pts_new)


def poi(list_):
    return ('DELETE FROM `quest_poi_points` WHERE `QuestID` IN (14221, 14222);\nINSERT INTO `quest_poi_points` (`QuestID`, `Idx1`, `Idx2`, `X`, `Y`) VALUES\n'
            + ',\n'.join('(%d, %d, %d, %d, %d)' % p for p in list_) + ';\n')


DEL = "DELETE FROM `creature` WHERE `map` = 12654 AND `Comment` = 'GIL4A 35627';\n"
head = u'SET NAMES utf8mb4;\nSET @spawn_limit := 16777215;\n'
sql = (u'-- GILFLOOR1A V1 (Claude) - 克罗雷领主和狂暴猎手回到大教堂内的原版位置。前提：GIL4A V1 已装，并已覆盖本包的 vmaps / mmaps。\n'
       u'-- 停 worldserver，在 acore_world 执行，再启动。可重复执行。重装 GIL4A 的 SQL 后需要再执行本文件。\n' + head + DEL + insert_f(inF) + move_b(inB) + swaps() + poi(pts_new)
       + u"SELECT (SELECT COUNT(*) FROM `creature` WHERE `map` = 12654 AND `Comment` = 'GIL4A 35627') AS frenzied_must_be_%d,\n"
         u"       (SELECT COUNT(*) FROM `creature` WHERE `map` = 12654 AND `id1` = 35566 AND ROUND(`position_x`) = %d) AS crowley_inside_must_be_1;\n" % (len(inF), round(pos(boss)[0])))
undo = u'-- 撤销 GILFLOOR1A：停 worldserver，在 acore_world 执行；另把撤销目录里的 vmaps / mmaps 覆盖回去。\n' + head + DEL + insert_f(outF) + move_b(outB) + swaps(True) + poi(pts_old)
check = u'''-- GILFLOOR1A 安装前检查(只读，acore_world)。应为 11、1。
SET NAMES utf8mb4;
SELECT (SELECT COUNT(*) FROM `creature` WHERE `map` = 12654 AND `Comment` = 'GIL4A 35627') AS frenzied_from_gil4a_must_be_11,
       (SELECT COUNT(*) FROM `creature` WHERE `map` = 12654 AND `id1` = 35566 AND `Comment` = 'GIL4A 35566') AS crowley_must_be_1;
'''
optional = u'''-- 可选：删除你用 .npc add 手动加的狂暴猎手(它们已经沉到地下)。停 worldserver 后在 acore_world 执行。
-- 先看第一段查到的是不是你加的那几只；确认后第二段删除。
SELECT `guid`, `position_x`, `position_y`, `position_z`, `Comment` FROM `creature` WHERE `map` = 12654 AND `id1` = 35627 AND (`Comment` IS NULL OR `Comment` NOT LIKE 'GIL%');
DELETE FROM `creature` WHERE `map` = 12654 AND `id1` = 35627 AND (`Comment` IS NULL OR `Comment` NOT LIKE 'GIL%');
'''
os.makedirs(J(W, 'sql'), exist_ok=True)
for n_, s in (('01_check_gilfloor1a.sql', check), ('02_world_gilfloor1a_v1.sql', sql), ('undo_gilfloor1a.sql', undo), (u'可选_删除手动添加的狂暴猎手.sql', optional)):
    open(J(W, 'sql', n_), 'w', encoding='utf-8', newline='\n').write(s)
r = subprocess.run([sys.executable, r'D:\_zsdc\gil\b1\typecheck.py', J(W, 'sql', '02_world_gilfloor1a_v1.sql')], capture_output=True, text=True, encoding='utf-8', errors='replace')
print(r.stdout.strip().splitlines()[-1])
assert 'problems 0 distinct 0' in r.stdout, r.stdout + r.stderr
# ------------------------------------------------------------------ offline run over GIL4A
CODE = J(WS, 'beascendcode', 'AzerothCore-wotlk-with-PlayerBots-NPCBots', 'data', 'sql', 'base', 'db_world')
db = sqlite3.connect(':memory:')
for t in sorted(set(re.findall(r'(?:INTO|FROM|UPDATE) `(\w+)`', old + sql))):
    s = text(J(CODE, t + '.sql'))
    c = re.findall(r'^\s+`(\w+)`\s', s[s.index('CREATE TABLE'):s.index(') ENGINE')], re.M)
    db.execute('create table `%s` (%s)' % (t, ', '.join('`%s` default 0' % x for x in c)))


def statements(body):
    body = '\n'.join(l for l in body.splitlines() if not l.startswith('--'))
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


def run(body):
    var, last = {'@spawn_limit': 16777215, '@g': 0, '@o': 0}, None
    for s in statements(body):
        if s.startswith('SET '):
            continue
        m = re.match(r'SELECT COALESCE\(MAX\(`guid`\), 0\) INTO (@\w+) FROM `(\w+)` WHERE `guid` < @spawn_limit', s)
        if m:
            var[m.group(1)] = db.execute('select coalesce(max(guid),0) from %s' % m.group(2)).fetchone()[0]
            continue
        if s.startswith('SELECT IF('):
            continue
        for k in ('@spawn_limit', '@g', '@o'):
            s = re.sub(re.escape(k) + r'\b', str(var[k]), s)
        s = re.sub(r"'((?:[^'\\]|\\.|'')*)'", lambda m: "'" + m.group(1).replace("\\'", "''").replace('\\\\', '\\') + "'", s)
        last = db.execute(s).fetchall()
    return last


run(old)


def snap():
    out = {}
    for t in ('creature', 'quest_template', 'quest_template_locale', 'quest_offer_reward', 'quest_offer_reward_locale', 'quest_poi_points'):
        c = [x[1] for x in db.execute('pragma table_info(`%s`)' % t)]
        out[t] = sorted(repr(tuple(float(v) if isinstance(v, (int, float)) else v for k, v in zip(c, row) if not (t == 'creature' and k == 'guid'))) for row in db.execute('select * from `%s`' % t))
    return out


before = snap()
assert run(check) == [(11, 1)], run(check)
a1 = run(sql)
mid = snap()
a2 = run(sql)
assert a1 == a2 == [(len(inF), 1)] and snap() == mid, (a1, a2)
changed = [t for t in before if before[t] != mid[t]]
assert set(changed) == set(before), changed
run(undo)
assert snap() == before, [t for t in before if snap()[t] != before[t]]
print('SQL offline checks passed: install twice', a1[0], 'undo restores GIL4A')
t = subprocess.run([sys.executable, J(W, 'verify.py')], capture_output=True, text=True, encoding='utf-8', errors='replace')
assert 'rebuilt' in t.stdout, t.stderr
verify = t.stdout


# ------------------------------------------------------------------ package
def put(path, body):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='\n').write(body)


def copy(src, *dst):
    to = J(PKG, *dst)
    os.makedirs(os.path.dirname(to), exist_ok=True)
    shutil.copyfile(src, to)


for f in FILES:
    copy(J(NEW, f), u'01_覆盖到服务端根目录', 'Data', f)
    copy(J(SRV, 'Data', f), u'03_撤销', u'覆盖回服务端根目录', 'Data', f)
for f in ('01_check_gilfloor1a.sql', '02_world_gilfloor1a_v1.sql', u'可选_删除手动添加的狂暴猎手.sql'):
    copy(J(W, 'sql', f), u'02_服务端_SQL', f)
copy(J(W, 'sql', 'undo_gilfloor1a.sql'), u'03_撤销', 'undo_gilfloor1a.sql')
for f in ('build.py', 'vmap_fix.py', 'verify.py', 'scope.py', 'ray.py', 'srvray.py', 'groups.py'):
    copy(J(W, f), 'scripts', f)
put(J(PKG, 'scripts', u'验证输出.txt'), verify)
put(J(PKG, u'README_覆盖与测试说明.md'), u'''# GILFLOOR1A V1：补上大教堂等室内的服务端地面

**服务端：6 个地形碰撞/寻路文件 + world 数据库。客户端不用改。** 状态：离线核对通过，实机未测。

前提：GIL4A V1 已装。

## 原因(我做地图时的错)

游戏里看得见地板，服务端却没有：第一版生成服务端碰撞数据时，本该清掉看不见的“遮挡面”分组，却按错位的名字清掉了三栋建筑的室内部分，其中包括光明黎明大教堂的内部。所以在里面放怪会沉下去。

## 修好的三处

| 建筑 | 内容 |
|---|---|
| 光明黎明大教堂内部 | 你给的坐标处，服务端地板高度现为 29.24，与你站的高度一致；从教堂外能走进去 |
| 军事区东角建筑内部 | 同一问题 |
| 地窖走廊 | 同一问题 |

其他 799 个碰撞模型和 48 个寻路文件内容不变。

## 任务人物回到原版位置

之前因为没有地面，我把《最后的防线》挪到了门外。现在：

- 达利乌斯·克罗雷领主回到教堂内。
- 狂暴猎手 %(n)d 只回到教堂内的原版刷新点。
- 《决不投降，暂时撤退》等的文字改回“进教堂”。

## 安装

1. 对 `acore_world` 执行 `02_服务端_SQL/01_check_gilfloor1a.sql`，应为 **11、1**。
2. **停 worldserver**。
3. 把 `01_覆盖到服务端根目录` 覆盖到服务端根目录(只有 `Data/vmaps` 3 个、`Data/mmaps` 3 个文件)。
4. 执行 `02_服务端_SQL/02_world_gilfloor1a_v1.sql`，读回应为 **%(n)d、1**。
5. 启动 worldserver。删除客户端 `Cache` 目录(刷新任务文字和地图标记)。

你用 `.npc add 35627` 加的那只还在数据库里(沉在地下)。要删掉它，执行 `02_服务端_SQL/可选_删除手动添加的狂暴猎手.sql`。

## 测试

- `.go xyz -1590.99 1518.62 29.24 12654 5.95`：`.npc add temp 35627`(临时的，重启即消失)应稳稳站在地板上。
- 从大教堂广场能否走进教堂；怪追你时是否贴着地面走，不穿墙、不沉地。
- 《最后的防线》能否接、杀、交。
- 监狱屋顶、军事区铁门附近、地窖是否和原来一样。

## 撤销

停 worldserver，把 `03_撤销/覆盖回服务端根目录` 覆盖回去，执行 `03_撤销/undo_gilfloor1a.sql`，启动。
''' % dict(n=len(inF)))
put(J(PKG, 'CHECKLIST.md'), u'''# GILFLOOR1A 检查清单(2026-11-29)

| 项目 | 结果 | 证据 |
|---|---|---|
| 根因 | 清遮挡面时用根文件 MOGI 的名字偏移(零售文件里错位)，清空了 304162 组2、304704 组2、309592 组3；应看分组自己的标记和名字 | scripts/scope.py、ray.py |
| 重建 | 按分组自身标记/名字清 14 组真遮挡面；与现场比只有 3 个 vmo、3 个 mmtile 不同(另有物体模型清单因本次用空表而不同，未打包) | vmap_fix.py、build.py |
| 现场基线 | 这 6 个文件与 GIL1A V2 一致 | build.py |
| 地板 | 用户坐标处 29.24；教堂内 6 个任务点都有地面和寻路面，从广场可达 | 验证输出 |
| 未受影响 | 屋顶、监狱门、国王处寻路与高度不变 | 验证输出 |
| 其他地图 | 其他新地图的服务端生成脚本没有这一步 | 脚本检索 |
| SQL | 类型检查 0 问题；GIL4A 之上装两次一致，撤销还原 | build.py |
| 实机 | **未测** | |
''')
put(J(PKG, 'memory.md'), u'''# GILFLOOR1A V1

- 2026-11-29 用户：教堂内地面是空的，npc add 35627 沉下去。
- 根因：GIL1A 的 vmap.py 按 MOGI 名字清 antiportal，错清三组室内几何。
- 已重建 6 个文件；克罗雷与狂暴猎手回教堂内。
- 状态：候选，实机未测。
''')
put(J(PKG, 'tutor.md'), u'''# 零售建筑的“遮挡面”怎么认

看分组文件自己的 MOGP：标志 0x4000000，或 MOGP 开头的名字偏移指向 "antiportal"。根文件 MOGI 里的名字偏移在零售文件上会错位，不能用。
生成后抽查：室内几个坐标向下打射线，确认有地板。重建整张图的 vmaps + mmaps 只要几十秒。
''')
lines = []
for base_, _, fs in os.walk(PKG):
    for f in fs:
        full = J(base_, f)
        lines.append('%s  %s' % (sha(rd(full)), os.path.relpath(full, PKG).replace('\\', '/')))
put(J(PKG, 'SHA256SUMS.txt'), '\n'.join(sorted(lines, key=lambda x: x[66:])) + '\n')
assert not [l for l in lines if sha(rd(J(PKG, l[66:]))) != l[:64]]


def append(path, body):
    prev = rd(path)
    nl = b'\r\n' if b'\r\n' in prev else b'\n'
    more = (b'' if prev.endswith(b'\n') else nl) + body.encode('utf-8').replace(b'\n', nl)
    open(path, 'ab').write(more)
    assert rd(path) == prev + more


append(J(WS, u'协作说明_并行开发.md'),
       u'| 2026-11-29 | Claude | GILFLOOR1A V1：吉尔尼斯三栋建筑室内服务端地面重建 + 教堂任务人物归位 | 候选(实机未测) | 服务端 Data/vmaps 3 个 vmo、Data/mmaps 3 个 12654 tile、world SQL；无客户端 | 现场=GIL1A V2；离线射线/寻路与 SQL 通过 | 000Ascendupdate20261129/%s | 未动 GameObjectModels.dtree |\n' % NAME)
append(J(WS, 'beascendskills', 'port-retail-zone-end-to-end', 'SKILL.md'), u'''
## 教训：清遮挡面清掉了室内地板(GILFLOOR1A，2026-11-29)
- 用户实机：室内怪下沉。原因是按根文件 MOGI 名字清 antiportal；应按分组 MOGP 标志 0x4000000 或其自身名字。生成后在室内打射线抽查。脚本见包内 `scripts/vmap_fix.py`。
''')
append(J(WS, 'beascendskills', 'port-retail-dungeon-to-wotlk', 'SKILL.md'), u'''
## 教训：清遮挡面要认分组自身(GILFLOOR1A，2026-11-29)
- 服务端碰撞生成时判断 antiportal 要用分组文件 MOGP 的标志/名字，不能用根文件 MOGI 名字偏移(吉尔尼斯因此丢了教堂内部地板)。
''')
print(PKG)
print('files', len(lines), 'hashes ok')
