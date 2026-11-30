# -*- coding: utf-8 -*-
"""Put GIL3A V1 (prison line + worgen look fix) into today's folder, after rechecking that the live files are still the inputs."""
import io, os, sys, shutil, hashlib, pickle, struct, glob

exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])
J = os.path.join
W = r'D:\_zsdc\gil\b3'
OUT = J(W, 'out')
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
SRV_ROOT = J(WS, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend')
NAME = u'claudefix_20261129_阶段GIL3A_V1_吉尔尼斯监狱线任务_含狼人鬃毛脸部修复_Claude'
PKG = J(WS, '000Ascendupdate', '000Ascendupdate20261129', NAME)
assert not os.path.exists(PKG), 'package exists'
rd = lambda p: open(p, 'rb').read()
sha = lambda b: hashlib.sha256(b).hexdigest()
S = pickle.load(open(J(W, 'sql.pkl'), 'rb'))
rel = lambda base: sorted(os.path.relpath(J(a, f), base) for a, _, fs in os.walk(base) for f in fs)
# ------------------------------------------------------------------ the live files are still what the outputs were built on
ledger = []
for name, which, folder in (('CreatureDisplayInfo.dbc', 'Patch-YB.mpq', 'Patch-YB'), ('CreatureDisplayInfoExtra.dbc', 'Patch-X.mpq', 'Patch-X')):
    live = dict(carriers('DBFilesClient' + B + name))[which]
    before = rd(J(OUT, 'undo_client_' + folder, 'DBFilesClient', name))
    assert live == before, ('client changed', name)
    ledger.append((u'客户端 %s %s' % (folder[6:], name), sha(before), sha(rd(J(OUT, 'client_' + folder, 'DBFilesClient', name)))))
for f in rel(J(OUT, 'server')):
    before = rd(J(OUT, 'undo_server', f))
    assert rd(J(SRV_ROOT, f)) == before, ('server changed', f)
    ledger.append((u'服务端 ' + f.replace('\\', '/'), sha(before), sha(rd(J(OUT, 'server', f)))))
assert not os.path.exists(J(SRV_ROOT, 'lua_scripts', 'RebornGilneasPrison.lua'))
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
copy(J(W, 'sql', 'RebornGilneasPrison.lua'), u'04_覆盖到服务端根目录', 'lua_scripts', 'RebornGilneasPrison.lua')
for f in ('01_check_gil3a.sql', '02_world_gil3a_v1.sql'):
    copy(J(W, 'sql', f), u'05_服务端_SQL', f)
tree(J(OUT, 'undo_client_Patch-YB'), u'06_撤销', u'导回Patch-YB.mpq')
tree(J(OUT, 'undo_client_Patch-X'), u'06_撤销', u'导回Patch-X.mpq')
tree(J(OUT, 'undo_server'), u'06_撤销', u'覆盖回服务端根目录')
copy(J(W, 'sql', 'undo_gil3a.sql'), u'06_撤销', 'undo_gil3a.sql')
copy(J(W, 'preview_worgen.png'), u'预览', u'狼人新外观_离线渲染.png')
copy(J(W, 'composed.png'), u'预览', u'克罗雷身体贴图.png')
for f in ('extract.py', 'look.py', 'build_sql.py', 'pack.py', 'test_lua.py', 'wgn_render.py'):
    copy(J(W, f), 'scripts', f)
want = u'、'.join(str(v) for v in S['want'])

put(J(PKG, u'README_覆盖与测试说明.md'), u'''# GILCHAIN GIL3A V1：吉尔尼斯监狱线任务 + 狼人鬃毛和脸部修复

状态：离线检查通过，**实机未测**。客户端改 2 个 DBC、加 5 张贴图；服务端 6 个 DBC、1 个 Lua、world SQL。不需要编译程序。

前提：GIL2B V1(第二批)的客户端、服务端文件和 SQL 已装。

## 一、任务

第二批做完后国王没有后续任务，本包接上监狱这一段：

| 顺序 | 任务 | 接 | 交 |
|---|---|---|---|
| 1 | 旧日恩怨 | 格雷迈恩国王 | 布罗德里克队长 |
| 支线 | 顺手的事(杀 5 只血牙狼人) | 高弗雷勋爵 | 高弗雷勋爵 |
| 2 | 监狱屋顶 | 布罗德里克队长 | 楼上的达利乌斯·克罗雷领主 |
| 3 | 命悬一线(屋顶坚守) | 克罗雷领主 | 克罗雷领主 |
| 4 | 手足同袍 | 克罗雷领主 | 格雷迈恩国王 |

- 接到《旧日恩怨》后，回高弗雷勋爵处拿支线。
- 《命悬一线》：站在屋顶上，狼人幼崽每 10 秒扑上来 2 只(场上最多 6 只)。守满 2 分钟记一个目标，另需杀 10 只。离开屋顶或死亡，计时重来。
- 第二批各职业任务：现在交任务后会依次自动弹出下一个(引路 → 学技能 → 人多安全 → 旧日恩怨)。任务能不能接的条件没有改。
- 做完《手足同袍》后暂时又没有任务了：军火库、救克雷南那几个在下一批。

## 二、狼人鬃毛和脸部

原因(我之前做外观时的问题)：这些狼人按玩家角色模型拼装，鬃毛没有贴上图而发白，脸又用了另一套深色头部，颜色对不上。

改法：7 个狼人外观改用客户端自带的高清狼人生物模型，身体和脸套零售原版贴图，鬃毛和红眼睛用同色系固定贴图。商人广场和军事区的狼人都生效。见 `预览/狼人新外观_离线渲染.png`(用我自己的渲染器画的，游戏里部件细节可能略有出入)。

## 安装(先退出游戏，关掉 MPQ 编辑器)

1. 客户端：把 `01_导入Patch-YB.mpq`、`02_导入Patch-X.mpq`、`03_导入Patch-ZC.mpq_只有新贴图` 里的文件按原路径导入同名补丁。删除客户端 `Cache` 目录。
2. 对 `acore_world` 执行 `05_服务端_SQL/01_check_gil3a.sql`，应为 **0、0、8、1、1**。不符就停下，把结果发我。
3. 停 worldserver。
4. 把 `04_覆盖到服务端根目录` 的内容覆盖到服务端根目录。
5. 执行 `05_服务端_SQL/02_world_gil3a_v1.sql`，读回应为 **%(want)s**。
6. 启动 worldserver。

## 测试(关掉 GM 模式)

| 内容 | 传送 | 看什么 |
|---|---|---|
| 接续 | `.go xyz -1767 1348 23 12654` | 已交过《人多安全》的角色，国王头上应有《旧日恩怨》 |
| 队长 | `.go xyz -1755 1418 25 12654` | 能交接；**从这里能否走楼梯上到屋顶** |
| 屋顶 | `.go xyz -1680 1442 53 12654` | 狼人是否扑上来、2 分钟提示、两个目标都能完成 |
| 狼人 | `.go xyz -1451 1403 37 12654` | 鬃毛、脸、身体颜色是否一致，走路和攻击动作是否正常 |

楼梯走不上去请截图告诉我(可以先用上面的屋顶传送继续做任务)。

## 和原版不一样的地方

- 人物固定站位，没有做按任务进度出现和消失。
- 屋顶守卫战是本服用脚本实现的节奏。
- 屋顶上的托比亚斯留到下一批。

## 还没处理

- 国王附近有女性幸存者看起来像没穿衣服。请选中她输入 `.npc info`，把 DisplayID 发我。
- 重装 GIL2B 的 SQL 会断开任务接续，需要再执行本包第 5 步。

## 撤销

1. 退出游戏，停 worldserver。
2. 把 `06_撤销/导回Patch-YB.mpq`、`导回Patch-X.mpq` 导回对应补丁(新贴图留着不影响)。
3. 把 `06_撤销/覆盖回服务端根目录` 覆盖回去，删除 `lua_scripts/RebornGilneasPrison.lua`。
4. 执行 `06_撤销/undo_gil3a.sql`，启动 worldserver。

如果在本包之后又装过改同一批 DBC 的包，不要用这里的撤销文件覆盖。
''' % {'want': want})

put(J(PKG, 'CHECKLIST.md'), u'''# GIL3A V1 检查清单(2026-11-29)

| 项目 | 结果 | 证据 |
|---|---|---|
| 零售数据 | 任务、发放交付、目标、场景阶段条件取自 LoreWalkerTDB | scripts/extract.py |
| 批次顺序 | 阶段条件显示监狱线在军火库之前，台账原顺序有误 | phase_area / conditions |
| 前置与接续 | 8 个人多安全 NextQuestID=14157；支线用条件表要求已接 14157 | build_sql.py |
| 各职业可走通 | 13 个职业掩码模拟都能走到 26129(sqlite) | build_sql.py |
| 编号占用 | 任务和生物编号不在原版库；计数生物 9214154 新编号 | build_sql.py |
| SQL 类型 | 502 个值 0 问题 | typecheck.py |
| 离线执行 | 第一、二批之上装两次一致，撤销后所有行还原 | build_sql.py |
| 屋顶脚本 | Lua 5.2 模拟 17 项通过 | test_lua.py |
| 克罗雷外观 | 零售身体贴图 + 红胡子客户端头部 | 预览 |
| 狼人外观 | 生物模型 worgenmale2；只改自建 7 行；缩放按原总缩放换算；声音编号沿用 | look.py、预览 |
| 共享文件 | 打包时现场与构建输入逐一比对一致 | pack.py、台账 |
| 联动 | 掉落、经验、任务计数按生物编号，与外观无关 | |
| 生命周期 | 召唤的幼崽脱战 20 秒消失；任务完成或离开屋顶停止出怪 | Lua |
| 实机 | **未测**：楼梯能否走上屋顶、屋顶战节奏、狼人动作与部件、克罗雷外观 | |
| 版权 | 含零售贴图，只在本地包内，不入公开仓库 | |
''')

put(J(PKG, 'memory.md'), u'''# GIL3A V1

- 2026-11-29 用户：德鲁伊月火术后没有任务；狼人头发和脸有问题。
- 任务：14157、24930、28850、14154、26129；二批 RewardNextQuest 改成引路→技能→人多安全→14157。
- 屋顶：RebornGilneasPrison.lua，120 秒 + 10 只幼崽，计数生物 9214154。
- 狼人：CreatureDisplayInfo 712011-13、712030-33 改为 worgenmale2(模型 7463)，贴图 RebornGilWorgen_46154x/461551，部件 0x333303。
- 新外观 712035(克罗雷)。
- 状态：候选，实机未测。女性幸存者像裸体的问题待 DisplayID。
- 下一批：14159、14204、14214、14293、14294(军火库、潜伏者、救克雷南、格雷迈恩庭院)。
''')

put(J(PKG, 'tutor.md'), u'''# 两条经验

## 狼人 NPC 别按玩家角色模型拼
客户端 NPC 角色模型的鬃毛贴图槽(类型 8)可能没有绑定，毛发发白。客户端自带的 `Creature/worgen/male/worgenmale2` 是生物模型，身体贴图版式与零售狼人 SD 贴图相同(2:1，左身体右脸)，
用 CreatureDisplayInfo 的三个贴图变体指定身体、毛发、眼睛即可；部件由 CreatureGeosetData 按半字节选。改之前先蒙皮渲染看一遍。

## 查“没任务了”
先分清是链断了还是下一批没做；零售的场景阶段条件(phase_area + conditions)能看出任务真实先后。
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


append(J(WS, u'台账_YB_XA共享文件哈希.md'), u'\n## 2026-11-29 GIL3A V1(Claude，待用户安装；输入=GIL2B V1 装后现场)\n|文件|输入|输出|\n|---|---|---|\n' + ''.join(u'|%s|%s|%s|\n' % l for l in ledger))
append(J(WS, u'协作说明_并行开发.md'),
       u'| 2026-11-29 | Claude | GIL3A V1：吉尔尼斯监狱线 5 任务 + 二批接续 + 狼人 7 个外观改生物模型 | 候选(实机未测) | 客户端 YB CreatureDisplayInfo、X CreatureDisplayInfoExtra、ZC 新贴图 5；服务端同两 DBC(双语)、lua_scripts/RebornGilneasPrison.lua、world SQL | 现场=GIL2B 输出，离线装与撤销、Lua 17 项通过；哈希见台账 | 000Ascendupdate20261129/%s | Codex 再改这两张表请以本包输出或现场最新为底 |\n' % NAME)
append(J(WS, 'beascendskills', 'port-retail-zone-end-to-end', 'SKILL.md'), u'''
## 候选：狼人 NPC 用生物模型 + 监狱线(GIL3A V1，2026-11-29，实机未测)
- 角色模型拼的狼人鬃毛发白(用户实机截图)；改用客户端 `worgenmale2` 生物模型套零售 SD 贴图，见包内 `scripts/look.py`、`wgn_render.py`。
- 蒙皮带贴图的离线渲染能在出包前发现部件问题(模板自带的白胡子就是这样去掉的)。
- 任务真实先后以零售 phase_area/conditions 为准，别只看 PrevQuestID。
''')
print(PKG)
print('files', len(lines), 'hashes ok | ledger rows', len(ledger), '| textures', new_tex)
