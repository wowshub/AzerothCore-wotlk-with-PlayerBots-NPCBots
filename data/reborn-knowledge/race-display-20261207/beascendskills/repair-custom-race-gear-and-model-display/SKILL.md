---
name: repair-custom-race-gear-and-model-display
description: Diagnose and fix display defects on custom races and creatures in the 3.3.5 client - armor missing on part of the body or only for some classes, horizontal stripes on robes and pants, black legs or white glowing edges on retail-converted models, wings or other translucent parts missing, fix delivered but nothing changed in game, order-dependent appearance. Use before editing any race model, skin, clothing shell or Esteria catalog. Distilled from fixes the user accepted on 2026-12-07.
---

# 自定义种族/生物的装备与模型显示修复

## 先做这四步，再动手

1. **反查生效模型**：客户端生效的 ChrRaces → CreatureDisplayInfo → CreatureModelData 得到模型路径，再逐个 MPQ（含文件夹补丁）找哪个补丁提供它。不能凭记忆或旧记录（反例：软泥 V1 改了没人读的副本）。
2. **离线复现现状**：按当前文件把模型画出来，和用户截图对得上，才算找到原因。对不上就继续查，不出包。
3. **用客户端自己的数据**：贴图、ItemDisplayInfo、目录表都从客户端生效版本取；服务端 DBC 和他人配套表可能不同。
4. **一份文件有几个读者，就按每个读者的校验代码各验一遍**。

## 症状对照

| 症状 | 查什么 | 已验证的修法 |
|---|---|---|
| 裙/裤/靴是一道道横条纹 | 该部件顶点的横向 UV 是否整段为常数（1.0） | 按部件几何重算 u = 0.5 + 0.5×|绕轴角|/π，只改 u（`scripts/slime_flat_u.py`） |
| 只有部分职业缺胸甲/腿甲 | 按装备编号开关外壳的目录表（`Esteria\*Coverage.bin`）是否和本客户端编号一致 | 按客户端 ItemDisplayInfo + 实际物品编号重新生成（`scripts/coverage_drakonid.py`、`coverage_saberon.py`） |
| 黑腿、手臂白边、装备看不见 | 每个 skin 分区有几个批次（正常 1~2，异常 27） | 只保留基础层（`scripts/sureki_batches.py`），M2 不动 |
| 翅膀/羽饰等半透明部件缺失或飘在别处 | 缺的是否正好是混合模式 2 的部件；贴图透明度是否接近二值 | 改为透明度裁切（模式 1）；低于 1 的不透明度轨道要一起调到 1，否则整片被裁掉（`scripts/moth_alphakey.py`） |
| 身体装备完全不显示，只有手脚 | 衣服壳是否漏了身体分区（身体不一定是 geoset 0） | 从真正的身体分区重建壳（赫猿：geoset 3101） |
| 手臂/胸口纹路粗糙、整块被糊 | 壳的 UV 是否缺某个标准分区（大量顶点被压到边界） | 按标准 512 分区重新展开（无面者） |
| 按 X 没有坐下 | 动作 96/97/98 是否只是站立的复制 | 新做三段动作；身体下沉按 w² 权重避免脚穿地（无面者） |
| 想让发光色独立切换 | 模型是否画了对应贴图槽 | 光改数据表无效：还需 skin 批次和客户端绑定代码（无面者，属 EXE 改动） |

## 标准 512 装备分区（u0–1, v0–1）

ArmUpper u0–.5 v0–.25；ArmLower v.25–.5；Hand v.5–.625；TorsoUpper u.5–1 v0–.25；TorsoLower v.25–.375；LegUpper v.375–.625；LegLower v.625–.875；Foot v.875–1。左右镜像：u 取“离正面的角度/π”。

## 改装备目录表前

- 龙人读取代码要求掩码 <256；沙伯龙要求 <128（没有脚部外壳），**任何一行违规整表清空**。条数上限都是 65536。
- 新增装备后龙人/沙伯龙缺一块：重新生成。

## 移植模型的批次检查

先数批次，再猜原因。多余层里不透明的会盖掉身体皮肤和装备，相加混合的会叠成白光。删层前确认身体皮肤槽删层后是否会被画上装备，并离线看画上去是否合理（苏雷基合理；排布不兼容时改用 [叠加层方法](../overlay-armor-on-nonstandard-uv-race-models/SKILL.md)）。

## 工具备忘

- `scripts/hzr.py`：读 M2/skin、算骨骼姿势、软件渲染。
- 调色板 BLP 用 PIL 可能读出空图，需自行解码。
- pympq 只读打开；一次打开很多包可能在退出时崩溃，按包分子进程。
- `scripts/` 里的脚本是当次实用脚本，含本机路径，复用时改输入。

## 仍未解决

龙人/沙伯龙还有第二层独立衣服壳，是否出现与点击顺序有关，原因未查清（怀疑按实时顶点数认模型）。目录表修好后兜底层常显，用户确认现象解决。巨蛾半透明部件被画错的引擎原因同样未查。

验收与反例见 [acceptance-20261207](references/acceptance-20261207.md)。
