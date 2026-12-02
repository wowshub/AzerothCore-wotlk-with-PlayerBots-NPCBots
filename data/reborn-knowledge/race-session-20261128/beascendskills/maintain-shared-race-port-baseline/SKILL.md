---
name: maintain-shared-race-port-baseline
description: Integrate a new WoW custom race or its fixes when Codex and Claude share client, server, DBC, model and packaging work. Use before applying a donor or old fix package to a newer RebornWOW baseline.
---

# 共同开发的新种族基线

开工先列出当前 Git 分支/提交、正在运行的客户端 EXE、服务端源码、胜出 MPQ、客户端/服务端 DBC，以及各人的当前所有权和未完成任务。以**实际生效的最新文件**为基线；旧包、历史 checkpoint 和 CoA/其他仓库是参考与供体，不是直接覆盖源。

- 每个种族先登记 ID、阵营/中立选择、合法性别、模型/显示 ID、职业资格、出生模式和出生技能。改一个种族时，把同表内其他种族记录作为保留约束。
- 对共享 CPP/Lua/SQL/DBC/M2 逐条提取目标差异，检查文件或记录哈希和上下游依赖；无法安全合并就停在可审查的差异，不整文件回盖。DBCs 按记录追加/更新，MPQ 按胜出层的具体路径导入；保留之前已叠加的衣物、披风、发型、动画和挂点。
- Claude 与 Codex 同时碰同一族或同一文件时，先读取对方最近成果及分工状态。双方分别写明“输入基线、修改文件/记录、输出哈希、实机状态”；整合者只迁移其负责的差异，保留对方更新。不得以文件时间或历史包名推断谁更新。
- 角色创建和出生、装备挂点、捏脸、职业技能、图标、DK/中立分流、射击和披风等分别验收。客户端 Release 编译、M2结构和SQL静态检查不等于实机通过。用户已确认的项写“实机通过”，其他写“候选/待测”。
- 发布时保留可用的 EXE/资源本地累计包及哈希；公开 Git 只提交自有源码、精确补丁/脚本、经验和清单，不上传第三方游戏资源、MPQ、DBC或 EXE。服务端编译由用户完成，除非用户随后改变安排。

新窗口复制 [2026-12-01 移植交接](../../HANDOFF-20261201-CUSTOM-RACES.md) 中的基线表和任务清单，再核对当时最新提交；文档中的日期路径只是本次快照，不是未来固定路径。
