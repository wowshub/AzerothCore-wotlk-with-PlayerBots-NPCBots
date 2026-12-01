# -*- coding: utf-8 -*-
"""TWCG2A V1 package from D:/_zsdc/tw/out4. Reads live files only to confirm they are still the build inputs."""
import io, os, sys, struct, hashlib

J = os.path.join
WS = u'D:\\000rebornWOW\\000RebornWOWHighForkPRO'
DAY = J(WS, u'000Ascendupdate', u'000Ascendupdate20261130')
PKG = J(DAY, u'claudefix_20261130_阶段TWCG2A_V1_新月林地怪物首领掉落任务_大门漩涡_M地图首领掉落_Claude')
assert not os.path.exists(PKG), 'package exists, never rewrite a delivered one'
OUT = r'D:\_zsdc\tw\out4'
SRV = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend\Data\dbc'
ADD = u'C:\\000ref\\WarcraftXL试装_client\\Interface\\AddOns\\YssBossLoot\\Data\\RebornDungeons.lua'


def rb(p):
    return open(p, 'rb').read()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def put(rel, data):
    q = J(PKG, rel)
    os.makedirs(os.path.dirname(q), exist_ok=True)
    assert not os.path.exists(q), q
    open(q, 'wb').write(data)


# live files still equal the inputs
assert rb(J(SRV, 'Item.dbc')) == rb(J(OUT, 'old_server_Item.dbc'))
assert rb(J(SRV, 'zhCN', 'Item.dbc')) == rb(J(OUT, 'old_server_zhCN_Item.dbc'))
assert rb(ADD) == rb(J(OUT, 'old_RebornDungeons.lua'))
FILES = [  # (label, built file, old file, delivered path, undo path)
    (u'客户端 XA Item.dbc', 'client_xa_Item.dbc', u'01_导入Patch-XA.mpq_1个表/DBFilesClient/Item.dbc', u'06_撤销/导入Patch-XA.mpq/DBFilesClient/Item.dbc'),
    (u'客户端 X AreaTrigger.dbc', 'client_x_AreaTrigger.dbc', u'02_导入Patch-X.mpq_1个表/DBFilesClient/AreaTrigger.dbc', u'06_撤销/导入Patch-X.mpq/DBFilesClient/AreaTrigger.dbc'),
    (u'客户端 YssBossLoot RebornDungeons.lua', 'RebornDungeons.lua', u'03_覆盖到客户端根目录/Interface/AddOns/YssBossLoot/Data/RebornDungeons.lua', u'06_撤销/覆盖到客户端根目录/Interface/AddOns/YssBossLoot/Data/RebornDungeons.lua'),
    (u'服务端 Data/dbc/Item.dbc', 'server_Item.dbc', u'04_覆盖到服务端根目录/Data/dbc/Item.dbc', u'06_撤销/覆盖到服务端根目录/Data/dbc/Item.dbc'),
    (u'服务端 Data/dbc/zhCN/Item.dbc', 'server_zhCN_Item.dbc', u'04_覆盖到服务端根目录/Data/dbc/zhCN/Item.dbc', u'06_撤销/覆盖到服务端根目录/Data/dbc/zhCN/Item.dbc')]
hashes = []
for label, f, dst, undo in FILES:
    a, b = rb(J(OUT, 'old_' + f)), rb(J(OUT, f))
    put(dst, b)
    put(undo, a)
    hashes.append((label, a, b))
put(u'05_服务端_SQL/01_world_twcg2a_v1.sql', rb(J(OUT, '01_world_twcg2a_v1.sql')))
put(u'06_撤销/02_undo_world_twcg2a_v1.sql', rb(J(OUT, '02_undo_world_twcg2a_v1.sql')))
for f in ('build2.py', 'zh.py', 'tsql.py', 'sqltest.py', 'pack2.py'):
    put(u'scripts/' + f, rb(J(r'D:\_zsdc\tw', f)))
put(u'scripts/build.log', rb(J(OUT, 'build.log')))

readme = u"""# TWCG2A V1：新月林地内容(怪物、首领、掉落、任务)+ 洞口大漩涡 + M 地图首领掉落

状态：**候选**。数据库脚本在独立的临时数据库里跑过(两次、撤销、撤销后再装，读回值全对)，**实机未测**。
前提：已装 TWCG1A 的 V1、V3、V4。

## 这一包里有什么
| 内容 | 数量/说明 |
|---|---|
| 副本刷新 | 459 个，原版位置、巡逻路线和游走 |
| 怪物 | 33 种 + 原版小鹿，名字中英对照 |
| 首领技能 | 乌龟服技能表 53 条：伤害、治疗、控制、召唤、增益；首领开打/半血/死亡喊话 |
| 掉落与金币 | 普通怪、首领、剥皮、偷窃；原版金币 |
| 新物品 | 53 件(首领装备、任务物品、任务奖励) |
| 任务 | 7 个(见下表) |
| 进本等级 | 32 级起(GM 不受限) |
| 入口 | 漩涡放大到盖住洞口；触发区改为长方形(宽 20 码)，绕不过去 |
| M 地图 | 新月林地地图上 9 个首领图标，点开看掉落(首领查询插件，分类“乌龟服副本”) |

## 安装
1. 停 worldserver；关客户端和所有 MPQ 编辑器。
2. `01` 里的 `DBFilesClient` 导入 `Data/Patch-XA.mpq`。
3. `02` 里的 `DBFilesClient` 导入 `Data/Patch-X.mpq`。
4. `03` 里的 `Interface` 覆盖到客户端根目录(1 个插件文件)。
5. `04` 里的 `Data` 覆盖到服务端根目录(2 个表)。
6. world 库执行 `05_服务端_SQL/01_world_twcg2a_v1.sql`。
   两行 guid 检查应为 OK；最后一行应为 **459、35、53、7、64、1**。
7. 启动服务端和客户端。

## 测试
| 步骤 | 应看到 |
|---|---|
| `.tele CrescentGroveGate`，向南走进洞 | 大漩涡盖住洞口，贴边走也会进本 |
| 副本里打开 M 地图 | 首领图标；点图标列出装备。看不到时在地图右上角打开首领显示开关 |
| 沿路打怪 | 怪会放技能、掉金钱和物品；首领有喊话 |
| 打各首领 | 掉装备(守护者、女祭司、欺诈者、大师等必掉 1 件左右) |
| 接任务(下表) | 计数、拾取、交付、奖励正常 |
| 宠物/机器人进本 | 能跟随、能打 |

### 任务
| 任务 | 接/交 | 坐标 | 阵营 | 目标 |
|---|---|---|---|---|
| 作乱的林地熊怪 9240089 | 流亡者格罗尔 | `.go xyz 2397 -1535 127 1` | 双方 | 8 个熊怪徽记 |
| 不智的长老 9240090 | 流亡者格罗尔 | 同上 | 双方 | 两位长老的爪子 |
| 卡拉纳的锤子 9240326 | 卡拉纳·明辉 | `.go xyz 2689 -371 111 1` | 联盟 | 副本内保险箱 |
| 新月林地 9240091 | 德纳萨里恩(泰达希尔) | `.go xyz 10186 2570 1327 1` | 联盟 | 拉克西斯大师 |
| 林地的谜团 9240145 → 费兰的报告 9240146 → 根除邪恶 9240147 | 洛鲁克(灰谷) | `.go xyz 2394 -2525 113 1` | 部落 | 对话两步后打大师 |

任务要求 28–33 级起。快速测试可用 `.quest add 9240089`。物品可用 `.additem 9283221` 查看。

## 和乌龟服原版的差别
- 强度换算：同一批原版怪(血色修道院、剃刀沼泽、诺莫瑞根)在我们服务端的伤害约为乌龟库的 0.40 倍、血量约 0.92 倍，本副本按此换算，强度与同级原版副本一致。想更难或更容易，告诉我调整倍数。
- 少数技能数值在 3.3.5 里不同，用脚本按乌龟数值施放；本客户端没有的 2 个技能用同名技能代替。
- 乌龟服自定义物品中，珠宝加工图纸、时装币等 48 种与本副本无关的没有移植；与原版同名的普通掉落照常。
- 两位长老掉装备的几率是原版数据(合计约 1%%)，主要掉任务爪子。
- 一件物品原数据外观是匕首的长袍已换成长袍外观；一件物品缺失的急速效果改为急速等级。
- 首领语音(乌龟服自制声音)、地下城查找器、成就没有做。
- 小地图上洞口一带仍是原画面。

## 撤销
`06_撤销`：表导回原补丁，插件和服务端表覆盖回去，执行撤销 SQL(回到 V3 的小漩涡和圆形触发区)。

## 来源
tortoise-wow 公开服务端数据(AGPL-3.0，提交 48cb227)。中文名和任务中文为自译。乌龟服内容只放本地使用。

## 哈希(SHA256 前 16 位)
|文件|输入|输出|
|---|---|---|
%s
""" % u'\n'.join(u'|%s|%s|%s|' % (n, sha(a)[:16], sha(b)[:16]) for n, a, b in hashes)
put(u'README_覆盖与测试说明.md', readme.encode('utf-8'))

check = u"""# TWCG2A V1 检查表(port-retail-dungeon-to-wotlk 第二阶段 + audit-and-port-upstream-features)

副本：新月林地　来源地图号：802　新地图号：802　等级：乌龟服原版 32–38 级 5 人　日期：2026-11-30　作者：Claude(自审)

来源：tortoise-wow main，固定提交 48cb227f2cb698920dc2f60eeadd6546243eb75e；表 creature、creature_template、creature_spells、creature_ai_events/scripts、broadcast_text、loot 各表、item_template、quest_template；脚本 instance_crescent_grove.cpp。

| 项 | 状态 | 说明 |
|---|---|---|
| 刷新点与模板，友方区分 | 候选 | 459；格罗尔/卡拉纳在野外；友方三名按原阵营 |
| 原版模型 | 候选 | 28 个外观号服务端均有 creature_model_info |
| 血量伤害 | 候选 | 按同批原版怪校准(0.40/0.92) |
| 技能逐条 | 候选 | SmartAI；见 scripts/build.log 和 SQL；减益为原版技能自带图标 |
| 脱战重置 | 未测 | 核心默认 |
| 首领完成记录/成就/查找器 | 不做 | 本阶段范围外 |
| 任务台账 | 候选 | 7 个；前置链 9240145→146→147 |
| 金币、经验、掉落、可穿 | 候选 | 经验用 QuestXP 就近档位；怪经验核心默认 |
| 进本等级 | 候选 | dungeon_access_template 32 |
| 门口触发区盖满门洞 | 候选 | 可走宽约 12 码，触发区 5×20×14 |
| M 地图首领掉落 | 候选 | YssBossLoot；Lua 5.1 载入检查通过 |
| SQL 临时库两次+撤销+重装 | 通过(离线) | 按源码当前表结构 |
| 实机 | 未测 | |

联动与未实现：坐骑、坠落等无关项不适用；乌龟实例脚本的 SetInCombatWithZone 未移植(会拉全副本)；首领自定义语音未移植。
"""
put(u'CHECKLIST.md', check.encode('utf-8'))
put(u'memory.md', u"""# TWCG2A V1
2026-11-30，Claude，候选(实机未测)。用户要求：洞口漩涡放大到包住门口(V4 后进出已通过)、移植怪物首领、M 地图显示首领掉落。
脚本 D:\\_zsdc\\tw\\build2.py → out4 → pack2.py。ID：生物 9280xxx(外部 NPC 9280901/2)、物品 9200000+原号、任务 9240000+原号-40000、免疫 9290001+、保险箱 9290001。
强度系数 HP 0.92、伤害 0.40(同批原版怪对比)。
""".encode('utf-8'))
sums = []
for root, dirs, files in os.walk(PKG):
    for f in files:
        p = J(root, f)
        sums.append(u'%s  %s' % (sha(rb(p)), os.path.relpath(p, PKG).replace(os.sep, u'/')))
put(u'SHA256SUMS.txt', (u'\n'.join(sorted(sums)) + u'\n').encode('utf-8'))


def append(path, lines, mark):
    data = rb(path)
    nl = b'\r\n' if b'\r\n' in data[-400:] else b'\n'
    add = nl.join(s.encode('utf-8') for s in lines) + nl
    with open(path, 'ab') as h:
        if not data.endswith(b'\n'):
            h.write(nl)
        h.write(add)
    assert mark.encode('utf-8') in rb(path)[-len(add) - 4:]


rel = u'000Ascendupdate/000Ascendupdate20261130/' + os.path.basename(PKG)
append(J(WS, u'协作说明_并行开发.md'), [
    u'| 2026-11-30 | Claude | TWCG1A V4 用户实测：新月林地进出正常(原话“现在 进出副本都是可以的 了”) | 用户实测通过(进出) | AreaTrigger.dbc 必须按地图号分段 | V1 地图内部用户确认“进去了之后是对的” | TWCG1A V3+V4 | — |',
    u'| 2026-11-30 | Claude | TWCG2A V1：新月林地怪物/首领技能/掉落/7 任务/53 物品/32 级门槛/洞口大漩涡/M 地图首领掉落 | 候选(实机未测) | 客户端 XA Item.dbc、X AreaTrigger.dbc、Interface/AddOns/YssBossLoot/Data/RebornDungeons.lua；服务端 Data/dbc/Item.dbc 与 zhCN/Item.dbc、world SQL(生物 9280xxx、物品 9260xxx/9283xxx、任务 9240xxx、guid 动态) | 现场=TWCG1A V4 及台账最新 Item.dbc；临时库两次+撤销通过 | %s | 之后改这些表以本包输出为底 |' % rel], 'TWCG2A V1')
append(J(WS, u'台账_YB_XA共享文件哈希.md'), [u'', u'## 2026-11-30 TWCG2A V1(Claude，待用户安装)', u'|文件|输入|输出|', u'|---|---|---|'] +
       [u'|%s|%s|%s|' % (n, sha(a), sha(b)) for n, a, b in hashes], 'TWCG2A V1')
print(PKG)
for n, a, b in hashes:
    print(n, sha(a)[:16], '->', sha(b)[:16])
