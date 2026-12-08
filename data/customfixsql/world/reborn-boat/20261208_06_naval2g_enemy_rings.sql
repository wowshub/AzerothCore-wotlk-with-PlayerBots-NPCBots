-- NAVAL2G world: red rings that show where enemy shells land (idempotent).
SET NAMES utf8mb4;
DELETE FROM gameobject_template WHERE entry BETWEEN 9190086 AND 9190093;
INSERT INTO gameobject_template (entry, type, displayId, name, size) VALUES
(9190086, 5, 9190086, 'Enemy Fire 14', 8.33),
(9190087, 5, 9190086, 'Enemy Fire 16', 9.52),
(9190088, 5, 9190086, 'Enemy Fire 18', 10.71),
(9190089, 5, 9190086, 'Enemy Fire 20', 11.90),
(9190090, 5, 9190086, 'Enemy Fire 23', 13.69),
(9190091, 5, 9190086, 'Enemy Fire 26', 15.48),
(9190092, 5, 9190086, 'Enemy Fire 30', 17.86),
(9190093, 5, 9190086, 'Enemy Fire 34', 20.24);
DELETE FROM gameobject_template_locale WHERE entry BETWEEN 9190086 AND 9190093 AND locale = 'zhCN';
INSERT INTO gameobject_template_locale (entry, locale, name, castBarCaption, VerifiedBuild) VALUES
(9190086, 'zhCN', '敌方落点 14', '', 0),
(9190087, 'zhCN', '敌方落点 16', '', 0),
(9190088, 'zhCN', '敌方落点 18', '', 0),
(9190089, 'zhCN', '敌方落点 20', '', 0),
(9190090, 'zhCN', '敌方落点 23', '', 0),
(9190091, 'zhCN', '敌方落点 26', '', 0),
(9190092, 'zhCN', '敌方落点 30', '', 0),
(9190093, 'zhCN', '敌方落点 34', '', 0);
