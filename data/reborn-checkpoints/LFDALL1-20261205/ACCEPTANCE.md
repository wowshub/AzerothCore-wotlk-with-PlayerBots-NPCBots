# LFDALL1 验收记录（2026-12-05）：地下城查找器“全部地下城”

用户原话(2026-12-05)：“前面的测试通过”，并对“是否包括整个查找器 LFDALL1A、1B V1–V4”确认“是的搞定测试通过”。

## 范围
- 查找器类型下拉框新增“全部地下城（不限等级）”，默认中文，可切换 EN。
- 接入审判庭地窖(936)、通往彼岸之路(937)、新月林地(802)、夺目谷(12859)，查找器编号 300–303，并入版本分类；进本图片与首领计数。
- 机器人按排队真人等级补位。

这是总体基本验收。没有逐项报告：每个副本的全部首领进度与完成奖励、各等级段机器人补位、机器人首领打法、低等级角色锁定提示、长时间排队。英雄难度未做。

## 本版本包含
- 插件 data/reborn-client/Interface/AddOns/RebornLFDAll(LFDALL1B V3)。
- mod-playerbots 子模块 3 个文件。
- world SQL：data/customfixsql/world/lfg_finder(先 01 再 02；手动执行)。
- mod-dungeon-scale 为外部子模块，本版以补丁保存：patches/mod-dungeon-scale-finder-only-entries.patch(在 COA937-20261203 的补丁之后应用)。

## 不包含(单靠本仓库装不出完整效果)
- 客户端 DBC 与图片(下表只记哈希)：LFGDungeons、LFGDungeonGroup、DungeonEncounter 和查找器图片。图片取自第三方/游戏素材，不入公开仓库。
- 夺目谷地图与首领(DUNG 批次)尚未发布，303 号条目依赖本机已装的该批内容；瓣翼鸟传送脚本属于该批，没有随本版提交。

## 可复用方法
- 查找器进本图：先查来源客户端 LFGDungeons.dbc 的贴图字段有没有官方图，没有再从加载图裁。936 的加载图是血色修道院，直接裁会张冠李戴。
- 为排队新增的查找器条目会改变副本缩放读取的等级范围；缩放模块需忽略这些纯排队条目。
- 新增首领计数需要 DungeonEncounter 两端一致，并用 instance_encounters 指定末首领。

## 发布前核对
发布树只回放本范围改动：LfgActions.cpp 改前与发布基线一致；RandomPlayerbotMgr 两文件只插入本范围的行(日常目录另有未发布改动，未带入)。

## 客户端资源哈希(SHA256)
|包|路径|SHA256|
|---|---|---|
|LFDALL1B V3|01_导入Patch-X.mpq_3个表和8张图/DBFilesClient/DungeonEncounter.dbc|3d922c41d8a6490436ba1eed30fb8544583ba850ff563575c3939af425b9e8fe|
|LFDALL1B V3|01_导入Patch-X.mpq_3个表和8张图/DBFilesClient/LFGDungeonGroup.dbc|6a88173a172af9155114954103f979cc4913b3efeea4837e3fdd7f8cabf9629f|
|LFDALL1B V3|01_导入Patch-X.mpq_3个表和8张图/DBFilesClient/LFGDungeons.dbc|9118860e6d5f9da0543488e430971117838b7ebefa0289c23099c7f692ef6b33|
|LFDALL1B V3|01_导入Patch-X.mpq_3个表和8张图/Interface/LFGFrame/LFGIcon-REBORNBLINDING.blp|98ca5ad617387bfbd5fb000b917ccbbb63fccdd8ab189f4379deff4c88a8e4a4|
|LFDALL1B V3|01_导入Patch-X.mpq_3个表和8张图/Interface/LFGFrame/LFGIcon-REBORNCRESCENT.blp|e730b4de818b6fbae8bc7b8465e7d654268d609034ead2cadc9113ac484624e0|
|LFDALL1B V3|01_导入Patch-X.mpq_3个表和8张图/Interface/LFGFrame/LFGIcon-REBORNOTHERSIDE.blp|3c28f9c030b133c1d9ac21a845d7bf9ac84e31b479437d3d2df8e4c6d0f5a4b1|
|LFDALL1B V3|01_导入Patch-X.mpq_3个表和8张图/Interface/LFGFrame/LFGIcon-REBORNVAULTS.blp|24f7acd1bf2a102a4c51829f9f758260ff834f6be5f8948b2ae54ebd39e3b501|
|LFDALL1B V3|01_导入Patch-X.mpq_3个表和8张图/Interface/LFGFrame/UI-LFG-BACKGROUND-REBORNBLINDING.blp|c3d4d9f6a90764acce5dd812b9e4d1d9b839904f196f7ff1c775c3f651ecb2ab|
|LFDALL1B V3|01_导入Patch-X.mpq_3个表和8张图/Interface/LFGFrame/UI-LFG-BACKGROUND-REBORNCRESCENT.blp|6d3caa9af2ccc9a6089ad91bca9dd0977f02e662cbf0dee5d0ca71c8a0a056d6|
|LFDALL1B V3|01_导入Patch-X.mpq_3个表和8张图/Interface/LFGFrame/UI-LFG-BACKGROUND-REBORNOTHERSIDE.blp|043b6a473924d042648bddae1c85438411ad5e22a4f01951992f9fe49bc3ffa3|
|LFDALL1B V3|01_导入Patch-X.mpq_3个表和8张图/Interface/LFGFrame/UI-LFG-BACKGROUND-REBORNVAULTS.blp|4fb85eafe9deb8d425dafbcd5dec864baf937babbf306be1f4f286631b5a386a|
|LFDALL1B V4|01_导入Patch-X.mpq_2张图/Interface/LFGFrame/LFGIcon-REBORNVAULTS.blp|1826f7970e923c886e8a1e7dc10cfbcc6b805fc33d86375f20d06da8c20c05c4|
|LFDALL1B V4|01_导入Patch-X.mpq_2张图/Interface/LFGFrame/UI-LFG-BACKGROUND-REBORNVAULTS.blp|56357518e6c471939959ba567e1fab25f7e2c310fbea3b9217f46fc25793802d|
