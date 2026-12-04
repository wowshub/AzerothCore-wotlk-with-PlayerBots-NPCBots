# 验收记录：HOUSEFIX9A V3 与 THROW1A V1（2026-12-04）

用户原话（2026-12-04）：“房屋和投掷都测试通过 了”。此前同日用户确认 V2 步骤解决了农舍两把椅子的方块。

## 范围
| 项目 | 内容 | 状态 |
|---|---|---|
| HOUSEFIX9A V3 | 房屋素材里与原版同路径的 296 个文件移出；高版本副本放到 World/rbhd；两张路径表、server_catalog.tsv、16 行 GameObjectDisplayInfo 改指向 | 用户基本通过 |
| THROW1A V1 | SpellVisual 13222 的飞行物由 -1(引用武器)改为效果 3346(固定飞斧)；影响 57755、64382、65940、70309 | 用户基本通过 |
| check_stock_override | 检查补丁是否占用原版模型路径的只读工具 | 离线运行通过 |

未逐项确认：16 件服务端家具逐件、全部 109 个高版本模型逐个、素材包更新后重装、4 个投掷法术逐个。
投掷方块的根本原因(本客户端为何画不出引用武器的飞行物)未查明，本修复是绕开。

## 资源(不进公开仓库，不作附件)
路径表、DBC 属于游戏素材数据，只保存在本机当日包目录。仓库只有脚本、清单和哈希。

| 文件 | SHA256 |
|---|---|
| HOUSEFIX9A V3 files/ModelFilePath.db2 | e7bcf3404256bbbcf69abef81a8850ae0ecb6394e2b5f14ca04fb394b2eb23d2 |
| HOUSEFIX9A V3 files/TextureFilePath.db2 | a96e1f0cf13b40e9f157b9f409ce0d62192d34de6c0eae1f28ecf9267184696f |
| HOUSEFIX9A V3 files/server_catalog.tsv | 736f545f246015c3560754258f00b47cddf4a0cdaaeb6d3ba16d7dc20dbd28ed |
| HOUSEFIX9A V3 Patch-XA GameObjectDisplayInfo.dbc | c8c956132dc18b53c08923f3eeaf28f9ffd3d549d09a8ef55276ed190a7a0a29 |
| HOUSEFIX9A V3 服务端 GameObjectDisplayInfo.dbc | c8c956132dc18b53c08923f3eeaf28f9ffd3d549d09a8ef55276ed190a7a0a29 |
| THROW1A V1 Patch-XA SpellVisual.dbc | 5b0fdec8cea109df4b20dce1548c4b2d7c04ded5bee1118b60ac6864711d5f6e |

## 安装顺序
HOUSEFIX9A V3：退出游戏 → apply_v3(需要同目录的 files/，在本机包里) → 导入 Patch-XA 表 → 服务端表下次重启覆盖。
THROW1A V1：退出游戏 → 导入 Patch-XA 的 SpellVisual.dbc。
无 SQL，无源码编译。
