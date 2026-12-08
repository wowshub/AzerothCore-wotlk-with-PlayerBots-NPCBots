-- BOAT2A V1 (characters database). Safe to run again; keeps existing purchases.
CREATE TABLE IF NOT EXISTS `reborn_boat_account` (
  `account` INT UNSIGNED NOT NULL,
  `tier` TINYINT UNSIGNED NOT NULL,
  PRIMARY KEY (`account`)
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS `reborn_boat_choice` (
  `guid` INT UNSIGNED NOT NULL,
  `entry` INT UNSIGNED NOT NULL,
  PRIMARY KEY (`guid`)
) ENGINE=InnoDB;
