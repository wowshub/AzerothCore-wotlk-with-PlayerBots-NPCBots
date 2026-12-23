---
name: build-ezcollections-set-browser
description: Fill the ezCollections wardrobe "Sets" tab from our own item_template/ItemSet.dbc data on the server side (Lua), with class tags, tier labels and PvP flags, including the packed list protocol, search types, and cache version.
---

# 给 ezCollections 外观窗口的“套装”页灌数据

来源：`000Ascendupdate20261222` EZSET1A V1。**用户验收**：套装页显示 475/475 套，带职业/阶级/PvP 标签。未做：时装套装分类（阶段2）、Sirus 独有套装、缺失 355 件物品（阶段3）。

## 数据与协议
- 服务端 `lua_scripts\ezCollectionsServer.lua` 在 `init();` 后追加块：`EnsureSets()` 延迟读取全局 `EzSetData`（由 `ezCollectionsDataSets.lua` 提供），**只保留在 `Transmogrify:GetItemStore()` 里的物品**，打包成字符串 `id=name,classMask,flags,label,description,parent,expansion,patch,order,items...`。
- 字段编码：`:`→`\1`，`,`→`\2`。`LIST:DATA:SETS:` 分包 ≤200 字节，最后一包以 `END` 结尾。
- flags：2 收集后才显示、4 联盟、8 部落、0x10 PvP、0x2000布甲/0x4000皮甲/0x8000锁甲/0x10000板甲/0x20000杂项、0x1000 wowhead、0x80000 商店。
- 搜索类型：`BASE_SETS=2`、`USABLE_SETS=3`，回复 `TRANSMOGRIFY:SEARCH:<type>:<token>:OK:<n>`，再发 `...:RESULTS:` 列表（可用套装的元素是 `"setid,item,item"` 字符串）。
- 客户端只在 `CACHEVERSION` 变化时重取，改数据后必须递增（`ezCollectionSetting.lua` 4→5）。

## 生成套装数据
- 套装来自 `ItemSet.dbc` + `item_template.itemset`；职业靠**套装加成法术的 `SpellFamilyName`**判断（3法 4战 5术 6牧 7德 8贼 9猎 10骑 11萨 15DK），个别手动覆盖；阶级按套装 ID 段/物品等级贴 T0–T10；PvP 按荣誉等级/名称。
- 已知边界：T4/T5 靠物品等级 125 切分；无阵营旗标；无“主件”标志。

## 验证
`/reload` 后打开外观→套装页：总数与服务端一致；筛选职业/PvP；点一套能预览；`.reload` Lua 无报错。Lua 只在启动读取，改了要重启。

## 反例
- 直接把全部套装物品发给客户端：不在物品库的物品会让页面残缺，先过滤。
- 忘记递增 CACHEVERSION，导致客户端一直用旧空表。

工具 `tools/s1.py…s4.py` 是生成脚本（读 DBC/DB 输出 `ezCollectionsDataSets.lua`）。Tutor：[build-ezcollections-set-browser](../../beascendtutor/build-ezcollections-set-browser/TUTOR.md)。
