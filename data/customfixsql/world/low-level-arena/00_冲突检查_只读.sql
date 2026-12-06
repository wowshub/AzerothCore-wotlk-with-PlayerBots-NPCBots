-- LOWARENA1A 00：只读检查，不改任何数据。四个结果都应为 0 行才安全；非 0 行把结果发给 Claude。
SELECT 'creature_template 700100' AS what, entry FROM creature_template WHERE entry = 700100;
SELECT 'battlemaster_entry 700100' AS what, entry FROM battlemaster_entry WHERE entry = 700100;
-- 这些行会被安装脚本覆盖：看一下你库里是否已有人改过竞技场等级段(有行就会被替换)
SELECT 'pvpdifficulty_dbc existing' AS what, ID, MapID, RangeIndex, MinLevel, MaxLevel FROM pvpdifficulty_dbc
WHERE ID BETWEEN 20 AND 51 OR ID BETWEEN 55 AND 70 OR ID BETWEEN 74 AND 105;
