# HOUSE-20261211 验收记录

## 用户原话与范围
| 内容 | 阶段 | 结果 |
|---|---|---|
| 建筑进屋无残影 | HOUSEGHOST1A | "就没有啦" |
| 地基效果 | HOUSEBASE1A/2A | "这个设计也太好了吧" |
| 高版本三栋能显示、能用 | HOUSEALL1A | "这几个高版本的房子 可以了" |
| 台阶到门口、门廊铺板、教堂与高版本三栋深地基 | HOUSEALL1A V1/V2、HOUSERT2A | "测试通过"(2026-12-11) |
| 试验海域四个复活点 | NAVALGY1A | "四个灵魂也测试通过"(2026-12-11) |

总体通过，不代表逐项：49 栋带地基房屋没有逐栋走查；摆放检查各提示、瘦身包在无高版本数据机器上、撤销步骤未单独反馈。

## 本提交包含
- 技能与大白话教学、实战脚本：`data/reborn-knowledge/house-20261211`
- 房屋 SQL(按序号执行)：`data/customfixsql/world/housing/HOUSE-20261211`
- 复活点 SQL：`data/customfixsql/world/boat/NAVALGY1A`
- 地基与摆放开关的源码改动：`source/HOUSEBASE2A_地基与摆放开关.patch`

## 本提交不包含
- **`modules/mod-reborn-housing` 源码树未更新。** 现场源码同时含未验收的 WPICK4A(跨 mod-reborn-pickups)与 HOME10A，整文件提交会把它们当成已验收；地基开关先以补丁保存。补丁的基线是现场源码(含上述改动)，直接套到本分支可能需要手工对齐。
- 游戏资源：DBC、WMO、MPQ、瘦身包、渲染图都不上传，只记 `binary_manifest.sha256`。
- 未打 tag、未发 Release：源码树未齐。
