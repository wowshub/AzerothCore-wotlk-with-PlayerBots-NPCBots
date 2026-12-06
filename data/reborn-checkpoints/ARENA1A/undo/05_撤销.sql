-- LOWARENA1A 撤销：删除本模块写入的行。pvpdifficulty_dbc 的行删掉后，等级段回到 DBC 文件里的原值(5 级一档)。
DELETE FROM `pvpdifficulty_dbc` WHERE `ID` BETWEEN 20 AND 51 OR `ID` BETWEEN 55 AND 70 OR `ID` BETWEEN 74 AND 105;
DELETE FROM `creature_template_locale` WHERE `entry` = 700100;
DELETE FROM `battlemaster_entry` WHERE `entry` = 700100;
DELETE FROM `creature_template_model` WHERE `CreatureID` = 700100;
DELETE FROM `creature_template` WHERE `entry` = 700100;
