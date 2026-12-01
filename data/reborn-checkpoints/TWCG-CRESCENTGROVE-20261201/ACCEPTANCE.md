# TWCG-CRESCENTGROVE-20261201：乌龟服副本“新月林地”(地图 802)

用户原话：“测试通过 乌龟服副本 这个可以了 太棒了”(2026-12-01)。更早一项：“现在 进出副本都是可以的 了”(2026-11-30，V3+V4)。

## 验收范围
|包|内容|状态|
|---|---|---|
|TWCG1A V1、V3、V4|地图、洞穴入口、进出传送|进出 11-30 单独确认；地图内部用户确认正确|
|TWCG2A V1|怪物、首领技能、掉落、任务、物品、32 级门槛、M 地图首领掉落|12-01 总体确认|
|TWCG2B V1|副本内出口漩涡放大、出口触发区盖住洞口|12-01 总体确认|
|TWCG3A V1|首领击杀横幅、副本完成提示、通关成就 64000|12-01 总体确认|

V2 已被 V3 取代。总体确认不代表逐项报告：7 个任务、全部掉落、成就弹窗、机器人/雇佣兵击杀归属、两阵营和各职业没有分别说明。插件里的夺目谷条目随同一文件发布，本次没有单独验收。

发布时核对：测试客户端的 MPQ 表与插件、服务端 dbc/maps/vmaps/mmaps 与上述各包的最新输出逐文件一致。没有读数据库，没有编译，没有部署。

## 本目录和仓库里有什么
- `data/customfixsql/world/turtle/crescentgrove/`：自写的入口与出口 SQL。
- `data/reborn-client/Interface/AddOns/RebornBossBanner/`：自写插件。
- `tools/` 构建与核对脚本，`manifests/` 各原包哈希，`notes/` 各原包说明，`undo/` 撤销 SQL。

## 不入库(留在本机)
地形、DBC、MPQ 内容、maps/vmaps/mmaps、由乌龟服数据转换出的内容 SQL(TWCG2A)及其撤销、任务与喊话文本脚本 `zh.py`、首领掉落清单插件数据。原包在本机 `000Ascendupdate/000Ascendupdate20261130` 与 `...20261201`。**单靠本仓库装不出完整副本。**

## 完整安装顺序(本机原包)
TWCG1A V1 → V3 → V4 → TWCG2A V1 → TWCG2B V1 → TWCG3A V1(前提 ACHV1A V1)。world SQL：V3 → TWCG2A → TWCG2B。已装并测试通过的环境不需要重装。

内容数据来源：tortoise-wow/tortoise-wow(AGPL-3.0)提交 48cb227f2cb698920dc2f60eeadd6546243eb75e。
