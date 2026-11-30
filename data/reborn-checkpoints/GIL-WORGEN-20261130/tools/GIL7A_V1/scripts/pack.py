# -*- coding: utf-8 -*-
"""Put GIL7A V1 into today's folder (world SQL and one Lua script, no client files)."""
import io, os, sys, shutil, hashlib, pickle, subprocess

sys.stdout.reconfigure(encoding='utf-8')
J = os.path.join
W = r'D:\_zsdc\gil\b7'
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
SRV = J(WS, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend')
NAME = u'claudefix_20261129_阶段GIL7A_V1_吉尔尼斯第七批_塔多伦到烬石村12个任务_Claude'
PKG = J(WS, '000Ascendupdate', '000Ascendupdate20261129', NAME)
assert not os.path.exists(PKG), 'package exists'
rd = lambda p: open(p, 'rb').read()
sha = lambda b: hashlib.sha256(b).hexdigest()
S = pickle.load(open(J(W, 'sql.pkl'), 'rb'))
r = subprocess.run([sys.executable, J(W, 'test_lua.py')], capture_output=True, text=True, encoding='utf-8', errors='replace')
assert 'checks passed' in r.stdout, r.stderr
n_lua = r.stdout.strip().split()[-1]
assert not os.path.exists(J(SRV, 'lua_scripts', 'RebornGilneasTaldoren.lua'))
t = subprocess.run([sys.executable, r'D:\_zsdc\gil\b1\typecheck.py', J(W, 'sql', '02_world_gil7a_v1.sql')], capture_output=True, text=True, encoding='utf-8', errors='replace')
assert 'problems 0 distinct 0' in t.stdout


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='\n').write(text)


def copy(src, *dst):
    to = J(PKG, *dst)
    os.makedirs(os.path.dirname(to), exist_ok=True)
    shutil.copyfile(src, to)


for f in ('01_check_gil7a.sql', '02_world_gil7a_v1.sql'):
    copy(J(W, 'sql', f), u'01_服务端_SQL', f)
copy(J(W, 'sql', 'RebornGilneasTaldoren.lua'), u'02_覆盖到服务端lua_scripts', 'RebornGilneasTaldoren.lua')
copy(J(W, 'sql', 'undo_gil7a.sql'), u'03_撤销', 'undo_gil7a.sql')
for f in ('extract.py', 'show.py', 'find7.py', 'floor.py', 'floors7.py', 'paths.py', 'disp7.py', 'texts.py', 'transform.py', 'build_sql.py', 'test_lua.py', 'pack.py', 'logcheck.py'):
    copy(J(W, f), 'scripts', f)
want = u'、'.join(str(v) for v in S['want'])
w = S['where']


def go(p, up=1.5):
    return '`.go xyz %.0f %.0f %.1f 12654`' % (p[0], p[1], p[2] + up)


first = lambda e: next((s['x'], s['y'], s['z']) for s in S['spawns'] if s['entry'] == e)
rows = [
    (u'兵临门下', u'塔多伦的达利乌斯', u'达利乌斯', u'杀 6 只尖啸女妖', go(first(37757))),
    (u'仪式的准备', u'塔多伦的法珊德拉', u'法珊德拉', u'点 6 株月叶草', go(w[9201914])),
    (u'夺回属于我们的东西', u'达利乌斯', u'达利乌斯', u'到西边小屋点箱子', go(w[9201939])),
    (u'非人非兽', u'达利乌斯', u'达利乌斯', u'依次点三处泉水', go(w[9201950])),
    (u'返回风暴谷', u'达利乌斯', u'风暴谷的格温', u'走回风暴谷', go(w[37102])),
    (u'继续向前', u'格温', u'桥边的克雷南', u'沿路进山', go(w[37874])),
    (u'风暴角的背叛', u'克雷南', u'风暴角的国王', u'杀两个叛变领主', go(w[37735])),
    (u'侧击被遗忘者', u'国王', u'马场的罗娜', u'找国王身边的休厄尔借马', go(w[38764])),
    (u'解放之日', u'马场的罗娜', u'罗娜', u'进矿洞点 5 副镣铐', go(w[9201775])),
    (u'不为任何人为奴', u'玛库斯', u'玛库斯', u'矿洞深处杀博罗索格', go(w[37802])),
    (u'最后一餐', u'麦格达', u'麦格达', u'猎杀 10 头棕色雄鹿', go(first(37786))),
    (u'把他们赶出去', u'罗娜', u'罗娜', u'烬石村杀 4 步兵和两个头目', go(w[37686])),
]
table = u'\n'.join(u'| %d | %s | %s | %s | %s | %s |' % ((n,) + row) for n, row in enumerate(rows, 1))

put(J(PKG, u'README_覆盖与测试说明.md'), u'''# GIL7A V1：吉尔尼斯第七批——塔多伦到烬石村，12 个任务

状态：离线检查通过，**实机未测**。**只改服务端**：world SQL、新增 1 个 Lua。客户端不用换补丁，不需要编译程序。

前提：GIL6A V1 已装。

## 任务线

做完第六批《野性之家塔多伦》后，达利乌斯接着给《兵临门下》，旁边的法珊德拉给《仪式的准备》(支线)。
到马场前哨后同时开三个任务(9-11)；《解放之日》交了才出现《把他们赶出去》。

| # | 任务 | 接 | 交 | 怎么做 | 传送(测试用) |
|---|---|---|---|---|---|
%s

做完后暂时没有任务了。下一批是最后 10 个：《吉尔尼斯城之战》到《终局》。

## 安装

1. 退出游戏，删除客户端 `Cache` 目录。
2. 对 `acore_world` 执行 `01_服务端_SQL/01_check_gil7a.sql`，应为 **0、0、0、1、1**。不符就停下，把结果发我。
3. 停 worldserver。
4. 把 `02_覆盖到服务端lua_scripts/RebornGilneasTaldoren.lua` 复制到服务端 `lua_scripts`。
5. 执行 `01_服务端_SQL/02_world_gil7a_v1.sql`，读回应为 **%s**。
6. 启动 worldserver。

## 测试重点(关掉 GM 模式)

- 按顺序做，哪一步没有感叹号、交不了、走不过去，告诉我任务名并截图。
- 小屋里的箱子、矿洞里的镣铐：能否走进去、点得到；矿洞和小屋室内显示是否正常。
- 三处泉水：点了是否计数，泉水不应消失。
- 借马：和休厄尔对话能否传送到马场。
- 几个头目的难度是否合适。

## 和原版不一样的地方

| 原版 | 本批 |
|---|---|
| 拾取月叶草、神秘古物，收集鹿肉 | 点物件计数；鹿肉改为猎杀雄鹿计数，不进背包 |
| 吹塔多伦号角让追踪者开战 | 没有号角，黑暗游侠直接守在小屋 |
| 喝泉水的幻象过场 | 点泉水直接计数 |
| 潜行药水暗杀领主 | 直接打 |
| 骑马赶路的过场 | 和休厄尔对话传送 |
| 解开镣铐放出村民 | 只计数，村民不动 |
| 人物按进度出现消失、任务奖励装备 | 没做 |

部分人物用客户端自带或本地图已做的外观(种族和性别已核对)。中文任务文字是自译的。

## 撤销

停 worldserver，删除 `lua_scripts/RebornGilneasTaldoren.lua`，执行 `03_撤销/undo_gil7a.sql`，启动。
''' % (table, want))

put(J(PKG, 'CHECKLIST.md'), u'''# GIL7A V1 检查清单(2026-11-29)

| 项目 | 结果 | 证据 |
|---|---|---|
| 零售数据 | 任务、发放交付、目标、刷新点取自 LoreWalkerTDB；中文为自译 | scripts/extract.py, find7.py, texts.py |
| 链路模拟 | 12 个按服务端可接规则走通，发放交付者在场且带任务标记 | build_sql.py |
| 服务端地面 | 人物、怪、物件在寻路网格主连通块上；相邻任务点之间步行可达 | floors7.py, paths.py |
| 室内 | 小屋、矿洞有服务端模型地板 | floors7.py |
| 外观 | 借用外观核对了模型、种族、性别 | disp7.py |
| 编号 | 生物、任务、物件编号不在原版库，也不在已交付包 | build_sql.py |
| SQL | 类型检查 0 问题；前六批之上装两次一致，撤销后所有行还原(sqlite) | typecheck.py, build_sql.py |
| 脚本 | Lua 5.2 模拟 %s 项通过(借马) | test_lua.py |
| 生命周期 | 无定时器；传送为一次性事件 | Lua |
| 实机 | **未测**：室内显示、物件点击、泉水不消失、难度 | |
''' % n_lua)

put(J(PKG, 'memory.md'), u'''# GIL7A V1

- 2026-11-29 用户：完善第六批、做第七批，下午测试。
- 12 个任务：24627、24628、24646、24593、24673、24672、24592、24677、24575、24674、24675、24676。
- 脚本 RebornGilneasTaldoren.lua(休厄尔借马)。只改服务端。
- 第六批复查：服务端启动日志无本批错误，任务点间步行可达，马车模型文件齐全；未改动。
- 下一批：24904 起最后 10 个(吉尔尼斯城之战到终局 26706)。
- 状态：候选，实机未测。
''')

put(J(PKG, 'tutor.md'), u'''# 批次交付前的路线与日志检查

在服务端寻路网格上算相邻任务点的步行路程，能发现走不到的人物。装过的批次要看启动日志：本图的 “wrong spawn mask ... skip” 读源码确认只是警告。
''')

lines = []
for base, _, fs in os.walk(PKG):
    for f in fs:
        full = J(base, f)
        lines.append('%s  %s' % (sha(rd(full)), os.path.relpath(full, PKG).replace(os.sep, '/')))
put(J(PKG, 'SHA256SUMS.txt'), '\n'.join(sorted(lines, key=lambda x: x[66:])) + '\n')
assert not [l for l in lines if sha(rd(J(PKG, l[66:]))) != l[:64]]


def append(path, body):
    old = rd(path)
    nl = b'\r\n' if b'\r\n' in old else b'\n'
    extra = (b'' if old.endswith(b'\n') else nl) + body.encode('utf-8').replace(b'\n', nl)
    open(path, 'ab').write(extra)
    assert rd(path) == old + extra


append(J(WS, u'协作说明_并行开发.md'),
       u'| 2026-11-29 | Claude | GIL7A V1：吉尔尼斯第七批 12 任务(塔多伦到烬石村) | 候选(实机未测) | 仅 world SQL(含 24617 RewardNextQuest 一行) + 新增 lua_scripts/RebornGilneasTaldoren.lua；无客户端/DBC/C++ | 前提 GIL6A V1；离线装两次与撤销、Lua %s 项通过 | 000Ascendupdate20261129/%s | 与 Codex 当日项目无交叉 |\n' % (n_lua, NAME))
append(J(WS, 'beascendskills', 'port-retail-zone-end-to-end', 'SKILL.md'), u'''
## 交付前算步行路线(GIL7A，2026-11-29)
- 用服务端寻路网格算相邻任务点步行路程(scripts/paths.py)；室内目标再向下打射线确认有地板。
''')
print(PKG)
print('files', len(lines), 'hashes ok')
