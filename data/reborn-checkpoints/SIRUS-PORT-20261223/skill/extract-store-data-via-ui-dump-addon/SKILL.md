---
name: extract-store-data-via-ui-dump-addon
description: Export the full product list of a closed-source WoW 3.3.5 private-server client store (Sirus customization store) by scraping its UI from an in-game dump addon, then resolve every product to spell, creature display and model data from the client's own DBC/MPQ/cache files and compare it with our shop. Use before porting any store category (mounts, companions, hunter pet skins, back items, effects).
---

# 用界面抓取插件导出商城清单，再对照数据做移植统计

来源：`000Ascendupdate20261222` SIRUSDUMP1A V1–V6（V6 成功）、`Sirus商城全分类对比统计`。已验收范围：819 个商品导出、0 错误；对比表完成。**未验收**：Sirus 数据只在本机使用，不进公开仓库。

## 适用 / 不适用
适用：对方商店界面是客户端 Lua/XML、接口被隐藏（`C_CustomizationsStore` 对插件不可见）、服务端无从取得数据库。不适用：能拿到服务端 DB 或抓包协议时，直接读表更稳。

## 关键事实（别再重新踩）
1. 商店是全屏界面，没有聊天框，**不能靠斜杠命令**；改为“界面一出现就自动开跑”（检测 `CustomizationsStoreFrame` 可见且分类按钮已创建，等 3 秒），开始/结束用提示音。
2. 插件加载早于商店界面创建全局，`/ssd` 报“找不到全局”不是插件坏了；接口被隐藏时只能读界面按钮：每个商品按钮带 `itemID / spellID / productID / customizationID` 字段和文字。
3. 逐个点分类、子分类按钮，滚动 `RightPanel.ItemList/ModelList.Scroll` 采集，存到 `SavedVariables`（`WTF\Account\<账号>\SavedVariables\SirusStoreDump.lua`），事后用 Python 解析。
4. **WoW 5.1 Lua 不能跨 pcall 让出协程**：等待（`wait()`）放在 `pcall` 里会报 “attempt to yield across metamethod/C-call boundary”，商品列表会全空（V5 失败原因，V6 去掉 pcall 才成功）。
5. 客户端里聊天里的中文显示成 “?”，插件提示一律英文。

## 从商品到资源的解析链
- 商品 → `spellID`：坐骑（效果6、光环78）→ `MiscValue`(Spell.dbc 字段110) 是生物 entry → 用 `Cache\WDB\<locale>\creaturecache.wdb`（头 24 字节后解析）查 displayID；小宠物（效果28召唤）同理。
- 猎人宠物皮肤：dummy 光环法术，**displayID 直接写在 EffectMiscValue（字段110）**，不是生物 entry。
- 背部（翅膀/背包/杂项）：dummy 光环 + 视觉套件的附加模型（`SpellVisualKitModelAttach`）。
- 效果类：看法术的效果号：死亡=3(dummy)、出场=46(SPAWN)、炉石=5(传送，复制 8690，读条 10 秒，类别 1176，冷却 30 分钟）。
- 商品图标取**物品图标**（Item.dbc → ItemDisplayInfo 字段5），不是法术图标（死亡/出场类原版就共用一个图标）。
- Spell.dbc 取自客户端 MPQ（最高优先级补丁）而不是服务端 `dbc` 目录：后者可能落后（199211 只在客户端版里）。

## 对比统计
每个商品给 A（我们已有）/B（有模型缺皮肤）/C（缺模型）三档，输出 CSV（坐骑、小宠物、猎人宠物、背部与效果）+ 原始 JSON。参考结果：坐骑 251（31/116/104）、小宠物 117（22/12/83）、猎人宠物皮肤 137、背部 280（模型齐 250）。

## 验证清单
- 抓取 0 错误、分类商品数与界面一致。
- 抽样 10 个商品，从 spell 走到 display/model，路径能在 MPQ 找到。
- 对比表区分“已有”与“缺”，缺的列出 M2 路径。

## 反例
- 在 pcall 里等待；用聊天命令触发；把服务端 `dbc` 目录当最新；用法术图标当商店图标。

## 工具
`addon/`（SirusStoreDump V6 插件）、`tools/wdb.py`（creaturecache 解析）、`tools/ssd_an.py`（分析）。Tutor：[extract-store-data-via-ui-dump-addon](../../beascendtutor/extract-store-data-via-ui-dump-addon/TUTOR.md)。
