-- 在 characters 库执行（不含库名，请先选中 characters 库）
CREATE TABLE IF NOT EXISTS `character_reborn_effect` (
  `guid` INT UNSIGNED NOT NULL,
  `kind` TINYINT UNSIGNED NOT NULL COMMENT '1死亡 2出场 3炉石',
  `spell` INT UNSIGNED NOT NULL,
  PRIMARY KEY (`guid`,`kind`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
