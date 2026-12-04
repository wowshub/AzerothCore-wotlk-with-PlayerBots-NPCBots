-- N1A V3 pre-check (read only). Before the first install every number must be 0.
SELECT (SELECT COUNT(*) FROM `gameobject_template` WHERE `entry` = 9372014) AS `gameobject_template`, (SELECT COUNT(*) FROM `gameobject_template_locale` WHERE `entry` = 9372014 AND `locale` = 'zhCN') AS `gameobject_template_locale`, (SELECT COUNT(*) FROM `gameobject` WHERE `guid` = 7912010) AS `gameobject`;
