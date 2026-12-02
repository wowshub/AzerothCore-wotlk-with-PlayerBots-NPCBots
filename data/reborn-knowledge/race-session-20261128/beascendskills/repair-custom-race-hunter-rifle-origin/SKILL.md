---
name: repair-custom-race-hunter-rifle-origin
description: Diagnose and repair WoW64 custom-race Hunter guns or crossbows whose held weapon or projectile appears on the wrong hand. Use when an in-game shot still starts from the left after a client-only muzzle fix.
---

# 自定义种族猎人枪口与出弹点

以**实际装备的物品 ID**核实服务端 `item_template` 的 `class`、`subclass`、`InventoryType`，并记录种族、职业和胜出的 M2/MPQ。把持枪手、动画事件和飞行弹体起点作为三条独立链检查；一条正确不能证明另外两条正确。

1. 在人物模型 M2 中检查 attachment 1/2（左右手）、36（枪口）、对应 lookup、骨骼父链及枪动作 49/106 的 `$BWR`/`$BWP` 事件。不要从文件名推断实际骨骼位置，也不要把右手 ID 当成模型一定正确的证据。
2. 在 `CGUnit_C::ShowRangedWeapon` 核对远程物品的持握手；在 `CGUnit_C::OnModelEvent` 核对射击事件取 36 号挂点；在 `ReleaseMissiles` 核对 `FireMissiles` 最终收到的坐标。释放前的 `CancelRangedMode` 会改变附着状态，必须先取坐标。
3. 如果模型缺 36 或射击事件，优先追加模型自身右手骨骼上的挂点与原生事件，并保持旧序列、骨骼、挂点和事件不变。使用当前模型的精确哈希和结构断言，不能把其他种族骨骼号照搬。
4. 新族专属客户端兜底按实际 race/class/weapon 子类限定；枪模型内部 4/0 挂点可能偏在另一侧，实机失败后改用人物 36，再退到人物右手 1。不要扩展到弓、其他职业或其他种族。
5. 先静态核对事件时刻、lookup、骨骼和 EXE 编译，再用**同一把武器**在游戏里验证自动射击、其他射击技能、跑动、停射与武器切换。记录每项实机反馈，不能把编译通过写成射击通过。

尖牙族 126 与枪 40385 的失败链、最终版本和验收边界见 [SNAGFIT1C 实例](references/snagtooth-20261201.md)。
