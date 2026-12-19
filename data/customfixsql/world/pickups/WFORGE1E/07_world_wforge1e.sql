-- WFORGE1E: 两个带倾斜旋转的拾取点(学徒法杖、被翻动的泥土一)改成只绕竖轴旋转
UPDATE `gameobject` SET `orientation`=0.17, `rotation0`=0, `rotation1`=0, `rotation2`=0.084898, `rotation3`=0.996390 WHERE `guid`=6940063 AND `id`=9301103;
UPDATE `gameobject` SET `orientation`=1.23915, `rotation0`=0, `rotation1`=0, `rotation2`=0.580689, `rotation3`=0.814125 WHERE `guid`=6940368 AND `id`=9301106;
SELECT `guid`,`id`,`rotation0`,`rotation1`,`rotation2`,`rotation3` FROM `gameobject` WHERE `guid` IN (6940063,6940368);
