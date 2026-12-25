---
name: fix-ported-mount-animation-footsteps-and-summon-sounds
description: Fix mounts ported from a closed client (Sirus) that slide instead of walking, fly without flapping, have no footsteps/roars, or play the horse neigh on summon — M2 alias-sequence data copy, flight-clip slots, CreatureSoundData footstep ids, per-spell SpellVisualKit summon sound. Use when imported mount models look right but animate or sound wrong.
---

# 移植坐骑：滑行 / 飞行不展翅 / 无脚步声 / 召唤声不对

来源：`000Ascendupdate20261224` BIGFIX1A V5–V17。**用户验收**：“v14 测试通过 都可以走啦”（走路）、“V16 有声音啦”（脚步声、召唤声）、“V17 差不多啦”（飞行展翅、上游坐骑召唤声、戈隆声音，基本通过）。提交 6a473a9572，tag `reborn-sirus-mounts-20261224`，检查点 `data/reborn-checkpoints/SIRUS-MOUNTS-20261224`。Sirus 模型/DBC/声音只在本机。

## 先用日志定位，不要猜（走了很多弯路）
排除过的无关项：.anim 缺失、碰撞、新 CMD 行、creature_model_info、召唤路径、法术/生物 ID、显示 ID > 2^20、.m2 与 .mdx 路径、物品表。真正原因在**模型文件本身**。
- 客户端日志：坐骑每 250ms 采样当前序列（CDXLOG1：CREATE/CHOOSE/WRITE/SAMPLE/FOOTFALL）。判据：WRITE 了序列 143 但 SAMPLE 从不切到 143 = 该序列放不出来。
- 对照法：同一显示分别指向“好用的模型”（MPACK 坐骑）和问题模型，一次只改一个变量（V8 三变量对照把问题锁到“生物 970007 的外观”）。

## 根因 1：序列标志位为 0（走路 / 飞行）
M2 序列记录（64 字节：id u16、var u16、长度、速度、标志@12、…、nextVar i16@60、aliasNext u16@62）。标志 0x20 = 数据内嵌；没有 0x20 又没有外部 .anim 的序列**客户端放不出来**。
- 坐骑跑动客户端选 143（再有 187）；Sirus 模型这两个序列标志 0 → 模型停在站立 = “滑行”。
- 飞行：客户端自带的飞行动作梯子（Unit_C.cpp：kLevelLadder 1532…234、364、556、558、233、560 → 最后才是 Run=5；悬停 548/549/618/229/193…）只看**模型里有没有这个 id**，不看能否播放。Sirus 模型带着 558/234/193 等但标志 0 → 选中放不出来 → 翅膀闭合 / 走路姿势飞。
- **只把标志改成 0x20 会变形**（V12：数据是占位垃圾）。正确做法（V13/V14/V17）：把同模型里有效序列的“记录 + 每个骨骼 translation/rotation/scale 轨道 + 颜色/透明/贴图动画/事件轨道的第 sequence 项”复制过来：
  - 143/187 ← 跑步(5)；
  - 飞行移动类（见 tools/fly1.py 的 MOVE 集合）← 游泳(42，展翅)；悬停类（STAT 集合）← 游泳待机(41)。
  - 轨道头偏移：骨骼 0x2C(每项 88B，轨道在 +16/+36/+56)；颜色 0x48(40B)；透明 0x58(20B)；贴图动画 0x60(60B)；事件 0x100(36B，时间戳轨道在 +24)。全局序列(gs≠-1)的轨道跳过。复制后把目标记录 nextVar=-1、aliasNext=自身序号。
  - 模型一个飞行梯子 id 都没带：占用一个**标志为 0 且不在保护集合的空槽**，改 id 为 234（FlyRun）再复制。没有空槽的模型跳过（火箭）。
- 工具：`tools/fix14.py`（143/187 ← 5）、`tools/v17.py` 的 `flyfix`/`cpseq`。输出放进 Patch-ZD 覆盖同路径模型；撤销包带原模型。

## 根因 2：脚步声编号被清零 / 声音表缺行
脚步声不走 SoundEntries：`CreatureSoundData` 第 9 列 = CreatureFootstepID，键到 `FootstepTerrainLookup`(ID, CreatureFootstepID, TerrainSoundID, SoundID, SoundIDSplash)；其余列才是 SoundEntries 引用。
- 移植 CSD 行（新 ID = 9,500,000 + 原 ID，音效 = 9,600,000 + 原 SE ID，脚步表行 = 9,700,000 + 原 ID）时第 9 列不能清零，且对应脚步表行/音效/文件要一起带。V4 曾清零 51 行 → V16 补回。
- CMD 行（CreatureModelData 第 13 列 SoundID）指向**我们表里不存在的 CSD**（如原版 8296 的 4732）= 没有脚步和吼叫：改指移植后的 CSD（9,500,000+原 ID）。
- 机械类本来没有声音数据：保持无声，别借用别的生物。

## 根因 3：召唤是马叫
召唤声在 Spell(第131列 SpellVisual) → SpellVisual(第2列 套件) → SpellVisualKit(第15列 SoundEntries)。批量套用了马/飞行模板视觉，所以全是马叫。
- 每只坐骑**新建一条 SpellVisual + 一个 SpellVisualKit**（复制模板套件，只改第15列），再把法术第131列指过去；不要改共享模板。
- Sirus 坐骑：取 Sirus 自己的套件声音；上游（MPACK）坐骑：取该模型 CSD 的吼叫(10)→警戒(13)→闲置(14)→受伤(3) 的第一个非 0；都没有则无声。服务端 Spell.dbc 不用改（视觉只在客户端）。
- 外观 ID：服务端 `Data\dbc\CreatureDisplayInfo.dbc` 缺行时服务端会丢弃 creature_template_model 里的显示（V9→V10）。

## 其它小坑
- Sirus 的 `_sir` 渲染异常的模型（伊切罗之魂白多边形）：CMD 路径改回我们自己的原模型。
- item_template：Material 4294967295 超出 int 范围写 -1；显式列 INSERT，不依赖模板行。
- 客户端日志写文件用 fopen/fflush（Blizzard::Log::Printf 不落盘）。
- 构建对用户可见的改动：包要自包含(V17 含 V15/V16)，撤销包放原 dbc/原模型。

## 验证清单
- 随机 5 只坐骑：走、跑、转向有动作；起飞、悬停、前进、俯冲翅膀在扇动。
- 草地/泥地/沙地脚步声；上游坐骑召唤声不是马叫；机械类无声可接受。
- 对照“用户原话”记录验收范围，未逐只验证的不外推（8 个占槽模型、70 只无声上游坐骑、火箭）。
