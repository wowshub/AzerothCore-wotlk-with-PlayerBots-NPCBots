-- GILFLOOR1A 安装前检查(只读，acore_world)。应为 11、1。
SET NAMES utf8mb4;
SELECT (SELECT COUNT(*) FROM `creature` WHERE `map` = 12654 AND `Comment` = 'GIL4A 35627') AS frenzied_from_gil4a_must_be_11,
       (SELECT COUNT(*) FROM `creature` WHERE `map` = 12654 AND `id1` = 35566 AND `Comment` = 'GIL4A 35566') AS crowley_must_be_1;
