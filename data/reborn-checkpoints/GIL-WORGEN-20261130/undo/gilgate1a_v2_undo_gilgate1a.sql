-- 撤销 GILGATE1A：停 worldserver，在 acore_world 执行。只删本包新增的行。
DELETE FROM `gameobject` WHERE `map` = 12654 AND `Comment` = 'GILGATE1A gate';
DELETE FROM `gameobject_template` WHERE `entry` = 9195581;
DELETE FROM `creature` WHERE `map` = 12654 AND `Comment` = 'GILGATE1A healer';
