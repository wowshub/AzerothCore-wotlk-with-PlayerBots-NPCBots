---
name: port-retail-dungeon-to-wotlk
description: 把零售(高版本 12.x)的 5 人副本移植到 3.3.5 自定义 64 位客户端和 AzerothCore：副本地图与服务端地面/碰撞/寻路、建筑缩放、遮挡体块导致的转视角闪烁、世界地图与加载图、传送门位置和朝向、进出本触发区、共享 DBC 被覆盖导致的崩溃排查，以及后续首领/怪物/任务阶段的清单。移植任何高版本副本、或高版本地图出现闪烁/缺块/看穿/进门崩溃时先读。
---

# 高版本副本移植(夺目谷 The Blinding Vale 实战，2026-11-27)

开工前复制 [CHECKLIST](references/CHECKLIST.md) 填写。区域级内容(任务线、双阵营、经验掉落)另读 [port-retail-zone-end-to-end](../port-retail-zone-end-to-end/SKILL.md)；纯地图导入基础读 [port-retail-map-to-custom-client](../port-retail-map-to-custom-client/SKILL.md)。

## 证据状态(先读)

| 内容 | 状态 |
|---|---|
| 副本地图 2859→12859 能进、门口和副本内转视角不再闪烁(装完 OCCFIX1A 后) | 用户实测通过(2026-11-27 原话"好棒啊 这次 没有问题了") |
| MAPSCALE1A、DUNG1A V2/V4、CREFIX1A | 随上面总体确认；进本触发区左右两侧、出本落点、小地图、加载图**没有逐项反馈** |
| 首领、怪物、任务、掉落 | 未开始(第二阶段) |
| 禁忌离岛、流放者之岛、测试图的建筑缩放 | 未修 |

## 第一阶段：地图(按顺序做，一次做齐)

1. **摸底**：零售地图号、WDT 文件号、地块数、区域号、LiquidType、MapDifficulty、首领与刷新点数量(脚本 `references/survey.py`、`closure.py`)。
2. **新地图号**：Map.dbc 双端新行(资料片字段 ≤ 服务器)，InstanceType=1；MapDifficulty；AreaTable(探索位必须**客户端和服务端都空闲**)；LiquidType(扫所有 WMO 和地形水类型)。
3. **建筑缩放**(必做，见坑 1)：`scale.py` / `scale_map.py` 生成缩放版并改地块指向。
4. **遮挡体块**(必做，见坑 2)：`antifix.py` 压平所有 `antiportal` 分块。
5. **室内拆分分块**(见坑 3)。
6. **服务端数据**：用与客户端**同一批文件**生成 maps / vmaps / mmaps。引擎离线转换器会把不认识的区域号写成 0，要从零售原始 ADT(MCNK +0x34)恢复。
7. **世界地图与加载图**：WorldMapArea 边界取自 UiMapAssignment；LoadingScreens 行 + 零售原图(裁掉灰边)。
8. **世界库**：instance_template(parent=外面的地图)、墓地区域链接、game_tele、areatrigger / areatrigger_teleport。
9. **入口**(见"传送门"一节)。
10. **离线核对**：客户端引擎打开全部改过的文件(先列根建筑，再列分组，或直接按分组自身文件号打开)；服务端文件不改任何共享文件。
11. **安装核对**：用户说"还是一样"时，**先确认包装上了没有**(`installed.py` 逐文件比对)，再查原因。
12. **目视走查**：门口来路、门洞、门内、首领场地、高处回望、原地转 360 度并抬低视角。没走查过只能说"文件转换完成"，不能说"移植完成"。

## 画面异常分诊(先分类再动手)

| 用户看到的 | 原因 | 怎么确认 | 修法 |
|---|---|---|---|
| 转视角、往前走时大片场景消失/换成别的景色；有时抬头低头又正常 | **遮挡体块** `antiportal` | `antip.py` 数 MOGN 名为 antiportal 的分块 | `antifix.py`：overlay 里把这些分块的 MOVT 归零(`verify_occ.py` 验证) |
| 固定位置缺口、岩石根须互相穿插、重叠闪烁、碰撞对不上 | **建筑缩放被忽略** | 数 MODF flags&4 且 scale≠1024 的摆放 | 生成缩放版建筑 + 改指向 + 重建 vmaps/mmaps |
| 往门洞/洞穴里看是天空或别的建筑，走近才出现 | **室内拆分分块**(MOGP flags2 0x40/0x80) | 查脚下和视线内建筑的室内分块 | 只给这些分块加室外标志 0x8；不要全局开 `wmoindoor` |
| 进某处必崩，读地址 0x38，函数 CGUnit_C::RefreshDataPointers | **生物外观行缺失** | `check_creature.py`：服务端外观是否都在客户端生效表里 | 在**当前生效表**上追加缺的行，不整表覆盖 |

离线已排除过、不必重查的方向(本例)：绘制批次包围盒、分组包围盒、地图块里的建筑范围、建筑是否登记在覆盖到的每个地块、MCRF 引用(引擎已补)。

## 坑(逐条)

1. **零售缩放建筑**：3.3.5 的 MODF 没有缩放字段，引擎丢掉后全按 1.0 画(夺目谷 439 处里 310 处、哈籁尼尔 3779 处里 3000 多处是缩放的)。缩放版要改：根文件 MOHD/MOGI 包围盒、MOPV/MOVV/MOPT/MOLT/MODD/MFOG/MCVP、GFID；分组 MOGP 包围盒、MOVT、MOBN 平面、MOBA 盒(宽材质批次除外)、MLIQ 重采样。读源文件时**先读现场 overlay**，否则把以前的修复覆盖掉。
2. **遮挡体块**：客户端 `CMapObjGroup::HandleAntiportal` 把每个三角形上沿交给 `CWorldView::AddOccluder`，等于"从地面到这条线的墙"，墙下墙后全部不画。零售遮挡体是悬空立体网格，所以大片误删。它们 0 绘制批次、无碰撞树，归零顶点即可，服务端不用动。**所有高版本地图都要扫**(本次：测试图 1、流放者离岛 10、哈籁尼尔 47、夺目谷 6，禁忌离岛 0 种)。
3. **同一"闪烁"可能是不同缺陷**：修完一类后用户仍报闪烁，不要重复解释成同一原因；按分诊表逐项查。
4. **传送门位置不要自己挑**：先查零售 AreaPOI 和地图里的传送门模型(MDDF)。
5. **传送门正反面**：用寻路网格算"练级区 → 门"的路线(`navmesh.py` + `route.py`)，出本落点和测试坐标放在来路一侧。本例放到背面，用户看到"后面没有路"。
6. **触发区宽度**：量门洞可走宽度(本例约 31 码)，半径 6 的圆会被绕过；用长方形触发区(length 沿世界 X、width 沿 Y，核心 `IsWithinBox` 按全长的一半判定)。客户端 AreaTrigger.dbc 和世界库两边一致。
7. **整表覆盖**：另一位 AI 的整表包用旧底版覆盖 Patch-YB 两张生物表，丢 66 个外观，进区即崩。改共享表只在现场当前表上追加行；装任何一方的客户端表后跑一次"服务端外观是否都在客户端"。
8. **MPQ Editor 没关**：客户端打不开该补丁。
9. **读取优先级**：打包缓存(packbuild) > overlay > 解码缓存 > 本机零售数据。打 overlay 补丁前确认目标文件号不在打包缓存里。
10. **探测工具**：`home64f` 版不认 ini 里的 `overlay` 键；用 `fx` 版。分组文件名 `<根>_NNN.wmo` 只有先打开根文件才能解析。
11. **脚本自身**：`exec(tables.py)` 会覆盖变量名 `P`、`SRV`，打包脚本用别的名字。
12. **坐标系**：X+ 北、Y+ 西；朝向 0=北、π/2=西。

## 第二阶段：内容(首领/怪物/任务)清单

地图验收后再做；开工读 audit-and-port-upstream-features 和 zone 技能第 4、5 节。
- 先定等级与难度(用户决定)：单人可过还是 5 人队。
- 刷新点与模板：零售 creature / creature_template；原版模型第一遍就导入(`ExtendedDisplayInfoID=0` 直接导入，定制人形先替身并列清单)。
- 首领技能：零售库没有战斗脚本，按 JournalEncounter / JournalEncounterSection 的官方说明逐条自写；持续减益玩家可见；每个技能的视觉资源单独追踪；列出 3.3.5 没有的机制和替代做法。
- 掉落、金币、经验、装备可穿限制与首领拾取，同批交付。
- 任务：前置、发放交付点(本内/本外)、目标翻译。
- 进度与完成：instance_encounters / 脚本 DATA、地下城查找器是否需要。

## 野外入口与触发区(乌龟服新月林地，2026-11-30，用户实测进出正常)
- **AreaTrigger.dbc 必须按地图号分段、地图号递增**。新增行追加在表尾，客户端不会触发(连错三版)。改完按地图号稳定排序，并断言每张图只有一段。
- **放野外入口前，先比对来源服务端的野外地块和我们的地块**(高度、地洞、摆件、建筑)。乌龟服在灰谷挖过洞穴；只挑一块空地放门是错的，门压在树上用户进不去。移植脚本 `references/outdoor_entrance_graft.py`(只移植改过的地块并重建 MCRF)。
- 改整张大陆的服务端碰撞时，不要整份换成新提取的数据(会丢服务器现有物件)：`references/continent_vmap_rebuild.py` 以服务器自己的 vmtile 记录重建，空改动能逐字节还原后再加改动。
- 洞口触发区用长方形盖满可走宽度，漩涡模型(InstancePortal 宽 8.8 码)按比例放大。
- **副本内的出口要同样处理**(2026-12-01，用户发现能从出口漩涡边上走进洞里；TWCG2B 随整本用户总体实测通过)：用寻路网格量出口处可走宽度(新月林地约 9.5 码，原圆形直径 6 码漏边)，改成朝向沿通道的盒子(厚 4、宽 18、高 14)，并断言进本落点在盒子外。
- 进本阶段就给首领提示：插件 RebornBossBanner 加首领编号，通关成就用原版图标号(TWCG3A 随整本总体通过；自制成就号 64000 起，成就弹窗没有单独反馈)。

## 乌龟服(Turtle)等 vmangos 系副本
内容换算(强度校准、技能、掉落、物品、任务)和完整流程见 [port-turtle-wow-dungeon-to-wotlk](../port-turtle-wow-dungeon-to-wotlk/SKILL.md)(新月林地整本 2026-12-01 用户总体实测通过)。

## 工具(`references/`，含本机路径，使用前修改)
`survey.py` `closure.py`(摸底)；`scale.py` `scale_map.py`(缩放版)；`antip.py` `antifix.py` `verify_occ.py`(遮挡体块)；`navmesh.py` `route.py`(门口路线)；`inside.py`(脚下是否室内分块)；`check_creature.py` `audit_rows.py`(共享表缺行)；`installed.py`(包是否装上)；`outdoor_entrance_graft.py` `continent_vmap_rebuild.py`(野外入口移植)；`tables.py`(读客户端生效 DBC)。

## 交付与发布
零售模型、贴图、建筑缩放版、overlay `.bin`、过场、DBC **不上传公开仓库**，只发布自写脚本、SQL 和文字。验收按用户原话分项记；发布见 release-tested-reborn-features。

## 补充坑(2026-11-28)
- **SQL 列名以运行源码为准**：`data/sql/base` 是旧结构。生物免疫已由 `mechanic_immune_mask` 改为 `CreatureImmunitiesId`(引用 creature_immunities)；写 UPDATE 前对照 `ObjectMgr.cpp` 读表查询的列表。

## 坑：首领之间走不通(DUNG4A，2026-11-28，传送脚本实机未测)
- 现象：玩家找不到下一层，跳进中央浅水摔死。服务端有水面数据，但水多为浅滩，高处落下照样死。
- 原因：原版靠友方 NPC 传送(夺目谷为瓣翼鸟，零售 smart_scripts 动作 62)；刷怪批次只放了模型。
- 做法：移植当批就用 mmaps 逐段查连通性(包内 scripts/walk2.py)，不连通处找原版传送 NPC/物件并实现。

## 坑：世界地图黑边(MAPEDGE1A，2026-11-28，实机未测)
- 现象：窗口模式地图右侧和下方有黑条。
- 原因：贴图 1024×768 中只显示 1002×668，生成时 `convert('RGB')` + DXT1 不带透明，多出部分成了不透明黑。
- 做法：直接用零售原贴图(自带透明)；需要重做时保留 alpha。仓库里原有的 make_worldmap.py 就是正确写法，复用它。

## 教训：清遮挡面要认分组自身(GILFLOOR1A，2026-11-29)
- 服务端碰撞生成时判断 antiportal 要用分组文件 MOGP 的标志/名字，不能用根文件 MOGI 名字偏移(吉尔尼斯因此丢了教堂内部地板)。
