# 猎巫者 WHFIN1A / WHSKILL2A / WHSKILL3A 源码归档(2026-12-13)

本目录是**源码快照**,放在这里不会参与编译。远端分支的核心代码还没有猎巫者职业(`CLASS_WITCH_HUNTER = 15` 等核心改动仍只在工作区),
直接放进 `modules/` 会导致编译失败。核心改动提交后,再把快照移到 `modules/mod-reborn-witchhunter`。

## 验收状态
| 批次 | 内容 | 状态 |
|---|---|---|
| 更早阶段 | 模块里的其他文件(起始、天赋、职业基础等) | 按各自原阶段记录,本次只是首次归档,不新增验收结论 |
| WHFIN1A V2 | 钉刑、罪焰、快速射击 | 用户已装,接受按 CoA 原版触发条件设计;暴击后快速射击变亮未单独实测确认 |
| WHSKILL2A | 烈焰审判、剑柄重击、恶毒嘲弄、黑暗再生 | 用户回复“可以了”,未逐项确认 |
| WHSKILL3A V2 | 净化之刃、卫击、大胆脱身、敕令高等级与强效敕令、双武器 | **用户实测基本通过(2026-12-13)**:“净化之刃 这次几个技能的修复添加 都可以了” |

WHSKILL3A V2 验收后打 tag `reborn-whskill3a-20261213`。通过范围是用户的总体确认,不外推到每个等级、敕令叠加的全部组合、多人、PvP 和机器人。

## 部署
SQL:`data/customfixsql/world/witchhunter/{WHFIN1A,WHSKILL2A,WHSKILL3A}`,按此顺序,只用于世界库。
更早阶段的猎巫者 SQL 不在本次归档内。

DBC 不进仓库。当前累计版本(WHSKILL3A V2)的 SHA256:

| 文件 | SHA256 |
|---|---|
| DBFilesClient/Spell.dbc | ddd29a679d5d7826c1ddcb5f2087751a0fed3b5f3f4ef7d7deaac4c03d956a6d |
| data/dbc/Spell.dbc | 45dd5eda7e26691a6a6e7e3c73fd513af94e073ad3d9ca3de7c519c3f299ed4a |
| data/dbc/zhCN/Spell.dbc | df54a5f4f6db3759532fbb4d0ce2224e423acbb2f7b65e356eae58f8d9220c47 |
| DBFilesClient/SkillLineAbility.dbc | bd8a96e73cbb99ee9208902013ccff1883e9c661728e6918d8d361329cdaba42 |
| data/dbc/SkillLineAbility.dbc | d41d457d89bb379a120e30566bdd79fa8bd867498c4bfee200fabed5e8f12279 |
| data/dbc/zhCN/SkillLineAbility.dbc | d41d457d89bb379a120e30566bdd79fa8bd867498c4bfee200fabed5e8f12279 |

上游行为参照:azerothcore-wotlk-coa `609b3416`。
