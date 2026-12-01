-- undo TWCG2B V1
UPDATE `areatrigger` SET `z` = 275.854, `radius` = 3, `length` = 0, `width` = 0, `height` = 0, `orientation` = 0 WHERE `entry` = 9403 AND `map` = 802;
UPDATE `gameobject_template` SET `size` = 1 WHERE `entry` = 9128611;
