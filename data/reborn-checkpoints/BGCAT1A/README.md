# BGCAT1A：战场分类总览侧栏（客户端插件 RebornBGCatalog）

2026-12-06，Claude。原生战场窗口右侧的资料片分类侧栏：本服已有战场为白色、可点击选中；未移植为灰色、不可选。只显示，不改原生排队、服务端或 DBC。

## 验收范围（用户原话："窗口拖不动 就这样吧 总体效果达到了 已经很棒了"）
- 通过：侧栏显示、分类折叠/滚动、白色(已移植)/灰色(未移植)区分、点击条目选中（V2 修复后）。
- **未通过**：拖动原生窗口(V3 的 PVPParentFrame 拖动)在游戏里不生效，代码保留但视为无效，未修。
- 清单来源：1.x–11.x 来自 warcraft.wiki.gg「List of battlegrounds」(2026-12-06)；阿什兰归 6.x、战歌/阿拉希/奥山归 1.x 为常识未逐项核对；8/9/10/12.x 暂无。
- **飞升(CoA)与乌龟服：没有可靠的新增战场清单**，只有“待核对”占位。

## 约定
以后每移植一个战场：在 `Data.lua` 对应资料片条目填 `bg = <BattlemasterList id>`，客户端有该战场行时自动显示白色。
## 撤销
删除 `Interface/AddOns/RebornBGCatalog`（及可选的 SavedVariables RebornBGCatalog.lua）。
