# 猎巫者 WHSKILL5A–10D 验收记录(2026-12-17)

范围：审判者与黑骑士天赋/技能第一至五批、官方行为对齐、官方特效移植、巫术神像、说明与图标修正。
用户原话(2026-12-17)：“几乎全部通过”。未逐项确认；PvP、机器人、全数值、撤销路径未专项测试。

## 安装顺序(SQL 手动执行)
1. 核心与模块：`src/.../Unit.cpp` 的改动 + `source_snapshot/modules/mod-reborn-witchhunter`(模块目录不在本仓库 modules 下，按快照覆盖)，重新编译。
2. world / characters 脚本按阶段顺序：WHSKILL5A、WHNODE1A、6A、7A、10A、10D(10A 已含 8A、9A)。
3. 客户端与服务端 DBC、模型和音效为二进制资源，含原版客户端素材，不进公开仓库；清单与哈希见 `resources/`。
4. 插件 Lua 见 `source_snapshot/Interface`(美术贴图不入库)。

## 已知边界
天赋树点数门槛暂未启用；部分节点未实现；猎巫连射沿用早前引导特效；回复效果用原版 57669。
