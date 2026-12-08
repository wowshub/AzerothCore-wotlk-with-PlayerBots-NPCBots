-- NAVAL2D: the circles shown where a shell falls (stock blue ground rune, scaled to the blast radius).
SET NAMES utf8mb4;
DELETE FROM gameobject_template WHERE entry BETWEEN 9190081 AND 9190085;
INSERT INTO gameobject_template (entry, type, displayId, name, size) VALUES
(9190081, 5, 343, 'Impact Circle 8', 4.71),
(9190082, 5, 343, 'Impact Circle 9', 5.29),
(9190083, 5, 343, 'Impact Circle 11', 6.47),
(9190084, 5, 343, 'Impact Circle 12', 7.06),
(9190085, 5, 343, 'Impact Circle 15', 8.82);
DELETE FROM gameobject_template_locale WHERE entry BETWEEN 9190081 AND 9190085 AND locale = 'zhCN';
INSERT INTO gameobject_template_locale (entry, locale, name, castBarCaption, VerifiedBuild) VALUES
(9190081, 'zhCN', '弹着范围', '', 0),
(9190082, 'zhCN', '弹着范围', '', 0),
(9190083, 'zhCN', '弹着范围', '', 0),
(9190084, 'zhCN', '弹着范围', '', 0),
(9190085, 'zhCN', '弹着范围', '', 0);
