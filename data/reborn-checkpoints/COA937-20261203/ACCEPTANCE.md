# Road to De Other Side (map 937) — accepted 2026-12-03

## 用户原话(2026-12-03)
下面四行“都测试通过 帮我先commit 并推送吧”：

|批次|用户确认通过的内容|
|---|---|
|COA937C V2 + V3|中英任务和名字、单人血量降到几百、游荡者拿匕首、洞口灵魂医者、从旋涡出本的落点|
|COA937D V1|M 地图首领和掉落、击杀横幅、成就能拿到、成就图标正常|
|COA937E V1|三个女巨魔不再是白模|
|COA937F V1|掉下平台能拉回|

前置批次(COA937A、B1、B1L、C V1、MAP937A、MEET1A)是以上内容的运行基础，本次随同归档；它们此前只有总体反馈或分项口头确认，不逐项记为验收。

## 未验证
英雄难度(进入、数值、掉落、成就)、18 个成就逐项和总成就串联、NPCBot 掉落、多人长时间、夺目谷与新月林地补的两个成就、全部任务逐个完成。
已知限制：CoA 副本内复活点未移植；技能名和说明是英文；沃金恩没有掉落表。

## 本仓库包含什么
只有代码和自建内容：副本模块(上游 AGPL 代码 + 本项目改动)、缩放模块补丁、三个插件文件、MEET1A / D / E 的 world SQL。
`RebornDungeons.lua` 是整份现场文件，里面同时带有此前的夺目谷、新月林地列表。
缩放模块子模块基线 2c4e4076c55171c7631448feb6801d280556da24。用户现场的该子模块另有两处与本批无关的旧改动(进出战斗空指针保护、conf.dist 一个物品 ID)，不在本补丁里。

**单靠本版本装不出这个副本**：地图、模型、图标、DBC、地图数据，以及 CoA 来源的怪物、任务、物品数值和文本只在本机，不入公开仓库。

## 现场与测试包核对(提交时逐字节一致)
|文件|SHA256|
|---|---|
|modules/mod-reborn-dung-937/src/AscensionDungeonRelease.h|a4721ca006357017ca6670ef852f95317ba707dd2884b25736779f4459f23787|
|modules/mod-reborn-dung-937/src/CoACreatureScaling.h|2d6438cc5543d2a31c8b6af6f9eb821e4b5f57ed703e09ad6118c1863f87c13f|
|modules/mod-reborn-dung-937/src/CoAOtherSideDamage.h|b596a7236bf044d962d3a17232a8047b72d02791ae8a8554353b3dc92c98138c|
|modules/mod-reborn-dung-937/src/CoAOtherSideDrakmath.cpp|e8da060d3f045afc183c5c9ecc074898075d08c4bcc6f4977e39262978e1d53f|
|modules/mod-reborn-dung-937/src/CoAOtherSideEmbryo.cpp|a461a368209960ce2fc38ee0f542db99c3dc075557d8d97d261c6d0d73d768db|
|modules/mod-reborn-dung-937/src/CoAOtherSideMuzah.cpp|56638619961d11d6091e9cc13ea8e3f69aea7a9d9723e27ac5fa872c6d659da8|
|modules/mod-reborn-dung-937/src/CoAOtherSideTrash.cpp|2646d9f9b96ad49d0c1c5de70e576322ae2fcff4ed2bec6fa8989169d5f972e4|
|modules/mod-reborn-dung-937/src/Reborn937.cpp|20dad2dca84ca6ef8982c45e4c9493d41b761ce56de0e64bbb41d00fc5d87aed|
|modules/mod-reborn-dung-937/src/mod_reborn_dung_937_loader.cpp|9de10b36db2e678936823eeb649e2fab8fdb32c4a59bd9a48a2fd4e7f651c6ea|
|modules/mod-dungeon-scale/src/DungeonScale.cpp|d5966fdb8e0f2c002c0ec8e677ffa818826c1881ee5252587399620f5a9cc970|
|Interface/AddOns/RebornBossBanner/RebornBossBanner.lua|6f6fd0085cabc2600cecd2a9039c60846e52989f1f73916dfe44ee4f92a4bb98|
|Interface/AddOns/RebornBossBanner/RebornBossBanner.toc|9dc1a4e845b28c78424df35e3a21c2ead4e8793a2d0a1c3cd4207fe760ff6a59|
|Interface/AddOns/YssBossLoot/Data/RebornDungeons.lua|f13a4c13a858a1aba75b49f916b46480441044967a14416813abbf7f43a272ac|
|Interface/AddOns/RebornSinisterMap/RebornSinisterMap.lua|dca23dd91513057c832c8230718491408cd79161b1a3df50273bddf0a6cf8664|
|Interface/AddOns/RebornSinisterMap/RebornSinisterMap.toc|af4b8b8a0b98053b06dbb5652f646aee80b8395a47bb72449e8e78190074dee6|

## 本机保留的测试包(目录内容指纹：相对路径+文件 SHA256 的汇总)
|包|文件数|指纹|
|---|---|---|
|claudefix_20261202_阶段COA937A_V5_险恶巢穴洞穴与池中漩涡入口_Claude|1913|4a054b4ecdeecc341007e3dc25a7d0af2760d454d4d20912daebdaf69b68eeac|
|claudefix_20261203_阶段COA937B1_V2_试炼谷任务线_修图腾面具脚本和物品随机属性_Claude|151|2a04652777c3e4d124fccf853d6db111c726a51954256cc8336d9adbb2e46b38|
|claudefix_20261203_阶段COA937B1L_V1_泽布戈罗任务线补中文_只装SQL_Claude|3|a9b5a3194107c614c5889f0e0a259fb1d7aa46b1d056639bc125953fd58eb748|
|claudefix_20261203_阶段COA937C_V1_彼岸之路副本怪物BOSS装备与阿德拉辛任务_Claude|472|c93cd61c1940c8b59b18d0c936cda387a5bb18c520f9517904e745a646c7e179|
|claudefix_20261203_阶段COA937C_V2_双语显示_副本缩放_怪物匕首方块_洞口灵魂医者_旋涡出本_Claude|8|02b8826de03cfd593c18d54818bedf1c9e67b18c64318530b641e512bb3b8597|
|claudefix_20261203_阶段COA937C_V3_副本缩放按实际等级计算_只改源码_Claude|5|54bde879f478b3c7c303793e674f249fc38d817d0c95725a6d3680efc961be64|
|claudefix_20261203_阶段COA937D_V1_首领掉落地图_击杀横幅_CoA原版成就_Claude|37|db1f5b08217a44d52a5d944b0b92ef90501b3f00f62fed5523a13baf06b0f2a8|
|claudefix_20261203_阶段COA937E_V1_仪式女巨魔白模_只装SQL_Claude|5|a40eb0b7c21f5b16f76b0e410943652ae9526201b973fa757ff9ec1f85b0773b|
|claudefix_20261203_阶段COA937F_V1_胚胎平台掉落救援_只改源码_Claude|4|0011d405043517ce6fb30a60981e3fbe03dbb6bc9d8de14676f2587dbd2bea3f|
|claudefix_20261203_阶段MAP937A_V1_险恶巢穴M地图小插件_Claude|3|99fa6880de8716d3c9c4959e6ec44f60c3bddd199a7d8658a74d588284f89b1d|
|claudefix_20261203_阶段MEET1A_V1_三个新副本门口集结石_Claude|4|3370b8affdc0807b7f273560211b9c414aed94e7dac9714e9106c2095539c299|

## 提交
- 模块脚本：a7851cc84049b67a46fac1f15421b02bd14a0378
- 缩放补丁：d17c675ecccb549cbeb9ea8dee092c0c283b01e8
- 客户端插件：21274f86f307bfcdbff50dce372f2d931d41a4f5
- world SQL：d759efa6eeac99ce3f9bc369ca1f0fdc62e9a66e

助手未做整服编译链接、未部署、未执行生产 SQL、未读取数据库、未上传 launcher。

## 更正(同日，击杀数量复核)
原记录写“饮命蝠成就要 142 只而副本只刷 1 只”是错误的：162979、162981 以 KillCredit 计入 162980，一轮共 50 只。
按今天的 SQL 装入临时数据库统计：饮命蝠 50(需 142)、蜘蛛 44(需 230)、界隙游荡者 37(需 75)、沃金恩 1(需 5)；
击杀任务：彼岸蜘蛛 44/25、彼岸嘶蛇 8/8、彼岸蝙蝠 5/5、沃金恩 1/1。均可完成。实机逐项未测。
