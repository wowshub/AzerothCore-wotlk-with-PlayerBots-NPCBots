# GIL-WORGEN-20261130：高版本狼人出生地吉尔尼斯(地图 12654)任务全链

用户原话：“测试成功”(GIL2A V4，2026-11-28)；“测试通过 第6 第7批的任务 把后面的任务 都做完吧”(2026-11-29/30)；“狼人任务全通了”(2026-11-30)。

## 验收范围
用户总体确认狼人出生任务链从出生走到离开吉尔尼斯可以做完。以下为批次内容；除总体通过外，没有逐职业、逐 NPC、双形态外观、探索迷雾、商人训练师、多人或重启后的单独报告。

|批次|内容|
|---|---|
|GIL1A V2、GILFOG1|地图、服务端地面数据、世界地图探索迷雾|
|GIL2A V4、GIL2B、GIL3A-GIL7A、GIL8A|任务第一至第八批|
|GIL8B、GIL8C、GIL8D|城战护送、最后决战炮艇(8D 为最终做法)|
|GILGATE1A V2、GILFLOOR1A|军事区铁门与灵魂医者、室内地面|
|GILAGGRO1A、GILCROW1A、GILCANNON1A-1D、GILKOROTH1A|仇恨、乌鸦、火炮、首领补刷|
|GIL5B、GILTOWN1A、GILFORMS1A|NPC 外观、暮湾镇商人训练师、狼人剧情外观与双形态|

## 安装
1. 停 worldserver。world 库按 `data/customfixsql/world/gilneas/` 文件名顺序号执行 01-24；第 14 号在 `data/customfixsql/characters/gilneas/`，对角色库执行。
2. `lua_scripts/` 下 13 个脚本放进服务端 lua_scripts(发布时与测试服务器上的文件逐字节相同)。
3. 执行前核对见 `checks/`，撤销见 `undo/`(倒序)。

发布时没有编译、没有读数据库、没有执行生产 SQL、没有部署。DBC、MPQ 内容、贴图模型、小地图图片、maps/vmaps/mmaps、模型别名和零售/无限服缓存不入库，也不作 Release 附件；原包在本机 `000Ascendupdate`，覆盖顺序与哈希见各包 README(`notes/`)和 `manifests/`。单靠本目录装不出完整效果。
