# HOUSEFIX9A V3：高版本房屋模型改放单独路径，原版世界和房屋各用各的（自带全部内容）

| 版本 | 内容 |
|---|---|
| V1 | 移出 25 个显示成方块的模型 |
| V2 | 移出全部 296 个盖住原版的文件（房屋里 16 件摆件变成原版外观） |
| V3（本包） | 在 V2 的基础上，把高版本模型放到单独路径 `World\rbhd\`，房屋改指向那里。装过 V1、V2 或都没装，直接装 V3 |

## 效果
- 原版世界：用原版模型和贴图（和 V2 一样，没有方块）。
- 房屋：109 个高版本模型保留高版本外观，包括以前显示成方块的那 25 个。
- 那 25 个以前出方块，是因为它们的高版本配套文件和一部分贴图（43 张）放在了拼写不同的文件夹里（`passivedoodads`，少了空格）。本包按单独路径放对了位置。

## 安装（顺序做）
1. 退出游戏。
2. 双击 `apply_v3.bat`，回车用默认客户端目录。它先检查全部条件，有一项不符就什么都不改。
   装过 V2 应看到：“移出盖住原版的文件 0 个，复制到单独路径 646 个，替换路径表 3 个”和“核对通过”。
3. 用 MPQ Editor 把 `01_导入Patch-XA_1个表` 里的 `DBFilesClient\GameObjectDisplayInfo.dbc` 导入 `Data\Patch-XA.mpq`，导完关掉 MPQ Editor。（只改了 16 行：服务端家具的模型路径。）
4. 服务端：把 `02_覆盖到服务端根目录_下次重启即可` 里的 `Data\dbc\GameObjectDisplayInfo.dbc` 覆盖过去，下次重启时生效。只是让两端的表保持一致，不急。无 SQL，无需编译。

脚本改的三个表文件：`Data\Patch-Housing.MPQ\DBFilesClient\ModelFilePath.db2`、`TextureFilePath.db2`、`Extensions\wxl-housing\server_catalog.tsv`。原件留在 `_housing_shadow_backup\_v3_original`。

## 游戏内测试
1. `.go xyz -8674.49 -183.76 91.76 0 4.24`：农舍里是原版椅子。
2. 房屋功能：放几件矮人床/书架/桌椅、德莱尼和达拉然家具，应是高版本外观，有贴图（不是纯白、纯黑或方块）。
3. 带金色 “S” 的服务端家具（下表）：卡片上仍有 “S”，“摆到我的地块”能摆出来，外观正常。以前摆过的同类家具也看一眼。
4. 以前出方块的椅子、棺材一类高版本摆件，在房屋里放一件。

服务端家具 16 件：10002 dr_table_medium_01、10003 ancient_d_bookshelf、10004 dalaran_bench01、10005 dalaran_table_01、10379 dwarvenbed01、10380 bookshelfdwarvenornate03、10381 bookshelfdwarvenornate04、10382 dwarvenbookshelflarge、10383 dwarvenhighendchair、10384 dwarventableaverage01、10385 dwarventableaverage03、10386 dwarventableornate02、10387 dwarventableornate07、10388 gnomebed01、10389 generalchairloend01、10390 undead_alchemy_table

## 撤销
1. 退出游戏。
2. 双击 `undo_v3.bat`（回到 V2 的状态：原版生效，没有方块）。
3. 把 `03_撤销用原表` 里客户端那份 `GameObjectDisplayInfo.dbc` 导回 Patch-XA，服务端同样放回。
4. 想连原版覆盖也恢复成最初状态，再运行 V2 包里的 `undo_models.bat`（方块会回来）。

## 以后会不会再冲突
- 本包处理的这批：装好后原版路径上不再有房屋文件，两边互不影响。
- **重新安装或更新房屋素材包会把原样带回来**：文件内容没变时重跑 `apply_v3.bat` 即可；素材包版本变了，脚本会拒绝改动，需要重新生成本包。
- **别的素材导入**：本包管不到。项目规则里已加一条“高版本素材不得占用原版路径”，并提供检查工具 `beascendtools/check_stock_override/check.bat`，导入素材后双击运行，应显示“没有发现问题”。
- 其他原因造成的方块（缺文件、缺显示数据）仍可能出现，和路径冲突无关。

## 已核对 / 未核对
- 已核对（临时目录）：安装、重复安装、撤销、再安装、没装过 V2 直接装、表文件被别处改过时拒绝改动。
- 已核对（按文件模拟读取）：109 个模型在单独路径上的配套文件和贴图都找得到，配套文件与模型吻合；原版路径上没有房屋文件。
- 已核对：两张路径表除改指向的行外与原表一致（模型表改 501 行，贴图表改 145 行）。
- 已核对：检查工具在当前客户端（装过 V2）结果为“没有发现问题”。
- **未核对：没有进游戏测试，没有在你的客户端上运行本包。** 房屋插件按单独路径读取模型是否一切正常，要以游戏内结果为准。

本包含高版本素材的路径表，只在本机使用，不要提交到公开仓库。
