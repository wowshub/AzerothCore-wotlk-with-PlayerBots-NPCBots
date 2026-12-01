---
name: port-retail-cinematic-to-wotlk
description: 把零售(12.x)的过场动画(Movie，如船失事影片)搬到 3.3.5 客户端并由剧情触发播放：按 Movie ID 找视频/音频文件(多版本逐个试)、从本地零售提取、抽帧核对、转成本客户端能播的 AVI(DIVX 1024x576)、导入 MPQ、客户端插件按路径播放、服务端 Lua 触发/ESC 跳过/播完传送。遇到“过场读不出、黑屏、不播放、按编号触发没画面、要给任务加动画”时先读。
---

# 零售过场动画移植到 3.3.5(流放者之岛两部船失事影片实战)

## 证据状态(先读)
| 内容 | 状态 |
|---|---|
| 部落影片(Movie 931)：提取、转码、插件按路径播放、播完到海滩 | 用户实机通过(2026-11-23，SHIP2C 起) |
| 联盟影片(Movie 895，版本 3260358)：同一流程 | 用户实机通过(2026-11-25，ALLY1A V3，"好棒 搞定了") |
| `references/make_cinematic.py` | 离线运行 895，输出与通过的文件逐字节一致 |
| ESC/空格跳过后立即传送(SHIP2D V2 私聊通道) | 已装使用，用户没有单独确认，按候选 |
| 服务端按 Movie.dbc 编号触发(SendMovieStart) | **反例**：本客户端不出画面 |
| XVID 标记 1280x720 的转码 | 没有单独验证过(当时同时用的是编号触发，两个变量混在一起)；不要用它 |

## 流程
1. **找编号**：任务脚本/参考服务端源码里找 Movie ID(部落船 931、联盟船 895)。
2. **找文件**：wago.tools 导出 `Movie.csv`(AudioFileDataID)与 `MovieVariation.csv`(MovieID → 多个 FileDataID)。请求里只带表名，不带项目信息。
3. **全部版本都试**：本机零售不一定下载了每个版本。`CascLib error 2`=本地没有；`1392`=缺数据或密钥。895 的 3260362、3260359 读不出，3260358 可读——**只试一个就下“读不出”的结论是错的**(本项目犯过，联盟影片因此晚做了几天)。
4. **提取**：`RetailAssetProbe.exe probe.ini --extract-batch 清单 输出目录`，清单每行 `retail/<FDID>.avi` 或 `.mp3`；probe.ini 用 `mode=local` 指向本地零售(只保留 mode/path/product/region/build/locale/aliases，多余键会报错)。原始是 VP9 视频 + MP3。
5. **核对内容**：抽帧拼图看一眼(阵营、船、时长对不对)。
6. **转码**(通过的参数)：
```
ffmpeg -i 视频.avi -i 声音.mp3 -map 0:v:0 -map 1:a:0 -c:v mpeg4 -vtag DIVX -bf 0 -g 30 -q:v 4 -vf "scale=1024:576,setsar=1" -r 30 -c:a libmp3lame -b:a 128k -ar 44100 -ac 2 -shortest 名字.avi
```
一步到位：`python references/make_cinematic.py 895 ExilesReachAllianceCrash --work 工作目录`。
7. **放进客户端**：MPQ 内路径 `Interface\Cinematics\名字.avi`(本项目 Patch-ZC)，**导入时选不压缩**；用新文件名，不覆盖别的影片；导入前关游戏和 MPQ 编辑器并备份。
8. **播放(客户端插件 RebornShipMovie)**：收到 `CHAT_MSG_ADDON` 前缀 `RBSHIP`、内容 `MOVIE|路径(不带扩展名)` 后调用 `MovieFrame_PlayMovie(MovieFrame, 路径, 100)`；`MovieFrame:HookScript("OnHide")` 里回发 `SendAddonMessage("RBSHIP","DONE","WHISPER",UnitName("player"))`；播不了时也回发，别让玩家干等。插件是通用的，**新影片只换服务端发的路径，不用改插件**。
9. **触发(服务端 Lua)**：`player:SendAddonMessage("RBSHIP","MOVIE|"..路径,7,player)`；`RegisterServerEvent(30, …)` 收 DONE；另设 `movieSeconds ≥ 影片时长` 的定时器兜底；用“按玩家的 done 标志”保证传送只执行一次；下线清状态。时间线样例见 `Ally1A.lua` / `ShipCrash.lua`：风暴 → 喊话 → 约 7 秒后播片 → 播完传送 → 倒地起身。
10. **测试**：GM 命令单独触发(`.shipcrash` / `.allycrash`)，再走完整任务链。

## 已知坑
- 插件消息(LANG_ADDON)只能走 队伍/团队/公会/战场/私聊，走 SAY 会被服务端丢弃。
- 本客户端 MPQ 里没有原版过场，`MovieFrame_PlayMovie(MovieFrame,1)` 播不了是正常的，不代表播放功能坏了。
- Lua 只在服务端启动(或 reload)时读取；改完没重启会以为没生效。
- 多个脚本监听同一个 `RBSHIP|DONE` 时，只处理自己状态表里的玩家。
- 影片、插件、Lua 三样缺一都表现为“没动画”：先查影片是否真在 MPQ 且未压缩，再看插件是否启用，最后看服务端控制台。
- 改了影片要完全退出客户端再进。

## 交付
按项目规则出 `claudefix_..._V<N>` 包：`导入Patch-ZC` 目录(写明不压缩与目标路径)、Lua、README(步骤/撤销/未测)、SHA256。共享 MPQ 只新增路径并登记协作说明。

## 参考
- `references/make_cinematic.py`
- 技能：port-retail-quest-chain-to-wotlk、find-and-extract-retail-resources-for-wotlk
- 来源包：`000Ascendupdate20261121` 的 SHIP2A V1–V3、`20261123` 的 SHIP2C/2D、`20261125` 的 ALLY1A V1–V3
