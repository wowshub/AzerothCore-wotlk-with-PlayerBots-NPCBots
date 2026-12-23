---
name: port-sirus-spell-visual-effects-to-wotlk
description: Port a closed-client store's spell visual effects (death, world-spawn, hearthstone) into our 3.3.5 client and server — DBC chain with remapped IDs, model/skin/texture extraction with renamed conflicting textures, stock sound ids, server hearthstone replacement, and a shop/collection category with GM pricing, icons and a preview button.
---

# 把 Sirus 的法术特效（死亡/出场/炉石）移植到我们的端

来源：`000Ascendupdate20261222` EFX1A V1/V2/V3、`20261223` EFX2A/EFX3A V1/V2。**用户验收**：特效画面（32 项 + 蝎子 199211 + 虚灵之门 75136）正确；收藏“外观形态”页里三个特效分类、GM 定价、预览按钮通过（用户原话“测试通过”）。**未验收**：EFX1A V3 音效（候选）、普通账号购买全流程。Sirus 的模型/贴图/DBC/图标只在本机，**不进公开仓库**。

## 数据链（Spell → 视觉）
`Spell.dbc`(SpellVisual 字段131/132) → `SpellVisual`(套件 1–6,14,15,22；区域套件 23–25 不带) → `SpellVisualKit`(特效 3–14、音效 15) → `SpellVisualEffectName`(模型路径) 以及 `SpellVisualKitModelAttach`。
- 底表取我们客户端生效的补丁（Patch-XA）；新行 ID：视觉三表用 `7,000,000 + Sirus ID`，避免冲突；法术保持 Sirus 原 ID（需核实在我方空闲）。
- 名称槽 136 起 + 标志位槽照抄 8690 的；中文名“炉石特效：…”。
- 服务端 Spell.dbc 与客户端**各自独立**（不可互换），只加法术行。
- 重跑构建前，把服务端表里本批 ID 的旧行先删掉（否则断言“已存在”）。

## 模型与贴图
- 需要的 M2：把效果名里的 `.mdx` 改 `.m2`，在我方 MPQ 找不到才提取；带上 `.skin`；外置 `.anim` 另行检查。
- **同名贴图内容不同**：不覆盖，复制为 `xxx_sir.blp`，并在 M2 贴图名表尾部追加新名（改 `ofs/len`），这是已验证的唯一安全做法。
- 区域套件（地面光圈等）这批没带。

## 音效
Sirus 套件的音效编号多是原版 SoundEntries，**逐个与我方比对**：25 个里 24 个文件名完全相同，只需把套件字段15原样保留；不同的（9060）保留我方原版。V1/V2 曾误清零（因此静音）。

## 炉石变体与自动触发（服务端 C++）
- 炉石变体=复制 8690（效果5传送）+ 读条10秒 + 类别1176。要让读条期间就显示变体特效，必须**从一开始就施放变体**：用 `OnPlayerCanCastItemUseSpell`，物品第一法术是 8690 且玩家选了变体时，自己 new `Spell`（带 `m_CastItem`、`InitExplicitTargets`、`CheckCast`）然后 `prepare`，返回 false。ALE 的 `ON_SPELL_CAST` 在读条结束后才触发，太晚。
- 死亡：`OnPlayerJustDied` 施放；出场：登录后延迟 2.5 秒施放（事件挂在玩家身上，随玩家销毁）。
- 选择存 `characters.character_reborn_effect(guid,kind,spell)`；C++ 在事件发生时读库，Lua 商店负责购买/归属/选择，两边只靠这张表。

## 商店与收藏界面
- `RebornShop.lua` 增加类型 6（特效）；归属表沿用 `character_reborn_unlock`；GM 免购使用；未设价默认 1 金币，GM 在收藏页价格条里设价。
- 收藏页（RebornLooks）复用“翅膀”机制：分类带 `kind=6, fam="1|2|3", dir="Effects"`，卡片图是 `Effects\<spell>.blp`（Sirus 商店图标=物品图标）。`RebornShop` 里 wear/preview 命令按 kind 分流。
- **预览按钮**：死亡/出场直接 `CastSpell(player,id,true)`；炉石变体 `CastSpell(...,false)` 开始读条，`RegisterEvent` 5 秒后 `InterruptSpell(1,false)`——不传送、不进冷却（Sirus 同样做法）。限制：战斗/死亡/骑乘不播，6 秒节流，炉石类需要炉石不在冷却。

## 验证清单
- `.cooldown` 后 `.cast <id>` 逐个看；炉石用物品；清 `Cache\WDB`。
- DBC 字段数与源表一致（Spell 234、SpellVisual 32、Kit 38、EffectName 7、Attach 10）。
- 面板 Lua 语法检查（lupa）；注意每个新分类 id 不与 100–102 冲突（103–105）。
- 普通账号买、选、恢复默认，GM 改价，另需实测。

## 反例 / 教训
- 误以为服务端 `dbc` 目录是最新的：199211 只在客户端 Spell.dbc。
- 以为 `/efx` 小面板就够：玩家要的是商店分类（购买+预览），小面板只是中间验证。
- 清零音效以为“编号不同”，其实多数相同。

## 工具
`tools/`：`dbclib.py`（DBC 读写）、`build_efx3.py`（构建，含音效保留）、`efx_models.py` / `efx_extract.py`（缺模型清单与提取）、`sir.py`（StormLib 访问 Sirus MPQ）。Tutor：[port-sirus-spell-visual-effects-to-wotlk](../../beascendtutor/port-sirus-spell-visual-effects-to-wotlk/TUTOR.md)。
