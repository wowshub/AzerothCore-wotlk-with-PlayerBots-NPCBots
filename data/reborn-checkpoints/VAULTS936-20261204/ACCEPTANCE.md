# Vaults of the Inquisition (map 936, old Northshire tombs) — accepted 2026-12-04

## 用户原话(2026-12-04)
“我测试了这个人族出生点 副本了 英雄本没有试”；随后“副本正常 推送和commit吧”。

## 范围
|批次|内容|状态|
|---|---|---|
|N1A V1|旧北郡监狱地形、副本地图 936、传送门、服务端地面数据|普通难度总体通过|
|N1A V2|补 3 个漏掉的地块(进本崩溃)和 36 个小模型碰撞文件|同上|
|N1A V3|监狱墓穴 M 地图、门口集结石|同上|
|N1C V1|怪物、三个首领、掉落、幽魂任务、M 地图首领掉落、横幅、18 个成就|同上|

未逐首领、逐成就、逐任务报告。
**未验证、未纳入**：英雄难度、N1C V2 的 25 件英雄装备、NPCBot 掉落、多人长时间。N1B 外面任务线未做。

## 本仓库包含什么
副本模块源码(上游 AGPL 代码 + 本项目适配，固定上游提交 164d19f9b5082bef9a5f00e7edad44668e63d649)、三个插件、入口传送与集结石 world SQL、各包清单。
`RebornDungeons.lua` 取 N1C V1 版本(不含 V2 的英雄掉落页)。

**单靠本版本装不出这个副本**：地图、模型、图标、DBC、地图数据，以及 CoA 来源的怪物、任务、物品数值和文本只在本机。

## 本机保留的内容 SQL
|文件|SHA256|
|---|---|
|N1C V1 01_check_n1c.sql|72aed9730199a7a1ce38cccb7254ec7bec62511c09f5397d308c3d926560f806|
|N1C V1 02_world_n1c.sql|3a8af10f724f65e03da4c762d0c9161101cc447fea2aa2c36b092f3c88af2bf6|
|N1C V1 03_undo_n1c.sql|8db5eed7eaafd94616dce3f5ea67f2077e0cb70fb2b69a7b3848ff4bc66aa283|

## 提交文件
|文件|来源 SHA256|
|---|---|
|modules/mod-reborn-dung-937/src/CoAVaults.cpp|1e9571efc2754bf835856f2270fa744d705663e0f10afaea3bf42fab1ad18c2a|
|modules/mod-reborn-dung-937/src/mod_reborn_dung_937_loader.cpp|6a59f7e967b578f3b72ba66015f96a928616a2bc41a60893c6de0caafdb10e4c|
|modules/mod-reborn-dung-937/src/Reborn937.cpp|4a5cd0785adee903e2b9d106073cf8a1359db4897b4d22a98822a4d5f5121df5|
|data/reborn-client/Interface/AddOns/RebornBossBanner/RebornBossBanner.lua|445e35b39ece9ac3e78af485f9e3ce0676a56bdb8f58039cf9258673f711cec5|
|data/reborn-client/Interface/AddOns/RebornBossBanner/RebornBossBanner.toc|d1683b0a55b92bdf73a708e02e73d41f508bc18409cc11132b7bd126a2734ee8|
|data/reborn-client/Interface/AddOns/YssBossLoot/Data/RebornDungeons.lua|977aceffc10fb579ccb363b2c398b277a69ae8d347fc5e07a432ef79d8d79753|
|data/reborn-client/Interface/AddOns/RebornSinisterMap/RebornSinisterMap.lua|218f3b8af88f1ae2fe84df2aedd6d9658bbc16d7581efb69b70c6c793eb5b087|
|data/reborn-client/Interface/AddOns/RebornSinisterMap/RebornSinisterMap.toc|808c801e970234eaff16bc69e45298aa27b3a22819d64f918dc399fa1106b239|
|data/customfixsql/world/coa-vaults-of-the-inquisition/N1A/01_check_n1a.sql|e3e7ce163c899d7780a5c61791f8b80604bfede88c46a6a50e7d5eadd580c20c|
|data/customfixsql/world/coa-vaults-of-the-inquisition/N1A/02_world_n1a.sql|6c45167ded55017a0d63e22b7e09b5bfb05b4213b53ebef068bfb04bcb8c08f1|
|data/customfixsql/world/coa-vaults-of-the-inquisition/N1A/03_undo_n1a.sql|d5fa1320ae4eac6718fd465125dd6a873d365193af6d765253fcf4f12750d669|
|data/customfixsql/world/coa-vaults-of-the-inquisition/N1A-V3/01_check_n1a_v3.sql|5e92dd0c5a6ee9e334398600749d164afea864877f62450067904b6718e80665|
|data/customfixsql/world/coa-vaults-of-the-inquisition/N1A-V3/02_world_n1a_v3.sql|4e10b2f51831874bcff9e71bd3f88d4cbd05ff3457a5d61d40a4f0c8083dbbd6|
|data/customfixsql/world/coa-vaults-of-the-inquisition/N1A-V3/03_undo_n1a_v3.sql|d153d1f2549fe79f29c0eacf1b2878580348c6f33a079949a704c4e11380d096|
|data/reborn-checkpoints/VAULTS936-20261204/manifests/N1A_V1.SHA256SUMS.txt|f58e47600778991956a129bcb1f04eaa4d26b41ace61e042fb186c83e047a52c|
|data/reborn-checkpoints/VAULTS936-20261204/manifests/N1A_V2.SHA256SUMS.txt|95a66f492bd4e667dc02f46de6054a449248859f00e3ff22b8fca9e4c1542a2c|
|data/reborn-checkpoints/VAULTS936-20261204/manifests/N1A_V3.SHA256SUMS.txt|12409c56f2ccc04f2be35bbe6b1b2eeddaf38b0a3d820522c96a0879167a2290|
|data/reborn-checkpoints/VAULTS936-20261204/manifests/N1C_V1.SHA256SUMS.txt|7980e2e177e2f2e69321037c74437557d6ffad854d4a5f9665643920957f561f|

助手未做整服编译链接(由用户编译)、未部署、未执行生产 SQL、未读取数据库、未上传 launcher。
