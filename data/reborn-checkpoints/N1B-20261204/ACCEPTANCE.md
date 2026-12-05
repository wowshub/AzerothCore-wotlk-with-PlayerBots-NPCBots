# Northshire outside-dungeon quests (N1B V1 + V2) — accepted 2026-12-04

## 用户原话
“N1B 副本外 8 个任务、瀑布上方场景 昨天测试任务做的真棒 通过”。

## 范围
|批次|内容|状态|
|---|---|---|
|N1B V1|8 个任务(中英双语)、NPC 与怪物刷新、物件、掉落、区域触发；瀑布上方场景物件；对应服务端 vmaps/mmaps|用户总体通过|
|N1B V2|六个 NPC 隐形修复(去掉 unit_flags2 的 MIRROR_IMAGE 位)|包含在通过范围内|

未逐任务、逐怪物报告；多人、机器人、长时间未专项验证。DBMFIX1A、DBOOKFIX1A 与 N1C V2 不在本次范围。

## 来源
社区实现 jealous-sound/azerothcore-wotlk-coa，commit 4b9fcc9637098e7180ba9d3a1b79f8edf2622c13；不是官方源码。

## 本仓库包含什么
只有验收记录和两个包的文件清单哈希。**单靠本版本装不出这批内容**：客户端表、地块、模型、服务端地图数据，以及 CoA 来源的任务、怪物、物品数值和文本只在本机。

## 本机保留的 SQL
|文件|SHA256|
|---|---|
|V1 01_check_n1b.sql|4632fd59df580621957b0e03f08e63d0825bfd88c0cccafed7d3b35b770bbc99|
|V1 02_world_n1b.sql|7adfa2dc8254ff0a43df405f644e743c98b069faa71c42b24c41133ada931268|
|V1 03_undo_n1b.sql|2c9079c8a3499950d4bcfc69f5ba1c565930c723cfd5f90a320212b7836e8947|
|V2 01_fix_invisible_npcs.sql|a713e82655a2f1dc387ef71f09c600081f16a816353edeecf8a6355b5b664bf1|

## 复用经验
- 上游用镜像外观系统的生物带 unit_flags2 16；换成普通外观时必须去掉，否则能喊话但不画模型。
- 只给地块追加摆放(原有摆放、引用、地形逐项比对)可以补场景而不动原版内容。

无需编译。助手未部署、未执行生产 SQL、未读取数据库。
