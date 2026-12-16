-- Removes only what WHBASE1A added. Talent changes made after installing are lost; reborn_wh_t1_* is as before.
DROP PROCEDURE IF EXISTS reborn_wht2_prepare;
DROP PROCEDURE IF EXISTS reborn_wht2_apply;
DROP PROCEDURE IF EXISTS reborn_wht2_recover;
DROP PROCEDURE IF EXISTS reborn_wht2_migrate;
DROP TABLE IF EXISTS reborn_wh_t2_intents, reborn_wh_t2_nodes, reborn_wh_t2_state, reborn_wh_t2_node_def;
