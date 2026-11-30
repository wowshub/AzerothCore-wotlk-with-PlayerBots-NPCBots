-- 撤销 GILAGGRO1A：停 worldserver，在 acore_world 执行。恢复主动攻击距离 20、呼救、原游走范围和删掉的刷新点。
SET NAMES utf8mb4;
SET @spawn_limit := 16777215;
UPDATE `creature_template` SET `detection_range` = 20, `flags_extra` = `flags_extra` & ~100663296 WHERE `entry` IN (34884, 35118, 35456, 35457, 35916);
UPDATE `creature` SET `wander_distance` = 10 WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1512.000)) < 0.02 AND ABS(`position_y` - (1339.040)) < 0.02 AND ABS(`position_z` - (35.681)) < 0.02;
UPDATE `creature` SET `wander_distance` = 10 WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1527.520)) < 0.02 AND ABS(`position_y` - (1354.500)) < 0.02 AND ABS(`position_z` - (36.056)) < 0.02;
UPDATE `creature` SET `wander_distance` = 10 WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1438.050)) < 0.02 AND ABS(`position_y` - (1355.320)) < 0.02 AND ABS(`position_z` - (35.657)) < 0.02;
UPDATE `creature` SET `wander_distance` = 10 WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1538.000)) < 0.02 AND ABS(`position_y` - (1336.110)) < 0.02 AND ABS(`position_z` - (35.681)) < 0.02;
UPDATE `creature` SET `wander_distance` = 10 WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1478.350)) < 0.02 AND ABS(`position_y` - (1344.560)) < 0.02 AND ABS(`position_z` - (35.681)) < 0.02;
UPDATE `creature` SET `wander_distance` = 10 WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1503.200)) < 0.02 AND ABS(`position_y` - (1347.590)) < 0.02 AND ABS(`position_z` - (35.681)) < 0.02;
UPDATE `creature` SET `wander_distance` = 10 WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1496.100)) < 0.02 AND ABS(`position_y` - (1450.550)) < 0.02 AND ABS(`position_z` - (71.452)) < 0.02;
UPDATE `creature` SET `wander_distance` = 10 WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1555.160)) < 0.02 AND ABS(`position_y` - (1352.490)) < 0.02 AND ABS(`position_z` - (35.681)) < 0.02;
UPDATE `creature` SET `wander_distance` = 10 WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1532.050)) < 0.02 AND ABS(`position_y` - (1344.730)) < 0.02 AND ABS(`position_z` - (35.681)) < 0.02;
UPDATE `creature` SET `wander_distance` = 10 WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1522.750)) < 0.02 AND ABS(`position_y` - (1458.590)) < 0.02 AND ABS(`position_z` - (63.983)) < 0.02;
UPDATE `creature` SET `wander_distance` = 10 WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1441.900)) < 0.02 AND ABS(`position_y` - (1450.800)) < 0.02 AND ABS(`position_z` - (71.416)) < 0.02;
UPDATE `creature` SET `wander_distance` = 10 WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1490.010)) < 0.02 AND ABS(`position_y` - (1370.420)) < 0.02 AND ABS(`position_z` - (71.986)) < 0.02;
UPDATE `creature` SET `wander_distance` = 10 WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1387.140)) < 0.02 AND ABS(`position_y` - (1385.490)) < 0.02 AND ABS(`position_z` - (64.509)) < 0.02;
UPDATE `creature` SET `wander_distance` = 10 WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1539.390)) < 0.02 AND ABS(`position_y` - (1370.750)) < 0.02 AND ABS(`position_z` - (63.336)) < 0.02;
UPDATE `creature` SET `wander_distance` = 10 WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1371.450)) < 0.02 AND ABS(`position_y` - (1346.750)) < 0.02 AND ABS(`position_z` - (36.236)) < 0.02;
UPDATE `creature` SET `wander_distance` = 10 WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1518.480)) < 0.02 AND ABS(`position_y` - (1426.320)) < 0.02 AND ABS(`position_z` - (35.671)) < 0.02;
UPDATE `creature` SET `wander_distance` = 10 WHERE `map` = 12654 AND `id1` = 35118 AND `Comment` = 'GIL2B 35118' AND ABS(`position_x` - (-1683.860)) < 0.02 AND ABS(`position_y` - (1377.540)) < 0.02 AND ABS(`position_z` - (52.304)) < 0.02;
UPDATE `creature` SET `wander_distance` = 10 WHERE `map` = 12654 AND `id1` = 35118 AND `Comment` = 'GIL2B 35118' AND ABS(`position_x` - (-1765.590)) < 0.02 AND ABS(`position_y` - (1434.780)) < 0.02 AND ABS(`position_z` - (20.273)) < 0.02;
UPDATE `creature` SET `wander_distance` = 10 WHERE `map` = 12654 AND `id1` = 35118 AND `Comment` = 'GIL2B 35118' AND ABS(`position_x` - (-1748.610)) < 0.02 AND ABS(`position_y` - (1428.060)) < 0.02 AND ABS(`position_z` - (52.745)) < 0.02;
UPDATE `creature` SET `wander_distance` = 10 WHERE `map` = 12654 AND `id1` = 35118 AND `Comment` = 'GIL2B 35118' AND ABS(`position_x` - (-1768.080)) < 0.02 AND ABS(`position_y` - (1449.610)) < 0.02 AND ABS(`position_z` - (20.255)) < 0.02;
UPDATE `creature` SET `wander_distance` = 10 WHERE `map` = 12654 AND `id1` = 35118 AND `Comment` = 'GIL2B 35118' AND ABS(`position_x` - (-1682.040)) < 0.02 AND ABS(`position_y` - (1414.960)) < 0.02 AND ABS(`position_z` - (21.752)) < 0.02;
UPDATE `creature` SET `wander_distance` = 10 WHERE `map` = 12654 AND `id1` = 35118 AND `Comment` = 'GIL2B 35118' AND ABS(`position_x` - (-1693.440)) < 0.02 AND ABS(`position_y` - (1387.390)) < 0.02 AND ABS(`position_z` - (21.752)) < 0.02;
UPDATE `creature` SET `wander_distance` = 10 WHERE `map` = 12654 AND `id1` = 35456 AND `Comment` = 'GIL2B 35456' AND ABS(`position_x` - (-1671.270)) < 0.02 AND ABS(`position_y` - (1396.830)) < 0.02 AND ABS(`position_z` - (52.287)) < 0.02;
DELETE FROM `creature_addon` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1475.700)) < 0.02 AND ABS(`position_y` - (1400.110)) < 0.02 AND ABS(`position_z` - (35.556)) < 0.02);
DELETE FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1475.700)) < 0.02 AND ABS(`position_y` - (1400.110)) < 0.02 AND ABS(`position_z` - (35.556)) < 0.02;
DELETE FROM `creature_addon` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1569.120)) < 0.02 AND ABS(`position_y` - (1364.980)) < 0.02 AND ABS(`position_z` - (35.833)) < 0.02);
DELETE FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1569.120)) < 0.02 AND ABS(`position_y` - (1364.980)) < 0.02 AND ABS(`position_z` - (35.833)) < 0.02;
DELETE FROM `creature_addon` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1518.030)) < 0.02 AND ABS(`position_y` - (1397.410)) < 0.02 AND ABS(`position_z` - (35.681)) < 0.02);
DELETE FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1518.030)) < 0.02 AND ABS(`position_y` - (1397.410)) < 0.02 AND ABS(`position_z` - (35.681)) < 0.02;
DELETE FROM `creature_addon` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1569.990)) < 0.02 AND ABS(`position_y` - (1363.840)) < 0.02 AND ABS(`position_z` - (35.911)) < 0.02);
DELETE FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1569.990)) < 0.02 AND ABS(`position_y` - (1363.840)) < 0.02 AND ABS(`position_z` - (35.911)) < 0.02;
DELETE FROM `creature_addon` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1500.890)) < 0.02 AND ABS(`position_y` - (1377.570)) < 0.02 AND ABS(`position_z` - (35.681)) < 0.02);
DELETE FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1500.890)) < 0.02 AND ABS(`position_y` - (1377.570)) < 0.02 AND ABS(`position_z` - (35.681)) < 0.02;
DELETE FROM `creature_addon` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1569.100)) < 0.02 AND ABS(`position_y` - (1366.920)) < 0.02 AND ABS(`position_z` - (35.988)) < 0.02);
DELETE FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1569.100)) < 0.02 AND ABS(`position_y` - (1366.920)) < 0.02 AND ABS(`position_z` - (35.988)) < 0.02;
DELETE FROM `creature_addon` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1569.550)) < 0.02 AND ABS(`position_y` - (1364.440)) < 0.02 AND ABS(`position_z` - (35.841)) < 0.02);
DELETE FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1569.550)) < 0.02 AND ABS(`position_y` - (1364.440)) < 0.02 AND ABS(`position_z` - (35.841)) < 0.02;
DELETE FROM `creature_addon` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1540.100)) < 0.02 AND ABS(`position_y` - (1426.830)) < 0.02 AND ABS(`position_z` - (35.671)) < 0.02);
DELETE FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1540.100)) < 0.02 AND ABS(`position_y` - (1426.830)) < 0.02 AND ABS(`position_z` - (35.671)) < 0.02;
DELETE FROM `creature_addon` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1569.110)) < 0.02 AND ABS(`position_y` - (1364.230)) < 0.02 AND ABS(`position_z` - (35.791)) < 0.02);
DELETE FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1569.110)) < 0.02 AND ABS(`position_y` - (1364.230)) < 0.02 AND ABS(`position_z` - (35.791)) < 0.02;
DELETE FROM `creature_addon` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1561.190)) < 0.02 AND ABS(`position_y` - (1339.960)) < 0.02 AND ABS(`position_z` - (35.681)) < 0.02);
DELETE FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1561.190)) < 0.02 AND ABS(`position_y` - (1339.960)) < 0.02 AND ABS(`position_z` - (35.681)) < 0.02;
DELETE FROM `creature_addon` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1442.210)) < 0.02 AND ABS(`position_y` - (1390.190)) < 0.02 AND ABS(`position_z` - (35.681)) < 0.02);
DELETE FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1442.210)) < 0.02 AND ABS(`position_y` - (1390.190)) < 0.02 AND ABS(`position_z` - (35.681)) < 0.02;
DELETE FROM `creature_addon` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1406.990)) < 0.02 AND ABS(`position_y` - (1377.310)) < 0.02 AND ABS(`position_z` - (35.999)) < 0.02);
DELETE FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1406.990)) < 0.02 AND ABS(`position_y` - (1377.310)) < 0.02 AND ABS(`position_z` - (35.999)) < 0.02;
DELETE FROM `creature_addon` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 12654 AND `id1` = 35118 AND `Comment` = 'GIL2B 35118' AND ABS(`position_x` - (-1733.300)) < 0.02 AND ABS(`position_y` - (1417.550)) < 0.02 AND ABS(`position_z` - (21.752)) < 0.02);
DELETE FROM `creature` WHERE `map` = 12654 AND `id1` = 35118 AND `Comment` = 'GIL2B 35118' AND ABS(`position_x` - (-1733.300)) < 0.02 AND ABS(`position_y` - (1417.550)) < 0.02 AND ABS(`position_z` - (21.752)) < 0.02;
DELETE FROM `creature_addon` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 12654 AND `id1` = 35916 AND `Comment` = 'GIL2B 35916' AND ABS(`position_x` - (-1756.650)) < 0.02 AND ABS(`position_y` - (1402.810)) < 0.02 AND ABS(`position_z` - (19.783)) < 0.02);
DELETE FROM `creature` WHERE `map` = 12654 AND `id1` = 35916 AND `Comment` = 'GIL2B 35916' AND ABS(`position_x` - (-1756.650)) < 0.02 AND ABS(`position_y` - (1402.810)) < 0.02 AND ABS(`position_z` - (19.783)) < 0.02;
DELETE FROM `creature_addon` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 12654 AND `id1` = 35916 AND `Comment` = 'GIL2B 35916' AND ABS(`position_x` - (-1730.290)) < 0.02 AND ABS(`position_y` - (1390.380)) < 0.02 AND ABS(`position_z` - (20.771)) < 0.02);
DELETE FROM `creature` WHERE `map` = 12654 AND `id1` = 35916 AND `Comment` = 'GIL2B 35916' AND ABS(`position_x` - (-1730.290)) < 0.02 AND ABS(`position_y` - (1390.380)) < 0.02 AND ABS(`position_z` - (20.771)) < 0.02;
DELETE FROM `creature_addon` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1459.490)) < 0.02 AND ABS(`position_y` - (1386.600)) < 0.02 AND ABS(`position_z` - (36.006)) < 0.02);
DELETE FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1459.490)) < 0.02 AND ABS(`position_y` - (1386.600)) < 0.02 AND ABS(`position_z` - (36.006)) < 0.02;
DELETE FROM `creature_addon` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1492.050)) < 0.02 AND ABS(`position_y` - (1434.350)) < 0.02 AND ABS(`position_z` - (35.780)) < 0.02);
DELETE FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1492.050)) < 0.02 AND ABS(`position_y` - (1434.350)) < 0.02 AND ABS(`position_z` - (35.780)) < 0.02;
DELETE FROM `creature_addon` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1563.570)) < 0.02 AND ABS(`position_y` - (1360.440)) < 0.02 AND ABS(`position_z` - (35.681)) < 0.02);
DELETE FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1563.570)) < 0.02 AND ABS(`position_y` - (1360.440)) < 0.02 AND ABS(`position_z` - (35.681)) < 0.02;
DELETE FROM `creature_addon` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1542.930)) < 0.02 AND ABS(`position_y` - (1428.960)) < 0.02 AND ABS(`position_z` - (35.671)) < 0.02);
DELETE FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1542.930)) < 0.02 AND ABS(`position_y` - (1428.960)) < 0.02 AND ABS(`position_z` - (35.671)) < 0.02;
DELETE FROM `creature_addon` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1510.100)) < 0.02 AND ABS(`position_y` - (1395.400)) < 0.02 AND ABS(`position_z` - (35.681)) < 0.02);
DELETE FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1510.100)) < 0.02 AND ABS(`position_y` - (1395.400)) < 0.02 AND ABS(`position_z` - (35.681)) < 0.02;
DELETE FROM `creature_addon` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1564.680)) < 0.02 AND ABS(`position_y` - (1341.400)) < 0.02 AND ABS(`position_z` - (35.811)) < 0.02);
DELETE FROM `creature` WHERE `map` = 12654 AND `id1` = 34884 AND `Comment` = 'GIL2A 34884' AND ABS(`position_x` - (-1564.680)) < 0.02 AND ABS(`position_y` - (1341.400)) < 0.02 AND ABS(`position_z` - (35.811)) < 0.02;
DELETE FROM `creature_addon` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 12654 AND `id1` = 35118 AND `Comment` = 'GIL2B 35118' AND ABS(`position_x` - (-1763.910)) < 0.02 AND ABS(`position_y` - (1398.490)) < 0.02 AND ABS(`position_z` - (20.051)) < 0.02);
DELETE FROM `creature` WHERE `map` = 12654 AND `id1` = 35118 AND `Comment` = 'GIL2B 35118' AND ABS(`position_x` - (-1763.910)) < 0.02 AND ABS(`position_y` - (1398.490)) < 0.02 AND ABS(`position_z` - (20.051)) < 0.02;
SELECT COALESCE(MAX(`guid`), 0) INTO @g FROM `creature` WHERE `guid` < @spawn_limit;
INSERT INTO `creature` (`guid`, `id1`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`) VALUES
(@g + 1, 34884, 12654, 1, 4, 0, -1475.700, 1400.110, 35.556, 1.7152, 45, 0, 0, 'GIL2A 34884'),
(@g + 2, 34884, 12654, 1, 4, 0, -1569.120, 1364.980, 35.833, 5.9340, 45, 0, 0, 'GIL2A 34884'),
(@g + 3, 34884, 12654, 1, 4, 0, -1518.030, 1397.410, 35.681, 3.9244, 45, 0, 0, 'GIL2A 34884'),
(@g + 4, 34884, 12654, 1, 4, 0, -1569.990, 1363.840, 35.911, 2.4077, 45, 0, 0, 'GIL2A 34884'),
(@g + 5, 34884, 12654, 1, 4, 0, -1500.890, 1377.570, 35.681, 1.2004, 45, 0, 0, 'GIL2A 34884'),
(@g + 6, 34884, 12654, 1, 4, 0, -1569.100, 1366.920, 35.988, 3.3143, 45, 0, 0, 'GIL2A 34884'),
(@g + 7, 34884, 12654, 1, 4, 0, -1569.550, 1364.440, 35.841, 2.6137, 45, 0, 0, 'GIL2A 34884'),
(@g + 8, 34884, 12654, 1, 4, 0, -1540.100, 1426.830, 35.671, 4.1474, 45, 0, 0, 'GIL2A 34884'),
(@g + 9, 34884, 12654, 1, 4, 0, -1569.110, 1364.230, 35.791, 5.8147, 45, 0, 0, 'GIL2A 34884'),
(@g + 10, 34884, 12654, 1, 4, 0, -1561.190, 1339.960, 35.681, 2.1033, 45, 0, 0, 'GIL2A 34884'),
(@g + 11, 34884, 12654, 1, 4, 0, -1442.210, 1390.190, 35.681, 2.7434, 45, 0, 0, 'GIL2A 34884'),
(@g + 12, 34884, 12654, 1, 4, 0, -1406.990, 1377.310, 35.999, 0.7508, 45, 0, 0, 'GIL2A 34884'),
(@g + 13, 35118, 12654, 1, 1, 0, -1733.300, 1417.550, 21.752, 0.0000, 45, 0, 0, 'GIL2B 35118'),
(@g + 14, 35916, 12654, 1, 1, 0, -1756.650, 1402.810, 19.783, 2.6640, 45, 0, 0, 'GIL2B 35916'),
(@g + 15, 35916, 12654, 1, 1, 0, -1730.290, 1390.380, 20.771, 3.6750, 45, 0, 0, 'GIL2B 35916'),
(@g + 16, 34884, 12654, 1, 4, 0, -1459.490, 1386.600, 36.006, 1.4165, 45, 10, 1, 'GIL2A 34884'),
(@g + 17, 34884, 12654, 1, 4, 0, -1492.050, 1434.350, 35.780, 6.1086, 45, 10, 1, 'GIL2A 34884'),
(@g + 18, 34884, 12654, 1, 4, 0, -1563.570, 1360.440, 35.681, 5.2759, 45, 10, 1, 'GIL2A 34884'),
(@g + 19, 34884, 12654, 1, 4, 0, -1542.930, 1428.960, 35.671, 4.8786, 45, 10, 1, 'GIL2A 34884'),
(@g + 20, 34884, 12654, 1, 4, 0, -1510.100, 1395.400, 35.681, 4.4848, 45, 10, 1, 'GIL2A 34884'),
(@g + 21, 34884, 12654, 1, 4, 0, -1564.680, 1341.400, 35.811, 1.6057, 45, 10, 1, 'GIL2A 34884'),
(@g + 22, 35118, 12654, 1, 1, 0, -1763.910, 1398.490, 20.051, 0.0000, 45, 10, 1, 'GIL2B 35118');
