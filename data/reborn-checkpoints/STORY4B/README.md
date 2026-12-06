# STORY4B：冒险手册（SoloStorySuiteV2 适配）归档

2026-12-06，Claude。把冒险手册和单人任务旅程的**可审查源文件**、服务端目录 SQL、生成工具归档到仓库。

## 来源与授权
- 上游：haha2345 的 SoloStorySuiteV2，参考提交 `ab2ef9d43e95114aaf35b6dd33e4f1c041901d3f`。上游 LICENSE 为"保留所有权利"（见 `upstream_notices/`，原样保留）。
- **授权**：用户 2026-12-06 确认已取得作者书面授权，同意把本适配连同作者代码一并推送。授权文件本身不在仓库中。
- **不含素材**：作者整合包里的贴图和声音（689 个 tga/blp/ogg）派生自游戏素材，**不入库**。`manifest_excluded_binaries.json` 列出它们的路径、大小、SHA256；部署时用作者 2026-07-27 整合包里的同名文件。只入库我们自己做的图标 `SoloAdventureGuide/Textures/RebornBookIcon.tga`。

## 内容
| 路径 | 说明 |
|---|---|
| `data/reborn-client/Interface/AddOns/{SoloAdventureGuide,SoloMainQuest,SoloStoryCore}` | 客户端插件文本源文件(Lua/TOC/JSON)；含生成的目录文件(`Generated/*`，约 14 MB) |
| `data/customfixsql/world/story-guide/01–05_*.sql` | world 库：检查、备份任务标记、建表、**完整故事目录(157 条故事/418 章/5899 任务)**、默认值 |
| `data/customfixsql/characters/story-guide/01_tables.sql` | characters 库建表 |
| `lua_scripts/solo_story_suite_v2` | 服务端脚本（含我们的负载优化，见 STORY1A 记录） |
| `tools/` | 我们自己的生成脚本：流放者之岛两条线、57 个副本任务清单(AreaTable + quest_template.QuestSortID)、占位卡片数据 |
| `upstream_changes.patch` | 对作者内容/生成器的改动：新增故事 JSON、adventure_guide.json、projection-contract、`catalog_codegen.py`/`guide_codegen.py` 各一处(允许 dungeon_ 故事与区域故事共享任务) |
| `undo/` | 撤销 SQL（STORY1A 全撤、STORY4A 撤副本/撤流放者之岛+副本） |

## 手册结构（用户 2026-12-06 定）
页签：历史故事 → 地域探险 → 副本任务 → 史诗级别 → 特色冒险 → 新增经典 → 冒险成就（同伴、旧副本/团本页隐藏）。副本大全不再开发，故事页副本链接跳到"副本任务"。

## 验收范围（按实际状态）
用户原话："这次可以了 基本框架搭建好了 可以推送到远端了"。**只表示框架通过**：页签/分类/卡片/详情页/拉伸/副本任务页和故事页链接。
**不外推**：
- 流放者之岛的章节进度、副本任务 x/N 的实机变化、与区域任务共享完成状态（模拟与临时库验证，游戏内逐项未确认）；
- 副本任务清单按"任务所属区域"推出，可能多收/漏收，19 个原版副本、4.x–12.x、飞升、乌龟服仍是"筹备中"；
- 地图标记点/NPC 起止点未做；章节文字仅中文、无场景图（等 Codex 出图）；
- 服务端未做压力测试，机器人/组队/断线未测。

## 部署顺序
1. world 库：`01_check` → `02_backup_quest_poi` → `03_tables` → `04_story_catalog` → `05_reborn_defaults`（应显示 `157 | 418 | 5899 | 0 | 0`）；characters 库：`01_tables`。可重复执行 04、05。
2. 服务端：`lua_scripts/solo_story_suite_v2` 放入 `lua_scripts`。
3. 客户端：插件文本源 + 作者整合包里的贴图/声音（按 manifest 核对 SHA256）；删 Cache；**toc 变化需完整重启客户端**。
4. 临时库测试：98/406/5143 → 157/418/5899，重复执行不变；撤销脚本依次得 100/418/5200、98/406/5143，无孤儿行。
