# WHSPEC1A 猎巫者专精激活与 GM 测试面板

- 内容：四个专精可激活并保存（10 级起，脱战免费切换）；GM 测试面板 `/whtest`。
- 验收：2026-12-16 用户回报 PC 端测试可以。
- 限制：激活专精后还没有实际效果，专精天赋节点与专精技能未接入。
- 未单独回报：掉线重连、多账号、非 GM 拒绝、手机版。
- 依赖：WHBASE1A（含角色库 SQL）与 WHBG1A；本批无需导入新 SQL。
- 服务端源码：`source_snapshot/`（模块仍按快照方式归档，核心 class 15 改动不在本批）。
- 客户端：`data/reborn-client/Interface/AddOns/RebornWitchHunterTalents`、`RebornWitchHunterTest`。
- 撤销 SQL：`data/customfixsql/characters/witchhunter/WHSPEC1A/99_UNDO.sql`（仅回退时执行）。
