# ZEPHRAS-Q2-UI-20261130：泽风岛第二批任务与地图显示【候选，未验收】

状态：**候选**。只做过离线检查，用户还没有确认通过。按用户 2026-11-30 “把今天的几个修复都commit 并推送”归档。

|批次|内容|状态|
|---|---|---|
|ZEPHQ2A V1|第二批联盟 32 个任务(申达尔高地到瓦拉纳尔，5-9 级)|离线通过(SQL 两次与撤销、类型检查、脚本模拟 19 项)；实机未确认|
|ZEPHFOG1A V1|世界地图探索迷雾|用户看过后认为样式不好，由 2A 替代|
|ZEPHFOG2A V1|世界地图改为羊皮纸样式(仅客户端)|离线核对；实机未确认|
|ZEPHMM1A V1|洞穴和建筑室内小地图 10 种模型 37 张(仅客户端)|离线核对；实机未确认|

## 安装
1. 先完成 `ZEPHRAS-Q1-20261130`。停 worldserver，world 库执行 `data/customfixsql/world/zephras/` 的 03。
2. `lua_scripts/ZephrasBatch2.lua` 放进服务端 lua_scripts。
3. 地图显示两项只在客户端，按 `notes/` 里的说明从本机原包导入。

发布时没有编译、没有读数据库、没有执行生产 SQL、没有部署。DBC、MPQ 内容、贴图模型、小地图图片、maps/vmaps/mmaps、模型别名和零售/无限服缓存不入库，也不作 Release 附件；原包在本机 `000Ascendupdate`，覆盖顺序与哈希见各包 README(`notes/`)和 `manifests/`。单靠本目录装不出完整效果。
