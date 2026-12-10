-- NAVAL5A: two more upgrade parts (sail/engine and ram). Run once on the characters database; safe to run again.
SET @has := (SELECT COUNT(*) FROM information_schema.COLUMNS
  WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'reborn_boat_upgrade' AND COLUMN_NAME = 'sail');
SET @sql := IF(@has = 0,
  'ALTER TABLE `reborn_boat_upgrade` ADD COLUMN `sail` TINYINT UNSIGNED NOT NULL DEFAULT 0, ADD COLUMN `ram` TINYINT UNSIGNED NOT NULL DEFAULT 0',
  'SELECT ''NAVAL5A columns already there''');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;
