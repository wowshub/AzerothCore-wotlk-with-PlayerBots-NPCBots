# -*- coding: utf-8 -*-
"""Package GIL2B V1 into today's update folder, register the shared files, record the GIL2A V4 acceptance."""
import io, os, sys, glob, shutil, struct, hashlib, pickle

exec(open(r'D:\_zsdc\dung\mapart\scan_art.py', encoding='utf-8').read().split("wma = carriers(")[0])
J = os.path.join
W = r'D:\_zsdc\gil\b2'
OUT = J(W, 'out')
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
DAY = J(WS, '000Ascendupdate', '000Ascendupdate20261128')
SRVROOT = J(WS, r'beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend')
CLIENT = u'C:\\000ref\\WarcraftXL试装_client'
BUILD = 'c9fa1a64b0170829cc5c5c98c71025c3'
NAME = u'claudefix_20261128_阶段GIL2B_V1_吉尔尼斯第二批_军事区与各职业入门任务_Claude'
PKG = J(DAY, NAME)
assert not os.path.exists(PKG)
S = pickle.load(open(J(W, 'sql.pkl'), 'rb'))
rd = lambda q_: open(q_, 'rb').read()
sha = lambda b_: hashlib.sha256(b_).hexdigest()


def put(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if isinstance(data, bytes):
        open(path, 'wb').write(data)
    else:
        open(path, 'w', encoding='utf-8', newline='\n').write(data)


hashes = []
U_ = J(PKG, u'07_撤销')
for folder, arch_, files in ((u'01_导入Patch-YB.mpq', 'Patch-YB', ('CreatureDisplayInfo.dbc', 'CreatureModelData.dbc')), (u'02_导入Patch-X.mpq', 'Patch-X', ('CreatureDisplayInfoExtra.dbc',))):
    for n in files:
        new, old = rd(J(OUT, 'client_' + arch_, 'DBFilesClient', n)), rd(J(OUT, 'undo_client_' + arch_, 'DBFilesClient', n))
        assert dict(carriers('DBFilesClient' + B + n))[arch_ + '.mpq'] == old, 'client %s %s changed since the build' % (arch_, n)
        put(J(PKG, folder, 'DBFilesClient', n), new)
        put(J(U_, folder, 'DBFilesClient', n), old)
        hashes.append((u'客户端 %s %s' % (arch_[6:], n), old, new))
zc = u'03_导入Patch-ZC.mpq_只有新贴图'
tex = sorted(os.listdir(J(OUT, 'zc', 'Textures', 'BakedNpcTextures')))
for n in tex:
    assert not carriers('Textures' + B + 'BakedNpcTextures' + B + n), 'texture name already used: ' + n
    put(J(PKG, zc, 'Textures', 'BakedNpcTextures', n), rd(J(OUT, 'zc', 'Textures', 'BakedNpcTextures', n)))
root = u'04_覆盖到客户端根目录'
al, al_old = rd(J(OUT, 'clientroot', 'Data', 'Retail', 'aliases_maps.csv')), rd(J(OUT, 'undo_clientroot', 'Data', 'Retail', 'aliases_maps.csv'))
assert rd(J(CLIENT, 'Data', 'Retail', 'aliases_maps.csv')) == al_old
put(J(PKG, root, 'Data', 'Retail', 'aliases_maps.csv'), al)
put(J(U_, root, 'Data', 'Retail', 'aliases_maps.csv'), al_old)
hashes.append((u'客户端 aliases_maps.csv', al_old, al))
newcache = []
for f in pickle.load(open(J(W, 'assets.pkl'), 'rb')):
    rel = J('Data', 'Retail', 'CdnCache', 'wow-' + BUILD, '2', 'strict', 'id-%d.bin' % f)
    put(J(PKG, root, rel), rd(J(W, 'stage', rel)))
    if not os.path.exists(J(CLIENT, rel)):
        newcache.append(rel.replace(os.sep, '/'))
srv = u'05_覆盖到服务端根目录'
for sub in ('', 'zhCN'):
    for n in ('CreatureDisplayInfo.dbc', 'CreatureModelData.dbc', 'CreatureDisplayInfoExtra.dbc'):
        rel = J('Data', 'dbc', sub, n)
        new, old = rd(J(OUT, 'server', 'Data', 'dbc', sub, n)), rd(J(OUT, 'undo_server', 'Data', 'dbc', sub, n))
        assert rd(J(SRVROOT, rel)) == old, 'server %s changed since the build' % rel
        put(J(PKG, srv, rel), new)
        put(J(U_, srv, rel), old)
        hashes.append((u'服务端 ' + rel.replace(os.sep, '/'), old, new))
lua = rd(J(W, 'RebornGilneasClass.lua'))
assert not os.path.exists(J(SRVROOT, 'lua_scripts', 'RebornGilneasClass.lua'))
put(J(PKG, srv, 'lua_scripts', 'RebornGilneasClass.lua'), lua)
put(J(U_, u'删除新增文件清单.txt'), u'服务端\n  lua_scripts/RebornGilneasClass.lua\n客户端根目录\n' + ''.join(u'  %s\n' % c for c in newcache) +
    u'Patch-ZC.mpq (可不删，不引用就不生效)\n' + ''.join(u'  Textures/BakedNpcTextures/%s\n' % n for n in tex))
for n in ('01_check_gil2b.sql', '02_world_gil2b_v1.sql'):
    put(J(PKG, u'06_服务端_SQL', n), rd(J(W, 'sql', n)))
put(J(U_, 'undo_gil2b.sql'), rd(J(W, 'sql', 'undo_gil2b.sql')))
os.makedirs(J(PKG, u'预览'))
shutil.copyfile(J(W, 'composed.png'), J(PKG, u'预览', u'导师与卫兵贴图合成.png'))
for n in ('extract.py', 'show.py', 'cre.py', 'have.py', 'state.py', 'pre.py', 'look.py', 'assets.py', 'faces.py', 'build_sql.py', 'test_lua.py', 'pack.py'):
    put(J(PKG, 'scripts', n), rd(J(W, n)))
readback = u'、'.join(str(c[2]) for c in S['checks'])
table = u'\n'.join(u'|%s|%s|%s|' % (n, sha(a)[:16], sha(b_)[:16]) for n, a, b_ in hashes)
readme = u'''# GIL2B V1：吉尔尼斯第二批 —— 军事区与各职业入门任务

状态：候选。SQL 在离线数据库(先装第一批)装两次、撤销干净；教技能脚本模拟通过；**实机未测**。前提：GIL2A V4 已装。

## 内容
| 项 | 内容 |
|---|---|
| 任务 22 个 | 7 个职业各 3 个(找导师 → 练一个技能 → 去见国王)，加 1 个通用任务 |
| NPC 和怪物 | 23 种新生物、%(spawns)d 个刷新点：格雷迈恩国王和皇家卫兵、7 位导师、城市卫兵、幸存者和伤员、火炮、战马、血牙狼人 |
| 场景 | 军事区在第一批两种场景里都可见 |

## 职业任务
| 职业 | 导师 | 练习的技能 |
|---|---|---|
| 战士 | 克利希中士 | 冲锋 1 次 |
| 盗贼 | 侠盗萝伦 | 刺骨 1 次(先用邪恶攻击攒连击点) |
| 术士 | 维图斯·暗行者 | 腐蚀术 1 次 |
| 猎人 | 猎手布雷克 | 毒蛇钉刺 2 次 |
| 法师 | 米莉安·唤法者 | 冰霜新星 1 次 |
| 牧师 | 艾尔米拉修女 | 暗言术：痛 2 次 |
| 德鲁伊 | 丰收女巫塞莱斯廷 | 月火术 1 次 |
| 圣骑士、死亡骑士、萨满、武僧、巫医、猎魔人 | 格温直接发《人多安全》 | 无 |

流程：交完第一批最后的《皇家命令》→ 在格温处接本职业任务 → 找导师交 → 导师处可接练习任务和《人多安全》→ 交给国王。练习任务不是见国王的前提(原版如此)。

## 与原版的差异
- 接到练习任务时由脚本教会技能，之后一直保留；冰霜新星比正常学习等级(10 级)早。
- 猎人原版教稳固射击，它在本客户端是 50 级技能，改教毒蛇钉刺(任务名同时改了)。
- 圣骑士等职业原版没有对应任务，通用任务是我补的。
- 狼人比同级怪弱一些；不攻击 NPC。
- 导师和卫兵：衣服用原版贴图；男性脸部用客户端已有的吉尔尼斯人外观(几位长得相近)；女性用原版脸，发型用客户端的。
- 国王用原版专属模型，原版数据里他骑着马。
- 一部分狼人原版带的装饰光环本服没有，未搬。
- 剧情对话和演出未做。任务中文里缺的部分是我翻译的。
- 链到国王为止；下一批是《旧城区》起的军事区与监狱。

## 覆盖前核对(开头不一致就先别装，告诉我)
|文件|装前应为|装后|
|---|---|---|
%(table)s

打包时 Patch-YB 里已含 Codex 的联盟初代狼人行。之后如果重装 Codex 的 ALPHAWORGEN1A/1B 完整包，会盖掉吉尔尼斯两批的外观行，届时告诉我重做合并。

## 安装
1. 对 acore_world 跑 `06_服务端_SQL/01_check_gil2b.sql`(只读)。**最后一行应为 0、0、1**；不符就停下，把结果发我。
2. 关闭客户端、worldserver、MPQ 编辑器。
3. `01` → `Data/Patch-YB.mpq`，`02` → `Data/Patch-X.mpq`(把 `DBFilesClient` 拖到根目录)。
4. `03` 里的 `Textures` 导入 `Data/Patch-ZC.mpq`。保存并关闭编辑器。
5. `04` 覆盖到客户端根目录(1 个 csv + %(cache)d 个瘦身缓存文件)。
6. `05` 覆盖到服务端根目录(6 个 dbc + 1 个 lua)。
7. 执行 `06_服务端_SQL/02_world_gil2b_v1.sql`，最后一行读回应依次为 %(readback)s。
8. 删客户端 `Cache` 里的 `WDB`，启动。

注意：以后如果重跑第一批(GIL2A)的 SQL，它会清掉本批的模型资料行，需要接着再跑一次本批 SQL。

## 测试(用角色，`.gm off`)
用别的角色测时可先 `.quest add 14099`、`.quest complete 14099`、`.quest reward 14099`。

| 步骤 | 位置 | 应看到 |
|---|---|---|
| 在格温处接任务 | `.go xyz -1633 1304 23 12654` | 只出现本职业的那一个 |
| 找导师交任务 | `.go xyz -1692 1306 23 12654` 一带 | 导师外观正常，能交，接到练习任务和《人多安全》 |
| 接练习任务 | | 技能书里出现该技能(约 1 秒内) |
| 对血牙狼人用该技能 | `.go xyz -1730 1390 24 12654` | 任务计数 +1；这一下打死也应计数 |
| 回导师交练习任务 | | 能交 |
| 去见国王 | `.go xyz -1767 1348 23 12654` | 国王外观正常、骑马姿势正常，能交《人多安全》 |
| 圣骑士/萨满/DK/自定义职业 | 格温处 | 有通用的《人多安全》，直接交给国王 |
| 按 M | | 练习任务有狼人区域标记和交任务点 |

重点告诉我：国王和导师外观是否正常、哪个职业技能不计数、有没有 NPC 叠在一起或陷进地里。

## 撤销
关客户端和服务端；执行 `07_撤销/undo_gil2b.sql`(只删本批)；把 `07_撤销` 里的原件按原位置放回；按 `删除新增文件清单.txt` 删除新增文件。
''' % dict(spawns=S['spawns'], table=table, cache=len(pickle.load(open(J(W, 'assets.pkl'), 'rb'))), readback=readback)
put(J(PKG, u'README_覆盖与测试说明.md'), readme)
put(J(PKG, 'CHECKLIST.md'), u'''# GIL2B 检查清单(2026-11-28)
读过：协作说明尾部、交接_Codex_AlphaWorgen联盟124候选、台账共享哈希、port-retail-quest-chain-to-wotlk、port-retail-zone-end-to-end(沿用第一批)。
| 项 | 状态 | 说明 |
|---|---|---|
| 任务、前后置、职业限制、发放交付 | 候选 | 离线逐职业走通到国王 |
| 目标计数 | 候选 | smart_scripts 被技能击中记数；实机未测 |
| 教技能 | 候选 | Lua 模拟通过 |
| NPC/怪物原版外观 | 候选(部分替换) | 男性脸用客户端外观；国王原版模型 |
| 缩放 | 做了 | 火炮 0.7，其余缩放在显示行内 |
| 装备、坐骑、姿势 | 候选 | 本服没有的物品 52052、光环 83470 未搬 |
| 血量伤害、经验、金币、掉落 | 候选 | 狼人 2-4 级调弱 |
| 地图标记 | 候选 | quest_poi |
| 场景物体 | 未做 | 军事区物体只有一个地窖门，未搬 |
| 剧情对话与演出 | 未做 | |
| 联盟 124 / 新种族接任务 | 不限种族 | 职业限制按职业，不用种族掩码 |
| 提交 / Release | 未做 | |
''')
put(J(PKG, 'memory.md'), u'''# GIL2B V1
- 2026-11-28 吉尔尼斯第二批：任务 14265-14291(21 个)+通用 9214286(职业掩码 28770)，生物 23 种+计数 44175，刷新 %d，显示 712020-712034(712034 国王，CMD 712002)。
- 练习计数：smart_scripts 事件 8(被技能击中)→动作 33(KilledMonsterCredit 44175)。教技能：lua RebornGilneasClass.lua。
- 第三批要做：给 7 个《人多安全》和 9214286 设 NextQuestID=14157(14157 尚不存在，本批不能先写)。
- 实机未测。
''' % S['spawns'])
put(J(PKG, 'tutor.md'), u'''# 移植职业入门任务
1. 零售“学习技能”目标在 3.3.5 没有对应类型：接任务时脚本教技能，计数用 SmartAI“被某技能击中→给击杀计数”。
2. 目标技能在 3.3.5 的学习等级很高时换成同职业低级技能，并改任务名和文字。
3. 零售没覆盖的职业要补一条通用任务，否则链在这里断掉；离线测试逐职业走一遍到终点。
4. 男性人形沿用客户端脸部(排布不同)，女性脸部排布一致可用原版(scripts/faces.py)。
''')
lines = []
for base, _, fs in os.walk(PKG):
    for f in fs:
        full = J(base, f)
        rel = os.path.relpath(full, PKG).replace('\\', '/')
        lines.append('%s  %s' % (sha(rd(full)), rel))
put(J(PKG, 'SHA256SUMS.txt'), '\n'.join(sorted(lines, key=lambda x: x[66:])) + '\n')


def append(path, text):
    old = rd(path)
    nl = b'\r\n' if b'\r\n' in old else b'\n'
    extra = (b'' if old.endswith(b'\n') else nl) + text.encode('utf-8').replace(b'\n', nl)
    open(path, 'ab').write(extra)
    assert rd(path) == old + extra


append(J(WS, u'台账_YB_XA共享文件哈希.md'), u'\n## 2026-11-28 GIL2B V1(Claude，待用户安装；输入=GIL2A V4 装后现场)\n|文件|输入|输出|\n|---|---|---|\n%s\n' % u'\n'.join(u'|%s|%s|%s|' % (n, sha(a), sha(b_)) for n, a, b_ in hashes))
append(J(WS, u'协作说明_并行开发.md'),
       u'| 2026-11-28 | Claude | GIL2A V4 | 用户实机通过(原话“测试成功”)，尚未提交发布 | 无新改动 | 用户反馈 | 000Ascendupdate20261128/claudefix_20261128_阶段GIL2A_V4_… | 基本验收，未逐项外推 |\n'
       u'| 2026-11-28 | Claude | GIL2B V1：吉尔尼斯第二批军事区与各职业入门 22 任务 | 候选(实机未测) | 客户端 YB CreatureDisplayInfo/CreatureModelData、X CreatureDisplayInfoExtra、ZC 新贴图、aliases_maps +2、缓存；服务端 root+zhCN 同名 DBC、lua RebornGilneasClass.lua；world 任务/生物/smart_scripts(35118/35456/35457/35916) | GIL2A V4 装后现场 | 000Ascendupdate20261128/%s | 职业任务按职业限制不限种族(含联盟 124)；重装 ALPHAWORGEN 完整包会盖掉吉尔尼斯外观行 |\n' % NAME)
append(J(WS, 'beascendskills', 'port-retail-quest-chain-to-wotlk', 'SKILL.md'), u'''
## 用户实测通过(GIL2A V4，2026-11-28，原话“测试成功”)
吉尔尼斯两道原版城门(普通物体+原版缩放)、恢复被改写的原版老鼠和猫、零售缩放修正。基本验收，未逐项反馈。

## 候选：零售“学习技能”类职业任务(GIL2B V1，2026-11-28，实机未测)
- 教技能：Lua 每秒检查“任务进行中且未学会”就 LearnSpell。
- 计数：目标怪 AIName=SmartAI，smart_scripts event 8(SpellHit，含 1、2 级)→action 33(KilledMonsterCredit 自建计数生物)，target 7。纯 SQL，不依赖脚本。
- 零售没覆盖的职业补通用任务(AllowableClasses=其余职业掩码)。
- NextQuestID 指向尚未导入的任务会报错，留到下一批再写。
''')
print(PKG)
print(table)
print('files', len(lines), 'textures', len(tex), 'new cache', len(newcache))
