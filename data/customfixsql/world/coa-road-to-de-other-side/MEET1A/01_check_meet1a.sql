-- read only: existing rows on these entries (0 rows expected before first install)
SELECT `entry`,`type`,`name` FROM `gameobject_template` WHERE `entry` IN (9372011,9372012,9372013);
