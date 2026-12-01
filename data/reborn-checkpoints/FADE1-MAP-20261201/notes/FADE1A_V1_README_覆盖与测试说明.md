# FADE1A V1：消逝群岛(地图 907)——地图阶段

状态：**候选**，只做过离线检查，**实机未测**。本阶段只有地图、世界地图、小地图、音乐和服务端地面数据，**岛上没有怪物、NPC、任务**(只放了 6 个灵魂医者)。

## 内容
| 部分 | 内容 |
|---|---|
| 地图 | 156 个地块，区域名 34 个(中文)，编号 16200–16233 |
| 素材 | 3672 个客户端文件，约 1.2 GB |
| 世界地图 | CoA 没有这张原图，按原版羊皮纸风格自绘(见 `预览_世界地图.png`) |
| 画面处理 | 14 个建筑的遮挡体块已归零(避免转视角时场景消失) |
| 服务端 | 高度 156、寻路 157、碰撞 1140 个新文件；复活点和灵魂医者各 6 处 |

来源：本机 `coa新地图/fading-island` 社区补丁(地块和大部分素材)和 CoA 客户端(其余)。素材只在本机使用，不进公开仓库。

## 安装
1. 停 worldserver；关客户端和**所有 MPQ 编辑器**。
2. 把 `01` 里的**所有文件夹**导入 `Data/Patch-ZC.mpq`(根目录，覆盖同名)。文件多、体积大，等编辑器做完再保存关闭。
3. `02` 里的 `DBFilesClient` 导入 `Data/Patch-X.mpq`(13 个表)。
4. `03` 里的 `DBFilesClient` 导入 `Data/Patch-XA.mpq`(1 个表：声音)。
5. `04` 里的 `Data` 覆盖到服务端根目录。
6. world 库执行 `05_服务端_SQL/01_world_fade1a_v1.sql`。开头两项检查应为 OK；最后一行应为 **6、6、6、10**。
7. 删客户端 `Cache`，启动服务端和客户端。

导入前请核对下面哈希表的“输入”(SHA256 前 16 位)；不一致就先别导入，告诉我。

## 测试(GM 号)
|命令|地点|
|---|---|
|`.tele FadingIsland`|霉运港(地精港口，建议从这里开始)|
|`.tele FadingConcord`|协和码头|
|`.tele FadingFastfuse`|速燃公司|
|`.tele FadingFavorTown`|恩惠镇|
|`.tele FadingDuskglen`|暮谷森林|
|`.tele FadingBurrow`|暗烛大地穴(狗头人)|
|`.tele FadingEyirhold`|艾尔霍尔德(维库高地)|
|`.tele FadingPilgrims`|朝圣者湾|
|`.tele FadingSalthillyen`|旧萨尔提连(纳迦)|
|`.tele FadingPeak`|雪山顶(和岛上其他地方走不通，用来俯瞰)|

| 看什么 | 应看到 |
|---|---|
| 进图 | 出现消逝群岛加载图，不崩溃，地名显示正确 |
| M 地图 | 羊皮纸世界地图，人物箭头位置对得上 |
| 小地图 | 有地形图 |
| 到处走、飞(`.gm fly on`) | 地面不掉落；不出现整片场景消失 |
| `.die` 后释放灵魂 | 到最近的复活点，旁边有灵魂医者 |

请重点告诉我：**哪个地方有绿色/紫色方块、纯色贴图、悬空物件、看穿或掉下去**，发 `.gps` 的结果；再看光照天色和音乐是否正常。

## 已知情况
- 有 37 个模型和 135 张贴图哪里都没有：模型用看不见的占位(那些位置是空的)，贴图用土色或纯色代替。
- 客户端里原本就有的同名模型贴图保持我们的版本，个别景物可能和 CoA 里略有不同。
- 社区包的两艘船和电梯需要改核心，本包没做。
- 区域等级(探索经验)是我定的设计值；怪物、任务、出生点是下一阶段。新种族出生点归 Codex。

## 撤销
`06_撤销`：表和小地图清单导回原补丁，按清单删除 `Patch-ZC` 和服务端的新文件，服务端表覆盖回去，执行撤销 SQL。

## 本阶段占用的编号
地图 907；区域 16200–16233；探索位 3739–3804；WorldMapArea 2065/2066；WorldMapContinent 22；MapDifficulty 9345；加载图 1017；灯光 10148–10152、参数 10022–10025；区域音乐 2527–2545、开场 5001；声音 214490–214509；复活点 190700–190705。

## 哈希
|文件|输入|输出|
|---|---|---|
|客户端 ZC textures/Minimap/md5translate.trs|e4e66de2ac7c7ab1|ffc6be085082d579|
|客户端 X AreaTable.dbc|8e0cf06e4a905d15|d3a44c180a4687a3|
|客户端 X Light.dbc|060e47d26576722f|20ab7b60e76e806d|
|客户端 X LightFloatBand.dbc|8ab5939109385b97|03985bd308b73ff6|
|客户端 X LightIntBand.dbc|f791d6ad094d9b41|9266841ca3d7d903|
|客户端 X LightParams.dbc|cc40b76fe8644ec0|b85f99a690f72eb2|
|客户端 X LightSkybox.dbc|0819e1c14a9c034f|fac8a4024b6a6020|
|客户端 X LoadingScreens.dbc|0c392f27b8327837|4b5ec0c88fdba521|
|客户端 X Map.dbc|c30f5b41f5e29498|46cf007589249a8c|
|客户端 X MapDifficulty.dbc|e0f39bd048aaf168|f987586a20830e19|
|客户端 XA SoundEntries.dbc|77c7cdb59e16c275|41c743968f250e34|
|客户端 X WorldMapArea.dbc|9b89cfb9cab6004b|55aef6ddbed43c64|
|客户端 X WorldMapContinent.dbc|81d44ec5f3405b09|aa9ec7682bc28ffc|
|客户端 X ZoneIntroMusicTable.dbc|930ba5f923bf201a|a9996d02b3111b4d|
|客户端 X ZoneMusic.dbc|0aeff40cc80c3b63|796bc0c5d269f7fb|
|服务端 Data/dbc/AreaTable.dbc|e17ab7fd14687179|4b15925bb820761f|
|服务端 Data/dbc/LoadingScreens.dbc|6470382e641b700e|c3fd41dba9146f09|
|服务端 Data/dbc/Map.dbc|2e6ee79041338538|d26fc56c530a5904|
|服务端 Data/dbc/MapDifficulty.dbc|c088e328b6f80b44|8e62f7fa80611ed5|
|服务端 Data/dbc/WorldMapArea.dbc|d42d129c899c12b2|af8d45ee0af91334|
