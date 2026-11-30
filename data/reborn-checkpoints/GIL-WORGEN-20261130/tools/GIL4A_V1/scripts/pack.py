# -*- coding: utf-8 -*-
"""Put GIL4A V1 into today's folder, after rechecking that the live files are still the inputs."""
import io, os, sys, shutil, hashlib, pickle, subprocess

exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])
J = os.path.join
W = r'D:\_zsdc\gil\b4'
OUT = J(W, 'out')
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
SRV_ROOT = J(WS, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend')
NAME = u'claudefix_20261129_阶段GIL4A_V1_吉尔尼斯第四批_军火库到暮湾镇15个任务_Claude'
PKG = J(WS, '000Ascendupdate', '000Ascendupdate20261129', NAME)
assert not os.path.exists(PKG), 'package exists'
rd = lambda p: open(p, 'rb').read()
sha = lambda b: hashlib.sha256(b).hexdigest()
S = pickle.load(open(J(W, 'sql.pkl'), 'rb'))
rel = lambda base: sorted(os.path.relpath(J(a, f), base) for a, _, fs in os.walk(base) for f in fs)
t = subprocess.run([sys.executable, J(W, 'test_lua.py')], capture_output=True, text=True, encoding='utf-8', errors='replace')
assert 'checks passed' in t.stdout, t.stderr
ledger = []
book = open(J(WS, u'台账_YB_XA共享文件哈希.md'), encoding='utf-8', errors='replace').read()
for name, which, folder in (('CreatureDisplayInfo.dbc', 'Patch-YB.mpq', 'Patch-YB'), ('CreatureDisplayInfoExtra.dbc', 'Patch-X.mpq', 'Patch-X')):
    live = dict(carriers('DBFilesClient' + B + name))[which]
    before = rd(J(OUT, 'undo_client_' + folder, 'DBFilesClient', name))
    assert live == before, ('client changed', name)
    assert sha(before) in book, ('input is not a ledger state', name)
    ledger.append((u'客户端 %s %s' % (folder[6:], name), sha(before), sha(rd(J(OUT, 'client_' + folder, 'DBFilesClient', name)))))
for f in rel(J(OUT, 'server')):
    before = rd(J(OUT, 'undo_server', f))
    assert rd(J(SRV_ROOT, f)) == before, ('server changed', f)
    assert sha(before) in book, ('input is not a ledger state', f)
    ledger.append((u'服务端 ' + f.replace('\\', '/'), sha(before), sha(rd(J(OUT, 'server', f)))))
assert not os.path.exists(J(SRV_ROOT, 'lua_scripts', 'RebornGilneasDusk.lua'))
new_tex = rel(J(OUT, 'zc'))
for f in new_tex:
    assert not carriers(f), ('texture name already used', f)


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='\n').write(text)


def copy(src, *dst):
    to = J(PKG, *dst)
    os.makedirs(os.path.dirname(to), exist_ok=True)
    shutil.copyfile(src, to)


def tree(src, *dst):
    for f in rel(src):
        copy(J(src, f), *(dst + (f,)))


tree(J(OUT, 'client_Patch-YB'), u'01_导入Patch-YB.mpq')
tree(J(OUT, 'client_Patch-X'), u'02_导入Patch-X.mpq')
tree(J(OUT, 'zc'), u'03_导入Patch-ZC.mpq_只有新贴图')
tree(J(OUT, 'server'), u'04_覆盖到服务端根目录')
copy(J(W, 'sql', 'RebornGilneasDusk.lua'), u'04_覆盖到服务端根目录', 'lua_scripts', 'RebornGilneasDusk.lua')
for f in ('01_check_gil4a.sql', '02_world_gil4a_v1.sql'):
    copy(J(W, 'sql', f), u'05_服务端_SQL', f)
tree(J(OUT, 'undo_client_Patch-YB'), u'06_撤销', u'导回Patch-YB.mpq')
tree(J(OUT, 'undo_client_Patch-X'), u'06_撤销', u'导回Patch-X.mpq')
tree(J(OUT, 'undo_server'), u'06_撤销', u'覆盖回服务端根目录')
copy(J(W, 'sql', 'undo_gil4a.sql'), u'06_撤销', 'undo_gil4a.sql')
copy(J(W, 'composed.png'), u'预览', u'六个新角色的身体贴图.png')
for f in ('extract.py', 'look.py', 'texts.py', 'build_sql.py', 'pack.py', 'test_lua.py', 'paths.py', 'floor.py'):
    copy(J(W, f), 'scripts', f)
want = u'、'.join(str(v) for v in S['want'])


def go(p, up=1.5):
    return '`.go xyz %.0f %.0f %.0f 12654`' % (p[0], p[1], p[2] + up)


w = S['where']
rows = [
    (u'叛军领主的军火库', u'国王(原地)', u'地窖里的阿维利', u'谈话', go(w[35369])),
    (u'来自阴影', u'地窖里的罗娜', u'罗娜', u'杀 6 只血牙潜伏者', go(w[35378])),
    (u'给格雷迈恩的消息', u'罗娜', u'国王', u'谈话', go((-1768, 1348, 20))),
    (u'营救克雷南·阿朗纳斯', u'国王', u'高弗雷勋爵(国王身边)', u'找到克雷南并对话', go(w[35753])),
    (u'重整旗鼓', u'高弗雷', u'格雷迈恩庭院的国王', u'走过去', go(w[35911])),
    (u'牺牲', u'庭院的克罗雷', u'大教堂广场的托比亚斯', u'杀 10 只血牙猎手', go(w[35618])),
    (u'血与灰烬', u'托比亚斯', u'托比亚斯', u'杀 20 只血牙猎手(点火炮)', go(S['cannons'][0][2:5])),
    (u'决不投降，暂时撤退', u'托比亚斯', u'克罗雷(托比亚斯旁边)', u'谈话', go(w[35566])),
    (u'最后的防线', u'克罗雷', u'克罗雷', u'杀 8 只狂暴猎手', go(w[35566])),
    (u'人性的最后机会', u'克罗雷', u'暮湾镇的国王', u'接下后被扑倒传送', go(w[36332])),
    (u'重归人类', u'暮湾镇的高弗雷', u'克雷南', u'谈话', go(w[36170])),
    (u'急需药材', u'克雷南', u'曼德拉草箱子', u'走到箱子点它', go(S['crate'][1:4])),
    (u'入侵', u'箱子旁的巡逻兵', u'格温', u'谈话', go(w[34571])),
    (u'杀人或被杀', u'格温', u'利亚姆王子', u'走过去', go(w[36140])),
    (u'坚守防线', u'利亚姆', u'利亚姆', u'杀 10 名被遗忘者', go(w[36140])),
]
table = u'\n'.join(u'| %d | %s | %s | %s | %s | %s |' % ((n,) + r) for n, r in enumerate(rows, 1))

put(J(PKG, u'README_覆盖与测试说明.md'), u'''# GIL4A V1：吉尔尼斯第四批——军火库到暮湾镇，15 个任务

状态：离线检查通过，**实机未测**。客户端改 2 个 DBC、加 6 张贴图；服务端 4 个 DBC、1 个 Lua、world SQL。不需要编译程序。

前提：GIL3A V1(上一批)的客户端、服务端文件和 SQL 已装。

## 任务线

接在《手足同袍》后面：交给国王时会直接弹出第一个。已经交过的角色回国王处接。

| # | 任务 | 接 | 交 | 怎么做 | 传送(测试用) |
|---|---|---|---|---|---|
%s

做完《坚守防线》后暂时没有任务了，下一批从暮湾镇继续。

## 安装(先退出游戏，关掉 MPQ 编辑器)

1. 客户端：把 `01`、`02`、`03` 三个文件夹里的文件按原路径导入同名补丁。删除客户端 `Cache` 目录。
2. 对 `acore_world` 执行 `05_服务端_SQL/01_check_gil4a.sql`，应为 **0、0、0、1、1**。不符就停下，把结果发我。
3. 停 worldserver。
4. 把 `04_覆盖到服务端根目录` 的内容覆盖到服务端根目录。
5. 执行 `05_服务端_SQL/02_world_gil4a_v1.sql`，读回应为 **%s**。
6. 启动 worldserver。

## 测试重点(关掉 GM 模式)

- 按顺序做，哪一步没有感叹号、交不了、走不过去，告诉我任务名并截图。
- 火炮：接《血与灰烬》后点广场上的叛军火炮，应一次放倒几只狼人，装填 10 秒。炮的位置和朝向看着是否合理。
- 《人性的最后机会》：接下约 3 秒后传送到暮湾镇。没传送就用表里的传送过去，并告诉我。
- 地窖、格雷迈恩庭院、暮湾镇这几段路能否走通。
- 新角色外观：阿维利、克雷南、托比亚斯、克罗雷、利亚姆。

## 和原版不一样的地方

| 原版 | 本批 |
|---|---|
| 坐克罗雷的马车围赶 30 只猎手 | 自己走过去，杀 10 只 |
| 操纵火炮杀 80 只 | 点火炮或亲自动手，杀 20 只 |
| 骑国王的马救克雷南 | 走过去对话 |
| 大教堂内部的最后一战 | 挪到教堂门前广场(服务端没有教堂内部地面) |
| 被咬时的过场 | 一句提示后传送 |
| 阿维利变身、人物按进度出现消失 | 没做，人物固定站位 |
| 罗娜的追踪犬、任务奖励装备 | 没做 |

罗娜和被遗忘者暂时用客户端自带的人物外观(女性角色按零售贴图合成还有问题，见下)。

## 还没处理

- **初代狼人(种族 124)的变身和双形态**没有放进本批：剧情走到这里了，但它需要改程序，我另做一批。
- 国王附近像没穿衣服的女幸存者：还需要你选中她 `.npc info` 发我 DisplayID。

## 撤销

1. 退出游戏，停 worldserver。
2. 把 `06_撤销/导回Patch-YB.mpq`、`导回Patch-X.mpq` 导回对应补丁(新贴图留着不影响)。
3. 把 `06_撤销/覆盖回服务端根目录` 覆盖回去，删除 `lua_scripts/RebornGilneasDusk.lua`。
4. 执行 `06_撤销/undo_gil4a.sql`，启动 worldserver。

如果在本包之后又装过改同一批 DBC 的包，不要用这里的撤销文件覆盖。
''' % (table, want))

put(J(PKG, 'CHECKLIST.md'), u'''# GIL4A V1 检查清单(2026-11-29)

| 项目 | 结果 | 证据 |
|---|---|---|
| 零售数据 | 任务、发放交付、目标、场景阶段取自 LoreWalkerTDB；中文为自译 | scripts/extract.py, texts.py |
| 顺序 | 按零售阶段条件排：军火库 → 庭院 → 教堂 → 暮湾镇 | phase_area / conditions |
| 链路模拟 | 15 个依次可接，发放与交付者在场且带任务标记，目标有刷新点 | build_sql.py |
| 路线 | 寻路网格上各任务点可走通(含已装的三道门)；教堂内部不可达，已外移 | paths.py, floor.py |
| 成群怪 | 按间距去重，主动距离 10 码、不呼叫同伴，任务人物周围清空 | build_sql.py |
| 编号 | 生物、任务、物体编号不在原版库，也不在已交付包 | build_sql.py |
| SQL | 类型检查 0 问题；前三批之上装两次一致，撤销后所有行还原(sqlite) | typecheck.py, build_sql.py |
| 脚本 | Lua 5.2 模拟 13 项通过(对话营救、火炮、传送) | test_lua.py |
| 共享文件 | 打包时现场与构建输入一致，且是台账里的状态 | pack.py |
| 生命周期 | 无定时器常驻；火炮装填只记时间；传送为一次性事件 | Lua |
| 实机 | **未测**：交互、火炮、传送、新外观、教堂广场站位 | |
| 版权 | 含零售贴图，只在本地包内，不入公开仓库 | |
''')

put(J(PKG, 'memory.md'), u'''# GIL4A V1

- 2026-11-29 用户：做完监狱线又没任务，要求一批多一些。本批 15 个：14159 到 14347。
- 脚本 RebornGilneasDusk.lua：克雷南对话、火炮(物体 9196400)、14375 传送。
- 教堂内部无服务端地面，克罗雷(35566)和狂暴猎手放在广场。
- 新外观 712036-712041。
- 用户确认：GIL3A 的屋顶任务能做完并交给国王。
- 未做：种族 124 变身/双形态(C++)；女幸存者外观；下一批从暮湾镇(14348 起)。
''')

put(J(PKG, 'tutor.md'), u'''# 大批任务移植

1. 先用零售 phase_area/conditions 排顺序，再按顺序写前置。
2. 放怪放人前查服务端地面：寻路网格画图，空白处向下打一条射线看碰撞模型有没有地板。没有就挪到室外并写明。
3. 载具、过场先用“点物体 / 对话 / 传送”的简单做法顶上，在说明里逐条列出和原版的差别。
4. 自译文本放单独文件，便于改。
''')

lines = []
for base, _, fs in os.walk(PKG):
    for f in fs:
        full = J(base, f)
        lines.append('%s  %s' % (sha(rd(full)), os.path.relpath(full, PKG).replace('\\', '/')))
put(J(PKG, 'SHA256SUMS.txt'), '\n'.join(sorted(lines, key=lambda x: x[66:])) + '\n')
assert not [l for l in lines if sha(rd(J(PKG, l[66:]))) != l[:64]]


def append(path, body):
    old = rd(path)
    nl = b'\r\n' if b'\r\n' in old else b'\n'
    extra = (b'' if old.endswith(b'\n') else nl) + body.encode('utf-8').replace(b'\n', nl)
    open(path, 'ab').write(extra)
    assert rd(path) == old + extra


append(J(WS, u'台账_YB_XA共享文件哈希.md'), u'\n## 2026-11-29 GIL4A V1(Claude，待用户安装；输入=GIL3A V1 装后现场)\n|文件|输入|输出|\n|---|---|---|\n' + ''.join(u'|%s|%s|%s|\n' % l for l in ledger))
append(J(WS, u'协作说明_并行开发.md'),
       u'| 2026-11-29 | Claude | GIL4A V1：吉尔尼斯第四批 15 任务(军火库到暮湾镇) | 候选(实机未测) | 客户端 YB CreatureDisplayInfo、X CreatureDisplayInfoExtra、ZC 新贴图 6；服务端同两 DBC(双语)、lua_scripts/RebornGilneasDusk.lua、world SQL | 现场=GIL3A 输出，离线装与撤销、Lua 13 项通过；哈希见台账 | 000Ascendupdate20261129/%s | 124 双形态未做；Codex 再改这两张表请以本包输出或现场最新为底 |\n' % NAME)
append(J(WS, 'beascendskills', 'port-retail-zone-end-to-end', 'SKILL.md'), u'''
## 候选：大批任务与室内地面(GIL4A V1，2026-11-29，实机未测)
- 放室内内容前核对服务端碰撞模型是否有地板(吉尔尼斯大教堂内部没有)，见包内 `scripts/floor.py`、`paths.py`。
- 载具类任务的简化做法：goober 物体 + ALE 事件 14(火炮)；对话计数(营救)；接任务后传送(被咬)。
''')
print(PKG)
print('files', len(lines), 'hashes ok | ledger rows', len(ledger), '| textures', len(new_tex))
