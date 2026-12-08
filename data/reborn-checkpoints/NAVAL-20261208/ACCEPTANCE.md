# 海战与新船(BOAT6A / BOAT7A / SEAMAP1A / NAVAL1A～2I / TURN1A，2026-12-08)

接在 `BOAT-20261208` 之后。本次提交是**当前累计状态的归档**，其中多项尚未实机确认，所以不打 tag、不发 Release。

## 内容
- 新船 24 艘(BOAT7A)、大船镜头拉远(BOAT6A，仅 DBC)、试验海域的 M 地图与小地图、返航航标(SEAMAP1A)。
- 海战(`RebornNaval.h`、`RebornNavalCombat.h`)：鼠标点地开炮、不追踪；按船型区分射程、血量、护甲、伤害、速度；
  金币升级船炮和船体；海战界面 `Naval.lua`；AI 海盗船与岛上首领的还击；落点圈与来袭炮弹。
- 按船型限制转向速度(TURN1A，仅 Vehicle.dbc)。

## 验收状态(按用户实机反馈)
| 项目 | 状态 |
| --- | --- |
| 固定落点炮击、大小船差异、海战界面(NAVAL2B) | 基本通过(“现在效果挺好的”) |
| 超出射程提示(NAVAL2C) | 已看到提示 |
| 敌方来袭炮弹和文字提示(NAVAL2G) | 已看到 |
| 红圈、黄圈清晰可见(NAVAL2H) | 未确认 |
| 敌方圈按开炮者大小缩小(NAVAL2I) | 未编译、未实机 |
| 首领固守不脱战回血(NAVAL2F)、按船型转向(TURN1A) | 未确认 |
| 24 艘新船、大船镜头、海域地图与航标 | 本记录中没有逐项确认 |

## 已知问题
- 打首领时船曾消失又出现，原因未知；已加 `mod-reborn-boat:` 日志。
- 船与船之间没有碰撞体积(用户接受穿过)。

## SQL(手动按文件名顺序执行)
`data/customfixsql/world/reborn-boat/20261208_01`～`07`，`data/customfixsql/characters/reborn-boat/20261208_01`。
`03_naval_combat.sql` 里挪动首领位置的语句依赖练习海岛内容，那部分未入库。

## git 之外的依赖
客户端补丁与服务端 dbc、地图、模型贴图见 `binary_manifest.sha256`(含高版本素材，不入库)。
共享表(GameObjectDisplayInfo、Vehicle 等)之后还有别的功能在改，不能用旧包整表覆盖当前文件。

## 未入库
练习海岛怪物/任务/宝箱及移除宝箱(NOCHEST1A)；第三方掉落光柱模块(LOOTBEAM1A，GPL-3.0，仅本地使用)。
