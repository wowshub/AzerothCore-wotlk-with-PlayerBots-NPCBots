-- ZEPHQ2A V2 检查(只读)。应为 1、22。
SELECT
  (SELECT COUNT(*) FROM `gameobject_template` WHERE `entry` = 578959 AND `type` = 10 AND `Data1` = 92683) AS dust_template_must_be_1,
  (SELECT COUNT(*) FROM `gameobject` WHERE `map` = 12991 AND `id` = 578959 AND `Comment` = 'ZEPHQ2A 578959') AS dust_piles_must_be_22;
