# WINGPACK-20261222：翅膀/背包/螳螂人背部武器 验收记录

日期 2026-12-22。基线提交 aa2103c1f8（wowshub/threemodelcardpro）。客户端源码对比基线：稳定版 DECALVK1A（Wow64-75026b47）。

## 本次提交的范围与用户实测原话
| 内容 | 阶段 | 用户原话 / 结果 |
|---|---|---|
| 猴人(112)变形崩溃：死模型守卫 + 翅膀按种族骨骼适配 | SCENENULL1D V1-V5 | "猴子 也通过了 兽人也是对的 猴子现在没有再崩溃了"；巫妖女性 "我装上V5测试巫妖女性 可以了" |
| Drakkin、巫妖女性翅膀看不见（attachedEffectScale=0） | WINGFX1B（DBC，不入库，见哈希） | "DRAGKKIN是对的" |
| 背包穿上走路卡死：M2动作哈希探测加步数上限 | BPHANG1A V1 | "我装上了，测试背包走路 和翅膀可以共存了" |
| 翅膀与背包共存（服务端按类别各自一件） | BACKPACK1B V2 | 同一角色翅膀+背包同时可见，走路正常 |
| 螳螂人双手剑/斧/锤/法杖挂点 | MTSHEATH1B V3 | "B档最合适，法杖和剑都贴背了 可以了" |
| 螳螂人箭袋隐藏 | MTSHEATH1B V1 | 随包安装；用户未单独确认 |

## 不在本次提交里
- BACKPACK1C（放开猴人/螳螂人穿背包；索瑞森行囊、Quirk Luster、Cavalry Alt 归类）：已出包，**用户尚未回报测试结果**。本提交的服务端 Lua 用已验收的 1B V2 版本。
- Fortnite来源的101个背包模型/贴图/缩略图/法术数据：不入公开仓库，只在本地补丁包。
- TGENTRY1A（天赋参考按钮）已验收，但已部署的 UI.lua 含有尚未入库的其他导航改动，单独提交会引用不存在的模块，故只在 HASHES.txt 登记哈希。
- RIDE1A V2（飞行训练师种族掩码，DBC二进制）已验收，二进制不入库。
- SHOP1A、LOOKS1A 等更早的未入库批次：本提交不涉及。
- 手机版 CoA64.exe：见手机同步记录，不在本提交内。

## 文件
- client_wow64_wingfit_m2seq_quiver.patch：Effect_C / M2Model / World / Map / CharacterComponent，对比稳定版 75026b47，忽略换行符差异，335行。
- server/lua_scripts：RebornShop.lua、RebornWingGuard.lua（1B V2）。
- client_addons/RebornLooks：RebornLooks.lua（1B V2）、WingData.lua（WING1A V3），不含背包数据。
- HASHES.txt：exe、mantid.m2、UI.lua 与以上文件的 SHA256。
- skill/：新技能与教程副本。

## 边界
未验收：亡灵/半人马翅膀；猴人/螳螂人穿背包；Mockingbird/Stamina 外观（原模型贴图本来如此，非损坏）；螳螂人女性/其他种族武器挂点；多个背包并排换穿的全部组合。
