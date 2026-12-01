-- TWCG2B V1 (2026-12-01, Claude) - candidate. Crescent Grove: exit swirl inside the instance bigger, exit trigger as wide as the passage.
UPDATE `areatrigger` SET `z` = 279, `radius` = 0, `length` = 4, `width` = 18, `height` = 14, `orientation` = 0.743 WHERE `entry` = 9403 AND `map` = 802;
UPDATE `gameobject_template` SET `size` = 1.8 WHERE `entry` = 9128611;
SELECT (SELECT COUNT(*) FROM `areatrigger` WHERE `entry` = 9403 AND `map` = 802 AND `width` = 18) AS exit_trigger_must_be_1,
       (SELECT `size` FROM `gameobject_template` WHERE `entry` = 9128611) AS exit_swirl_size;
