-- 撤销 GILCANNON1C：只取消狂暴猎手的计数(角度和数量保留 GILCANNON1B 的设置)。另把撤销目录里的 Lua 覆盖回去。
SET NAMES utf8mb4;
UPDATE `creature_template` SET `KillCredit1` = 0 WHERE `entry` = 35627;
