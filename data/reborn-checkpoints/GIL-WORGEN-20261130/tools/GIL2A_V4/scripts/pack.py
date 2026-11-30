# -*- coding: utf-8 -*-
"""Package GIL2A V1 (Merchant Square batch) and update ledger / coordination log."""
import io, os, sys, glob, shutil, struct, hashlib, pickle

exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])
J = os.path.join
W = r'D:\_zsdc\gil\b1'
OUT = J(W, 'out')
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
SRV = J(WS, r'beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend')
CLIENT = u'C:\\000ref\\WarcraftXL试装_client'
NAME = u'claudefix_20261128_阶段GIL2A_V1_吉尔尼斯第一批_商人广场任务NPC原版外观_Claude'
PKG = J(WS, '000Ascendupdate', '000Ascendupdate20261128', NAME)
assert not os.path.exists(PKG)
BUILD = 'c9fa1a64b0170829cc5c5c98c71025c3'
LK = pickle.load(open(J(W, 'looks_built.pkl'), 'rb'))
S = pickle.load(open(J(W, 'sql.pkl'), 'rb'))
A = pickle.load(open(J(W, 'assets.pkl'), 'rb'))
D_ = pickle.load(open(J(W, 'data.pkl'), 'rb'))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(data)


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='\n').write(text)


U = J(PKG, u'08_撤销')
hashes = []
ARCH = {'Patch-YB': u'01_导入Patch-YB.mpq', 'Patch-X': u'02_导入Patch-X.mpq', 'Patch-XA': u'03_导入Patch-XA.mpq'}
for d in sorted(glob.glob(J(OUT, 'client_*'))):
    arch_ = os.path.basename(d)[len('client_'):]
    assert arch_ in ARCH, arch_
    for p in glob.glob(J(d, 'DBFilesClient', '*.dbc')):
        n = os.path.basename(p)
        old = open(J(OUT, 'undo_client_' + arch_, 'DBFilesClient', n), 'rb').read()
        live = dict(carriers('DBFilesClient' + B + n))[arch_ + '.mpq']
        assert live == old, 'client %s %s changed since the build - rebuild' % (arch_, n)
        new = open(p, 'rb').read()
        write(J(PKG, ARCH[arch_], 'DBFilesClient', n), new)
        write(J(U, u'导入%s.mpq' % arch_, 'DBFilesClient', n), old)
        hashes.append((u'客户端 %s %s' % (arch_[6:], n), old, new))
zc_new = []
for dp, _, fs in os.walk(J(OUT, 'zc')):
    for f in fs:
        rel = os.path.relpath(J(dp, f), J(OUT, 'zc'))
        assert not carriers(rel), 'already in the client: ' + rel
        write(J(PKG, u'04_导入Patch-ZC.mpq_只有新贴图', rel), open(J(dp, f), 'rb').read())
        zc_new.append(rel.replace(B, '/'))
CR = J(PKG, u'05_覆盖到客户端根目录')
al_old = open(J(OUT, 'undo_clientroot', 'Data', 'Retail', 'aliases_maps.csv'), 'rb').read()
assert open(J(CLIENT, 'Data', 'Retail', 'aliases_maps.csv'), 'rb').read() == al_old
al_new = open(J(OUT, 'clientroot', 'Data', 'Retail', 'aliases_maps.csv'), 'rb').read()
write(J(CR, 'Data', 'Retail', 'aliases_maps.csv'), al_new)
write(J(U, u'覆盖到客户端根目录', 'Data', 'Retail', 'aliases_maps.csv'), al_old)
hashes.append((u'客户端 aliases_maps.csv', al_old, al_new))
cache_new = []
for f in A:
    src = J(W, 'stage', 'Data', 'Retail', 'CdnCache', 'wow-' + BUILD, '2', 'strict', 'id-%d.bin' % f)
    rel = J('Data', 'Retail', 'CdnCache', 'wow-' + BUILD, '2', 'strict', 'id-%d.bin' % f)
    write(J(CR, rel), open(src, 'rb').read())
    if not os.path.exists(J(CLIENT, rel)):
        cache_new.append(rel.replace(B, '/'))
SV = J(PKG, u'06_覆盖到服务端根目录')
for dp, _, fs in os.walk(J(OUT, 'server')):
    for f in fs:
        rel = os.path.relpath(J(dp, f), J(OUT, 'server'))
        old = open(J(OUT, 'undo_server', rel), 'rb').read()
        assert open(J(SRV, rel), 'rb').read() == old, 'server %s changed since the build - rebuild' % rel
        new = open(J(dp, f), 'rb').read()
        write(J(SV, rel), new)
        write(J(U, u'覆盖到服务端根目录', rel), old)
        hashes.append((u'服务端 ' + rel.replace(B, '/'), old, new))
assert not os.path.exists(J(SRV, 'lua_scripts', 'RebornGilneas.lua'))
write(J(SV, 'lua_scripts', 'RebornGilneas.lua'), open(J(W, 'RebornGilneas.lua'), 'rb').read())
for f in ('01_check_gil2a.sql', '02_world_gil2a_v1.sql'):
    write(J(PKG, u'07_服务端_SQL', f), open(J(W, 'sql', f), 'rb').read())
write(J(U, 'undo_gil2a.sql'), open(J(W, 'sql', 'undo_gil2a.sql'), 'rb').read())
put(J(U, u'删除新增文件清单.txt'), u'服务端: lua_scripts/RebornGilneas.lua\n客户端缓存(可不删):\n' + '\n'.join(cache_new) + u'\nPatch-ZC 里新增的贴图(可不删):\n' + '\n'.join(zc_new) + '\n')
write(J(PKG, u'预览', u'人形NPC合成贴图.png'), open(J(W, 'composed.png'), 'rb').read())
os.makedirs(J(PKG, 'scripts'))
for f in ('extract.py', 'show.py', 'looks.py', 'client_looks.py', 'bakes.py', 'build_look.py', 'assets.py', 'schema.py', 'build_sql.py', 'test_lua.py', 'pack.py'):
    shutil.copyfile(J(W, f), J(PKG, 'scripts', f))
# coordinates for the test table
pos = {}
for r in D_['spawns']:
    pos.setdefault((r['id'], r['PhaseId']), (float(r['position_x']), float(r['position_y']), float(r['position_z'])))
go = {}
for r in D_['objects']:
    go.setdefault(r['id'], (float(r['position_x']), float(r['position_y']), float(r['position_z'])))
xyz = lambda p: '`.go xyz %.0f %.0f %.0f 12654`' % (p[0], p[1], p[2] + 1)
table = u'\n'.join(u'|%s|%s|%s|' % (n, hashlib.sha256(a).hexdigest()[:16], hashlib.sha256(b).hexdigest()[:16]) for n, a, b in hashes)
checks = u'、'.join(str(n) for _, _, n in S['checks'])
codex_done = all(LK['codex_installed'].values())
codex_note = (u'打包时你客户端的 Patch-YB 已经是 Codex 联盟初代狼人包(ALPHAWORGEN1A V2)装后的版本，直接按下面装即可。'
              if codex_done else
              u'**顺序要紧**：打包时 Codex 的联盟初代狼人包(ALPHAWORGEN1A V2)在客户端还没装完。本包的外观表已经包含它新增的行。如果你要装它：**先装它，再装本包**；装完本包后不要再单独覆盖它的 CreatureDisplayInfo / CreatureModelData，否则本包 NPC 外观会丢(可能进区报错)。不打算装它也可以直接装本包。')
put(J(PKG, u'README_覆盖与测试说明.md'), u'''# GIL2A V1：吉尔尼斯第一批 —— 商人广场开场任务、NPC 和怪物

状态：候选。SQL 在离线数据库装两次、撤销干净，场景脚本模拟通过；实机未测。前提：GIL1A 已装。

## 内容
| 项 | 内容 |
|---|---|
| 任务 6 个 | 戒严！→ 事有蹊跷 → 天下大乱(杀暴怒的狼人 6) → 抢救补给品(补给箱 4) / 疏散商人广场(敲门 3) → 皇家命令 |
| NPC 和怪物 | %(cr)d 种、%(sp)d 个刷新点(利亚姆王子、沃登中尉、格温、卫兵、市民、猎犬、暴怒狼人、乌鸦等) |
| 物体 | 补给箱 19、房门 14、邮箱 |
| 场景变化 | 接下《事有蹊跷》前是开场；接下后利亚姆换位、狼人出现(原版规则) |
| 奖励 | 狼皮斗篷、救援人员的背包(原版名称) |

## 外观与原版的差异
- 市民、卫兵、王子等人类：衣服用原版贴图，**脸和发型用客户端已有的吉尔尼斯人类外观**(原版高清脸和本客户端贴图排布不同)。格温用原版另一位市民的脸。
- 暴怒狼人：原版身体贴图 + 客户端狼人头部。
- 猎犬：客户端同款模型 + 原版 4 种毛色。乌鸦和房门：原版模型。老鼠、猫、小鸡：客户端自带。
- 任务物品和奖励用本服自定义编号 92xxxxx，图标借用现有物品。

## 与原版的其他差异
- 狼人不攻击 NPC，卫兵只是摆设(原版是脚本演出的混战，照搬会变成卫兵把任务怪打光)。狼人为照顾 1 级角色调弱。
- 原版的剧情对话、市民喊叫、乌鸦惊飞、暗处人影等演出没有做。
- 任务对话中英双语；交任务文字的中文是我翻译的。
- 任务不限种族(本服自定义狼人种族编号超出 3.3.5 种族掩码范围)。

## 覆盖前核对(开头不一致就先别装，告诉我)
|文件|装前应为|装后|
|---|---|---|
%(table)s

%(codex)s

## 安装
1. 对 acore_world 跑 `07/01_check_gil2a.sql`(只读)。**最后一行三个数都应为 0**；不为 0 就停下，把结果发我。
2. 关闭客户端、worldserver、MPQ 编辑器。
3. `01`→`Data/Patch-YB.mpq`，`02`→`Data/Patch-X.mpq`，`03`→`Data/Patch-XA.mpq`(都是把 `DBFilesClient` 拖到根目录)。
4. `04` 里的 `Textures` 和 `Creature` 导入 `Data/Patch-ZC.mpq`。保存并关闭编辑器。
5. `05` 覆盖到客户端根目录(1 个 csv + %(nc)d 个瘦身缓存文件)。
6. `06` 覆盖到服务端根目录(dbc + lua_scripts/RebornGilneas.lua)。
7. 执行 `07/02_world_gil2a_v1.sql`，最后一行读回应依次为 %(checks)s。
8. 删客户端 `Cache` 里的 `WDB`，启动。

## 测试(用角色，`.gm off`)
| 步骤 | 位置 | 应看到 |
|---|---|---|
| `.tele RetailGilneas` | 商人广场 | 市民、卫兵、利亚姆王子；没有狼人 |
| 找利亚姆接《戒严！》 | %(liam1)s | 王子外观正常(衣服像原版)，能接任务 |
| 沃登中尉交，接《事有蹊跷》 | %(walden)s | 接下后广场变场景：狼人出现，卫兵换位 |
| 回利亚姆交，接《天下大乱》 | %(liam2)s | 杀 6 只狼人计数；掉铜币和杂物；1 级打得过 |
| 格温接《抢救补给品》 | %(gwen)s | 补给箱发亮、能拾取 4 个 |
| 接《疏散商人广场》敲门 | %(door)s | 敲门计数 3 次，跑出市民喊话 |
| 《皇家命令》交给军事区格温 | `.go xyz -1633 1304 23 12654` | 能交，任务链结束 |
| 按 M / 任务追踪 | | 目标区域和交任务点有标记 |

重点告诉我：哪个 NPC 外观不对(白色、没脸、绿块)、哪一步任务卡住、狼人是否太强或太挤、机器人队友能否看到狼人。

## 撤销
关客户端和服务端；执行 `08/undo_gil2a.sql`；把 `08` 里的原件按原位置放回；删除 `删除新增文件清单.txt` 里的服务端脚本。
''' % dict(cr=S['creatures'], sp=S['spawns'], table=table, codex=codex_note, nc=len(A), checks=checks,
           liam1=xyz(pos[('34850', '40364')]), walden=xyz(pos[('34863', '0')]), liam2=xyz(pos[('34913', '40365')]), gwen=xyz(pos[('34936', '0')]), door=xyz(go['195327'])))
put(J(PKG, 'CHECKLIST.md'), u'''# GIL2A 任务链批次清单(2026-11-28)
| 项 | 状态 | 说明 |
|---|---|---|
| 台账 | 做了 | claudework_20261128_吉尔尼斯任务台账_Claude 第 1 批 |
| 任务、前置、发放交付、目标、物品掉落 | 候选 | 离线 SQL 核对，实机未测 |
| NPC/怪物原版外观 | 候选(部分替换) | 衣服原版、脸用客户端外观 |
| 场景变化(phaseMask) | 候选 | 脚本模拟通过 |
| 血量伤害、经验、金币、掉落 | 候选 | 狼人 2 级调弱；经验按原版难度档 |
| 地图标记 | 候选 | quest_poi 按刷新点生成 |
| 剧情对话与演出 | 未做 | |
| 职业任务 | 未做 | 第 2 批；与 Codex 对齐 |
| 提交 / Release | 未做 | 用户实测后 |
''')
put(J(PKG, 'memory.md'), u'# GIL2A V1\n- 2026-11-28 吉尔尼斯第一批：任务 14078/14091/14093/14094/14098/14099，生物 %d 种 %d 刷新，显示 712001-712019，物品 9246896/9255004/9252040，物体显示 712001，lua RebornGilneas.lua。实机未测。\n' % (S['creatures'], S['spawns']))
put(J(PKG, 'tutor.md'), u'''# 移植零售开场任务(带场景变化)
1. 场景变化看 phase_area 的条件，换成少量 phaseMask 位，脚本按任务状态切换；机器人队友跟随队长。
2. 零售人形 NPC：标清版烘焙贴图的身体区域与经典排布一致，脸用目标客户端现有外观(scripts/build_look.py)。
3. 表列名从当前核心 base + updates 推导(scripts/schema.py)，SQL 在 sqlite 装两次并撤销核对。
4. 新编号先跑只读检查 SQL。
''')
lines = []
for base_, _, fs in os.walk(PKG):
    for f in fs:
        full = J(base_, f)
        lines.append('%s  %s' % (sha(full), os.path.relpath(full, PKG).replace('\\', '/')))
put(J(PKG, 'SHA256SUMS.txt'), '\n'.join(sorted(lines, key=lambda s: s[66:])) + '\n')


def append(path, text):
    b = open(path, 'rb').read()
    nl = b'\r\n' if b'\r\n' in b else b'\n'
    extra = (b'' if b.endswith(b'\n') else nl) + text.encode('utf-8').replace(b'\n', nl)
    assert b'GIL2A' not in b, path
    open(path, 'ab').write(extra)
    assert open(path, 'rb').read() == b + extra


append(J(WS, u'台账_YB_XA共享文件哈希.md'), u'\n## 2026-11-28 GIL2A V1(Claude，待用户安装；YB 以 ALPHAWORGEN1A V2 装后版本为底)\n|文件|输入|输出|\n|---|---|---|\n%s\n' % u'\n'.join(u'|%s|%s|%s|' % (n, hashlib.sha256(a).hexdigest(), hashlib.sha256(b).hexdigest()) for n, a, b in hashes))
append(J(WS, u'协作说明_并行开发.md'), u'| 2026-11-28 | Claude | GIL2A V1：吉尔尼斯第一批任务/NPC/原版外观 | 候选(实机未测) | 客户端 YB CreatureDisplayInfo/CreatureModelData(以 Codex ALPHAWORGEN1A V2 为底 +19/+1)、X CreatureDisplayInfoExtra +14、XA Item +3 与 GameObjectDisplayInfo +1、ZC 新贴图、aliases_maps +3；服务端 root+zhCN 同名 DBC、lua RebornGilneas.lua；world 新任务/生物/物品 | 见台账 GIL2A | 000Ascendupdate20261128/%s | **Codex：之后再改这些表请以本包装后版本为底**；狼人职业任务属第 2 批，开工前与你对齐 |\n' % NAME)
print(PKG)
print(table)
print('codex installed at build', LK['codex_installed'], '| new cache files', len(cache_new), '| zc textures', len(zc_new))
