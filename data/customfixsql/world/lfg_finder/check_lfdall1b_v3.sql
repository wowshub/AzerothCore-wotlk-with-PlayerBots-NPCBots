-- LFDALL1B V3 安装前只读检查(world 库)。需要先跑过 LFDALL1B V2 的 SQL。
SELECT (SELECT COUNT(*) FROM `lfgdungeons_dbc` WHERE `ID` IN (300, 301, 302, 303)) AS v2_dungeons_must_be_4,
       (SELECT COUNT(*) FROM `instance_encounters` WHERE `entry` IN (899, 900, 901)) AS v2_finals_must_be_3,
       (SELECT COUNT(*) FROM `instance_encounters` WHERE `entry` BETWEEN 902 AND 913) AS new_rows_0_before_first_run,
       (SELECT COUNT(*) FROM `creature_template` WHERE `entry` IN (162700, 162703, 162704, 162711, 162715, 162716, 9280128, 9280129, 9280105, 9280106, 9280107, 9280109, 9280108, 9280111, 9280110)) AS bosses_must_be_15;
