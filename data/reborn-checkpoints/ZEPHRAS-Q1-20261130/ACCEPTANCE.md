# ZEPHRAS-Q1-20261130：无限服泽风岛(地图 12991)服务端地图行与联盟第一批任务

用户原话：“升级到5级了 所有的任务 都做完了 继续下一批的任务”(2026-11-30)。

## 验收范围
ZEPHQ1A V1(森达尔林地联盟 25 个任务)：用户总体确认做完。ZEPH1A V2(地图)作为前提一起使用，没有单独专项报告；各职业引导任务没有逐职业报告。后续批次见 `ZEPHRAS-Q2-UI-20261130`(候选)。

## 安装
1. 停 worldserver。world 库按序执行 `data/customfixsql/world/zephras/` 的 01、02。
2. `lua_scripts/ZephrasStart.lua` 放进服务端 lua_scripts(与测试服务器一致)。
3. 执行前核对见 `checks/`，撤销见 `undo/`。任务台账见 `任务台账.md`。

发布时没有编译、没有读数据库、没有执行生产 SQL、没有部署。DBC、MPQ 内容、贴图模型、小地图图片、maps/vmaps/mmaps、模型别名和零售/无限服缓存不入库，也不作 Release 附件；原包在本机 `000Ascendupdate`，覆盖顺序与哈希见各包 README(`notes/`)和 `manifests/`。单靠本目录装不出完整效果。
